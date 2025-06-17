# Paper2Meeting 增强版快速开始指南

## 🚀 概述

Paper2Meeting增强版集成了Qwen API和LaTeX自动编译功能，现在支持：

- ✅ **智能内容优化**: 使用Qwen3-14B模型优化幻灯片内容
- ✅ **自动LaTeX编译**: 自动检测texlive安装并编译PDF
- ✅ **错误自动修复**: 智能修复常见LaTeX编译错误
- ✅ **演讲稿生成**: 为每张幻灯片生成学术演讲稿
- ✅ **环境自动验证**: 自动检测和验证所有依赖环境

## 📋 环境要求

### 必需组件

1. **Python 3.8+**
2. **TeXLive** (用于LaTeX编译)
   - macOS: `brew install texlive`
   - Ubuntu: `sudo apt install texlive-full`
   - Windows: 下载并安装TeXLive

### 可选组件

3. **Qwen API Key** (用于智能优化)
4. **FFmpeg** (未来视频功能需要)

## ⚙️ 安装配置

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 环境变量配置

创建 `.env` 文件：

```bash
# Qwen API配置 (必需，用于内容优化)
DASHSCOPE_API_KEY=your_qwen_api_key_here

# 可选配置
QWEN_MODEL=qwen3-14b
TEXLIVE_PATH=/usr/local/texlive/2024/bin/universal-darwin
MAX_SLIDES=20
SLIDE_DURATION=90
OUTPUT_DIR=./output
```

### 3. API Key获取

访问 [阿里云百炼平台](https://dashscope.aliyuncs.com/) 获取Qwen API Key。

## 🔧 系统测试

运行综合测试验证所有功能：

```bash
python test_enhanced_system.py
```

测试将检查：
- ✅ 配置文件
- ✅ Qwen API连接
- ✅ LaTeX环境
- ✅ PDF解析器
- ✅ 增强生成器
- ✅ 端到端流程

## 📖 使用方法

### 方式1: Python脚本使用

```python
from src.parsers.pdf_parser import PDFParser
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator

# 1. 解析PDF
parser = PDFParser()
pdf_content = parser.parse("your_paper.pdf")

# 2. 生成增强演示文稿
generator = EnhancedBeamerGenerator()
result = generator.generate_presentation(
    pdf_content,
    max_slides=15,
    optimize_content=True,  # 启用LLM优化
    compile_latex=True      # 自动编译LaTeX
)

# 3. 查看结果
print(f"生成时间: {result.generation_time:.2f}秒")
print(f"幻灯片数量: {len(result.slides)}")
print(f"编译成功: {result.compile_result.success if result.compile_result else False}")

if result.compile_result and result.compile_result.success:
    print(f"PDF输出: {result.compile_result.pdf_path}")
```

### 方式2: Streamlit界面

```bash
streamlit run app.py
```

注意：Streamlit界面将在后续版本中集成增强功能。

## 🎯 核心功能详解

### 1. 智能内容优化

增强生成器使用Qwen3-14B模型优化：

- **摘要优化**: 提取核心观点，突出创新点
- **内容简化**: 将复杂概念转换为易懂的表达
- **结构优化**: 改善幻灯片的逻辑结构

```python
# 单独使用内容优化
from src.api.qwen_client import QwenAPIClient

client = QwenAPIClient()
optimized_content = client.generate_slide_content(
    "原始论文内容...", 
    slide_type="abstract"  # 或 "content", "presentation_script"
)
```

### 2. LaTeX自动编译

自动检测编译器并处理常见错误：

```python
from src.compilers.latex_compiler import LaTeXCompiler

compiler = LaTeXCompiler()

# 编译LaTeX文件
result = compiler.compile_beamer("slides.tex", "output/")

if result.success:
    print(f"PDF生成成功: {result.pdf_path}")
else:
    print(f"编译失败: {result.error_message}")
```

### 3. 演讲稿生成

为每张幻灯片生成学术演讲稿：

```python
# 生成演讲稿
scripts = generator.generate_presentation_script(result.slides)

for script in scripts:
    print(f"幻灯片 {script['slide_index']}: {script['slide_title']}")
    print(f"预估时长: {script['estimated_duration']}秒")
    print(f"演讲稿: {script['script'][:200]}...")
```

## 🛠️ 高级配置

### 1. 自定义生成器配置

```python
generator = EnhancedBeamerGenerator()

# 修改配置
generator.set_generation_config(
    max_slides=25,
    enable_optimization=True,
    auto_compile=True
)
```

### 2. 指定TeXLive路径

```python
# 手动指定TeXLive路径
generator = EnhancedBeamerGenerator(
    texlive_path="/custom/path/to/texlive/bin"
)
```

### 3. 环境验证

```python
# 验证所有环境
validation = generator.validate_environment()

print(f"Qwen API: {validation['qwen_api']['available']}")
print(f"LaTeX编译器: {validation['latex_compiler']['available']}")
print(f"整体状态: {validation['overall_status']}")
```

## 📊 输出文件说明

生成的文件将保存在 `output/` 目录：

```
output/
├── generated_slides.tex    # LaTeX源代码
├── generated_slides.pdf    # 编译生成的PDF (如果编译成功)
├── generated_slides.aux    # LaTeX辅助文件
├── generated_slides.log    # 编译日志
└── test_generated_slides.tex  # 测试生成的文件
```

## ⚠️ 常见问题

### 1. Qwen API连接失败

**问题**: `API key is required`
**解决**: 检查 `.env` 文件中的 `DASHSCOPE_API_KEY` 配置

**问题**: `API调用失败`
**解决**: 检查网络连接和API key有效性

### 2. LaTeX编译失败

**问题**: `未找到TeXLive安装`
**解决**: 
- 安装TeXLive: `brew install texlive` (macOS)
- 或手动指定路径: `TEXLIVE_PATH=/path/to/texlive/bin`

**问题**: `编译错误`
**解决**: 
- 系统会自动尝试修复常见错误
- 查看编译日志了解详细错误信息

### 3. PDF解析问题

**问题**: `PDF文件解析失败`
**解决**: 
- 确保PDF文件是文本型（非扫描版）
- 检查PDF文件是否损坏

## 🔄 工作流程图

```
PDF论文 → PDF解析器 → 基础幻灯片生成 → LLM内容优化 → LaTeX代码生成 → 自动编译 → PDF幻灯片
                ↓                      ↓                 ↓              ↓
            结构化内容           优化后的内容        LaTeX源码        最终PDF
```

## 📝 开发状态

- [x] **Phase 1**: Qwen API集成 + LaTeX编译系统
- [x] **基础功能**: PDF解析、内容优化、自动编译
- [x] **测试框架**: 综合测试和环境验证
- [ ] **Phase 2**: TTS音频生成 (计划中)
- [ ] **Phase 3**: 视频合成功能 (计划中)
- [ ] **Phase 4**: Streamlit界面集成 (计划中)

## 🤝 支持

如果遇到问题：

1. 运行 `python test_enhanced_system.py` 进行全面诊断
2. 检查 `output/` 目录中的日志文件
3. 确认所有环境变量配置正确
4. 检查网络连接和API密钥

---

**开始使用**: 复制API Key到 `.env` 文件，然后运行 `python test_enhanced_system.py` 验证环境！ 