"""生成《SmartTemp 教师查阅指南》DOCX，供异步评审使用。"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables" / "SmartTemp_教师查阅指南.docx"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x55, 0x65, 0x75)
MINT = RGBColor(0x0E, 0x8F, 0x7E)
AMBER = RGBColor(0xA8, 0x6A, 0x00)
LINE = "D9E2E8"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False, size: int = 9, color=INK) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(14 if level == 1 else 11)
    run.font.bold = True
    run.font.color.rgb = MINT if level == 1 else INK
    if level == 1:
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "8")
        bottom.set(qn("w:space"), "2")
        bottom.set(qn("w:color"), "B7DCD5")
        bdr.append(bottom)
        pPr.append(bdr)


def body(doc: Document, text: str, size: int = 9.5, color=INK, space_after: int = 2) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run(text)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.font.color.rgb = color


def bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.55)
    run = p.add_run(text)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(9)
    run.font.color.rgb = INK


def table(doc: Document, headers: list[str], rows: list[tuple[str, ...]], widths: list[float]) -> None:
    table_obj = doc.add_table(rows=1, cols=len(headers))
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_obj.style = "Table Grid"
    hdr = table_obj.rows[0].cells
    for i, text in enumerate(headers):
        set_cell_text(hdr[i], text, bold=True, size=8.5, color=RGBColor(0xFF, 0xFF, 0xFF))
        set_cell_shading(hdr[i], "1F2937")
    for row in rows:
        cells = table_obj.add_row().cells
        for i, text in enumerate(row):
            set_cell_text(cells[i], text, size=8.5)
    for row in table_obj.rows:
        for i, width in enumerate(widths):
            row.cells[i].width = Cm(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)

    style = doc.styles["Normal"]
    style.font.name = "Microsoft YaHei"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    style.font.size = Pt(9.5)

    # header strip
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("SMARTTEMP  /  教师查阅指南")
    r.font.name = "Consolas"
    r.font.size = Pt(8)
    r.font.bold = True
    r.font.color.rgb = MINT

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("SmartTemp 智温云控")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = INK

    body(doc, "基于 ESP32-S3 + DHT11 + MQTT + Flask + SQLite 的远程环境监测与温控系统", 10.5, MUTED)
    body(doc, "课程项目提交版 · 教师查阅版 · 2026-12-07", 9, MUTED, 6)
    body(
        doc,
        "本版本为异步查阅版：不需要现场汇报或现场操作。报告、PPT、视频、截图与测试结果均已离线打包；"
        "建议先读本指南 2 分钟，再按需查阅对应文件。",
        9.5,
        INK,
        5,
    )

    heading(doc, "一、3 分钟阅读路径")
    table(
        doc,
        ["顺序", "看什么", "重点"],
        [
            ("1", "本指南", "提交范围、核心结果、已知边界"),
            ("2", "PPT 第 2、3、5、8、9、11 页", "问题、架构、实物、界面、测试、交付"),
            ("3", "报告摘要 + 第 5 章", "方法、实测数据、限制"),
            ("4", "36 秒视频", "DHT11 + MQTT 实机操作：24→22℃"),
        ],
        [1.2, 7.0, 8.2],
    )
    body(doc, "如需完整评审：报告 26 页（含 7 章、参考文献、3 个附录）＋ PPT 12 页＋ 视频 36 秒。", 9, MUTED, 5)

    heading(doc, "二、提交文件清单")
    table(
        doc,
        ["文件", "用途", "说明"],
        [
            ("SmartTemp_项目报告.pdf", "主评审材料", "26 页，DOCX 可编辑版同目录"),
            ("SmartTemp_汇报PPT_v1.0.pdf", "概览", "12 页；PPTX 含讲者备注"),
            ("SmartTemp_演示视频.mp4", "实机演示", "36 秒，1280×720"),
            ("SmartTemp_教师查阅指南.pdf", "阅读导航", "本文件"),
            ("SmartTemp_v1.0.0_*.zip", "完整提交包", "源码、文档、报告、PPT、视频、Git bundle"),
        ],
        [5.4, 3.2, 7.7],
    )

    heading(doc, "三、项目结果摘要")
    bullet(doc, "主链路：ESP32-S3 → DHT11 → MQTT（broker.emqx.io）→ Flask → SQLite → Web/SSE。")
    bullet(doc, "实机数据：24.0℃、48–52%RH；10 分钟连续 202 个样本，3 秒一次，无缺采样。")
    bullet(doc, "远程设定：页面目标 24→22℃，设备端收到命令并计算 cooling/heating；继电器未接。")
    bullet(doc, "自动化测试：37 个 pytest 全部通过；接口、数据库、控制、趋势、校验、演示模式。")
    bullet(doc, "交付物：26 页报告、12 页 PPT、36 秒视频、教师查阅指南、Git bundle。")
    bullet(doc, "Git：main @ v1.0.0；完整历史可通过 bundle 恢复；发布包附 SHA256。")
    body(doc, "说明：DHT11 未用标准温度计做点校准；OLED 与继电器未接；稳定性观察为 10 分钟，不是 24 小时。", 8.8, AMBER, 4)

    doc.add_page_break()
    heading(doc, "四、课程要求与证据对照")
    table(
        doc,
        ["课程要求", "对应材料", "位置"],
        [
            ("完整系统功能", "采集/传输/存储/展示/远程设定", "报告第 4 章；PPT 第 3、6、7、8 页"),
            ("需求分析", "场景、功能/非功能、验收标准", "报告第 2 章；docs/01"),
            ("概要设计", "架构、硬件、软件分层、数据库、接口", "报告第 3 章；docs/02–04"),
            ("系统实现", "固件、服务端、前端、演示模式", "报告第 4 章；smarttemp/、firmware/"),
            ("系统测试", "37 个自动化 + 实机 10 分钟", "报告第 5 章；docs/05"),
            ("项目管理", "看板、RACI、风险、里程碑、Git", "报告第 6 章；project/"),
            ("演示/效果", "实机截图、实物照片、36 秒视频", "PPT 第 5/8 页；视频"),
        ],
        [3.6, 6.6, 6.2],
    )

    heading(doc, "五、如何复现（不需要硬件也能看）")
    body(doc, "1. 解压提交包，进入目录，执行 setup.bat（首次）与 run-demo.bat；浏览器打开 http://127.0.0.1:5000。", 9)
    body(doc, "2. 无硬件时页面显示“演示模式”，数据来自热力学模拟器；这是可复现的降级路径。", 9)
    body(doc, "3. 有硬件时执行 run-live.bat；固件 config.py 填 WiFi/MQTT，DHT11 DATA 接 GPIO4。", 9)
    body(doc, "4. 自动化测试：test.bat，期望 37 passed；详细命令见 README 与 HANDOFF。", 9, INK, 5)

    heading(doc, "六、已知边界（如实说明，不冒充已验收）")
    bullet(doc, "OLED/TFT 与继电器未接：现有页面与 MQTT 控制链路已实测，但执行器动作未验收。")
    bullet(doc, "DHT11 未做标准温度计点校准，精度按模块标称 ±2℃/±5%RH。")
    bullet(doc, "稳定性只做 10 分钟；24 小时长稳、断 WiFi 恢复、拔插传感器未做。")
    bullet(doc, "SQLite 为单机部署，云平台需持久磁盘；趋势仅做短期线性估计。")
    body(doc, "这些边界在报告 5.4、PPT 第 9 页、README 第 9 节均有同样表述，前后一致。", 8.8, MUTED, 4)

    heading(doc, "七、材料索引")
    table(
        doc,
        ["材料", "路径"],
        [
            ("需求/概要/接口/数据库", "docs/01–04"),
            ("测试计划与报告", "docs/05-测试计划与报告.md"),
            ("部署与演示", "docs/06-部署与演示.md"),
            ("评审问答库（原答辩版）", "docs/12-评审问答库.md"),
            ("项目管理看板", "project/PROJECT_BOARD.md"),
            ("交接说明", "HANDOFF.md、project/HANDOFF_LOG.md"),
            ("Git 历史", "dist/*.bundle；`git clone <bundle>`"),
        ],
        [5.0, 11.4],
    )

    body(doc, "— 本版本为教师异步查阅版，无需现场汇报；如对某页有疑问，可直接定位到对应章节/代码。", 8.5, MUTED, 0)

    # footer
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("SmartTemp 智温云控 · 教师查阅指南 · v1.0.0")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.core_properties.author = "龙昊翔"
    doc.core_properties.title = "SmartTemp 教师查阅指南"
    doc.save(OUT)
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.0f} KB）")


if __name__ == "__main__":
    build()
