#!/usr/bin/env python3
"""
调试Beamer生成器的问题
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def debug_beamer():
    """调试Beamer生成器"""
    
    try:
        print("1. 导入模块...")
        from src.parsers.pdf_parser import PDFParser
        from src.generators.beamer_generator import BeamerGenerator
        print("✅ 导入成功")
        
        # 初始化
        print("2. 初始化组件...")
        parser = PDFParser()
        generator = BeamerGenerator()
        print("✅ 初始化成功")
        
        # 测试简单的数据结构
        print("3. 测试模板渲染...")
        from src.parsers.pdf_parser import PDFContent
        
        # 创建简单的测试数据
        test_content = PDFContent(
            text="This is test content",
            title="Test Paper Title",
            abstract="This is a test abstract",
            sections={"Introduction": "This is intro", "Method": "This is method"},
            figures=[],
            tables=[],
            references="Test references",
            metadata={"author": "Test Author", "page_count": 5}
        )
        
        print("4. 生成幻灯片...")
        latex_code = generator.generate_slides(test_content, max_slides=5)
        print("✅ 生成成功!")
        
        print("5. 预览LaTeX代码:")
        print("="*50)
        print(latex_code[:500])
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_beamer() 