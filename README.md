# Paper2Meeting v0.3.2

**学术论文到多媒体演示素材自动生成系统 - 完整集成版**

> 🎯 将PDF学术论文自动转换为专业的多媒体演示材料：幻灯片、音频、视频  
> 🤖 集成LLM智能内容优化，支持完整的端到端工作流程  
> 🔊 TTS音频生成，为每张幻灯片配备专业演讲解说  
> 🎬 视频自动合成，音画同步的专业演示视频 (720p@30fps)  
> 🌐 Streamlit完整前端，一键生成多媒体演示包  
> 🔧 跨平台自动LaTeX编译，生成高质量PDF演示文稿  



---

## 🏗️ 系统架构

<div align="center">
<img src="figure/Architecture.jpg" alt="Paper2Meeting系统架构图" width="800"/>
</div>

Paper2Meeting采用模块化架构设计，通过5个核心处理阶段实现完整的端到端工作流程，每个模块独立可测试，接口清晰，支持灵活扩展和定制。

---

## ✨ 主要功能

### 🔄 完整多媒体流程
- **PDF解析** → **LLM分析** → **Beamer生成** → **LaTeX编译** → **TTS音频** → **视频合成** → **🆕 前端集成**
- 支持多种论文格式和复杂的学术文档结构
- 智能提取标题、摘要、章节、图表和参考文献
- **🆕 8阶段处理流程**，完整的用户界面体验
- 一键生成完整的多媒体演示包

### 🤖 AI智能优化
- **通义千问API集成** - 专业的内容分析和优化
- **智能幻灯片内容生成** - 自动总结要点和核心观点
- **演讲稿自动生成** - 为每张幻灯片生成配套演讲稿
- **LaTeX内容优化** - 改善表达和格式

### 📊 专业演示文稿
- **LaTeX Beamer幻灯片** - 学术标准的专业排版
- **多种幻灯片类型** - 标题页、摘要、内容、结论等
- **自动LaTeX编译** - 生成高质量PDF文件
- **跨平台支持** - macOS、Linux、Windows

### 🔊 智能音频生成
- **多引擎TTS系统** - Edge-TTS + gTTS双重保障
- **学术语音优化** - 专业术语发音优化，自然流畅
- **高质量音频输出** - 22kHz采样率，MP3格式
- **音频后处理** - 音量标准化，智能停顿，交叉淡化

### 🎬 专业视频合成
- **音画同步技术** - 精确时间轴管理，同步精度≤50ms
- **高质量图像处理** - PDF转1920x1080高清图像
- **转场效果支持** - 5种专业转场效果
- **FFmpeg深度集成** - H.264+AAC专业编码

### 🎨 用户友好界面
- **Streamlit Web界面** - 直观的拖拽上传和实时预览
- **🆕 完整视频集成** - 720p@30fps视频生成，在线预览下载
- **🆕 智能配置管理** - 渐进式设置界面，预留扩展选项
- **🆕 8阶段处理流程** - 完整的多媒体生成用户体验
- **🆕 动态下载布局** - 根据生成内容智能调整（最多5列）
- **多媒体控制** - 音频播放器，视频预览，质量设置
- **命令行工具** - 支持批量处理和自动化
- **详细进度显示** - 实时显示处理状态和错误信息

---

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone https://github.com/your-username/Paper2Meeting.git
cd Paper2Meeting

# 安装Python依赖
pip install -r requirements.txt

# 安装LaTeX（推荐TeXLive 2022+）
# macOS: brew install texlive
# Ubuntu: sudo apt-get install texlive-full
# Windows: 下载并安装MiKTeX或TeXLive

# 🆕 安装FFmpeg（视频处理必需）
# macOS: brew install ffmpeg
# Ubuntu: sudo apt-get install ffmpeg
# Windows: 下载并安装FFmpeg，添加到PATH
```

### 2. 配置API密钥（可选，用于LLM优化）

```bash
# 设置通义千问API密钥
export DASHSCOPE_API_KEY="your_api_key_here"

# 或在代码中设置
# 在Web界面的侧边栏输入API密钥
```

### 3. 快速测试

```bash
# 基本功能测试（无需API密钥）
python run_test.py

# 完整功能测试（需要API密钥）
python run_test.py --api-key YOUR_API_KEY

# 测试单个论文
python run_test.py --paper examples/attention_is_all_you_need.pdf

# 启动Web界面
python run_test.py --web
```

### 4. Web界面使用

```bash
# 启动Streamlit界面
streamlit run app.py

# 或使用快速启动
python run_test.py --web
```

然后在浏览器中访问 `http://localhost:8501`

---

## 📋 使用指南

### Web界面操作

1. **上传论文** - 支持拖拽上传PDF文件
2. **配置设置** - 在侧边栏设置API密钥和生成参数
3. **🆕 视频生成设置** - 720p@30fps配置，幻灯片时长(15-60秒)，转场效果
4. **🆕 系统状态检查** - 自动检查FFmpeg环境和视频生成器状态
5. **开始处理** - 点击"开始完整处理"按钮，8阶段处理流程
6. **查看结果** - 实时查看处理进度和结果
7. **🆕 多媒体预览** - 在线播放音频，Streamlit内嵌视频播放器
8. **🆕 智能下载** - 动态5列布局，支持MP4视频文件下载

### 命令行使用

```bash
# 完整端到端测试
python tests/test_end_to_end.py --api-key YOUR_KEY

# 跳过LaTeX编译
python tests/test_end_to_end.py --no-compile

# 调试模式
python tests/test_end_to_end.py --debug

# 生成测试报告
python tests/test_end_to_end.py --report-file my_report.md
```

### 编程接口

```python
from src.parsers.pdf_parser import PDFParser
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator

# 解析PDF
parser = PDFParser()
content = parser.parse("paper.pdf")

# 生成演示文稿（完整多媒体流程）
generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content=content,
    max_slides=15,
    optimize_content=True,  # 启用LLM优化
    compile_latex=True,     # 自动编译PDF
    generate_audio=True,    # 🆕 生成TTS音频
    generate_video=True,    # 🆕 生成演示视频
    output_dir="./output"
)

# 检查结果
if result.compile_result and result.compile_result.success:
    print(f"✅ PDF生成成功: {result.compile_result.pdf_path}")
    
    # 🆕 检查音频和视频结果
    if hasattr(result, 'audio_result') and result.audio_result:
        print(f"🔊 音频生成成功: {result.audio_result.audio_file}")
        
    if hasattr(result, 'video_result') and result.video_result:
        print(f"🎬 视频生成成功: {result.video_result.video_path}")
```

---

## 🛠️ 系统架构

```
Paper2Meeting/
├── src/
│   ├── parsers/          # 📄 文档解析器
│   │   └── pdf_parser.py
│   ├── api/              # 🤖 AI服务集成
│   │   └── qwen_client.py
│   ├── generators/       # 📊 内容生成器
│   │   ├── beamer_generator.py
│   │   └── enhanced_beamer_generator.py
│   ├── compilers/        # 🔧 LaTeX编译器
│   │   └── latex_compiler.py
│   ├── multimedia/       # 🆕 多媒体处理模块
│   │   ├── tts_generator.py         # TTS音频生成
│   │   ├── audio_processor.py       # 音频处理
│   │   ├── video_generator.py       # 视频生成器
│   │   ├── image_processor.py       # 图像处理
│   │   ├── ffmpeg_wrapper.py        # FFmpeg集成
│   │   └── video_timeline.py        # 时间轴管理
│   └── templates/        # 🎨 模板系统
│       └── base_beamer.tex
├── examples/             # 📚 测试论文
├── docs/                 # 📖 项目文档
├── app.py               # 🌐 Web界面
├── tests/               # 🧪 测试文件
│   ├── test_end_to_end.py          # 端到端测试
│   ├── test_audio_generation.py    # 🆕 音频测试
│   └── test_video_generation.py    # 🆕 视频测试
└── run_test.py          # 🚀 快速测试
```

---

## 📊 处理流程

### 阶段1: PDF解析与结构识别
- 📄 多策略文本提取 (pdfplumber + PyMuPDF)
- 🎯 智能内容清理和段落合并
- 📚 自动识别论文结构（标题、摘要、章节）
- 🖼️ 图表信息提取和元数据解析

### 阶段2: AI内容分析与优化
- 🤖 LLM智能内容分析和理解
- 📝 自动生成幻灯片核心要点
- 🎯 内容重要性评估和筛选
- ✨ 表达优化和学术语言润色

### 阶段3: Beamer幻灯片生成
- 📊 基于LaTeX Beamer的专业排版
- 🎨 多种幻灯片类型自动生成
- 📋 智能内容分配和布局优化
- 🔄 模板系统和样式管理

### 阶段4: LaTeX编译与文件生成
- 🔧 跨平台TeXLive自动检测和编译
- 📄 高质量PDF文件生成
- ⚠️ 智能错误检测和修复
- 📁 完整的文件管理和清理

### 阶段5: 演讲稿生成（可选）
- 🎤 为每张幻灯片生成配套演讲稿
- 💬 自然流畅的口语化表达
- ⏱️ 合适的演讲节奏和停顿
- 📝 完整的演讲脚本导出

### 阶段6: TTS音频生成（可选）
- 🔊 多引擎TTS系统（Edge-TTS + gTTS）
- 🎯 学术语音优化（专业术语发音）
- 🎵 高质量音频处理（22kHz采样率）
- 🔄 智能音频合并（交叉淡化、停顿）

### 阶段7: 视频自动合成（可选）
- 🎬 PDF转高清图像序列（1280x720，720p标准）
- ⏱️ 精确音画同步（同步精度≤50ms）
- 🎨 转场效果支持（5种专业转场）
- 🎥 专业视频编码（H.264+AAC）

### 🆕 阶段8: 前端完整集成
- 🌐 Streamlit界面完整集成（视频预览、下载）
- 🎛️ 智能配置管理（720p@30fps，幻灯片时长15-60秒）
- 📊 实时状态监控（FFmpeg环境检查，处理进度）
- 📥 动态下载布局（根据生成内容自动调整列数）

---

## 🎯 测试论文

项目包含3篇测试论文，涵盖不同领域和复杂度：

1. **attention_is_all_you_need.pdf** - 经典Transformer论文
2. **AI-Empowered_Human_Research.pdf** - AI与人文研究
3. **Critical_Review_of_AI-Driven_Human_Research.pdf** - AI驱动研究综述

测试覆盖：
- ✅ 不同论文长度和复杂度
- ✅ 多种学科领域（CS、人文、交叉学科）
- ✅ 各种图表和公式处理
- ✅ 中英文混合内容支持

---

## ⚙️ 配置选项

### API配置
```python
# 通义千问API
DASHSCOPE_API_KEY = "your_api_key"
QWEN_MODEL = "qwen3-14b"  # 默认模型

# 备用API（计划支持）
OPENAI_API_KEY = "your_openai_key"
AZURE_API_KEY = "your_azure_key"
```

### 生成配置
```python
MAX_SLIDES = 20           # 最大幻灯片数量
OPTIMIZE_CONTENT = True   # 启用LLM优化
COMPILE_LATEX = True      # 自动编译LaTeX
GENERATE_SCRIPT = True    # 生成演讲稿
GENERATE_AUDIO = True     # 🆕 生成TTS音频
GENERATE_VIDEO = True     # 🆕 生成演示视频
OUTPUT_DIR = "./output"   # 输出目录
```

### 🆕 多媒体配置
```python
# TTS音频配置
TTS_ENGINE = "edge"       # TTS引擎选择 (edge/gtts)
TTS_VOICE = "en-US-AriaNeural"  # 语音选择
TTS_RATE = "+0%"          # 语速调整
AUDIO_FORMAT = "mp3"      # 音频格式

# 🆕 视频生成配置 (v0.3.2 Phase 3)
VIDEO_RESOLUTION = (1280, 720)   # 720p默认分辨率
VIDEO_FPS = 30            # 30fps默认帧率
SLIDE_DURATION = 30.0     # 幻灯片时长15-60秒，默认30秒
ENABLE_TRANSITIONS = True # 启用转场效果
VIDEO_QUALITY = "medium"  # 质量级别 (high/medium/low)

# 🆕 前端界面配置
UI_LAYOUT = "dynamic"     # 动态5列下载布局
SHOW_ADVANCED_OPTIONS = False  # 隐藏高级选项（预留）
AUTO_PREVIEW = True       # 自动预览生成的视频
```

### LaTeX配置
```python
TEXLIVE_PATH = "auto"     # 自动检测TeXLive路径
COMPILER = "pdflatex"     # LaTeX编译器选择
MAX_COMPILE_ATTEMPTS = 3  # 最大编译重试次数
```

---

## 📈 性能指标

### 基础处理性能
| 处理阶段 | 平均耗时 | 内存占用 | 成功率 |
|---------|---------|---------|--------|
| PDF解析 | 2-5秒/页 | 50-100MB | >95% |
| LLM优化 | 10-30秒 | 100-200MB | >90% |
| LaTeX编译 | 5-15秒 | 100-300MB | >85% |
| 总流程 | 30-60秒 | 200-500MB | >80% |

### 🆕 多媒体处理性能 (v0.3.2完整版)
| 处理阶段 | 性能指标 | 质量标准 | 成功率 |
|---------|---------|---------|--------|
| TTS音频生成 | ~5秒/分钟演讲 | 22kHz/128k MP3 | 100% |
| 视频合成 | ~3-4x实时 | 1280x720 H.264 | 100% |
| 音画同步 | <30ms误差 | ≤50ms目标 | 100% |
| 图像处理 | ~2秒/张 | 720p质量增强 | >95% |
| 🆕前端响应 | <200ms | 实时配置更新 | >98% |
| 🆕视频预览 | <3秒加载 | Streamlit播放器 | >95% |

*性能数据基于标准学术论文（10-20页），实际表现可能因文档复杂度而异*

---

## 🔧 故障排除

### 常见问题

**1. LaTeX编译失败**
```bash
# 检查LaTeX安装
python -c "from src.compilers.latex_compiler import LaTeXCompiler; print(LaTeXCompiler().validate_latex_environment())"

# 手动指定TeXLive路径
export TEXLIVE_PATH="/usr/local/texlive/2024/bin/universal-darwin"
```

**2. API连接问题**
```bash
# 测试API连接
python -c "from src.api.qwen_client import QwenAPIClient; print(QwenAPIClient().test_connection())"

# 检查网络和密钥
curl -H "Authorization: Bearer $DASHSCOPE_API_KEY" https://dashscope.aliyuncs.com/compatible-mode/v1/models
```

**3. PDF解析问题**
```bash
# 检查PDF文件完整性
python -c "from src.parsers.pdf_parser import PDFParser; PDFParser().parse('your_paper.pdf')"

# 尝试不同的解析策略
# 在Web界面启用调试模式查看详细信息
```

**🆕 4. 多媒体生成问题**
```bash
# 检查TTS环境
python -c "from src.multimedia.tts_generator import create_tts_generator; tts=create_tts_generator(); print(tts.test_engines())"

# 检查FFmpeg安装
python -c "from src.multimedia.ffmpeg_wrapper import FFmpegWrapper; print(FFmpegWrapper().verify_installation())"

# 测试视频生成环境
python run_test.py --test-feature video
```

### 日志和调试

```bash
# 启用详细日志
export DEBUG=True
python run_test.py --debug

# 查看编译日志
ls -la output/*.log

# 生成调试报告
python tests/test_end_to_end.py --debug --report-file debug_report.md
```

---

## 🛣️ 发展路线图

### v0.3.2 - 多媒体扩展 ✅ **已完成**
- ✅ **TTS音频生成** - 多引擎支持（Edge-TTS + gTTS）
- ✅ **视频自动合成** - 幻灯片+音频→演示视频，音画同步
- ✅ **🆕 Streamlit前端集成** - 720p@30fps视频生成，完整用户体验
- ✅ **🆕 智能配置界面** - 渐进式设置，预留扩展选项
- ✅ **🆕 8阶段处理流程** - 完整多媒体生成工作流程

### v0.3.3 - 扩展功能 (计划中)
- 📊 **学术海报生成** - 从论文生成会议海报（LaTeX Beamerposter）
- 📱 **移动端优化** - 响应式设计和移动端支持
- 🌍 **多语言TTS** - 中英文混合演讲支持
- 📺 **高级视频效果** - 字幕支持，动画效果

### v0.4.0 - 格式扩展 (计划中)
- 📝 **Word文档支持** - .docx文件直接处理
- 📑 **LaTeX源文件处理** - 直接处理.tex源码
- 🌐 **在线论文获取** - arXiv、Google Scholar集成
- 🔄 **多格式输出** - PowerPoint、Google Slides等

### v1.0.0 - 生产就绪 (长期目标)
- ☁️ **云端部署** - Docker容器化和云原生支持
- 🏢 **企业级功能** - 用户管理、权限控制、批量处理
- 🌍 **多语言支持** - 界面和内容的国际化
- 🔧 **插件系统** - 可扩展的第三方集成

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

### 开发环境搭建
```bash
# Fork并克隆项目
git clone https://github.com/your-username/Paper2Meeting.git
cd Paper2Meeting

# 创建开发分支
git checkout -b feature/your-feature-name

# 安装开发依赖
pip install -r requirements.txt
pip install -e .

# 运行测试
python tests/test_end_to_end.py --debug
```

### 代码规范
- 遵循PEP 8代码风格
- 添加类型注解和文档字符串
- 编写单元测试和集成测试
- 更新相关文档

### 提交流程
1. 确保所有测试通过
2. 更新docs/中的相关文档
3. 提交Pull Request
4. 等待代码审查和合并

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

---

## 🙏 致谢

- **gpt_academic** - PDF解析和LaTeX处理技术参考
- **PPTAgent** - 编辑式生成方法启发
- **Paper2Poster** - 多智能体架构设计参考
- **通义千问** - 优秀的LLM API服务支持

---

## 📞 联系方式

- **项目主页**: https://github.com/your-username/Paper2Meeting
- **问题反馈**: https://github.com/your-username/Paper2Meeting/issues
- **讨论交流**: https://github.com/your-username/Paper2Meeting/discussions

---

<div align="center">

**⭐ 如果这个项目对您有帮助，请给我们一个Star！⭐**

[![GitHub stars](https://img.shields.io/github/stars/your-username/Paper2Meeting.svg?style=social&label=Star)](https://github.com/your-username/Paper2Meeting)
[![GitHub forks](https://img.shields.io/github/forks/your-username/Paper2Meeting.svg?style=social&label=Fork)](https://github.com/your-username/Paper2Meeting)

</div> 