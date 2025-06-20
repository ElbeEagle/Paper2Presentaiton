# Paper2Meeting API 参考文档

> **重要更新**: v0.3.2 完成了完整的多媒体演示系统，包含TTS音频、视频合成和Streamlit前端集成

> 版本：v0.3.2 Phase 3 Complete  
> 最后更新：2025-06-19

## 📚 概述

本文档提供Paper2Meeting项目所有核心模块的API参考，包括类、方法、参数和使用示例。

## 🏗️ 模块架构

```
src/
├── parsers/          # 文档解析模块
├── api/              # 外部API集成
├── generators/       # 内容生成模块
├── compilers/        # 编译器模块
├── multimedia/       # 🆕 多媒体处理模块
└── templates/        # 模板系统
```

---

## 📄 PDF解析器 (PDFParser)

### 导入
```python
from src.parsers.pdf_parser import PDFParser, PDFContent
```

### 初始化
```python
parser = PDFParser()
```

### 主要方法

#### `parse(file_path: str) -> PDFContent`
解析PDF文档并返回结构化内容。

**参数：**
- `file_path` (str): PDF文件路径

**返回：**
- `PDFContent`: 包含解析结果的数据类

**示例：**
```python
# 基础使用
parser = PDFParser()
content = parser.parse("research_paper.pdf")

# 访问解析结果
print(f"标题: {content.title}")
print(f"摘要: {content.abstract}")
print(f"章节数: {len(content.sections)}")
print(f"图表数: {len(content.figures)}")
```

### PDFContent 数据结构

```python
@dataclass
class PDFContent:
    text: str                    # 完整文本内容
    title: str                   # 论文标题
    abstract: str                # 摘要
    sections: Dict[str, str]     # 章节内容 {标题: 内容}
    figures: List[Dict]          # 图表信息
    tables: List[Dict]           # 表格信息
    references: str              # 参考文献
    metadata: Dict               # 元数据
```

---

## 🤖 AI客户端 (QwenAPIClient)

### 导入
```python
from src.api.qwen_client import QwenAPIClient, QwenResponse
```

### 初始化
```python
# 使用环境变量中的API密钥
client = QwenAPIClient()

# 指定API密钥和模型
client = QwenAPIClient(api_key="your_api_key", model="qwen3-14b")
```

### 主要方法

#### `generate_text(prompt: str, system_prompt: str = "", **kwargs) -> QwenResponse`
生成文本内容。

**参数：**
- `prompt` (str): 用户输入提示
- `system_prompt` (str, 可选): 系统提示
- `**kwargs`: 其他参数（temperature, max_tokens等）

**示例：**
```python
client = QwenAPIClient()
response = client.generate_text(
    prompt="请总结这篇论文的主要贡献",
    system_prompt="你是一个学术写作专家",
    temperature=0.3,
    max_tokens=1000
)
print(response.content)
```

#### `generate_slide_content(paper_content: str, slide_type: str = "content") -> str`
为幻灯片生成优化内容。

**参数：**
- `paper_content` (str): 论文内容
- `slide_type` (str): 幻灯片类型 ("content", "abstract", "presentation_script")

**示例：**
```python
# 生成摘要幻灯片
abstract_slide = client.generate_slide_content(
    paper_content=content.abstract,
    slide_type="abstract"
)

# 生成演讲稿
script = client.generate_slide_content(
    paper_content=slide_content,
    slide_type="presentation_script"
)
```

#### `improve_latex_content(latex_content: str, context: str = "") -> str`
优化LaTeX内容表达。

**参数：**
- `latex_content` (str): 原始LaTeX内容
- `context` (str, 可选): 上下文信息

---

## 🎭 演示协调器 (PresentationOrchestrator)

### 概述
**PresentationOrchestrator** 是 v0.3.2 新增的演示生成总协调器，负责编排完整的多媒体演示生成工作流程：
- 📊 Beamer幻灯片生成
- 📝 演讲稿生成  
- 🔊 TTS音频生成
- 🎬 视频合成

### 导入
```python
from src.orchestrators.presentation_orchestrator import (
    PresentationOrchestrator, 
    PresentationGenerationConfig,
    CompletePresentationResult
)
```

### 初始化
```python
# 使用默认配置
orchestrator = PresentationOrchestrator()

# 指定API密钥和TeXLive路径
orchestrator = PresentationOrchestrator(
    qwen_api_key="your_api_key",
    texlive_path="/usr/local/texlive/2025/bin/universal-darwin"
)
```

### 主要方法

#### `generate_complete_presentation(pdf_content: PDFContent, config: PresentationGenerationConfig) -> CompletePresentationResult`
生成完整的多媒体演示。

**参数：**
- `pdf_content` (PDFContent): 解析后的PDF内容
- `config` (PresentationGenerationConfig): 生成配置

**示例：**
```python
from src.parsers.pdf_parser import PDFParser

# 解析PDF
parser = PDFParser()
pdf_content = parser.parse("paper.pdf")

# 创建配置
config = PresentationGenerationConfig(
    max_slides=12,
    output_dir="./output",
    optimize_content=True,
    compile_latex=True,
    generate_script=True,   # 生成演讲稿
    generate_audio=True,    # 生成TTS音频
    generate_video=False,   # 生成演示视频
    tts_engine="edge",
    audio_quality="high"
)

# 生成完整演示
orchestrator = PresentationOrchestrator()
result = orchestrator.generate_complete_presentation(pdf_content, config)

# 检查结果
if result.success:
    print("演示生成成功!")
    if result.beamer_result:
        print(f"幻灯片: {len(result.beamer_result.slides)}张")
    if result.script_result:
        print(f"演讲稿: {len(result.script_result.segments)}个片段")
    if result.audio_result:
        print(f"音频: {result.audio_result.total_duration:.1f}秒")
    if result.video_result:
        print(f"视频: {result.video_result.video_path}")
else:
    print(f"生成失败: {result.error_message}")
```

### PresentationGenerationConfig 配置

```python
@dataclass
class PresentationGenerationConfig:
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
```

### CompletePresentationResult 结果

```python
@dataclass  
class CompletePresentationResult:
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
```

---

## 📝 演讲稿生成器 (ScriptGenerator)

### 导入
```python
from src.generators.script_generator import ScriptGenerator, ScriptSegment, ScriptGenerationResult
```

### 初始化
```python
# 使用默认配置
script_gen = ScriptGenerator()

# 指定API密钥
script_gen = ScriptGenerator(qwen_api_key="your_api_key")
```

### 主要方法

#### `generate_presentation_script(slides: List[SlideContent]) -> ScriptGenerationResult`
生成完整的演示演讲稿。

**参数：**
- `slides` (List[SlideContent]): 幻灯片列表

**示例：**
```python
script_gen = ScriptGenerator()
result = script_gen.generate_presentation_script(slides)

if result.success:
    print(f"演讲稿生成成功: {len(result.segments)}个片段")
    print(f"总时长: {result.total_estimated_duration:.1f}秒")
    
    for segment in result.segments:
        print(f"幻灯片 {segment.slide_index + 1}: {segment.slide_title}")
        print(f"演讲稿: {segment.script[:100]}...")
        print(f"估算时长: {segment.estimated_duration:.1f}秒")
else:
    print(f"生成失败: {result.error_message}")
```

---

## 📊 增强型Beamer生成器 (EnhancedBeamerGenerator)

### 概述
**EnhancedBeamerGenerator** 专注于高质量的学术演示幻灯片生成，集成LLM智能优化和LaTeX自动编译功能。

> **注意**: 从 v0.3.2 开始，多媒体功能已移至 `PresentationOrchestrator`。本生成器专注于Beamer幻灯片的核心功能。

### 导入
```python
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator, EnhancedGenerationResult
```

### 初始化
```python
# 使用默认配置
generator = EnhancedBeamerGenerator()

# 指定API密钥和TeXLive路径
generator = EnhancedBeamerGenerator(
    qwen_api_key="your_api_key",
    texlive_path="/usr/local/texlive/2025/bin/universal-darwin"
)
```

### 主要方法

#### `generate_presentation(pdf_content: PDFContent, **kwargs) -> EnhancedGenerationResult`
生成完整的Beamer演示文稿。

**参数：**
- `pdf_content` (PDFContent): 解析后的PDF内容
- `max_slides` (int, 可选): 最大幻灯片数量
- `output_dir` (str, 可选): 输出目录
- `optimize_content` (bool): 是否使用LLM优化内容 (默认True)
- `compile_latex` (bool): 是否自动编译LaTeX (默认True)

**示例：**
```python
# Beamer幻灯片生成流程
parser = PDFParser()
generator = EnhancedBeamerGenerator()

# 解析PDF
pdf_content = parser.parse("paper.pdf")

# 生成Beamer演示文稿
result = generator.generate_presentation(
    pdf_content=pdf_content,
    max_slides=15,
    output_dir="./output",
    optimize_content=True,
    compile_latex=True
)

# 检查结果
if result.compile_result and result.compile_result.success:
    print(f"PDF生成成功: {result.compile_result.pdf_path}")
    print(f"幻灯片数量: {len(result.slides)}")
    print(f"LLM优化: {'已应用' if result.optimization_applied else '未应用'}")
else:
    print("生成失败，查看警告信息:", result.warnings)
```



#### `validate_environment() -> Dict[str, Any]`
验证生成环境。

**返回：**
- `Dict[str, Any]`: 环境验证结果

### EnhancedGenerationResult 数据结构

```python
@dataclass
class EnhancedGenerationResult:
    latex_code: str                     # 生成的LaTeX代码
    slides: List[SlideContent]          # 幻灯片列表
    compile_result: Optional[CompileResult]  # 编译结果
    optimization_applied: bool          # 是否应用了优化
    generation_time: float              # 生成时间
    warnings: List[str]                 # 警告信息
```

---

## 🔧 LaTeX编译器 (LaTeXCompiler)

### 导入
```python
from src.compilers.latex_compiler import LaTeXCompiler, CompileResult
```

### 初始化
```python
# 自动检测TeXLive
compiler = LaTeXCompiler()

# 指定TeXLive路径
compiler = LaTeXCompiler(texlive_path="/usr/local/texlive/2025/bin/universal-darwin")
```

### 主要方法

#### `compile_beamer(tex_file_path: str, output_dir: Optional[str] = None) -> CompileResult`
编译Beamer文档。

**参数：**
- `tex_file_path` (str): LaTeX文件路径
- `output_dir` (str, 可选): 输出目录

**示例：**
```python
compiler = LaTeXCompiler()

# 编译LaTeX文件
result = compiler.compile_beamer("slides.tex", output_dir="./output")

if result.success:
    print(f"编译成功: {result.pdf_path}")
    print(f"编译时间: {result.compile_time:.2f}秒")
else:
    print(f"编译失败: {result.error_message}")
    print("详细日志:", result.log_content)
```

#### `validate_latex_environment() -> Dict[str, Any]`
验证LaTeX环境。

**返回：**
- `Dict[str, Any]`: 环境验证结果

### CompileResult 数据结构

```python
@dataclass
class CompileResult:
    success: bool                # 编译是否成功
    pdf_path: Optional[str]      # 生成的PDF路径
    log_content: str             # 编译日志
    error_message: str           # 错误信息
    compile_time: float          # 编译时间
    warnings: List[str]          # 警告信息
```

---

## 🔊 TTS音频生成器 (TTSGenerator)

### 导入
```python
from src.multimedia.tts_generator import create_tts_generator, TTSGenerator, ScriptSegment, TTSConfig
from src.multimedia.audio_processor import AudioProcessor
```

### 初始化
```python
# 使用默认配置
tts = create_tts_generator()

# 使用自定义配置
config = TTSConfig(
    preferred_engine="edge",
    voice="en-US-AriaNeural",
    rate="+10%",
    academic_pronunciation=True
)
tts = TTSGenerator(config)
```

### 主要方法

#### `generate_presentation_audio(scripts: List[ScriptSegment], output_dir: str) -> AudioGenerationResult`
为演示文稿生成音频。

**参数：**
- `scripts` (List[ScriptSegment]): 演讲稿片段列表
- `output_dir` (str): 输出目录

**返回：**
- `AudioGenerationResult`: 音频生成结果

**示例：**
```python
from src.multimedia.tts_generator import create_tts_generator, ScriptSegment

# 创建TTS生成器
tts = create_tts_generator()

# 准备演讲稿
scripts = [
    ScriptSegment(
        content="Welcome to our presentation about attention mechanisms.",
        slide_index=0,
        slide_title="Introduction",
        estimated_duration=8.0
    ),
    ScriptSegment(
        content="The transformer architecture revolutionized NLP.",
        slide_index=1,
        slide_title="Background", 
        estimated_duration=10.0
    )
]

# 生成音频
result = tts.generate_presentation_audio(scripts, output_dir="./output")

print(f"音频文件: {result.audio_file}")
print(f"总时长: {result.total_duration:.1f}秒")
print(f"使用引擎: {result.engine_used}")
```

#### `test_engines() -> Dict[str, bool]`
测试TTS引擎可用性。

**返回：**
- `Dict[str, bool]`: 引擎名称到可用性的映射

#### `estimate_speech_duration(text: str, wpm: int = 150) -> float`
估算语音时长。

**参数：**
- `text` (str): 要转换的文本
- `wpm` (int): 每分钟单词数

**返回：**
- `float`: 估算时长（秒）

### ScriptSegment 数据结构
```python
@dataclass
class ScriptSegment:
    content: str              # 演讲内容
    slide_index: int          # 幻灯片索引
    slide_title: str          # 幻灯片标题
    estimated_duration: float # 预估时长(秒)
    slide_type: str = "content" # 幻灯片类型
```

### AudioGenerationResult 数据结构
```python
@dataclass 
class AudioGenerationResult:
    audio_file: str                    # 最终音频文件路径
    segments: List[AudioSegmentInfo]   # 音频片段信息列表
    total_duration: float              # 总时长(秒)
    quality_metrics: AudioQualityMetrics # 质量指标
    engine_used: str                   # 使用的TTS引擎
    generation_time: float             # 生成时间(秒)
    warnings: List[str]                # 警告信息
```

### TTSConfig 配置结构
```python
@dataclass
class TTSConfig:
    # 引擎配置
    preferred_engine: str = "edge"
    fallback_engines: List[str] = ["gtts"]
    
    # 语音配置
    voice: str = "en-US-AriaNeural"
    rate: str = "+0%"      # 语速调整
    pitch: str = "+0Hz"    # 音调调整
    volume: str = "+0%"    # 音量调整
    
    # 输出配置
    audio_format: str = "mp3"
    sample_rate: int = 22050
    bitrate: str = "128k"
    
    # 学术优化
    add_pauses: bool = True
    academic_pronunciation: bool = True
    slide_transition_pause: float = 1.0
```

---

## 🎵 音频处理器 (AudioProcessor)

### 导入
```python
from src.multimedia.audio_processor import AudioProcessor, AudioQualityMetrics
```

### 初始化
```python
# 使用默认配置
processor = AudioProcessor()

# 自定义配置
processor = AudioProcessor(
    target_sample_rate=22050,
    target_bitrate="128k"
)
```

### 主要方法

#### `enhance_quality(audio_file: str, normalize_volume: bool = True, **kwargs) -> str`
增强音频质量。

**参数：**
- `audio_file` (str): 输入音频文件
- `normalize_volume` (bool): 是否音量标准化
- `**kwargs`: 其他增强选项

**返回：**
- `str`: 增强后的音频文件路径

#### `concatenate_audio(audio_files: List[str], crossfade_duration: float = 0.1) -> str`
合并音频文件。

**参数：**
- `audio_files` (List[str]): 音频文件列表
- `crossfade_duration` (float): 交叉淡化时长

**返回：**
- `str`: 合并后的音频文件路径

#### `generate_silence(duration: float, output_path: Optional[str] = None) -> str`
生成静音文件。

**参数：**
- `duration` (float): 静音时长(秒)
- `output_path` (str, 可选): 输出路径

**返回：**
- `str`: 静音文件路径

#### `get_audio_duration(audio_file: str) -> float`
获取音频时长。

**参数：**
- `audio_file` (str): 音频文件路径

**返回：**
- `float`: 音频时长(秒)

### AudioQualityMetrics 数据结构
```python
@dataclass
class AudioQualityMetrics:
    sample_rate: int          # 采样率
    channels: int             # 声道数
    bitrate: str              # 比特率
    duration: float           # 时长
    file_size: int            # 文件大小(字节)
    format: str               # 音频格式
```

---

## 🎨 模板系统

### 基础Beamer模板
```python
from src.templates.base_beamer import BaseBeamerTemplate

template = BaseBeamerTemplate()
latex_code = template.render(slides_data)
```

---

## 🔄 完整工作流示例

### 基础使用流程
```python
from src.parsers.pdf_parser import PDFParser
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
from src.api.qwen_client import QwenAPIClient
from src.compilers.latex_compiler import LaTeXCompiler

# 1. 解析PDF
parser = PDFParser()
pdf_content = parser.parse("research_paper.pdf")

# 2. 生成演示文稿
generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content=pdf_content,
    max_slides=20,
    optimize_content=True,
    compile_latex=True
)

# 3. 检查结果
if result.compile_result and result.compile_result.success:
    print(f"✅ 演示文稿生成成功: {result.compile_result.pdf_path}")
    print(f"📊 生成时间: {result.generation_time:.2f}秒")
    print(f"🤖 AI优化: {'已应用' if result.optimization_applied else '未应用'}")
else:
    print("❌ 生成失败")
    for warning in result.warnings:
        print(f"⚠️  {warning}")
```

### 🆕 多媒体音频生成流程
```python
from src.parsers.pdf_parser import PDFParser
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
from src.multimedia.tts_generator import create_tts_generator

# 1. 解析PDF
parser = PDFParser()
pdf_content = parser.parse("research_paper.pdf")

# 2. 生成带音频的演示文稿
generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content=pdf_content,
    max_slides=15,
    optimize_content=True,
    compile_latex=True,
    generate_audio=True  # 🆕 启用音频生成
)

# 3. 检查结果
if result.compile_result and result.compile_result.success:
    print(f"✅ 演示文稿生成成功: {result.compile_result.pdf_path}")
    
    # 检查音频结果
    if hasattr(result, 'audio_result') and result.audio_result:
        audio_result = result.audio_result
        print(f"🔊 音频生成成功: {audio_result.audio_file}")
        print(f"⏱️ 音频时长: {audio_result.total_duration:.1f}秒")
        print(f"🎤 使用引擎: {audio_result.engine_used}")
    else:
        print("⚠️ 音频生成失败或未启用")
```

### 🆕 独立TTS音频生成
```python
from src.multimedia.tts_generator import create_tts_generator, ScriptSegment, TTSConfig

# 1. 配置TTS
config = TTSConfig(
    preferred_engine="edge",
    voice="en-US-AriaNeural",
    rate="+10%",
    academic_pronunciation=True
)

# 2. 创建TTS生成器
tts = create_tts_generator(config)

# 3. 准备演讲稿
scripts = [
    ScriptSegment(
        content="Welcome to our research presentation on transformer architectures.",
        slide_index=0,
        slide_title="Introduction",
        estimated_duration=8.0
    ),
    ScriptSegment(
        content="The attention mechanism, introduced by Bahdanau et al., revolutionized sequence-to-sequence models.",
        slide_index=1,
        slide_title="Background",
        estimated_duration=12.0
    )
]

# 4. 生成音频
result = tts.generate_presentation_audio(scripts, output_dir="./output")

# 5. 处理结果
if result.audio_file:
    print(f"✅ 音频生成成功: {result.audio_file}")
    print(f"📊 性能统计:")
    print(f"   - 总时长: {result.total_duration:.1f}秒")
    print(f"   - 生成时间: {result.generation_time:.1f}秒") 
    print(f"   - 使用引擎: {result.engine_used}")
    print(f"   - 音频片段: {len(result.segments)}个")
else:
    print("❌ 音频生成失败")
    for warning in result.warnings:
        print(f"⚠️  {warning}")
```

### 高级自定义流程  
```python
# 1. 分步骤处理
parser = PDFParser()
pdf_content = parser.parse("paper.pdf")

# 2. 自定义AI客户端
qwen_client = QwenAPIClient(model="qwen3-14b")

# 3. 手动内容优化
optimized_abstract = qwen_client.generate_slide_content(
    pdf_content.abstract, 
    "abstract"
)

# 4. 生成演示文稿（关闭自动优化）
generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content=pdf_content,
    optimize_content=False,  # 使用自定义优化
    compile_latex=True
)

# 5. 生成演讲稿
script = generator.generate_presentation_script(result.slides)

# 6. 🆕 自定义音频处理
from src.multimedia.tts_generator import create_tts_generator, ScriptSegment
from src.multimedia.audio_processor import AudioProcessor

# 转换演讲稿格式
script_segments = [
    ScriptSegment(
        content=slide.get('script', ''),
        slide_index=i,
        slide_title=slide.get('title', f'Slide {i+1}'),
        estimated_duration=len(slide.get('script', '').split()) / 2.5  # 估算时长
    )
    for i, slide in enumerate(script)
]

# 生成音频
tts = create_tts_generator()
audio_result = tts.generate_presentation_audio(script_segments, "./output")

# 后处理音频
if audio_result.audio_file:
    processor = AudioProcessor()
    enhanced_audio = processor.enhance_quality(
        audio_result.audio_file,
        normalize_volume=True,
        apply_compression=True
    )
    print(f"增强音频: {enhanced_audio}")
```

---

## ⚙️ 配置管理

### 环境变量配置
```bash
# 必需配置
export DASHSCOPE_API_KEY="your_qwen_api_key"

# 可选配置
export QWEN_MODEL="qwen3-14b"
export TEXLIVE_PATH="/usr/local/texlive/2025/bin/universal-darwin"
export MAX_SLIDES="20"
export DEBUG="True"
```

### 配置文件使用
```python
from config import Config, PROJECT_INFO

# 访问配置
print(f"项目名称: {PROJECT_INFO['name']}")
print(f"版本: {PROJECT_INFO['version']}")
print(f"最大幻灯片数: {Config.MAX_SLIDES}")
print(f"输出目录: {Config.OUTPUT_DIR}")
```

---

## 🐛 错误处理

### 常见异常类型
```python
try:
    parser = PDFParser()
    content = parser.parse("nonexistent.pdf")
except FileNotFoundError:
    print("PDF文件不存在")
except ValueError:
    print("不支持的文件格式")
except RuntimeError:
    print("PDF解析失败")

try:
    compiler = LaTeXCompiler()
    result = compiler.compile_beamer("slides.tex")
except RuntimeError:
    print("未找到TeXLive安装")
```

### 结果验证
```python
# 检查API可用性
client = QwenAPIClient()
if client.test_connection():
    print("✅ Qwen API连接正常")

# 检查编译环境
compiler = LaTeXCompiler()
env_info = compiler.validate_latex_environment()
if env_info['latex_available']:
    print("✅ LaTeX环境正常")
```

---

## 🌐 端到端集成系统

### 导入
```python
from test_end_to_end import run_end_to_end_test
from run_test import run_quick_test, run_web_interface
```

### 完整流程测试
```python
# 端到端测试 - 测试所有功能
test_config = {
    'api_key': 'your_qwen_api_key',
    'test_papers': [
        'examples/attention_is_all_you_need.pdf',
        'examples/AI-Empowered.pdf',
        'examples/Critical_Review.pdf'
    ],
    'max_slides': 15,
    'optimize_content': True,
    'compile_latex': True,
    'generate_script': True,
    'debug': True
}

# 运行测试
results = run_end_to_end_test(test_config)

# 检查结果
for paper, result in results.items():
    if result['success']:
        print(f"✅ {paper}: 处理成功")
        print(f"   - 幻灯片数量: {result['slides_count']}")
        print(f"   - 编译状态: {result['compile_status']}")
    else:
        print(f"❌ {paper}: 处理失败 - {result['error']}")
```

### Web界面集成
```python
# 启动Web界面
def start_web_interface():
    """启动Streamlit Web界面"""
    import streamlit as st
    import subprocess
    
    # 方法1：直接运行
    subprocess.run(["streamlit", "run", "app.py"])
    
    # 方法2：编程方式
    from app import main
    main()

# 快速测试模式
def quick_test(paper_path: str):
    """快速测试单个论文"""
    result = run_quick_test(
        paper_path=paper_path,
        api_key=os.getenv('DASHSCOPE_API_KEY'),
        debug=True
    )
    return result
```

---

## 🔧 LaTeX编译高级功能

### Unicode字符处理
```python
from src.compilers.latex_compiler import LaTeXCompiler

compiler = LaTeXCompiler()

# 检测并修复Unicode问题
def fix_unicode_issues(latex_content: str) -> str:
    """修复LaTeX内容中的Unicode问题"""
    fixed_content = compiler._fix_latex_errors(
        content=latex_content,
        log_content="",
        error_message="Unicode characters detected"
    )
    return fixed_content[0]  # 返回修复后的内容

# 示例：处理中文字符
content_with_chinese = "这是中文内容 **粗体** `代码`"
fixed_content = fix_unicode_issues(content_with_chinese)
print(fixed_content)  # 输出清理后的英文内容
```

### 编译器智能选择
```python
# 自动检测需要的编译器
def detect_compiler(tex_file: str) -> str:
    """智能检测所需的LaTeX编译器"""
    compiler = LaTeXCompiler()
    required_compiler = compiler._detect_required_compiler(tex_file)
    
    if required_compiler == "xelatex":
        print("检测到需要XeLaTeX编译器（Unicode字符支持）")
    else:
        print("使用默认pdflatex编译器")
    
    return required_compiler
```

---

## 🤖 AI内容优化高级用法

### 分类型内容生成
```python
from src.api.qwen_client import QwenAPIClient

client = QwenAPIClient()

# 针对不同幻灯片类型的专门优化
slide_types = {
    'title': '标题页内容生成',
    'abstract': '摘要内容优化', 
    'content': '正文内容生成',
    'conclusion': '结论内容生成',
    'presentation_script': '演讲稿生成'
}

def optimize_by_type(content: str, slide_type: str) -> str:
    """根据幻灯片类型进行专门优化"""
    optimized = client.generate_slide_content(
        paper_content=content,
        slide_type=slide_type
    )
    return optimized

# 批量优化
def batch_optimize(contents: List[Tuple[str, str]]) -> List[str]:
    """批量优化多个内容"""
    results = []
    for content, slide_type in contents:
        result = optimize_by_type(content, slide_type)
        results.append(result)
    return results
```

### 演讲稿生成
```python
# 完整的演讲稿生成流程
def generate_full_presentation_script(slides: List[SlideContent]) -> str:
    """生成完整的演讲稿"""
    generator = EnhancedBeamerGenerator()
    
    # 生成每张幻灯片的演讲稿
    script_parts = generator.generate_presentation_script(slides)
    
    # 组装完整演讲稿
    full_script = []
    for i, script_part in enumerate(script_parts, 1):
        full_script.append(f"=== 幻灯片 {i}: {script_part['title']} ===")
        full_script.append(script_part['script'])
        full_script.append("")  # 空行分隔
    
    return "\n".join(full_script)
```

---

## 📊 性能监控和调试

### 性能分析
```python
import time
import psutil
from functools import wraps

def performance_monitor(func):
    """性能监控装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        # 记录开始状态
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss
        
        # 执行函数
        result = func(*args, **kwargs)
        
        # 记录结束状态
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss
        
        # 输出性能指标
        print(f"函数 {func.__name__} 性能统计:")
        print(f"  执行时间: {end_time - start_time:.2f}秒")
        print(f"  内存使用: {(end_memory - start_memory) / 1024 / 1024:.2f}MB")
        
        return result
    return wrapper

# 使用示例
@performance_monitor
def process_paper_with_monitoring(paper_path):
    return process_pdf_enhanced(paper_path, {})
```

### 调试工具
```python
# 详细的调试信息收集
def collect_debug_info(result: dict) -> str:
    """收集详细的调试信息"""
    debug_lines = [
        "=== Paper2Meeting 调试报告 ===",
        f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 处理统计",
        f"- 总处理时间: {result.get('total_time', 0):.2f}秒",
        f"- LLM优化时间: {result.get('optimization_time', 0):.2f}秒",
        f"- LaTeX编译时间: {result.get('compile_time', 0):.2f}秒",
        "",
        "## 内容统计", 
        f"- 输入文本长度: {len(result.get('input_text', ''))：,} 字符",
        f"- 生成LaTeX长度: {len(result.get('latex_code', ''))：,} 字符",
        f"- 幻灯片数量: {result.get('slides_count', 0)} 张",
        "",
        "## 质量指标",
        f"- LLM优化: {'已应用' if result.get('optimization_applied') else '未应用'}",
        f"- 编译成功: {'是' if result.get('compile_success') else '否'}",
        "",
        "## 警告和错误",
    ]
    
    # 添加警告信息
    for warning in result.get('warnings', []):
        debug_lines.append(f"- ⚠️ {warning}")
    
    return "\n".join(debug_lines)
```

---

## 📝 最佳实践

### 1. 资源管理
```python
# 使用上下文管理器处理大文件
import tempfile
import os

with tempfile.TemporaryDirectory() as temp_dir:
    result = generator.generate_presentation(
        pdf_content=content,
        output_dir=temp_dir
    )
    # 处理结果...
```

### 2. 错误处理和日志
```python
import logging
from loguru import logger

# 配置详细日志
logger.add("paper2meeting.log", 
          format="{time} - {level} - {message}",
          level="DEBUG")

def robust_processing(paper_path: str):
    """健壮的处理流程"""
    try:
        # 处理流程
        result = process_paper(paper_path)
        logger.success(f"处理成功: {paper_path}")
        return result
        
    except Exception as e:
        logger.error(f"处理失败: {paper_path}, 错误: {e}")
        # 尝试恢复或降级处理
        return fallback_processing(paper_path)
```

### 3. 配置管理
```python
# 使用环境变量配置
import os
from dotenv import load_dotenv

load_dotenv()  # 加载.env文件

# 推荐的配置方式
config = {
    'api_key': os.getenv('DASHSCOPE_API_KEY'),
    'model': os.getenv('QWEN_MODEL', 'qwen3-14b'),
    'max_slides': int(os.getenv('MAX_SLIDES', '20')),
    'output_dir': os.getenv('OUTPUT_DIR', './output'),
    'debug': os.getenv('DEBUG', 'False').lower() == 'true'
}
```

### 4. 质量保证
```python
def validate_generation_result(result: EnhancedGenerationResult) -> List[str]:
    """验证生成结果的质量"""
    issues = []
    
    # 检查LaTeX语法
    if not result.latex_code or len(result.latex_code) < 100:
        issues.append("LaTeX代码太短或为空")
    
    # 检查幻灯片数量
    if len(result.slides) < 3:
        issues.append("幻灯片数量过少")
    
    # 检查编译结果
    if result.compile_result and not result.compile_result.success:
        issues.append("LaTeX编译失败")
    
    # 检查优化应用
    if not result.optimization_applied and os.getenv('DASHSCOPE_API_KEY'):
        issues.append("LLM优化未应用但API密钥可用")
    
    return issues
```

# 配置日志级别
logger.add("paper2meeting.log", level="INFO")

# 在代码中使用
logger.info("开始处理PDF文件")
logger.warning("LaTeX编译出现警告")
logger.error("API调用失败")
```

### 3. 性能优化
```python
# 批量处理时复用客户端
generator = EnhancedBeamerGenerator()
compiler = LaTeXCompiler()

for pdf_file in pdf_files:
    content = parser.parse(pdf_file)
    result = generator.generate_presentation(content)
    # 处理结果...
```

---

## 🔍 调试工具

### 环境诊断
```python
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator

generator = EnhancedBeamerGenerator()
diagnosis = generator.validate_environment()

print("🔍 环境检查结果:")
print(f"LLM可用: {diagnosis['llm_available']}")
print(f"LaTeX可用: {diagnosis['latex_available']}")
print(f"TeXLive路径: {diagnosis['texlive_path']}")
```

### 详细日志
```python
from config import Config

# 启用调试模式
Config.DEBUG = True
Config.LOG_LEVEL = "DEBUG"

# 运行代码查看详细日志
result = generator.generate_presentation(pdf_content)
```

---

## 🎬 视频生成器 (VideoGenerator)

### 导入
```python
from src.multimedia.video_generator import VideoGenerator, VideoGenerationConfig, VideoGenerationResult
from src.multimedia.image_processor import ImageProcessor
from src.multimedia.ffmpeg_wrapper import FFmpegWrapper
from src.multimedia.video_timeline import VideoTimelineManager, VideoTimeline, TimelineSegment
```

### 初始化
```python
# 使用默认配置
video_gen = VideoGenerator()

# 使用自定义配置
config = VideoGenerationConfig(
    resolution=(1920, 1080),
    fps=30,
    quality='high',
    enable_transitions=True
)
video_gen = VideoGenerator(config)
```

### 主要方法

#### `generate_presentation_video(pdf_slides: str, audio_file: str, timing_info: List[Dict], output_path: str) -> VideoGenerationResult`
生成完整的演示视频。

**参数：**
- `pdf_slides` (str): PDF幻灯片文件路径
- `audio_file` (str): TTS音频文件路径
- `timing_info` (List[Dict]): 音频时间轴信息
- `output_path` (str): 输出视频文件路径

**返回：**
- `VideoGenerationResult`: 视频生成结果

**示例：**
```python
from src.multimedia.video_generator import VideoGenerator

# 创建视频生成器
video_gen = VideoGenerator()

# 准备时间轴信息（来自TTS生成结果）
timing_info = [
    {
        'slide_index': 0,
        'start_time': 0.0,
        'duration': 8.5,
        'audio_file': 'slide_0.mp3'
    },
    {
        'slide_index': 1,
        'start_time': 8.5,
        'duration': 12.3,
        'audio_file': 'slide_1.mp3'
    }
]

# 生成视频
result = video_gen.generate_presentation_video(
    pdf_slides="slides.pdf",
    audio_file="presentation_audio.mp3",
    timing_info=timing_info,
    output_path="presentation_video.mp4"
)

# 检查结果
if result.success:
    print(f"✅ 视频生成成功: {result.video_path}")
    print(f"📊 视频时长: {result.duration:.1f}秒")
    print(f"🎬 分辨率: {result.resolution}")
    print(f"📁 文件大小: {result.file_size / 1024 / 1024:.1f}MB")
else:
    print(f"❌ 视频生成失败: {result.error_message}")
```

#### `validate_environment() -> Dict[str, Any]`
验证视频生成环境。

**返回：**
- `Dict[str, Any]`: 环境验证结果

#### `estimate_processing_time(config: VideoGenerationConfig) -> float`
估算视频生成时间。

**参数：**
- `config` (VideoGenerationConfig): 生成配置

**返回：**
- `float`: 预估处理时间（秒）

### VideoGenerationConfig 配置结构
```python
@dataclass
class VideoGenerationConfig:
    # 视频参数
    resolution: Tuple[int, int] = (1920, 1080)  # 分辨率
    fps: int = 30                               # 帧率
    bitrate: str = "5M"                         # 比特率
    
    # 质量设置
    quality: str = "medium"                     # high/medium/low
    compression_ratio: float = 0.3              # 压缩比
    
    # 转场效果
    enable_transitions: bool = True             # 启用转场
    transition_type: str = "fade"               # 转场类型
    transition_duration: float = 0.3            # 转场时长
    
    # 输出格式
    output_format: str = "mp4"                  # 输出格式
    codec: str = "libx264"                      # 视频编码器
    audio_codec: str = "aac"                    # 音频编码器
    
    # 处理选项
    temp_dir: Optional[str] = None              # 临时目录
    cleanup_temp: bool = True                   # 清理临时文件
```

### VideoGenerationResult 数据结构
```python
@dataclass
class VideoGenerationResult:
    success: bool                          # 生成是否成功
    video_path: Optional[str]              # 生成的视频文件路径
    duration: float                        # 视频时长（秒）
    resolution: Tuple[int, int]            # 视频分辨率
    file_size: int                         # 文件大小（字节）
    
    # 质量指标
    sync_accuracy: float                   # 同步精度（毫秒）
    compression_ratio: float               # 压缩比
    processing_time: float                 # 处理时间（秒）
    
    # 详细信息
    frames_count: int                      # 总帧数
    audio_tracks: int                      # 音轨数量
    video_codec: str                       # 视频编码器
    audio_codec: str                       # 音频编码器
    
    # 错误信息
    error_message: str = ""                # 错误消息
    warnings: List[str] = field(default_factory=list)  # 警告信息
```

---

## 🖼️ 图像处理器 (ImageProcessor)

### 导入
```python
from src.multimedia.image_processor import ImageProcessor, ImageProcessingConfig
```

### 初始化
```python
# 使用默认配置
processor = ImageProcessor()

# 自定义配置
config = ImageProcessingConfig(
    target_resolution=(1920, 1080),
    quality_dpi=300,
    enhance_quality=True
)
processor = ImageProcessor(config)
```

### 主要方法

#### `pdf_to_images(pdf_path: str, output_dir: str) -> List[str]`
将PDF转换为图像序列。

**参数：**
- `pdf_path` (str): PDF文件路径
- `output_dir` (str): 输出目录

**返回：**
- `List[str]`: 生成的图像文件路径列表

**示例：**
```python
from src.multimedia.image_processor import ImageProcessor

# 创建图像处理器
processor = ImageProcessor()

# PDF转图像
image_files = processor.pdf_to_images(
    pdf_path="slides.pdf",
    output_dir="./temp/images"
)

print(f"生成了 {len(image_files)} 张图像:")
for i, img_path in enumerate(image_files):
    print(f"  幻灯片 {i+1}: {img_path}")
```

#### `preprocess_images(image_paths: List[str]) -> List[str]`
批量预处理图像。

**参数：**
- `image_paths` (List[str]): 图像文件路径列表

**返回：**
- `List[str]`: 处理后的图像路径列表

#### `enhance_slide_image(image_path: str, operations: List[str]) -> str`
增强单张幻灯片图像。

**参数：**
- `image_path` (str): 图像文件路径
- `operations` (List[str]): 处理操作列表

**返回：**
- `str`: 增强后的图像路径

**可用操作：**
- `resize_to_aspect_ratio`: 调整到目标宽高比
- `add_padding_if_needed`: 必要时添加填充
- `enhance_contrast`: 增强对比度
- `sharpen_text`: 文本锐化
- `normalize_brightness`: 亮度标准化

#### `get_optimal_dpi(pdf_path: str, page_index: int) -> int`
计算PDF页面的最优DPI。

**参数：**
- `pdf_path` (str): PDF文件路径
- `page_index` (int): 页面索引

**返回：**
- `int`: 最优DPI值

### ImageProcessingConfig 配置结构
```python
@dataclass
class ImageProcessingConfig:
    # 输出设置
    target_resolution: Tuple[int, int] = (1920, 1080)  # 目标分辨率
    quality_dpi: int = 200                              # 质量DPI
    output_format: str = "png"                          # 输出格式
    
    # 质量增强
    enhance_quality: bool = True                        # 启用质量增强
    contrast_factor: float = 1.2                       # 对比度因子
    sharpness_factor: float = 1.1                      # 锐化因子
    
    # 处理选项
    maintain_aspect_ratio: bool = True                  # 保持宽高比
    background_color: str = "white"                     # 背景颜色
    padding_color: str = "white"                        # 填充颜色
```

---

## ⚙️ FFmpeg封装器 (FFmpegWrapper)

### 导入
```python
from src.multimedia.ffmpeg_wrapper import FFmpegWrapper, FFmpegConfig
```

### 初始化
```python
# 自动检测FFmpeg
wrapper = FFmpegWrapper()

# 指定FFmpeg路径
wrapper = FFmpegWrapper(ffmpeg_path="/usr/local/bin/ffmpeg")
```

### 主要方法

#### `verify_installation() -> Dict[str, Any]`
验证FFmpeg安装和功能。

**返回：**
- `Dict[str, Any]`: 验证结果

**示例：**
```python
from src.multimedia.ffmpeg_wrapper import FFmpegWrapper

# 验证FFmpeg
wrapper = FFmpegWrapper()
status = wrapper.verify_installation()

print(f"FFmpeg可用: {status['available']}")
print(f"版本: {status['version']}")
print(f"支持编码器: {status['encoders']}")
```

#### `create_slideshow_video(timeline: VideoTimeline, audio_file: str, output_path: str, **kwargs) -> str`
创建幻灯片视频。

**参数：**
- `timeline` (VideoTimeline): 视频时间轴
- `audio_file` (str): 音频文件路径
- `output_path` (str): 输出视频路径
- `**kwargs`: 其他FFmpeg参数

**返回：**
- `str`: 生成的视频文件路径

#### `validate_sync_accuracy(video_path: str, expected_duration: float) -> Dict[str, Any]`
验证音画同步精度。

**参数：**
- `video_path` (str): 视频文件路径
- `expected_duration` (float): 预期时长

**返回：**
- `Dict[str, Any]`: 同步精度报告

#### `build_ffmpeg_command(timeline: VideoTimeline, audio_file: str, output_path: str, config: FFmpegConfig) -> List[str]`
构建FFmpeg命令。

**参数：**
- `timeline` (VideoTimeline): 视频时间轴
- `audio_file` (str): 音频文件
- `output_path` (str): 输出路径
- `config` (FFmpegConfig): FFmpeg配置

**返回：**
- `List[str]`: FFmpeg命令参数列表

### FFmpegConfig 配置结构
```python
@dataclass
class FFmpegConfig:
    # 编码设置
    video_codec: str = "libx264"           # 视频编码器
    audio_codec: str = "aac"               # 音频编码器
    bitrate: str = "5M"                    # 比特率
    
    # 质量设置
    crf: int = 18                          # 恒定质量因子
    preset: str = "medium"                 # 编码预设
    
    # 输出设置
    fps: int = 30                          # 帧率
    resolution: Tuple[int, int] = (1920, 1080)  # 分辨率
    
    # 音频设置
    audio_bitrate: str = "128k"            # 音频比特率
    audio_sample_rate: int = 44100         # 音频采样率
    
    # 高级选项
    threads: int = 0                       # 编码线程数（0=自动）
    gpu_acceleration: bool = False         # GPU加速
```

---

## ⏱️ 视频时间轴管理器 (VideoTimelineManager)

### 导入
```python
from src.multimedia.video_timeline import VideoTimelineManager, VideoTimeline, TimelineSegment
```

### 初始化
```python
# 创建时间轴管理器
manager = VideoTimelineManager()
```

### 主要方法

#### `create_timeline_from_audio(audio_segments: List[Dict], image_paths: List[str]) -> VideoTimeline`
基于音频创建时间轴。

**参数：**
- `audio_segments` (List[Dict]): 音频片段信息
- `image_paths` (List[str]): 图像文件路径列表

**返回：**
- `VideoTimeline`: 创建的视频时间轴

**示例：**
```python
from src.multimedia.video_timeline import VideoTimelineManager

# 创建管理器
manager = VideoTimelineManager()

# 音频片段信息（来自TTS结果）
audio_segments = [
    {
        'slide_index': 0,
        'start_time': 0.0,
        'duration': 8.5
    },
    {
        'slide_index': 1,
        'start_time': 8.5,
        'duration': 12.3
    }
]

# 图像文件
image_paths = ["slide_0.png", "slide_1.png"]

# 创建时间轴
timeline = manager.create_timeline_from_audio(audio_segments, image_paths)

print(f"时间轴包含 {len(timeline.segments)} 个片段")
print(f"总时长: {timeline.get_total_duration():.1f}秒")
```

#### `create_timeline_fixed_duration(image_paths: List[str], slide_duration: float) -> VideoTimeline`
创建固定时长的时间轴。

**参数：**
- `image_paths` (List[str]): 图像文件路径列表
- `slide_duration` (float): 每张幻灯片显示时长

**返回：**
- `VideoTimeline`: 创建的视频时间轴

### VideoTimeline 时间轴类

#### 主要方法

#### `add_segment(segment: TimelineSegment) -> None`
添加时间轴片段。

#### `validate_timeline() -> bool`
验证时间轴完整性。

#### `adjust_timing(total_duration: float) -> None`
调整时间轴到指定总时长。

#### `export_for_ffmpeg() -> List[Dict[str, Any]]`
导出FFmpeg格式的时间轴。

### TimelineSegment 时间片段

```python
@dataclass
class TimelineSegment:
    start_time: float                      # 开始时间（秒）
    duration: float                        # 持续时间（秒）
    image_path: str                        # 图像文件路径
    transition_type: str = "cut"           # 转场类型
    transition_duration: float = 0.0       # 转场时长（秒）
    
    # 可选属性
    slide_index: int = 0                   # 幻灯片索引
    slide_title: str = ""                  # 幻灯片标题
    
    def get_end_time(self) -> float:
        """获取结束时间"""
        return self.start_time + self.duration
```

**支持的转场类型：**
- `cut`: 直接切换
- `fade`: 淡入淡出
- `dissolve`: 溶解效果
- `slide`: 滑动切换
- `wipe`: 擦除效果

---

## 🔄 集成视频生成示例

### 完整视频生成流程
```python
from src.parsers.pdf_parser import PDFParser
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator

# 1. 解析PDF和生成演示文稿（包含音频）
parser = PDFParser()
pdf_content = parser.parse("research_paper.pdf")

generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content=pdf_content,
    max_slides=15,
    optimize_content=True,
    compile_latex=True,
    generate_audio=True,   # 生成音频
    generate_video=True,   # 🆕 生成视频
    output_dir="./output"
)

# 2. 检查结果
if result.compile_result and result.compile_result.success:
    print(f"✅ PDF幻灯片: {result.compile_result.pdf_path}")
    
    if hasattr(result, 'audio_result') and result.audio_result:
        print(f"🔊 音频文件: {result.audio_result.audio_file}")
        
    if hasattr(result, 'video_result') and result.video_result:
        video_result = result.video_result
        print(f"🎬 视频文件: {video_result.video_path}")
        print(f"📊 视频时长: {video_result.duration:.1f}秒")
        print(f"🎥 分辨率: {video_result.resolution}")
        print(f"📁 文件大小: {video_result.file_size / 1024 / 1024:.1f}MB")
```

### 独立视频生成
```python
from src.multimedia.video_generator import VideoGenerator
from src.multimedia.video_timeline import VideoTimelineManager

# 1. 准备组件
video_gen = VideoGenerator()
timeline_manager = VideoTimelineManager()

# 2. 创建时间轴（基于已有音频）
audio_segments = [
    {'slide_index': 0, 'start_time': 0.0, 'duration': 8.5},
    {'slide_index': 1, 'start_time': 8.5, 'duration': 12.3},
    {'slide_index': 2, 'start_time': 20.8, 'duration': 15.2}
]

image_paths = ["slide_0.png", "slide_1.png", "slide_2.png"]
timeline = timeline_manager.create_timeline_from_audio(audio_segments, image_paths)

# 3. 生成视频
result = video_gen.generate_presentation_video(
    pdf_slides="slides.pdf",
    audio_file="presentation_audio.mp3",
    timing_info=audio_segments,
    output_path="presentation_video.mp4"
)

# 4. 处理结果
if result.success:
    print(f"✅ 视频生成成功!")
    print(f"📊 性能统计:")
    print(f"   - 视频时长: {result.duration:.1f}秒")
    print(f"   - 处理时间: {result.processing_time:.1f}秒")
    print(f"   - 同步精度: {result.sync_accuracy:.1f}ms")
    print(f"   - 压缩比: {result.compression_ratio:.1%}")
```

### 高级自定义配置
```python
from src.multimedia.video_generator import VideoGenerator, VideoGenerationConfig

# 自定义高质量配置
high_quality_config = VideoGenerationConfig(
    resolution=(1920, 1080),
    fps=30,
    bitrate="8M",
    quality="high",
    compression_ratio=0.1,          # 低压缩，高质量
    enable_transitions=True,
    transition_type="fade",
    transition_duration=0.5,
    output_format="mp4",
    codec="libx264",
    cleanup_temp=True
)

# 使用自定义配置
video_gen = VideoGenerator(high_quality_config)
result = video_gen.generate_presentation_video(
    pdf_slides="slides.pdf",
    audio_file="audio.mp3",
    timing_info=timing_info,
    output_path="high_quality_video.mp4"
)
```

---

## 🌐 Streamlit前端API集成

### 完整多媒体生成流程 (v0.3.2 Phase 3)
```python
# Streamlit前端完整集成示例
import streamlit as st
from src.orchestrators.presentation_orchestrator import (
    PresentationOrchestrator, PresentationGenerationConfig
)

# 用户界面配置
def setup_ui_config():
    st.sidebar.subheader("🎬 视频生成设置")
    generate_video = st.sidebar.checkbox(
        "生成演示视频", 
        value=False,
        help="自动生成完整的演示视频（包含幻灯片和音频）"
    )
    
    if generate_video:
        st.sidebar.info("📋 视频设置（默认720p@30fps）")
        slide_duration = st.sidebar.slider(
            "每张幻灯片时长（秒）",
            min_value=15.0,
            max_value=60.0,
            value=30.0,
            step=5.0,
            help="没有音频时的默认显示时长"
        )
        
        include_transitions = st.sidebar.checkbox(
            "包含过渡效果", 
            value=True,
            help="在幻灯片间添加平滑过渡效果"
        )
    
    return generate_video, slide_duration, include_transitions

# 系统状态检查
def check_video_environment():
    """检查视频生成环境"""
    try:
        from src.multimedia.video_generator import VideoGenerator
        video_gen = VideoGenerator()
        validation = video_gen.validate_environment()
        
        if validation.get('ffmpeg_available', False):
            st.success("✅ 视频生成器可用")
            return True
        else:
            st.warning("⚠️ FFmpeg未找到，视频生成不可用")
            return False
    except Exception as e:
        st.warning(f"⚠️ 视频生成器检查失败: {str(e)}")
        return False

# 完整处理流程
def process_with_video(pdf_content, config):
    """完整多媒体处理流程"""
    orchestrator = PresentationOrchestrator()
    
    # 显示8阶段处理流程
    st.markdown("### 🔄 处理流程")
    st.markdown("""
    1. 📄 PDF解析与结构识别
    2. 🤖 LLM内容分析优化
    3. 📊 Beamer幻灯片生成
    4. 🔧 LaTeX自动编译
    5. 🎤 演讲稿生成
    6. 🔊 TTS音频生成 (可选)
    7. 🎬 演示视频生成 (可选)
    8. 📥 结果文件下载
    """)
    
    # 执行生成
    with st.spinner("正在生成完整演示..."):
        result = orchestrator.generate_complete_presentation(pdf_content, config)
    
    return result

# 视频结果展示
def display_video_result(video_result):
    """显示视频生成结果"""
    if video_result and video_result.success:
        with st.expander("🎬 演示视频生成结果"):
            st.success("✅ 视频生成成功")
            
            # 统计信息
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"🎬 总时长: {video_result.duration:.1f}秒")
                st.info(f"📏 分辨率: {video_result.resolution}")
                st.info(f"📄 幻灯片数: {video_result.total_slides}张")
            
            with col2:
                st.info(f"📁 文件大小: {video_result.file_size/1024/1024:.1f}MB")
                st.info(f"⏱️ 生成用时: {video_result.generation_time:.1f}秒")
                st.info(f"🎯 同步精度: {video_result.sync_accuracy_ms:.1f}ms")
            
            # 视频预览
            st.subheader("🎬 视频预览")
            try:
                with open(video_result.video_path, 'rb') as video_file:
                    video_bytes = video_file.read()
                    st.video(video_bytes)
            except Exception as e:
                st.error(f"视频预览失败: {str(e)}")

# 动态下载布局
def setup_download_buttons(result):
    """设置动态下载按钮布局"""
    has_video = result.get('video_result') and result['video_result'].success
    
    if has_video:
        col1, col2, col3, col4, col5 = st.columns(5)
    else:
        col1, col2, col3, col4 = st.columns(4)
    
    # 基础下载按钮
    with col1:
        if result.get('latex_code'):
            st.download_button(
                label="📄 下载LaTeX代码",
                data=result['latex_code'],
                file_name="slides.tex",
                mime="text/plain"
            )
    
    # ... 其他下载按钮
    
    # 视频下载（第5列）
    if has_video:
        with col5:
            try:
                with open(result['video_result'].video_path, 'rb') as video_file:
                    st.download_button(
                        label="🎬 下载视频文件",
                        data=video_file.read(),
                        file_name="presentation_video.mp4",
                        mime="video/mp4"
                    )
            except Exception as e:
                st.error(f"视频下载失败: {str(e)}")

# 完整使用示例
def main():
    """主函数示例"""
    st.title("🎬 Paper2Meeting v0.3.2 - 完整多媒体演示生成")
    
    # 1. 设置界面配置
    generate_video, slide_duration, include_transitions = setup_ui_config()
    
    # 2. 检查系统环境
    if generate_video:
        video_env_ok = check_video_environment()
    
    # 3. PDF上传
    uploaded_file = st.file_uploader("上传PDF论文", type="pdf")
    
    if uploaded_file and st.button("开始完整处理"):
        # 4. 解析PDF
        from src.parsers.pdf_parser import PDFParser
        parser = PDFParser()
        pdf_content = parser.parse(uploaded_file)
        
        # 5. 创建配置
        config = PresentationGenerationConfig(
            max_slides=12,
            optimize_content=True,
            compile_latex=True,
            generate_script=True,
            generate_audio=True,
            generate_video=generate_video,
            slide_duration=slide_duration,
            include_transitions=include_transitions
        )
        
        # 6. 执行处理
        result = process_with_video(pdf_content, config)
        
        # 7. 显示结果
        if result.video_result:
            display_video_result(result.video_result)
        
        # 8. 设置下载
        setup_download_buttons(result)

if __name__ == "__main__":
    main()
```

### 视频生成配置选项 (v0.3.2)
```python
# 前端视频配置
VIDEO_CONFIG = {
    # 基础设置
    'default_resolution': (1280, 720),    # 720p默认
    'default_fps': 30,                    # 30fps默认
    'slide_duration_range': (15, 60),     # 15-60秒范围
    'default_slide_duration': 30,         # 30秒默认
    
    # 用户界面选项
    'enable_transitions': True,           # 默认启用转场
    'show_advanced_options': False,       # 隐藏高级选项
    
    # 预留扩展选项（注释状态）
    'quality_options': ['720p', '1080p', '4K'],
    'fps_options': [24, 30, 60],
    'transition_types': ['fade', 'slide', 'dissolve']
}
```

---

*本API文档会随着项目更新而同步更新。Paper2Meeting v0.3.2已实现完整的多媒体演示生成系统，包含PDF解析、LaTeX幻灯片、TTS音频、视频合成和Streamlit前端集成。如有疑问请查看源代码注释或联系开发团队。* 