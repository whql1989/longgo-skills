---
name: api-to-testcases
display_name: 接口用例
display_name_en: API Cases
description: "API Cases (by LongGo) — Convert Swagger/OpenAPI interface documents into structured test cases and deliver both Markdown tables and Excel files. This skill should be used when the user provides an OpenAPI/Swagger JSON or YAML file (or a URL/pasted spec) and asks to generate API test cases, interface test cases, test points, or a test case table. It parses paths, methods, parameters, request bodies and response codes, then applies test design rules to produce positive, boundary, negative, authorization and idempotency cases."
description_zh: "接口用例（龍行出品）——将 Swagger/OpenAPI 接口文档转换为结构化测试用例，同时交付 Markdown 表格与 Excel 文件。适用于用户提供 OpenAPI/Swagger 文档并要求生成接口测试用例、测试点或用例表的场景。"
description_en: "API Cases by LongGo — Convert Swagger/OpenAPI interface documents into structured test cases and deliver both Markdown tables and Excel files. Triggers when the user provides an OpenAPI/Swagger spec and asks for API test cases, test points, or a test case table."
version: 1.1.1
author: wanghaoqinglong
examples_zh: ["把这份 Swagger 文档转成接口测试用例，导出 Excel", "根据这个 OpenAPI 文件生成接口测试点", "帮我生成用户接口的测试用例表"]
examples_en: ["Convert this Swagger spec into API test cases and export to Excel", "Generate test points from this OpenAPI file", "Create a test case table for the user API"]
agent_created: true
---

# 接口用例 / API Cases

> 龍行出品（by LongGo）— 把接口文档变成可评审的测试用例。

## Overview

Turn a Swagger/OpenAPI document into a reviewable, structured API test case suite. Produce two deliverables every time: a Markdown table (fast review / version control) and an Excel `.xlsx` file (import into test management tools such as 禅道 or TestRail).

## When to use

- User provides a Swagger/OpenAPI JSON or YAML file and asks for test cases.
- User asks for 接口测试用例 / 接口测试用例表 / 测试点 / 接口测试设计.
- User gives a spec URL or pastes an OpenAPI snippet and wants coverage analysis.

Do not use for UI test cases, unit tests, or performance test scripts — this skill targets HTTP API functional cases derived from a spec.

## Workflow

### Step 1 — Locate and identify the spec

Accept any of these inputs:

1. A local file path (`.json`, `.yaml`, `.yml`).
2. A pasted OpenAPI/Swagger document in the conversation.
3. A URL to a spec.

Detect the format:

- JSON: starts with `{` and contains `openapi` or `swagger` key.
- YAML: starts with `openapi:` or `swagger:` at the root.

If the input is a URL, fetch it first and save the raw content to a local temp file before parsing.

### Step 2 — Parse the spec into an interface inventory

Run the bundled parser to extract a structured inventory:

```bash
python scripts/parse_openapi.py <spec-file> -o <inventory.json>
```

The inventory JSON groups every endpoint with:

- `path`, `method`, `operationId`, `summary`, `tags`
- `parameters`: name, in (path/query/header/cookie), type, required, format, enum, min/max, example
- `requestBody`: content type, schema fields with the same metadata
- `responses`: status codes and descriptions

If the parser fails on an unusual spec, fall back to reading the spec directly and extracting the same fields manually. Never guess or fabricate parameters — only use what the spec actually declares.

### Step 3 — Design cases with the rule set

Read `references/case-rules.md` before generating cases. Apply the rules to every endpoint in the inventory.

For each endpoint produce a case set covering, where applicable:

1. **Positive** — all required parameters valid; verify expected status code and key response fields.
2. **Parameter boundary** — missing required field, empty value, out-of-range number, wrong type, invalid enum, over-length string.
3. **Negative / business** — non-existent resource id, duplicate create, invalid state transition.
4. **Authorization** — no token, expired token, insufficient permission (only when the spec or its security schemes imply auth).
5. **Idempotency** — repeated identical request for POST/PUT when an idempotency key or natural key is declared.

Do not invent fields that do not exist in the spec. Mark cases that depend on business rules not present in the spec as `[需业务确认]` rather than fabricating expected values.

### Step 4 — Assemble the case table

Each row must have these columns:

| 用例编号 | 接口 | 方法 | 用例标题 | 用例类型 | 前置条件 | 输入参数 | 预期结果 | 优先级 |

Rules:

- 用例编号: sequential `TC-<operationId or path>-<nnn>`.
- 接口: the path; 方法: uppercase HTTP method.
- 用例类型: one of 正向 / 边界 / 异常 / 鉴权 / 幂等.
- 输入参数: concise `name=value` list, mark missing as `<空>`.
- 预期结果: status code + key assertion (e.g. `200 且 data.id 非空`).
- 优先级: P0 for positive and auth, P1 for boundary, P2 for business edge cases.

Write the Markdown table to a `.md` file in the workspace.

### Step 5 — Export Excel

Export the same cases to `.xlsx`:

```bash
python scripts/export_xlsx.py <cases.json> -o <cases.xlsx>
```

Input JSON is an array of case objects whose keys match the table columns above. The script creates a sheet named `测试用例` with a frozen header row, auto column widths, and wrapped text.

### Step 6 — Deliver

Present both files with the file presentation tool. In the reply, summarize:

- number of endpoints parsed
- number of cases generated, broken down by 用例类型
- any `[需业务确认]` items that need user input

## Resources

### scripts/

- `parse_openapi.py` — Parse Swagger/OpenAPI JSON or YAML into a structured interface inventory.
- `export_xlsx.py` — Export case JSON to a formatted Excel workbook.

### references/

- `case-rules.md` — Detailed test design rules, parameter-type-specific boundary values, and expected-result conventions. Load this before designing cases.

### assets/

No assets needed.
