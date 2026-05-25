#!/usr/bin/env python3
"""
COSMIC 功能点度量工具 - COSMIC识别引擎
基于 ISO 19761 v5.0 标准
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from collections import defaultdict
from fur_extractor import FUR


@dataclass
class DataGroup:
    """数据组"""
    id: str
    name: str
    object_of_interest: str
    attributes: List[str] = field(default_factory=list)
    type: str = "ILF"  # ILF | EIF


@dataclass
class DataMovement:
    """数据移动"""
    id: str
    type: str  # E | X | R | W
    description: str
    data_group: str
    crosses_boundary: bool
    cfp: int = 1


@dataclass
class FunctionalProcess:
    """功能处理"""
    id: str
    name: str
    trigger_event: str
    functional_user: str
    layer: str
    data_movements: List[DataMovement] = field(default_factory=list)
    cfp: int = 0


@dataclass
class MeasurementStrategy:
    """度量策略"""
    purpose: str
    scope: str
    functional_users: List[str]
    boundary: str
    granularity: str = "medium"  # coarse | medium | fine
    fur_source: str = "需求文档"
    date: str = ""
    measurer: str = ""


class COSMICIdentifier:
    """COSMIC 功能点识别引擎"""
    
    # 触发事件关键词映射
    TRIGGER_KEYWORDS = {
        "新建": "用户发起新建操作",
        "修改": "用户发起修改操作",
        "删除": "用户发起删除操作",
        "查询": "用户发起查询操作",
        "导入": "用户导入Excel文件",
        "导出": "用户导出数据",
        "发布": "系统发布信息",
        "审核": "用户提交审核",
        "审批": "用户提交审批",
        "生成": "系统生成数据",
        "发送": "系统发送通知",
        "查看": "用户查看信息",
        "维护": "用户维护信息",
        "筛选": "用户筛选数据",
        "合并": "用户合并数据",
    }
    
    # 数据移动类型识别
    DM_PATTERNS = {
        "E": ["输入", "提交", "导入", "录入", "接收"],
        "X": ["输出", "返回", "导出", "发送", "显示", "打印"],
        "R": ["读取", "查询", "获取", "检索", "查看"],
        "W": ["写入", "保存", "更新", "创建", "删除", "合并"],
    }
    
    def __init__(self, strategy: MeasurementStrategy):
        self.strategy = strategy
        self.granularity = strategy.granularity
    
    def identify(self, furs: List[FUR]) -> List[FunctionalProcess]:
        """主识别流程"""
        # Step 1: 按触发事件识别功能处理
        fps = self._identify_functional_processes(furs)
        
        # Step 2: 识别数据组
        dgs = self._identify_data_groups(furs)
        
        # Step 3: 识别数据移动
        for fp in fps:
            fp.data_movements = self._identify_data_movements(fp, dgs)
            fp.cfp = len(fp.data_movements)
        
        # Step 4: 应用粒度策略
        fps = self._apply_granularity(fps)
        
        return fps
    
    def _identify_functional_processes(self, furs: List[FUR]) -> List[FunctionalProcess]:
        """识别功能处理（按触发事件拆分）"""
        fps = []
        
        for fur in furs:
            text = fur.text
            
            # 识别触发事件
            trigger = self._extract_trigger(text)
            
            # 提取功能处理名称
            fp_name = self._extract_fp_name(text, trigger)
            
            # 识别功能用户
            user = self._extract_user(text)
            
            fp = FunctionalProcess(
                id=f"FP-{len(fps)+1:03d}",
                name=fp_name,
                trigger_event=trigger,
                functional_user=user,
                layer="业务层",
            )
            fps.append(fp)
        
        return fps
    
    def _extract_trigger(self, text: str) -> str:
        """提取触发事件"""
        for keyword, event in self.TRIGGER_KEYWORDS.items():
            if keyword in text:
                return event
        return "用户发起操作"
    
    def _extract_fp_name(self, text: str, trigger: str) -> str:
        """提取功能处理名称"""
        # 提取第一个动词短语
        for keyword in self.TRIGGER_KEYWORDS:
            if keyword in text:
                # 找到动词位置，提取后面的名词
                idx = text.find(keyword)
                return f"{keyword}{text[idx+len(keyword):idx+len(keyword)+4]}"
        return text[:10]
    
    def _extract_user(self, text: str) -> str:
        """识别功能用户"""
        users = ["系统管理员", "HR专员", "部门经理", "员工"]
        for user in users:
            if user in text:
                return user
        return "用户"
    
    def _identify_data_groups(self, furs: List[FUR]) -> Dict[str, DataGroup]:
        """识别数据组"""
        dgs = {}
        
        for fur in furs:
            text = fur.text
            # 提取数据组名称（简化处理）
            if "部门" in text:
                dgs["部门信息"] = DataGroup("DG-001", "部门信息", "部门")
            if "岗位" in text:
                dgs["岗位信息"] = DataGroup("DG-002", "岗位信息", "岗位")
            if "员工" in text:
                dgs["员工档案"] = DataGroup("DG-003", "员工档案", "员工")
            if "招聘" in text:
                dgs["招聘申请"] = DataGroup("DG-004", "招聘申请", "招聘")
            if "培训" in text:
                dgs["培训记录"] = DataGroup("DG-005", "培训记录", "培训")
        
        return dgs
    
    def _identify_data_movements(self, fp: FunctionalProcess, dgs: Dict[str, DataGroup]) -> List[DataMovement]:
        """识别数据移动"""
        dms = []
        
        # 简化的数据移动识别（实际需根据具体需求调整）
        trigger = fp.trigger_event
        
        # 每个功能处理至少要有 Entry 和 Exit
        if "新建" in trigger or "输入" in trigger:
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "E", f"{fp.name}信息", list(dgs.keys())[0] if dgs else "数据组", True))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "R", f"验证{fp.name}信息", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "W", f"保存{fp.name}结果", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "X", f"返回{fp.name}成功结果", list(dgs.keys())[0] if dgs else "数据组", True))
        elif "查询" in trigger or "查看" in trigger:
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "E", f"提交查询条件", list(dgs.keys())[0] if dgs else "数据组", True))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "R", f"读取查询结果", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "X", f"返回查询结果", list(dgs.keys())[0] if dgs else "数据组", True))
        elif "删除" in trigger:
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "E", f"确认删除请求", list(dgs.keys())[0] if dgs else "数据组", True))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "R", f"读取待删除信息", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "W", f"执行删除操作", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "X", f"返回删除结果", list(dgs.keys())[0] if dgs else "数据组", True))
        else:
            # 通用模式：E + R + W + X
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "E", f"提交{fp.name}请求", list(dgs.keys())[0] if dgs else "数据组", True))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "R", f"读取相关信息", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "W", f"执行{fp.name}操作", list(dgs.keys())[0] if dgs else "数据组", False))
            dms.append(DataMovement(f"DM-{len(dms)+1:03d}", "X", f"返回操作结果", list(dgs.keys())[0] if dgs else "数据组", True))
        
        return dms
    
    def _apply_granularity(self, fps: List[FunctionalProcess]) -> List[FunctionalProcess]:
        """应用粒度策略"""
        if self.granularity == "coarse":
            return self._merge_by_business_object(fps)
        elif self.granularity == "fine":
            return fps
        else:  # medium
            return self._merge_crud_only(fps)
    
    def _merge_by_business_object(self, fps: List[FunctionalProcess]) -> List[FunctionalProcess]:
        """粗粒度：按业务对象合并"""
        # 按业务对象分组
        groups = defaultdict(list)
        for fp in fps:
            obj = self._extract_business_object(fp.name)
            groups[obj].append(fp)
        
        merged = []
        for obj, items in groups.items():
            if len(items) == 1:
                merged.extend(items)
                continue
            
            # 合并为一个功能处理
            combined = FunctionalProcess(
                id=f"FP-{len(merged)+1:03d}",
                name=f"{obj}管理",
                trigger_event="用户发起管理操作",
                functional_user="用户",
                layer="业务层",
            )
            
            # 合并数据移动（去重）
            seen = set()
            for fp in items:
                for dm in fp.data_movements:
                    key = (dm.type, dm.data_group)
                    if key not in seen:
                        seen.add(key)
                        combined.data_movements.append(dm)
            
            combined.cfp = len(combined.data_movements)
            merged.append(combined)
        
        return merged
    
    def _merge_crud_only(self, fps: List[FunctionalProcess]) -> List[FunctionalProcess]:
        """中粒度：合并同一业务对象的CRUD"""
        # 识别CRUD操作
        crud_map = {}
        others = []
        
        for fp in fps:
            obj = self._extract_business_object(fp.name)
            if obj not in crud_map:
                crud_map[obj] = []
            crud_map[obj].append(fp)
        
        merged = []
        for obj, items in crud_map.items():
            if len(items) <= 1:
                merged.extend(items)
                continue
            
            # 合并CRUD
            combined = FunctionalProcess(
                id=f"FP-{len(merged)+1:03d}",
                name=f"{obj}管理",
                trigger_event="用户发起管理操作",
                functional_user="用户",
                layer="业务层",
            )
            
            seen = set()
            for fp in items:
                for dm in fp.data_movements:
                    key = (dm.type, dm.data_group)
                    if key not in seen:
                        seen.add(key)
                        combined.data_movements.append(dm)
            
            combined.cfp = len(combined.data_movements)
            merged.append(combined)
        
        return merged
    
    def _extract_business_object(self, fp_name: str) -> str:
        """提取业务对象名称"""
        keywords = ["部门", "岗位", "员工", "招聘", "培训", "应聘", "薪酬", "绩效", "考勤"]
        for kw in keywords:
            if kw in fp_name:
                return kw
        return fp_name[:4]


def identify_cosmic(furs: List[FUR], strategy: MeasurementStrategy) -> List[FunctionalProcess]:
    """便捷函数"""
    engine = COSMICIdentifier(strategy)
    return engine.identify(furs)


if __name__ == "__main__":
    print("COSMIC Identifier - 使用 main.py 运行完整流程")
