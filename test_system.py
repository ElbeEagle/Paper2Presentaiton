#!/usr/bin/env python3
"""
Paper2Meeting系统测试脚本
验证PDF解析和Beamer生成的基本功能
"""

import os
import sys
from pathlib import Path
import tempfile
import requests
from loguru import logger

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def download_sample_paper():
    """下载一个示例PDF论文进行测试"""
    sample_papers = [
        {
            'name': 'attention_is_all_you_need.pdf',
            'url': 'https://arxiv.org/pdf/1706.03762.pdf',
            'description': 'Attention Is All You Need (Transformer论文)'
        },
        {
            'name': 'bert.pdf', 
            'url': 'https://arxiv.org/pdf/1810.04805.pdf',
            'description': 'BERT: Pre-training of Deep Bidirectional Transformers'
        }
    ]
    
    examples_dir = project_root / "examples"
    examples_dir.mkdir(exist_ok=True)
    
    for paper in sample_papers:
        file_path = examples_dir / paper['name']
        
        if file_path.exists():
            logger.info(f"示例文件已存在: {file_path}")
            return str(file_path)
        
        try:
            logger.info(f"正在下载: {paper['description']}")
            response = requests.get(paper['url'], timeout=30)
            response.raise_for_status()
            
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            logger.success(f"下载成功: {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.warning(f"下载失败: {e}")
            continue
    
    return None

def test_pdf_parser():
    """测试PDF解析器"""
    logger.info("=== 测试PDF解析器 ===")
    
    try:
        from src.parsers.pdf_parser import PDFParser
        
        parser = PDFParser()
        logger.info("✅ PDF解析器初始化成功")
        
        # 获取测试文件
        sample_file = download_sample_paper()
        
        if not sample_file:
            logger.error("❌ 无法获取测试PDF文件")
            return False
        
        # 解析PDF
        logger.info(f"正在解析: {sample_file}")
        result = parser.parse(sample_file)
        
        # 验证结果
        logger.info(f"✅ 解析完成:")
        logger.info(f"  - 标题: {result.title}")
        logger.info(f"  - 摘要长度: {len(result.abstract)} 字符")
        logger.info(f"  - 文本长度: {len(result.text)} 字符")
        logger.info(f"  - 章节数量: {len(result.sections)}")
        logger.info(f"  - 图片数量: {len(result.figures)}")
        logger.info(f"  - 表格数量: {len(result.tables)}")
        logger.info(f"  - 页面数量: {result.metadata.get('page_count', 'N/A')}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ PDF解析器测试失败: {e}")
        return False

def test_beamer_generator():
    """测试Beamer生成器"""
    logger.info("=== 测试Beamer生成器 ===")
    
    try:
        from src.parsers.pdf_parser import PDFParser
        from src.generators.beamer_generator import BeamerGenerator
        
        # 初始化
        parser = PDFParser()
        generator = BeamerGenerator()
        logger.info("✅ Beamer生成器初始化成功")
        
        # 获取测试文件
        sample_file = download_sample_paper()
        
        if not sample_file:
            logger.error("❌ 无法获取测试PDF文件")
            return False
        
        # 解析PDF
        logger.info("正在解析PDF...")
        pdf_content = parser.parse(sample_file)
        
        # 生成Beamer
        logger.info("正在生成Beamer幻灯片...")
        latex_code = generator.generate_slides(pdf_content, max_slides=10)
        
        # 保存结果
        output_dir = project_root / "output"
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / "test_generated_slides.tex"
        generator.save_to_file(latex_code, str(output_file))
        
        # 验证结果
        logger.info(f"✅ Beamer生成完成:")
        logger.info(f"  - LaTeX代码长度: {len(latex_code)} 字符")
        logger.info(f"  - 幻灯片数量: {latex_code.count('\\begin{frame}')}")
        logger.info(f"  - 输出文件: {output_file}")
        
        # 显示部分代码
        logger.info("🔍 LaTeX代码预览:")
        preview = latex_code[:500] + "..." if len(latex_code) > 500 else latex_code
        print("\n" + "="*50)
        print(preview)
        print("="*50 + "\n")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Beamer生成器测试失败: {e}")
        return False

def test_web_interface():
    """测试Web界面"""
    logger.info("=== 测试Web界面 ===")
    
    try:
        import streamlit as st
        logger.info("✅ Streamlit可用")
        
        app_file = project_root / "app.py"
        if app_file.exists():
            logger.info(f"✅ Web界面文件存在: {app_file}")
            logger.info("💡 运行以下命令启动Web界面:")
            logger.info(f"   streamlit run {app_file}")
            return True
        else:
            logger.error("❌ Web界面文件不存在")
            return False
            
    except ImportError:
        logger.error("❌ Streamlit未安装")
        return False

def check_dependencies():
    """检查依赖项"""
    logger.info("=== 检查依赖项 ===")
    
    required_packages = [
        ('pdfplumber', 'PDF解析'),
        ('fitz', 'PDF处理 (PyMuPDF)'),
        ('jinja2', '模板引擎'),
        ('streamlit', 'Web界面'),
        ('loguru', '日志记录'),
        ('requests', 'HTTP请求')
    ]
    
    missing_packages = []
    
    for package, description in required_packages:
        try:
            __import__(package)
            logger.info(f"✅ {package} - {description}")
        except ImportError:
            logger.error(f"❌ {package} - {description} (缺失)")
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"缺失依赖项: {', '.join(missing_packages)}")
        logger.info("请运行: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """主测试函数"""
    logger.info("🚀 Paper2Meeting 系统测试开始")
    
    # 检查依赖
    if not check_dependencies():
        logger.error("❌ 依赖项检查失败")
        return
    
    # 测试各个模块
    tests = [
        ("PDF解析器", test_pdf_parser),
        ("Beamer生成器", test_beamer_generator), 
        ("Web界面", test_web_interface)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            logger.error(f"❌ {test_name}测试异常: {e}")
            results[test_name] = False
    
    # 总结
    logger.info(f"\n{'='*50}")
    logger.info("📊 测试结果总结:")
    
    for test_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        logger.info(f"  {test_name}: {status}")
    
    passed = sum(results.values())
    total = len(results)
    
    if passed == total:
        logger.success(f"🎉 所有测试通过! ({passed}/{total})")
        logger.info("\n💡 下一步:")
        logger.info("1. 运行 streamlit run app.py 启动Web界面")
        logger.info("2. 上传PDF文件测试完整流程")
        logger.info("3. 查看生成的LaTeX文件: output/test_generated_slides.tex")
    else:
        logger.warning(f"⚠️  部分测试失败 ({passed}/{total})")
        logger.info("请检查失败的模块并修复相关问题")

if __name__ == "__main__":
    main() 