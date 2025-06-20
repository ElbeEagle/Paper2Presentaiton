"""
项目配置文件
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 项目元信息
PROJECT_INFO = {
    "name": "Paper2Meeting",
    "description": "自动化学术会议演示文稿生成系统 - 将科研论文转换为专业演示材料",
    "version": "0.3.2",
    "author": "Paper2Meeting Team",
    "repository": "https://github.com/username/Paper2Meeting",
    "documentation": "https://paper2meeting.readthedocs.io",
    
    # 核心模块
    "main_modules": [
        "src.parsers.pdf_parser",          # PDF文档解析器
        "src.generators.enhanced_beamer_generator",  # 增强型Beamer生成器
        "src.api.qwen_client",             # 通义千问API客户端
        "src.compilers.latex_compiler"     # LaTeX编译器
    ],
    
    # 主要功能特性
    "key_features": [
        "多格式输入支持 (PDF/Word/LaTeX)",
        "AI驱动的内容智能分析和优化",
        "专业学术幻灯片生成 (LaTeX Beamer)",
        "自动图表和公式提取",
        "智能LaTeX编译和错误修复",
        "演讲稿自动生成",
        "多平台LaTeX环境自动检测"
    ],
    
    # 技术栈
    "tech_stack": {
        "ai_models": ["Qwen-3-14B", "OpenAI GPT-4"],
        "pdf_processing": ["PyMuPDF", "pdfplumber"],
        "latex_engine": ["pdflatex", "xelatex", "lualatex"],
        "tts_engines": ["Edge-TTS", "Azure Speech", "gTTS"],
        "frameworks": ["Python 3.8+", "LaTeX/Beamer"]
    },
    
    # 输出格式
    "output_formats": [
        "LaTeX Beamer slides",
        "PDF presentation",
        "Academic poster",
        "Presentation script",
        "Audio narration (TTS)",
        "Video presentation"
    ]
}

class Config:
    # Qwen API配置 (主要LLM)
    QWEN_API_KEY = os.getenv('DASHSCOPE_API_KEY', '')
    QWEN_MODEL = os.getenv('QWEN_MODEL', 'qwen3-14b')
    QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    # OpenAI配置 (备用)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    
    # Azure Speech配置 (可选)
    AZURE_SPEECH_KEY = os.getenv('AZURE_SPEECH_KEY', '')
    AZURE_SPEECH_REGION = os.getenv('AZURE_SPEECH_REGION', '')
    
    # 文件处理设置
    MAX_FILE_SIZE_MB = int(os.getenv('MAX_FILE_SIZE_MB', '50'))
    TEMP_DIR = os.getenv('TEMP_DIR', './temp')
    OUTPUT_DIR = os.getenv('OUTPUT_DIR', './output')
    
    # LaTeX配置
    LATEX_COMPILER = os.getenv('LATEX_COMPILER', 'pdflatex')
    LATEX_TIMEOUT = int(os.getenv('LATEX_TIMEOUT', '120'))
    TEXLIVE_PATH = os.getenv('TEXLIVE_PATH', '')  # 可选的TeXLive路径
    
    # TTS配置 (v0.3.2 增强)
    TTS_ENGINE = os.getenv('TTS_ENGINE', 'edge')  # edge, azure, gtts
    TTS_LANGUAGE = os.getenv('TTS_LANGUAGE', 'en-US')  # 改为英文默认
    TTS_VOICE = os.getenv('TTS_VOICE', 'en-US-AriaNeural')  # 专业女声
    TTS_RATE = os.getenv('TTS_RATE', '+0%')  # 语速
    TTS_PITCH = os.getenv('TTS_PITCH', '+0Hz')  # 音调
    
    # 音频输出配置
    AUDIO_FORMAT = 'mp3'
    AUDIO_SAMPLE_RATE = 22050
    AUDIO_BITRATE = '128k'
    AUDIO_ADD_PAUSES = True
    AUDIO_TRANSITION_PAUSE = 1.0
    
    # 视频配置 (v0.3.2 Phase 2 新增)
    VIDEO_RESOLUTION = (1280, 720)  # 720p分辨率
    VIDEO_FPS = int(os.getenv('VIDEO_FPS', '30'))  # 帧率
    VIDEO_BITRATE = os.getenv('VIDEO_BITRATE', '5M')  # 视频比特率
    VIDEO_CODEC = os.getenv('VIDEO_CODEC', 'libx264')  # 视频编码器
    VIDEO_FORMAT = 'mp4'  # 输出格式
    VIDEO_QUALITY = os.getenv('VIDEO_QUALITY', 'high')  # 质量级别: high, medium, low
    
    # 视频效果配置
    ENABLE_TRANSITIONS = os.getenv('ENABLE_TRANSITIONS', 'True').lower() == 'true'
    TRANSITION_DURATION = float(os.getenv('TRANSITION_DURATION', '0.3'))  # 转场时长(秒)
    VIDEO_BACKGROUND_COLOR = os.getenv('VIDEO_BACKGROUND_COLOR', 'white')
    VIDEO_PADDING = int(os.getenv('VIDEO_PADDING', '50'))  # 图像边距(像素)
    
    # FFmpeg配置
    FFMPEG_PATH = os.getenv('FFMPEG_PATH', 'ffmpeg')  # FFmpeg可执行文件路径
    FFMPEG_TIMEOUT = int(os.getenv('FFMPEG_TIMEOUT', '300'))  # FFmpeg超时时间(秒)
    
    # 生成配置
    MAX_SLIDES = int(os.getenv('MAX_SLIDES', '20'))
    SLIDE_DURATION = int(os.getenv('SLIDE_DURATION', '90'))  # 每张幻灯片时长(秒)
    
    # 开发设置
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# 创建必要的目录
os.makedirs(Config.TEMP_DIR, exist_ok=True)
os.makedirs(Config.OUTPUT_DIR, exist_ok=True) 