# Paper2Meeting 测试脚本模板指南

> 版本：v0.3.1  
> 最后更新：2024-12-19

## 📋 概述

本文档为Paper2Meeting项目的测试脚本提供标准模板和编写指南，确保所有测试脚本的一致性和规范性。

## 🎯 测试脚本运行方式

### 方式一：直接运行
```bash
python tests/test_pdf_parser.py
python tests/test_audio_generation.py --api-key YOUR_KEY
```

### 方式二：通过run_test.py统一入口
```bash
python run_test.py --test-feature parser
python run_test.py --test-feature audio
python run_test.py --test-all
```

## 📝 标准测试脚本模板

### 基础模板 (`tests/test_template.py`)

```python
#!/usr/bin/env python3
"""
[功能名称]测试脚本
测试Paper2Meeting的[具体功能]模块

运行方式:
1. 直接运行：python tests/test_[module_name].py
2. 通过统一入口：python run_test.py --test-feature [feature_name]
3. 带API密钥：python tests/test_[module_name].py --api-key YOUR_KEY
"""

import os
import sys
import argparse
import traceback
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    """主测试函数"""
    parser = argparse.ArgumentParser(description='[功能名称]测试')
    parser.add_argument('--api-key', type=str, help='API密钥（可选）')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    parser.add_argument('--quick', action='store_true', help='快速测试（跳过耗时测试）')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
    
    print("🧪 [功能名称]测试")
    print("="*50)
    
    try:
        # 运行测试
        success = run_tests(verbose=args.verbose, quick=args.quick)
        
        if success:
            print("\n✅ 所有测试通过!")
            sys.exit(0)
        else:
            print("\n❌ 部分测试失败!")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ 测试执行异常: {e}")
        if args.verbose:
            traceback.print_exc()
        sys.exit(1)

def run_tests(verbose: bool = False, quick: bool = False) -> bool:
    """
    运行所有测试
    
    Args:
        verbose: 是否详细输出
        quick: 是否快速测试
        
    Returns:
        bool: 所有测试是否通过
    """
    test_results = []
    
    print("🔍 开始测试...")
    
    # 测试1：环境检查
    print("\n1️⃣ 测试环境检查...")
    result = test_environment(verbose)
    test_results.append(("环境检查", result))
    
    # 测试2：模块导入
    print("\n2️⃣ 测试模块导入...")
    result = test_imports(verbose)
    test_results.append(("模块导入", result))
    
    # 测试3：基础功能
    print("\n3️⃣ 测试基础功能...")
    result = test_basic_functionality(verbose)
    test_results.append(("基础功能", result))
    
    # 测试4：错误处理（可选）
    if not quick:
        print("\n4️⃣ 测试错误处理...")
        result = test_error_handling(verbose)
        test_results.append(("错误处理", result))
    
    # 汇总结果
    print("\n" + "="*50)
    print("📊 测试结果汇总:")
    
    all_passed = True
    for test_name, passed in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
    
    return all_passed

def test_environment(verbose: bool = False) -> bool:
    """测试运行环境"""
    try:
        # 检查Python版本
        import sys
        if sys.version_info < (3, 8):
            print("   ❌ Python版本要求3.8+")
            return False
        print("   ✅ Python版本检查通过")
        
        # 检查必要目录
        required_dirs = ['src', 'config.py']
        for dir_name in required_dirs:
            if not os.path.exists(dir_name):
                print(f"   ❌ 缺少必要文件/目录: {dir_name}")
                return False
        print("   ✅ 项目结构检查通过")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 环境检查失败: {e}")
        return False

def test_imports(verbose: bool = False) -> bool:
    """测试模块导入"""
    try:
        # 导入要测试的模块
        # from src.module_name import ClassName
        
        print("   ✅ 模块导入成功")
        return True
        
    except ImportError as e:
        print(f"   ❌ 模块导入失败: {e}")
        return False

def test_basic_functionality(verbose: bool = False) -> bool:
    """测试基础功能"""
    try:
        # 实现具体的功能测试
        # 示例：
        # instance = ClassName()
        # result = instance.method()
        # assert result is not None
        
        print("   ✅ 基础功能测试通过")
        return True
        
    except Exception as e:
        print(f"   ❌ 基础功能测试失败: {e}")
        return False

def test_error_handling(verbose: bool = False) -> bool:
    """测试错误处理"""
    try:
        # 测试异常情况的处理
        # 示例：
        # try:
        #     instance.method_with_invalid_input()
        #     return False  # 应该抛出异常
        # except ExpectedException:
        #     pass  # 预期的异常
        
        print("   ✅ 错误处理测试通过")
        return True
        
    except Exception as e:
        print(f"   ❌ 错误处理测试失败: {e}")
        return False

if __name__ == "__main__":
    main()
```

## 🔧 具体功能测试示例

### PDF解析器测试 (`tests/test_pdf_parser.py`)

```python
#!/usr/bin/env python3
"""
PDF解析器测试脚本
测试Paper2Meeting的PDF解析功能

运行方式:
1. 直接运行：python tests/test_pdf_parser.py
2. 通过统一入口：python run_test.py --test-feature parser
"""

import os
import sys
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    parser = argparse.ArgumentParser(description='PDF解析器测试')
    parser.add_argument('--api-key', type=str, help='API密钥（可选）')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    
    args = parser.parse_args()
    
    print("🧪 PDF解析器测试")
    print("="*50)
    
    try:
        from src.parsers.pdf_parser import PDFParser
        
        # 测试PDF解析功能
        parser = PDFParser()
        
        # 查找测试文件
        test_files = [
            "examples/attention_is_all_you_need.pdf",
            # 其他测试文件...
        ]
        
        for test_file in test_files:
            if os.path.exists(test_file):
                print(f"\n📄 测试文件: {Path(test_file).name}")
                content = parser.parse(test_file)
                
                print(f"   ✅ 解析成功")
                print(f"   - 标题: {content.title[:50]}...")
                print(f"   - 文本长度: {len(content.text):,}")
                print(f"   - 章节数: {len(content.sections)}")
                break
        else:
            print("⚠️  未找到测试PDF文件")
        
        print("\n✅ PDF解析器测试通过!")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## 📊 测试脚本规范

### 1. 文件命名规范
- 格式：`test_[module_name].py`
- 示例：`test_pdf_parser.py`, `test_audio_generation.py`

### 2. 必需元素
```python
#!/usr/bin/env python3
"""模块描述"""

import os
import sys
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    # 命令行参数解析
    # 测试执行逻辑

if __name__ == "__main__":
    main()
```

### 3. 统一的命令行参数
- `--api-key`: API密钥（适用于需要LLM的测试）
- `--verbose`, `-v`: 详细输出
- `--quick`: 快速测试模式

### 4. 输出格式规范
- 使用emoji标识状态（✅❌⚠️🧪🔍）
- 使用统一的分隔线格式
- 提供清晰的测试进度和结果

## 🎯 测试类别

### 核心功能测试
- `test_pdf_parser.py` - PDF解析器
- `test_beamer_generator.py` - Beamer生成器
- `test_latex_compiler.py` - LaTeX编译器
- `test_qwen_client.py` - API客户端

### 扩展功能测试
- `test_audio_generation.py` - 音频生成
- `test_video_synthesis.py` - 视频合成
- `test_poster_generation.py` - 海报生成
- `test_template_system.py` - 模板系统

### 集成测试
- `test_integration.py` - 功能集成测试
- `test_performance.py` - 性能测试
- `test_environment.py` - 环境验证测试

## 💡 最佳实践

1. **错误处理**：每个测试都应该有完善的异常处理
2. **清晰输出**：提供清晰的测试进度和结果反馈
3. **模块化**：将测试拆分为独立的函数
4. **文档化**：每个测试函数都应该有docstring
5. **可配置**：支持详细模式和快速模式

---

*参考此模板创建新的测试脚本，确保项目测试的一致性和可维护性。*

# Paper2Meeting 手动测试指南

## 📋 测试概述

本指南提供Paper2Meeting v0.3.2的手动测试步骤，包括最新的视频生成功能(Phase 2)。

## 🔧 测试环境准备

### 必需依赖
```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装FFmpeg（视频功能必需）
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# Windows
# 下载并安装FFmpeg，确保添加到PATH
```

### 可选配置
```bash
# 设置API密钥（可选，用于LLM优化）
export DASHSCOPE_API_KEY="your_qwen_api_key_here"

# 设置Azure Speech API（可选，用于高质量TTS）
export AZURE_SPEECH_KEY="your_azure_speech_key"
export AZURE_SPEECH_REGION="eastus"
```

## 🧪 功能测试步骤

### 1. 环境验证测试

运行环境检查脚本：
```bash
python run_test.py --test-feature environment
```

**期望结果**：
- ✅ Python环境正常
- ✅ 核心依赖包已安装
- ✅ LaTeX环境可用（或提示安装）
- ✅ FFmpeg可用（视频功能）

### 2. 核心功能测试

#### 2.1 PDF解析测试
```bash
python run_test.py --test-feature parser
```

**测试内容**：
- PDF文件读取
- 文本提取
- 结构分析
- 图表识别

#### 2.2 LaTeX生成测试
```bash
python run_test.py --test-feature generator
```

**测试内容**：
- Beamer幻灯片生成
- 模板应用
- 内容格式化

#### 2.3 LaTeX编译测试
```bash
python run_test.py --test-feature compiler
```

**测试内容**：
- LaTeX源码编译
- PDF输出生成
- 错误处理

### 3. 多媒体功能测试 (v0.3.2)

#### 3.1 TTS音频生成测试
```bash
python run_test.py --test-feature audio
```

**测试内容**：
- 多引擎TTS支持
- 音频质量优化
- 时长估算
- 音频合并

#### 3.2 视频生成测试 (Phase 2 新增)
```bash
python run_test.py --test-feature video
```

**测试内容**：
- PDF转图像序列
- 视频时间轴创建
- 音画同步
- FFmpeg视频合成
- 转场效果

**手动验证**：
1. 检查生成的视频文件
2. 播放验证音画同步
3. 检查视频分辨率和质量
4. 验证转场效果

### 4. 端到端集成测试

#### 4.1 完整流程测试（包含视频）
```bash
python run_test.py --full-test
```

**测试流程**：
1. PDF输入 → LaTeX生成 → PDF编译
2. 演讲稿生成 → TTS音频生成
3. PDF转图像 → 视频合成 → 输出验证

#### 4.2 使用示例论文测试
```bash
# 下载或准备测试PDF
python run_test.py --paper examples/sample_paper.pdf
```

## 🎯 具体测试用例

### 测试用例1：基础视频生成
**目标**：验证视频生成的基本功能

**步骤**：
1. 启动Python REPL
```python
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
from src.parsers.pdf_parser import PDFParser

# 初始化组件
generator = EnhancedBeamerGenerator()
parser = PDFParser()

# 解析PDF
pdf_content = parser.parse_pdf("examples/sample_paper.pdf")

# 生成包含视频的完整演示
result = generator.generate_presentation(
    pdf_content=pdf_content,
    generate_audio=True,
    generate_video=True,
    output_dir="./test_output"
)

# 检查结果
print(f"生成成功: {result.compile_result.success}")
print(f"音频结果: {result.audio_result is not None}")
print(f"视频结果: {result.video_result is not None}")

if result.video_result:
    print(f"视频路径: {result.video_result.video_path}")
    print(f"视频时长: {result.video_result.duration:.2f}s")
    print(f"视频大小: {result.video_result.file_size/1024/1024:.1f}MB")
```

**期望结果**：
- PDF解析成功
- LaTeX编译成功
- 音频生成成功
- 视频生成成功
- 输出文件完整

### 测试用例2：视频质量验证
**目标**：验证生成视频的质量

**步骤**：
1. 播放生成的视频文件
2. 检查视觉质量：
   - 幻灯片清晰可见
   - 文字可读
   - 图片完整
3. 检查音频质量：
   - 语音清晰
   - 音量适中
   - 无明显噪音
4. 检查同步质量：
   - 音画同步
   - 切换时机合理
   - 转场效果自然

### 测试用例3：不同配置测试
**目标**：验证不同配置下的视频生成

**参数组合测试**：
```python
# 测试不同分辨率
configs = [
    {"resolution": (1280, 720), "quality": "medium"},
    {"resolution": (1920, 1080), "quality": "high"},
    {"resolution": (1024, 768), "quality": "low"}
]

for config in configs:
    # 测试每种配置
    # ... 代码省略
```

## 📊 性能基准测试

### 基准指标
- **TTS生成速度**: < 2x实时
- **视频合成速度**: < 5x实时  
- **同步精度**: < 50ms
- **文件大小**: < 100MB/10分钟

### 性能测试脚本
```bash
python run_test.py --test-feature performance
```

## 🔍 故障排除

### 常见问题

#### FFmpeg相关错误
```
错误: FFmpeg不可用
解决: 安装FFmpeg并确保在PATH中
验证: ffmpeg -version
```

#### 视频编码失败
```
错误: 视频合成失败
解决: 检查临时目录权限，确保有足够磁盘空间
```

#### 音画不同步
```
错误: 音画同步精度差
解决: 检查音频段时长计算，调整时间轴参数
```

#### 内存不足
```
错误: 视频生成过程中内存不足
解决: 降低视频分辨率或处理较小的PDF文件
```

### 调试工具
```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 检查视频生成器状态
generator.video_generator.validate_environment()

# 检查FFmpeg版本
from src.multimedia.ffmpeg_wrapper import check_ffmpeg_availability
print(check_ffmpeg_availability())
```

## ✅ 验收标准

### 功能验收
- [ ] 所有核心功能测试通过
- [ ] 音频生成功能正常
- [ ] 视频生成功能正常
- [ ] 集成测试通过

### 质量验收
- [ ] 视频分辨率达到配置要求
- [ ] 音频清晰度≥95%
- [ ] 音画同步精度≤50ms
- [ ] 文件大小合理

### 稳定性验收
- [ ] 连续运行多次无错误
- [ ] 异常情况下优雅降级
- [ ] 临时文件正确清理
- [ ] 内存使用稳定

## 📝 测试报告模板

```
测试日期: YYYY-MM-DD
测试版本: Paper2Meeting v0.3.2
测试环境: [OS版本, Python版本, 依赖版本]

核心功能:
- PDF解析: ✅/❌
- LaTeX生成: ✅/❌  
- LaTeX编译: ✅/❌

多媒体功能:
- TTS音频: ✅/❌
- 视频生成: ✅/❌
- 音画同步: ✅/❌

性能指标:
- TTS速度: Xs
- 视频合成速度: Xs
- 同步精度: Xms

问题记录:
1. [问题描述]
2. [解决方案]

结论: [通过/需要修复]
```

---

通过以上测试流程，可以全面验证Paper2Meeting v0.3.2 Phase 2的视频生成功能，确保系统稳定可靠。 