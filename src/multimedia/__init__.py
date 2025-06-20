"""
多媒体处理模块
处理音频、视频生成和合成

包含：
- TTS音频生成 (TTSGenerator)
- 音频后处理 (AudioProcessor) 
- 视频生成 (VideoGenerator)
- 图像处理 (ImageProcessor)
- 视频时间轴 (VideoTimelineManager)
- FFmpeg封装 (FFmpegWrapper)
"""

from .tts_generator import TTSGenerator
from .audio_processor import AudioProcessor
from .video_generator import VideoGenerator, VideoGenerationConfig, VideoGenerationResult
from .image_processor import ImageProcessor, ImageProcessingConfig
from .video_timeline import VideoTimelineManager, VideoTimeline
from .ffmpeg_wrapper import FFmpegWrapper

__all__ = [
    "TTSGenerator", 
    "AudioProcessor",
    "VideoGenerator",
    "VideoGenerationConfig", 
    "VideoGenerationResult",
    "ImageProcessor",
    "ImageProcessingConfig",
    "VideoTimelineManager",
    "VideoTimeline",
    "FFmpegWrapper"
]

__version__ = "0.3.2" 