"""
Paper2Meeting Streamlit界面 - 升级版
集成完整的端到端流程：PDF解析→LLM分析→Beamer生成→LaTeX编译
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
import time
from typing import Optional, Dict, Any

# 设置页面配置
st.set_page_config(
    page_title="Paper2Meeting v0.3.2",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """主界面"""
    st.title("📊 Paper2Meeting v0.3.2")
    st.subheader("学术论文到会议展示素材自动生成系统 - 多媒体版")
    
    st.markdown("""
    ### 🎯 功能概述
    
    **Paper2Meeting v0.3.2** 完整端到端多媒体系统，现在支持：
    - 📄 PDF论文智能解析
    - 🤖 LLM内容分析优化 (通义千问)
    - 📊 LaTeX Beamer幻灯片生成
    - 🔧 自动LaTeX编译生成PDF
    - 🎤 演讲稿自动生成
    - 🔊 **TTS音频生成** (新功能!)
    - 🎬 **演示视频生成** (新功能!)
    - 📋 完整的错误处理和日志
    
    **使用方法**: 上传PDF论文文件，配置API密钥，系统将自动生成专业的演示文稿PDF、语音解说和视频。
    """)
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 系统设置")
        
        # API配置
        st.subheader("🤖 AI配置")
        api_key = st.text_input(
            "通义千问API密钥",
            type="password",
            help="请输入您的DASHSCOPE_API_KEY",
            placeholder="sk-xxxxx"
        )
        
        if api_key:
            os.environ['DASHSCOPE_API_KEY'] = api_key
            st.success("✅ API密钥已设置")
        
        # 生成设置
        st.subheader("🎛️ 生成设置")
        max_slides = st.slider(
            "最大幻灯片数量",
            min_value=5,
            max_value=30,
            value=15,
            help="控制生成的幻灯片总数"
        )
        
        optimize_content = st.checkbox(
            "启用LLM内容优化", 
            value=True,
            help="使用AI优化幻灯片内容表达"
        )
        
        compile_latex = st.checkbox(
            "自动编译LaTeX", 
            value=True,
            help="自动编译生成PDF文件"
        )
        
        generate_script = st.checkbox(
            "生成演讲稿", 
            value=True,
            help="为幻灯片生成演讲稿"
        )
        
        # 🆕 TTS音频生成配置
        st.subheader("🔊 TTS音频设置")
        generate_audio = st.checkbox(
            "生成TTS音频", 
            value=False,
            help="为演示文稿生成语音解说（需要网络连接）"
        )
        
        if generate_audio:
            tts_engine = st.selectbox(
                "TTS引擎",
                ["edge", "gtts"],
                index=0,
                help="选择文本转语音引擎"
            )
            
            tts_voice = st.selectbox(
                "语音选择",
                ["en-US-AriaNeural", "en-US-JennyNeural", "en-US-GuyNeural"],
                index=0,
                help="选择TTS语音"
            )
            
            speech_rate = st.selectbox(
                "语速",
                ["-10%", "+0%", "+10%", "+20%"],
                index=1,
                help="调整语音播放速度"
            )
        else:
            tts_engine = "edge"
            tts_voice = "en-US-AriaNeural" 
            speech_rate = "+0%"
        
        # 🎬 视频生成配置
        st.subheader("🎬 视频生成设置")
        generate_video = st.checkbox(
            "生成演示视频", 
            value=False,
            help="自动生成完整的演示视频（包含幻灯片和音频）"
        )
        
        if generate_video:
            st.info("📋 视频设置（默认720p@30fps）")
            # 注释的高级选项，方便以后扩展
            """
            video_quality = st.selectbox(
                "视频质量",
                ["720p", "1080p", "4K"],
                index=0,
                help="选择视频分辨率"
            )
            
            video_fps = st.selectbox(
                "帧率",
                [24, 30, 60],
                index=1,
                help="选择视频帧率"
            )
            """
            
            slide_duration = st.slider(
                "每张幻灯片时长（秒）",
                min_value=15.0,
                max_value=60.0,
                value=30.0,
                step=5.0,
                help="没有音频时的默认显示时长"
            )
            
            include_transitions = st.checkbox(
                "包含过渡效果", 
                value=True,
                help="在幻灯片间添加平滑过渡效果"
            )
        else:
            # video_quality = "720p"
            # video_fps = 30
            slide_duration = 30.0
            include_transitions = True
        
        show_debug = st.checkbox("显示调试信息", help="显示详细的处理过程信息")
        
        st.markdown("---")
        st.markdown("### 📋 系统状态")
        
        # 系统状态检查
        check_system_status()
        
        st.markdown("---")
        st.markdown("### 🔄 处理流程")
        st.markdown("""
        1. 📄 PDF解析与结构识别
        2. 🤖 LLM内容分析优化
        3. 📊 Beamer幻灯片生成
        4. 🔧 LaTeX自动编译
        5. 🎤 演讲稿生成
        6. 🔊 TTS音频生成 (可选)
        7. 🎬 演示视频生成 (可选)
        8. 📥 结果文件下载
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
            
            # 快速测试区域
            st.subheader("🚀 快速测试")
            col_test1, col_test2 = st.columns(2)
            
            with col_test1:
                if st.button("📝 测试论文1", help="Attention Is All You Need"):
                    test_paper_1()
            
            with col_test2:
                if st.button("🧠 测试论文2", help="AI-Human Research"):
                    test_paper_2()
            
            # 处理按钮
            if st.button("🚀 开始完整处理", type="primary"):
                if not api_key and optimize_content:
                    st.error("❌ 请先在侧边栏输入API密钥")
                else:
                    process_uploaded_file(
                        uploaded_file, max_slides, optimize_content, 
                        compile_latex, generate_script, generate_audio,
                        tts_engine, tts_voice, speech_rate, generate_video,
                        slide_duration, include_transitions, show_debug
                    )
    
    with col2:
        st.header("📊 处理结果")
        
        if 'processing_result' in st.session_state:
            display_results(st.session_state['processing_result'], show_debug)
        else:
            st.info("👆 请上传PDF文件并点击'开始处理'")

def check_system_status():
    """检查系统状态"""
    try:
        # 检查LaTeX环境
        from src.compilers.latex_compiler import LaTeXCompiler
        compiler = LaTeXCompiler()
        latex_info = compiler.validate_latex_environment()
        
        if latex_info.get('latex_available', False):
            st.success("✅ LaTeX环境正常")
        else:
            st.warning("⚠️ LaTeX环境未找到")
        
        # 检查API状态
        if os.getenv('DASHSCOPE_API_KEY'):
            st.success("✅ API密钥已配置")
        else:
            st.warning("⚠️ API密钥未配置")
        
        # 🆕 检查TTS引擎状态
        try:
            from src.multimedia.tts_generator import create_tts_generator
            tts = create_tts_generator()
            engines = tts.test_engines()
            
            available_engines = [engine for engine, status in engines.items() if status]
            if available_engines:
                st.success(f"✅ TTS引擎可用: {', '.join(available_engines)}")
            else:
                st.warning("⚠️ TTS引擎不可用")
                
        except Exception as tts_error:
            st.warning(f"⚠️ TTS引擎检查失败: {str(tts_error)}")
        
        # 🎬 检查视频生成器状态
        try:
            from src.multimedia.video_generator import VideoGenerator
            video_gen = VideoGenerator()
            video_validation = video_gen.validate_environment()
            
            if video_validation.get('ffmpeg_available', False):
                st.success("✅ 视频生成器可用")
            else:
                st.warning("⚠️ FFmpeg未找到，视频生成不可用")
                
        except Exception as video_error:
            st.warning(f"⚠️ 视频生成器检查失败: {str(video_error)}")
            
    except Exception as e:
        st.error(f"❌ 系统检查失败: {str(e)}")

def process_uploaded_file(uploaded_file, max_slides: int, optimize_content: bool, 
                         compile_latex: bool, generate_script: bool, generate_audio: bool,
                         tts_engine: str, tts_voice: str, speech_rate: str, generate_video: bool,
                         slide_duration: float, include_transitions: bool, show_debug: bool):
    """处理上传的文件"""
    with st.spinner("正在处理论文..."):
        try:
            # 保存上传的文件到临时目录
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                temp_path = tmp_file.name
            
            # 处理PDF
            result = process_pdf_enhanced(
                temp_path, max_slides, optimize_content, 
                compile_latex, generate_script, generate_audio,
                tts_engine, tts_voice, speech_rate, generate_video,
                slide_duration, include_transitions, show_debug
            )
            
            # 清理临时文件
            os.unlink(temp_path)
            
            # 显示结果
            if result and result.get('success', False):
                st.session_state['processing_result'] = result
                st.rerun()
            else:
                st.error(f"❌ 处理失败: {result.get('error', '未知错误')}")
                
        except Exception as e:
            st.error(f"❌ 处理失败: {str(e)}")

def test_paper_1():
    """测试论文1：Attention Is All You Need"""
    paper_path = "examples/attention_is_all_you_need.pdf"
    if os.path.exists(paper_path):
        with st.spinner("正在处理测试论文1..."):
            result = process_pdf_enhanced(paper_path, 10, True, True, True, False, "edge", "en-US-AriaNeural", "+0%", False, 30.0, True, True)
            if result and result.get('success', False):
                st.session_state['processing_result'] = result
                st.rerun()
            else:
                st.error(f"❌ 测试失败: {result.get('error', '未知错误')}")
    else:
        st.error("❌ 测试论文文件不存在")

def test_paper_2():
    """测试论文2：AI-Human Research"""
    paper_path = "examples/AI-Empowered.pdf"
    if os.path.exists(paper_path):
        with st.spinner("正在处理测试论文2..."):
            result = process_pdf_enhanced(paper_path, 10, True, True, True, False, "edge", "en-US-AriaNeural", "+0%", False, 30.0, True, True)
            if result and result.get('success', False):
                st.session_state['processing_result'] = result
                st.rerun()
            else:
                st.error(f"❌ 测试失败: {result.get('error', '未知错误')}")
    else:
        st.error("❌ 测试论文文件不存在")

def process_pdf_enhanced(file_path: str, max_slides: int, optimize_content: bool,
                        compile_latex: bool, generate_script: bool, generate_audio: bool,
                        tts_engine: str, tts_voice: str, speech_rate: str, generate_video: bool,
                        slide_duration: float, include_transitions: bool, show_debug: bool) -> dict:
    """
    增强版PDF处理 - 完整端到端流程
    
    Args:
        file_path: PDF文件路径
        max_slides: 最大幻灯片数量
        optimize_content: 是否启用LLM优化
        compile_latex: 是否自动编译LaTeX
        generate_script: 是否生成演讲稿
        generate_audio: 是否生成TTS音频
        tts_engine: TTS引擎选择
        tts_voice: TTS语音选择
        speech_rate: 语音播放速度
        generate_video: 是否生成演示视频
        slide_duration: 每张幻灯片时长（无音频时）
        include_transitions: 是否包含过渡效果
        show_debug: 是否显示调试信息
        
    Returns:
        dict: 处理结果
    """
    start_time = time.time()
    
    try:
        # 动态导入所需模块
        from src.parsers.pdf_parser import PDFParser
        from src.orchestrators.presentation_orchestrator import (
            PresentationOrchestrator, 
            PresentationGenerationConfig
        )
        
        # 初始化组件
        parser = PDFParser()
        orchestrator = PresentationOrchestrator()
        
        # 步骤1: 解析PDF
        if show_debug:
            st.write("🔍 **步骤1**: 正在解析PDF文档...")
        
        pdf_content = parser.parse(file_path)
        
        if show_debug:
            st.write(f"✅ 解析完成")
            st.write(f"   - 文本内容: {len(pdf_content.text):,} 字符")
            st.write(f"   - 章节数量: {len(pdf_content.sections)} 个")
            st.write(f"   - 图片数量: {len(pdf_content.figures)} 个")
            st.write(f"   - 表格数量: {len(pdf_content.tables)} 个")
        
        # 步骤2: 生成完整的多媒体演示
        if show_debug:
            st.write("🎯 **步骤2**: 正在生成完整的多媒体演示...")
            if optimize_content:
                st.write("   - 启用LLM内容优化")
            if compile_latex:
                st.write("   - 启用自动LaTeX编译")
            if generate_script:
                st.write("   - 启用演讲稿生成")
            if generate_audio:
                st.write(f"   - 启用TTS音频生成 ({tts_engine}引擎)")
            if generate_video:
                st.write(f"   - 启用视频生成 (每张幻灯片{slide_duration}秒)")
        
        # 创建生成配置
        config = PresentationGenerationConfig(
            max_slides=max_slides,
            output_dir="./output",
            optimize_content=optimize_content,
            compile_latex=compile_latex,
            generate_script=generate_script,
            generate_audio=generate_audio,
            generate_video=generate_video,
            tts_engine=tts_engine,
            include_transitions=include_transitions
        )
        
        # 使用演示协调器生成完整的多媒体演示
        result = orchestrator.generate_complete_presentation(
            pdf_content=pdf_content,
            config=config
        )
        
        if show_debug:
            st.write(f"✅ 生成完成")
            st.write(f"   - 总生成时间: {result.total_generation_time:.2f}秒")
            
            # Beamer结果
            if result.beamer_result:
                beamer_result = result.beamer_result
                st.write(f"   - LaTeX代码: {len(beamer_result.latex_code):,} 字符")
                st.write(f"   - 幻灯片数量: {len(beamer_result.slides)} 张")
                st.write(f"   - LLM优化: {'已应用' if beamer_result.optimization_applied else '未应用'}")
                
                if beamer_result.compile_result:
                    if beamer_result.compile_result.success:
                        st.write(f"   - PDF编译: ✅ 成功 ({beamer_result.compile_result.compile_time:.2f}秒)")
                    else:
                        st.write(f"   - PDF编译: ❌ 失败")
            
            # 演讲稿结果
            if result.script_result:
                script_result = result.script_result
                if script_result.success:
                    st.write(f"   - 演讲稿生成: ✅ 成功 ({len(script_result.segments)}个片段, {script_result.total_estimated_duration:.1f}秒)")
                else:
                    st.write(f"   - 演讲稿生成: ❌ 失败")
            
            # 🆕 显示音频生成结果
            if result.audio_result:
                audio_result = result.audio_result
                if audio_result.success and audio_result.audio_file:
                    st.write(f"   - TTS音频: ✅ 成功 ({audio_result.total_duration:.1f}秒, 用时{audio_result.generation_time:.1f}秒)")
                    st.write(f"   - 使用引擎: {audio_result.engine_used}")
                else:
                    st.write(f"   - TTS音频: ❌ 失败")
            elif generate_audio:
                st.write(f"   - TTS音频: ❌ 生成失败或未启用")
            
            # 🎬 显示视频生成结果
            if result.video_result:
                video_result = result.video_result
                if video_result.success and video_result.video_path:
                    st.write(f"   - 演示视频: ✅ 成功 ({video_result.duration:.1f}秒, {video_result.file_size/1024/1024:.1f}MB)")
                    st.write(f"   - 分辨率: {video_result.resolution}, 同步精度: {video_result.sync_accuracy_ms:.1f}ms")
                else:
                    st.write(f"   - 演示视频: ❌ 失败: {video_result.error_message if video_result else '未知错误'}")
            elif generate_video:
                st.write(f"   - 演示视频: ❌ 生成失败或未启用")
            
            # 警告信息
            if result.warnings:
                st.write("⚠️ 警告信息:")
                for warning in result.warnings:
                    st.write(f"   - {warning}")
        
        # 提取演讲稿内容（如果有）
        script_content = ""
        if result.script_result and result.script_result.success:
            script_content = "\n\n".join([
                f"=== 幻灯片 {segment.slide_index + 1}: {segment.slide_title} ===\n{segment.script}"
                for segment in result.script_result.segments
            ])
        
        # 处理完成
        total_time = time.time() - start_time
        
        if show_debug:
            st.write(f"🎉 **处理完成** - 总用时: {total_time:.2f}秒")
        
        # 准备返回结果
        processing_result = {
            'success': result.success,
            'title': pdf_content.title,
            'abstract': pdf_content.abstract,
            'sections': pdf_content.sections,
            'sections_count': len(pdf_content.sections),
            'page_count': pdf_content.metadata.get('page_count', 'N/A'),
            'slides_count': len(result.beamer_result.slides) if result.beamer_result else 0,
            'latex_code': result.beamer_result.latex_code if result.beamer_result else "",
            'script_content': script_content,
            'generation_time': result.beamer_result.generation_time if result.beamer_result else 0,
            'total_time': result.total_generation_time,
            'optimization_applied': result.beamer_result.optimization_applied if result.beamer_result else False,
            'warnings': result.warnings,
            'compile_result': result.beamer_result.compile_result if result.beamer_result else None,
            'audio_result': result.audio_result,  # 🆕 添加音频结果
            'video_result': result.video_result,  # 🎬 添加视频结果
            'script_result': result.script_result,  # 🆕 添加演讲稿结果
            'slides_info': [
                {
                    'title': slide.title,
                    'content_preview': slide.content[:100] + "..." if len(slide.content) > 100 else slide.content,
                    'slide_type': slide.slide_type
                }
                for slide in result.beamer_result.slides
            ] if result.beamer_result else []
        }
        
        return processing_result
        
    except Exception as e:
        error_msg = f"处理过程中发生错误: {str(e)}"
        if show_debug:
            st.error(error_msg)
        return {'success': False, 'error': error_msg}

def display_results(result: dict, show_debug: bool):
    """显示处理结果"""
    if not result.get('success', False):
        st.error(f"❌ 处理失败: {result.get('error', '未知错误')}")
        return
    
    # 显示基本信息
    st.subheader("📋 论文信息")
    
    # 创建信息展示
    info_col1, info_col2, info_col3 = st.columns(3)
    
    with info_col1:
        st.metric("标题", value="", delta=None)
        st.write(result['title'])
        st.metric("章节数量", result['sections_count'])
        
    with info_col2:
        st.metric("页面数量", result['page_count'])
        st.metric("生成幻灯片", result['slides_count'])
        
    with info_col3:
        st.metric("生成时间", f"{result['generation_time']:.1f}秒")
        st.metric("LLM优化", "✅" if result['optimization_applied'] else "❌")
        
        # 🆕 显示音频信息
        if result.get('audio_result') and result['audio_result'].audio_file:
            st.metric("TTS音频", f"{result['audio_result'].total_duration:.1f}秒")
    
    # 显示摘要
    if result['abstract'] and result['abstract'] != "Abstract not found":
        with st.expander("📝 摘要"):
            st.write(result['abstract'])
    
    # 显示幻灯片结构
    if 'slides_info' in result:
        with st.expander("📊 幻灯片结构"):
            for i, slide_info in enumerate(result['slides_info'], 1):
                st.write(f"**{i}. {slide_info['title']}** ({slide_info['slide_type']})")
                st.write(f"   内容预览: {slide_info['content_preview']}")
    
    # 显示编译结果
    if result.get('compile_result'):
        compile_result = result['compile_result']
        with st.expander("🔧 LaTeX编译结果"):
            if compile_result.success:
                st.success(f"✅ 编译成功 - 用时: {compile_result.compile_time:.2f}秒")
                st.info(f"📄 PDF文件: {compile_result.pdf_path}")
            else:
                st.error(f"❌ 编译失败: {compile_result.error_message}")
                if compile_result.log_content:
                    st.code(compile_result.log_content, language='text')
    
    # 🆕 显示音频生成结果
    if result.get('audio_result'):
        audio_result = result['audio_result']
        with st.expander("🔊 TTS音频生成结果"):
            if audio_result.audio_file and os.path.exists(audio_result.audio_file):
                st.success(f"✅ 音频生成成功")
                col_audio1, col_audio2 = st.columns(2)
                
                with col_audio1:
                    st.info(f"🎤 总时长: {audio_result.total_duration:.1f}秒")
                    st.info(f"⏱️ 生成用时: {audio_result.generation_time:.1f}秒")
                    st.info(f"🔧 使用引擎: {audio_result.engine_used}")
                
                with col_audio2:
                    st.info(f"📊 音频片段: {len(audio_result.segments)}个")
                    
                    if audio_result.warnings:
                        st.warning("⚠️ 警告信息:")
                        for warning in audio_result.warnings:
                            st.text(f"   • {warning}")
                
                # 音频播放器
                st.subheader("🎵 音频预览")
                try:
                    with open(audio_result.audio_file, 'rb') as audio_file:
                        audio_bytes = audio_file.read()
                        st.audio(audio_bytes, format='audio/mp3')
                except Exception as e:
                    st.error(f"音频预览失败: {e}")
                
                # 音频片段详情
                if audio_result.segments:
                    st.subheader("📋 音频片段详情")
                    for i, segment in enumerate(audio_result.segments):
                        st.text(f"{i+1}. {segment.content_preview} ({segment.duration:.1f}秒)")
                        
            else:
                st.error("❌ 音频生成失败")
                if audio_result.warnings:
                    st.warning("错误信息:")
                    for warning in audio_result.warnings:
                        st.text(f"   • {warning}")
    
    # 🎬 显示视频生成结果
    if result.get('video_result'):
        video_result = result['video_result']
        with st.expander("🎬 演示视频生成结果"):
            if video_result.success and video_result.video_path and os.path.exists(video_result.video_path):
                st.success(f"✅ 视频生成成功")
                col_video1, col_video2 = st.columns(2)
                
                with col_video1:
                    st.info(f"🎬 总时长: {video_result.duration:.1f}秒")
                    st.info(f"📏 分辨率: {video_result.resolution}")
                    st.info(f"📄 幻灯片数: {video_result.total_slides}张")
                
                with col_video2:
                    st.info(f"📁 文件大小: {video_result.file_size/1024/1024:.1f}MB")
                    st.info(f"⏱️ 生成用时: {video_result.generation_time:.1f}秒")
                    st.info(f"🎯 同步精度: {video_result.sync_accuracy_ms:.1f}ms")
                
                # 视频预览
                st.subheader("🎬 视频预览")
                try:
                    with open(video_result.video_path, 'rb') as video_file:
                        video_bytes = video_file.read()
                        st.video(video_bytes)
                except Exception as e:
                    st.error(f"视频预览失败: {e}")
                
                # 视频详情
                if hasattr(video_result, 'processing_steps') and video_result.processing_steps:
                    st.subheader("📋 生成步骤详情")
                    for step_name, step_info in video_result.processing_steps.items():
                        st.text(f"• {step_name}: {step_info}")
                        
                if video_result.warnings:
                    st.warning("⚠️ 警告信息:")
                    for warning in video_result.warnings:
                        st.text(f"   • {warning}")
                        
            else:
                st.error("❌ 视频生成失败")
                if video_result and video_result.error_message:
                    st.error(f"错误信息: {video_result.error_message}")
                if video_result and video_result.warnings:
                    st.warning("警告信息:")
                    for warning in video_result.warnings:
                        st.text(f"   • {warning}")
    
    # 显示警告信息
    if result.get('warnings'):
        with st.expander("⚠️ 警告信息"):
            for warning in result['warnings']:
                st.warning(warning)
    
    # 下载区域
    st.subheader("📥 下载结果")
    
    # 根据是否有视频结果决定列数
    has_video = result.get('video_result') and result['video_result'].success and result['video_result'].video_path
    if has_video:
        col_download1, col_download2, col_download3, col_download4, col_download5 = st.columns(5)
    else:
        col_download1, col_download2, col_download3, col_download4 = st.columns(4)
    
    with col_download1:
        if result.get('latex_code'):
            st.download_button(
                label="📄 下载LaTeX代码",
                data=result['latex_code'],
                file_name="generated_slides.tex",
                mime="text/plain"
            )
    
    with col_download2:
        if result.get('script_content'):
            st.download_button(
                label="🎤 下载演讲稿",
                data=result['script_content'],
                file_name="presentation_script.txt",
                mime="text/plain"
            )
    
    with col_download3:
        # PDF下载（如果编译成功）
        if (result.get('compile_result') and 
            result['compile_result'].success and 
            result['compile_result'].pdf_path and 
            os.path.exists(result['compile_result'].pdf_path)):
            
            with open(result['compile_result'].pdf_path, 'rb') as pdf_file:
                st.download_button(
                    label="📊 下载PDF幻灯片",
                    data=pdf_file.read(),
                    file_name="generated_slides.pdf",
                    mime="application/pdf"
                )
    
    with col_download4:
        # 🆕 音频下载（如果生成成功）
        if (result.get('audio_result') and 
            result['audio_result'].audio_file and 
            os.path.exists(result['audio_result'].audio_file)):
            
            with open(result['audio_result'].audio_file, 'rb') as audio_file:
                st.download_button(
                    label="🔊 下载音频文件",
                    data=audio_file.read(),
                    file_name="presentation_audio.mp3",
                    mime="audio/mp3"
                )
    
    # 🎬 视频下载（如果生成成功且有第5列）
    if has_video:
        with col_download5:
            if os.path.exists(result['video_result'].video_path):
                with open(result['video_result'].video_path, 'rb') as video_file:
                    st.download_button(
                        label="🎬 下载视频文件",
                        data=video_file.read(),
                        file_name="presentation_video.mp4",
                        mime="video/mp4"
                    )
    
    # 调试信息
    if show_debug:
        with st.expander("🔍 调试信息"):
            debug_info = f"""
=== Paper2Meeting 调试信息 ===

处理统计:
- 总处理时间: {result['total_time']:.2f}秒
- 生成时间: {result['generation_time']:.2f}秒
- LLM优化: {'已应用' if result['optimization_applied'] else '未应用'}

论文信息:
- 标题: {result['title']}
- 章节数量: {result['sections_count']}
- 页面数量: {result['page_count']}
- 文档结构: {list(result['sections'].keys())}

生成结果:
- 幻灯片数量: {result['slides_count']}
- LaTeX代码长度: {len(result['latex_code']):,} 字符
- 演讲稿长度: {len(result.get('script_content', '')):,} 字符

编译状态:
- 编译尝试: {'是' if result.get('compile_result') else '否'}
- 编译成功: {'是' if result.get('compile_result') and result['compile_result'].success else '否'}

警告信息:
{chr(10).join(['- ' + w for w in result.get('warnings', [])])}
            """
            st.code(debug_info, language='text')
            
            st.download_button(
                label="🔍 下载调试信息",
                data=debug_info,
                file_name="debug_info.txt",
                mime="text/plain"
            )
    
    # LaTeX代码预览
    with st.expander("👀 LaTeX代码预览"):
        if result.get('latex_code'):
            preview_length = 3000
            latex_preview = result['latex_code'][:preview_length]
            if len(result['latex_code']) > preview_length:
                latex_preview += "\n\n... (显示前3000字符，点击下载查看完整代码)"
            st.code(latex_preview, language='latex')

# 页面底部信息
def show_footer():
    """显示页面底部信息"""
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🎯 v0.3.2 新功能")
        st.markdown("""
        - ✅ LLM智能内容优化
        - ✅ 自动LaTeX编译
        - ✅ 演讲稿自动生成
        - 🆕 **TTS音频生成**
        - 🆕 **演示视频生成**
        - 🆕 **多引擎支持**
        - ✅ 完整错误处理
        - ✅ 实时进度显示
        """)
    
    with col2:
        st.markdown("### 💡 技术特色")
        st.markdown("""
        - 🤖 通义千问API集成
        - 📊 增强型Beamer生成器
        - 🔧 跨平台LaTeX编译
        - 🎨 智能内容优化
        - 🔊 **Edge-TTS高质量语音**
        - 🎵 **音频处理与优化**
        - 🎬 **FFmpeg视频编码**
        - 📋 模块化架构设计
        """)
    
    with col3:
        st.markdown("### 🔄 下一步计划")
        st.markdown("""
        - ✅ **TTS音频生成** (已完成)
        - ✅ **演示视频生成** (已完成)
        - 🎨 学术海报生成
        - 📝 Word文档支持
        - 🌐 在线部署
        - 🎯 多语言支持
        """)

if __name__ == "__main__":
    main()
    show_footer() 