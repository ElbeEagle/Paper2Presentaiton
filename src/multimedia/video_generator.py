"""
视频生成器模块
整合PDF转图像、时间轴管理和FFmpeg合成，提供完整的视频生成功能
"""

import os
import logging
import tempfile
import shutil
import subprocess
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Tuple
from pathlib import Path

# 导入配置
from config import Config

# 导入多媒体模块
from .image_processor import ImageProcessor, ImageProcessingConfig, ImageConversionResult
from .video_timeline import VideoTimelineManager, VideoTimeline
from .ffmpeg_wrapper import FFmpegWrapper, VideoConfig as FFmpegVideoConfig, FFmpegResult

# 配置日志
logger = logging.getLogger(__name__)

@dataclass
class VideoGenerationConfig:
    """视频生成配置"""
    # 分辨率和质量
    resolution: Tuple[int, int] = field(default_factory=lambda: Config.VIDEO_RESOLUTION)
    fps: int = field(default_factory=lambda: Config.VIDEO_FPS)
    bitrate: str = field(default_factory=lambda: Config.VIDEO_BITRATE)
    quality: str = field(default_factory=lambda: Config.VIDEO_QUALITY)
    
    # 视频效果
    enable_transitions: bool = field(default_factory=lambda: Config.ENABLE_TRANSITIONS)
    transition_duration: float = field(default_factory=lambda: Config.TRANSITION_DURATION)
    background_color: str = field(default_factory=lambda: Config.VIDEO_BACKGROUND_COLOR)
    padding: int = field(default_factory=lambda: Config.VIDEO_PADDING)
    
    # 输出格式
    output_format: str = field(default_factory=lambda: Config.VIDEO_FORMAT)
    codec: str = field(default_factory=lambda: Config.VIDEO_CODEC)
    
    # 处理选项
    cleanup_temp_files: bool = True
    save_intermediate_files: bool = False
    parallel_processing: bool = False

@dataclass 
class VideoGenerationResult:
    """视频生成结果"""
    success: bool
    video_path: str
    duration: float
    file_size: int
    resolution: Tuple[int, int]
    
    # 处理统计
    total_slides: int
    successful_conversions: int
    timeline_segments: int
    generation_time: float
    
    # 质量指标
    sync_accuracy_ms: float
    compression_ratio: float
    
    # 中间结果路径（如果保留）
    intermediate_files: Dict[str, List[str]] = field(default_factory=dict)
    
    # 警告和错误
    warnings: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    
    # 详细信息
    processing_steps: Dict[str, Dict[str, Any]] = field(default_factory=dict)

class VideoGenerationError(Exception):
    """视频生成异常"""
    pass

class VideoGenerator:
    """智能演示视频生成器"""
    
    def __init__(self, config: VideoGenerationConfig = None):
        self.config = config or VideoGenerationConfig()
        
        # 初始化子组件
        try:
            self.image_processor = ImageProcessor(
                ImageProcessingConfig(
                    target_resolution=self.config.resolution,
                    quality=self.config.quality,
                    background_color=self.config.background_color,
                    padding=self.config.padding
                )
            )
        except Exception as e:
            logger.error(f"初始化图像处理器失败: {e}")
            raise VideoGenerationError(f"图像处理器初始化失败: {e}")
        
        try:
            self.timeline_manager = VideoTimelineManager()
        except Exception as e:
            logger.error(f"初始化时间轴管理器失败: {e}")
            raise VideoGenerationError(f"时间轴管理器初始化失败: {e}")
        
        try:
            self.ffmpeg = FFmpegWrapper()
        except Exception as e:
            logger.error(f"初始化FFmpeg失败: {e}")
            raise VideoGenerationError(f"FFmpeg初始化失败: {e}")
        
        logger.info(f"VideoGenerator初始化完成: {self.config.resolution}, {self.config.quality}质量")
    
    def generate_presentation_video(self,
                                  pdf_slides: str,
                                  audio_result: Any,  # AudioGenerationResult类型
                                  output_path: str,
                                  config: Optional[VideoGenerationConfig] = None) -> VideoGenerationResult:
        """
        生成完整的演示视频
        
        Args:
            pdf_slides: PDF幻灯片文件路径
            audio_result: 音频生成结果 (包含segments和audio_file)
            output_path: 输出视频路径
            config: 视频生成配置
            
        Returns:
            VideoGenerationResult: 生成结果
        """
        import time
        start_time = time.time()
        
        config = config or self.config
        
        logger.info(f"开始生成演示视频: {pdf_slides} → {output_path}")
        
        # 初始化结果
        result = VideoGenerationResult(
            success=False,
            video_path=output_path,
            duration=0.0,
            file_size=0,
            resolution=config.resolution,
            total_slides=0,
            successful_conversions=0,
            timeline_segments=0,
            generation_time=0.0,
            sync_accuracy_ms=0.0,
            compression_ratio=0.0
        )
        
        temp_dir = None
        
        try:
            # 创建临时工作目录
            temp_dir = tempfile.mkdtemp(prefix="video_gen_")
            logger.debug(f"创建临时目录: {temp_dir}")
            
            # Step 1: PDF转图像序列
            logger.info("Step 1: PDF转图像序列...")
            images_dir = os.path.join(temp_dir, "images")
            os.makedirs(images_dir, exist_ok=True)
            
            conversion_result = self.image_processor.pdf_to_images(
                pdf_path=pdf_slides,
                output_dir=images_dir,
                config=self.image_processor.config
            )
            
            result.total_slides = conversion_result.total_pages
            result.successful_conversions = conversion_result.successful_conversions
            result.warnings.extend(conversion_result.warnings)
            
            result.processing_steps['pdf_conversion'] = {
                'duration': conversion_result.conversion_time,
                'pages': conversion_result.total_pages,
                'successful': conversion_result.successful_conversions,
                'warnings': len(conversion_result.warnings)
            }
            
            if not conversion_result.images:
                raise VideoGenerationError("PDF转图像失败，没有生成任何图像")
            
            logger.info(f"PDF转换完成: {len(conversion_result.images)}张图像")
            
            # Step 2: 图像预处理
            logger.info("Step 2: 图像预处理...")
            processed_images_dir = os.path.join(temp_dir, "processed_images")
            os.makedirs(processed_images_dir, exist_ok=True)
            
            processed_images = self.image_processor.process_slide_images(
                images=conversion_result.images,
                output_dir=processed_images_dir,
                config=self.image_processor.config
            )
            
            result.processing_steps['image_processing'] = {
                'input_images': len(conversion_result.images),
                'output_images': len(processed_images),
                'success_rate': len(processed_images) / len(conversion_result.images) if conversion_result.images else 0
            }
            
            logger.info(f"图像处理完成: {len(processed_images)}张处理后图像")
            
            # Step 3: 创建视频时间轴
            logger.info("Step 3: 创建视频时间轴...")
            
            if hasattr(audio_result, 'segments') and audio_result.segments:
                # 使用音频段创建时间轴
                timeline = self.timeline_manager.create_timeline_from_audio_segments(
                    images=processed_images,
                    audio_segments=audio_result.segments,
                    enable_transitions=config.enable_transitions,
                    transition_duration=config.transition_duration
                )
                audio_file = audio_result.audio_file
            else:
                # 使用固定时长创建时间轴
                logger.warning("未找到音频段信息，使用固定时长模式")
                timeline = self.timeline_manager.create_timeline_with_fixed_duration(
                    images=processed_images,
                    slide_duration=5.0,  # 每张幻灯片5秒
                    enable_transitions=config.enable_transitions,
                    transition_duration=config.transition_duration
                )
                # 生成静音音频作为占位符
                silence_audio = os.path.join(temp_dir, "silence.mp3")
                self._generate_silence_audio(timeline.total_duration, silence_audio)
                audio_file = silence_audio
            
            result.timeline_segments = len(timeline.segments)
            result.processing_steps['timeline_creation'] = {
                'segments': len(timeline.segments),
                'total_duration': timeline.total_duration,
                'audio_mode': 'segments' if hasattr(audio_result, 'segments') and audio_result.segments else 'fixed'
            }
            
            logger.info(f"时间轴创建完成: {len(timeline.segments)}个片段, 总时长{timeline.total_duration:.2f}s")
            
            # Step 4: FFmpeg视频合成
            logger.info("Step 4: FFmpeg视频合成...")
            
            # 创建FFmpeg配置
            ffmpeg_config = FFmpegVideoConfig(
                resolution=config.resolution,
                fps=config.fps,
                bitrate=config.bitrate,
                codec=config.codec,
                quality=config.quality,
                enable_transitions=config.enable_transitions,
                transition_duration=config.transition_duration
            )
            
            # 执行视频合成
            ffmpeg_result = self.ffmpeg.create_slideshow_video(
                timeline=timeline,
                audio_file=audio_file,
                output_path=output_path,
                config=ffmpeg_config
            )
            
            result.processing_steps['video_synthesis'] = {
                'ffmpeg_success': ffmpeg_result.success,
                'execution_time': ffmpeg_result.execution_time,
                'output_size': ffmpeg_result.file_size,
                'warnings': len(ffmpeg_result.warnings)
            }
            
            if not ffmpeg_result.success:
                raise VideoGenerationError(f"FFmpeg视频合成失败: {ffmpeg_result.error_message}")
            
            # 更新结果信息
            result.success = True
            result.duration = ffmpeg_result.duration
            result.file_size = ffmpeg_result.file_size
            result.warnings.extend(ffmpeg_result.warnings)
            
            # Step 5: 质量验证
            logger.info("Step 5: 质量验证...")
            
            expected_duration = timeline.total_duration
            sync_validation = self.ffmpeg.validate_video_sync(
                video_path=output_path,
                expected_duration=expected_duration
            )
            
            result.sync_accuracy_ms = sync_validation['sync_accuracy_ms']
            result.warnings.extend(sync_validation['warnings'])
            
            # 计算压缩比
            if conversion_result.images:
                # 估算原始图像总大小
                sample_image_size = os.path.getsize(conversion_result.images[0]) if conversion_result.images else 0
                estimated_raw_size = sample_image_size * len(conversion_result.images)
                result.compression_ratio = estimated_raw_size / result.file_size if result.file_size > 0 else 0
            
            result.processing_steps['quality_validation'] = {
                'sync_accurate': sync_validation['sync_accurate'],
                'duration_match': sync_validation['duration_match'],
                'compression_ratio': result.compression_ratio
            }
            
            # 保存中间文件（如果需要）
            if config.save_intermediate_files:
                result.intermediate_files = {
                    'raw_images': conversion_result.images,
                    'processed_images': processed_images,
                    'audio_file': audio_file if audio_file != silence_audio else None,
                    'timeline_info': timeline.export_timeline_info()
                }
            
            generation_time = time.time() - start_time
            result.generation_time = generation_time
            
            logger.info(f"视频生成完成: {output_path}")
            logger.info(f"  - 分辨率: {result.resolution}")
            logger.info(f"  - 时长: {result.duration:.2f}s")
            logger.info(f"  - 文件大小: {result.file_size/1024/1024:.1f}MB")
            logger.info(f"  - 同步精度: {result.sync_accuracy_ms:.1f}ms")
            logger.info(f"  - 生成时间: {generation_time:.2f}s")
            
            return result
            
        except Exception as e:
            error_msg = f"视频生成失败: {e}"
            logger.error(error_msg)
            
            result.success = False
            result.error_message = error_msg
            result.generation_time = time.time() - start_time
            
            return result
            
        finally:
            # 清理临时文件
            if temp_dir and config.cleanup_temp_files:
                try:
                    shutil.rmtree(temp_dir)
                    logger.debug(f"清理临时目录: {temp_dir}")
                except Exception as e:
                    logger.warning(f"清理临时目录失败: {e}")
    
    def generate_video_from_images(self,
                                 images: List[str],
                                 audio_file: str,
                                 output_path: str,
                                 slide_durations: Optional[List[float]] = None,
                                 config: Optional[VideoGenerationConfig] = None) -> VideoGenerationResult:
        """
        从图像列表和音频文件生成视频
        
        Args:
            images: 图像文件列表
            audio_file: 音频文件路径
            output_path: 输出视频路径
            slide_durations: 每张幻灯片的持续时间（可选）
            config: 视频生成配置
            
        Returns:
            VideoGenerationResult: 生成结果
        """
        import time
        start_time = time.time()
        
        config = config or self.config
        
        logger.info(f"从{len(images)}张图像生成视频")
        
        result = VideoGenerationResult(
            success=False,
            video_path=output_path,
            duration=0.0,
            file_size=0,
            resolution=config.resolution,
            total_slides=len(images),
            successful_conversions=len(images),
            timeline_segments=0,
            generation_time=0.0,
            sync_accuracy_ms=0.0,
            compression_ratio=0.0
        )
        
        try:
            # 验证输入
            for img_path in images:
                if not os.path.exists(img_path):
                    raise VideoGenerationError(f"图像文件不存在: {img_path}")
            
            if not os.path.exists(audio_file):
                raise VideoGenerationError(f"音频文件不存在: {audio_file}")
            
            # 创建时间轴
            if slide_durations:
                # 使用指定的持续时间
                timeline = self._create_timeline_from_durations(images, slide_durations, config)
            else:
                # 使用固定持续时间
                timeline = self.timeline_manager.create_timeline_with_fixed_duration(
                    images=images,
                    slide_duration=5.0,
                    enable_transitions=config.enable_transitions,
                    transition_duration=config.transition_duration
                )
            
            result.timeline_segments = len(timeline.segments)
            
            # 创建FFmpeg配置
            ffmpeg_config = FFmpegVideoConfig(
                resolution=config.resolution,
                fps=config.fps,
                bitrate=config.bitrate,
                codec=config.codec,
                quality=config.quality,
                enable_transitions=config.enable_transitions,
                transition_duration=config.transition_duration
            )
            
            # 生成视频
            ffmpeg_result = self.ffmpeg.create_slideshow_video(
                timeline=timeline,
                audio_file=audio_file,
                output_path=output_path,
                config=ffmpeg_config
            )
            
            if ffmpeg_result.success:
                result.success = True
                result.duration = ffmpeg_result.duration
                result.file_size = ffmpeg_result.file_size
                result.warnings.extend(ffmpeg_result.warnings)
            else:
                result.error_message = ffmpeg_result.error_message
                result.warnings.extend(ffmpeg_result.warnings)
            
            result.generation_time = time.time() - start_time
            
            return result
            
        except Exception as e:
            result.error_message = f"生成失败: {e}"
            result.generation_time = time.time() - start_time
            logger.error(result.error_message)
            return result
    
    def _create_timeline_from_durations(self,
                                      images: List[str],
                                      durations: List[float],
                                      config: VideoGenerationConfig) -> VideoTimeline:
        """从持续时间列表创建时间轴"""
        
        if len(images) != len(durations):
            raise ValueError(f"图像数量({len(images)})与持续时间数量({len(durations)})不匹配")
        
        timeline = VideoTimeline()
        current_time = 0.0
        
        for i, (image_path, duration) in enumerate(zip(images, durations)):
            from .video_timeline import TimelineSegment, TransitionType
            
            segment = TimelineSegment(
                start_time=current_time,
                duration=duration,
                image_path=image_path,
                slide_index=i,
                transition_type=TransitionType.FADE if config.enable_transitions else TransitionType.CUT,
                transition_duration=config.transition_duration if config.enable_transitions else 0.0
            )
            
            timeline.add_segment(segment)
            current_time += duration
        
        return timeline
    
    def _generate_silence_audio(self, duration: float, output_path: str) -> None:
        """生成静音音频文件"""
        
        try:
            # 使用FFmpeg生成静音音频
            cmd = [
                self.ffmpeg.ffmpeg_path,
                '-f', 'lavfi',
                '-i', f'anullsrc=channel_layout=stereo:sample_rate=22050',
                '-t', str(duration),
                '-c:a', 'mp3',
                '-b:a', '128k',
                '-y',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode != 0:
                logger.warning(f"生成静音音频失败: {result.stderr}")
                # 创建一个简单的空音频文件作为备选
                with open(output_path, 'wb') as f:
                    f.write(b'')  # 空文件
            
        except Exception as e:
            logger.warning(f"生成静音音频异常: {e}")
            # 创建空文件作为备选
            with open(output_path, 'wb') as f:
                f.write(b'')
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的输出格式"""
        return ['mp4', 'avi', 'mkv', 'webm', 'mov']
    
    def estimate_generation_time(self, 
                               slide_count: int,
                               duration: float,
                               quality: str = "medium") -> float:
        """估算视频生成时间"""
        
        # 基于经验的估算公式
        base_time_per_slide = 2.0  # 每张幻灯片基础处理时间
        encoding_factor = {
            'low': 1.0,
            'medium': 2.0,
            'high': 3.0
        }.get(quality, 2.0)
        
        estimated_time = (slide_count * base_time_per_slide + duration * encoding_factor)
        
        return estimated_time
    
    def validate_environment(self) -> Dict[str, Any]:
        """验证视频生成环境"""
        
        validation = {
            'overall_ready': True,
            'components': {},
            'warnings': [],
            'requirements': []
        }
        
        # 检查图像处理器
        validation['components']['image_processor'] = {
            'available': self.image_processor.pymupdf_available and self.image_processor.pil_available,
            'pymupdf': self.image_processor.pymupdf_available,
            'pillow': self.image_processor.pil_available,
            'opencv': self.image_processor.opencv_available
        }
        
        # 检查FFmpeg
        validation['components']['ffmpeg'] = {
            'available': self.ffmpeg.available,
            'version': self.ffmpeg.version_info if self.ffmpeg.available else "Not found"
        }
        
        # 检查时间轴管理器
        validation['components']['timeline_manager'] = {
            'available': True  # 纯Python实现，总是可用
        }
        
        # 整体可用性检查
        if not validation['components']['image_processor']['available']:
            validation['overall_ready'] = False
            validation['warnings'].append("图像处理功能不完整")
            validation['requirements'].extend(['PyMuPDF', 'Pillow'])
        
        if not validation['components']['ffmpeg']['available']:
            validation['overall_ready'] = False
            validation['warnings'].append("FFmpeg不可用")
            validation['requirements'].append('FFmpeg')
        
        return validation 