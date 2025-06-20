"""
FFmpeg封装器模块
提供高级的视频合成和处理功能
"""

import os
import logging
import subprocess
import tempfile
import shutil
from dataclasses import dataclass
from typing import List, Optional, Dict, Any, Tuple
from pathlib import Path

# 导入配置
from config import Config

# 导入时间轴相关类
from .video_timeline import VideoTimeline, TimelineSegment

# 配置日志
logger = logging.getLogger(__name__)

# 检查FFmpeg可用性
def check_ffmpeg_availability() -> Tuple[bool, str]:
    """检查FFmpeg是否可用"""
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            # 提取版本信息
            version_line = result.stdout.split('\n')[0]
            return True, version_line
        else:
            return False, "FFmpeg命令执行失败"
    except subprocess.TimeoutExpired:
        return False, "FFmpeg命令超时"
    except FileNotFoundError:
        return False, "FFmpeg未找到，请确保已安装并在PATH中"
    except Exception as e:
        return False, f"检查FFmpeg时出错: {e}"

@dataclass
class VideoConfig:
    """视频配置类"""
    resolution: Tuple[int, int] = (1920, 1080)
    fps: int = 30
    bitrate: str = "5M"
    codec: str = "libx264"
    audio_codec: str = "aac"
    audio_bitrate: str = "128k"
    pixel_format: str = "yuv420p"
    quality: str = "high"
    enable_transitions: bool = True
    transition_duration: float = 0.3

@dataclass
class FFmpegResult:
    """FFmpeg执行结果"""
    success: bool
    output_path: str
    duration: float
    file_size: int
    command_used: List[str]
    execution_time: float
    warnings: List[str]
    error_message: Optional[str] = None

class FFmpegWrapper:
    """FFmpeg操作封装器"""
    
    def __init__(self, ffmpeg_path: str = None):
        self.ffmpeg_path = ffmpeg_path or Config.FFMPEG_PATH
        self.timeout = Config.FFMPEG_TIMEOUT
        
        # 检查FFmpeg可用性
        self.available, self.version_info = check_ffmpeg_availability()
        
        if not self.available:
            logger.error(f"FFmpeg不可用: {self.version_info}")
            raise RuntimeError(f"FFmpeg不可用: {self.version_info}")
        
        logger.info(f"FFmpeg已初始化: {self.version_info}")
    
    def create_slideshow_video(self,
                              timeline: VideoTimeline,
                              audio_file: str,
                              output_path: str,
                              config: VideoConfig) -> FFmpegResult:
        """
        创建幻灯片演示视频
        
        Args:
            timeline: 视频时间轴
            audio_file: 音频文件路径
            output_path: 输出视频路径
            config: 视频配置
            
        Returns:
            FFmpegResult: 执行结果
        """
        import time
        start_time = time.time()
        
        logger.info(f"开始创建演示视频: {len(timeline.segments)}个片段")
        
        warnings = []
        
        try:
            # 验证输入
            if not timeline.segments:
                raise ValueError("时间轴为空")
            
            if not os.path.exists(audio_file):
                raise FileNotFoundError(f"音频文件不存在: {audio_file}")
            
            # 验证时间轴
            timeline_warnings = timeline.validate()
            warnings.extend(timeline_warnings)
            
            # 创建临时文件
            with tempfile.TemporaryDirectory() as temp_dir:
                # 生成帧序列文件
                frame_list_file = os.path.join(temp_dir, "frame_list.txt")
                self._create_frame_sequence_file(timeline, frame_list_file)
                
                # 构建FFmpeg命令
                cmd = self._build_slideshow_command(
                    frame_list_file=frame_list_file,
                    audio_file=audio_file,
                    output_path=output_path,
                    config=config
                )
                
                # 执行FFmpeg命令
                success, error_msg = self._execute_ffmpeg_command(cmd)
                
                if not success:
                    return FFmpegResult(
                        success=False,
                        output_path=output_path,
                        duration=0.0,
                        file_size=0,
                        command_used=cmd,
                        execution_time=time.time() - start_time,
                        warnings=warnings,
                        error_message=error_msg
                    )
                
                # 验证输出文件
                if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
                    return FFmpegResult(
                        success=False,
                        output_path=output_path,
                        duration=0.0,
                        file_size=0,
                        command_used=cmd,
                        execution_time=time.time() - start_time,
                        warnings=warnings,
                        error_message="输出文件生成失败或为空"
                    )
                
                # 获取视频信息
                duration = self._get_video_duration(output_path)
                file_size = os.path.getsize(output_path)
                
                execution_time = time.time() - start_time
                
                logger.info(f"视频创建完成: {output_path}, {duration:.2f}s, {file_size/1024/1024:.1f}MB, 耗时{execution_time:.2f}s")
                
                return FFmpegResult(
                    success=True,
                    output_path=output_path,
                    duration=duration,
                    file_size=file_size,
                    command_used=cmd,
                    execution_time=execution_time,
                    warnings=warnings
                )
                
        except Exception as e:
            logger.error(f"创建视频失败: {e}")
            return FFmpegResult(
                success=False,
                output_path=output_path,
                duration=0.0,
                file_size=0,
                command_used=[],
                execution_time=time.time() - start_time,
                warnings=warnings,
                error_message=str(e)
            )
    
    def _create_frame_sequence_file(self, timeline: VideoTimeline, output_file: str) -> None:
        """创建FFmpeg帧序列文件"""
        
        lines = []
        
        for segment in timeline.segments:
            # 确保图像文件路径正确
            image_path = os.path.abspath(segment.image_path)
            
            if not os.path.exists(image_path):
                logger.warning(f"图像文件不存在: {image_path}")
                continue
            
            # 添加文件路径和持续时间
            lines.append(f"file '{image_path}'")
            lines.append(f"duration {segment.duration}")
        
        # 最后一张图片需要重复，防止FFmpeg截断
        if timeline.segments:
            last_segment = timeline.segments[-1]
            last_image_path = os.path.abspath(last_segment.image_path)
            if os.path.exists(last_image_path):
                lines.append(f"file '{last_image_path}'")
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        logger.debug(f"创建帧序列文件: {output_file}, {len(lines)}行")
    
    def _build_slideshow_command(self,
                               frame_list_file: str,
                               audio_file: str,
                               output_path: str,
                               config: VideoConfig) -> List[str]:
        """构建幻灯片演示视频的FFmpeg命令"""
        
        width, height = config.resolution
        
        cmd = [
            self.ffmpeg_path, '-y',  # 覆盖现有文件
            
            # 输入图像序列
            '-f', 'concat',
            '-safe', '0',
            '-i', frame_list_file,
            
            # 输入音频
            '-i', audio_file,
            
            # 视频设置
            '-c:v', config.codec,
            '-pix_fmt', config.pixel_format,
            '-r', str(config.fps),
            '-s', f"{width}x{height}",
            
            # 视频质量设置
            '-b:v', config.bitrate,
        ]
        
        # 根据质量级别调整编码参数
        if config.quality == 'high':
            cmd.extend(['-preset', 'slow', '-crf', '18'])
        elif config.quality == 'medium':
            cmd.extend(['-preset', 'medium', '-crf', '23'])
        else:  # low
            cmd.extend(['-preset', 'fast', '-crf', '28'])
        
        # 音频设置
        cmd.extend([
            '-c:a', config.audio_codec,
            '-b:a', config.audio_bitrate,
            '-ac', '2',  # 立体声
        ])
        
        # 其他设置
        cmd.extend([
            '-movflags', '+faststart',  # 网页播放优化
            '-shortest',  # 以最短流为准
            '-avoid_negative_ts', 'make_zero',  # 避免负时间戳
        ])
        
        # 添加过滤器（如果需要转场效果）
        if config.enable_transitions:
            # 简单的淡入淡出效果
            filter_complex = f"[0:v]fade=t=in:st=0:d={config.transition_duration}[v]"
            cmd.extend(['-filter_complex', filter_complex, '-map', '[v]', '-map', '1:a'])
        
        cmd.append(output_path)
        
        return cmd
    
    def _execute_ffmpeg_command(self, cmd: List[str]) -> Tuple[bool, Optional[str]]:
        """执行FFmpeg命令"""
        
        try:
            logger.debug(f"执行FFmpeg命令: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                logger.debug("FFmpeg执行成功")
                return True, None
            else:
                error_msg = result.stderr or result.stdout
                logger.error(f"FFmpeg执行失败 (code {result.returncode}): {error_msg}")
                return False, error_msg
                
        except subprocess.TimeoutExpired:
            error_msg = f"FFmpeg执行超时 ({self.timeout}秒)"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"FFmpeg执行异常: {e}"
            logger.error(error_msg)
            return False, error_msg
    
    def _get_video_duration(self, video_path: str) -> float:
        """获取视频时长"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                import json
                info = json.loads(result.stdout)
                duration = float(info['format']['duration'])
                return duration
            else:
                logger.warning(f"获取视频时长失败: {result.stderr}")
                return 0.0
                
        except Exception as e:
            logger.warning(f"获取视频时长异常: {e}")
            return 0.0
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """获取视频详细信息"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-print_format', 'json',
                '-show_format', '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                import json
                return json.loads(result.stdout)
            else:
                logger.error(f"获取视频信息失败: {result.stderr}")
                return {}
                
        except Exception as e:
            logger.error(f"获取视频信息异常: {e}")
            return {}
    
    def validate_video_sync(self, 
                           video_path: str, 
                           expected_duration: float,
                           tolerance: float = 0.5) -> Dict[str, Any]:
        """验证视频同步质量"""
        
        validation_result = {
            'sync_accurate': False,
            'duration_match': False,
            'duration_difference': 0.0,
            'sync_accuracy_ms': 0.0,
            'warnings': []
        }
        
        try:
            actual_duration = self._get_video_duration(video_path)
            duration_diff = abs(actual_duration - expected_duration)
            
            validation_result['duration_difference'] = duration_diff
            validation_result['duration_match'] = duration_diff <= tolerance
            validation_result['sync_accuracy_ms'] = duration_diff * 1000
            
            if duration_diff > tolerance:
                validation_result['warnings'].append(
                    f"时长不匹配: 预期{expected_duration:.2f}s, 实际{actual_duration:.2f}s"
                )
            
            # 简化的同步检查 - 基于时长匹配度
            if duration_diff <= 0.05:  # 50ms以内认为同步良好
                validation_result['sync_accurate'] = True
            elif duration_diff <= 0.1:  # 100ms以内认为可接受
                validation_result['sync_accurate'] = True
                validation_result['warnings'].append("同步精度一般，但在可接受范围内")
            else:
                validation_result['sync_accurate'] = False
                validation_result['warnings'].append("同步精度较差")
            
            logger.info(f"视频同步验证: {validation_result}")
            
        except Exception as e:
            logger.error(f"视频同步验证失败: {e}")
            validation_result['warnings'].append(f"验证失败: {e}")
        
        return validation_result
    
    def convert_video_format(self,
                           input_path: str,
                           output_path: str,
                           target_format: str = "mp4",
                           quality: str = "medium") -> FFmpegResult:
        """转换视频格式"""
        
        import time
        start_time = time.time()
        
        try:
            # 构建转换命令
            cmd = [
                self.ffmpeg_path, '-y',
                '-i', input_path,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-movflags', '+faststart'
            ]
            
            # 根据质量调整参数
            if quality == 'high':
                cmd.extend(['-crf', '18'])
            elif quality == 'medium':
                cmd.extend(['-crf', '23'])
            else:
                cmd.extend(['-crf', '28'])
            
            cmd.append(output_path)
            
            # 执行命令
            success, error_msg = self._execute_ffmpeg_command(cmd)
            
            execution_time = time.time() - start_time
            
            if success and os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                duration = self._get_video_duration(output_path)
                
                return FFmpegResult(
                    success=True,
                    output_path=output_path,
                    duration=duration,
                    file_size=file_size,
                    command_used=cmd,
                    execution_time=execution_time,
                    warnings=[]
                )
            else:
                return FFmpegResult(
                    success=False,
                    output_path=output_path,
                    duration=0.0,
                    file_size=0,
                    command_used=cmd,
                    execution_time=execution_time,
                    warnings=[],
                    error_message=error_msg
                )
                
        except Exception as e:
            logger.error(f"视频格式转换失败: {e}")
            return FFmpegResult(
                success=False,
                output_path=output_path,
                duration=0.0,
                file_size=0,
                command_used=[],
                execution_time=time.time() - start_time,
                warnings=[],
                error_message=str(e)
            ) 