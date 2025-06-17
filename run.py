#!/usr/bin/env python3
"""
Paper2Meeting 快速启动脚本
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """主函数"""
    print("🚀 Paper2Meeting 快速启动")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return
    
    project_root = Path(__file__).parent
    
    print("选择启动模式:")
    print("1. 🧪 运行系统测试")
    print("2. 🌐 启动Web界面")
    print("3. 📦 安装依赖")
    print("4. ❓ 显示帮助")
    
    choice = input("\n请选择 (1-4): ").strip()
    
    if choice == "1":
        print("\n🧪 运行系统测试...")
        try:
            subprocess.run([sys.executable, "test_system.py"], cwd=project_root)
        except KeyboardInterrupt:
            print("\n测试已取消")
    
    elif choice == "2":
        print("\n🌐 启动Web界面...")
        try:
            subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], cwd=project_root)
        except KeyboardInterrupt:
            print("\nWeb界面已关闭")
        except FileNotFoundError:
            print("❌ Streamlit未安装，请先运行: pip install streamlit")
    
    elif choice == "3":
        print("\n📦 安装依赖...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], cwd=project_root)
            print("✅ 依赖安装完成")
        except Exception as e:
            print(f"❌ 安装失败: {e}")
    
    elif choice == "4":
        show_help()
    
    else:
        print("❌ 无效选择")

def show_help():
    """显示帮助信息"""
    print("\n📚 Paper2Meeting 使用帮助")
    print("=" * 50)
    print("""
🎯 项目功能:
  • PDF论文解析
  • 智能内容提取  
  • LaTeX Beamer幻灯片生成
  • Web界面操作

🚀 快速开始:
  1. python run.py  # 运行此脚本
  2. 选择 "3" 安装依赖
  3. 选择 "1" 运行测试
  4. 选择 "2" 启动Web界面

📁 项目结构:
  src/parsers/     # 文档解析模块
  src/generators/  # 内容生成模块
  app.py          # Web界面
  test_system.py  # 系统测试
  
🔧 手动命令:
  • pip install -r requirements.txt  # 安装依赖
  • python test_system.py           # 运行测试
  • streamlit run app.py             # 启动Web界面

💡 后续计划:
  • LLM智能优化
  • 图表自动提取
  • 音频/视频生成
  • 更多输入格式支持
    """)

if __name__ == "__main__":
    main() 