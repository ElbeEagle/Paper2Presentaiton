"""
Paper2Meeting 演示生成协调器模块
负责编排和协调各个生成器组件的工作流程
"""

from .presentation_orchestrator import (
    PresentationOrchestrator,
    PresentationGenerationConfig,
    CompletePresentationResult,
    create_presentation_orchestrator
)

__all__ = [
    'PresentationOrchestrator',
    'PresentationGenerationConfig', 
    'CompletePresentationResult',
    'create_presentation_orchestrator'
]

# 版本信息
__version__ = "0.3.2" 