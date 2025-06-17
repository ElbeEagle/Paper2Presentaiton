"""
增强版Beamer幻灯片生成器
集成Qwen API智能优化和LaTeX自动编译功能
"""

import os
import tempfile
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path
from loguru import logger

from src.api.qwen_client import QwenAPIClient
from src.compilers.latex_compiler import LaTeXCompiler, CompileResult
from src.generators.beamer_generator import BeamerGenerator, SlideContent
from src.parsers.pdf_parser import PDFContent
from config import Config


@dataclass
class EnhancedGenerationResult:
    """增强生成结果"""
    latex_code: str
    slides: List[SlideContent]
    compile_result: Optional[CompileResult]
    optimization_applied: bool
    generation_time: float
    warnings: List[str]


class EnhancedBeamerGenerator:
    """
    增强版Beamer幻灯片生成器
    支持LLM智能优化和自动LaTeX编译
    """
    
    def __init__(self, qwen_api_key: Optional[str] = None, texlive_path: Optional[str] = None):
        """
        初始化增强版生成器
        
        Args:
            qwen_api_key: Qwen API密钥
            texlive_path: TeXLive安装路径
        """
        # 初始化基础生成器
        self.base_generator = BeamerGenerator()
        
        # 初始化LLM客户端
        try:
            self.qwen_client = QwenAPIClient(api_key=qwen_api_key or Config.QWEN_API_KEY)
            self.llm_available = True
            logger.info("Qwen API客户端初始化成功")
        except Exception as e:
            logger.warning(f"Qwen API初始化失败: {e}")
            self.qwen_client = None
            self.llm_available = False
        
        # 初始化LaTeX编译器
        try:
            self.latex_compiler = LaTeXCompiler(texlive_path=texlive_path or Config.TEXLIVE_PATH or None)
            self.latex_available = True
            logger.info("LaTeX编译器初始化成功")
        except Exception as e:
            logger.warning(f"LaTeX编译器初始化失败: {e}")
            self.latex_compiler = None
            self.latex_available = False
        
        # 生成配置
        self.max_slides = Config.MAX_SLIDES
        self.enable_optimization = True
        self.auto_compile = True
    
    def generate_presentation(self, pdf_content: PDFContent, 
                            max_slides: Optional[int] = None,
                            output_dir: Optional[str] = None,
                            optimize_content: bool = True,
                            compile_latex: bool = True) -> EnhancedGenerationResult:
        """
        生成完整的演示文稿
        
        Args:
            pdf_content: 解析后的PDF内容
            max_slides: 最大幻灯片数量
            output_dir: 输出目录
            optimize_content: 是否使用LLM优化内容
            compile_latex: 是否自动编译LaTeX
            
        Returns:
            EnhancedGenerationResult: 增强生成结果
        """
        import time
        start_time = time.time()
        
        max_slides = max_slides or self.max_slides
        warnings = []
        
        logger.info("开始增强生成流程...")
        
        # 1. 基础幻灯片生成
        logger.info("生成基础幻灯片结构...")
        base_slides = self.base_generator._generate_slide_structure(pdf_content, max_slides)
        
        # 2. LLM内容优化
        optimized_slides = base_slides
        optimization_applied = False
        
        if optimize_content and self.llm_available:
            logger.info("使用LLM优化幻灯片内容...")
            try:
                optimized_slides = self._optimize_slides_with_llm(base_slides, pdf_content)
                optimization_applied = True
                logger.info("LLM内容优化完成")
            except Exception as e:
                logger.warning(f"LLM优化失败，使用原始内容: {e}")
                warnings.append(f"LLM优化失败: {e}")
        elif optimize_content and not self.llm_available:
            warnings.append("LLM不可用，跳过内容优化")
        
        # 3. 生成LaTeX代码
        logger.info("生成LaTeX代码...")
        latex_code = self.base_generator._render_slides(optimized_slides, pdf_content)
        
        # 4. LaTeX编译
        compile_result = None
        if compile_latex and self.latex_available:
            logger.info("编译LaTeX文档...")
            try:
                compile_result = self._compile_latex_code(latex_code, output_dir)
                if compile_result.success:
                    logger.info(f"LaTeX编译成功: {compile_result.pdf_path}")
                else:
                    logger.error(f"LaTeX编译失败: {compile_result.error_message}")
                    warnings.append(f"编译失败: {compile_result.error_message}")
            except Exception as e:
                logger.error(f"编译过程异常: {e}")
                warnings.append(f"编译异常: {e}")
        elif compile_latex and not self.latex_available:
            warnings.append("LaTeX编译器不可用，跳过编译")
        
        generation_time = time.time() - start_time
        logger.info(f"增强生成完成，用时: {generation_time:.2f}秒")
        
        return EnhancedGenerationResult(
            latex_code=latex_code,
            slides=optimized_slides,
            compile_result=compile_result,
            optimization_applied=optimization_applied,
            generation_time=generation_time,
            warnings=warnings
        )
    
    def _optimize_slides_with_llm(self, slides: List[SlideContent], 
                                 pdf_content: PDFContent) -> List[SlideContent]:
        """
        使用LLM优化幻灯片内容
        
        Args:
            slides: 原始幻灯片列表
            pdf_content: PDF内容（提供上下文）
            
        Returns:
            List[SlideContent]: 优化后的幻灯片列表
        """
        optimized_slides = []
        
        # 准备上下文信息
        context = f"""
        论文标题: {pdf_content.title}
        论文摘要: {pdf_content.abstract[:500]}...
        主要章节: {', '.join(list(pdf_content.sections.keys())[:5])}
        """
        
        for i, slide in enumerate(slides):
            try:
                if slide.slide_type == "title":
                    # 标题页不需要优化
                    optimized_slides.append(slide)
                    continue
                
                elif slide.slide_type == "abstract":
                    # 优化摘要内容
                    optimized_content = self.qwen_client.generate_slide_content(
                        slide.content, "abstract"
                    )
                    optimized_slide = SlideContent(
                        title=slide.title,
                        content=optimized_content,
                        slide_type=slide.slide_type,
                        figure_path=slide.figure_path,
                        notes=slide.notes
                    )
                    optimized_slides.append(optimized_slide)
                
                elif slide.slide_type == "content":
                    # 优化内容幻灯片
                    optimized_content = self.qwen_client.generate_slide_content(
                        slide.content, "content"
                    )
                    optimized_slide = SlideContent(
                        title=slide.title,
                        content=optimized_content,
                        slide_type=slide.slide_type,
                        figure_path=slide.figure_path,
                        notes=slide.notes
                    )
                    optimized_slides.append(optimized_slide)
                
                else:
                    # 其他类型幻灯片保持不变
                    optimized_slides.append(slide)
                
                logger.debug(f"优化幻灯片 {i+1}/{len(slides)}")
                
            except Exception as e:
                logger.warning(f"幻灯片 {i+1} 优化失败: {e}")
                # 优化失败时保留原始内容
                optimized_slides.append(slide)
        
        return optimized_slides
    
    def _compile_latex_code(self, latex_code: str, output_dir: Optional[str] = None) -> CompileResult:
        """
        编译LaTeX代码
        
        Args:
            latex_code: LaTeX源代码
            output_dir: 输出目录
            
        Returns:
            CompileResult: 编译结果
        """
        # 确定输出目录
        if output_dir is None:
            output_dir = Config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建临时TeX文件
        tex_filename = "generated_slides.tex"
        tex_path = os.path.join(output_dir, tex_filename)
        
        # 写入LaTeX代码
        with open(tex_path, 'w', encoding='utf-8') as f:
            f.write(latex_code)
        
        # 编译
        result = self.latex_compiler.compile_beamer(tex_path, output_dir)
        
        return result
    
    def generate_presentation_script(self, slides: List[SlideContent]) -> List[Dict[str, Any]]:
        """
        生成演讲稿
        
        Args:
            slides: 幻灯片列表
            
        Returns:
            List[Dict]: 演讲稿列表
        """
        if not self.llm_available:
            logger.warning("LLM不可用，无法生成演讲稿")
            return []
        
        scripts = []
        
        for i, slide in enumerate(slides):
            if slide.slide_type in ["title", "outline", "conclusion"]:
                # 这些类型不需要详细演讲稿
                continue
            
            try:
                script_content = self.qwen_client.generate_slide_content(
                    slide.content, "presentation_script"
                )
                
                scripts.append({
                    'slide_index': i,
                    'slide_title': slide.title,
                    'script': script_content,
                    'estimated_duration': Config.SLIDE_DURATION,
                    'slide_type': slide.slide_type
                })
                
                logger.debug(f"生成演讲稿 {i+1}/{len(slides)}")
                
            except Exception as e:
                logger.warning(f"生成幻灯片 {i+1} 演讲稿失败: {e}")
                continue
        
        return scripts
    
    def optimize_latex_content(self, latex_code: str, context: str = "") -> str:
        """
        优化LaTeX内容的表达
        
        Args:
            latex_code: 原始LaTeX代码
            context: 上下文信息
            
        Returns:
            str: 优化后的LaTeX代码
        """
        if not self.llm_available:
            return latex_code
        
        try:
            return self.qwen_client.improve_latex_content(latex_code, context)
        except Exception as e:
            logger.warning(f"LaTeX内容优化失败: {e}")
            return latex_code
    
    def validate_environment(self) -> Dict[str, Any]:
        """
        验证生成环境
        
        Returns:
            Dict[str, Any]: 环境验证结果
        """
        validation_result = {
            "qwen_api": {
                "available": self.llm_available,
                "status": "连接正常" if self.llm_available else "连接失败"
            },
            "latex_compiler": {
                "available": self.latex_available,
                "status": "检测成功" if self.latex_available else "未找到"
            },
            "overall_status": self.llm_available or self.latex_available
        }
        
        # 测试Qwen API连接
        if self.llm_available:
            try:
                test_success = self.qwen_client.test_connection()
                validation_result["qwen_api"]["test_result"] = test_success
                validation_result["qwen_api"]["model_info"] = self.qwen_client.get_model_info()
            except Exception as e:
                validation_result["qwen_api"]["test_error"] = str(e)
        
        # 验证LaTeX环境
        if self.latex_available:
            try:
                latex_validation = self.latex_compiler.validate_latex_environment()
                validation_result["latex_compiler"]["details"] = latex_validation
            except Exception as e:
                validation_result["latex_compiler"]["validation_error"] = str(e)
        
        return validation_result
    
    def set_generation_config(self, **kwargs):
        """
        设置生成配置
        
        Args:
            **kwargs: 配置参数
        """
        if 'max_slides' in kwargs:
            self.max_slides = kwargs['max_slides']
        
        if 'enable_optimization' in kwargs:
            self.enable_optimization = kwargs['enable_optimization']
        
        if 'auto_compile' in kwargs:
            self.auto_compile = kwargs['auto_compile']
        
        logger.info(f"生成配置已更新: max_slides={self.max_slides}, "
                   f"optimization={self.enable_optimization}, auto_compile={self.auto_compile}")


# 工厂函数
def create_enhanced_generator(qwen_api_key: Optional[str] = None, 
                            texlive_path: Optional[str] = None) -> EnhancedBeamerGenerator:
    """
    创建增强版生成器实例
    
    Args:
        qwen_api_key: Qwen API密钥
        texlive_path: TeXLive路径
        
    Returns:
        EnhancedBeamerGenerator: 生成器实例
    """
    return EnhancedBeamerGenerator(qwen_api_key=qwen_api_key, texlive_path=texlive_path)


# 使用示例
if __name__ == "__main__":
    try:
        # 创建生成器
        generator = create_enhanced_generator()
        
        # 验证环境
        validation = generator.validate_environment()
        print("环境验证结果:")
        print(f"✅ Qwen API: {validation['qwen_api']['available']}")
        print(f"✅ LaTeX编译器: {validation['latex_compiler']['available']}")
        print(f"✅ 整体状态: {validation['overall_status']}")
        
        if validation['overall_status']:
            print("🎉 增强版生成器准备就绪!")
        else:
            print("⚠️  部分功能不可用")
            
    except Exception as e:
        print(f"初始化失败: {e}") 