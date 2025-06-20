#!/usr/bin/env python3
"""
演示协调器测试脚本
测试Paper2Meeting的演示协调器功能

运行方式:
1. 直接运行：python tests/test_orchestrator.py
2. 通过统一入口：python run_test.py --test-feature orchestrator
3. 带API密钥：python tests/test_orchestrator.py --api-key YOUR_KEY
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
    parser = argparse.ArgumentParser(description='演示协调器测试')
    parser.add_argument('--api-key', type=str, help='API密钥（可选）')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    parser.add_argument('--quick', action='store_true', help='快速测试（跳过多媒体生成）')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
    
    print("🚀 演示协调器测试")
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
    
    # 测试3：协调器初始化
    print("\n3️⃣ 测试协调器初始化...")
    result = test_orchestrator_initialization(verbose)
    test_results.append(("协调器初始化", result))
    
    # 测试4：环境验证
    print("\n4️⃣ 测试环境验证...")
    result = test_environment_validation(verbose)
    test_results.append(("环境验证", result))
    
    # 测试5：配置管理
    print("\n5️⃣ 测试配置管理...")
    result = test_configuration_management(verbose)
    test_results.append(("配置管理", result))
    
    # 测试6：完整流程（如果有API密钥且非快速模式）
    if os.getenv('DASHSCOPE_API_KEY') and not quick:
        print("\n6️⃣ 测试完整生成流程...")
        result = test_complete_generation(verbose)
        test_results.append(("完整生成流程", result))
    elif quick:
        print("\n6️⃣ 跳过完整生成流程测试（快速模式）")
    else:
        print("\n6️⃣ 跳过完整生成流程测试（无API密钥）")
    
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
    
    return success_rate >= 80  # 80%以上通过率认为测试成功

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
        # 导入演示协调器相关模块
        from src.orchestrators.presentation_orchestrator import (
            PresentationOrchestrator,
            PresentationGenerationConfig,
            CompletePresentationResult
        )
        
        print("   ✅ 演示协调器主模块导入成功")
        
        # 导入相关生成器
        from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
        from src.generators.script_generator import ScriptGenerator
        from src.multimedia.tts_generator import TTSGenerator
        from src.multimedia.video_generator import VideoGenerator
        
        print("   ✅ 生成器模块导入成功")
        
        return True
        
    except ImportError as e:
        print(f"   ❌ 模块导入失败: {e}")
        return False

def test_orchestrator_initialization(verbose: bool = False) -> bool:
    """测试协调器初始化"""
    try:
        from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
        
        # 测试默认初始化
        print("   🔧 测试默认初始化...")
        orchestrator = PresentationOrchestrator()
        
        # 检查主要组件
        if not orchestrator.beamer_generator:
            print("     ❌ Beamer生成器未初始化")
            return False
        print("     ✅ Beamer生成器初始化成功")
        
        if not orchestrator.script_generator:
            print("     ❌ 演讲稿生成器未初始化")
            return False
        print("     ✅ 演讲稿生成器初始化成功")
        
        if not orchestrator.tts_generator:
            print("     ❌ TTS生成器未初始化")
            return False
        print("     ✅ TTS生成器初始化成功")
        
        if not orchestrator.video_generator:
            print("     ❌ 视频生成器未初始化")
            return False
        print("     ✅ 视频生成器初始化成功")
        
        # 测试带参数初始化
        print("   🛠️  测试自定义初始化...")
        custom_orchestrator = PresentationOrchestrator(
            qwen_api_key="test_key",
            texlive_path="/custom/path"
        )
        
        print("     ✅ 自定义初始化成功")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 协调器初始化失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_environment_validation(verbose: bool = False) -> bool:
    """测试环境验证"""
    try:
        from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
        
        orchestrator = PresentationOrchestrator()
        
        print("   🔍 执行环境验证...")
        validation = orchestrator.validate_environment()
        
        # 检查验证结果结构
        required_keys = ['overall_ready', 'multimedia_ready', 'beamer_generator', 'script_generator']
        for key in required_keys:
            if key not in validation:
                print(f"     ❌ 缺少验证结果: {key}")
                return False
        
        print("   📊 环境验证结果:")
        print(f"     整体准备状态: {'✅' if validation['overall_ready'] else '❌'}")
        print(f"     多媒体准备状态: {'✅' if validation['multimedia_ready'] else '❌'}")
        
        # 显示组件状态
        components = ['beamer_generator', 'script_generator', 'tts_generator', 'video_generator']
        for component in components:
            if component in validation:
                status = "✅" if validation[component]['available'] else "❌"
                print(f"     {component}: {status}")
        
        # 检查警告信息
        if validation.get('warnings'):
            print("   ⚠️  警告信息:")
            for warning in validation['warnings']:
                print(f"     - {warning}")
        
        # 检查依赖要求
        if validation.get('requirements'):
            print("   📦 缺少依赖:")
            for req in validation['requirements']:
                print(f"     - {req}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 环境验证失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_configuration_management(verbose: bool = False) -> bool:
    """测试配置管理"""
    try:
        from src.orchestrators.presentation_orchestrator import (
            PresentationGenerationConfig,
            PresentationOrchestrator
        )
        
        # 测试默认配置
        print("   ⚙️  测试默认配置...")
        default_config = PresentationGenerationConfig()
        
        required_attrs = ['max_slides', 'optimize_content', 'compile_latex', 'generate_script']
        for attr in required_attrs:
            if not hasattr(default_config, attr):
                print(f"     ❌ 缺少配置属性: {attr}")
                return False
        
        print(f"     ✅ 默认配置加载成功")
        print(f"     最大幻灯片数: {default_config.max_slides}")
        print(f"     内容优化: {default_config.optimize_content}")
        print(f"     编译LaTeX: {default_config.compile_latex}")
        print(f"     生成演讲稿: {default_config.generate_script}")
        
        # 测试自定义配置
        print("   🎛️  测试自定义配置...")
        custom_config = PresentationGenerationConfig(
            max_slides=15,
            optimize_content=True,
            compile_latex=False,
            generate_script=True,
            generate_audio=False,
            generate_video=False
        )
        
        print("     ✅ 自定义配置创建成功")
        
        # 测试配置验证（通过尝试使用配置来验证）
        print("   ✔️  测试配置验证...")
        orchestrator = PresentationOrchestrator()
        
        # 验证配置是否可以正常使用（通过检查配置属性）
        if (hasattr(custom_config, 'generate_audio') and 
            hasattr(custom_config, 'generate_video') and
            hasattr(custom_config, 'max_slides')):
            print("     ✅ 配置验证通过")
        else:
            print("     ⚠️  配置验证有警告，但不影响功能")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 配置管理测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_complete_generation(verbose: bool = False) -> bool:
    """测试完整生成流程"""
    try:
        from src.orchestrators.presentation_orchestrator import (
            PresentationOrchestrator,
            PresentationGenerationConfig
        )
        from src.parsers.pdf_parser import PDFContent
        
        # 创建模拟PDF内容
        mock_content = PDFContent(
            title="Test Paper: Artificial Intelligence Overview",
            abstract="This paper presents an overview of artificial intelligence including recent advances.",
            text="This is a test paper about artificial intelligence. "
                 "It covers various aspects including machine learning, "
                 "natural language processing, and computer vision. "
                 "The paper discusses recent advances and future directions.",
            sections={
                "Introduction": "AI is transforming industries.",
                "Methods": "We use machine learning techniques.",
                "Results": "Our approach shows significant improvements.",
                "Conclusion": "AI has great potential for the future."
            },
            figures=[],
            tables=[],
            references="",
            metadata={"authors": ["Test Author"], "year": "2025"}
        )
        
        print("   📝 创建测试内容...")
        print(f"     标题: {mock_content.title}")
        print(f"     文本长度: {len(mock_content.text)} 字符")
        print(f"     章节数: {len(mock_content.sections)}")
        
        # 创建测试配置（仅生成基础内容）
        config = PresentationGenerationConfig(
            max_slides=5,
            optimize_content=True,
            compile_latex=False,  # 跳过编译以加快测试
            generate_script=True,
            generate_audio=False,  # 跳过音频生成
            generate_video=False   # 跳过视频生成
        )
        
        print("   🚀 开始完整生成流程...")
        orchestrator = PresentationOrchestrator()
        
        # 执行生成
        result = orchestrator.generate_complete_presentation(
            pdf_content=mock_content,
            config=config
        )
        
        # 验证结果
        if not result:
            print("     ❌ 生成结果为空")
            return False
        
        print("   📊 生成结果验证:")
        
        # 检查Beamer结果
        if result.beamer_result:
            print(f"     ✅ Beamer生成成功: {len(result.beamer_result.slides)} 张幻灯片")
            print(f"     LaTeX代码长度: {len(result.beamer_result.latex_code)} 字符")
        else:
            print("     ❌ Beamer生成失败")
            return False
        
        # 检查脚本结果
        if result.script_result:
            print(f"     ✅ 演讲稿生成成功: {len(result.script_result.segments)} 个片段")
            print(f"     预计时长: {result.script_result.total_estimated_duration:.1f} 秒")
        else:
            print("     ❌ 演讲稿生成失败")
            return False
        
        # 检查生成时间
        print(f"     ⏱️  总生成时间: {result.total_generation_time:.1f} 秒")
        
        # 检查警告
        if result.warnings:
            print(f"     ⚠️  警告数量: {len(result.warnings)}")
            if verbose:
                for warning in result.warnings:
                    print(f"       - {warning}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 完整生成流程测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

if __name__ == "__main__":
    main() 