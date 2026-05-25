#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - 主程序
基于 ISO 19761 v5.0 标准

用法:
    python main.py <需求文档.docx> [粒度] [输出文件.xlsx]
    
示例:
    python main.py requirements.docx medium output.xlsx
"""

import sys
import os
from datetime import datetime

# 添加 scripts 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from document_parser import parse_document
from fur_extractor import extract_furs
from cosmic_identifier import MeasurementStrategy, identify_cosmic
from post_validator import validate_cosmic, COSMICValidator
from excel_exporter import export_excel


def main():
    if len(sys.argv) < 2:
        print("COSMIC 功能点度量工具 v1.0")
        print("基于 ISO 19761 v5.0 标准")
        print()
        print("用法:")
        print("  python main.py <需求文档.docx> [粒度] [输出文件.xlsx]")
        print()
        print("粒度选项:")
        print("  coarse  - 粗粒度（业务模块级合并）")
        print("  medium  - 中粒度（操作级拆分，默认）")
        print("  fine    - 细粒度（每个操作独立）")
        print()
        print("示例:")
        print("  python main.py requirements.docx medium result.xlsx")
        sys.exit(0)
    
    docx_path = sys.argv[1]
    granularity = sys.argv[2] if len(sys.argv) > 2 else "medium"
    output_path = sys.argv[3] if len(sys.argv) > 3 else f"COSMIC计数明细_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    # 验证粒度
    if granularity not in ["coarse", "medium", "fine"]:
        print(f"❌ 错误: 粒度必须是 coarse/medium/fine 之一")
        sys.exit(1)
    
    # 检查文件
    if not os.path.exists(docx_path):
        print(f"❌ 错误: 文件不存在: {docx_path}")
        sys.exit(1)
    
    print("=" * 60)
    print("COSMIC 功能点度量工具")
    print("=" * 60)
    print()
    
    # Step 1: 解析文档
    print("📄 Step 1: 解析需求文档...")
    paragraphs = parse_document(docx_path)
    print(f"  共 {len(paragraphs)} 个段落")
    
    # Step 2: 提取 FUR
    print("🔍 Step 2: 提取功能性用户需求...")
    furs = extract_furs(paragraphs)
    print(f"  共 {len(furs)} 个 FUR")
    
    # Step 3: 配置度量策略
    print("⚙️  Step 3: 配置度量策略...")
    strategy = MeasurementStrategy(
        purpose="项目预算编制",
        scope="软件功能范围",
        functional_users=["系统管理员", "用户"],
        boundary="系统边界",
        granularity=granularity,
        date=datetime.now().strftime("%Y-%m-%d"),
        measurer="COSMIC Tool"
    )
    print(f"  粒度: {granularity}")
    
    # Step 4: COSMIC 识别
    print("🧠 Step 4: COSMIC 功能点识别...")
    fps = identify_cosmic(furs, strategy)
    print(f"  共 {len(fps)} 个功能处理")
    
    # Step 5: 后校验
    print("✅ Step 5: 后校验...")
    validation = validate_cosmic(fps)
    validator = COSMICValidator()
    validator.print_report(validation)
    
    # Step 6: 生成 Excel
    print("📊 Step 6: 生成 Excel 报告...")
    export_excel(fps, strategy, validation, output_path)
    print(f"  输出文件: {output_path}")
    
    print()
    print("=" * 60)
    print(f"总计: {validation.total_fp} 个功能处理, {validation.total_cfp} CFP")
    print("=" * 60)


if __name__ == "__main__":
    main()
