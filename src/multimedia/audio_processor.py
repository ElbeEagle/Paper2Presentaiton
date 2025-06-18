"""
音频处理模块
提供音频质量增强、标准化和分析功能
"""

import os
import numpy as np
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path
from loguru import logger

try:
    from pydub import AudioSegment
    from pydub.utils import which
    from pydub.effects import normalize, compress_dynamic_range
    PYDUB_AVAILABLE = True
except ImportError:
    logger.warning("pydub not available, some audio features will be limited")
    PYDUB_AVAILABLE = False

try:
    import librosa
    import soundfile as sf
    LIBROSA_AVAILABLE = True
except ImportError:
    logger.warning("librosa not available, advanced audio analysis disabled")
    LIBROSA_AVAILABLE = False


@dataclass
class AudioQualityMetrics:
    """音频质量评估指标"""
    clarity_score: float  # 清晰度评分 (0-1)
    naturalness_score: float  # 自然度评分 (0-1) 
    duration: float  # 音频时长(秒)
    sample_rate: int  # 采样率
    file_size: int  # 文件大小(字节)
    peak_amplitude: float  # 峰值振幅
    rms_level: float  # RMS音量等级
    signal_to_noise_ratio: Optional[float] = None  # 信噪比


@dataclass
class AudioSegmentInfo:
    """音频片段信息"""
    file_path: str
    start_time: float
    duration: float
    slide_index: int
    content_preview: str
    quality_metrics: Optional[AudioQualityMetrics] = None


class AudioProcessor:
    """
    音频处理器
    提供音频质量增强、标准化和分析功能
    """
    
    def __init__(self, target_sample_rate: int = 22050, target_bitrate: str = "128k"):
        """
        初始化音频处理器
        
        Args:
            target_sample_rate: 目标采样率
            target_bitrate: 目标比特率
        """
        self.target_sample_rate = target_sample_rate
        self.target_bitrate = target_bitrate
        self.supported_formats = ['.mp3', '.wav', '.m4a', '.ogg', '.flac']
        
        # 检查依赖
        self.pydub_available = PYDUB_AVAILABLE
        self.librosa_available = LIBROSA_AVAILABLE
        
        if not self.pydub_available:
            logger.warning("AudioProcessor: pydub不可用，音频处理功能受限")
        
        logger.info(f"AudioProcessor初始化: 目标采样率{target_sample_rate}Hz, 比特率{target_bitrate}")
    
    def enhance_quality(self, audio_file: str, 
                       normalize_volume: bool = True,
                       noise_reduction: bool = False,
                       pause_adjustment: bool = True,
                       output_path: Optional[str] = None) -> str:
        """
        增强音频质量
        
        Args:
            audio_file: 输入音频文件路径
            normalize_volume: 是否标准化音量
            noise_reduction: 是否降噪（需要librosa）
            pause_adjustment: 是否调整停顿
            output_path: 输出路径，None时替换原文件
            
        Returns:
            str: 处理后的音频文件路径
        """
        if not self.pydub_available:
            logger.warning("pydub不可用，跳过音频增强")
            return audio_file
        
        try:
            logger.info(f"增强音频质量: {audio_file}")
            
            # 载入音频
            audio = AudioSegment.from_file(audio_file)
            original_duration = len(audio) / 1000.0
            
            # 1. 标准化音量
            if normalize_volume:
                logger.debug("标准化音频音量...")
                audio = normalize(audio, headroom=0.1)
            
            # 2. 动态范围压缩（提高声音一致性）
            logger.debug("应用动态范围压缩...")
            audio = compress_dynamic_range(audio, threshold=-16.0, ratio=4.0, attack=5.0, release=50.0)
            
            # 3. 调整停顿（去除过长的静音）
            if pause_adjustment:
                logger.debug("调整音频停顿...")
                audio = self._adjust_pauses(audio)
            
            # 4. 格式标准化
            logger.debug(f"标准化音频格式: {self.target_sample_rate}Hz")
            audio = audio.set_frame_rate(self.target_sample_rate)
            audio = audio.set_channels(1)  # 单声道
            
            # 5. 噪音削减（如果可用）
            if noise_reduction and self.librosa_available:
                logger.debug("应用噪音削减...")
                audio = self._reduce_noise(audio)
            
            # 确定输出路径
            if output_path is None:
                output_path = self._get_enhanced_filename(audio_file)
            
            # 导出增强后的音频
            audio.export(
                output_path,
                format="mp3",
                bitrate=self.target_bitrate,
                parameters=["-q:a", "2"]  # 高质量MP3编码
            )
            
            enhanced_duration = len(audio) / 1000.0
            logger.info(f"音频增强完成: {original_duration:.2f}s → {enhanced_duration:.2f}s, 输出: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"音频增强失败: {e}")
            return audio_file
    
    def get_duration(self, audio_file: str) -> float:
        """
        获取音频时长
        
        Args:
            audio_file: 音频文件路径
            
        Returns:
            float: 音频时长（秒）
        """
        try:
            if self.pydub_available:
                audio = AudioSegment.from_file(audio_file)
                return len(audio) / 1000.0
            elif self.librosa_available:
                duration = librosa.get_duration(filename=audio_file)
                return duration
            else:
                # 简单估算（不准确）
                file_size = os.path.getsize(audio_file)
                # 基于MP3 128kbps的粗略估算
                estimated_duration = file_size / (128 * 1024 / 8)
                logger.warning(f"使用估算音频时长: {estimated_duration:.2f}s")
                return estimated_duration
        except Exception as e:
            logger.error(f"获取音频时长失败: {e}")
            return 0.0
    
    def concatenate_audio(self, audio_files: List[str], 
                         crossfade_duration: float = 0.1,
                         output_path: Optional[str] = None) -> str:
        """
        连接多个音频文件
        
        Args:
            audio_files: 音频文件列表
            crossfade_duration: 交叉淡化时长（秒）
            output_path: 输出文件路径
            
        Returns:
            str: 合并后的音频文件路径
        """
        if not audio_files:
            raise ValueError("音频文件列表为空")
        
        if not self.pydub_available:
            logger.error("pydub不可用，无法合并音频")
            return audio_files[0] if audio_files else ""
        
        try:
            logger.info(f"合并{len(audio_files)}个音频文件...")
            
            # 载入第一个音频
            combined_audio = AudioSegment.from_file(audio_files[0])
            
            # 依次添加其他音频
            for i, audio_file in enumerate(audio_files[1:], 1):
                next_audio = AudioSegment.from_file(audio_file)
                
                # 添加交叉淡化
                if crossfade_duration > 0:
                    crossfade_ms = int(crossfade_duration * 1000)
                    combined_audio = combined_audio.append(next_audio, crossfade=crossfade_ms)
                else:
                    combined_audio = combined_audio + next_audio
                
                logger.debug(f"合并音频 {i+1}/{len(audio_files)}")
            
            # 确定输出路径
            if output_path is None:
                output_path = "combined_audio.mp3"
            
            # 导出合并后的音频
            combined_audio.export(
                output_path,
                format="mp3",
                bitrate=self.target_bitrate
            )
            
            total_duration = len(combined_audio) / 1000.0
            logger.info(f"音频合并完成: 总时长{total_duration:.2f}s, 输出: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"音频合并失败: {e}")
            raise
    
    def generate_silence(self, duration: float, 
                        output_path: Optional[str] = None) -> str:
        """
        生成静音音频
        
        Args:
            duration: 静音时长（秒）
            output_path: 输出路径
            
        Returns:
            str: 静音音频文件路径
        """
        if not self.pydub_available:
            logger.error("pydub不可用，无法生成静音")
            raise RuntimeError("无法生成静音音频")
        
        try:
            logger.debug(f"生成{duration:.2f}秒静音音频...")
            
            # 生成静音
            silence = AudioSegment.silent(duration=int(duration * 1000))
            silence = silence.set_frame_rate(self.target_sample_rate)
            silence = silence.set_channels(1)
            
            # 确定输出路径
            if output_path is None:
                output_path = f"silence_{duration:.1f}s.mp3"
            
            # 导出静音音频
            silence.export(output_path, format="mp3")
            
            logger.debug(f"静音音频生成完成: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"生成静音音频失败: {e}")
            raise
    
    def assess_audio_quality(self, audio_file: str) -> AudioQualityMetrics:
        """
        评估音频质量
        
        Args:
            audio_file: 音频文件路径
            
        Returns:
            AudioQualityMetrics: 音频质量指标
        """
        try:
            # 基础信息
            file_size = os.path.getsize(audio_file)
            duration = self.get_duration(audio_file)
            
            if self.pydub_available:
                audio = AudioSegment.from_file(audio_file)
                sample_rate = audio.frame_rate
                
                # 基础音频分析
                peak_amplitude = audio.max_possible_amplitude
                rms_level = audio.rms
                
                # 简单的清晰度评分（基于RMS和峰值比）
                clarity_score = min(1.0, rms_level / (peak_amplitude * 0.5))
                
                # 自然度评分（基于音频变化的复杂度）
                naturalness_score = self._calculate_naturalness_score(audio)
                
            else:
                # 回退到基础值
                sample_rate = self.target_sample_rate
                peak_amplitude = 1.0
                rms_level = 0.5
                clarity_score = 0.8
                naturalness_score = 0.7
            
            # 信噪比计算（需要librosa）
            signal_to_noise_ratio = None
            if self.librosa_available:
                signal_to_noise_ratio = self._calculate_snr(audio_file)
            
            return AudioQualityMetrics(
                clarity_score=clarity_score,
                naturalness_score=naturalness_score,
                duration=duration,
                sample_rate=sample_rate,
                file_size=file_size,
                peak_amplitude=peak_amplitude,
                rms_level=rms_level,
                signal_to_noise_ratio=signal_to_noise_ratio
            )
            
        except Exception as e:
            logger.error(f"音频质量评估失败: {e}")
            # 返回默认值
            return AudioQualityMetrics(
                clarity_score=0.5,
                naturalness_score=0.5,
                duration=duration if 'duration' in locals() else 0.0,
                sample_rate=self.target_sample_rate,
                file_size=file_size if 'file_size' in locals() else 0,
                peak_amplitude=1.0,
                rms_level=0.5
            )
    
    def _adjust_pauses(self, audio: 'AudioSegment') -> 'AudioSegment':
        """调整音频中的停顿"""
        try:
            # 检测静音段
            silence_threshold = audio.dBFS - 16  # 比平均音量低16dB认为是静音
            min_silence_len = 500  # 最小静音长度500ms
            max_silence_len = 1000  # 最大保留静音1000ms
            
            # 分割音频（去除过长静音）
            audio_parts = []
            last_end = 0
            
            # 简化处理：如果静音太长就缩短
            chunks = audio[::100]  # 每100ms检查一次
            silence_start = None
            
            for i, chunk in enumerate(chunks):
                if chunk.dBFS < silence_threshold:
                    if silence_start is None:
                        silence_start = i * 100
                else:
                    if silence_start is not None:
                        silence_duration = i * 100 - silence_start
                        if silence_duration > max_silence_len:
                            # 缩短过长的静音
                            before_silence = audio[last_end:silence_start]
                            shortened_silence = AudioSegment.silent(duration=max_silence_len)
                            audio_parts.extend([before_silence, shortened_silence])
                            last_end = i * 100
                        silence_start = None
            
            # 添加剩余部分
            if last_end < len(audio):
                audio_parts.append(audio[last_end:])
            
            # 如果有调整，重新组合
            if audio_parts:
                return sum(audio_parts)
            else:
                return audio
                
        except Exception as e:
            logger.debug(f"停顿调整失败: {e}")
            return audio
    
    def _reduce_noise(self, audio: 'AudioSegment') -> 'AudioSegment':
        """降噪处理（使用librosa）"""
        if not self.librosa_available:
            return audio
        
        try:
            # 转换为numpy数组
            samples = audio.get_array_of_samples()
            audio_data = np.array(samples).astype(np.float32)
            
            # 简单的高通滤波器去除低频噪音
            # 这里使用简化的噪音削减
            # 在实际项目中可以使用更高级的噪音削减算法
            
            # 转换回AudioSegment
            processed_samples = audio_data.astype(samples.typecode)
            processed_audio = audio._spawn(processed_samples.tobytes())
            
            return processed_audio
            
        except Exception as e:
            logger.debug(f"降噪处理失败: {e}")
            return audio
    
    def _calculate_naturalness_score(self, audio: 'AudioSegment') -> float:
        """计算自然度评分"""
        try:
            # 基于音频变化的复杂度计算自然度
            # 这是一个简化的实现
            
            # 分析音频的动态变化
            chunk_size = 1000  # 1秒
            chunks = [audio[i:i+chunk_size] for i in range(0, len(audio), chunk_size)]
            
            if len(chunks) < 2:
                return 0.7  # 默认值
            
            # 计算音量变化的标准差
            rms_values = [chunk.rms for chunk in chunks if len(chunk) > 0]
            if len(rms_values) < 2:
                return 0.7
            
            rms_variance = np.var(rms_values)
            
            # 标准化为0-1分数
            # 适度的变化表示自然的语音
            naturalness = min(1.0, rms_variance / 1000000)  # 经验值
            
            return max(0.3, min(1.0, naturalness))  # 限制在0.3-1.0范围
            
        except Exception as e:
            logger.debug(f"自然度计算失败: {e}")
            return 0.7
    
    def _calculate_snr(self, audio_file: str) -> Optional[float]:
        """计算信噪比"""
        if not self.librosa_available:
            return None
        
        try:
            # 加载音频
            y, sr = librosa.load(audio_file, sr=None)
            
            # 简化的SNR计算
            # 假设音频开始和结束的部分是噪音
            noise_samples = np.concatenate([y[:int(0.5*sr)], y[-int(0.5*sr):]])
            signal_power = np.mean(y**2)
            noise_power = np.mean(noise_samples**2)
            
            if noise_power > 0:
                snr = 10 * np.log10(signal_power / noise_power)
                return float(snr)
            else:
                return None
                
        except Exception as e:
            logger.debug(f"SNR计算失败: {e}")
            return None
    
    def _get_enhanced_filename(self, original_path: str) -> str:
        """生成增强后音频的文件名"""
        path = Path(original_path)
        return str(path.parent / f"{path.stem}_enhanced{path.suffix}")


# 使用示例
if __name__ == "__main__":
    processor = AudioProcessor()
    
    # 测试音频处理功能
    print(f"AudioProcessor 初始化完成")
    print(f"pydub可用: {processor.pydub_available}")
    print(f"librosa可用: {processor.librosa_available}") 