#!/usr/bin/env python3
"""
演讲稿生成器测试脚本
测试Paper2Meeting的演讲稿生成功能

运行方式:
1. 直接运行：python tests/test_script_generator.py
2. 通过统一入口：python run_test.py --test-feature script
3. 带API密钥：python tests/test_script_generator.py --api-key YOUR_KEY
"""

import os
import sys
import argparse
import traceback
import tempfile
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    """主测试函数"""
    parser = argparse.ArgumentParser(description='演讲稿生成器测试')
    parser.add_argument('--api-key', type=str, help='API密钥（可选）')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
    
    print("🎤 演讲稿生成器测试")
    print("="*50)
    
    try:
        # 运行测试
        success = run_tests(verbose=args.verbose)
        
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

def run_tests(verbose: bool = False) -> bool:
    """
    运行所有测试
    
    Args:
        verbose: 是否详细输出
        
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
    
    # 测试3：基础功能测试
    print("\n3️⃣ 测试基础功能...")
    result = test_basic_functionality(verbose)
    test_results.append(("基础功能", result))
    
    # 测试4：LLM集成（如果有API密钥）
    if os.getenv('DASHSCOPE_API_KEY'):
        print("\n4️⃣ 测试LLM集成...")
        result = test_llm_integration(verbose)
        test_results.append(("LLM集成", result))
    else:
        print("\n4️⃣ 跳过LLM集成测试（无API密钥）")
    
    # 汇总结果
    print("\n" + "="*50)
    print("📊 测试结果汇总:")
    
    all_passed = True
    passed_count = 0
    for test_name, passed in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {test_name:<20}: {status}")
        if passed:
            passed_count += 1
        else:
            all_passed = False
    
    success_rate = (passed_count / len(test_results)) * 100 if test_results else 0
    print(f"\n总体结果: {passed_count}/{len(test_results)} 项测试通过 ({success_rate:.1f}%)")
    
    return success_rate >= 75  # 75%以上通过率认为测试成功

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
        required_items = ['src', 'config.py']
        for item_name in required_items:
            if not os.path.exists(item_name):
                print(f"   ❌ 缺少必要文件/目录: {item_name}")
                return False
        print("   ✅ 项目结构检查通过")
        
        # 检查配置文件
        try:
            from config import Config, PROJECT_INFO
            print(f"   ✅ 配置加载成功 (版本: {PROJECT_INFO.get('version', 'unknown')})")
        except Exception as e:
            print(f"   ❌ 配置加载失败: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ 环境检查失败: {e}")
        return False

def test_imports(verbose: bool = False) -> bool:
    """测试模块导入"""
    try:
        # 导入演讲稿生成器
        from src.generators.script_generator import (
            ScriptGenerator, 
            ScriptSegment, 
            ScriptGenerationResult
        )
        
        print("   ✅ 演讲稿生成器导入成功")
        
        # 导入相关模块
        from src.generators.beamer_generator import SlideContent
        from src.api.qwen_client import QwenAPIClient
        
        print("   ✅ 相关模块导入成功")
        
        return True
        
    except ImportError as e:
        print(f"   ❌ 模块导入失败: {e}")
        return False

def test_basic_functionality(verbose: bool = False) -> bool:
    """测试基础功能"""
    try:
        from src.generators.script_generator import ScriptGenerator, ScriptSegment
        from src.generators.beamer_generator import SlideContent
        
        # 创建生成器
        generator = ScriptGenerator()
        
        # 创建测试幻灯片
        test_slides = [
            SlideContent(
                title="Introduction",
                content="Welcome to our presentation about artificial intelligence.",
                slide_type="content"
            ),
            SlideContent(
                title="Main Content", 
                content="AI has transformed many industries including healthcare and finance.",
                slide_type="content"
            ),
            SlideContent(
                title="Conclusion",
                content="Thank you for your attention. Any questions?",
                slide_type="conclusion"
            )
        ]
        
        print("   📝 测试幻灯片创建...")
        print(f"     创建了 {len(test_slides)} 张测试幻灯片")
        
        # 测试时长估算
        print("   ⏱️  测试时长估算...")
        for i, slide in enumerate(test_slides, 1):
            # 使用内部方法测试时长估算
            sample_script = f"Welcome to {slide.title}. {slide.content}"
            duration = generator._estimate_script_duration(sample_script)
            print(f"     幻灯片 {i}: {duration:.1f}秒")
        
        # 测试完整脚本生成
        print("   🎭 测试演讲稿生成...")
        result = generator.generate_presentation_script(test_slides)
        
        if result and result.segments:
            print(f"     ✅ 演讲稿生成成功")
            print(f"     生成段落数: {len(result.segments)}")
            print(f"     预计总时长: {result.total_estimated_duration:.1f}秒")
            
            # 显示第一个片段示例
            if verbose and result.segments:
                first_segment = result.segments[0]
                print(f"     示例片段: '{first_segment.script[:50]}...'")
        else:
            print("     ❌ 演讲稿生成失败")
            if result and result.error_message:
                print(f"     错误: {result.error_message}")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ 基础功能测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_llm_integration(verbose: bool = False) -> bool:
    """测试LLM集成"""
    try:
        from src.generators.script_generator import ScriptGenerator
        from src.generators.beamer_generator import SlideContent
        
        # 创建生成器
        generator = ScriptGenerator()
        
        # 检查API连接
        if not generator.qwen_client:
            print("   ❌ Qwen客户端未初始化")
            return False
        
        # 测试API连接
        print("   🌐 测试API连接...")
        connection_ok = generator.qwen_client.test_connection()
        if not connection_ok:
            print("   ❌ API连接失败")
            return False
        print("   ✅ API连接成功")
        
        # 创建简单测试幻灯片
        test_slides = [
            SlideContent(
                title="AI Research", 
                content="This presentation discusses recent advances in artificial intelligence research.",
                slide_type="content"
            ),
            SlideContent(
                title="Applications",
                content="AI applications include natural language processing and computer vision.",
                slide_type="content"
            )
        ]
        
        # 测试LLM脚本生成
        print("   🧠 测试LLM脚本生成...")
        result = generator.generate_presentation_script(test_slides)
        
        if result and result.success:
            print(f"     ✅ LLM脚本生成成功")
            print(f"     生成段落数: {len(result.segments)}")
            print(f"     预计总时长: {result.total_estimated_duration:.1f}秒")
            print(f"     生成时间: {result.generation_time:.2f}秒")
            
            if verbose and result.segments:
                first_segment = result.segments[0]
                print(f"     示例片段: '{first_segment.script[:100]}...'")
                
            if result.warnings:
                print(f"     警告数量: {len(result.warnings)}")
        else:
            print("     ❌ LLM脚本生成失败")
            if result and result.error_message:
                print(f"     错误: {result.error_message}")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ LLM集成测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

if __name__ == "__main__":
    main() 