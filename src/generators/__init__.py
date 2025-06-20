"""
Paper2Meeting 生成器模块
包含各种类型的生成器：Beamer幻灯片、增强版生成器、演讲稿生成器等
"""

from .beamer_generator import BeamerGenerator, SlideContent
from .enhanced_beamer_generator import EnhancedBeamerGenerator, EnhancedGenerationResult
from .script_generator import ScriptGenerator, ScriptSegment, ScriptGenerationResult

__all__ = [
    'BeamerGenerator',
    'SlideContent', 
    'EnhancedBeamerGenerator',
    'EnhancedGenerationResult',
    'ScriptGenerator',
    'ScriptSegment',
    'ScriptGenerationResult'
] 