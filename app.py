"""
Paper2Meeting Streamlit界面
用于测试和演示PDF到Beamer幻灯片的转换
"""

import streamlit as st
import os
import tempfile
from pathlib import Path

# 设置页面配置
st.set_page_config(
    page_title="Paper2Meeting",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """主界面"""
    st.title("📊 Paper2Meeting")
    st.subheader("学术论文到会议展示素材自动生成系统")
    
    st.markdown("""
    ### 🎯 功能概述
    
    这是Paper2Meeting系统的演示版本，目前支持：
    - 📄 PDF论文解析
    - 🎯 智能内容提取
    - 📊 LaTeX Beamer幻灯片生成
    
    **使用方法**: 上传PDF论文文件，系统将自动生成演示幻灯片。
    """)
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 设置")
        
        max_slides = st.slider(
            "最大幻灯片数量",
            min_value=5,
            max_value=30,
            value=15,
            help="控制生成的幻灯片总数"
        )
        
        show_debug = st.checkbox("显示调试信息", help="显示详细的处理过程信息")
        
        st.markdown("---")
        st.markdown("### 📋 当前功能")
        st.markdown("""
        ✅ PDF文档解析  
        ✅ 文本内容提取  
        ✅ 章节结构识别  
        ✅ Beamer幻灯片生成  
        ⏳ 图表提取 (开发中)  
        ⏳ 音频生成 (计划中)  
        ⏳ 视频合成 (计划中)  
        """)
    
    # 主要功能区域
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📄 上传论文")
        
        uploaded_file = st.file_uploader(
            "选择PDF文件",
            type=['pdf'],
            help="支持PDF格式的学术论文"
        )
        
        if uploaded_file is not None:
            # 显示文件信息
            st.success(f"✅ 已上传: {uploaded_file.name}")
            st.info(f"📊 文件大小: {uploaded_file.size / 1024:.1f} KB")
            
            # 处理按钮
            if st.button("🚀 开始处理", type="primary"):
                with st.spinner("正在处理论文..."):
                    try:
                        # 保存上传的文件到临时目录
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            temp_path = tmp_file.name
                        
                        # 处理PDF
                        result = process_pdf(temp_path, max_slides, show_debug)
                        
                        # 清理临时文件
                        os.unlink(temp_path)
                        
                        # 显示结果
                        if result:
                            st.session_state['processing_result'] = result
                            st.rerun()
                            
                    except Exception as e:
                        st.error(f"❌ 处理失败: {str(e)}")
    
    with col2:
        st.header("📊 处理结果")
        
        if 'processing_result' in st.session_state:
            result = st.session_state['processing_result']
            
            # 显示解析结果
            st.subheader("📋 论文信息")
            
            # 创建信息展示
            info_col1, info_col2 = st.columns(2)
            
            with info_col1:
                st.metric("标题", value="", delta=None)
                st.write(result['title'])
                
                st.metric("章节数量", result['sections_count'])
                
            with info_col2:
                st.metric("页面数量", result['page_count'])
                st.metric("生成幻灯片", result['slides_count'])
            
            # 显示摘要
            if result['abstract'] and result['abstract'] != "Abstract not found":
                with st.expander("📝 摘要"):
                    st.write(result['abstract'])
            
            # 显示章节结构
            if result['sections']:
                with st.expander("📚 章节结构"):
                    for i, section_title in enumerate(result['sections'].keys(), 1):
                        st.write(f"{i}. {section_title}")
            
            # 下载生成的文件
            st.subheader("📥 下载结果")
            
            col_download1, col_download2 = st.columns(2)
            
            with col_download1:
                if 'latex_code' in result:
                    st.download_button(
                        label="📄 下载LaTeX代码",
                        data=result['latex_code'],
                        file_name="generated_slides.tex",
                        mime="text/plain"
                    )
            
            with col_download2:
                if 'debug_info' in result and show_debug:
                    st.download_button(
                        label="🔍 下载调试信息",
                        data=result['debug_info'],
                        file_name="debug_info.txt",
                        mime="text/plain"
                    )
            
            # 显示LaTeX代码预览
            with st.expander("👀 LaTeX代码预览"):
                if 'latex_code' in result:
                    st.code(result['latex_code'][:2000] + "..." if len(result['latex_code']) > 2000 else result['latex_code'], language='latex')
        
        else:
            st.info("👆 请上传PDF文件并点击'开始处理'")

def process_pdf(file_path: str, max_slides: int, show_debug: bool) -> dict:
    """
    处理PDF文件
    
    Args:
        file_path: PDF文件路径
        max_slides: 最大幻灯片数量
        show_debug: 是否显示调试信息
        
    Returns:
        dict: 处理结果
    """
    try:
        # 动态导入（避免启动时的依赖问题）
        from src.parsers.pdf_parser import PDFParser
        from src.generators.beamer_generator import BeamerGenerator
        
        # 初始化组件
        parser = PDFParser()
        generator = BeamerGenerator()
        
        # 解析PDF
        if show_debug:
            st.write("🔍 正在解析PDF文档...")
        
        pdf_content = parser.parse(file_path)
        
        if show_debug:
            st.write(f"✅ 解析完成，提取到 {len(pdf_content.text)} 个字符")
            st.write(f"📑 识别到 {len(pdf_content.sections)} 个章节")
            st.write(f"🖼️ 找到 {len(pdf_content.figures)} 个图片")
            st.write(f"📊 找到 {len(pdf_content.tables)} 个表格")
        
        # 生成幻灯片
        if show_debug:
            st.write("🎯 正在生成Beamer幻灯片...")
        
        latex_code = generator.generate_slides(pdf_content, max_slides)
        
        if show_debug:
            st.write(f"✅ 生成完成，LaTeX代码长度: {len(latex_code)} 字符")
        
        # 准备调试信息
        debug_info = ""
        if show_debug:
            debug_info = f"""
            === Paper2Meeting 调试信息 ===
            
            PDF信息:
            - 文件路径: {file_path}
            - 页面数量: {pdf_content.metadata.get('page_count', 'N/A')}
            - 文件大小: {pdf_content.metadata.get('file_size', 'N/A')} bytes
            
            解析结果:
            - 标题: {pdf_content.title}
            - 文本长度: {len(pdf_content.text)} 字符
            - 章节数量: {len(pdf_content.sections)}
            - 图片数量: {len(pdf_content.figures)}
            - 表格数量: {len(pdf_content.tables)}
            
            章节列表:
            {chr(10).join([f"- {title}" for title in pdf_content.sections.keys()])}
            
            生成设置:
            - 最大幻灯片数量: {max_slides}
            - LaTeX代码长度: {len(latex_code)} 字符
            """
        
        return {
            'title': pdf_content.title,
            'abstract': pdf_content.abstract,
            'sections': pdf_content.sections,
            'sections_count': len(pdf_content.sections),
            'page_count': pdf_content.metadata.get('page_count', 'N/A'),
            'slides_count': latex_code.count('\\begin{frame}'),
            'latex_code': latex_code,
            'debug_info': debug_info,
            'success': True
        }
        
    except Exception as e:
        st.error(f"处理过程中发生错误: {str(e)}")
        return {'success': False, 'error': str(e)}

# 页面底部信息
def show_footer():
    """显示页面底部信息"""
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🚀 下一步计划")
        st.markdown("""
        - 🎨 LLM智能内容优化
        - 🖼️ 图表自动提取
        - 🔊 TTS音频生成
        - 🎬 视频自动合成
        """)
    
    with col2:
        st.markdown("### 💡 技术特色")
        st.markdown("""
        - 📊 基于gpt_academic解析技术
        - 🎯 借鉴PPTAgent编辑式生成
        - 🔄 参考Paper2Poster多智能体架构
        - 🚀 模块化可扩展设计
        """)
    
    with col3:
        st.markdown("### 📚 支持格式")
        st.markdown("""
        - 📄 PDF论文 ✅
        - 📝 Word文档 (计划中)
        - 📑 LaTeX源码 (计划中)
        - 🌐 arXiv链接 (计划中)
        """)

if __name__ == "__main__":
    main()
    show_footer() 