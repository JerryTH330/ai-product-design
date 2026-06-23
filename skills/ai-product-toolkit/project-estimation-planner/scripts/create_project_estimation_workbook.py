#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
SUB_FILL = PatternFill("solid", fgColor="D9EAF7")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
FORMULA_FILL = PatternFill("solid", fgColor="E2F0D9")
THIN = Side(style="thin", color="B7B7B7")
ALL_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def set_cell(ws, cell, value, *, bold=False, fill=None, number_format=None, align="center"):
    ws[cell] = value
    ws[cell].font = Font(bold=bold)
    ws[cell].border = ALL_BORDER
    if fill:
        ws[cell].fill = fill
    if number_format:
        ws[cell].number_format = number_format
    ws[cell].alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)


def style_row(ws, row_num, values, widths=None):
    for idx, value in enumerate(values, start=1):
        cell = ws.cell(row=row_num, column=idx, value=value)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL
        cell.border = ALL_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if widths and idx <= len(widths):
            ws.column_dimensions[chr(64 + idx)].width = widths[idx - 1]


def build_instruction_sheet(wb: Workbook):
    ws = wb.create_sheet("说明")
    ws.sheet_view.showGridLines = False
    ws["A1"] = "项目估算工作簿使用说明"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A3"] = "这个工作簿用于承接基于 PRD 的 WBS、人天、费用和排期评估。黄色区域建议作为输入，绿色区域为公式结果。"
    ws["A5"] = "推荐填写顺序："
    ws["A6"] = "1. 先填“汇总”中的项目基础信息和估算口径"
    ws["A7"] = "2. 再填“WBS明细”中的任务拆解"
    ws["A8"] = "3. 再填“人天评估”中的产品项 × 岗位人天"
    ws["A9"] = "4. 最后检查“费用评估”和“排期与风险”"
    ws.column_dimensions["A"].width = 90


def build_summary_sheet(wb: Workbook):
    ws = wb.create_sheet("汇总")
    ws.freeze_panes = "A3"
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20

    set_cell(ws, "A1", "项目估算汇总", bold=True)
    ws.merge_cells("A1:D1")
    for cell in ws["1:1"]:
        cell.fill = HEADER_FILL
        cell.font = Font(bold=True, color="FFFFFF", size=12)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    labels = [
        ("A3", "项目名称"),
        ("A4", "版本名称"),
        ("A5", "估算口径"),
        ("A6", "单价档位"),
        ("A7", "风险缓冲"),
        ("A9", "总人天"),
        ("A10", "总费用"),
        ("A11", "含缓冲总费用"),
        ("A12", "建议周期"),
    ]
    for cell, label in labels:
        set_cell(ws, cell, label, bold=True, fill=SUB_FILL, align="left")

    for cell in ["B3", "B4", "B5", "B6", "B12"]:
        set_cell(ws, cell, "", fill=INPUT_FILL, align="left")
    set_cell(ws, "B7", 0.15, fill=INPUT_FILL, number_format="0%")
    set_cell(ws, "B9", "=SUM(费用评估!C2:C9)", fill=FORMULA_FILL, number_format="#,##0.0")
    set_cell(ws, "B10", "=SUM(费用评估!D2:D9)", fill=FORMULA_FILL, number_format='"¥"#,##0')
    set_cell(ws, "B11", "=B10*(1+B7)", fill=FORMULA_FILL, number_format='"¥"#,##0')

    ws["A14"] = "范围说明"
    ws["A14"].font = Font(bold=True)
    ws["A15"] = "本期必做："
    ws["A16"] = "可后置："
    ws["A17"] = "不做范围："
    for row in range(15, 18):
        ws[f"B{row}"] = ""
        ws[f"B{row}"].fill = INPUT_FILL
        ws[f"B{row}"].border = ALL_BORDER
        ws[f"B{row}"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws.row_dimensions[15].height = 36
    ws.row_dimensions[16].height = 36
    ws.row_dimensions[17].height = 36


def build_wbs_sheet(wb: Workbook):
    ws = wb.create_sheet("WBS明细")
    headers = [
        "WBS编号",
        "一级模块",
        "二级功能/页面",
        "任务名称",
        "责任岗位",
        "开始日期",
        "结束日期",
        "前置依赖",
        "预计人天",
        "岗位单价",
        "任务费用",
        "交付物",
        "完成标准",
        "状态",
        "备注",
    ]
    widths = [12, 18, 20, 28, 14, 12, 12, 18, 10, 12, 12, 18, 22, 12, 18]
    style_row(ws, 1, headers, widths)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:O200"

    for row in range(2, 202):
        for col in range(1, 16):
            cell = ws.cell(row=row, column=col)
            cell.border = ALL_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws[f"I{row}"].number_format = "#,##0.0"
        ws[f"J{row}"].number_format = '"¥"#,##0'
        ws[f"K{row}"] = f"=IF(OR(I{row}=\"\",J{row}=\"\"),\"\",I{row}*J{row})"
        ws[f"K{row}"].number_format = '"¥"#,##0'
        for ref in [f"A{row}", f"B{row}", f"C{row}", f"D{row}", f"E{row}", f"H{row}", f"L{row}", f"M{row}", f"N{row}", f"O{row}"]:
            ws[ref].fill = INPUT_FILL
        ws[f"I{row}"].fill = INPUT_FILL
        ws[f"J{row}"].fill = INPUT_FILL
        ws[f"K{row}"].fill = FORMULA_FILL


def build_effort_sheet(wb: Workbook):
    ws = wb.create_sheet("人天评估")
    headers = [
        "产品项",
        "产品经理",
        "UI设计",
        "前端开发",
        "后端开发",
        "测试",
        "算法/AI",
        "数据开发/分析",
        "实施/运维",
        "小计",
    ]
    widths = [22, 12, 12, 12, 12, 10, 12, 14, 12, 10]
    style_row(ws, 1, headers, widths)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:J100"

    for row in range(2, 102):
        for col in range(1, 11):
            cell = ws.cell(row=row, column=col)
            cell.border = ALL_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws[f"A{row}"].fill = INPUT_FILL
        for col in "BCDEFGHI":
            ws[f"{col}{row}"].fill = INPUT_FILL
            ws[f"{col}{row}"].number_format = "#,##0.0"
        ws[f"J{row}"] = f"=SUM(B{row}:I{row})"
        ws[f"J{row}"].fill = FORMULA_FILL
        ws[f"J{row}"].number_format = "#,##0.0"

    total_row = 103
    set_cell(ws, f"A{total_row}", "合计", bold=True, fill=SUB_FILL, align="left")
    for col in "BCDEFGHIJ":
        ws[f"{col}{total_row}"] = f"=SUM({col}2:{col}101)"
        ws[f"{col}{total_row}"].fill = FORMULA_FILL
        ws[f"{col}{total_row}"].font = Font(bold=True)
        ws[f"{col}{total_row}"].border = ALL_BORDER
        ws[f"{col}{total_row}"].alignment = Alignment(horizontal="center", vertical="center")
        ws[f"{col}{total_row}"].number_format = "#,##0.0"


def build_cost_sheet(wb: Workbook):
    ws = wb.create_sheet("费用评估")
    headers = ["岗位", "人天单价（元/人天）", "预计人天", "小计（元）", "单价档位", "备注"]
    widths = [16, 18, 12, 14, 12, 22]
    style_row(ws, 1, headers, widths)
    ws.freeze_panes = "A2"

    roles = [
        ("产品经理", 1800, "=SUM(人天评估!B2:B101)"),
        ("UI设计", 1200, "=SUM(人天评估!C2:C101)"),
        ("前端开发", 1500, "=SUM(人天评估!D2:D101)"),
        ("后端开发", 1800, "=SUM(人天评估!E2:E101)"),
        ("测试", 1200, "=SUM(人天评估!F2:F101)"),
        ("算法/AI", 2600, "=SUM(人天评估!G2:G101)"),
        ("数据开发/分析", 1800, "=SUM(人天评估!H2:H101)"),
        ("实施/运维", 1300, "=SUM(人天评估!I2:I101)"),
    ]

    for idx, (role, unit_price, effort_formula) in enumerate(roles, start=2):
        set_cell(ws, f"A{idx}", role, fill=INPUT_FILL, align="left")
        set_cell(ws, f"B{idx}", unit_price, fill=INPUT_FILL, number_format='"¥"#,##0')
        set_cell(ws, f"C{idx}", effort_formula, fill=FORMULA_FILL, number_format="#,##0.0")
        set_cell(ws, f"D{idx}", f"=B{idx}*C{idx}", fill=FORMULA_FILL, number_format='"¥"#,##0')
        set_cell(ws, f"E{idx}", "中位版", fill=INPUT_FILL)
        set_cell(ws, f"F{idx}", "", fill=INPUT_FILL, align="left")

    total_row = 10
    set_cell(ws, f"A{total_row}", "合计", bold=True, fill=SUB_FILL, align="left")
    set_cell(ws, f"B{total_row}", "", fill=SUB_FILL)
    set_cell(ws, f"C{total_row}", "=SUM(C2:C9)", fill=FORMULA_FILL, number_format="#,##0.0")
    set_cell(ws, f"D{total_row}", "=SUM(D2:D9)", fill=FORMULA_FILL, number_format='"¥"#,##0')
    set_cell(ws, f"E{total_row}", "", fill=SUB_FILL)
    set_cell(ws, f"F{total_row}", "", fill=SUB_FILL)


def build_schedule_sheet(wb: Workbook):
    ws = wb.create_sheet("排期与风险")
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 70

    set_cell(ws, "A1", "排期与风险", bold=True)
    ws.merge_cells("A1:B1")
    for cell in ws["1:1"]:
        cell.fill = HEADER_FILL
        cell.font = Font(bold=True, color="FFFFFF", size=12)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    sections = [
        ("A3", "并行安排建议"),
        ("A6", "关键路径"),
        ("A9", "主要风险"),
        ("A13", "待确认问题"),
    ]
    for cell, title in sections:
        set_cell(ws, cell, title, bold=True, fill=SUB_FILL, align="left")
        value_cell = f"B{cell[1:]}"
        set_cell(ws, value_cell, "", fill=INPUT_FILL, align="left")
        ws.row_dimensions[int(cell[1:])].height = 40


def build_workbook(output_path: Path):
    wb = Workbook()
    default_sheet = wb.active
    wb.remove(default_sheet)

    build_instruction_sheet(wb)
    build_summary_sheet(wb)
    build_wbs_sheet(wb)
    build_effort_sheet(wb)
    build_cost_sheet(wb)
    build_schedule_sheet(wb)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main():
    if len(sys.argv) != 2:
        print("Usage: create_project_estimation_workbook.py <output.xlsx>")
        raise SystemExit(1)

    output_path = Path(sys.argv[1]).expanduser().resolve()
    if output_path.suffix.lower() != ".xlsx":
        print("Output file must end with .xlsx")
        raise SystemExit(1)

    build_workbook(output_path)
    print(output_path)


if __name__ == "__main__":
    main()
