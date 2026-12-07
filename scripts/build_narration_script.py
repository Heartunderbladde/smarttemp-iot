"""生成《SmartTemp 视频旁白稿》PDF，方便对着视频念。"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables" / "SmartTemp_视频旁白稿.docx"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x55, 0x65, 0x75)
MINT = RGBColor(0x0E, 0x8F, 0x7E)
AMBER = RGBColor(0xA8, 0x6A, 0x00)


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def cell_text(cell, text: str, size: int = 11, bold: bool = False, color=INK) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def main() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.4)
    section.left_margin = Cm(1.7)
    section.right_margin = Cm(1.7)

    style = doc.styles["Normal"]
    style.font.name = "Microsoft YaHei"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    style.font.size = Pt(10)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("SMARTTEMP  /  VIDEO SCRIPT")
    r.font.name = "Consolas"
    r.font.size = Pt(8)
    r.bold = True
    r.font.color.rgb = MINT

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("演示视频旁白稿")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(24)
    r.bold = True
    r.font.color.rgb = INK

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("视频 35.8 秒  ·  旁白约 140 字  ·  正常语速念完约 34–36 秒")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(9.5)
    r.font.color.rgb = MUTED

    rows = [
        ("00:00–00:04", "片头", "SmartTemp，ESP32-S3 加 MQTT 的远程温控系统。"),
        ("00:04–00:09", "顶部仪表盘", "这是实机数据：25 摄氏度，湿度 47%，设备在线。"),
        ("00:09–00:16", "历史曲线", "每 3 秒采集一次，曲线支持 1、6、24 小时。"),
        ("00:16–00:23", "目标温度 22", "现在把目标从 24 调到 22 度，命令已下发。"),
        ("00:23–00:30", "链路 / 事件流", "下方是链路、设备状态和事件流，形成完整闭环。"),
        ("00:30–00:33", "片尾数据", "37 个测试通过，可复现、可交接。"),
        ("00:33–00:36", "片尾", "谢谢观看。"),
    ]

    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    headers = ["时间", "画面", "对着视频念"]
    for i, value in enumerate(headers):
        cell_text(table.rows[0].cells[i], value, 9.5, True, RGBColor(0xFF, 0xFF, 0xFF))
        shade(table.rows[0].cells[i], "1F2937")
    for when, scene, text in rows:
        cells = table.add_row().cells
        cell_text(cells[0], when, 10, True, MINT)
        cell_text(cells[1], scene, 9.5, False, MUTED)
        cell_text(cells[2], text, 12.5, False, INK)
    for row in table.rows:
        row.cells[0].width = Cm(3.1)
        row.cells[1].width = Cm(3.4)
        row.cells[2].width = Cm(10.0)
        row.height = Cm(1.55)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("念稿节奏")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(13)
    r.bold = True
    r.font.color.rgb = AMBER

    for text in [
        "每段之间停半拍，不要连续赶；最后一句落在片尾卡上。",
        "第 4 段说到“22 度”时，画面上的目标温度正好变成 22.0。",
        "念快了不要加速画面，重录一遍更自然。",
        "录完听一遍：声音不能太小，不能有键盘/风扇噪音。",
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Cm(0.5)
        r = p.add_run(text)
        r.font.name = "Microsoft YaHei"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        r.font.size = Pt(9.5)
        r.font.color.rgb = INK

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run("配套文件：SmartTemp_演示视频.mp4（无字幕）、SmartTemp_演示视频_字幕版.mp4、SmartTemp_演示视频.srt")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("SmartTemp 智温云控 · 视频旁白稿 · v1.0.0")
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.core_properties.author = "龙昊翔"
    doc.core_properties.title = "SmartTemp 视频旁白稿"
    doc.save(OUT)
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.0f} KB）")


if __name__ == "__main__":
    main()
