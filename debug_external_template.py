#!/usr/bin/env python3
"""
测试外部模板文件
"""

import sys
import os
from pathlib import Path
from jinja2 import Environment

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_external_template():
    """测试外部模板文件"""
    
    template_path = os.path.join("src/templates", "base_beamer.tex")
    
    if os.path.exists(template_path):
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        print("外部模板内容:")
        print("="*50)
        lines = template_content.split('\n')
        for i, line in enumerate(lines, 1):
            prefix = f">>> " if i == 16 else "    "
            print(f"{prefix}{i:2d}: {repr(line)}")
            
            if i == 16:
                print(f"第16行详细信息:")
                print(f"  内容: {repr(line)}")
                print(f"  长度: {len(line)}")
                
                # 查找点字符
                for j, char in enumerate(line):
                    if char == '.':
                        print(f"  发现点字符在位置 {j}: '{line[max(0,j-5):j+6]}'")
        
        print("="*50)
        
        # 尝试编译模板
        env = Environment(
            variable_start_string='{{',
            variable_end_string='}}',
            block_start_string='{%',
            block_end_string='%}',
            comment_start_string='{#',
            comment_end_string='#}'
        )
        
        try:
            template = env.from_string(template_content)
            print("✅ 外部模板编译成功!")
        except Exception as e:
            print(f"❌ 外部模板编译失败: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("外部模板文件不存在")

if __name__ == "__main__":
    test_external_template() 