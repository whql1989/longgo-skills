#!/usr/bin/env python3
"""Export API test cases from JSON to a formatted Excel workbook.

Usage:
    python export_xlsx.py <cases.json> [-o cases.xlsx]

Input JSON is an array of objects. Expected columns (missing keys are left blank):
    用例编号, 接口, 方法, 用例标题, 用例类型, 前置条件, 输入参数, 预期结果, 优先级
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is required. Install it with: pip install openpyxl", file=sys.stderr)
    sys.exit(1)

COLUMNS = ["用例编号", "接口", "方法", "用例标题", "用例类型", "前置条件", "输入参数", "预期结果", "优先级"]
WIDTHS = [22, 26, 10, 34, 12, 24, 40, 40, 10]

TYPE_FILLS = {
    "正向": "D6EAF8",
    "鉴权": "F9E79F",
    "边界": "FADBD8",
    "异常": "F5CBA7",
    "幂等": "E8DAEF",
}


def load_cases(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("cases", [])
    if not isinstance(data, list):
        raise ValueError("Input JSON must be an array of case objects (or {\"cases\": [...]})")
    return data


def build_workbook(cases):
    wb = Workbook()
    ws = wb.active
    ws.title = "测试用例"

    thin = Side(style="thin", color="B0B0B0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill("solid", fgColor="2E86C1")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    wrap = Alignment(wrap_text=True, vertical="top")

    for col, name in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col, value=name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
        ws.column_dimensions[get_column_letter(col)].width = WIDTHS[col - 1]
    ws.row_dimensions[1].height = 24

    for r, case in enumerate(cases, start=2):
        for c, name in enumerate(COLUMNS, start=1):
            value = case.get(name, "")
            if isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False)
            cell = ws.cell(row=r, column=c, value=value)
            cell.alignment = wrap
            cell.border = border
        ctype = str(case.get("用例类型", ""))
        if ctype in TYPE_FILLS:
            ws.cell(row=r, column=5).fill = PatternFill("solid", fgColor=TYPE_FILLS[ctype])

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{len(cases) + 1}"
    return wb


def main():
    parser = argparse.ArgumentParser(description="Export test cases JSON to Excel")
    parser.add_argument("cases", help="Path to the cases JSON file")
    parser.add_argument("-o", "--output", help="Output .xlsx path (default: <cases>.xlsx)")
    args = parser.parse_args()

    try:
        cases = load_cases(args.cases)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    output = args.output or str(Path(args.cases).with_suffix(".xlsx"))
    wb = build_workbook(cases)
    wb.save(output)
    print(f"Exported {len(cases)} cases to {output}")


if __name__ == "__main__":
    main()
