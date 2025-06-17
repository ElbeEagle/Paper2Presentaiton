"""
Paper2Meeting增强系统测试脚本
测试Qwen API集成和LaTeX编译系统
"""

import os
import sys
import time
import traceback
from pathlib import Path
from loguru import logger

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.api.qwen_client import QwenAPIClient
from src.compilers.latex_compiler import LaTeXCompiler
from src.generators.enhanced_beamer_generator import EnhancedBeamerGenerator
from src.parsers.pdf_parser import PDFParser
from config import Config


class SystemTester:
    """系统测试器"""
    
    def __init__(self):
        self.test_results = {}
        self.logger = logger
        
    def run_all_tests(self) -> dict:
        """运行所有测试"""
        print("🚀 开始Paper2Meeting系统测试...")
        print("=" * 60)
        
        # 测试1: 配置验证
        self.test_config()
        
        # 测试2: Qwen API连接
        self.test_qwen_api()
        
        # 测试3: LaTeX环境
        self.test_latex_environment()
        
        # 测试4: PDF解析器
        self.test_pdf_parser()
        
        # 测试5: 增强生成器
        self.test_enhanced_generator()
        
        # 测试6: 端到端流程
        self.test_end_to_end()
        
        # 输出结果
        self.print_test_summary()
        
        return self.test_results
    
    def test_config(self):
        """测试配置"""
        print("📋 测试配置...")
        try:
            # 检查必要的配置
            config_items = [
                ('QWEN_API_KEY', Config.QWEN_API_KEY),
                ('QWEN_MODEL', Config.QWEN_MODEL),
                ('OUTPUT_DIR', Config.OUTPUT_DIR),
                ('MAX_SLIDES', Config.MAX_SLIDES),
            ]
            
            missing_configs = []
            for name, value in config_items:
                if not value:
                    missing_configs.append(name)
                else:
                    print(f"  ✅ {name}: {'***' if 'KEY' in name else value}")
            
            if missing_configs:
                self.test_results['config'] = {
                    'success': False,
                    'error': f"缺少配置: {', '.join(missing_configs)}"
                }
                print(f"  ❌ 缺少配置: {', '.join(missing_configs)}")
            else:
                self.test_results['config'] = {'success': True}
                print("  ✅ 配置验证通过")
                
        except Exception as e:
            self.test_results['config'] = {'success': False, 'error': str(e)}
            print(f"  ❌ 配置测试失败: {e}")
    
    def test_qwen_api(self):
        """测试Qwen API连接"""
        print("\n🤖 测试Qwen API连接...")
        try:
            if not Config.QWEN_API_KEY:
                self.test_results['qwen_api'] = {
                    'success': False, 
                    'error': 'API Key未配置'
                }
                print("  ⚠️  API Key未配置，跳过测试")
                return
            
            # 初始化客户端
            client = QwenAPIClient()
            print(f"  ✅ 客户端初始化成功")
            
            # 测试连接
            connection_ok = client.test_connection()
            if connection_ok:
                print("  ✅ API连接测试成功")
                
                # 测试内容生成
                test_text = "这是一个测试用的学术论文摘要，用于验证API功能。"
                result = client.generate_slide_content(test_text, "abstract")
                
                if result and len(result) > 50:
                    print("  ✅ 内容生成测试成功")
                    print(f"  📄 生成内容预览: {result[:100]}...")
                    
                    self.test_results['qwen_api'] = {
                        'success': True,
                        'model': client.model,
                        'test_result': result[:200]
                    }
                else:
                    raise ValueError("生成内容过短或为空")
                    
            else:
                raise RuntimeError("API连接测试失败")
                
        except Exception as e:
            self.test_results['qwen_api'] = {'success': False, 'error': str(e)}
            print(f"  ❌ Qwen API测试失败: {e}")
    
    def test_latex_environment(self):
        """测试LaTeX环境"""
        print("\n📄 测试LaTeX环境...")
        try:
            # 初始化编译器
            compiler = LaTeXCompiler()
            print(f"  ✅ LaTeX编译器初始化成功")
            print(f"  📁 TeXLive路径: {compiler.texlive_path}")
            
            # 验证环境
            validation = compiler.validate_latex_environment()
            
            if validation['overall_status']:
                print("  ✅ LaTeX环境验证通过")
                
                # 测试编译
                test_latex = r"""
\documentclass{beamer}
\usetheme{default}
\title{Test Presentation}
\author{Test Author}
\date{\today}

\begin{document}

\begin{frame}
\titlepage
\end{frame}

\begin{frame}{Test Frame}
\begin{itemize}
\item Test item 1
\item Test item 2
\end{itemize}
\end{frame}

\end{document}
"""
                
                # 创建临时文件测试编译
                import tempfile
                with tempfile.NamedTemporaryFile(mode='w', suffix='.tex', delete=False) as f:
                    f.write(test_latex)
                    temp_tex_path = f.name
                
                try:
                    result = compiler.compile_beamer(temp_tex_path, Config.OUTPUT_DIR)
                    
                    if result.success:
                        print("  ✅ LaTeX编译测试成功")
                        print(f"  📄 生成PDF: {result.pdf_path}")
                        
                        self.test_results['latex'] = {
                            'success': True,
                            'texlive_path': compiler.texlive_path,
                            'pdf_generated': os.path.exists(result.pdf_path) if result.pdf_path else False
                        }
                    else:
                        raise RuntimeError(f"编译失败: {result.error_message}")
                        
                finally:
                    # 清理临时文件
                    if os.path.exists(temp_tex_path):
                        os.unlink(temp_tex_path)
                        
            else:
                error_details = []
                # 检查编译器
                for name, info in validation['compilers'].items():
                    if not info['available']:
                        error_details.append(f"{name}不可用")
                
                # 检查包
                failed_packages = []
                for name, available in validation['packages'].items():
                    if not available:
                        failed_packages.append(name)
                
                if failed_packages:
                    error_details.append(f"包不可用: {', '.join(failed_packages)}")
                
                error_msg = ', '.join(error_details) if error_details else "未知验证问题"
                raise RuntimeError(f"LaTeX环境不完整: {error_msg}")
                
        except Exception as e:
            self.test_results['latex'] = {'success': False, 'error': str(e)}
            print(f"  ❌ LaTeX环境测试失败: {e}")
    
    def test_pdf_parser(self):
        """测试PDF解析器"""
        print("\n📖 测试PDF解析器...")
        try:
            parser = PDFParser()
            print("  ✅ PDF解析器初始化成功")
            
            # 查找测试文件
            test_files = []
            for pattern in ["examples/*.pdf", "*.pdf"]:
                import glob
                test_files.extend(glob.glob(pattern))
            
            if test_files:
                test_file = test_files[0]
                print(f"  📄 使用测试文件: {test_file}")
                
                result = parser.parse(test_file)
                
                print(f"  ✅ 解析成功")
                print(f"  📄 标题: {result.title}")
                print(f"  📝 摘要长度: {len(result.abstract)} 字符")
                print(f"  📚 章节数量: {len(result.sections)}")
                print(f"  🖼️  图片数量: {len(result.figures)}")
                print(f"  📊 表格数量: {len(result.tables)}")
                
                self.test_results['pdf_parser'] = {
                    'success': True,
                    'test_file': test_file,
                    'sections_count': len(result.sections),
                    'has_abstract': bool(result.abstract and result.abstract != "Abstract not found")
                }
                
            else:
                print("  ⚠️  未找到测试PDF文件，跳过解析测试")
                self.test_results['pdf_parser'] = {
                    'success': True,
                    'skipped': True,
                    'reason': '无测试文件'
                }
                
        except Exception as e:
            self.test_results['pdf_parser'] = {'success': False, 'error': str(e)}
            print(f"  ❌ PDF解析器测试失败: {e}")
    
    def test_enhanced_generator(self):
        """测试增强生成器"""
        print("\n🎯 测试增强生成器...")
        try:
            generator = EnhancedBeamerGenerator()
            print("  ✅ 增强生成器初始化成功")
            
            # 验证环境
            validation = generator.validate_environment()
            print(f"  🤖 Qwen API可用: {validation['qwen_api']['available']}")
            print(f"  📄 LaTeX编译器可用: {validation['latex_compiler']['available']}")
            
            self.test_results['enhanced_generator'] = {
                'success': True,
                'qwen_available': validation['qwen_api']['available'],
                'latex_available': validation['latex_compiler']['available'],
                'overall_status': validation['overall_status']
            }
            
            if validation['overall_status']:
                print("  ✅ 增强生成器环境验证通过")
            else:
                print("  ⚠️  部分功能不可用，但生成器可以使用")
                
        except Exception as e:
            self.test_results['enhanced_generator'] = {'success': False, 'error': str(e)}
            print(f"  ❌ 增强生成器测试失败: {e}")
    
    def test_end_to_end(self):
        """测试端到端流程"""
        print("\n🔄 测试端到端流程...")
        try:
            # 检查是否有必要的组件
            if not self.test_results.get('enhanced_generator', {}).get('success'):
                print("  ⚠️  跳过端到端测试（增强生成器不可用）")
                return
            
            # 查找测试PDF
            import glob
            test_files = glob.glob("examples/*.pdf")
            if not test_files:
                test_files = glob.glob("*.pdf")
            
            if not test_files:
                print("  ⚠️  未找到测试PDF文件，跳过端到端测试")
                self.test_results['end_to_end'] = {
                    'success': True,
                    'skipped': True,
                    'reason': '无测试文件'
                }
                return
            
            test_file = test_files[0]
            print(f"  📄 使用测试文件: {test_file}")
            
            # 执行完整流程
            parser = PDFParser()
            generator = EnhancedBeamerGenerator()
            
            # 1. 解析PDF
            pdf_content = parser.parse(test_file)
            print("  ✅ 步骤1: PDF解析完成")
            
            # 2. 生成演示文稿
            result = generator.generate_presentation(
                pdf_content,
                max_slides=10,
                optimize_content=generator.llm_available,
                compile_latex=generator.latex_available
            )
            
            print("  ✅ 步骤2: 演示文稿生成完成")
            print(f"  ⏱️  生成用时: {result.generation_time:.2f}秒")
            print(f"  🎯 LLM优化: {'是' if result.optimization_applied else '否'}")
            print(f"  📄 LaTeX编译: {'成功' if result.compile_result and result.compile_result.success else '失败/跳过'}")
            print(f"  📝 幻灯片数量: {len(result.slides)}")
            
            if result.warnings:
                print(f"  ⚠️  警告: {'; '.join(result.warnings)}")
            
            self.test_results['end_to_end'] = {
                'success': True,
                'test_file': test_file,
                'generation_time': result.generation_time,
                'slides_count': len(result.slides),
                'optimization_applied': result.optimization_applied,
                'compilation_success': result.compile_result.success if result.compile_result else False,
                'warnings_count': len(result.warnings)
            }
            
            # 保存生成的LaTeX代码
            output_file = os.path.join(Config.OUTPUT_DIR, "test_generated_slides.tex")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(result.latex_code)
            print(f"  💾 LaTeX代码已保存: {output_file}")
            
        except Exception as e:
            self.test_results['end_to_end'] = {'success': False, 'error': str(e)}
            print(f"  ❌ 端到端测试失败: {e}")
            print(f"  🔍 错误详情: {traceback.format_exc()}")
    
    def print_test_summary(self):
        """打印测试总结"""
        print("\n" + "=" * 60)
        print("📊 测试结果总结")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result.get('success', False))
        
        print(f"总测试数: {total_tests}")
        print(f"通过测试: {passed_tests}")
        print(f"成功率: {passed_tests/total_tests*100:.1f}%")
        print()
        
        for test_name, result in self.test_results.items():
            status = "✅ 通过" if result.get('success') else "❌ 失败"
            print(f"{status} {test_name}")
            
            if not result.get('success') and 'error' in result:
                print(f"   错误: {result['error']}")
            elif result.get('skipped'):
                print(f"   跳过: {result.get('reason', '未知原因')}")
        
        print("\n" + "=" * 60)
        
        if passed_tests == total_tests:
            print("🎉 所有测试通过！系统准备就绪！")
        elif passed_tests >= total_tests * 0.7:
            print("⚠️  大部分测试通过，系统基本可用")
        else:
            print("❌ 多个测试失败，请检查配置和环境")


def main():
    """主函数"""
    try:
        # 设置日志
        logger.remove()  # 移除默认handler
        logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}")
        
        # 创建输出目录
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
        
        # 运行测试
        tester = SystemTester()
        results = tester.run_all_tests()
        
        # 返回结果供其他脚本使用
        return results
        
    except KeyboardInterrupt:
        print("\n🛑 用户中断测试")
        return {}
    except Exception as e:
        print(f"\n💥 测试过程发生异常: {e}")
        traceback.print_exc()
        return {}


if __name__ == "__main__":
    results = main() 