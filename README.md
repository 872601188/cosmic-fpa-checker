# COSMIC 功能点度量工具 v1.0

基于 **COSMIC ISO 19761 v5.0** 标准的功能点识别与计数工具。

## 功能特性

- 📄 **Word 文档输入** — 自动解析 .docx 段落，过滤标题/技术说明
- 🔍 **FUR 提取** — 自动识别功能性用户需求
- 🧠 **COSMIC 识别** — 自动识别功能处理、数据组、数据移动
- ⚙️ **三级粒度** — 粗/中/细三级粒度配置
- ✅ **后校验** — 自动检查 COSMIC 规则合规性
- 📊 **Excel 输出** — 标准 10 列 COSMIC 计数明细模板

## 安装

```bash
pip install -r requirements.txt
```

依赖：
- python-docx >= 0.8.11
- openpyxl >= 3.0.10

## 用法

### 命令行

```bash
python main.py <需求文档.docx> [粒度] [输出文件.xlsx]
```

**粒度选项：**
- `coarse` — 粗粒度（业务模块级合并，CFP 较少）
- `medium` — 中粒度（操作级拆分，平衡 CFP，默认）
- `fine` — 细粒度（每个操作独立，CFP 较多）

**示例：**
```bash
# 默认中粒度
python main.py requirements.docx

# 指定粗粒度
python main.py requirements.docx coarse result.xlsx

# 指定细粒度
python main.py requirements.docx fine detailed.xlsx
```

### 作为库使用

```python
from main import *
from cosmic_identifier import MeasurementStrategy

# 解析文档
paragraphs = parse_document("requirements.docx")

# 提取 FUR
furs = extract_furs(paragraphs)

# 配置策略
strategy = MeasurementStrategy(
    purpose="项目预算编制",
    scope="人力资源管理系统",
    functional_users=["系统管理员", "HR", "员工"],
    boundary="系统边界",
    granularity="medium"
)

# 执行 COSMIC 识别
fps = identify_cosmic(furs, strategy)

# 后校验
validation = validate_cosmic(fps)

# 导出 Excel
export_excel(fps, strategy, validation, "output.xlsx")
```

## 文件结构

```
cosmic-fpa-checker/
├── main.py                  # 主程序入口
├── requirements.txt         # Python 依赖
├── README.md                # 本文件
├── SKILL.md                 # OpenClaw Skill 定义（569行完整规则）
└── scripts/
    ├── document_parser.py   # Word 文档解析器
    ├── fur_extractor.py     # FUR 提取器
    ├── cosmic_identifier.py # COSMIC 识别引擎
    ├── post_validator.py    # 后校验引擎
    └── excel_exporter.py    # Excel 导出器
```

## COSMIC 规则速查

| 规则 | 说明 |
|------|------|
| 触发事件 | 每个功能处理必须有独立触发事件 |
| 数据移动≥2 | 每个功能处理至少 2 个数据移动 |
| 同类型同数据组去重 | 同一 FP 内，同类型对同数据组只计 1 次 |
| 删除操作 | 删除计为 W（写），不是 R |
| 控制命令排除 | 点击/选择/返回等控制命令不计为数据移动 |
| 跨越边界 | 功能处理必须包含跨越边界的数据移动（E 或 X）|

## 输出 Excel 格式

**工作表 1: COSMIC计数明细**

| 列 | 说明 |
|----|------|
| 客户需求 | 原始需求段落原文 |
| 功能用户 | 执行操作的用户角色 |
| 功能用户需求 | FUR 描述 |
| 触发事件 | 启动功能处理的事件 |
| 功能过程 | 功能处理名称 |
| 子过程描述 | 数据移动描述 |
| 数据移动类 | E/X/R/W |
| 数据组 | 业务数据组名称 |
| 数据属性 | 数据组属性 |
| CFP | 数据移动计数 |

**工作表 2: 度量策略**

记录 FSM 目的、范围、功能用户、边界、粒度等信息。

## 触发词（OpenClaw）

在 OpenClaw 中使用以下触发词激活本 Skill：

- `cosmic 计数`
- `功能点计数`
- `COSMIC 度量`
- `cosmic 审核`

## 许可

MIT License

---

*基于 COSMIC ISO 19761 v5.0 标准*
