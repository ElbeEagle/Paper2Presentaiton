"""
Beamer幻灯片生成器
基于论文内容生成LaTeX Beamer演示文稿
"""

import os
import re
from typing import List, Dict, Optional
from dataclasses import dataclass
from jinja2 import Template
from loguru import logger

from src.parsers.pdf_parser import PDFContent

@dataclass
class SlideContent:
    """单张幻灯片内容"""
    title: str
    content: str
    slide_type: str  # title, outline, content, conclusion
    figure_path: Optional[str] = None
    notes: Optional[str] = None

class BeamerGenerator:
    """
    LaTeX Beamer幻灯片生成器
    """
    
    def __init__(self, template_dir: str = "src/templates"):
        self.template_dir = template_dir
        self.base_template = None  # 延迟加载
        
    def generate_slides(self, pdf_content: PDFContent, max_slides: int = 20) -> str:
        """
        从PDF内容生成Beamer幻灯片
        
        Args:
            pdf_content: 解析后的PDF内容
            max_slides: 最大幻灯片数量
            
        Returns:
            str: 完整的LaTeX Beamer代码
        """
        logger.info("开始生成Beamer幻灯片")
        
        # 1. 生成幻灯片内容结构
        slides = self._generate_slide_structure(pdf_content, max_slides)
        
        # 2. 渲染为LaTeX代码
        latex_code = self._render_slides(slides, pdf_content)
        
        logger.info(f"成功生成{len(slides)}张幻灯片")
        return latex_code
    
    def _generate_slide_structure(self, pdf_content: PDFContent, max_slides: int) -> List[SlideContent]:
        """
        生成幻灯片结构
        """
        slides = []
        
        # 1. 标题页
        slides.append(SlideContent(
            title=pdf_content.title,
            content="",
            slide_type="title"
        ))
        
        # 2. 目录/大纲页
        if pdf_content.sections:
            outline_content = self._generate_outline_content(pdf_content.sections)
            slides.append(SlideContent(
                title="Outline",
                content=outline_content,
                slide_type="outline"
            ))
        
        # 3. 摘要页（如果有）
        if pdf_content.abstract and pdf_content.abstract != "Abstract not found":
            abstract_content = self._process_abstract(pdf_content.abstract)
            slides.append(SlideContent(
                title="Abstract",
                content=abstract_content,
                slide_type="content"
            ))
        
        # 4. 主要内容页
        content_slides = self._generate_content_slides(pdf_content.sections, max_slides - len(slides) - 1)
        slides.extend(content_slides)
        
        # 5. 结论页
        slides.append(SlideContent(
            title="Thank You",
            content="\\begin{center}\n\\Large Questions?\n\\end{center}",
            slide_type="conclusion"
        ))
        
        return slides[:max_slides]
    
    def _generate_outline_content(self, sections: Dict[str, str]) -> str:
        """生成目录内容"""
        outline_items = []
        
        for section_title in sections.keys():
            # 清理章节标题
            clean_title = re.sub(r'^\d+\.?\s*', '', section_title)
            clean_title = re.sub(r'^[IVX]+\.?\s*', '', clean_title)
            outline_items.append(f"\\item {clean_title}")
        
        return "\\begin{itemize}\n" + "\n".join(outline_items) + "\n\\end{itemize}"
    
    def _process_abstract(self, abstract: str) -> str:
        """处理摘要内容"""
        # 简化摘要，确保适合幻灯片显示
        sentences = abstract.split('.')
        if len(sentences) > 3:
            # 只保留前3句
            abstract = '. '.join(sentences[:3]) + '.'
        
        # 转换为项目列表格式
        return f"\\begin{{block}}{{Abstract}}\n{abstract}\n\\end{{block}}"
    
    def _generate_content_slides(self, sections: Dict[str, str], max_content_slides: int) -> List[SlideContent]:
        """生成内容幻灯片"""
        content_slides = []
        
        # 选择最重要的章节
        important_sections = self._select_important_sections(sections, max_content_slides)
        
        for section_title, section_content in important_sections.items():
            # 清理章节标题
            clean_title = re.sub(r'^\d+\.?\s*', '', section_title)
            clean_title = re.sub(r'^[IVX]+\.?\s*', '', clean_title)
            
            # 处理章节内容
            processed_content = self._process_section_content(section_content)
            
            content_slides.append(SlideContent(
                title=clean_title,
                content=processed_content,
                slide_type="content"
            ))
        
        return content_slides
    
    def _select_important_sections(self, sections: Dict[str, str], max_sections: int) -> Dict[str, str]:
        """选择最重要的章节"""
        # 重要性权重
        importance_weights = {
            'introduction': 3,
            'method': 3,
            'methodology': 3,
            'approach': 3,
            'result': 2,
            'experiment': 2,
            'evaluation': 2,
            'conclusion': 2,
            'discussion': 1,
            'related work': 1,
            'background': 1
        }
        
        # 计算每个章节的重要性分数
        section_scores = []
        for title, content in sections.items():
            score = 0
            title_lower = title.lower()
            
            for keyword, weight in importance_weights.items():
                if keyword in title_lower:
                    score += weight
            
            # 内容长度也影响重要性
            score += min(len(content) // 500, 3)
            
            section_scores.append((score, title, content))
        
        # 按分数排序并选择top sections
        section_scores.sort(key=lambda x: x[0], reverse=True)
        
        important_sections = {}
        for i, (score, title, content) in enumerate(section_scores[:max_sections]):
            important_sections[title] = content
        
        return important_sections
    
    def _process_section_content(self, content: str) -> str:
        """处理章节内容，转换为适合幻灯片的格式"""
        # 分割段落
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        # 提取关键句子
        key_points = []
        for paragraph in paragraphs[:3]:  # 只处理前3个段落
            sentences = [s.strip() for s in paragraph.split('.') if s.strip()]
            if sentences:
                # 选择每个段落的第一句或最短句
                key_sentence = min(sentences, key=len) if len(sentences) > 1 else sentences[0]
                if len(key_sentence) < 200:  # 确保句子不太长
                    key_points.append(key_sentence)
        
        if not key_points:
            # 如果没有提取到关键点，使用原始内容的摘要
            content_summary = content[:500] + "..." if len(content) > 500 else content
            return f"\\begin{{block}}{{Summary}}\n{content_summary}\n\\end{{block}}"
        
        # 格式化为项目列表
        items = [f"\\item {point}." for point in key_points[:4]]  # 最多4个要点
        return "\\begin{itemize}\n" + "\n".join(items) + "\n\\end{itemize}"
    
    def _render_slides(self, slides: List[SlideContent], pdf_content: PDFContent) -> str:
        """
        将幻灯片结构渲染为LaTeX代码
        """
        # 如果模板还未加载，现在加载
        if self.base_template is None:
            self.base_template = self._load_base_template()
        
        # 清理各字段
        clean_title = self._clean_title(pdf_content.title)
        clean_author = self._clean_latex_text(pdf_content.metadata.get('author', 'Unknown Author'))
        
        # 清理所有幻灯片内容
        cleaned_slides = []
        for slide in slides:
            cleaned_slide = SlideContent(
                title=self._clean_latex_text(slide.title),
                content=self._clean_latex_text(slide.content),
                slide_type=slide.slide_type,
                figure_path=slide.figure_path,
                notes=slide.notes
            )
            cleaned_slides.append(cleaned_slide)
        
        # 调试：打印slides信息
        logger.info(f"准备渲染 {len(cleaned_slides)} 张幻灯片")
        for i, slide in enumerate(cleaned_slides):
            logger.info(f"Slide {i}: title='{slide.title[:50]}...', type='{slide.slide_type}'")
        
        # 准备模板变量
        template_vars = {
            'title': clean_title,
            'subtitle': '',
            'author': clean_author,
            'institute': '',
            'date': '\\today',
            'slides': cleaned_slides
        }
        
        # 渲染模板
        latex_content = self.base_template.render(**template_vars)
        
        return latex_content
    
    def _clean_title(self, title: str) -> str:
        """清理标题，确保适合LaTeX使用"""
        if not title or title == "Unknown Title":
            return "Research Paper Presentation"
        
        # 限制长度
        if len(title) > 100:
            title = title[:97] + "..."
        
        # 移除不适合作为标题的内容
        title = re.sub(r'Provided.*?permission', '', title, flags=re.IGNORECASE)
        title = re.sub(r'Google.*?grants', '', title, flags=re.IGNORECASE)
        title = re.sub(r'reproduce.*?works', '', title, flags=re.IGNORECASE)
        
        # 基本清理
        title = title.strip()
        
        if not title or len(title) < 5:
            return "Research Paper Presentation"
        
        # LaTeX特殊字符转义
        title = title.replace('\\', '\\textbackslash')
        title = title.replace('{', '\\{')
        title = title.replace('}', '\\}')
        title = title.replace('_', '\\_')
        title = title.replace('&', '\\&')
        title = title.replace('%', '\\%')
        title = title.replace('$', '\\$')
        title = title.replace('#', '\\#')
        title = title.replace('^', '\\textasciicircum')
        title = title.replace('~', '\\textasciitilde')
        
        return title
    
    def _clean_latex_text(self, text: str) -> str:
        """清理一般文本，确保适合LaTeX使用"""
        if not text:
            return ""
        
        # 清理Markdown格式
        import re
        
        # 移除Markdown粗体标记 **text** -> \textbf{text}
        text = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', text)
        
        # 移除Markdown斜体标记 *text* -> \textit{text}
        text = re.sub(r'\*([^*]+)\*', r'\\textit{\1}', text)
        
        # 移除Markdown代码标记 `code` -> \texttt{code}
        text = re.sub(r'`([^`]+)`', r'\\texttt{\1}', text)
        
        # 清理多余的冒号和标记
        text = re.sub(r'^\*\*[^*]*\*\*:', '', text)  # 移除开头的 **标题**:
        text = re.sub(r'- \*\*([^*]+)\*\*:', r'\\item \\textbf{\1}:', text)  # 转换列表项
        
        # LaTeX特殊字符转义 - 使用正确的转义顺序避免递归
        # 先处理反斜杠，因为其他转义会引入反斜杠
        char_map = {
            '\\': '\\textbackslash{}',
            '{': '\\{',
            '}': '\\}',
            '_': '\\_',
            '&': '\\&',
            '%': '\\%',
            '$': '\\$',
            '#': '\\#',
            '^': '\\textasciicircum{}',
            '~': '\\textasciitilde{}'
        }
        
        # 按照特定顺序进行替换
        for char, replacement in char_map.items():
            text = text.replace(char, replacement)
        
        # 清理多余的空行和空格
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        
        return text.strip()
    
    def _load_base_template(self) -> Template:
        """加载基础模板"""
        template_path = os.path.join(self.template_dir, "base_beamer.tex")
        
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
        else:
            # 使用内置的默认模板
            template_content = self._get_default_template()
        
        # 创建自定义的Jinja2环境
        from jinja2 import Environment
        env = Environment(
            variable_start_string='<<',
            variable_end_string='>>',
            block_start_string='<%',
            block_end_string='%>',
            comment_start_string='<#',
            comment_end_string='#>'
        )
        
        return env.from_string(template_content)
    
    def _get_default_template(self) -> str:
        """获取默认模板"""
        return """\\documentclass{beamer}

% Theme and styling
\\usetheme{Boadilla}
\\usecolortheme{default}
\\setbeamertemplate{navigation symbols}{}
\\usepackage[utf8]{inputenc}
\\usepackage{booktabs}
\\usepackage{array}
\\usepackage{graphicx}
\\usepackage{amsmath}
\\usepackage{amssymb}

% Title information
\\title{ << title >> }
\\author{ << author >> }
\\institute{ << institute >> }
\\date{ << date >> }

\\begin{document}

% Title frame
\\begin{frame}
    \\titlepage
\\end{frame}

<% for slide in slides %>
<% if slide.slide_type == 'outline' %>
% Outline slide
\\begin{frame}{ << slide.title >> }
    << slide.content >>
\\end{frame}

<% elif slide.slide_type == 'content' %>
% Content slide
\\begin{frame}{ << slide.title >> }
    << slide.content >>
\\end{frame}

<% elif slide.slide_type == 'conclusion' %>
% Conclusion slide
\\begin{frame}{ << slide.title >> }
    << slide.content >>
\\end{frame}

<% endif %>
<% endfor %>

\\end{document}"""

    def save_to_file(self, latex_content: str, output_path: str) -> str:
        """
        保存LaTeX内容到文件
        
        Args:
            latex_content: LaTeX代码
            output_path: 输出路径
            
        Returns:
            str: 保存的文件路径
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(latex_content)
        
        logger.info(f"Beamer代码已保存到: {output_path}")
        return output_path


# 使用示例
if __name__ == "__main__":
    from src.parsers.pdf_parser import PDFParser
    
    # 测试生成器
    parser = PDFParser()
    generator = BeamerGenerator()
    
    test_file = "examples/sample_paper.pdf"
    if os.path.exists(test_file):
        try:
            # 解析PDF
            pdf_content = parser.parse(test_file)
            
            # 生成幻灯片
            latex_code = generator.generate_slides(pdf_content)
            
            # 保存到文件
            output_path = "output/generated_slides.tex"
            generator.save_to_file(latex_code, output_path)
            
            print(f"成功生成幻灯片: {output_path}")
            
        except Exception as e:
            print(f"生成失败: {e}")
    else:
        print("请在examples/目录下放置测试PDF文件") 