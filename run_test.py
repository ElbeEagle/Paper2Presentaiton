#!/usr/bin/env python3
"""
Paper2Meeting 快速测试脚本
简化的测试入口，用于快速验证系统功能

使用方法:
1. 基本测试（无LLM优化）：python run_test.py
2. 完整测试（需要API密钥）：python run_test.py --api-key YOUR_KEY
3. 测试单个文件：python run_test.py --paper examples/attention_is_all_you_need.pdf
4. 测试特定功能：python run_test.py --test-feature audio
5. 运行所有功能测试：python run_test.py --test-all
"""

import os
import sys
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description='Paper2Meeting 快速测试')
    parser.add_argument('--api-key', type=str, help='通义千问API密钥（可选，用于LLM优化）')
    parser.add_argument('--paper', type=str, help='指定单个论文文件测试')
    parser.add_argument('--web', action='store_true', help='启动Web界面')
    parser.add_argument('--full-test', action='store_true', help='运行完整端到端测试')
    
    # 新增：功能测试选项
    parser.add_argument('--test-feature', type=str, help='测试特定功能 (例如: parser, generator, compiler, audio, video, poster)')
    parser.add_argument('--test-all', action='store_true', help='运行所有功能测试')
    parser.add_argument('--list-tests', action='store_true', help='列出所有可用的功能测试')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
        print(f"✅ API密钥已设置")
    
    if args.list_tests:
        # 列出所有可用测试
        list_available_tests()
        
    elif args.test_feature:
        # 运行特定功能测试
        run_feature_test(args.test_feature)
        
    elif args.test_all:
        # 运行所有功能测试
        run_all_tests()
        
    elif args.web:
        # 启动Web界面
        print("🚀 启动Paper2Meeting Web界面...")
        os.system("streamlit run app.py")
        
    elif args.full_test:
        # 运行完整端到端测试
        print("🧪 运行完整端到端测试...")
        cmd = "python tests/test_end_to_end.py"
        if args.api_key:
            cmd += f" --api-key {args.api_key}"
        os.system(cmd)
        
    elif args.paper:
        # 测试单个论文
        print(f"📄 测试单个论文: {args.paper}")
        test_single_paper(args.paper)
        
    else:
        # 默认：运行基本测试
        print("🎯 运行基本功能测试...")
        run_basic_test()

def get_test_mapping():
    """获取功能测试映射表"""
    return {
        # 核心功能测试
        'parser': 'tests/test_pdf_parser.py',
        'generator': 'tests/test_beamer_generator.py',
        'compiler': 'tests/test_latex_compiler.py',
        'api': 'tests/test_qwen_client.py',
        
        # 新架构功能测试  
        'script': 'tests/test_script_generator.py',
        'orchestrator': 'tests/test_orchestrator.py',
        
        # 扩展功能测试
        'audio': 'tests/test_audio_generation.py',
        'video': 'tests/test_video_generation.py',
        'poster': 'tests/test_poster_generation.py',
        'template': 'tests/test_template_system.py',
        
        # 集成测试
        'integration': 'tests/test_integration.py',
        'performance': 'tests/test_performance.py',
        'environment': 'tests/test_environment.py'
    }

def list_available_tests():
    """列出所有可用的功能测试"""
    test_mapping = get_test_mapping()
    
    print("📋 可用的功能测试:")
    print("="*50)
    
    # 按类别分组显示
    core_tests = ['parser', 'generator', 'compiler', 'api']
    architecture_tests = ['script', 'orchestrator']
    extended_tests = ['audio', 'video', 'poster', 'template']
    integration_tests = ['integration', 'performance', 'environment']
    
    print("🔧 核心功能测试:")
    for test_name in core_tests:
        test_file = test_mapping[test_name]
        exists = "✅" if os.path.exists(test_file) else "❌"
        print(f"   {exists} {test_name:<12} - {test_file}")
    
    print("\n🏗️  新架构测试:")
    for test_name in architecture_tests:
        test_file = test_mapping[test_name]
        exists = "✅" if os.path.exists(test_file) else "❌"
        print(f"   {exists} {test_name:<12} - {test_file}")
    
    print("\n🎨 扩展功能测试:")
    for test_name in extended_tests:
        test_file = test_mapping[test_name]
        exists = "✅" if os.path.exists(test_file) else "❌"
        print(f"   {exists} {test_name:<12} - {test_file}")
    
    print("\n🔍 集成测试:")
    for test_name in integration_tests:
        test_file = test_mapping[test_name]
        exists = "✅" if os.path.exists(test_file) else "❌"
        print(f"   {exists} {test_name:<12} - {test_file}")
    
    print("\n💡 使用方法:")
    print("   python run_test.py --test-feature parser")
    print("   python run_test.py --test-all")
    print("   python tests/test_pdf_parser.py  (直接运行)")

def run_feature_test(feature_name: str):
    """运行特定功能测试"""
    test_mapping = get_test_mapping()
    
    if feature_name not in test_mapping:
        print(f"❌ 未找到功能测试: {feature_name}")
        print(f"可用测试: {', '.join(test_mapping.keys())}")
        print("使用 --list-tests 查看详细列表")
        return
    
    test_script = test_mapping[feature_name]
    
    if not os.path.exists(test_script):
        print(f"❌ 测试脚本不存在: {test_script}")
        print(f"💡 请先创建测试脚本，参考: tests/test_template.py")
        return
    
    print(f"🧪 运行 {feature_name} 功能测试...")
    print(f"📄 测试脚本: {test_script}")
    print("-" * 40)
    
    # 构建命令
    cmd = f"python {test_script}"
    
    # 传递API密钥
    if os.getenv('DASHSCOPE_API_KEY'):
        cmd += f" --api-key {os.getenv('DASHSCOPE_API_KEY')}"
    
    # 执行测试
    result = os.system(cmd)
    
    if result == 0:
        print(f"\n✅ {feature_name} 测试完成")
    else:
        print(f"\n❌ {feature_name} 测试失败 (退出码: {result})")

def run_all_tests():
    """运行所有功能测试"""
    test_mapping = get_test_mapping()
    
    print("🧪 运行所有功能测试...")
    print("="*50)
    
    # 按优先级顺序运行测试
    test_order = [
        'environment',    # 首先检查环境
        'parser',         # 核心解析功能
        'api',            # API连接
        'generator',      # 生成器
        'compiler',       # 编译器
        'script',         # 新架构：演讲稿生成器
        'orchestrator',   # 新架构：演示协调器
        'template',       # 模板系统
        'integration',    # 集成测试
        'audio',          # 扩展功能
        'video',
        'poster',
        'performance'     # 性能测试
    ]
    
    passed_tests = []
    failed_tests = []
    skipped_tests = []
    
    for test_name in test_order:
        if test_name not in test_mapping:
            continue
            
        test_script = test_mapping[test_name]
        
        if not os.path.exists(test_script):
            print(f"⏭️  跳过 {test_name}: 测试脚本不存在")
            skipped_tests.append(test_name)
            continue
        
        print(f"\n🔍 测试 {test_name}...")
        
        # 构建命令
        cmd = f"python {test_script}"
        if os.getenv('DASHSCOPE_API_KEY'):
            cmd += f" --api-key {os.getenv('DASHSCOPE_API_KEY')}"
        
        # 执行测试
        result = os.system(cmd)
        
        if result == 0:
            print(f"   ✅ {test_name} 通过")
            passed_tests.append(test_name)
        else:
            print(f"   ❌ {test_name} 失败")
            failed_tests.append(test_name)
    
    # 汇总结果
    print("\n" + "="*50)
    print("📊 测试汇总:")
    print(f"   ✅ 通过: {len(passed_tests)} ({', '.join(passed_tests) if passed_tests else '无'})")
    print(f"   ❌ 失败: {len(failed_tests)} ({', '.join(failed_tests) if failed_tests else '无'})")
    print(f"   ⏭️  跳过: {len(skipped_tests)} ({', '.join(skipped_tests) if skipped_tests else '无'})")
    
    if failed_tests:
        print(f"\n💡 失败的测试可以单独运行进行调试:")
        for test_name in failed_tests:
            print(f"   python run_test.py --test-feature {test_name}")

def test_single_paper(paper_path: str):
    """测试单个论文 - 支持新旧架构"""
    if not os.path.exists(paper_path):
        print(f"❌ 文件不存在: {paper_path}")
        return
    
    try:
        from src.parsers.pdf_parser import PDFParser
        
        print(f"🔍 解析PDF: {Path(paper_path).name}")
        parser = PDFParser()
        content = parser.parse(paper_path)
        
        print(f"📊 解析结果:")
        print(f"   - 标题: {content.title}")
        print(f"   - 文本长度: {len(content.text):,} 字符")
        print(f"   - 章节数量: {len(content.sections)}")
        print(f"   - 图表数量: {len(content.figures) + len(content.tables)}")
        
        # 优先使用新架构（演示协调器）
        try:
            from src.orchestrators.presentation_orchestrator import (
                PresentationOrchestrator, 
                PresentationGenerationConfig
            )
            
            print(f"\n🚀 使用演示协调器生成完整演示...")
            
            # 创建配置
            config = PresentationGenerationConfig(
                max_slides=10,
                optimize_content=bool(os.getenv('DASHSCOPE_API_KEY')),
                compile_latex=True,
                generate_script=True,
                generate_audio=False,  # 快速测试，不生成音频
                generate_video=False   # 快速测试，不生成视频
            )
            
            # 创建协调器
            orchestrator = PresentationOrchestrator()
            
            # 生成完整演示
            result = orchestrator.generate_complete_presentation(
                pdf_content=content,
                config=config
            )
            
            print(f"✅ 演示协调器生成成功!")
            print(f"   - 幻灯片数量: {len(result.beamer_result.slides)}")
            print(f"   - LaTeX代码长度: {len(result.beamer_result.latex_code):,} 字符")
            print(f"   - LLM优化: {'已应用' if result.beamer_result.optimization_applied else '未应用'}")
            
            if result.beamer_result.compile_result and result.beamer_result.compile_result.success:
                print(f"   - PDF编译: ✅ 成功")
                print(f"   - PDF文件: {result.beamer_result.compile_result.pdf_path}")
            else:
                print(f"   - PDF编译: ❌ 失败")
            
            if result.script_result:
                print(f"   - 演讲稿生成: ✅ 成功")
                print(f"   - 演讲稿段落: {len(result.script_result.segments)}")
                print(f"   - 预计时长: {result.script_result.estimated_duration:.1f}秒")
            
            if result.warnings:
                print(f"   - 警告信息: {len(result.warnings)}个")
            
        except ImportError:
            # 回退到旧架构
            print(f"\n⚠️  演示协调器不可用，使用增强Beamer生成器...")
            
            from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
            
            generator = EnhancedBeamerGenerator()
            result = generator.generate_presentation(
                pdf_content=content,
                max_slides=10,
                optimize_content=bool(os.getenv('DASHSCOPE_API_KEY')),
                compile_latex=True
            )
            
            print(f"✅ 增强生成器生成成功!")
            print(f"   - 幻灯片数量: {len(result.slides)}")
            print(f"   - LaTeX代码长度: {len(result.latex_code):,} 字符")
            print(f"   - LLM优化: {'已应用' if result.optimization_applied else '未应用'}")
            
            if result.compile_result and result.compile_result.success:
                print(f"   - PDF编译: ✅ 成功")
                print(f"   - PDF文件: {result.compile_result.pdf_path}")
            else:
                print(f"   - PDF编译: ❌ 失败")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

def run_basic_test():
    """运行基本功能测试"""
    print("🧪 Paper2Meeting 基本功能测试")
    print("="*50)
    
    # 检查环境
    print("🔍 检查运行环境...")
    
    try:
        from src.parsers.pdf_parser import PDFParser
        from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
        from src.compilers.latex_compiler import LaTeXCompiler
        print("   ✅ 核心模块导入成功")
        
        # 检查新架构模块
        try:
            from src.generators.script_generator import ScriptGenerator
            from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
            print("   ✅ 新架构模块导入成功")
        except ImportError as e:
            print(f"   ⚠️  新架构模块导入失败: {e}")
        
    except ImportError as e:
        print(f"   ❌ 核心模块导入失败: {e}")
        return
    
    # 检查LaTeX环境
    try:
        compiler = LaTeXCompiler()
        latex_info = compiler.validate_latex_environment()
        if latex_info.get('latex_available', False):
            print("   ✅ LaTeX环境可用")
        else:
            print("   ⚠️  LaTeX环境未找到")
    except Exception as e:
        print(f"   ⚠️  LaTeX检查失败: {e}")
    
    # 检查API密钥
    if os.getenv('DASHSCOPE_API_KEY'):
        print("   ✅ API密钥已配置")
    else:
        print("   ⚠️  API密钥未配置（将跳过LLM优化）")
    
    # 检查测试文件
    test_papers = [
        "examples/attention_is_all_you_need.pdf",
        "examples/AI-Empowered.pdf",
        "examples/Critical_Review.pdf"
    ]
    
    print("\n📄 检查测试论文...")
    available_papers = []
    for paper in test_papers:
        if os.path.exists(paper):
            available_papers.append(paper)
            print(f"   ✅ {Path(paper).name}")
        else:
            print(f"   ❌ {Path(paper).name} (不存在)")
    
    if not available_papers:
        print("\n❌ 没有找到测试论文文件，请检查examples目录")
        return
    
    # 测试第一个可用的论文
    test_paper = available_papers[0]
    print(f"\n🎯 测试论文: {Path(test_paper).name}")
    test_single_paper(test_paper)
    
    print("\n" + "="*50)
    print("🎉 基本测试完成！")
    print("\n💡 下一步:")
    print("   - 查看功能测试: python run_test.py --list-tests")
    print("   - 测试新架构: python run_test.py --test-feature orchestrator")
    print("   - 测试演讲稿生成: python run_test.py --test-feature script")
    print("   - 测试音频功能: python run_test.py --test-feature audio")
    print("   - 运行所有测试: python run_test.py --test-all")
    print("   - 运行完整测试: python run_test.py --full-test")
    print("   - 启动Web界面: python run_test.py --web")

if __name__ == "__main__":
    main() 