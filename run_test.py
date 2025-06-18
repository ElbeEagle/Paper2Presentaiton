#!/usr/bin/env python3
"""
Paper2Meeting 快速测试脚本
简化的测试入口，用于快速验证系统功能

使用方法:
1. 基本测试（无LLM优化）：python run_test.py
2. 完整测试（需要API密钥）：python run_test.py --api-key YOUR_KEY
3. 测试单个文件：python run_test.py --paper examples/attention_is_all_you_need.pdf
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
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
        print(f"✅ API密钥已设置")
    
    if args.web:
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

def test_single_paper(paper_path: str):
    """测试单个论文"""
    if not os.path.exists(paper_path):
        print(f"❌ 文件不存在: {paper_path}")
        return
    
    try:
        from src.parsers.pdf_parser import PDFParser
        from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
        
        print(f"🔍 解析PDF: {Path(paper_path).name}")
        parser = PDFParser()
        content = parser.parse(paper_path)
        
        print(f"📊 解析结果:")
        print(f"   - 标题: {content.title}")
        print(f"   - 文本长度: {len(content.text):,} 字符")
        print(f"   - 章节数量: {len(content.sections)}")
        print(f"   - 图表数量: {len(content.figures) + len(content.tables)}")
        
        print(f"\n🎯 生成演示文稿...")
        generator = EnhancedBeamerGenerator()
        result = generator.generate_presentation(
            pdf_content=content,
            max_slides=10,
            optimize_content=bool(os.getenv('DASHSCOPE_API_KEY')),
            compile_latex=True
        )
        
        print(f"✅ 生成成功!")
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
    except ImportError as e:
        print(f"   ❌ 模块导入失败: {e}")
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
        "examples/AI-Empowered_Human_Research_Integrating_Brain_Science_and_Social_Sciences_Insights.pdf",
        "examples/Critical_Review_of_AI-Driven_Human_Research_Intelligence_Integrating_3C_Theory_of_Cognition_Emotion_and_Thinking_in_Human-AI_Interaction.pdf"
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
    print("   - 运行完整测试: python run_test.py --full-test")
    print("   - 启动Web界面: python run_test.py --web")
    print("   - 配置API密钥: python run_test.py --api-key YOUR_KEY --paper examples/attention_is_all_you_need.pdf")

if __name__ == "__main__":
    main() 