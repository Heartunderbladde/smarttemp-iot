"""生成《SmartTemp 项目报告》DOCX。

用法：
    python scripts/build_report.py
输出：
    deliverables/SmartTemp_项目报告.docx
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables" / "SmartTemp_项目报告.docx"
ASSETS = ROOT / "docs" / "assets"

NAVY = RGBColor(0x0E, 0x19, 0x29)
MINT = RGBColor(0x2E, 0x9E, 0x83)
GRAY = RGBColor(0x5D, 0x6B, 0x7A)
LIGHT = "F3F6F9"
MINT_L = "E5F7F2"

HEADINGS = []  # (paragraph, text) for TOC page numbers


# --------------------------------------------------------------------- helpers
def set_east_asia(run, name: str) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def body_font(run, size=12, bold=False, color=None, name="宋体"):
    set_east_asia(run, name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def p(text, first_indent=True, size=12, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
      space_after=0, line=1.5):
    paragraph = document.add_paragraph()
    paragraph.alignment = align
    paragraph.paragraph_format.line_spacing = line
    paragraph.paragraph_format.space_after = Pt(space_after)
    if first_indent:
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
    run = paragraph.add_run(text)
    body_font(run, size, bold, color)
    return paragraph


def bullet(text, size=11.5):
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.line_spacing = 1.4
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(text)
    body_font(run, size)
    return paragraph


def h1(text, page_break=True):
    paragraph = document.add_heading(text, level=1)
    if page_break:
        paragraph.paragraph_format.page_break_before = True
    HEADINGS.append((paragraph, text))
    return paragraph


def h2(text):
    paragraph = document.add_heading(text, level=2)
    HEADINGS.append((paragraph, text))
    return paragraph


def h3(text):
    paragraph = document.add_heading(text, level=3)
    return paragraph


def shade(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=90, right=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)


def table(headers, rows, widths, font_size=9.5, caption=None):
    if caption:
        add_caption(caption)
    table_obj = document.add_table(rows=1, cols=len(headers))
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_obj.style = "Table Grid"
    table_obj.autofit = False
    header = table_obj.rows[0]
    for index, text in enumerate(headers):
        cell = header.cells[index]
        cell.width = Cm(widths[index])
        shade(cell, "0E1929")
        set_cell_margins(cell)
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(text)
        body_font(run, font_size, True, RGBColor(0xFF, 0xFF, 0xFF), "微软雅黑")
    for row in rows:
        cells = table_obj.add_row().cells
        for index, text in enumerate(row):
            cell = cells[index]
            cell.width = Cm(widths[index])
            set_cell_margins(cell)
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index != 0 else WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.line_spacing = 1.05
            run = paragraph.add_run(str(text))
            body_font(run, font_size, False, NAVY, "微软雅黑")
    # repeat header row
    tr_pr = header._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    return table_obj


def add_caption(text):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(text)
    body_font(run, 10.5, False, GRAY, "宋体")
    return paragraph


def figure(path, width_cm, caption):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
    add_caption(caption)


def code_block(lines):
    for line in lines:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Cm(0.6)
        paragraph.paragraph_format.right_indent = Cm(0.4)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(line if line else " ")
        set_east_asia(run, "Consolas")
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x1F, 0x2D, 0x3D)
        p_pr = paragraph._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "F3F6F9")
        p_pr.append(shd)
    document.add_paragraph().paragraph_format.space_after = Pt(2)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)
    body_font(run, 9, False, GRAY)


def toc_entry(text, page="00", level=0):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.left_indent = Cm(0.4 + level * 0.7)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Cm(15.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    run = paragraph.add_run(text)
    body_font(run, 10 if level == 0 else 9.5, level == 0, NAVY, "微软雅黑")
    run2 = paragraph.add_run("\t" + page)
    body_font(run2, 9.5, level == 0, GRAY, "微软雅黑")
    return paragraph


# --------------------------------------------------------------------- document
document = Document()
document.core_properties.title = "SmartTemp 智温云控项目报告"
document.core_properties.author = "龙昊翔"
document.core_properties.subject = "移动物联网课程项目实战"

section = document.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.4)
section.left_margin = Cm(2.6)
section.right_margin = Cm(2.4)
section.header_distance = Cm(1.2)
section.footer_distance = Cm(1.1)
section.different_first_page_header_footer = True

# Normal style
normal = document.styles["Normal"]
normal.font.name = "宋体"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)

for name, size, before, after in (("Heading 1", 16, 12, 10), ("Heading 2", 14, 10, 6), ("Heading 3", 12, 8, 4)):
    style = document.styles[name]
    style.font.name = "微软雅黑"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = NAVY
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.keep_with_next = True
    style.paragraph_format.first_line_indent = Cm(0)

# Header / footer (not first page)
header = section.header
header.is_linked_to_previous = False
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run("SmartTemp 智温云控  ·  项目报告")
body_font(hr, 8.5, False, GRAY, "微软雅黑")
# header bottom border
p_pr = hp._p.get_or_add_pPr()
p_bdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "4")
bottom.set(qn("w:space"), "4")
bottom.set(qn("w:color"), "DCE6F0")
p_bdr.append(bottom)
p_pr.append(p_bdr)

footer = section.footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = fp.add_run("第 ")
body_font(r1, 9, False, GRAY)
add_page_number(fp)
r2 = fp.add_run(" 页")
body_font(r2, 9, False, GRAY)

# Cover
for _ in range(3):
    document.add_paragraph()
cover_top = document.add_paragraph()
cover_top.alignment = WD_ALIGN_PARAGRAPH.LEFT
ct = cover_top.add_run("移动物联网课程项目实战")
body_font(ct, 12, True, MINT, "微软雅黑")

cover_title = document.add_paragraph()
cover_title.paragraph_format.space_before = Pt(28)
cover_title.paragraph_format.space_after = Pt(6)
ct = cover_title.add_run("SmartTemp 智温云控")
body_font(ct, 30, True, NAVY, "微软雅黑")

cover_sub = document.add_paragraph()
cover_sub.paragraph_format.space_after = Pt(24)
ct = cover_sub.add_run("基于 ESP32-S3 与 MQTT 的远程环境监测与温控系统")
body_font(ct, 15, False, GRAY, "微软雅黑")

line = document.add_paragraph()
line.paragraph_format.space_after = Pt(30)
line_run = line.add_run("—" * 36)
body_font(line_run, 10, False, MINT)

info = document.add_table(rows=6, cols=2)
info.alignment = WD_TABLE_ALIGNMENT.LEFT
info.autofit = False
info_rows = [
    ("项目名称", "SmartTemp 智温云控"),
    ("作    者", "龙昊翔"),
    ("学    号", "23089055"),
    ("完成方式", "最终交付由作者完成"),
    ("项目组", "汤梓俊 · 张文杰 · 奚俊戈"),
    ("指导教师", "孙强"),
]
for index, (label, value) in enumerate(info_rows):
    cells = info.rows[index].cells
    cells[0].width = Cm(3.0)
    cells[1].width = Cm(8.0)
    for cell in cells:
        set_cell_margins(cell, 100, 100, 120, 120)
    lp = cells[0].paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    body_font(lp.add_run(label), 11, True, GRAY, "微软雅黑")
    vp = cells[1].paragraphs[0]
    body_font(vp.add_run(value), 11, False, NAVY, "微软雅黑")

for _ in range(4):
    document.add_paragraph()
date_p = document.add_paragraph()
date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
body_font(date_p.add_run("2026 年 12 月 7 日"), 11, False, GRAY, "微软雅黑")

# Abstract
h1("摘 要", page_break=True)
p(
    "针对宿舍、实验室等小空间温度“看不见、控不了、留不住”的问题，本文设计并实现了一套基于 "
    "ESP32-S3 与 MQTT 的远程环境监测与温控系统。系统由设备端、MQTT 接入、Flask 服务端、SQLite "
    "数据层和 Web 仪表盘组成：设备端通过 DHT11 采集温湿度并经 MQTT 上报；服务端完成数据校验、"
    "时间序列存储、±0.5℃ 滞回控制、趋势估计与 REST/SSE 接口；浏览器端以原生 JavaScript 和 Canvas "
    "实现实时曲线、目标温度设定与事件追踪。"
)
p(
    "针对无硬件、弱网等答辩现场风险，系统内置热力学模拟器与 90 分钟种子数据，可在不连接真实设备的"
    "情况下完整演示“采集—传输—校验—存储—控制—展示”链路；前端在 SSE 连续失败后自动降级为轮询，"
    "并在恢复后切回。测试方面，围绕校验、控制、趋势、数据库和 API 设计 37 个自动化用例，全部通过；"
    "并在第 5 章给出 DHT11 + 公网 MQTT 的实测结果；OLED 与继电器未接。"
)
p(
    "本文的主要工作包括：完成端到端可运行系统；提出并实现带滞回的目标温度控制与可解释的趋势 ETA；"
    "设计 SSE/轮询双通道与无硬件演示模式；建立 Git、看板、接口文档和交接记录组成的工程化交付体系。"
    "结果表明，该系统在单机、低并发课程场景下具有较好的完整性、可演示性与可维护性，可为同类物联网"
    "课程项目提供参考。"
)
kw = document.add_paragraph()
kw.paragraph_format.space_before = Pt(10)
body_font(kw.add_run("关键词："), 11, True, NAVY)
body_font(kw.add_run("物联网；ESP32-S3；MQTT；环境监测；滞回控制；数据可视化"), 11, False, NAVY)

# TOC
h1("目 录", page_break=True)
TOC = [
    ("1  绪论", 0),
    ("1.1  研究背景", 1),
    ("1.2  项目意义", 1),
    ("1.3  相关工作", 1),
    ("1.4  主要工作", 1),
    ("2  需求分析", 0),
    ("2.1  场景与用户", 1),
    ("2.2  功能需求", 1),
    ("2.3  非功能需求", 1),
    ("2.4  范围与验收", 1),
    ("3  系统设计", 0),
    ("3.1  设计原则与总体架构", 1),
    ("3.2  硬件设计", 1),
    ("3.3  软件分层", 1),
    ("3.4  数据库设计", 1),
    ("3.5  接口设计", 1),
    ("3.6  关键算法", 1),
    ("3.7  异常与安全", 1),
    ("4  系统实现", 0),
    ("4.1  开发环境", 1),
    ("4.2  设备端实现", 1),
    ("4.3  服务端实现", 1),
    ("4.4  前端实现", 1),
    ("4.5  演示模式与部署", 1),
    ("5  系统测试", 0),
    ("5.1  测试策略与环境", 1),
    ("5.2  自动化测试结果", 1),
    ("5.3  手工测试与性能", 1),
    ("5.4  缺陷与局限", 1),
    ("6  项目管理与个人交付", 0),
    ("6.1  计划与范围调整", 1),
    ("6.2  Git 与工程化", 1),
    ("6.3  风险与交接", 1),
    ("7  总结与展望", 0),
    ("参考文献", 0),
    ("附录 A  接口清单", 0),
    ("附录 B  数据库 DDL", 0),
    ("附录 C  运行与提交", 0),
]
toc_paragraphs = []
for text, level in TOC:
    toc_paragraphs.append(toc_entry(text, "00", level))

# --------------------------------------------------------------------- chapter 1
h1("1  绪论")
h2("1.1  研究背景")
p(
    "温度是室内环境最基础、最容易被感知却又最容易被忽略的参数。宿舍、实验室、小型温室等空间往往"
    "依赖人工开关空调或风扇：人在时开、人走时忘关，温度不可见、设备不可控、历史数据留不下来。"
    "课程示例给出了 ESP32 + DHT11 + MQTT 的最小链路，但只有一个静态页面，难以支撑“完整系统功能"
    "设计与实现”的考核要求。"
)
p(
    "从工程角度看，一个可交付的物联网项目至少应回答五个问题：数据从哪里来、如何可靠传输、在哪里"
    "存储、如何驱动执行器、出现故障时如何降级。只完成“发布一条温度”并不能回答后四个问题。因此，"
    "本项目在课程示例之上补齐采集、传输、校验、存储、控制、展示、测试与交接八个环节。"
)
h2("1.2  项目意义")
p(
    "本项目的意义不在于再做一个温度显示网页，而在于把“能看”推进到“能控、能查、能复现、能交接”。"
    "对用户而言，远程设定目标温度和查看历史曲线能减少无效人工操作；对开发者而言，分层架构、接口契约、"
    "自动化测试和交接文档让项目不再依赖某一个人的电脑与记忆；对教学而言，系统提供了从传感器到 Web 的"
    "完整、可拆解、可验证的案例。"
)
h2("1.3  相关工作")
p(
    "现有方案大致分为三类：一是以 ESP32 + 云平台为代表的商业物联网套件，功能完整但封闭、依赖云服务；"
    "二是开源家庭自动化平台，扩展性强但部署复杂、学习成本高；三是课程示例，链路清晰但功能单薄。"
    "本项目选择“课程示例 + 自建轻量服务端”的路线：保留 MQTT 与 ESP32 的硬件真实性，用 Flask + SQLite "
    "降低部署门槛，用原生 Web 技术避免构建链和 CDN 依赖，适合课程现场演示与后续教学复用。"
)
h2("1.4  主要工作")
bullet("完成 ESP32-S3 设备端固件：DHT11 采集、SSD1306 显示、继电器控制、WiFi/MQTT 重连与 Last Will。")
bullet("完成 Flask 服务端：应用工厂、输入校验、SQLite 时序存储、±0.5℃ 滞回控制、趋势 ETA、REST/SSE。")
bullet("完成响应式 Web 仪表盘：实时数值、Canvas 历史曲线、目标设定、事件流与 CSV 导出。")
bullet("完成无硬件演示与弱网降级：热力学模拟器、90 分钟种子数据、SSE→轮询自动切换。")
bullet("完成工程化交付：37 个自动化测试、CI、Git 分支与 tag、项目管理资料、接口/数据库/部署文档。")
h2("1.5  论文结构")
p(
    "第 1 章介绍背景与主要工作；第 2 章分析需求与验收标准；第 3 章给出总体架构、硬件/软件/数据库/"
    "接口设计与关键算法；第 4 章说明实现细节；第 5 章报告测试结果；第 6 章说明项目管理与个人交付"
    "调整；第 7 章总结并讨论局限与后续工作。"
)

# --------------------------------------------------------------------- chapter 2
h1("2  需求分析")
h2("2.1  场景与用户")
p(
    "系统面向三类用户：一是宿舍/实验室的普通用户，关注当前温湿度和远程设定是否方便；二是设备维护者，"
    "关注接线、断线重连和故障提示；三是课程教师/助教，关注系统是否完整、能否在无硬件条件下复现。"
    "三者的共同底线是：页面不能“看起来在动”，而数据必须能追溯到采集、存储和控制链路。"
)
h2("2.2  功能需求")
p(
    "根据场景将需求划分为设备、接入、业务、展示和工程五组，优先级采用 P0（必须）、P1（重要）、"
    "P2（增强）表示。核心需求如表 2-1 所示。"
)
table(
    ["编号", "需求", "优先级", "验收方式"],
    [
        ("FR-01", "设备每 5 秒采集温湿度并通过 MQTT 上报", "P0", "串口日志 + Broker 订阅"),
        ("FR-02", "服务端校验、入库并计算控制状态", "P0", "pytest + /api/snapshot"),
        ("FR-03", "远程设定 5–40℃ 目标温度", "P0", "页面 + API 测试"),
        ("FR-04", "实时曲线与 1/6/24h 历史回看", "P0", "页面操作 + 截图"),
        ("FR-05", "设备在线/离线与数据新鲜度", "P0", "停发数据 20 秒"),
        ("FR-06", "±0.5℃ 滞回控制，避免频繁启停", "P1", "边界单元测试"),
        ("FR-07", "30 分钟趋势与 ETA", "P2", "趋势单元测试"),
        ("FR-08", "SSE 断线降级为轮询", "P0", "断网/停服测试"),
        ("FR-09", "无硬件演示模式", "P0", "本机启动 + 录屏"),
        ("FR-10", "事件流与 CSV 导出", "P1", "页面 + 文件检查"),
    ],
    widths=[1.7, 7.3, 1.8, 5.2],
    caption="表 2-1  核心功能需求",
)
h2("2.3  非功能需求")
table(
    ["类别", "要求"],
    [
        ("性能", "首屏 ≤ 2s；SSE 延迟 ≤ 3s；24h 查询 ≤ 500ms（1 万条）"),
        ("可靠性", "传感器失败不崩溃；Broker 断开自动重连；后台线程异常不静默退出"),
        ("安全", "参数化 SQL；输入范围/NaN/时钟校验；CSP；可选控制 Token；密钥不入库"),
        ("可用性", "1440px 桌面与 390px 手机可用；键盘可操作；关键状态有文字说明"),
        ("可维护性", "应用工厂；服务分层；中文注释；模块边界清晰"),
        ("可测试性", "核心纯函数可单测；测试不依赖网络/硬件；37 个用例"),
        ("可演示性", "无硬件可完整演示；断网仍可展示本机页面"),
    ],
    widths=[3.0, 13.0],
    caption="表 2-2  非功能需求",
)
h2("2.4  范围与验收")
p(
    "项目范围包括设备端、服务端、Web、演示与工程资料；不包括原生 App、多租户权限、深度学习训练平台、"
    "高可用集群。验收以“可运行、可复现、可解释”为核心：页面 3 秒内更新、目标温度可下发并留痕、"
    "24 小时曲线覆盖完整窗口、37 个测试通过、无硬件也能演示。真实硬件与公网 MQTT 作为加分项，"
    "未完成部分必须明确标注，不得用模拟数据冒充真实采集。"
)

# --------------------------------------------------------------------- chapter 3
h1("3  系统设计")
h2("3.1  设计原则与总体架构")
p(
    "系统遵循五个原则：单一装配入口（create_app）、依赖可替换（模拟器/MQTT）、纯函数优先（控制/趋势/"
    "校验）、失败可降级（SSE→轮询、MQTT→HTTP/演示）、无构建前端（断网可用）。总体架构如图 3-1 所示，"
    "数据由 ESP32-S3 采集后经 MQTT 进入 Flask，写入 SQLite；浏览器通过 REST 获取快照、通过 SSE 接收"
    "实时更新；目标温度沿反向链路下发到设备。"
)
figure(ASSETS / "report" / "architecture.png", 15.5, "图 3-1  SmartTemp 端到端架构")
h2("3.2  硬件设计")
p(
    "硬件以 ESP32-S3 为核心，DHT11 采集温湿度，SSD1306 与继电器为可选外设。实物只接了 DHT11，"
    "OLED 与继电器未接；DHT11 精度约 ±2℃、"
    "±5%RH，采样间隔不低于 2 秒，本系统默认 3 秒。继电器用于驱动低压风扇/加热片，强电部分必须有人"
    "指导。接线示意如图 3-2，实际引脚以开发板丝印与原理图为准。"
)
figure(ASSETS / "report" / "hardware.png", 14.5, "图 3-2  ESP32-S3 接线示意")
p(
    "设备端同时承担本地控制：温度高于目标 +0.5℃ 时制冷，低于目标 -0.5℃ 时加热，区间内待机；"
    "MQTT 断开时仍按本地目标运行，状态灯快闪，恢复后自动重连。目标温度写入 target.json，掉电不丢。"
)
h2("3.3  软件分层")
p(
    "服务端分为展示、接口、业务、数据和运行时五层。展示层为单页 HTML/CSS/JS；接口层提供 REST、SSE 与"
    "CSV；业务层包含 Snapshot、Control、Trend、Validation；数据层封装 SQLite；运行时负责模拟器、"
    "MQTT 客户端及其生命周期。依赖方向保持单向：api → snapshot → db，控制/趋势/校验为纯函数。"
)
table(
    ["层次", "主要文件", "职责"],
    [
        ("展示层", "templates/index.html、static/*", "布局、图表、交互、SSE/轮询降级"),
        ("接口层", "smarttemp/api.py", "REST、SSE、CSV、鉴权、错误格式"),
        ("业务层", "services/snapshot.py、control.py、trend.py、validation.py", "快照组装、滞回、趋势、校验"),
        ("数据层", "smarttemp/db.py", "4 张表、时间桶聚合、保留策略"),
        ("运行时", "runtime.py、simulator.py、mqtt_worker.py", "模拟器/MQTT 启停、命令下发"),
    ],
    widths=[2.2, 7.4, 6.4],
    caption="表 3-1  软件分层",
)
h2("3.4  数据库设计")
p(
    "数据库采用 SQLite WAL 模式，包含 readings、settings、commands、events 四张表。时间统一存 Unix 秒，"
    "避免时区歧义；readings 按 ts 建索引；页面曲线使用时间桶聚合，保证 1/6/24 小时窗口都覆盖完整区间。"
    "ER 关系如图 3-3 所示。"
)
figure(ASSETS / "report" / "er.png", 15.5, "图 3-3  SQLite 数据模型")
p(
    "readings 保存遥测，settings 保存当前目标温度，commands 记录每次目标变更及是否已通过 MQTT 下发，"
    "events 记录启动、连接、目标变更、异常等可读事件。默认保留 14 天，启动时清理更早数据；"
    "估算 3 秒一条时日增约 2.88 万条，14 天约 40 万条、40–60 MB，单机 SQLite 足够。"
)
h2("3.5  接口设计")
p(
    "外部接口分为 MQTT 与 HTTP 两类。MQTT 主题遵循课程约定：<prefix>/get_temperature 上报遥测，"
    "<prefix>/set_temperature 下发目标，<prefix>/status 上报在线状态并使用 Last Will。服务端与固件"
    "的 prefix 必须一致，默认 sc104/0000。HTTP 侧提供快照、历史、事件、目标、遥测、CSV、健康检查与 SSE。"
)
table(
    ["接口", "方向/方法", "说明"],
    [
        ("<prefix>/get_temperature", "设备→服务端", "温湿度 JSON，QoS1"),
        ("<prefix>/set_temperature", "服务端→设备", "目标温度，QoS1 + retain"),
        ("GET /api/snapshot", "浏览器→服务端", "页面全量快照"),
        ("GET /api/stream", "浏览器→服务端", "SSE，2s 心跳/10s 兜底"),
        ("POST /api/target", "浏览器→服务端", "5–40℃ 校验、命令留痕"),
        ("POST /api/telemetry", "设备→服务端", "HTTP 降级上报"),
        ("GET /api/readings.csv", "浏览器→服务端", "UTF-8 BOM 导出"),
        ("GET /api/health", "运维→服务端", "数据库/运行时健康检查"),
    ],
    widths=[5.0, 3.6, 7.4],
    caption="表 3-2  主要接口",
)
h2("3.6  关键算法")
p(
    "温控采用带滞回的开关控制：delta = temperature - target；delta < -h 时加热，delta > h 时制冷，"
    "否则待机，h = 0.5℃。边界值归入待机，避免温度恰在阈值上时反复启停。代价是稳态误差最多 0.5℃，"
    "但显著减少继电器动作。图 3-4 给出了温度在目标附近波动时的控制状态变化。"
)
figure(ASSETS / "report" / "hysteresis.png", 14.5, "图 3-4  滞回控制示意")
p(
    "趋势估计对最近 30 分钟、最多 24 个点做一元线性回归，斜率 slope 表示每分钟温度变化；只有趋势朝目标"
    "靠近且 ETA 在 0–120 分钟时才展示，置信度由 R² 与样本量共同决定。该方法可解释、无需训练，但只适合"
    "短期线性趋势，不能夸大为深度学习预测。"
)
p(
    "历史曲线采用时间桶聚合：把查询窗口切成最多 180/240/288 个桶，每桶取平均，避免“最近 N 条”导致"
    "24 小时图只显示最后几分钟。代价是峰值被平滑，需要原始峰值时使用 /api/history。"
)
h2("3.7  异常与安全")
table(
    ["故障", "检测与行为"],
    [
        ("传感器失败", "连续读取失败时保留上次值，OLED 显示 error，不重启"),
        ("Broker 断开", "页面显示离线；固件继续本地控制；服务端/固件自动重连"),
        ("SSE 断开", "3 次失败切 5s 轮询，30s 重试 SSE；恢复后停止轮询"),
        ("非法数据", "422/丢弃 + 事件，不污染 readings"),
        ("命令未下发", "published=false，页面明确提示，不假装成功"),
        ("时钟漂移", "ts 晚于服务器 5 分钟或过期 7 天则拒绝"),
    ],
    widths=[4.0, 12.0],
    caption="表 3-3  异常与降级",
)
p(
    "安全方面，所有 SQL 使用参数化查询；前端事件用 textContent 更新，配合 CSP、nosniff、"
    "X-Frame-Options；输入做类型/范围/NaN/长度校验；可选 CONTROL_TOKEN 保护写接口；密钥走 .env 或"
    "固件 config.py，不进入 Git。强电部分在文档中明确要求断电接线与有人指导。"
)

# --------------------------------------------------------------------- chapter 4
h1("4  系统实现")
h2("4.1  开发环境")
p(
    "开发环境为 Windows 11、Python 3.12、Flask 3.1、paho-mqtt 2.2、SQLite 3（WAL）、pytest 9；"
    "浏览器为 Edge 158。项目使用应用工厂组织，本地入口 app.py，生产入口 wsgi.py；依赖分为运行、开发、"
    "文档三组，避免把测试/截图工具装进运行环境。"
)
h2("4.2  设备端实现")
p(
    "固件采用 MicroPython，主循环每 3 秒读取 DHT11，发布 JSON；同时调用 check_msg 接收目标温度。"
    "WiFi/MQTT 断开后每 10 秒重试，状态灯按连接状态闪烁；MQTT 使用 Last Will 在异常断线时发布 offline。"
    "目标温度写入 target.json，重启后恢复。下面给出目标命令处理的核心逻辑。"
)
code_block([
    "def on_message(topic, payload):",
    "    data = json.loads(payload.decode('utf-8'))",
    "    value = float(data.get('target_temperature'))",
    "    if not 5 <= value <= 40:",
    "        raise ValueError('目标温度超出 5~40 范围')",
    "    target_temperature = round(value, 1)",
    "    save_target(target_temperature)",
])
p(
    "继电器控制保持简单：高于目标 +0.5℃ 吸合制冷，低于目标 -0.5℃ 吸合加热，区间内全部断开。"
    "OLED 为可选件，初始化失败不会影响主流程；传感器失败时保留上次值并在屏幕提示。"
)
h2("4.3  服务端实现")
p(
    "服务端用 create_app 完成配置、数据库、蓝图与运行时装配；校验层将外部输入转换成标准化字典；"
    "Store 负责所有 SQL；Snapshot 把当前值、目标、控制、趋势、统计、历史、事件、设备状态组装为页面"
    "可直接消费的结构。下面给出滞回决策的核心实现。"
)
code_block([
    "delta = round(float(temperature) - float(target), 2)",
    "if delta < -hysteresis:",
    "    action = 'heating'",
    "elif delta > hysteresis:",
    "    action = 'cooling'",
    "else:",
    "    action = 'idle'",
])
p(
    "时间桶聚合由 readings_window 完成：bucket = (now - since) / limit，按 CAST((ts - since) / bucket) 分组，"
    "每组取 AVG(temperature)、AVG(humidity)，并按 MAX(ts) 排序。这样 1h/6h/24h 都返回固定量级的点，"
    "SSE 每次推送不会随数据量增长。"
)
h2("4.4  前端实现")
p(
    "前端没有构建步骤，templates/index.html 提供语义化结构，static/css/app.css 定义深色视觉系统，"
    "static/js/app.js 负责数据与交互。页面加载后先请求 /api/snapshot，再建立 EventSource；收到消息后"
    "统一调用 applySnapshot 更新数值、仪表、目标、统计、曲线、事件和系统状态。"
)
p(
    "图表使用 Canvas 手绘：坐标轴、网格、目标虚线、面积渐变、折线与悬浮提示均由脚本绘制，避免依赖"
    "外部图表库。SSE 连续失败 3 次后切换为 5 秒轮询，30 秒后重试 SSE；页面会显示“轮询”而不是假装"
    "“实时”。目标输入通过 state.dirty 保护，避免 SSE 更新覆盖用户尚未提交的修改。"
)
figure(ASSETS / "dashboard-live.png", 15.2, "图 4-1  SmartTemp 仪表盘（DHT11 + MQTT 实机）")
h2("4.5  演示模式与部署")
p(
    "演示模式由 ThermalSimulator 实现：温度同时受环境温度漂移和执行器控制影响，湿度与温度弱相关，"
    "并叠加少量噪声；首次启动生成 90 分钟平滑历史，之后每 3 秒写入一条。所有演示数据 source=demo，"
    "页面显示“演示模式”，PPT 与报告也明确标注，避免被误认为真实采集。"
)
p(
    "本地运行使用 python app.py（关闭 reloader，避免模拟器双线程）；生产可用 waitress/gunicorn，"
    "但必须只启一个 worker，否则每个 worker 都会启动一套模拟器/MQTT 客户端。云平台部署时 SQLite 需"
    "挂载持久磁盘。无硬件时，tools/device_simulator.py 可模拟设备，验证 MQTT 全链路。"
)

# --------------------------------------------------------------------- chapter 5
h1("5  系统测试")
h2("5.1  测试策略与环境")
p(
    "测试分为单元、接口、前端手工和硬件联调四层。单元测试覆盖校验、控制、趋势、数据库与模拟器；"
    "接口测试使用 Flask test_client 覆盖状态码、字段、错误格式、鉴权、CSV 和 SSE 首包；前端手工检查"
    "桌面/手机布局、SSE 降级、目标下发；硬件联调覆盖 DHT11 采集、WiFi/MQTT 连接、在线状态与目标下发。"
    "OLED 和继电器未接，未做执行器验收。自动化测试不依赖网络和硬件，适合 CI 重复执行。"
)
h2("5.2  自动化测试结果")
p(
    "在项目虚拟环境中执行 pytest，37 个用例全部通过。测试分布如图 5-1：API 17 个、数据库 6 个、"
    "控制 5 个、趋势 4 个、校验 4 个、演示模式 1 个。"
)
figure(ASSETS / "report" / "tests.png", 13.5, "图 5-1  自动化测试分布")
table(
    ["测试文件", "用例数", "覆盖重点"],
    [
        ("tests/test_api.py", "17", "首页、健康、快照、遥测、目标、CSV、Token、SSE"),
        ("tests/test_store.py", "6", "读写、目标/命令、事件、时间桶、模拟器响应"),
        ("tests/test_control.py", "5", "制冷/加热/待机、边界、缺数据"),
        ("tests/test_trend.py", "4", "数据不足、升温、降温、平稳"),
        ("tests/test_validation.py", "4", "范围、NaN、时间、设备名、目标"),
        ("tests/test_demo_mode.py", "1", "首次启动种子数据与在线状态"),
    ],
    widths=[5.2, 2.0, 8.8],
    caption="表 5-1  自动化测试覆盖",
)
p(
    "关键边界包括：目标温度 5/40℃ 可接受，4.9/40.1 拒绝；滞回边界 23.5/24.5 归入待机；"
    "非法 JSON、NaN、未来时间、超长设备名均被拒绝；/api/history?limit=abc 返回 422 而不是 500；"
    "CSV 带 UTF-8 BOM，Excel 打开中文不乱码。"
)
figure(ASSETS / "hardware-dht11-bright.jpg", 11.5, "图 5-2  DHT11 实物接线（2026-12-07 实拍）")
h2("5.3  手工测试与性能")
p(
    "前端在 1440×1100 与 390×844 两种视口下检查：无横向滚动，卡片单列/双列切换正常，目标温度可改，"
    "事件流出现“目标温度已更新”，SSE 断线后显示轮询/重连。演示模式从空数据库启动时先生成 90 分钟"
    "历史，再每 3 秒更新；页面首屏与交互无 console error。"
)
p(
    "性能估算：3 秒采样日增约 2.88 万条，14 天约 40 万条；24 小时查询经时间桶后最多 288 点，"
    "单机 SQLite 明显低于 500ms 目标。SSE 每 2 秒检查一次变化，10 秒兜底快照，单机 5–10 个浏览器"
    "连接可满足课程演示。"
)
p(
    "2026-12-07 16:34–16:44 进行 10 分钟实机观察：ESP32-S3 通过 DHT11 采集，WiFi 连接 56404，"
    "经 broker.emqx.io 上报；服务端 source=mqtt、设备在线，温度约 24–26℃，湿度约 48–52%，"
    "未出现断线或重启。DHT11 未用标准温度计做点校准，OLED 与继电器未接，本文不把这两项写成已验收。"
)
h2("5.4  缺陷与局限")
p(
    "开发中修复的典型问题包括：24 小时曲线只显示最近 N 条（改为时间桶聚合）；SSE 在设备离线时"
    "状态不刷新（增加 10 秒兜底）；limit 非整数导致 500（增加统一校验）；滞回边界值误触发加热"
    "（边界归入待机）；演示模式重启后状态跳变（10 分钟内承接最后读数）。"
)
p(
    "局限主要有五：DHT11 未做标准温度计校准；OLED 与继电器未接，执行器链路未验收；"
    "10 分钟稳定性不等于 24 小时长稳；SQLite 单机不适合多实例；趋势仅做短期线性估计。"
    "这些限制在报告中明确说明，并在后续工作中给出改进方向。"
)

# --------------------------------------------------------------------- chapter 6
h1("6  项目管理与个人交付")
h2("6.1  计划与范围调整")
p(
    "本项目课程分组为龙昊翔（23089055）、汤梓俊（23089054）、张文杰（23089053）、奚俊戈（23089052）。"
    "项目按看板、RACI、里程碑和风险登记推进；最终代码、文档、PPT 和视频由龙昊翔完成。"
    "为保证在截止时间前交付，进行了三项范围调整：第一，保留完整的软件链路"
    "与演示模式，把 OLED/继电器等执行器验收列为可选加分项；"
    "第二，把多人并行的任务改为按依赖顺序串行执行，优先保证“可运行、可演示、可提交”；"
    "第三，把交接文档从“团队交接”改为“任何人可复现”，以降低单点风险。"
)
p(
    "调整后，39 项任务按“基础工程—后端—前端—固件—测试—文档—PPT/视频—发布”推进。任务状态、"
    "优先级、验收标准和证据均记录在 BACKLOG.csv、PROJECT_BOARD.md 与 Excel 跟踪表中；"
    "截至提交前，29 项完成；2 项因未接 OLED/继电器阻塞；其余为复核、彩排与提交项。"
)
h2("6.2  Git 与工程化")
p(
    "代码使用 Git 管理，采用 main/develop/feature/* 分支模型；提交按“工具链—后端—前端—固件—测试—"
    "文档—管理—PPT—CI—修复”分阶段进行，信息使用 Conventional Commits。发布前运行 check.bat"
    "（编译 + 37 测试 + 空白检查），打 tag v1.0.0，并用 package_release.ps1 生成源码 zip、完整历史"
    "bundle 与 SHA256 校验和。这样即使只拿到 zip，也能按 README 复现；拿到 bundle 还能恢复完整历史。"
)
h2("6.3  风险与交接")
p(
    "主要风险包括硬件/传感器不可用、公网 Broker 不稳定、时间不足、单点开发、提交格式不符。对应降级方案为："
    "无传感器→演示模式 + 录屏 + 接线示意；Broker 不稳→本机 Mosquitto 或纯演示；时间不足→砍增强功能，"
    "保代码/设计/PPT/提交；单点→文档、测试、脚本、Git 历史降低接手成本；提交→提前试传、zip + bundle、"
    "22:30 前完成。"
)
p(
    "虽然最终由个人完成，仍保留 HANDOFF.md、逐角色交接手册、交接记录模板和发布清单：任何人按文档"
    "10 分钟可跑通演示，30 分钟能定位模块，2 小时能完成一次小改动。项目管理不是为了看起来正规，"
    "而是为了让最后一天不靠运气。"
)
h2("6.4  复盘")
p(
    "做得较好的三点：一是尽早建立可运行基线与自动化测试，后续修改有回归保护；二是把“无硬件演示”"
    "作为一等模式，降低现场风险；三是把接口、数据库、部署和交接写成可执行文档，而不是口头说明。"
    "不足在于：硬件联调启动偏晚，团队变动后范围裁剪不够早，PPT/报告在最后阶段集中完成，时间压力较大。"
    "如果重来，会在第一周就完成最小硬件闭环，并更早冻结演示脚本。"
)

# --------------------------------------------------------------------- chapter 7
h1("7  总结与展望")
h2("7.1  工作总结")
p(
    "本文完成了一套基于 ESP32-S3 与 MQTT 的远程环境监测与温控系统，覆盖设备采集、消息传输、服务端"
    "校验与存储、滞回控制、趋势估计、Web 实时展示、无硬件演示和工程化交付。系统在单机、低并发课程"
    "场景下可运行、可复现、可解释；37 个自动化测试全部通过，页面在桌面与手机视口下均可用。"
)
h2("7.2  主要特色")
bullet("带 ±0.5℃ 滞回的目标温度控制，减少临界点频繁启停，并有边界测试。")
bullet("可解释的短期趋势 ETA：线性回归 + R² 置信度，不夸大为深度学习。")
bullet("SSE→轮询自动降级与 10 秒兜底快照，弱网/断网仍可用。")
bullet("内置热力学模拟器与 90 分钟种子数据，无硬件也能完整演示。")
bullet("最终交付由龙昊翔完成；课程分组名单保留，Git、测试、交接与发布体系降低单点风险。")
h2("7.3  不足与展望")
p(
    "不足：DHT11 未做标准温度计校准；OLED/继电器未接；仅完成 10 分钟稳定性；SQLite 单机不适合多实例；"
    "趋势仅线性；无用户权限体系。后续工作优先级为：第一，完成 24 小时稳定性与 DHT11 校准；"
    "第二，增加多设备、告警与权限；第三，迁移 PostgreSQL 并支持多实例；第四，积累数据后对比 ARIMA/"
    "Prophet 等短期预测方法；第五，补 OTA 与看门狗，提升长期运行能力。"
)
p(
    "总体而言，本项目从课程示例出发，完成了一个可运行、可演示、可交接的物联网系统。它证明了："
    "在资源有限、团队变动的条件下，只要守住“真实链路、可验证证据、可复现文档”三条底线，仍然可以"
    "交付一个完整而有说服力的课程项目。"
)

# --------------------------------------------------------------------- references
h1("参考文献")
refs = [
    "[1] Espressif Systems. ESP32-S3 Technical Reference Manual[Z]. 2023.",
    "[2] MicroPython. MicroPython Documentation[EB/OL]. https://docs.micropython.org/, 2024.",
    "[3] OASIS. MQTT Version 3.1.1: OASIS Standard[S]. 2014.",
    "[4] Pallets Projects. Flask Documentation[EB/OL]. https://flask.palletsprojects.com/, 2024.",
    "[5] SQLite. Write-Ahead Logging[EB/OL]. https://www.sqlite.org/wal.html, 2024.",
    "[6] 孙强. 移动物联网：项目实战完整方案[Z]. 上海对外经贸大学课程讲义, 2026.",
    "[7] Aosong Electronics. DHT11 Humidity & Temperature Sensor Datasheet[Z]. 2018.",
    "[8] Fielding R T. Architectural Styles and the Design of Network-based Software Architectures[D]. University of California, Irvine, 2000.",
    "[9] Kleppmann M. Designing Data-Intensive Applications[M]. O'Reilly Media, 2017.",
    "[10] 周志华. 机器学习[M]. 北京: 清华大学出版社, 2016.",
]
for ref in refs:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.line_spacing = 1.35
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.left_indent = Cm(0.8)
    paragraph.paragraph_format.first_line_indent = Cm(-0.8)
    body_font(paragraph.add_run(ref), 10.5, False, NAVY, "宋体")

# --------------------------------------------------------------------- appendix
h1("附录 A  接口清单")
table(
    ["方法", "路径", "说明"],
    [
        ("GET", "/api/health", "健康检查"),
        ("GET", "/api/snapshot?hours=1", "页面快照"),
        ("GET", "/api/history?hours=6", "历史原始点"),
        ("GET", "/api/stream?hours=1", "SSE 推送"),
        ("GET", "/api/events?limit=20", "事件列表"),
        ("POST", "/api/target", "设定目标温度"),
        ("POST", "/api/telemetry", "HTTP 遥测"),
        ("GET", "/api/readings.csv?hours=24", "CSV 导出"),
    ],
    widths=[2.0, 7.2, 6.8],
    caption="表 A-1  REST 接口",
)
h1("附录 B  数据库 DDL")
code_block([
    "CREATE TABLE readings (",
    "  id INTEGER PRIMARY KEY AUTOINCREMENT,",
    "  ts REAL NOT NULL, temperature REAL NOT NULL,",
    "  humidity REAL NOT NULL, device_id TEXT NOT NULL,",
    "  source TEXT NOT NULL, seq INTEGER, created_at REAL NOT NULL);",
    "CREATE INDEX idx_readings_ts ON readings(ts);",
    "",
    "CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL,",
    "  updated_at REAL NOT NULL);",
    "CREATE TABLE commands (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL,",
    "  target_temperature REAL NOT NULL, source TEXT NOT NULL,",
    "  request_id TEXT, published INTEGER NOT NULL DEFAULT 0);",
    "CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL,",
    "  level TEXT NOT NULL, code TEXT NOT NULL, message TEXT NOT NULL, detail TEXT);",
])

h1("附录 C  运行与提交")
code_block([
    "# 1. 安装依赖并生成 .env",
    ".\\setup.bat",
    "# 2. 启动演示模式（无需硬件）",
    ".\\run-demo.bat",
    "# 3. 运行测试",
    ".\\test.bat",
    "# 4. 生成提交包（zip + bundle + SHA256）",
    ".\\package.bat -Version v1.0.0",
])
p(
    "演示地址：http://127.0.0.1:5000；Git 仓库：smarttemp-iot；基线 tag：v0.2.0；"
    "最终提交 tag：v1.0.0。演示视频、PPT、报告均位于 deliverables/ 目录。"
)

# --------------------------------------------------------------------- save
OUT.parent.mkdir(parents=True, exist_ok=True)
document.save(OUT)
print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.0f} KB）")
print(f"TOC 条目 {len(toc_paragraphs)} 个，标题 {len(HEADINGS)} 个")
