"""
多媒体处理模块
处理音频、视频生成和合成

包含：
- TTS音频生成 (TTSGenerator)
- 音频后处理 (AudioProcessor) 
- 视频合成 (VideoGenerator, 待实现)
- 多媒体配置 (MultimediaConfig)
"""

from .tts_generator import TTSGenerator
from .audio_processor import AudioProcessor

__all__ = ["TTSGenerator", "AudioProcessor"]

__version__ = "0.3.2" 