"""
TTS音频生成器
支持多种TTS引擎：Edge-TTS, Azure Speech Services, gTTS
专门为学术演讲优化
"""

import os
import asyncio
import tempfile
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from pathlib import Path
from loguru import logger

# Edge-TTS (主力引擎)
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    logger.warning("edge-tts not available")
    EDGE_TTS_AVAILABLE = False

# Azure Speech Services (高质量选项)
try:
    import azure.cognitiveservices.speech as speechsdk
    AZURE_TTS_AVAILABLE = True
except ImportError:
    logger.warning("azure-cognitiveservices-speech not available")
    AZURE_TTS_AVAILABLE = False

# gTTS (备用引擎)
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    logger.warning("gTTS not available")
    GTTS_AVAILABLE = False

from .audio_processor import AudioProcessor, AudioQualityMetrics, AudioSegmentInfo


@dataclass
class TTSConfig:
    """TTS配置"""
    # 引擎优先级
    preferred_engine: str = "edge"  # edge, azure, gtts
    fallback_engines: List[str] = None
    
    # 语音配置
    voice: str = "en-US-AriaNeural"  # 专业女声
    rate: str = "+0%"  # 语速
    pitch: str = "+0Hz"  # 音调
    volume: str = "+0%"  # 音量
    
    # Azure配置
    azure_api_key: Optional[str] = None
    azure_region: str = "eastus"
    
    # 输出配置
    audio_format: str = "mp3"
    sample_rate: int = 22050
    bitrate: str = "128k"
    
    # 学术演讲优化
    add_pauses: bool = True  # 添加适当停顿
    academic_pronunciation: bool = True  # 学术术语发音优化
    slide_transition_pause: float = 1.0  # 幻灯片间停顿时间(秒)


@dataclass
class ScriptSegment:
    """演讲稿片段"""
    content: str  # 演讲内容
    slide_index: int  # 对应幻灯片索引
    slide_title: str  # 幻灯片标题
    estimated_duration: float  # 预估时长(秒)
    slide_type: str = "content"  # 幻灯片类型


@dataclass
class AudioGenerationResult:
    """音频生成结果"""
    audio_file: str  # 最终音频文件路径
    segments: List[AudioSegmentInfo]  # 音频片段信息
    total_duration: float  # 总时长(秒)
    quality_metrics: AudioQualityMetrics  # 质量指标
    engine_used: str  # 使用的TTS引擎
    generation_time: float  # 生成时间(秒)
    warnings: List[str] = None  # 警告信息


class TTSGenerator:
    """
    TTS音频生成器
    支持多引擎切换和学术演讲优化
    """
    
    def __init__(self, config: Optional[TTSConfig] = None):
        """
        初始化TTS生成器
        
        Args:
            config: TTS配置
        """
        self.config = config or TTSConfig()
        self.audio_processor = AudioProcessor(
            target_sample_rate=self.config.sample_rate,
            target_bitrate=self.config.bitrate
        )
        
        # 初始化TTS引擎
        self.engines = self._initialize_engines()
        self.available_engines = list(self.engines.keys())
        
        # 设置引擎优先级
        if self.config.fallback_engines is None:
            self.config.fallback_engines = ["edge", "gtts", "azure"]
        
        logger.info(f"TTSGenerator初始化完成，可用引擎: {self.available_engines}")
    
    def _initialize_engines(self) -> Dict[str, Any]:
        """初始化TTS引擎"""
        engines = {}
        
        # Edge-TTS引擎
        if EDGE_TTS_AVAILABLE:
            engines["edge"] = {
                "available": True,
                "voice": self.config.voice,
                "rate": self.config.rate,
                "pitch": self.config.pitch,
                "volume": self.config.volume
            }
            logger.info("Edge-TTS引擎可用")
        
        # Azure Speech引擎
        if AZURE_TTS_AVAILABLE and self.config.azure_api_key:
            try:
                speech_config = speechsdk.SpeechConfig(
                    subscription=self.config.azure_api_key,
                    region=self.config.azure_region
                )
                speech_config.speech_synthesis_voice_name = self.config.voice
                engines["azure"] = {
                    "available": True,
                    "speech_config": speech_config
                }
                logger.info("Azure TTS引擎可用")
            except Exception as e:
                logger.warning(f"Azure TTS初始化失败: {e}")
        
        # gTTS引擎
        if GTTS_AVAILABLE:
            engines["gtts"] = {
                "available": True,
                "lang": "en",
                "slow": False
            }
            logger.info("gTTS引擎可用")
        
        return engines
    
    def generate_presentation_audio(self, 
                                  scripts: List[Union[ScriptSegment, Dict[str, Any]]],
                                  output_dir: str) -> AudioGenerationResult:
        """
        生成完整演示音频
        
        Args:
            scripts: 演讲稿片段列表
            output_dir: 输出目录
            
        Returns:
            AudioGenerationResult: 音频生成结果
        """
        import time
        start_time = time.time()
        
        warnings = []
        audio_segments = []
        timing_info = []
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"开始生成{len(scripts)}段演讲音频...")
        
        # 标准化scripts格式
        normalized_scripts = self._normalize_scripts(scripts)
        
        # 为每段脚本生成音频
        for i, script in enumerate(normalized_scripts):
            try:
                logger.info(f"生成音频片段 {i+1}/{len(normalized_scripts)}: {script.slide_title}")
                
                # 优化演讲文本
                optimized_text = self._optimize_speech_text(script.content)
                
                # 生成单段音频
                audio_file = self._synthesize_segment(
                    text=optimized_text,
                    slide_index=script.slide_index,
                    output_dir=output_dir
                )
                
                if audio_file:
                    # 音频后处理
                    enhanced_audio = self.audio_processor.enhance_quality(
                        audio_file,
                        normalize_volume=True,
                        noise_reduction=False,  # Edge-TTS质量已经很好
                        pause_adjustment=True
                    )
                    
                    # 获取音频时长
                    duration = self.audio_processor.get_duration(enhanced_audio)
                    
                    # 记录片段信息
                    segment_info = AudioSegmentInfo(
                        file_path=enhanced_audio,
                        start_time=sum(s.duration for s in timing_info),
                        duration=duration,
                        slide_index=script.slide_index,
                        content_preview=script.content[:100] + "..." if len(script.content) > 100 else script.content
                    )
                    
                    timing_info.append(segment_info)
                    audio_segments.append(enhanced_audio)
                    
                    logger.debug(f"音频段生成成功: {duration:.2f}s")
                else:
                    warnings.append(f"幻灯片 {script.slide_index} 音频生成失败")
                    
            except Exception as e:
                logger.error(f"生成音频段 {i+1} 失败: {e}")
                warnings.append(f"音频段 {i+1} 生成失败: {e}")
                
                # 生成静音段作为备选
                try:
                    silence_duration = script.estimated_duration or 10.0
                    silence_file = self.audio_processor.generate_silence(
                        duration=silence_duration,
                        output_path=os.path.join(output_dir, f"silence_slide_{script.slide_index}.mp3")
                    )
                    audio_segments.append(silence_file)
                    
                    segment_info = AudioSegmentInfo(
                        file_path=silence_file,
                        start_time=sum(s.duration for s in timing_info),
                        duration=silence_duration,
                        slide_index=script.slide_index,
                        content_preview="[静音段]"
                    )
                    timing_info.append(segment_info)
                    
                except Exception as silence_error:
                    logger.error(f"生成静音段失败: {silence_error}")
        
        # 添加幻灯片间的过渡停顿
        if self.config.add_pauses and len(audio_segments) > 1:
            logger.info("添加幻灯片过渡停顿...")
            audio_segments = self._add_transition_pauses(audio_segments, output_dir)
        
        # 合并所有音频片段
        if audio_segments:
            logger.info("合并音频片段...")
            final_audio_path = os.path.join(output_dir, "presentation_audio.mp3")
            final_audio = self.audio_processor.concatenate_audio(
                audio_segments,
                crossfade_duration=0.1,
                output_path=final_audio_path
            )
            
            # 评估最终音频质量
            quality_metrics = self.audio_processor.assess_audio_quality(final_audio)
            
        else:
            warnings.append("未能生成任何音频内容")
            final_audio = ""
            quality_metrics = AudioQualityMetrics(
                clarity_score=0.0, naturalness_score=0.0, duration=0.0,
                sample_rate=self.config.sample_rate, file_size=0,
                peak_amplitude=0.0, rms_level=0.0
            )
        
        generation_time = time.time() - start_time
        total_duration = sum(segment.duration for segment in timing_info)
        
        logger.info(f"音频生成完成: 总时长{total_duration:.2f}s, 耗时{generation_time:.2f}s")
        
        return AudioGenerationResult(
            audio_file=final_audio,
            segments=timing_info,
            total_duration=total_duration,
            quality_metrics=quality_metrics,
            engine_used=self._get_used_engine(),
            generation_time=generation_time,
            warnings=warnings or []
        )
    
    def _synthesize_segment(self, text: str, slide_index: int, output_dir: str) -> Optional[str]:
        """
        合成单个音频片段
        
        Args:
            text: 演讲文本
            slide_index: 幻灯片索引
            output_dir: 输出目录
            
        Returns:
            Optional[str]: 生成的音频文件路径
        """
        output_file = os.path.join(output_dir, f"slide_{slide_index:03d}.mp3")
        
        # 按优先级尝试不同的TTS引擎
        engines_to_try = [self.config.preferred_engine] + self.config.fallback_engines
        
        for engine_name in engines_to_try:
            if engine_name in self.engines and self.engines[engine_name]["available"]:
                try:
                    success = self._synthesize_with_engine(text, output_file, engine_name)
                    if success:
                        logger.debug(f"使用{engine_name}引擎生成音频成功")
                        return output_file
                except Exception as e:
                    logger.warning(f"{engine_name}引擎生成失败: {e}")
                    continue
        
        logger.error("所有TTS引擎都失败了")
        return None
    
    def _synthesize_with_engine(self, text: str, output_file: str, engine_name: str) -> bool:
        """使用指定引擎合成音频"""
        
        if engine_name == "edge" and "edge" in self.engines:
            return self._synthesize_with_edge_tts(text, output_file)
        
        elif engine_name == "azure" and "azure" in self.engines:
            return self._synthesize_with_azure_tts(text, output_file)
        
        elif engine_name == "gtts" and "gtts" in self.engines:
            return self._synthesize_with_gtts(text, output_file)
        
        else:
            logger.warning(f"引擎 {engine_name} 不可用")
            return False
    
    def _synthesize_with_edge_tts(self, text: str, output_file: str) -> bool:
        """使用Edge-TTS合成音频"""
        try:
            async def _edge_tts_async():
                engine_config = self.engines["edge"]
                
                # 构建SSML（如果需要语音优化）
                if self.config.academic_pronunciation:
                    ssml_text = self._create_academic_ssml(
                        text, 
                        voice=engine_config["voice"],
                        rate=engine_config["rate"],
                        pitch=engine_config["pitch"]
                    )
                else:
                    ssml_text = text
                
                communicate = edge_tts.Communicate(ssml_text, engine_config["voice"])
                await communicate.save(output_file)
                
            # 运行异步函数
            asyncio.run(_edge_tts_async())
            
            # 验证文件是否生成成功
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                return True
            else:
                logger.error("Edge-TTS生成的文件无效")
                return False
                
        except Exception as e:
            logger.error(f"Edge-TTS合成失败: {e}")
            return False
    
    def _synthesize_with_azure_tts(self, text: str, output_file: str) -> bool:
        """使用Azure TTS合成音频"""
        try:
            engine_config = self.engines["azure"]
            speech_config = engine_config["speech_config"]
            
            # 创建合成器
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=speech_config,
                audio_config=speechsdk.audio.AudioOutputConfig(filename=output_file)
            )
            
            # 创建SSML（如果需要）
            if self.config.academic_pronunciation:
                ssml = self._create_academic_ssml(text, voice=self.config.voice)
                result = synthesizer.speak_ssml_async(ssml).get()
            else:
                result = synthesizer.speak_text_async(text).get()
            
            # 检查结果
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return True
            else:
                logger.error(f"Azure TTS合成失败: {result.reason}")
                return False
                
        except Exception as e:
            logger.error(f"Azure TTS合成失败: {e}")
            return False
    
    def _synthesize_with_gtts(self, text: str, output_file: str) -> bool:
        """使用gTTS合成音频"""
        try:
            engine_config = self.engines["gtts"]
            
            tts = gTTS(
                text=text,
                lang=engine_config["lang"],
                slow=engine_config["slow"]
            )
            
            tts.save(output_file)
            
            # 验证文件
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                return True
            else:
                logger.error("gTTS生成的文件无效")
                return False
                
        except Exception as e:
            logger.error(f"gTTS合成失败: {e}")
            return False
    
    def _create_academic_ssml(self, text: str, voice: str, rate: str = "+0%", pitch: str = "+0Hz") -> str:
        """创建学术演讲优化的SSML"""
        
        # 基本SSML结构
        ssml = f'''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
    <voice name="{voice}">
        <prosody rate="{rate}" pitch="{pitch}">
            {self._optimize_academic_text(text)}
        </prosody>
    </voice>
</speak>'''
        
        return ssml
    
    def _optimize_academic_text(self, text: str) -> str:
        """优化学术文本的语音表达"""
        
        # 添加适当的停顿
        optimized = text
        
        # 在句号后添加停顿
        optimized = optimized.replace('. ', '.<break time="500ms"/> ')
        
        # 在冒号后添加短停顿
        optimized = optimized.replace(': ', ':<break time="300ms"/> ')
        
        # 在逗号后添加短停顿
        optimized = optimized.replace(', ', ',<break time="200ms"/> ')
        
        # 专业术语发音优化（可以扩展）
        academic_replacements = {
            'et al.': '<phoneme alphabet="ipa" ph="ɛt ˈæl">et al.</phoneme>',
            'i.e.': '<phoneme alphabet="ipa" ph="aɪ ˈi">i.e.</phoneme>',
            'e.g.': '<phoneme alphabet="ipa" ph="ˈi ˈdʒi">e.g.</phoneme>',
        }
        
        for term, pronunciation in academic_replacements.items():
            optimized = optimized.replace(term, pronunciation)
        
        return optimized
    
    def _optimize_speech_text(self, text: str) -> str:
        """优化演讲文本"""
        
        # 移除Markdown格式
        optimized = text
        optimized = optimized.replace('**', '')  # 移除粗体标记
        optimized = optimized.replace('*', '')   # 移除斜体标记
        optimized = optimized.replace('`', '')   # 移除代码标记
        
        # 确保句子以句号结尾
        optimized = optimized.strip()
        if optimized and not optimized.endswith(('.', '!', '?')):
            optimized += '.'
        
        return optimized
    
    def _normalize_scripts(self, scripts: List[Union[ScriptSegment, Dict[str, Any]]]) -> List[ScriptSegment]:
        """标准化演讲稿格式"""
        normalized = []
        
        for i, script in enumerate(scripts):
            if isinstance(script, dict):
                # 从字典创建ScriptSegment
                segment = ScriptSegment(
                    content=script.get('script', ''),
                    slide_index=script.get('slide_index', i),
                    slide_title=script.get('slide_title', f'Slide {i+1}'),
                    estimated_duration=script.get('estimated_duration', 10.0),
                    slide_type=script.get('slide_type', 'content')
                )
            else:
                segment = script
            
            normalized.append(segment)
        
        return normalized
    
    def _add_transition_pauses(self, audio_files: List[str], output_dir: str) -> List[str]:
        """在音频片段间添加过渡停顿"""
        
        if self.config.slide_transition_pause <= 0:
            return audio_files
        
        try:
            pause_file = self.audio_processor.generate_silence(
                duration=self.config.slide_transition_pause,
                output_path=os.path.join(output_dir, "transition_pause.mp3")
            )
            
            # 在每两个音频间插入停顿
            result = []
            for i, audio_file in enumerate(audio_files):
                result.append(audio_file)
                if i < len(audio_files) - 1:  # 不在最后一个后面加停顿
                    result.append(pause_file)
            
            return result
            
        except Exception as e:
            logger.warning(f"添加过渡停顿失败: {e}")
            return audio_files
    
    def _get_used_engine(self) -> str:
        """获取实际使用的引擎"""
        # 简化实现，返回首选引擎
        if self.config.preferred_engine in self.available_engines:
            return self.config.preferred_engine
        elif self.available_engines:
            return self.available_engines[0]
        else:
            return "none"
    
    def estimate_speech_duration(self, text: str, wpm: int = 150) -> float:
        """
        估算演讲时长
        
        Args:
            text: 演讲文本
            wpm: 每分钟词数 (words per minute)
            
        Returns:
            float: 估算时长（秒）
        """
        word_count = len(text.split())
        duration_minutes = word_count / wpm
        return duration_minutes * 60
    
    def test_engines(self) -> Dict[str, bool]:
        """测试所有TTS引擎的可用性"""
        
        test_text = "This is a test of the text-to-speech engine."
        test_results = {}
        
        with tempfile.TemporaryDirectory() as temp_dir:
            for engine_name in self.available_engines:
                try:
                    test_file = os.path.join(temp_dir, f"test_{engine_name}.mp3")
                    success = self._synthesize_with_engine(test_text, test_file, engine_name)
                    test_results[engine_name] = success
                    logger.info(f"{engine_name} 引擎测试: {'通过' if success else '失败'}")
                except Exception as e:
                    test_results[engine_name] = False
                    logger.error(f"{engine_name} 引擎测试失败: {e}")
        
        return test_results


# 工厂函数
def create_tts_generator(
    azure_api_key: Optional[str] = None,
    preferred_engine: str = "edge",
    voice: str = "en-US-AriaNeural"
) -> TTSGenerator:
    """
    创建TTS生成器
    
    Args:
        azure_api_key: Azure Speech Services API密钥
        preferred_engine: 首选引擎
        voice: 语音选择
        
    Returns:
        TTSGenerator: TTS生成器实例
    """
    config = TTSConfig(
        preferred_engine=preferred_engine,
        voice=voice,
        azure_api_key=azure_api_key
    )
    
    return TTSGenerator(config)


# 使用示例
if __name__ == "__main__":
    # 创建TTS生成器
    tts = create_tts_generator()
    
    # 测试引擎
    test_results = tts.test_engines()
    print("TTS引擎测试结果:")
    for engine, result in test_results.items():
        print(f"  {engine}: {'✅' if result else '❌'}")
    
    # 示例演讲稿
    example_scripts = [
        ScriptSegment(
            content="Welcome to our presentation on artificial intelligence research.",
            slide_index=0,
            slide_title="Introduction",
            estimated_duration=5.0
        ),
        ScriptSegment(
            content="Our methodology involves deep learning techniques and neural networks.",
            slide_index=1,
            slide_title="Methodology",
            estimated_duration=8.0
        )
    ]
    
    # 生成音频（如果有可用引擎）
    if any(test_results.values()):
        print("\n生成示例音频...")
        result = tts.generate_presentation_audio(example_scripts, "output/test_audio")
        print(f"音频生成完成: {result.audio_file}")
        print(f"总时长: {result.total_duration:.2f}秒")
        print(f"使用引擎: {result.engine_used}")
    else:
        print("没有可用的TTS引擎") 