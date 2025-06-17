"""
文档解析模块
支持PDF、Word、LaTeX等格式的论文解析
"""

from .pdf_parser import PDFParser

# TODO: 待实现
# from .docx_parser import DocxParser
# from .latex_parser import LaTeXParser

__all__ = ["PDFParser"] 