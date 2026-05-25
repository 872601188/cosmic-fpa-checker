#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - FUR提取器
提取功能性用户需求（Functional User Requirements）
"""

from dataclasses import dataclass
from typing import List, Optional
from document_parser import Paragraph


@dataclass
class FUR:
    """功能性用户需求"""
    id: str
    text: str
    module: str
    priority: int


class FURExtractor:
    """FUR 提取器"""
    
    # 排除关键词：技术说明、标题、指令
    TECH_KEYWORDS = ['架构', '技术', '部署', '接口', '数据库', '微服务', '方案']
    CONTROL_KEYWORDS = ['点击', '选择', '返回', '开始', '结束', '确认', '取消']
    
    def extract(self, paragraphs: List[Paragraph]) -> List[FUR]:
        """从段落列表中提取 FUR"""
        furs = []
        current_module = "未分类"
        
        for para in paragraphs:
            text = para.text.strip()
            
            # 标题段落 → 作为模块名
            if para.paragraph_type == 'title':
                current_module = text
                continue
            
            # 跳过非业务段落
            if para.paragraph_type in ['technical', 'instruction']:
                continue
            
            # 跳过过短的段落
            if len(text) < 10:
                continue
            
            # 检查是否含纯控制命令
            if self._is_control_only(text):
                continue
            
            fur_id = f"FUR-{len(furs)+1:03d}"
            furs.append(FUR(
                id=fur_id,
                text=text,
                module=current_module,
                priority=1
            ))
        
        return furs
    
    def _is_control_only(self, text: str) -> bool:
        """检查是否为纯控制命令"""
        # 如果文本很短且全是控制词
        words = text.replace('，', ' ').replace('。', ' ').split()
        control_count = sum(1 for w in words if w in self.CONTROL_KEYWORDS)
        return control_count > 0 and len(words) <= 3


def extract_furs(paragraphs: List[Paragraph]) -> List[FUR]:
    """便捷函数"""
    extractor = FURExtractor()
    return extractor.extract(paragraphs)


if __name__ == "__main__":
    import sys
    from document_parser import parse_document
    
    if len(sys.argv) < 2:
        print("Usage: python fur_extractor.py <docx_file>")
        sys.exit(1)
    
    paragraphs = parse_document(sys.argv[1])
    furs = extract_furs(paragraphs)
    
    print(f"Total FURs: {len(furs)}")
    for fur in furs:
        print(f"[{fur.id}] ({fur.module}) {fur.text[:60]}...")
