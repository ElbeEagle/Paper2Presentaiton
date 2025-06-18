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