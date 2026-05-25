#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - 文档解析器
基于 ISO 19761 v5.0 标准
"""

from dataclasses import dataclass
from typing import List, Optional
from docx import Document


@dataclass
class Paragraph:
    """文档段落"""
    index: int
    text: str
    style: str
    is_heading: bool
    paragraph_type: str  # 'business' | 'technical' | 'title' | 'instruction'


class DocumentParser:
    """Word 文档解析器"""
    
    def parse(self, docx_path: str) -> List[Paragraph]:
        doc = Document(docx_path)
        paragraphs = []
        
        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()
            if not text:
                continue
            
            style = para.style.name if para.style else "Normal"
            is_heading = "Heading" in style
            
            para_type = self._classify(text, is_heading)
            
            paragraphs.append(Paragraph(
                index=i,
                text=text,
                style=style,
                is_heading=is_heading,
                paragraph_type=para_type
            ))
        
        return paragraphs
    
    def _classify(self, text: str, is_heading: bool) -> str:
        """段落分类"""
        if is_heading or (len(text) < 20 and not any(c in text for c in ['，', '。'])):
            return 'title'
        elif text.startswith('【') and text.endswith('】'):
            return 'instruction'
        elif any(kw in text for kw in ['架构', '技术', '部署', '接口', '数据库', '微服务']):
            return 'technical'
        else:
            return 'business'


def parse_document(docx_path: str) -> List[Paragraph]:
    """便捷函数"""
    parser = DocumentParser()
    return parser.parse(docx_path)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python document_parser.py <docx_file>")
        sys.exit(1)
    
    paragraphs = parse_document(sys.argv[1])
    print(f"Total paragraphs: {len(paragraphs)}")
    for p in paragraphs:
        print(f"[{p.paragraph_type}] {p.text[:50]}...")
