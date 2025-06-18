# Paper2Meeting API 参考文档

> 版本：v0.3.1  
> 最后更新：2024-12-19

## 📚 概述

本文档提供Paper2Meeting项目所有核心模块的API参考，包括类、方法、参数和使用示例。

## 🏗️ 模块架构

```
src/
├── parsers/          # 文档解析模块
├── api/              # 外部API集成
├── generators/       # 内容生成模块
├── compilers/        # 编译器模块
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

## 📊 增强型Beamer生成器 (EnhancedBeamerGenerator)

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
    texlive_path="/usr/local/texlive/2024/bin/universal-darwin"
)
```

### 主要方法

#### `generate_presentation(pdf_content: PDFContent, **kwargs) -> EnhancedGenerationResult`
生成完整的演示文稿。

**参数：**
- `pdf_content` (PDFContent): 解析后的PDF内容
- `max_slides` (int, 可选): 最大幻灯片数量
- `output_dir` (str, 可选): 输出目录
- `optimize_content` (bool): 是否使用LLM优化内容 (默认True)
- `compile_latex` (bool): 是否自动编译LaTeX (默认True)

**示例：**
```python
# 完整的演示文稿生成流程
parser = PDFParser()
generator = EnhancedBeamerGenerator()

# 解析PDF
pdf_content = parser.parse("paper.pdf")

# 生成演示文稿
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
else:
    print("生成失败，查看警告信息:", result.warnings)
```

#### `generate_presentation_script(slides: List[SlideContent]) -> List[Dict[str, Any]]`
为幻灯片生成演讲稿。

**参数：**
- `slides` (List[SlideContent]): 幻灯片列表

**返回：**
- `List[Dict[str, Any]]`: 包含演讲稿的字典列表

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

*本API文档会随着项目更新而同步更新。如有疑问请查看源代码注释或联系开发团队。* 