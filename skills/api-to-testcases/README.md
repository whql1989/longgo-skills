# 接口用例 / API Cases

> 龍行出品（by LongGo）——把 Swagger/OpenAPI 接口文档变成结构化测试用例。

![接口用例技能图标](api-to-testcases.png)

## 一句话介绍

给一份 Swagger/OpenAPI 接口文档，自动生成覆盖正向、鉴权、边界、异常、幂等的结构化测试用例，同时交付 Markdown 表格（便于评审/版本管理）和 Excel 文件（可导入禅道、TestRail 等测试管理工具）。

## 核心功能

- **自动解析接口清单**：解析 paths、methods、parameters、requestBody、responses，提取类型、必填、枚举、范围、示例等元数据。
- **系统化用例设计**：按正向 → 鉴权 → 边界 → 异常 → 幂等顺序覆盖，按参数类型生成边界值（字符串/数值/布尔/数组/枚举/日期/文件等）。
- **不编造字段**：所有用例基于文档真实声明的字段；依赖业务规则的部分标 `[需业务确认]`，不臆造预期值。
- **双格式交付**：Markdown 表格 + Excel（冻结表头、自动列宽、自动换行），内容完全一致。
- **交付即自检**：每个接口至少一条正向、所有必填字段有缺失用例、所有枚举有非法值用例、每条预期含状态码 + 可验证断言。

## 文件清单

| 文件 | 说明 |
|---|---|
| `api-to-testcases.zip` | 技能包本体（v1.1.1），含 `SKILL.md` + 1 个参考文档 + 2 个脚本 |
| `api-to-testcases.png` | 技能图标，512×512（≤500 KB），上架后配置为技能市场头像 |
| `README.md` | 本说明文件 |

## 技能包内容

```
api-to-testcases/
├── SKILL.md                        # 主流程、用例设计规则、交付规范
├── references/
│   └── case-rules.md               # 用例类型、边界值、响应校验、特殊场景规则
└── scripts/
    ├── parse_openapi.py            # 解析 Swagger/OpenAPI 为接口清单
    └── export_xlsx.py              # 用例 JSON 导出为格式化 Excel
```

## 技术信息

- **技术 name**：`api-to-testcases`（hyphen-case，平台技术标识）
- **display_name**：接口用例 / API Cases
- **version**：1.1.1
- **author**：wanghaoqinglong
- **依赖**：Python 3；解析 YAML 需 `pyyaml`（`pip install pyyaml`）
- **平台规范**：已按开放平台规范校验通过（frontmatter 必填字段、目录结构、安全扫描全部合规）

## 使用与上架

1. **安装技能**：将 `api-to-testcases.zip` 导入 WorkBuddy 技能市场，或解压到 `~/.workbuddy/skills/`。
2. **配置图标**：上架后在技能市场把 `api-to-testcases.png` 设为头像。图标不进 zip 包——官方 frontmatter 无 icon 字段。
3. **触发**：提供 Swagger/OpenAPI 的 JSON/YAML 文件、URL 或粘贴的 spec，说「生成接口测试用例」「生成测试点」「导出用例表」。
4. **产物**：Markdown 用例表 + Excel 文件，并汇总接口数、用例数（按类型）和 `[需业务确认]` 项。

## 品牌

本技能属于 **龍行 / LongGo** 技能系列。品牌是背书不进技能名——每个技能有独立名字，品牌只在简介与话术里体现（中文「龍行出品」，英文「by LongGo」）。详见工作区 `龍行品牌规范.md`。
