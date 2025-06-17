"""
PDF文档解析器
借鉴gpt_academic项目的PDF处理技术，实现高质量的PDF解析
"""

import os
import re
import fitz  # PyMuPDF
import pdfplumber
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from loguru import logger

@dataclass
class PDFContent:
    """PDF解析结果的数据结构"""
    text: str
    title: str
    abstract: str
    sections: Dict[str, str]
    figures: List[Dict]
    tables: List[Dict]
    references: str
    metadata: Dict

class PDFParser:
    """
    PDF文档解析器
    支持多种解析策略，智能提取论文结构
    """
    
    def __init__(self):
        self.supported_formats = ['.pdf']
        
    def parse(self, file_path: str) -> PDFContent:
        """
        解析PDF文档
        
        Args:
            file_path: PDF文件路径
            
        Returns:
            PDFContent: 解析后的结构化内容
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF文件不存在: {file_path}")
            
        if not file_path.lower().endswith('.pdf'):
            raise ValueError("只支持PDF格式文件")
            
        logger.info(f"开始解析PDF文件: {file_path}")
        
        # 1. 提取文本内容
        raw_text = self._extract_text_content(file_path)
        
        # 2. 清理和结构化文本
        cleaned_text = self._clean_text(raw_text)
        
        # 3. 提取图表
        figures, tables = self._extract_figures_and_tables(file_path)
        
        # 4. 识别论文结构
        title, abstract, sections, references = self._identify_paper_structure(cleaned_text)
        
        # 5. 提取元数据
        metadata = self._extract_metadata(file_path)
        
        return PDFContent(
            text=cleaned_text,
            title=title,
            abstract=abstract,
            sections=sections,
            figures=figures,
            tables=tables,
            references=references,
            metadata=metadata
        )
    
    def _extract_text_content(self, file_path: str) -> str:
        """
        多策略文本提取
        优先使用pdfplumber，fallback到PyMuPDF
        """
        text_content = ""
        
        try:
            # 策略1: 使用pdfplumber（更准确的文本提取）
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
            
            if text_content.strip():
                logger.info("使用pdfplumber成功提取文本")
                return text_content
                
        except Exception as e:
            logger.warning(f"pdfplumber提取失败: {e}")
        
        try:
            # 策略2: 使用PyMuPDF作为备选
            doc = fitz.open(file_path)
            for page in doc:
                text_content += page.get_text() + "\n"
            doc.close()
            
            logger.info("使用PyMuPDF成功提取文本")
            return text_content
            
        except Exception as e:
            logger.error(f"所有PDF解析方法都失败: {e}")
            raise RuntimeError("无法解析PDF文件")
    
    def _clean_text(self, raw_text: str) -> str:
        """
        智能文本清理
        借鉴gpt_academic的文本清理策略
        """
        text = raw_text
        
        # 1. 移除页眉页脚（包含页码的行）
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            # 跳过可能的页码行
            if re.match(r'^\d+$', line):
                continue
            # 跳过过短的行
            if len(line) < 3:
                continue
            cleaned_lines.append(line)
        
        # 2. 合并被分割的段落
        text = self._merge_broken_paragraphs(cleaned_lines)
        
        # 3. 清理多余的空行
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        # 4. 标准化空格
        text = re.sub(r' +', ' ', text)
        
        return text.strip()
    
    def _merge_broken_paragraphs(self, lines: List[str]) -> str:
        """
        合并被分割的段落
        借鉴gpt_academic的段落合并逻辑
        """
        merged_lines = []
        current_paragraph = ""
        
        for line in lines:
            if not line:
                if current_paragraph:
                    merged_lines.append(current_paragraph)
                    current_paragraph = ""
                merged_lines.append("")
                continue
            
            # 如果当前行以小写字母开头，可能是段落的继续
            if current_paragraph and line[0].islower():
                current_paragraph += " " + line
            else:
                if current_paragraph:
                    merged_lines.append(current_paragraph)
                current_paragraph = line
        
        if current_paragraph:
            merged_lines.append(current_paragraph)
        
        return '\n'.join(merged_lines)
    
    def _extract_figures_and_tables(self, file_path: str) -> Tuple[List[Dict], List[Dict]]:
        """
        提取图表信息
        """
        figures = []
        tables = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # 提取表格
                    page_tables = page.extract_tables()
                    for table_idx, table in enumerate(page_tables):
                        if table:
                            tables.append({
                                'page': page_num + 1,
                                'index': table_idx,
                                'data': table,
                                'bbox': None  # 可以后续添加位置信息
                            })
                    
                    # 提取图片（基础信息）
                    images = page.images
                    for img_idx, img in enumerate(images):
                        figures.append({
                            'page': page_num + 1,
                            'index': img_idx,
                            'bbox': (img['x0'], img['top'], img['x1'], img['bottom']),
                            'width': img['width'],
                            'height': img['height']
                        })
                        
        except Exception as e:
            logger.warning(f"图表提取失败: {e}")
        
        return figures, tables
    
    def _identify_paper_structure(self, text: str) -> Tuple[str, str, Dict[str, str], str]:
        """
        识别论文结构
        提取标题、摘要、章节、参考文献
        """
        # 提取标题（通常在文档开头）
        title = self._extract_title(text)
        
        # 提取摘要
        abstract = self._extract_abstract(text)
        
        # 提取章节
        sections = self._extract_sections(text)
        
        # 提取参考文献
        references = self._extract_references(text)
        
        return title, abstract, sections, references
    
    def _extract_title(self, text: str) -> str:
        """提取论文标题"""
        lines = text.split('\n')[:10]  # 只检查前10行
        
        for line in lines:
            line = line.strip()
            # 标题通常比较长，包含多个单词
            if len(line) > 10 and len(line.split()) >= 3:
                # 排除明显的作者信息或其他内容
                if not re.search(r'@|email|university|department|abstract', line.lower()):
                    return line
        
        return "Unknown Title"
    
    def _extract_abstract(self, text: str) -> str:
        """提取摘要"""
        # 查找Abstract关键词
        pattern = r'(?i)\babstract\b\s*[:\-]?\s*(.*?)(?=\n\s*(?:keywords|introduction|1\.|i\.|background))'
        match = re.search(pattern, text, re.DOTALL)
        
        if match:
            abstract = match.group(1).strip()
            # 清理和限制长度
            abstract = re.sub(r'\s+', ' ', abstract)
            return abstract[:1000]  # 限制摘要长度
        
        return "Abstract not found"
    
    def _extract_sections(self, text: str) -> Dict[str, str]:
        """提取论文章节"""
        sections = {}
        
        # 查找章节标题的模式
        section_patterns = [
            r'(?i)^(\d+\.?\s+)([A-Z][^.!?]*?)$',  # 1. Introduction
            r'(?i)^([IVX]+\.?\s+)([A-Z][^.!?]*?)$',  # I. Introduction
            r'(?i)^([A-Z][A-Z\s]+)$'  # INTRODUCTION
        ]
        
        lines = text.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # 检查是否是章节标题
            is_section = False
            for pattern in section_patterns:
                if re.match(pattern, line):
                    # 保存前一个章节
                    if current_section and current_content:
                        sections[current_section] = '\n'.join(current_content)
                    
                    current_section = line
                    current_content = []
                    is_section = True
                    break
            
            if not is_section and current_section:
                current_content.append(line)
        
        # 保存最后一个章节
        if current_section and current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _extract_references(self, text: str) -> str:
        """提取参考文献"""
        # 查找References或Bibliography部分
        pattern = r'(?i)(references|bibliography)\s*\n(.*?)(?=\n\s*(?:appendix|acknowledgment|$))'
        match = re.search(pattern, text, re.DOTALL)
        
        if match:
            return match.group(2).strip()
        
        return "References not found"
    
    def _extract_metadata(self, file_path: str) -> Dict:
        """提取PDF元数据"""
        metadata = {}
        
        try:
            doc = fitz.open(file_path)
            pdf_metadata = doc.metadata
            
            metadata.update({
                'file_size': os.path.getsize(file_path),
                'page_count': doc.page_count,
                'title': pdf_metadata.get('title', ''),
                'author': pdf_metadata.get('author', ''),
                'subject': pdf_metadata.get('subject', ''),
                'creator': pdf_metadata.get('creator', ''),
                'producer': pdf_metadata.get('producer', ''),
                'creation_date': pdf_metadata.get('creationDate', ''),
                'modification_date': pdf_metadata.get('modDate', '')
            })
            
            doc.close()
            
        except Exception as e:
            logger.warning(f"元数据提取失败: {e}")
            metadata = {'error': str(e)}
        
        return metadata


# 使用示例和测试
if __name__ == "__main__":
    parser = PDFParser()
    
    # 测试用例
    test_file = "examples/sample_paper.pdf"
    if os.path.exists(test_file):
        try:
            result = parser.parse(test_file)
            print(f"标题: {result.title}")
            print(f"摘要: {result.abstract[:200]}...")
            print(f"章节数量: {len(result.sections)}")
            print(f"图表数量: {len(result.figures)}")
            print(f"表格数量: {len(result.tables)}")
        except Exception as e:
            print(f"解析失败: {e}")
    else:
        print("请在examples/目录下放置测试PDF文件") 