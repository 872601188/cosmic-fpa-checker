#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - 后校验引擎
基于 ISO 19761 v5.0 标准规则
"""

from dataclasses import dataclass, field
from typing import List, Dict
from collections import defaultdict
from cosmic_identifier import FunctionalProcess, DataMovement


@dataclass
class ValidationIssue:
    """校验问题"""
    level: str  # error | warning
    fp: str
    message: str


@dataclass
class ValidationResult:
    """校验结果"""
    passed: bool
    issues: List[ValidationIssue]
    total_fp: int
    total_cfp: int


class COSMICValidator:
    """COSMIC 后校验引擎"""
    
    # 检查清单
    CHECKLIST = [
        "FSM目的和范围是否已确定？",
        "FUR是否作为唯一度量来源？",
        "功能处理是否有明确触发事件？",
        "数据移动数量是否≥2？",
        "同类型同数据组是否已去重？",
        "删除操作是否标记为W？",
        "控制命令/技术信息是否正确排除？",
    ]
    
    def validate(self, fps: List[FunctionalProcess]) -> ValidationResult:
        issues = []
        
        # 规则1: 每个FP至少2个DM
        for fp in fps:
            if len(fp.data_movements) < 2:
                issues.append(ValidationIssue(
                    level='error',
                    fp=fp.name,
                    message=f'数据移动仅{len(fp.data_movements)}个，需≥2'
                ))
        
        # 规则2: 同类型同数据组去重
        for fp in fps:
            type_group_pairs = defaultdict(int)
            for dm in fp.data_movements:
                key = (dm.type, dm.data_group)
                type_group_pairs[key] += 1
            
            for (dm_type, dg_name), count in type_group_pairs.items():
                if count > 1:
                    issues.append(ValidationIssue(
                        level='warning',
                        fp=fp.name,
                        message=f'{dm_type}类型针对"{dg_name}"出现{count}次，建议合并为1次'
                    ))
        
        # 规则3: 检查技术实现词汇
        tech_keywords = ['调用', 'API', '数据库', 'SQL', '接口']
        for fp in fps:
            for dm in fp.data_movements:
                if any(kw in dm.description for kw in tech_keywords):
                    issues.append(ValidationIssue(
                        level='warning',
                        fp=fp.name,
                        message=f'子过程"{dm.description}"含技术实现词汇'
                    ))
        
        # 规则4: 检查纯控制命令
        control_keywords = ['点击', '选择', '返回', '开始', '结束']
        for fp in fps:
            for dm in fp.data_movements:
                if dm.description in control_keywords and len(dm.description) < 10:
                    issues.append(ValidationIssue(
                        level='warning',
                        fp=fp.name,
                        message=f'子过程"{dm.description}"可能为控制命令'
                    ))
        
        # 规则5: 检查是否有跨越边界的数据移动
        for fp in fps:
            has_boundary = any(dm.crosses_boundary for dm in fp.data_movements)
            if not has_boundary:
                issues.append(ValidationIssue(
                    level='error',
                    fp=fp.name,
                    message='功能处理无跨越边界的数据移动（E或X）'
                ))
        
        return ValidationResult(
            passed=len([i for i in issues if i.level == 'error']) == 0,
            issues=issues,
            total_fp=len(fps),
            total_cfp=sum(fp.cfp for fp in fps)
        )
    
    def print_report(self, result: ValidationResult):
        """打印校验报告"""
        print("=" * 60)
        print("COSMIC 后校验报告")
        print("=" * 60)
        print(f"\n功能处理数: {result.total_fp}")
        print(f"总计 CFP: {result.total_cfp}")
        print(f"校验通过: {'✅ 是' if result.passed else '❌ 否'}")
        
        errors = [i for i in result.issues if i.level == 'error']
        warnings = [i for i in result.issues if i.level == 'warning']
        
        if errors:
            print(f"\n❌ 错误 ({len(errors)}):")
            for issue in errors:
                print(f"  [{issue.fp}] {issue.message}")
        
        if warnings:
            print(f"\n⚠️ 警告 ({len(warnings)}):")
            for issue in warnings:
                print(f"  [{issue.fp}] {issue.message}")
        
        if result.passed and not warnings:
            print("\n✅ 所有规则检查通过，无异常！")
        
        print("\n" + "=" * 60)


def validate_cosmic(fps: List[FunctionalProcess]) -> ValidationResult:
    """便捷函数"""
    validator = COSMICValidator()
    return validator.validate(fps)


if __name__ == "__main__":
    print("COSMIC Validator - 使用 main.py 运行完整流程")
