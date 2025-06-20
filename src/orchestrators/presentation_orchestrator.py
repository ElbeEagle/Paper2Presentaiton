"""
演示生成总协调器
负责编排和协调完整的多媒体演示生成流程：
Beamer生成 → 演讲稿生成 → 音频生成 → 视频生成
"""

import os
import time
import tempfile
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
from loguru import logger

from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator, EnhancedGenerationResult
from src.generators.script_generator import ScriptGenerator, ScriptGenerationResult, ScriptSegment
from src.parsers.pdf_parser import PDFContent
from config import Config

# 多媒体功能导入
try:
    from src.multimedia.tts_generator import TTSGenerator, create_tts_generator, AudioGenerationResult
    from src.multimedia.audio_processor import AudioProcessor
    from src.multimedia.video_generator import VideoGenerator, VideoGenerationConfig, VideoGenerationResult
    MULTIMEDIA_AVAILABLE = True
    logger.info("演示协调器：多媒体模块导入成功")
except ImportError as e:
    MULTIMEDIA_AVAILABLE = False
    logger.warning(f"演示协调器：多媒体模块不可用: {e}")


@dataclass
class PresentationGenerationConfig:
    """演示生成配置"""
    # 基础配置
    max_slides: int = 12
    output_dir: str = "./output"
    
    # Beamer生成配置
    optimize_content: bool = True
    compile_latex: bool = True
    
    # 演讲稿配置
    generate_script: bool = False
    optimize_script_for_tts: bool = True
    
    # 音频配置
    generate_audio: bool = False
    tts_engine: str = "edge"
    audio_quality: str = "high"
    
    # 视频配置
    generate_video: bool = False
    video_quality: str = "high"
    video_resolution: tuple = (1920, 1080)
    include_transitions: bool = True
    
    # 高级选项
    cleanup_temp_files: bool = True
    enable_parallel_processing: bool = False


@dataclass  
class CompletePresentationResult:
    """完整演示生成结果"""
    # 基础结果
    beamer_result: EnhancedGenerationResult
    
    # 演讲稿结果
    script_result: Optional[ScriptGenerationResult] = None
    
    # 多媒体结果
    audio_result: Optional[AudioGenerationResult] = None
    video_result: Optional[VideoGenerationResult] = None
    
    # 元数据
    total_generation_time: float = 0.0
    success: bool = True
    warnings: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    
    # 输出文件路径
    output_files: Dict[str, str] = field(default_factory=dict)


class PresentationOrchestrator:
    """
    演示生成总协调器
    负责编排完整的多媒体演示生成工作流程
    """
    
    def __init__(self, qwen_api_key: Optional[str] = None, texlive_path: Optional[str] = None):
        """
        初始化演示协调器
        
        Args:
            qwen_api_key: Qwen API密钥
            texlive_path: TeXLive安装路径
        """
        # 初始化核心组件
        self.beamer_generator = EnhancedBeamerGenerator(
            qwen_api_key=qwen_api_key, 
            texlive_path=texlive_path
        )
        
        self.script_generator = ScriptGenerator(qwen_api_key=qwen_api_key)
        
        # 初始化多媒体组件
        if MULTIMEDIA_AVAILABLE:
            try:
                self.tts_generator = create_tts_generator(preferred_engine="edge")
                self.tts_available = True
                logger.info("演示协调器：TTS生成器初始化成功")
            except Exception as e:
                logger.warning(f"演示协调器：TTS生成器初始化失败: {e}")
                self.tts_generator = None
                self.tts_available = False
            
            try:
                self.video_generator = VideoGenerator()
                self.video_available = True
                logger.info("演示协调器：视频生成器初始化成功")
            except Exception as e:
                logger.warning(f"演示协调器：视频生成器初始化失败: {e}")
                self.video_generator = None
                self.video_available = False
        else:
            self.tts_generator = None
            self.tts_available = False
            self.video_generator = None
            self.video_available = False
        
        # 组件可用性
        self.beamer_available = True  # 基础功能总是可用
        self.script_available = self.script_generator.llm_available
        
        logger.info("演示协调器初始化完成")
    
    def generate_complete_presentation(
        self, 
        pdf_content: PDFContent,
        config: Optional[PresentationGenerationConfig] = None
    ) -> CompletePresentationResult:
        """
        生成完整的多媒体演示
        
        Args:
            pdf_content: 解析后的PDF内容
            config: 生成配置
            
        Returns:
            CompletePresentationResult: 完整演示生成结果
        """
        start_time = time.time()
        config = config or PresentationGenerationConfig()
        warnings = []
        
        logger.info("🚀 开始完整演示生成流程...")
        
        # 确保输出目录存在
        os.makedirs(config.output_dir, exist_ok=True)
        
        try:
            # 阶段1：生成Beamer幻灯片
            logger.info("📊 阶段1: 生成Beamer幻灯片...")
            beamer_result = self._generate_beamer_slides(pdf_content, config)
            
            if not beamer_result or not beamer_result.slides:
                return CompletePresentationResult(
                    beamer_result=beamer_result,
                    success=False,
                    error_message="Beamer幻灯片生成失败",
                    total_generation_time=time.time() - start_time
                )
            
            # 阶段2：生成演讲稿（如果需要）
            script_result = None
            if config.generate_script and self.script_available:
                logger.info("📝 阶段2: 生成演讲稿...")
                script_result = self._generate_presentation_script(beamer_result.slides, config)
                if script_result and not script_result.success:
                    warnings.extend(script_result.warnings or [])
            elif config.generate_script and not self.script_available:
                warnings.append("演讲稿生成器不可用，跳过演讲稿生成")
            
            # 阶段3：生成TTS音频（如果需要）
            audio_result = None
            if config.generate_audio and script_result and script_result.success:
                logger.info("🔊 阶段3: 生成TTS音频...")
                audio_result = self._generate_audio(script_result, config)
                # 添加成功标记（AudioGenerationResult没有success属性）
                if audio_result and audio_result.audio_file and os.path.exists(audio_result.audio_file):
                    audio_result.success = True
                elif audio_result:
                    audio_result.success = False
                    warnings.append("音频生成失败: 未能生成有效音频文件")
                else:
                    warnings.append("音频生成失败: 生成器返回空结果")
            elif config.generate_audio and not script_result:
                warnings.append("无演讲稿，跳过音频生成")
            elif config.generate_audio and not self.tts_available:
                warnings.append("TTS引擎不可用，跳过音频生成")
            
            # 阶段4：生成演示视频（如果需要）
            video_result = None
            if config.generate_video and beamer_result.compile_result and beamer_result.compile_result.success:
                logger.info("🎬 阶段4: 生成演示视频...")
                video_result = self._generate_video(beamer_result, audio_result, config)
                if video_result and not video_result.success:
                    warnings.append(f"视频生成失败: {video_result.error_message}")
            elif config.generate_video and (not beamer_result.compile_result or not beamer_result.compile_result.success):
                warnings.append("PDF编译失败，跳过视频生成")
            elif config.generate_video and not self.video_available:
                warnings.append("视频生成器不可用，跳过视频生成")
            
            # 收集输出文件
            output_files = self._collect_output_files(beamer_result, script_result, audio_result, video_result)
            
            # 清理临时文件
            if config.cleanup_temp_files:
                self._cleanup_temp_files()
            
            total_time = time.time() - start_time
            
            logger.info(f"✅ 完整演示生成完成，总用时: {total_time:.2f}秒")
            
            return CompletePresentationResult(
                beamer_result=beamer_result,
                script_result=script_result,
                audio_result=audio_result,
                video_result=video_result,
                total_generation_time=total_time,
                success=True,
                warnings=warnings,
                output_files=output_files
            )
            
        except Exception as e:
            error_msg = f"演示生成过程异常: {e}"
            logger.error(error_msg)
            
            return CompletePresentationResult(
                beamer_result=beamer_result if 'beamer_result' in locals() else None,
                success=False,
                error_message=error_msg,
                total_generation_time=time.time() - start_time,
                warnings=warnings
            )
    
    def _generate_beamer_slides(self, pdf_content: PDFContent, config: PresentationGenerationConfig) -> EnhancedGenerationResult:
        """生成Beamer幻灯片"""
        try:
            return self.beamer_generator.generate_presentation(
                pdf_content=pdf_content,
                max_slides=config.max_slides,
                output_dir=config.output_dir,
                optimize_content=config.optimize_content,
                compile_latex=config.compile_latex
            )
        except Exception as e:
            logger.error(f"Beamer幻灯片生成失败: {e}")
            return None
    
    def _generate_presentation_script(self, slides: List, config: PresentationGenerationConfig) -> ScriptGenerationResult:
        """生成演讲稿"""
        try:
            return self.script_generator.generate_presentation_script(slides)
        except Exception as e:
            logger.error(f"演讲稿生成失败: {e}")
            return ScriptGenerationResult(
                segments=[],
                total_estimated_duration=0.0,
                generation_time=0.0,
                success=False,
                error_message=str(e)
            )
    
    def _generate_audio(self, script_result: ScriptGenerationResult, config: PresentationGenerationConfig) -> AudioGenerationResult:
        """生成TTS音频"""
        if not self.tts_available:
            return None
        
        try:
            # 转换演讲稿格式为TTS所需格式
            tts_segments = self._convert_script_to_tts_segments(script_result.segments)
            
            # 准备音频输出目录
            audio_output_dir = os.path.join(config.output_dir, "audio")
            os.makedirs(audio_output_dir, exist_ok=True)
            
            # 生成音频
            return self.tts_generator.generate_presentation_audio(
                scripts=tts_segments,
                output_dir=audio_output_dir
            )
            
        except Exception as e:
            logger.error(f"TTS音频生成失败: {e}")
            return None
    
    def _generate_video(self, beamer_result: EnhancedGenerationResult, audio_result: Optional[AudioGenerationResult], config: PresentationGenerationConfig) -> VideoGenerationResult:
        """生成演示视频"""
        if not self.video_available:
            return None
        
        try:
            # 准备视频输出目录
            video_output_dir = os.path.join(config.output_dir, "video")
            os.makedirs(video_output_dir, exist_ok=True)
            
            # 生成视频文件路径
            video_filename = "presentation_video.mp4"
            video_path = os.path.join(video_output_dir, video_filename)
            
            if audio_result and audio_result.success and audio_result.audio_file:
                # 有音频的视频生成
                return self.video_generator.generate_presentation_video(
                    pdf_slides=beamer_result.compile_result.pdf_path,
                    audio_result=audio_result,
                    output_path=video_path
                )
            else:
                # 无音频的静音视频生成
                logger.info("生成静音视频（固定时长）")
                
                # 创建伪音频结果用于视频生成
                estimated_duration = len(beamer_result.slides) * 5.0  # 每张幻灯片5秒
                temp_audio_path = self._create_silence_audio(estimated_duration)
                
                class FakeAudioResult:
                    def __init__(self, audio_file):
                        self.audio_file = audio_file
                        self.segments = []
                        self.success = True
                
                fake_audio_result = FakeAudioResult(temp_audio_path)
                
                video_result = self.video_generator.generate_presentation_video(
                    pdf_slides=beamer_result.compile_result.pdf_path,
                    audio_result=fake_audio_result,
                    output_path=video_path
                )
                
                # 清理临时音频文件
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass
                
                return video_result
                
        except Exception as e:
            logger.error(f"演示视频生成失败: {e}")
            return None
    
    def _convert_script_to_tts_segments(self, script_segments: List[ScriptSegment]) -> List:
        """转换演讲稿格式为TTS所需格式"""
        if not MULTIMEDIA_AVAILABLE:
            return []
        
        from src.multimedia.tts_generator import ScriptSegment as TTSScriptSegment
        
        tts_segments = []
        for segment in script_segments:
            tts_segment = TTSScriptSegment(
                content=segment.script,
                slide_index=segment.slide_index,
                slide_title=segment.slide_title,
                estimated_duration=segment.estimated_duration,
                slide_type=segment.slide_type
            )
            tts_segments.append(tts_segment)
        
        return tts_segments
    
    def _create_silence_audio(self, duration: float) -> str:
        """创建指定时长的静音音频文件"""
        try:
            import subprocess
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_path = temp_file.name
            
            # 使用ffmpeg生成静音音频
            cmd = [
                'ffmpeg', '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=channel_layout=stereo:sample_rate=22050',
                '-t', str(duration),
                '-c:a', 'mp3',
                '-b:a', '128k',
                temp_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                logger.debug(f"生成静音音频: {temp_path}, {duration:.2f}s")
                return temp_path
            else:
                logger.warning(f"生成静音音频失败: {result.stderr}")
                # 创建空文件作为备选
                with open(temp_path, 'wb') as f:
                    f.write(b'')
                return temp_path
                
        except Exception as e:
            logger.warning(f"生成静音音频异常: {e}")
            # 创建空文件作为备选
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                return temp_file.name
    
    def _collect_output_files(self, beamer_result, script_result, audio_result, video_result) -> Dict[str, str]:
        """收集所有输出文件路径"""
        output_files = {}
        
        # Beamer相关文件
        if beamer_result:
            if beamer_result.compile_result and beamer_result.compile_result.success:
                output_files["pdf"] = beamer_result.compile_result.pdf_path
                if hasattr(beamer_result, 'tex_path') and beamer_result.tex_path:
                    output_files["tex"] = beamer_result.tex_path
        
        # 演讲稿文件
        if script_result and script_result.success:
            # 可以保存演讲稿为文本文件
            pass
        
        # 音频文件
        if audio_result and audio_result.success:
            output_files["audio"] = audio_result.audio_file
        
        # 视频文件
        if video_result and video_result.success:
            output_files["video"] = video_result.video_path
        
        return output_files
    
    def _cleanup_temp_files(self):
        """清理临时文件"""
        # 这里可以添加临时文件清理逻辑
        pass
    
    def validate_environment(self) -> Dict[str, Any]:
        """
        验证完整环境
        
        Returns:
            Dict[str, Any]: 环境验证结果
        """
        validation_result = {
            "beamer_generator": {
                "available": self.beamer_available,
                "details": self.beamer_generator.validate_environment() if self.beamer_available else None
            },
            "script_generator": {
                "available": self.script_available,
                "details": self.script_generator.validate_environment() if self.script_available else None
            },
            "tts_generator": {
                "available": self.tts_available,
                "details": None
            },
            "video_generator": {
                "available": self.video_available,
                "details": None
            },
            "multimedia_available": MULTIMEDIA_AVAILABLE
        }
        
        # TTS验证
        if self.tts_available:
            try:
                tts_engines = self.tts_generator.test_engines()
                validation_result["tts_generator"]["details"] = {
                    "engines": tts_engines,
                    "ready": any(tts_engines.values())
                }
            except Exception as e:
                validation_result["tts_generator"]["error"] = str(e)
        
        # 视频验证
        if self.video_available:
            try:
                video_validation = self.video_generator.validate_environment()
                validation_result["video_generator"]["details"] = video_validation
            except Exception as e:
                validation_result["video_generator"]["error"] = str(e)
        
        # 整体状态
        validation_result["overall_ready"] = self.beamer_available
        validation_result["multimedia_ready"] = self.tts_available or self.video_available
        
        return validation_result
    
    def estimate_generation_time(self, pdf_content: PDFContent, config: PresentationGenerationConfig) -> Dict[str, float]:
        """
        估算各阶段生成时间
        
        Args:
            pdf_content: PDF内容
            config: 生成配置
            
        Returns:
            Dict[str, float]: 各阶段时间估算
        """
        estimates = {
            "beamer_generation": 10.0,  # 基础估算
            "script_generation": 0.0,
            "audio_generation": 0.0,
            "video_generation": 0.0,
            "total": 0.0
        }
        
        # Beamer生成时间
        slide_count = min(config.max_slides, len(pdf_content.sections))
        estimates["beamer_generation"] = 5.0 + slide_count * 2.0
        
        # 演讲稿生成时间
        if config.generate_script and self.script_available:
            estimates["script_generation"] = self.script_generator.estimate_generation_time(slide_count)
        
        # 音频生成时间
        if config.generate_audio and self.tts_available:
            estimated_script_duration = slide_count * 10.0  # 每张幻灯片约10秒演讲
            estimates["audio_generation"] = estimated_script_duration * 0.2  # TTS约0.2倍实时
        
        # 视频生成时间
        if config.generate_video and self.video_available:
            estimated_video_duration = slide_count * 8.0  # 每张幻灯片约8秒
            estimates["video_generation"] = estimated_video_duration * 2.0  # 视频约2倍实时
        
        estimates["total"] = sum(estimates.values()) - estimates["total"]  # 避免重复计算total
        
        return estimates


# 工厂函数
def create_presentation_orchestrator(qwen_api_key: Optional[str] = None, 
                                   texlive_path: Optional[str] = None) -> PresentationOrchestrator:
    """
    创建演示协调器实例
    
    Args:
        qwen_api_key: Qwen API密钥
        texlive_path: TeXLive路径
        
    Returns:
        PresentationOrchestrator: 演示协调器实例
    """
    return PresentationOrchestrator(qwen_api_key=qwen_api_key, texlive_path=texlive_path)


# 使用示例
if __name__ == "__main__":
    try:
        # 创建协调器
        orchestrator = create_presentation_orchestrator()
        
        # 验证环境
        validation = orchestrator.validate_environment()
        print("演示协调器环境验证:")
        print(f"✅ Beamer生成器: {validation['beamer_generator']['available']}")
        print(f"✅ 演讲稿生成器: {validation['script_generator']['available']}")
        print(f"✅ TTS生成器: {validation['tts_generator']['available']}")
        print(f"✅ 视频生成器: {validation['video_generator']['available']}")
        print(f"✅ 多媒体功能: {validation['multimedia_available']}")
        print(f"✅ 整体就绪: {validation['overall_ready']}")
        
        if validation['overall_ready']:
            features = []
            if validation['script_generator']['available']:
                features.append("演讲稿生成")
            if validation['tts_generator']['available']:
                features.append("TTS音频")
            if validation['video_generator']['available']:
                features.append("视频合成")
            
            if features:
                feature_str = "、".join(features)
                print(f"🎉 演示协调器准备就绪! (支持: Beamer生成、{feature_str})")
            else:
                print("🎉 演示协调器准备就绪! (基础Beamer生成)")
        else:
            print("⚠️  演示协调器不可用")
            
    except Exception as e:
        print(f"初始化失败: {e}") 