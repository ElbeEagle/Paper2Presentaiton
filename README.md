# Paper2Meeting: 学术论文到会议展示素材自动生成系统

## 🎯 项目概述

Paper2Meeting 是一个创新的自动化工具，能够从学术论文生成完整的会议展示素材，包括幻灯片、海报、网页、视频和音频。

### 核心功能
- 📄 **多格式输入支持**: Word文档、LaTeX源码、PDF文件
- 🎯 **智能内容提取**: AI解析论文结构和关键信息
- 🖼️ **图表自动识别**: OCR技术提取论文中的图表和表格
- 📊 **LaTeX Beamer生成**: 自动生成专业的学术幻灯片
- 🎤 **智能讲稿生成**: 为每页幻灯片生成演讲稿
- 🔊 **文本转语音**: 生成高质量的演讲音频
- 🎬 **视频自动合成**: 将幻灯片和音频合成为完整视频
- 🌐 **Web展示页面**: 生成在线展示页面

## 🏗️ 系统架构

### 技术流程
```
输入论文 → 内容解析 → 图表提取 → 内容生成 → 多媒体输出
```

### 核心技术栈

#### 后端核心技术
- **Python** - 主要开发语言
- **FastAPI** - Web API框架
- **LangChain/OpenAI API** - LLM集成
- **PyPDF2/pdfplumber** - PDF文档解析
- **python-docx** - Word文档处理
- **OCR工具** - Tesseract/PaddleOCR用于图表识别
- **LaTeX/Beamer** - 幻灯片生成

#### 多媒体生成
- **TTS (文本转语音)** - gTTS/Azure Speech/OpenAI TTS
- **视频生成** - FFmpeg + PIL/OpenCV
- **图像处理** - Pillow/OpenCV

#### 前端界面
- **Streamlit** 或 **Gradio** - 快速原型界面
- 后期可扩展为 **React + TypeScript**


graph TD
    A["输入论文<br/>(PDF/Word/LaTeX)"] --> B["文档解析器<br/>(PDF Parser/DocX/LaTeX Parser)"]
    B --> C["内容提取器<br/>(Text + Metadata)"]
    B --> D["图表提取器<br/>(OCR + Image Processing)"]
    
    C --> E["LLM内容处理<br/>(OpenAI/Claude)"]
    D --> E
    
    E --> F["Beamer代码生成<br/>(LaTeX Templates)"]
    E --> G["讲稿生成<br/>(Presentation Script)"]
    
    F --> H["LaTeX编译<br/>(pdflatex/xelatex)"]
    G --> I["TTS音频生成<br/>(gTTS/OpenAI TTS)"]
    
    H --> J["PDF Slides"]
    H --> K["Poster生成"]
    I --> L["音频文件<br/>(MP3/WAV)"]
    
    J --> M["视频生成<br/>(FFmpeg)"]
    L --> M
    M --> N["最终视频<br/>(MP4)"]
    
    J --> O["Web展示<br/>(HTML/CSS)"]
    
    style A fill:#e1f5fe
    style N fill:#c8e6c9
    style O fill:#fff3e0

## 📋 分阶段实现计划

### 🚀 Phase 1: 核心基础设施 (1-2周)
1. **项目结构搭建**
   - 创建模块化项目结构
   - 配置开发环境和依赖管理
   - 实现基础的文档解析功能

2. **文档解析模块**
   - PDF文档解析 (PyPDF2/pdfplumber)
   - Word文档解析 (python-docx)
   - LaTeX源码解析 (基础正则表达式)

### 🎨 Phase 2: 内容处理与生成 (2-3周)
1. **LLM集成**
   - OpenAI API集成
   - 论文内容结构化分析
   - 关键信息提取

2. **Beamer模板系统**
   - LaTeX Beamer模板设计
   - 动态内容填充
   - PDF编译流程

### 🖼️ Phase 3: 多媒体处理 (2-3周)
1. **图表提取**
   - OCR图像识别
   - 图表分类和优化
   - 高质量图像处理

2. **音频视频生成**
   - TTS讲稿转语音
   - 视频合成（slides + 音频）
   - 输出格式优化

### 🌐 Phase 4: 用户界面与集成 (1-2周)
1. **Web界面**
   - Streamlit/Gradio原型界面
   - 文件上传和处理状态显示
   - 结果展示和下载

2. **系统集成测试**
   - 端到端测试
   - 性能优化
   - 错误处理

## 🔧 关键技术挑战与解决方案

### 挑战1: LaTeX公式和复杂排版处理
- **解决方案**: 使用专门的LaTeX解析器，保持数学公式格式

### 挑战2: 图表质量和OCR准确性
- **解决方案**: 多种OCR引擎结合，图像预处理优化

### 挑战3: LLM生成内容的准确性和结构化
- **解决方案**: 精心设计提示词模板，结果验证机制

### 挑战4: 多媒体同步和质量
- **解决方案**: 精确的时间轴控制，高质量编码参数

## 📁 项目结构

```
Paper2Meeting/
├── src/
│   ├── parsers/          # 文档解析模块
│   ├── extractors/       # 内容提取模块  
│   ├── generators/       # 内容生成模块
│   ├── multimedia/       # 多媒体处理模块
│   ├── templates/        # LaTeX模板
│   └── api/             # API接口
├── tests/               # 测试代码
├── examples/            # 示例文件
├── requirements.txt     # 依赖管理
└── README.md           # 项目说明
```

## 🚀 快速开始

### 环境要求
- Python 3.8+
- LaTeX发行版 (TeX Live/MiKTeX)
- FFmpeg (用于视频处理)

### 安装依赖
```bash
pip install -r requirements.txt
```

### 基础使用
```python
from src.api.main import Paper2Meeting

# 初始化系统
p2m = Paper2Meeting()

# 处理论文
result = p2m.process_paper("path/to/paper.pdf")

# 生成输出
p2m.generate_slides(result)
p2m.generate_audio(result)
p2m.generate_video(result)
```

## 📝 开发状态

- [x] 项目初始化
- [ ] 文档解析模块
- [ ] LLM集成
- [ ] 图表提取
- [ ] Beamer生成
- [ ] 多媒体处理
- [ ] Web界面

## 🤝 贡献指南

欢迎提交Issues和Pull Requests来帮助改进项目！

## 📄 许可证

本项目采用MIT许可证，详见LICENSE文件。 