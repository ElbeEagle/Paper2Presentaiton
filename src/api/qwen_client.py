"""
Qwen API客户端
基于用户提供的Qwen API示例实现的客户端类
"""

import os
import time
import json
from typing import Dict, List, Optional, Any
from openai import OpenAI
from loguru import logger
from dataclasses import dataclass


@dataclass 
class QwenResponse:
    """Qwen API响应数据结构"""
    content: str
    usage: Dict[str, int]
    model: str
    finish_reason: str


class QwenAPIClient:
    """
    Qwen API客户端
    支持内容生成、重试机制、错误处理等功能
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen3-14b"):
        """
        初始化Qwen API客户端
        
        Args:
            api_key: API密钥，如果为None则从环境变量获取
            model: 使用的模型名称
        """
        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        self.model = model
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.max_retries = 3
        self.timeout = 60
        
        if not self.api_key:
            raise ValueError("API key is required. Please set DASHSCOPE_API_KEY environment variable or pass api_key parameter.")
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout
        )
        
        logger.info(f"Qwen API客户端初始化完成，使用模型: {self.model}")
    
    def generate_text(self, prompt: str, system_prompt: str = "", **kwargs) -> QwenResponse:
        """
        生成文本内容
        
        Args:
            prompt: 用户输入提示
            system_prompt: 系统提示（可选）
            **kwargs: 其他参数（temperature, max_tokens等）
            
        Returns:
            QwenResponse: 生成的响应
        """
        messages = []
        
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        
        messages.append({'role': 'user', 'content': prompt})
        
        # 设置默认参数
        generation_params = {
            'model': self.model,
            'messages': messages,
            'temperature': kwargs.get('temperature', 0.7),
            'max_tokens': kwargs.get('max_tokens', 2000),
            'top_p': kwargs.get('top_p', 0.9),
            'stream': False,  # 明确指定非流式调用
        }
        
        # 为Dashscope API添加特殊参数
        generation_params['extra_body'] = {
            'enable_thinking': False
        }
        
        return self._robust_api_call(generation_params)
    
    def generate_slide_content(self, paper_content: str, slide_type: str = "content") -> str:
        """
        为幻灯片生成优化内容
        
        Args:
            paper_content: 论文内容
            slide_type: 幻灯片类型 (content, abstract, conclusion等)
            
        Returns:
            str: 优化后的幻灯片内容
        """
        if slide_type == "abstract":
            system_prompt = """You are an academic writing expert specializing in converting paper abstracts into slide-appropriate formats.
Requirements:
1. Extract core viewpoints and highlight innovations
2. Use concise academic language in English only
3. Clear structure, easy to understand
4. Suitable for oral presentation
5. Output only in English, no Chinese characters"""
            
            prompt = f"""Please optimize the following paper abstract for academic slide content:

Paper Abstract:
{paper_content}

Please output optimized slide content in English, using bullet points to highlight key information."""

        elif slide_type == "content":
            system_prompt = """You are an academic presentation expert specializing in converting complex paper content into slide-appropriate formats.
Requirements:
1. Maintain technical accuracy
2. Simplify complex concepts for easy understanding
3. Highlight key points and innovations
4. Suitable for 15-20 minute academic presentations
5. Output only in English, no Chinese characters"""
            
            prompt = f"""Please optimize the following paper section content for academic slide presentation:

Paper Content:
{paper_content[:3000]}...

Requirements:
1. Extract 3-5 core points
2. Express each point using concise academic English
3. Maintain technical accuracy
4. Suitable for oral presentation
5. Use only English, no Chinese characters

Please output formatted slide content in English."""

        elif slide_type == "presentation_script":
            system_prompt = """You are an academic presentation expert specializing in writing presentation scripts for academic slides.
Requirements:
1. Natural and fluent language suitable for oral expression
2. Include appropriate transitions and connective words
3. Duration control of 1-2 minutes
4. Highlight key points, easy for audience to understand
5. Output only in English, no Chinese characters"""
            
            prompt = f"""Please write a presentation script for the following slide content:

Slide Content:
{paper_content}

Requirements:
1. Natural conversational English expression
2. Include opening and transition phrases
3. Duration of approximately 60-90 seconds
4. Highlight key content
5. Suitable for academic conference presentations
6. Use only English, no Chinese characters

Please output a complete presentation script in English."""
        
        else:
            system_prompt = "You are an academic writing assistant helping to optimize academic content expression. Use only English, no Chinese characters."
            prompt = f"Please optimize the following academic content in English:\n\n{paper_content}"
        
        try:
            response = self.generate_text(prompt, system_prompt, temperature=0.3)
            return response.content
        except Exception as e:
            logger.error(f"生成幻灯片内容失败: {e}")
            return paper_content  # 失败时返回原内容
    
    def improve_latex_content(self, latex_content: str, context: str = "") -> str:
        """
        优化LaTeX内容的表达
        
        Args:
            latex_content: 原始LaTeX内容
            context: 上下文信息
            
        Returns:
            str: 优化后的内容
        """
        system_prompt = """你是LaTeX和学术写作专家，专门优化学术幻灯片的内容表达。
要求：
1. 保持LaTeX格式不变
2. 优化学术表达，使其更清晰易懂
3. 保持技术准确性
4. 适合学术报告的节奏"""
        
        prompt = f"""请优化以下LaTeX幻灯片内容的表达：

上下文：{context}

LaTeX内容：
{latex_content}

要求：
1. 保持所有LaTeX命令和格式不变
2. 只优化文本内容的表达
3. 使语言更适合口头报告
4. 保持学术严谨性

请输出优化后的LaTeX内容。"""
        
        try:
            response = self.generate_text(prompt, system_prompt, temperature=0.2)
            return response.content
        except Exception as e:
            logger.error(f"优化LaTeX内容失败: {e}")
            return latex_content
    
    def _robust_api_call(self, params: Dict[str, Any]) -> QwenResponse:
        """
        带重试机制的API调用
        
        Args:
            params: API调用参数
            
        Returns:
            QwenResponse: API响应
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"正在调用Qwen API (尝试 {attempt + 1}/{self.max_retries})...")
                
                response = self.client.chat.completions.create(**params)
                
                # 验证响应
                if not response.choices or not response.choices[0].message:
                    raise ValueError("空响应或格式错误")
                
                content = response.choices[0].message.content
                logger.info(f"API响应内容: '{content}' (长度: {len(content) if content else 0})")
                if not content or len(content.strip()) < 3:  # 降低验证阈值
                    raise ValueError(f"响应内容过短或为空: '{content}'")
                
                logger.info("Qwen API调用成功")
                
                return QwenResponse(
                    content=content,
                    usage=response.usage.model_dump() if response.usage else {},
                    model=response.model,
                    finish_reason=response.choices[0].finish_reason or "unknown"
                )
                
            except Exception as e:
                last_exception = e
                logger.warning(f"Qwen API调用失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                
                if attempt < self.max_retries - 1:
                    # 指数退避策略
                    wait_time = (2 ** attempt) + 1
                    logger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    logger.error("所有重试均失败")
        
        raise RuntimeError(f"Qwen API调用彻底失败: {last_exception}")
    
    def test_connection(self) -> bool:
        """
        测试API连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            response = self.generate_text(
                "你好，请回复'连接成功'", 
                temperature=0.1, 
                max_tokens=50
            )
            
            success = "连接成功" in response.content or "成功" in response.content
            if success:
                logger.info("Qwen API连接测试成功")
            else:
                logger.warning(f"Qwen API响应异常: {response.content}")
            
            return success
            
        except Exception as e:
            logger.error(f"Qwen API连接测试失败: {e}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        获取模型信息
        
        Returns:
            Dict: 模型信息
        """
        return {
            "model": self.model,
            "base_url": self.base_url,
            "max_retries": self.max_retries,
            "timeout": self.timeout,
            "api_key_set": bool(self.api_key)
        }


# 使用示例
if __name__ == "__main__":
    # 测试用例
    try:
        client = QwenAPIClient()
        
        # 连接测试
        if client.test_connection():
            print("✅ API连接正常")
            
            # 生成测试
            test_content = "这是一篇关于机器学习的论文摘要..."
            result = client.generate_slide_content(test_content, "abstract")
            print(f"生成结果: {result[:200]}...")
            
        else:
            print("❌ API连接失败")
            
    except Exception as e:
        print(f"测试失败: {e}") 