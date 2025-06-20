"""
演讲稿生成器
从幻灯片内容生成演示演讲稿
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from loguru import logger

from src.api.qwen_client import QwenAPIClient
from src.generators.beamer_generator import SlideContent
from config import Config


@dataclass
class ScriptSegment:
    """演讲稿片段"""
    slide_index: int
    slide_title: str
    script: str
    estimated_duration: float
    slide_type: str
    
    
@dataclass
class ScriptGenerationResult:
    """演讲稿生成结果"""
    segments: List[ScriptSegment]
    total_estimated_duration: float
    generation_time: float
    success: bool
    error_message: Optional[str] = None
    warnings: List[str] = None
    

class ScriptGenerator:
    """
    演讲稿生成器
    基于幻灯片内容生成结构化的演示演讲稿
    """
    
    def __init__(self, qwen_api_key: Optional[str] = None):
        """
        初始化演讲稿生成器
        
        Args:
            qwen_api_key: Qwen API密钥
        """
        try:
            self.qwen_client = QwenAPIClient(api_key=qwen_api_key or Config.QWEN_API_KEY)
            self.llm_available = True
            logger.info("演讲稿生成器：Qwen API客户端初始化成功")
        except Exception as e:
            logger.warning(f"演讲稿生成器：Qwen API初始化失败: {e}")
            self.qwen_client = None
            self.llm_available = False
    
    def generate_presentation_script(self, slides: List[SlideContent]) -> ScriptGenerationResult:
        """
        生成完整的演示演讲稿
        
        Args:
            slides: 幻灯片列表
            
        Returns:
            ScriptGenerationResult: 演讲稿生成结果
        """
        import time
        start_time = time.time()
        
        if not self.llm_available:
            return ScriptGenerationResult(
                segments=[],
                total_estimated_duration=0.0,
                generation_time=0.0,
                success=False,
                error_message="LLM不可用，无法生成演讲稿"
            )
        
        segments = []
        warnings = []
        total_duration = 0.0
        
        logger.info(f"开始生成演讲稿，共{len(slides)}张幻灯片")
        
        for i, slide in enumerate(slides):
            # 跳过不需要演讲稿的幻灯片类型
            if slide.slide_type in ["title", "outline"]:
                logger.debug(f"跳过幻灯片 {i+1} (类型: {slide.slide_type})")
                continue
            
            try:
                # 生成演讲稿内容
                script_content = self._generate_single_script(slide, i)
                
                if script_content:
                    # 估算演讲时长
                    estimated_duration = self._estimate_script_duration(script_content)
                    
                    segment = ScriptSegment(
                        slide_index=i,
                        slide_title=slide.title,
                        script=script_content,
                        estimated_duration=estimated_duration,
                        slide_type=slide.slide_type
                    )
                    
                    segments.append(segment)
                    total_duration += estimated_duration
                    
                    logger.debug(f"生成演讲稿 {i+1}/{len(slides)} - {estimated_duration:.1f}秒")
                else:
                    warnings.append(f"幻灯片 {i+1} 演讲稿生成为空")
                
            except Exception as e:
                logger.warning(f"生成幻灯片 {i+1} 演讲稿失败: {e}")
                warnings.append(f"幻灯片 {i+1} 演讲稿生成失败: {e}")
                continue
        
        generation_time = time.time() - start_time
        
        logger.info(f"演讲稿生成完成：{len(segments)}个片段，总时长 {total_duration:.1f}秒，用时 {generation_time:.2f}秒")
        
        return ScriptGenerationResult(
            segments=segments,
            total_estimated_duration=total_duration,
            generation_time=generation_time,
            success=len(segments) > 0,
            error_message=None if len(segments) > 0 else "未能生成任何演讲稿片段",
            warnings=warnings if warnings else None
        )
    
    def _generate_single_script(self, slide: SlideContent, slide_index: int) -> str:
        """
        生成单张幻灯片的演讲稿
        
        Args:
            slide: 幻灯片内容
            slide_index: 幻灯片索引
            
        Returns:
            str: 演讲稿内容
        """
        try:
            # 根据幻灯片类型调整提示词
            if slide.slide_type == "abstract":
                prompt_type = "presentation_script_abstract"
            elif slide.slide_type == "conclusion":
                prompt_type = "presentation_script_conclusion"
            else:
                prompt_type = "presentation_script"
            
            # 构建上下文信息
            context = f"""
            幻灯片标题: {slide.title}
            幻灯片类型: {slide.slide_type}
            幻灯片序号: {slide_index + 1}
            内容概要: {slide.content[:200]}...
            """
            
            # 调用LLM生成演讲稿
            script_content = self.qwen_client.generate_slide_content(
                slide.content, prompt_type
            )
            
            return script_content.strip() if script_content else ""
            
        except Exception as e:
            logger.error(f"生成单张幻灯片演讲稿失败: {e}")
            return ""
    
    def _estimate_script_duration(self, script: str) -> float:
        """
        估算演讲稿的演讲时长
        
        Args:
            script: 演讲稿文本
            
        Returns:
            float: 估算时长（秒）
        """
        if not script:
            return 0.0
        
        # 基于字符数和语速估算
        # 英文：平均150-200词/分钟，平均5字符/词 = 750-1000字符/分钟
        # 中文：平均200-250字/分钟
        
        char_count = len(script)
        
        # 检测主要语言（简单启发式）
        chinese_chars = sum(1 for char in script if '\u4e00' <= char <= '\u9fff')
        chinese_ratio = chinese_chars / char_count if char_count > 0 else 0
        
        if chinese_ratio > 0.3:
            # 中文为主：220字/分钟
            words_per_minute = 220
            duration_minutes = char_count / words_per_minute
        else:
            # 英文为主：900字符/分钟
            words_per_minute = 900
            duration_minutes = char_count / words_per_minute
        
        # 转换为秒，并添加停顿时间
        duration_seconds = duration_minutes * 60
        
        # 为自然停顿添加15%的时间
        duration_seconds *= 1.15
        
        # 最少5秒，最多60秒（单张幻灯片）
        return max(5.0, min(60.0, duration_seconds))
    
    def optimize_script_for_tts(self, script: str) -> str:
        """
        为TTS优化演讲稿文本
        
        Args:
            script: 原始演讲稿
            
        Returns:
            str: 优化后的演讲稿
        """
        if not script or not self.llm_available:
            return script
        
        try:
            # 调用LLM优化TTS文本
            optimized = self.qwen_client.optimize_for_tts(script)
            return optimized if optimized else script
        except Exception as e:
            logger.warning(f"TTS优化失败: {e}")
            return script
    
    def validate_environment(self) -> Dict[str, Any]:
        """
        验证演讲稿生成环境
        
        Returns:
            Dict[str, Any]: 环境验证结果
        """
        result = {
            "llm_available": self.llm_available,
            "ready": self.llm_available
        }
        
        if self.llm_available:
            try:
                test_success = self.qwen_client.test_connection()
                result["connection_test"] = test_success
                result["model_info"] = self.qwen_client.get_model_info()
            except Exception as e:
                result["connection_error"] = str(e)
                result["ready"] = False
        
        return result
    
    def estimate_generation_time(self, slide_count: int) -> float:
        """
        估算演讲稿生成时间
        
        Args:
            slide_count: 幻灯片数量
            
        Returns:
            float: 估算时间（秒）
        """
        if not self.llm_available:
            return 0.0
        
        # 基于经验：每张幻灯片约1-2秒生成时间
        base_time_per_slide = 1.5
        total_time = slide_count * base_time_per_slide
        
        # 添加API调用开销
        api_overhead = slide_count * 0.3
        
        return total_time + api_overhead


# 工厂函数
def create_script_generator(qwen_api_key: Optional[str] = None) -> ScriptGenerator:
    """
    创建演讲稿生成器实例
    
    Args:
        qwen_api_key: Qwen API密钥
        
    Returns:
        ScriptGenerator: 演讲稿生成器实例
    """
    return ScriptGenerator(qwen_api_key=qwen_api_key)


# 使用示例
if __name__ == "__main__":
    try:
        # 创建生成器
        generator = create_script_generator()
        
        # 验证环境
        validation = generator.validate_environment()
        print(f"演讲稿生成器环境验证: {validation}")
        
        if validation["ready"]:
            print("✅ 演讲稿生成器准备就绪!")
        else:
            print("❌ 演讲稿生成器不可用")
            
    except Exception as e:
        print(f"初始化失败: {e}") 