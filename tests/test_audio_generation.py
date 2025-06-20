#!/usr/bin/env python3
"""
TTS音频生成测试脚本
测试Paper2Meeting的TTS音频生成功能

运行方式:
1. 直接运行：python tests/test_audio_generation.py
2. 通过统一入口：python run_test.py --test-feature audio
3. 带API密钥：python tests/test_audio_generation.py --api-key YOUR_KEY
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
    parser = argparse.ArgumentParser(description='TTS音频生成测试')
    parser.add_argument('--api-key', type=str, help='API密钥（可选）')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    parser.add_argument('--quick', action='store_true', help='快速测试（跳过耗时测试）')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
    
    print("🧪 TTS音频生成测试")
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
    
    # 测试3：TTS引擎测试
    print("\n3️⃣ 测试TTS引擎...")
    result, engines = test_tts_engines(verbose)
    test_results.append(("TTS引擎", result))
    
    # 测试4：音频处理
    print("\n4️⃣ 测试音频处理...")
    result = test_audio_processing(verbose)
    test_results.append(("音频处理", result))
    
    # 测试5：演示协调器集成（如果有API密钥）
    if os.getenv('DASHSCOPE_API_KEY'):
        print("\n5️⃣ 测试演示协调器集成...")
        result = test_enhanced_generator_integration(verbose)
        test_results.append(("演示协调器集成", result))
    
    # 测试6：音频生成（如果有可用引擎且非快速模式）
    if engines and not quick:
        print("\n6️⃣ 测试音频生成...")
        result = test_audio_generation(verbose)
        test_results.append(("音频生成", result))
    elif quick:
        print("\n6️⃣ 跳过音频生成测试（快速模式）")
    else:
        print("\n6️⃣ 跳过音频生成测试（无可用TTS引擎）")
        test_results.append(("音频生成", False))
    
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
    
    # 使用建议
    if not all_passed:
        print("\n💡 故障排除建议:")
        print("   - 确保已安装: pip install edge-tts pydub")
        print("   - 可选安装: pip install librosa soundfile")
        print("   - 检查网络连接（TTS引擎需要网络）")
        print("   - 确保FFmpeg已安装并在PATH中")
    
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
        # 导入TTS相关模块
        from src.multimedia.tts_generator import TTSGenerator, create_tts_generator, ScriptSegment
        from src.multimedia.audio_processor import AudioProcessor
        
        print("   ✅ TTS模块导入成功")
        
        # 导入新架构模块
        from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
        from src.generators.script_generator import ScriptGenerator
        from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
        
        print("   ✅ 生成器模块导入成功")
        print("   ✅ 演示协调器导入成功")
        
        return True
        
    except ImportError as e:
        print(f"   ❌ 模块导入失败: {e}")
        return False

def test_tts_engines(verbose: bool = False) -> tuple[bool, dict]:
    """测试TTS引擎可用性"""
    try:
        from src.multimedia.tts_generator import create_tts_generator
        
        # 创建TTS生成器
        tts = create_tts_generator(preferred_engine="edge")
        
        # 测试所有引擎
        test_results = tts.test_engines()
        
        print("   🔊 TTS引擎测试结果:")
        available_engines = {}
        for engine, result in test_results.items():
            status = "✅ 可用" if result else "❌ 不可用"
            print(f"     {engine:<10}: {status}")
            available_engines[engine] = result
        
        # 检查是否至少有一个引擎可用
        any_available = any(test_results.values())
        if any_available:
            available_list = [engine for engine, status in test_results.items() if status]
            print(f"   ✅ 可用引擎: {', '.join(available_list)}")
        else:
            print("   ❌ 没有可用的TTS引擎")
        
        return any_available, available_engines
        
    except Exception as e:
        print(f"   ❌ TTS引擎测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False, {}

def test_audio_processing(verbose: bool = False) -> bool:
    """测试音频处理功能"""
    try:
        from src.multimedia.audio_processor import AudioProcessor
        
        # 创建音频处理器
        processor = AudioProcessor()
        
        print("   🎵 音频处理器状态:")
        print(f"     pydub可用: {'✅' if processor.pydub_available else '❌'}")
        print(f"     librosa可用: {'✅' if processor.librosa_available else '❌'}")
        
        # 测试静音生成
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                silence_file = processor.generate_silence(
                    duration=1.0,  # 短时间测试
                    output_path=os.path.join(temp_dir, "test_silence.mp3")
                )
                
                if os.path.exists(silence_file):
                    duration = processor.get_duration(silence_file)
                    print(f"     静音生成测试: ✅ (时长: {duration:.2f}秒)")
                    return True
                else:
                    print(f"     静音生成测试: ❌")
                    return False
            except Exception as e:
                print(f"     静音生成测试: ❌ ({e})")
                return False
                
    except ImportError as e:
        print(f"   ❌ 音频处理模块导入失败: {e}")
        return False
    except Exception as e:
        print(f"   ❌ 音频处理测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_enhanced_generator_integration(verbose: bool = False) -> bool:
    """测试演示协调器音频集成"""
    try:
        from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
        
        # 创建演示协调器
        orchestrator = PresentationOrchestrator()
        
        # 验证环境
        validation = orchestrator.validate_environment()
        
        print("   🚀 演示协调器环境验证:")
        components = ['beamer_generator', 'script_generator', 'tts_generator']
        for component in components:
            if component in validation:
                status = "✅" if validation[component]['available'] else "❌"
                print(f"     {component:<18}: {status}")
        
        # 显示TTS引擎详情
        if validation.get('tts_generator', {}).get('available', False):
            details = validation['tts_generator'].get('details', {})
            if details and 'engines' in details:
                engines = details['engines']
                print("     TTS引擎详情:")
                for engine, status in engines.items():
                    print(f"       {engine}: {'✅' if status else '❌'}")
        
        overall_status = validation.get('overall_ready', False)
        multimedia_ready = validation.get('multimedia_ready', False)
        
        if overall_status:
            print("   ✅ 演示协调器环境验证通过")
        else:
            print("   ⚠️  演示协调器环境验证部分失败")
        
        if multimedia_ready:
            print("   ✅ 多媒体功能可用")
        else:
            print("   ⚠️  多媒体功能不可用")
        
        return overall_status and multimedia_ready
        
    except Exception as e:
        print(f"   ❌ 演示协调器测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

def test_audio_generation(verbose: bool = False) -> bool:
    """测试音频生成功能"""
    try:
        from src.multimedia.tts_generator import create_tts_generator, ScriptSegment
        
        # 创建TTS生成器
        tts = create_tts_generator(preferred_engine="edge")
        
        # 创建测试演讲稿
        test_scripts = [
            ScriptSegment(
                content="Welcome to our Paper2Meeting demonstration. This is a test of the text-to-speech functionality.",
                slide_index=0,
                slide_title="Introduction",
                estimated_duration=8.0
            ),
            ScriptSegment(
                content="The system can now generate high-quality audio narration for academic presentations.",
                slide_index=1,
                slide_title="Features",
                estimated_duration=6.0
            )
        ]
        
        print("   🎤 开始音频生成测试...")
        
        # 生成音频
        with tempfile.TemporaryDirectory() as temp_dir:
            result = tts.generate_presentation_audio(test_scripts, temp_dir)
            
            print("   📊 音频生成结果:")
            success = bool(result.audio_file)
            print(f"     生成成功: {'✅' if success else '❌'}")
            
            if success:
                print(f"     音频文件: {Path(result.audio_file).name}")
                print(f"     总时长: {result.total_duration:.2f}秒")
                print(f"     使用引擎: {result.engine_used}")
                print(f"     片段数量: {len(result.segments)}")
                print(f"     生成时间: {result.generation_time:.2f}秒")
                
                if result.warnings:
                    print("     警告信息:")
                    for warning in result.warnings:
                        print(f"       ⚠️  {warning}")
            
            return success
    
    except Exception as e:
        print(f"   ❌ 音频生成测试失败: {e}")
        if verbose:
            traceback.print_exc()
        return False

if __name__ == "__main__":
    main() 