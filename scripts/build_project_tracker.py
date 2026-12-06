"""生成《SmartTemp 项目管理跟踪表.xlsx》。

数据源：project/BACKLOG.csv（唯一任务清单）。
依赖：openpyxl。运行：
    python scripts/build_project_tracker.py
输出：project/SmartTemp_项目管理跟踪表.xlsx
"""

from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "project" / "SmartTemp_项目管理跟踪表.xlsx"
BACKLOG = ROOT / "project" / "BACKLOG.csv"

FONT = "微软雅黑"
NAVY = "0E1929"
NAVY_2 = "16283F"
MINT = "4DE2C5"
MINT_LIGHT = "E7FBF7"
AMBER = "FFC46B"
AMBER_LIGHT = "FFF4DE"
BLUE = "5BA8FF"
BLUE_LIGHT = "E8F2FF"
RED = "E86A7A"
RED_LIGHT = "FDEBEE"
GREEN = "2E9E83"
GREEN_LIGHT = "E5F7F2"
GRAY = "6B7C93"
GRAY_LIGHT = "F3F6F9"
WHITE = "FFFFFF"
BORDER = "DCE6F0"
TEXT = "1F2D3D"

THIN = Side(style="thin", color=BORDER)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
DEADLINE = date(2026, 12, 7)
STATUSES = ["Backlog", "Ready", "Doing", "Review", "Done", "Blocked"]
STATUS_FILL = {
    "Backlog": GRAY_LIGHT,
    "Ready": "EEF4FB",
    "Doing": BLUE_LIGHT,
    "Review": AMBER_LIGHT,
    "Done": GREEN_LIGHT,
    "Blocked": RED_LIGHT,
}
STATUS_COLOR = {
    "Backlog": GRAY,
    "Ready": BLUE,
    "Doing": "2F6FED",
    "Review": "B7791F",
    "Done": GREEN,
    "Blocked": "C0392B",
}


def fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def font(size: int = 10, bold: bool = False, color: str = TEXT, italic: bool = False) -> Font:
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


def align(horizontal: str = "left", vertical: str = "center", wrap: bool = True) -> Alignment:
    return Alignment(horizontal=horizontal, vertical=vertical, wrap_text=wrap)


def title_block(ws, title: str, subtitle: str, end_col: int = 8) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=2, end_column=end_col)
    cell = ws.cell(row=1, column=1, value=title)
    cell.font = font(22, True, WHITE)
    cell.fill = fill(NAVY)
    cell.alignment = align("left", "center", False)
    ws.row_dimensions[1].height = 34
    ws.row_dimensions[2].height = 16
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=end_col)
    sub = ws.cell(row=3, column=1, value=subtitle)
    sub.font = font(10, False, "8FA4BF")
    sub.fill = fill(NAVY)
    sub.alignment = align("left", "center", False)
    ws.row_dimensions[3].height = 24


def header_row(ws, row: int, headers: list[str], start_col: int = 1) -> None:
    for index, value in enumerate(headers):
        cell = ws.cell(row=row, column=start_col + index, value=value)
        cell.font = font(10, True, WHITE)
        cell.fill = fill(NAVY_2)
        cell.alignment = align("center")
        cell.border = BOX
    ws.row_dimensions[row].height = 26


def section(ws, row: int, text: str, end_col: int = 8) -> None:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = font(13, True, NAVY)
    cell.alignment = align("left")
    ws.row_dimensions[row].height = 24


def widths(ws, mapping: dict[str, int]) -> None:
    for column, width in mapping.items():
        ws.column_dimensions[column].width = width


def style_cell(cell, *, bold=False, color=TEXT, bg=None, size=10, num_format=None):
    cell.font = font(size, bold, color)
    cell.alignment = align("left" if isinstance(cell.value, str) else "center")
    cell.border = BOX
    if bg:
        cell.fill = fill(bg)
    if num_format:
        cell.number_format = num_format


def load_tasks() -> list[dict]:
    with BACKLOG.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def build_cover(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "使用说明"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = MINT
    widths(ws, {"A": 28, "B": 28, "C": 26, "D": 22, "E": 18, "F": 24})

    title_block(
        ws,
        "SmartTemp 智温云控 · 项目管理跟踪表",
        "v0.2.0  |  最后更新 2026-12-06  |  课程截止 2026-12-07 24:00  |  内部提交 22:30",
        6,
    )

    section(ws, 5, "这是什么？", 6)
    ws.merge_cells("A6:F6")
    note = ws["A6"]
    note.value = (
        "这不是一份只放在文件夹里的文档，而是小组每天要用的工作台："
        "任务清单是唯一任务源，看板看进度，风险页看翻车点，交接页保证换人不重启项目。"
    )
    note.font = font(10)
    note.alignment = align("left", "top")
    note.fill = fill(MINT_LIGHT)
    ws.row_dimensions[6].height = 54

    section(ws, 8, "每天 5 分钟怎么用", 6)
    steps = [
        ("1. 看", "看板页顶部 KPI 与「当前重点」，知道今天最该做什么。", "R1"),
        ("2. 领", "到任务清单筛选 Owner=自己，把状态改为 Doing；一次只做 1 件。", "每人"),
        ("3. 证", "完成后填「证据」列：命令输出/截图/PR 链接，再改为 Review。", "每人"),
        ("4. 审", "Review 人按验收标准验证，通过后改为 Done。", "R1/R3"),
        ("5. 更", "下班前更新看板、燃尽表；有阻塞写清楚找谁。", "R1"),
    ]
    header_row(ws, 9, ["动作", "说明", "", "负责人", "", ""])
    ws.merge_cells("B9:C9")
    ws.merge_cells("D9:F9")
    for index, (action, desc, owner) in enumerate(steps, start=10):
        ws.cell(row=index, column=1, value=action)
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=3)
        ws.cell(row=index, column=2, value=desc)
        ws.merge_cells(start_row=index, start_column=4, end_row=index, end_column=6)
        ws.cell(row=index, column=4, value=owner)
        for col in (1, 2, 4):
            style_cell(ws.cell(row=index, column=col))
        ws.row_dimensions[index].height = 34

    section(ws, 16, "状态定义（任务清单下拉值）", 6)
    header_row(ws, 17, ["状态", "含义", "", "进入条件", "", ""])
    ws.merge_cells("B17:C17")
    ws.merge_cells("D17:F17")
    definitions = [
        ("Backlog", "以后再做", "有 ID 和一句话目标，但还没排期"),
        ("Ready", "可以开工", "负责人、验收标准、依赖明确"),
        ("Doing", "正在做", "已切分支；每人最多 2 张"),
        ("Review", "等待复核", "自测通过，提交人或 PR 待验证"),
        ("Done", "已完成", "验收标准全部满足，有证据"),
        ("Blocked", "被卡住", "写明卡点、找谁、最晚升级时间"),
    ]
    for index, (status, meaning, condition) in enumerate(definitions, start=18):
        ws.cell(row=index, column=1, value=status)
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=3)
        ws.cell(row=index, column=2, value=meaning)
        ws.merge_cells(start_row=index, start_column=4, end_row=index, end_column=6)
        ws.cell(row=index, column=4, value=condition)
        for col in (1, 2, 4):
            style_cell(ws.cell(row=index, column=col), bg=STATUS_FILL[status])
        ws.cell(row=index, column=1).font = font(10, True, STATUS_COLOR[status])
        ws.row_dimensions[index].height = 26

    section(ws, 25, "配套文件（从仓库根目录看）", 6)
    header_row(ws, 26, ["文件", "用途"])
    ws.merge_cells("B26:F26")
    docs = [
        ("HANDOFF.md", "接手 10 分钟跑起来，30 分钟知道去哪改"),
        ("project/BACKLOG.csv", "任务源数据；本表由它生成"),
        ("project/RACI.md", "谁负责、谁拍板、谁备份"),
        ("project/RISK_REGISTER.md", "风险与降级方案"),
        ("project/RELEASE_CHECKLIST.md", "提交前逐项打勾"),
        ("docs/10-汇报PPT大纲.md", "12 页 PPT 结构与讲稿"),
        ("docs/11-项目报告大纲.md", "报告章节与分工"),
    ]
    for index, (name, purpose) in enumerate(docs, start=27):
        ws.cell(row=index, column=1, value=name).font = font(9, False, NAVY)
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=6)
        ws.cell(row=index, column=2, value=purpose)
        style_cell(ws.cell(row=index, column=1))
        style_cell(ws.cell(row=index, column=2))
        ws.row_dimensions[index].height = 32

    ws.merge_cells("A36:E36")
    footer = ws["A36"]
    footer.value = "提示：黄色底 = 需要你填写；不要把真实密码/Token 写进本表。"
    footer.font = font(9, False, "9A6A00")
    footer.fill = fill(AMBER_LIGHT)
    footer.alignment = align("left")
    version_cell = ws["F36"]
    version_cell.value = "v0.2.0"
    version_cell.font = font(9, False, "9A6A00")
    version_cell.fill = fill(AMBER_LIGHT)
    version_cell.alignment = align("center")


def build_board(wb: Workbook, tasks: list[dict]) -> None:
    ws = wb.create_sheet("看板")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = BLUE
    widths(ws, {"A": 16, "B": 38, "C": 10, "D": 10, "E": 30, "F": 12, "G": 12, "H": 12})
    title_block(
        ws,
        "项目看板 · Sprint 0.2",
        "目标：12/07 22:30 前提交「无硬件可演示、有截图、文档齐全」的版本",
        11,
    )

    last_row = 4 + len(tasks)
    labels = [
        ("A5", "总任务", "B5", f"=COUNTA('任务清单'!A5:A{last_row})"),
        ("C5", "已完成", "D5", f"=COUNTIF('任务清单'!G5:G{last_row},\"Done\")"),
        ("E5", "进行中", "F5", f"=COUNTIF('任务清单'!G5:G{last_row},\"Doing\")"),
        ("G5", "阻塞", "H5", f"=COUNTIF('任务清单'!G5:G{last_row},\"Blocked\")"),
        ("A7", "完成率", "B7", "=IFERROR(D5/B5,0)"),
        (
            "C7",
            "剩余工时",
            "D7",
            f"=SUMIF('任务清单'!G5:G{last_row},\"<>Done\",'任务清单'!F5:F{last_row})",
        ),
        ("E7", "距截止(天)", "F7", "=DATE(2026,12,7)-TODAY()"),
        ("G7", "当前版本", "H7", "v0.2.0"),
    ]
    for label_cell, label, value_cell, value in labels:
        ws[label_cell] = label
        ws[label_cell].font = font(9, False, GRAY)
        ws[label_cell].alignment = align("left")
        ws[value_cell] = value
        ws[value_cell].font = font(18, True, NAVY)
        ws[value_cell].alignment = align("left")
    # KPI 用整条浅色带，而不是大小不一的独立色块。
    for row in (5, 7):
        for column in range(1, 9):
            cell = ws.cell(row=row, column=column)
            cell.fill = fill(GRAY_LIGHT)
            cell.border = Border(bottom=Side(style="medium", color=MINT))
        ws.row_dimensions[row].height = 30
    ws["B7"].number_format = "0%"
    ws["D7"].number_format = "0.0"
    ws["F7"].number_format = "0"

    section(ws, 9, "今日目标（12/06）", 8)
    goals = [
        "全员跑通 run-demo.ps1 并截图发群",
        "填好 TEAM.md 名册与可用时间",
        "R2 确认硬件/引脚并拍接线照",
        "R3 用设备模拟器打通 MQTT",
        "R5 建 PPT 骨架（至少 6 页）",
        "23:00 前合并到 develop，打 v0.2.1 预标签",
    ]
    for index, goal in enumerate(goals, start=10):
        ws.cell(row=index, column=1, value="□")
        ws.cell(row=index, column=1).alignment = align("center")
        ws.cell(row=index, column=1).font = font(12, True, MINT)
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=8)
        ws.cell(row=index, column=2, value=goal).font = font(10)
        ws.cell(row=index, column=2).alignment = align("left")
        ws.row_dimensions[index].height = 21

    section(ws, 17, "当前重点（Doing / Review / Blocked）", 8)
    header_row(ws, 18, ["ID", "任务", "角色", "状态", "下一步 / 卡点"], start_col=1)
    ws.merge_cells("E18:H18")
    focus_ids = ["QA-02", "BE-07", "DOC-01", "DOC-04", "PPT-02", "FE-05", "HW-01", "HW-02", "HW-03", "HW-04", "QA-03"]
    next_step = {
        "QA-02": "用 tools/device_simulator.py 联调，确认 source=mqtt",
        "BE-07": "真实 Broker 收发 + 断线恢复",
        "DOC-01": "R3 对照代码核对接口字段",
        "DOC-04": "新人按 HANDOFF 从零跑通",
        "PPT-02": "补姓名/硬件照片/视频，核对数字",
        "FE-05": "补 390px 截图，更新 docs/assets",
        "HW-01": "确认开发板型号/引脚；12/07 10:00 未决则降级",
        "HW-02": "依赖接线，准备固件/config.py",
        "HW-03": "依赖固件，准备温度计对比",
        "HW-04": "依赖接线，低压继电器测试",
        "QA-03": "依赖硬件，准备 30 分钟观察表",
    }
    by_id = {task["ID"]: task for task in tasks}
    row = 19
    for ident in focus_ids:
        task = by_id[ident]
        values = [ident, task["Task"], task["Owner"], task["Status"], next_step[ident]]
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=row, column=offset, value=value)
            style_cell(cell, bg=STATUS_FILL.get(task["Status"]))
        ws.merge_cells(start_row=row, start_column=5, end_row=row, end_column=8)
        ws.cell(row=row, column=4).font = font(9, True, STATUS_COLOR.get(task["Status"], TEXT))
        ws.row_dimensions[row].height = 28
        row += 1

    # 状态分布 + 图表
    ws["J4"] = "状态分布"
    ws["J4"].font = font(12, True, NAVY)
    header_row(ws, 5, ["状态", "数量"], start_col=10)
    for index, status in enumerate(STATUSES, start=6):
        ws.cell(row=index, column=10, value=status)
        ws.cell(row=index, column=11, value=f"=COUNTIF('任务清单'!$G$5:$G${last_row},J{index})")
        style_cell(ws.cell(row=index, column=10), bg=STATUS_FILL[status])
        ws.cell(row=index, column=10).font = font(9, True, STATUS_COLOR[status])
        style_cell(ws.cell(row=index, column=11))
    widths(ws, {"J": 12, "K": 8, "L": 2})

    # 右侧冲刺提示，替代容易被裁切的图表。
    ws["J13"] = "冲刺提示"
    ws["J13"].font = font(12, True, NAVY)
    tips = [
        "① 硬件 10:00 未通 → 切演示模式 + 录屏",
        "② 18:00 内容冻结，不再加功能",
        "③ 22:30 提交，留 90 分钟缓冲",
    ]
    for index, tip in enumerate(tips, start=14):
        ws.merge_cells(start_row=index, start_column=10, end_row=index, end_column=11)
        cell = ws.cell(row=index, column=10, value=tip)
        cell.font = font(9, False, "6B7C93")
        cell.fill = fill(AMBER_LIGHT)
        cell.alignment = align("left", "center")
        ws.row_dimensions[index].height = 28

    # 里程碑
    section(ws, 31, "关键里程碑", 8)
    header_row(ws, 32, ["里程碑", "时间", "退出标准", "", "", "", "状态", ""])
    ws.merge_cells("C32:F32")
    ws.merge_cells("G32:H32")
    milestones = [
        ("M1 功能冻结", datetime(2026, 12, 7, 12, 0), "代码/文档可运行；不再加功能", "未开始"),
        ("M2 内容冻结", datetime(2026, 12, 7, 18, 0), "PPT/报告初稿完成", "未开始"),
        ("M3 候选发布", datetime(2026, 12, 7, 20, 0), "彩排 2 次；打包通过", "未开始"),
        ("M4 正式提交", datetime(2026, 12, 7, 22, 30), "回执截图；三处备份", "未开始"),
    ]
    for index, (name, when, exit_rule, status) in enumerate(milestones, start=33):
        ws.cell(row=index, column=1, value=name)
        ws.cell(row=index, column=2, value=when).number_format = "mm-dd hh:mm"
        ws.merge_cells(start_row=index, start_column=3, end_row=index, end_column=6)
        ws.cell(row=index, column=3, value=exit_rule)
        ws.merge_cells(start_row=index, start_column=7, end_row=index, end_column=8)
        ws.cell(row=index, column=7, value=status)
        for col in (1, 2, 3, 7):
            style_cell(ws.cell(row=index, column=col))
        ws.row_dimensions[index].height = 24


def build_tasks(wb: Workbook, tasks: list[dict]) -> None:
    ws = wb.create_sheet("任务清单")
    ws.sheet_properties.tabColor = MINT
    widths(ws, {"A": 11, "B": 10, "C": 38, "D": 10, "E": 9, "F": 10, "G": 11, "H": 16, "I": 46, "J": 11, "K": 11, "L": 18})
    title_block(ws, "任务清单（唯一任务源）", "共 39 项；状态/优先级/负责人可下拉；按 Owner 筛选即可得到个人待办", 12)

    headers = ["ID", "Epic", "任务", "负责人", "优先级", "预估工时", "状态", "依赖", "验收标准", "截止", "更新", "备注/证据"]
    header_row(ws, 4, headers)
    ws.row_dimensions[4].height = 34
    for index, task in enumerate(tasks, start=5):
        values = [
            task["ID"],
            task["Epic"],
            task["Task"],
            task["Owner"],
            task["Priority"],
            float(task["Estimate"]),
            task["Status"],
            task["DependsOn"],
            task["Acceptance"],
            DEADLINE,
            date(2026, 12, 6),
            "",
        ]
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
            if offset in (1, 2, 4, 5, 7):
                cell.alignment = align("center")
            if offset == 6:
                cell.number_format = "0.0"
            if offset in (10, 11):
                cell.number_format = "yyyy-mm-dd"
                cell.alignment = align("center")
        ws.cell(row=index, column=7).font = font(10, True, STATUS_COLOR.get(task["Status"], TEXT))
        ws.cell(row=index, column=7).fill = fill(STATUS_FILL.get(task["Status"], WHITE))
        ws.row_dimensions[index].height = 34

    last_row = 4 + len(tasks)
    total_row = last_row + 2
    ws.cell(row=total_row, column=1, value="合计")
    ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=5)
    ws.cell(row=total_row, column=6, value=f"=SUM(F5:F{last_row})")
    ws.cell(row=total_row, column=7, value=f"=COUNTIF(G5:G{last_row},\"Done\")&\" / \"&COUNTA(A5:A{last_row})")
    ws.merge_cells(start_row=total_row, start_column=8, end_row=total_row, end_column=12)
    ws.cell(row=total_row, column=8, value="完成数 / 总数（公式自动计算）")
    for col in range(1, 13):
        cell = ws.cell(row=total_row, column=col)
        cell.font = font(10, True, NAVY)
        cell.fill = fill(MINT_LIGHT)
        cell.border = BOX
    ws.cell(row=total_row, column=6).number_format = "0.0"

    # 下拉
    dv_status = DataValidation(type="list", formula1='"Backlog,Ready,Doing,Review,Done,Blocked"', allow_blank=False)
    dv_priority = DataValidation(type="list", formula1='"P0,P1,P2,P3"', allow_blank=False)
    dv_owner = DataValidation(type="list", formula1='"R1,R2,R3,R4,R5"', allow_blank=False)
    ws.add_data_validation(dv_status)
    ws.add_data_validation(dv_priority)
    ws.add_data_validation(dv_owner)
    dv_status.add(f"G5:G{last_row}")
    dv_priority.add(f"E5:E{last_row}")
    dv_owner.add(f"D5:D{last_row}")

    for status, color in STATUS_FILL.items():
        ws.conditional_formatting.add(
            f"G5:G{last_row}",
            FormulaRule(formula=[f'$G5="{status}"'], fill=fill(color)),
        )
    ws.conditional_formatting.add(
        f"E5:E{last_row}",
        FormulaRule(formula=['$E5="P0"'], font=Font(name=FONT, color="C0392B", bold=True)),
    )
    ws.auto_filter.ref = f"A4:L{last_row}"
    ws.freeze_panes = "C5"
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def build_milestones(wb: Workbook) -> None:
    ws = wb.create_sheet("里程碑")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = AMBER
    widths(ws, {"A": 20, "B": 18, "C": 34, "D": 46, "E": 12, "F": 10, "G": 12})
    title_block(ws, "里程碑与冻结时间", "内部截止早于课程截止，给上传/格式问题留缓冲", 7)
    header_row(ws, 4, ["里程碑", "时间", "交付物", "退出标准", "状态", "负责人", "剩余天数"])
    items = [
        ("M0 基线", datetime(2026, 12, 6, 15, 0), "v0.2.0 可运行基线", "无硬件可演示；37 测试通过；文档齐全", "已完成", "R1"),
        ("M1 功能冻结", datetime(2026, 12, 7, 12, 0), "代码 + 文档", "硬件或演示模式跑通；不再加功能", "未开始", "R1"),
        ("M2 内容冻结", datetime(2026, 12, 7, 18, 0), "PPT + 报告初稿", "页数/字数达标；截图/数据一致", "未开始", "R5"),
        ("M3 候选发布", datetime(2026, 12, 7, 20, 0), "v1.0.0-rc", "彩排 2 次；打包脚本通过", "未开始", "R1"),
        ("M4 正式提交", datetime(2026, 12, 7, 22, 30), "zip + bundle + 回执", "提交成功截图；三处备份", "未开始", "R1"),
        ("课程截止", datetime(2026, 12, 7, 23, 59), "—", "不再改动", "固定", "—"),
    ]
    for index, (name, when, deliverable, exit_rule, status, owner) in enumerate(items, start=5):
        values = [name, when, deliverable, exit_rule, status, owner, f"=INT(B{index})-TODAY()"]
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
            if offset == 2:
                cell.number_format = "yyyy-mm-dd hh:mm"
                cell.alignment = align("center")
            if offset == 7:
                cell.number_format = "0"
            if offset in (5, 6, 7):
                cell.alignment = align("center")
        ws.row_dimensions[index].height = 38
    dv = DataValidation(type="list", formula1='"未开始,进行中,已完成,风险,固定"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("E5:E10")
    ws.conditional_formatting.add("E5:E10", FormulaRule(formula=['$E5="已完成"'], fill=fill(GREEN_LIGHT)))
    ws.conditional_formatting.add("E5:E10", FormulaRule(formula=['$E5="风险"'], fill=fill(RED_LIGHT)))
    ws.freeze_panes = "A5"


def build_risks(wb: Workbook) -> None:
    ws = wb.create_sheet("风险")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = RED
    widths(ws, {"A": 8, "B": 34, "C": 7, "D": 7, "E": 7, "F": 8, "G": 26, "H": 50, "I": 10, "J": 14})
    title_block(ws, "风险登记册", "分值 = 概率 × 影响；≥12 红色，每天看；≥6 黄色", 10)
    header_row(ws, 4, ["ID", "风险", "概率", "影响", "分值", "等级", "触发信号", "应对 / 降级", "负责人", "复查"])
    ws.row_dimensions[4].height = 34
    risks = [
        ("R-01", "硬件损坏 / 引脚不符 / 无法读数", 4, 5, "DHT11 连续返回 None", "备 DHT11；改引脚；10:00 切演示模式 + 接线图 + 录屏", "R2", "12/07 10:00"),
        ("R-02", "公网 Broker 不稳定 / 校园网限制 1883", 4, 4, "连接超时、频繁断线", "本机 Mosquitto；手机热点；TLS 8883；最终纯演示", "R3", "12/07 11:00"),
        ("R-03", "截止前合并冲突 / 覆盖代码", 3, 4, "同文件两人改；pull 冲突", "模块归属；每天合并；冻结后只修 P0；禁止 force push", "R1", "每天"),
        ("R-04", "PPT 没做完 / 没有效果图", 4, 5, "12/07 14:00 页数不足", "12 页大纲；先填图后润色；演示模式截图；录屏兜底", "R5", "12/07 14:00"),
        ("R-05", "报告与代码/接口不一致", 3, 3, "文档字段与 API 不同", "以 docs/03 为唯一契约；R3 复核", "R5", "12/07 17:00"),
        ("R-06", "演示现场网络/浏览器故障", 3, 4, "页面打不开；SSE 断", "本地演示 + 离线资源；提前录 3–5 分钟视频；备用笔记本", "R1", "12/07 19:00"),
        ("R-07", "数据库/截图/视频丢失", 2, 5, "误删 data；电脑故障", "每晚备份网盘 + U 盘；Git 提交；截图入库", "R1", "每天"),
        ("R-08", "密钥/隐私泄露", 2, 5, ".env/WiFi 密码被提交", ".gitignore；提交前检查；公网 Topic 不带姓名", "R1", "每次提交"),
        ("R-09", "模拟数据被误认为真实数据", 3, 4, "PPT 未标注演示模式", "页面/PPT/报告统一标注；硬件数据单独截图；主动说明", "R4", "12/07 16:00"),
        ("R-10", "组员失联 / 临时有事", 3, 4, "2 小时无响应", "RACI 备份人接手；任务拆小；关键模块双人懂", "R1", "每天"),
        ("R-11", "提交格式不符 / 上传失败", 2, 5, "平台限制大小/格式", "提前 24h 试传；zip + bundle；22:30 提交", "R1", "12/07 20:00"),
        ("R-12", "SQLite 在云平台重启丢数据", 3, 3, "Render 重启后历史为空", "挂载持久磁盘；或只把云部署当展示，答辩用本地", "R3", "部署前"),
    ]
    for index, (ident, risk, probability, impact, trigger, response, owner, review) in enumerate(risks, start=5):
        values = [ident, risk, probability, impact, f"=C{index}*D{index}", f'=IF(E{index}>=12,"红",IF(E{index}>=6,"黄","绿"))', trigger, response, owner, review]
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
            if offset in (1, 3, 4, 5, 6, 9, 10):
                cell.alignment = align("center")
        ws.row_dimensions[index].height = 40
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("C5:D16")
    ws.conditional_formatting.add("F5:F16", FormulaRule(formula=['$F5="红"'], fill=fill(RED_LIGHT), font=Font(name=FONT, color="C0392B", bold=True)))
    ws.conditional_formatting.add("F5:F16", FormulaRule(formula=['$F5="黄"'], fill=fill(AMBER_LIGHT), font=Font(name=FONT, color="9A6A00", bold=True)))
    ws.conditional_formatting.add("F5:F16", FormulaRule(formula=['$F5="绿"'], fill=fill(GREEN_LIGHT)))
    ws.auto_filter.ref = "A4:J16"
    ws.freeze_panes = "C5"


def build_roles(wb: Workbook) -> None:
    ws = wb.create_sheet("分工")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = BLUE
    widths(ws, {"A": 22, "B": 14, "C": 12, "D": 16, "E": 18, "F": 32, "G": 10})
    title_block(ws, "团队名册与 RACI", "黄色底为待填写；3 人组按 HANDOFF 合并角色，但每行保留一个 A", 7)

    section(ws, 5, "名册（请填写）", 7)
    header_row(ws, 6, ["角色", "姓名", "学号后4位", "GitHub", "联系方式", "主责模块", "备份"])
    roster = [
        ("R1 项目负责人/集成", "", "", "", "", "计划、合并、发布、答辩统筹", "R2"),
        ("R2 硬件与固件", "", "", "", "", "接线、ESP32、MQTT 设备侧", "R3"),
        ("R3 后端与数据", "", "", "", "", "Flask、SQLite、控制、测试", "R2"),
        ("R4 前端与可视化", "", "", "", "", "仪表盘、图表、截图", "R5"),
        ("R5 文档与答辩", "", "", "", "", "设计文档、PPT、报告", "R4"),
    ]
    for index, values in enumerate(roster, start=7):
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell, bg=AMBER_LIGHT if 2 <= offset <= 5 else None)
        ws.row_dimensions[index].height = 28

    section(ws, 13, "RACI（R=执行，A=拍板，C=咨询，I=告知）", 7)
    header_row(ws, 14, ["工作项", "R1", "R2", "R3", "R4", "R5", "备注"])
    raci = [
        ("项目计划/进度", "A/R", "C", "C", "C", "C", "R1 拍板"),
        ("需求范围/选题", "A", "C", "R", "C", "R", "R5 记录"),
        ("系统架构", "A", "C", "R", "C", "C", "R3 主笔"),
        ("硬件选型/接线", "I", "A/R", "C", "I", "I", "强电需指导"),
        ("ESP32 固件", "I", "A/R", "C", "I", "I", "R2 主责"),
        ("MQTT 联调", "A", "R", "R", "I", "I", "双人联调"),
        ("Flask API/控制", "I", "C", "A/R", "C", "I", "R3 主责"),
        ("SQLite/数据", "I", "I", "A/R", "I", "I", "R3 主责"),
        ("前端仪表盘/图表", "I", "I", "C", "A/R", "C", "R4 主责"),
        ("自动化测试", "A", "C", "R", "C", "I", "R3 主责"),
        ("部署/演示环境", "A", "C", "R", "C", "I", "R1 拍板"),
        ("Git/合并/发布", "A/R", "C", "C", "C", "C", "R1 主责"),
        ("概要设计/接口文档", "A", "C", "C", "C", "R", "R5 主笔"),
        ("PPT 内容/视觉", "A", "C", "C", "R", "R", "R5 主笔"),
        ("项目报告", "A", "C", "C", "C", "R", "R5 主笔"),
        ("答辩主讲/控时", "A/R", "R", "R", "R", "R", "R1 主讲"),
        ("交接/备份", "A", "R", "R", "R", "R", "全员"),
        ("提交与归档", "A/R", "I", "I", "I", "C", "R1 主责"),
    ]
    for index, values in enumerate(raci, start=15):
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
            if offset > 1:
                cell.alignment = align("center")
            if value == "A/R":
                cell.font = font(9, True, GREEN)
            elif value == "A":
                cell.font = font(9, True, NAVY)
        ws.row_dimensions[index].height = 23

    ws.merge_cells("A35:G35")
    note = ws["A35"]
    note.value = "决策规则：功能取舍由 R1 在 30 分钟内拍板；接口变更由 R3 当天确认；强电接线必须有人指导。"
    note.font = font(9, False, "6B7C93")
    note.fill = fill(GRAY_LIGHT)
    note.alignment = align("left")


def build_handoff(wb: Workbook) -> None:
    ws = wb.create_sheet("交接")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = "8E7CC3"
    widths(ws, {"A": 14, "B": 16, "C": 16, "D": 26, "E": 18, "F": 38, "G": 30, "H": 18})
    title_block(ws, "交接记录", "交接 = 接收人亲手跑通 + 签字，不是发一个压缩包", 8)

    section(ws, 5, "记录 #01 · 基线 v0.2.0", 8)
    fields = [
        ("日期", "2026-12-06"),
        ("交出人", "项目基线（初始化）"),
        ("接收人", "SmartTemp 项目组"),
        ("范围", "全部代码、设计文档、项目管理资料、截图"),
        ("分支/Commit", "main @ v0.2.0"),
        ("验证结果", "37 passed；页面无 console error；截图已生成"),
        ("已知问题", "真实 ESP32/MQTT 未验收；PPT/报告未定稿"),
        ("下一步", "填名册；R2 接线；R3 用模拟器联调；R5 做 PPT"),
    ]
    for index, (label, value) in enumerate(fields, start=6):
        ws.cell(row=index, column=1, value=label).font = font(9, True, GRAY)
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=8)
        cell = ws.cell(row=index, column=2, value=value)
        style_cell(cell)
        cell.alignment = align("left")
        ws.row_dimensions[index].height = 24

    section(ws, 15, "接收人自检（全部打勾才算交接完成）", 8)
    checks = [
        "我从自己的账号 clone 了仓库，能看到提交历史",
        "我在干净目录按 HANDOFF.md 跑通了演示",
        "我跑通了 scripts/test.ps1，看到 37 passed",
        "我能指出「目标温度从页面到设备」经过的模块",
        "我知道当前最大 3 个风险和降级方案",
        "我完成了一次小改动并提交 PR",
        "我们在 HANDOFF_LOG.md 签了字",
    ]
    for index, text in enumerate(checks, start=16):
        ws.cell(row=index, column=1, value="□").font = font(12, True, MINT)
        ws.cell(row=index, column=1).alignment = align("center")
        ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=8)
        ws.cell(row=index, column=2, value=text).font = font(10)
        ws.row_dimensions[index].height = 22

    section(ws, 24, "待交接模块（按角色）", 8)
    header_row(ws, 25, ["模块", "负责人", "备份", "当前状态", "接收人", "第一件事"])
    ws.merge_cells("F25:H25")
    modules = [
        ("firmware/", "R2", "R3", "代码完成，未实物验收", "", "跑设备模拟器 → 接线"),
        ("smarttemp/ + tests/", "R3", "R2", "可用，37 测试通过", "", "读 snapshot 链路 → 加测试"),
        ("templates/ + static/", "R4", "R5", "可用，桌面/手机已检查", "", "改文案 → 截图"),
        ("docs/ + PPT/报告", "R5", "R1", "文档完成，PPT/报告未定稿", "", "建 PPT 骨架"),
        ("发布/提交", "R1", "R5", "脚本就绪，待打 tag", "", "按 RELEASE_CHECKLIST 走"),
    ]
    for index, values in enumerate(modules, start=26):
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
        ws.merge_cells(start_row=index, start_column=6, end_row=index, end_column=8)
        ws.row_dimensions[index].height = 28

    ws["H31"] = "签字：__________"
    ws["H31"].font = font(9, False, GRAY)
    ws["H31"].alignment = align("right", "center", False)


def build_submit(wb: Workbook) -> None:
    ws = wb.create_sheet("提交清单")
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = GREEN
    widths(ws, {"A": 14, "B": 46, "C": 10, "D": 12, "E": 12, "F": 36})
    title_block(ws, "提交前检查清单", "目标：12/07 22:30 提交，留 90 分钟缓冲；逐项打勾，不靠记忆", 6)
    header_row(ws, 4, ["类别", "检查项", "负责人", "截止", "状态", "证据/位置"])
    ws.row_dimensions[4].height = 32
    items = [
        ("代码", "git status 干净；main 与 develop 一致", "R1", "12/07 20:00", "未完成", ""),
        ("代码", "scripts/check.ps1 通过（compile + 37 tests）", "R3", "12/07 18:00", "未完成", ""),
        ("代码", "干净目录按 README 从零跑通", "R5", "12/07 20:00", "未完成", ""),
        ("代码", "页面无 console error；桌面/手机截图", "R4", "12/07 18:00", "未完成", ""),
        ("数据", "真实设备连续上报 ≥10 分钟（如有）", "R2", "12/07 18:00", "未完成", ""),
        ("安全", "无 .env / config.py / *.db / 密码入库", "R1", "12/07 20:00", "未完成", ""),
        ("安全", "公网 Topic 带学号；截图无隐私", "R4", "12/07 18:00", "未完成", ""),
        ("文档", "概要设计/接口/数据库与代码一致", "R5", "12/07 18:00", "未完成", ""),
        ("文档", "PPT 12 页，含截图/视频/分工", "R5", "12/07 18:00", "未完成", ""),
        ("文档", "报告含测试结果与限制说明", "R5", "12/07 18:00", "未完成", ""),
        ("发布", "打 tag v1.0.0；package_release 生成 zip+bundle", "R1", "12/07 21:30", "未完成", ""),
        ("发布", "解压候选包到新目录再跑一次", "R1", "12/07 22:00", "未完成", ""),
        ("提交", "思源学堂上传 + 回执截图", "R1", "12/07 22:30", "未完成", ""),
        ("提交", "U 盘 + 网盘 + 组员本地三处备份", "R1", "12/07 22:40", "未完成", ""),
        ("答辩", "彩排 2 次；视频本地可播", "R1", "12/07 20:00", "未完成", ""),
    ]
    for index, values in enumerate(items, start=5):
        for offset, value in enumerate(values, start=1):
            cell = ws.cell(row=index, column=offset, value=value)
            style_cell(cell)
            if offset in (3, 4, 5):
                cell.alignment = align("center")
        ws.row_dimensions[index].height = 30
    dv = DataValidation(type="list", formula1='"未完成,已完成,不适用"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("E5:E19")
    ws.conditional_formatting.add("E5:E19", FormulaRule(formula=['$E5="已完成"'], fill=fill(GREEN_LIGHT), font=Font(name=FONT, color=GREEN, bold=True)))
    ws.conditional_formatting.add("E5:E19", FormulaRule(formula=['$E5="未完成"'], fill=fill(AMBER_LIGHT)))
    ws.auto_filter.ref = "A4:F19"
    ws.freeze_panes = "A5"


def main() -> None:
    tasks = load_tasks()
    wb = Workbook()
    wb.calculation.fullCalcOnLoad = True
    build_cover(wb)
    build_board(wb, tasks)
    build_tasks(wb, tasks)
    build_milestones(wb)
    build_risks(wb)
    build_roles(wb)
    build_handoff(wb)
    build_submit(wb)

    for ws in wb.worksheets:
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        if ws.sheet_properties.pageSetUpPr is None:
            ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        else:
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        # 合并单元格的尾部可能没有值，LibreOffice/Excel 自动推断会截断；
        # 显式设置打印区域，保证导出 PDF 时右侧列不被裁掉。
        ws.print_area = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
        ws.print_options.horizontalCentered = True

    wb.save(OUT)
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.0f} KB，{len(wb.worksheets)} 个工作表）")


if __name__ == "__main__":
    main()
