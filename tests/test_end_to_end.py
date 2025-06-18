#!/usr/bin/env python3
"""
Paper2Meeting 端到端测试脚本
自动测试完整的处理流程：PDF解析 → LLM分析 → Beamer生成 → LaTeX编译

测试论文：
1. attention_is_all_you_need.pdf
2. AI-Empowered.pdf  
3. Critical_Review.pdf

使用方法:
python test_end_to_end.py [--api-key YOUR_API_KEY] [--no-compile] [--debug]
"""

import os
import sys
import time
import argparse
from pathlib import Path
from typing import Dict, Any, List
import traceback

def test_single_paper(paper_path: str, test_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    测试单篇论文的完整处理流程
    
    Args:
        paper_path: 论文文件路径
        test_config: 测试配置
        
    Returns:
        dict: 测试结果
    """
    print(f"\n{'='*60}")
    print(f"📄 开始测试: {Path(paper_path).name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    result = {
        'paper': Path(paper_path).name,
        'success': False,
        'start_time': start_time,
        'stages': {},
        'errors': [],
        'warnings': []
    }
    
    try:
        # 添加项目根目录到路径
        project_root = Path(__file__).parent.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        # 动态导入所需模块
        from src.parsers.pdf_parser import PDFParser
        from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
        
        # 检查文件是否存在
        if not os.path.exists(paper_path):
            raise FileNotFoundError(f"论文文件不存在: {paper_path}")
        
        # 阶段1: PDF解析
        print("🔍 阶段1: PDF解析...")
        stage1_start = time.time()
        
        parser = PDFParser()
        pdf_content = parser.parse(paper_path)
        
        stage1_time = time.time() - stage1_start
        result['stages']['pdf_parsing'] = {
            'success': True,
            'time': stage1_time,
            'text_length': len(pdf_content.text),
            'sections_count': len(pdf_content.sections),
            'figures_count': len(pdf_content.figures),
            'tables_count': len(pdf_content.tables),
            'title': pdf_content.title,
            'has_abstract': bool(pdf_content.abstract and pdf_content.abstract != "Abstract not found")
        }
        
        print(f"   ✅ PDF解析成功 ({stage1_time:.2f}秒)")
        print(f"   📊 文本长度: {len(pdf_content.text):,} 字符")
        print(f"   📑 章节数量: {len(pdf_content.sections)}")
        print(f"   🖼️ 图片数量: {len(pdf_content.figures)}")
        print(f"   📊 表格数量: {len(pdf_content.tables)}")
        print(f"   📝 标题: {pdf_content.title}")
        
        # 阶段2: 生成演示文稿
        print("\n🎯 阶段2: 生成演示文稿...")
        stage2_start = time.time()
        
        generator = EnhancedBeamerGenerator()
        
        # 配置生成参数
        generation_result = generator.generate_presentation(
            pdf_content=pdf_content,
            max_slides=test_config.get('max_slides', 15),
            optimize_content=test_config.get('optimize_content', True),
            compile_latex=test_config.get('compile_latex', True),
            output_dir=test_config.get('output_dir', './output')
        )
        
        stage2_time = time.time() - stage2_start
        result['stages']['presentation_generation'] = {
            'success': True,
            'time': stage2_time,
            'generation_time': generation_result.generation_time,
            'slides_count': len(generation_result.slides),
            'latex_length': len(generation_result.latex_code),
            'optimization_applied': generation_result.optimization_applied,
            'warnings': generation_result.warnings
        }
        
        print(f"   ✅ 演示文稿生成成功 ({stage2_time:.2f}秒)")
        print(f"   📊 生成幻灯片: {len(generation_result.slides)} 张")
        print(f"   💻 LaTeX代码: {len(generation_result.latex_code):,} 字符")
        print(f"   🤖 LLM优化: {'已应用' if generation_result.optimization_applied else '未应用'}")
        
        # 收集警告信息
        if generation_result.warnings:
            result['warnings'].extend(generation_result.warnings)
            print(f"   ⚠️  警告数量: {len(generation_result.warnings)}")
        
        # 阶段3: LaTeX编译结果检查
        if test_config.get('compile_latex', True) and generation_result.compile_result:
            print("\n🔧 阶段3: LaTeX编译...")
            
            compile_result = generation_result.compile_result
            result['stages']['latex_compilation'] = {
                'success': compile_result.success,
                'time': compile_result.compile_time,
                'pdf_generated': compile_result.success and os.path.exists(compile_result.pdf_path) if compile_result.pdf_path else False,
                'error_message': compile_result.error_message,
                'log_length': len(compile_result.log_content) if compile_result.log_content else 0
            }
            
            if compile_result.success:
                print(f"   ✅ LaTeX编译成功 ({compile_result.compile_time:.2f}秒)")
                if compile_result.pdf_path:
                    print(f"   📄 PDF文件: {compile_result.pdf_path}")
                    # 检查PDF文件大小
                    if os.path.exists(compile_result.pdf_path):
                        pdf_size = os.path.getsize(compile_result.pdf_path)
                        print(f"   📊 PDF大小: {pdf_size / 1024:.1f} KB")
                        result['stages']['latex_compilation']['pdf_size'] = pdf_size
            else:
                print(f"   ❌ LaTeX编译失败: {compile_result.error_message}")
                if test_config.get('debug', False) and compile_result.log_content:
                    print(f"   📋 编译日志:\n{compile_result.log_content[:500]}...")
        
        # 阶段4: 演讲稿生成（可选）
        if test_config.get('generate_script', True):
            print("\n🎤 阶段4: 生成演讲稿...")
            stage4_start = time.time()
            
            try:
                script_list = generator.generate_presentation_script(generation_result.slides)
                script_content = "\n\n".join([
                    f"=== 幻灯片 {i+1}: {slide.get('title', '无标题')} ===\n{slide.get('script', '')}"
                    for i, slide in enumerate(script_list)
                ])
                
                stage4_time = time.time() - stage4_start
                result['stages']['script_generation'] = {
                    'success': True,
                    'time': stage4_time,
                    'script_length': len(script_content),
                    'slides_with_script': len([s for s in script_list if s.get('script')])
                }
                
                print(f"   ✅ 演讲稿生成成功 ({stage4_time:.2f}秒)")
                print(f"   📝 演讲稿长度: {len(script_content):,} 字符")
                print(f"   🎯 有演讲稿的幻灯片: {len([s for s in script_list if s.get('script')])} 张")
                
            except Exception as e:
                stage4_time = time.time() - stage4_start
                result['stages']['script_generation'] = {
                    'success': False,
                    'time': stage4_time,
                    'error': str(e)
                }
                print(f"   ❌ 演讲稿生成失败: {str(e)}")
                result['warnings'].append(f"演讲稿生成失败: {str(e)}")
        
        # 测试成功
        result['success'] = True
        total_time = time.time() - start_time
        result['total_time'] = total_time
        
        print(f"\n🎉 测试完成 - 总用时: {total_time:.2f}秒")
        print(f"✅ 成功阶段: {len([s for s in result['stages'].values() if s.get('success', False)])}")
        if result['warnings']:
            print(f"⚠️  警告数量: {len(result['warnings'])}")
        
    except Exception as e:
        # 测试失败
        error_msg = f"测试失败: {str(e)}"
        result['errors'].append(error_msg)
        result['total_time'] = time.time() - start_time
        
        print(f"\n❌ {error_msg}")
        if test_config.get('debug', False):
            print(f"🔍 详细错误信息:\n{traceback.format_exc()}")
    
    return result

def generate_test_report(results: List[Dict[str, Any]], config: Dict[str, Any]) -> str:
    """
    生成测试报告
    
    Args:
        results: 测试结果列表
        config: 测试配置
        
    Returns:
        str: 测试报告内容
    """
    report_lines = [
        "# Paper2Meeting 端到端测试报告",
        f"",
        f"**测试时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**测试配置**:",
        f"- LLM优化: {'启用' if config.get('optimize_content', True) else '禁用'}",
        f"- LaTeX编译: {'启用' if config.get('compile_latex', True) else '禁用'}",
        f"- 演讲稿生成: {'启用' if config.get('generate_script', True) else '禁用'}",
        f"- 最大幻灯片数: {config.get('max_slides', 15)}",
        f"",
        f"## 🎯 测试总结",
        f""
    ]
    
    # 统计结果
    total_tests = len(results)
    successful_tests = len([r for r in results if r['success']])
    failed_tests = total_tests - successful_tests
    
    report_lines.extend([
        f"- **测试论文总数**: {total_tests}",
        f"- **成功测试**: {successful_tests} ✅",
        f"- **失败测试**: {failed_tests} ❌",
        f"- **成功率**: {(successful_tests/total_tests*100):.1f}%",
        f""
    ])
    
    # 各阶段成功率统计
    stage_stats = {}
    for result in results:
        if result['success']:
            for stage_name, stage_info in result['stages'].items():
                if stage_name not in stage_stats:
                    stage_stats[stage_name] = {'success': 0, 'total': 0}
                stage_stats[stage_name]['total'] += 1
                if stage_info.get('success', False):
                    stage_stats[stage_name]['success'] += 1
    
    if stage_stats:
        report_lines.extend([
            f"## 📊 各阶段成功率",
            f""
        ])
        
        stage_names = {
            'pdf_parsing': 'PDF解析',
            'presentation_generation': '演示文稿生成',
            'latex_compilation': 'LaTeX编译',
            'script_generation': '演讲稿生成'
        }
        
        for stage_key, stage_data in stage_stats.items():
            stage_name = stage_names.get(stage_key, stage_key)
            success_rate = (stage_data['success'] / stage_data['total'] * 100) if stage_data['total'] > 0 else 0
            report_lines.append(f"- **{stage_name}**: {stage_data['success']}/{stage_data['total']} ({success_rate:.1f}%)")
        
        report_lines.append("")
    
    # 详细结果
    report_lines.extend([
        f"## 📋 详细测试结果",
        f""
    ])
    
    for i, result in enumerate(results, 1):
        status = "✅ 成功" if result['success'] else "❌ 失败"
        report_lines.extend([
            f"### {i}. {result['paper']} {status}",
            f""
        ])
        
        if result['success']:
            report_lines.append(f"**总用时**: {result['total_time']:.2f}秒")
            report_lines.append("")
            
            # 各阶段详情
            for stage_name, stage_info in result['stages'].items():
                stage_display = stage_names.get(stage_name, stage_name)
                stage_status = "✅" if stage_info.get('success', False) else "❌"
                stage_time = stage_info.get('time', 0)
                
                report_lines.append(f"**{stage_display}** {stage_status} ({stage_time:.2f}秒)")
                
                # 阶段特定信息
                if stage_name == 'pdf_parsing':
                    report_lines.extend([
                        f"- 文本长度: {stage_info.get('text_length', 0):,} 字符",
                        f"- 章节数量: {stage_info.get('sections_count', 0)}",
                        f"- 图表数量: {stage_info.get('figures_count', 0) + stage_info.get('tables_count', 0)}",
                        f"- 标题: {stage_info.get('title', 'N/A')}"
                    ])
                
                elif stage_name == 'presentation_generation':
                    report_lines.extend([
                        f"- 幻灯片数量: {stage_info.get('slides_count', 0)}",
                        f"- LaTeX代码长度: {stage_info.get('latex_length', 0):,} 字符",
                        f"- LLM优化: {'已应用' if stage_info.get('optimization_applied', False) else '未应用'}"
                    ])
                
                elif stage_name == 'latex_compilation':
                    pdf_size = stage_info.get('pdf_size', 0)
                    report_lines.extend([
                        f"- PDF生成: {'是' if stage_info.get('pdf_generated', False) else '否'}",
                        f"- PDF大小: {pdf_size / 1024:.1f} KB" if pdf_size > 0 else ""
                    ])
                
                elif stage_name == 'script_generation':
                    report_lines.extend([
                        f"- 演讲稿长度: {stage_info.get('script_length', 0):,} 字符",
                        f"- 有演讲稿的幻灯片: {stage_info.get('slides_with_script', 0)}"
                    ])
                
                report_lines.append("")
            
            # 警告信息
            if result.get('warnings'):
                report_lines.append("**警告信息**:")
                for warning in result['warnings']:
                    report_lines.append(f"- ⚠️ {warning}")
                report_lines.append("")
        
        else:
            # 失败信息
            report_lines.append(f"**失败原因**:")
            for error in result.get('errors', []):
                report_lines.append(f"- ❌ {error}")
            report_lines.append("")
    
    return "\n".join(report_lines)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Paper2Meeting 端到端测试')
    parser.add_argument('--api-key', type=str, help='通义千问API密钥')
    parser.add_argument('--no-compile', action='store_true', help='跳过LaTeX编译')
    parser.add_argument('--no-script', action='store_true', help='跳过演讲稿生成')
    parser.add_argument('--no-optimize', action='store_true', help='跳过LLM优化')
    parser.add_argument('--max-slides', type=int, default=15, help='最大幻灯片数量')
    parser.add_argument('--debug', action='store_true', help='显示详细调试信息')
    parser.add_argument('--output-dir', type=str, default='./output', help='输出目录')
    parser.add_argument('--report-file', type=str, default='test_report.md', help='测试报告文件名')
    
    args = parser.parse_args()
    
    # 设置API密钥
    if args.api_key:
        os.environ['DASHSCOPE_API_KEY'] = args.api_key
    elif not os.getenv('DASHSCOPE_API_KEY'):
        print("⚠️  警告: 未设置API密钥，将跳过LLM优化功能")
    
    # 测试配置
    test_config = {
        'max_slides': args.max_slides,
        'optimize_content': not args.no_optimize and bool(os.getenv('DASHSCOPE_API_KEY')),
        'compile_latex': not args.no_compile,
        'generate_script': not args.no_script and bool(os.getenv('DASHSCOPE_API_KEY')),
        'output_dir': args.output_dir,
        'debug': args.debug
    }
    
    # 测试论文列表
    test_papers = [
        "examples/attention_is_all_you_need.pdf",
        "examples/AI-Empowered.pdf",
        "examples/Critical_Review.pdf"
    ]
    
    print("🚀 Paper2Meeting 端到端测试开始")
    print(f"{'='*60}")
    print(f"📊 测试配置:")
    print(f"   - LLM优化: {'启用' if test_config['optimize_content'] else '禁用'}")
    print(f"   - LaTeX编译: {'启用' if test_config['compile_latex'] else '禁用'}")
    print(f"   - 演讲稿生成: {'启用' if test_config['generate_script'] else '禁用'}")
    print(f"   - 最大幻灯片数: {test_config['max_slides']}")
    print(f"   - 输出目录: {test_config['output_dir']}")
    print(f"   - 调试模式: {'启用' if test_config['debug'] else '禁用'}")
    print(f"📄 测试论文: {len(test_papers)} 篇")
    for i, paper in enumerate(test_papers, 1):
        paper_name = Path(paper).name
        exists = "✅" if os.path.exists(paper) else "❌"
        print(f"   {i}. {paper_name} {exists}")
    
    # 创建输出目录
    os.makedirs(test_config['output_dir'], exist_ok=True)
    
    # 开始测试
    total_start_time = time.time()
    results = []
    
    for paper_path in test_papers:
        if not os.path.exists(paper_path):
            print(f"\n❌ 跳过不存在的文件: {Path(paper_path).name}")
            results.append({
                'paper': Path(paper_path).name,
                'success': False,
                'errors': [f"文件不存在: {paper_path}"],
                'total_time': 0
            })
            continue
        
        result = test_single_paper(paper_path, test_config)
        results.append(result)
    
    # 测试总结
    total_time = time.time() - total_start_time
    successful_tests = len([r for r in results if r['success']])
    failed_tests = len(results) - successful_tests
    
    print(f"\n{'='*60}")
    print(f"🎉 测试完成 - 总用时: {total_time:.2f}秒")
    print(f"{'='*60}")
    print(f"📊 测试结果:")
    print(f"   - 总测试数: {len(results)}")
    print(f"   - 成功: {successful_tests} ✅")
    print(f"   - 失败: {failed_tests} ❌")
    print(f"   - 成功率: {(successful_tests/len(results)*100):.1f}%")
    
    # 生成测试报告
    report_content = generate_test_report(results, test_config)
    report_path = args.report_file
    
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"📋 测试报告已保存: {report_path}")
    except Exception as e:
        print(f"❌ 保存测试报告失败: {str(e)}")
    
    # 退出状态
    sys.exit(0 if failed_tests == 0 else 1)

if __name__ == "__main__":
    main() 