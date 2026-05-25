#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - Excel导出器
生成标准 COSMIC 计数明细 Excel 文件
"""

from typing import List, Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from cosmic_identifier import FunctionalProcess, MeasurementStrategy
from post_validator import ValidationResult


class ExcelExporter:
    """COSMIC Excel 导出器"""
    
    def generate(self, fps: List[FunctionalProcess], strategy: MeasurementStrategy, 
                 validation: ValidationResult, output_path: str) -> str:
        """生成 Excel 文件"""
        wb = Workbook()
        
        # === 工作表1: COSMIC计数明细 ===
        ws = wb.active
        ws.title = "COSMIC计数明细"
        
        # 表头
        headers = ["客户需求", "功能用户", "功能用户需求", "触发事件", "功能过程", 
                   "子过程描述", "数据移动类", "数据组", "数据属性", "CFP"]
        
        header_fill = PatternFill(start_color="B8CCE4", end_color="B8CCE4", fill_type="solid")
        header_font = Font(bold=True, size=11)
        border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # 写入数据行
        row_idx = 2
        current_req = None
        merge_start = 2
        
        for fp in fps:
            # 客户需求列（复用FUR文本）
            req_text = strategy.purpose  # 简化处理
            
            for dm in fp.data_movements:
                ws.cell(row=row_idx, column=1, value=req_text)
                ws.cell(row=row_idx, column=2, value=fp.functional_user)
                ws.cell(row=row_idx, column=3, value=fp.trigger_event)
                ws.cell(row=row_idx, column=4, value=fp.trigger_event)
                ws.cell(row=row_idx, column=5, value=fp.name)
                ws.cell(row=row_idx, column=6, value=dm.description)
                ws.cell(row=row_idx, column=7, value=dm.type)
                ws.cell(row=row_idx, column=8, value=dm.data_group)
                ws.cell(row=row_idx, column=9, value="")  # 数据属性
                ws.cell(row=row_idx, column=10, value=1)  # CFP
                
                # 设置样式
                for col in range(1, 11):
                    cell = ws.cell(row=row_idx, column=col)
                    cell.border = border
                    cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                
                row_idx += 1
        
        total_rows = row_idx - 2
        
        # 合并相同客户需求的单元格
        # (简化处理，实际需要按需求分组)
        
        # 设置列宽
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 14
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 22
        ws.column_dimensions['E'].width = 16
        ws.column_dimensions['F'].width = 32
        ws.column_dimensions['G'].width = 10
        ws.column_dimensions['H'].width = 14
        ws.column_dimensions['I'].width = 36
        ws.column_dimensions['J'].width = 6
        
        # 冻结首行
        ws.freeze_panes = 'A2'
        
        # 添加汇总行
        summary_row = row_idx + 1
        ws.cell(row=summary_row, column=1, value="总计 CFP")
        ws.cell(row=summary_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=summary_row, column=10, value=f"=SUM(J2:J{row_idx-1})")
        ws.cell(row=summary_row, column=10).font = Font(bold=True, size=12)
        
        # === 工作表2: 度量策略 ===
        ws2 = wb.create_sheet("度量策略")
        strategy_data = [
            ["项目", "内容"],
            ["FSM目的", strategy.purpose],
            ["FSM范围", strategy.scope],
            ["功能用户", ", ".join(strategy.functional_users)],
            ["度量范围边界", strategy.boundary],
            ["FUR来源", strategy.fur_source],
            ["度量日期", strategy.date],
            ["度量人员", strategy.measurer],
            ["粒度级别", strategy.granularity],
            ["功能处理总数", str(validation.total_fp)],
            ["总计CFP", str(validation.total_cfp)],
        ]
        
        for row_idx, (key, value) in enumerate(strategy_data, 1):
            ws2.cell(row=row_idx, column=1, value=key)
            ws2.cell(row=row_idx, column=2, value=value)
            ws2.cell(row=row_idx, column=1).border = border
            ws2.cell(row=row_idx, column=2).border = border
            ws2.cell(row=row_idx, column=1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws2.cell(row=row_idx, column=2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            if row_idx == 1:
                ws2.cell(row=row_idx, column=1).fill = header_fill
                ws2.cell(row=row_idx, column=2).fill = header_fill
                ws2.cell(row=row_idx, column=1).font = header_font
                ws2.cell(row=row_idx, column=2).font = header_font
        
        ws2.column_dimensions['A'].width = 18
        ws2.column_dimensions['B'].width = 60
        
        # 保存
        wb.save(output_path)
        return output_path


def export_excel(fps: List[FunctionalProcess], strategy: MeasurementStrategy, 
                 validation: ValidationResult, output_path: str) -> str:
    """便捷函数"""
    exporter = ExcelExporter()
    return exporter.generate(fps, strategy, validation, output_path)


if __name__ == "__main__":
    print("Excel Exporter - 使用 main.py 运行完整流程")
