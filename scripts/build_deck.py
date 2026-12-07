"""生成《SmartTemp 汇报PPT_初稿.pptx》。

素材来自 docs/assets/dashboard*.png；架构图用 PPT 原生形状重绘，方便后续修改。
运行：
    python scripts/build_deck.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables" / "SmartTemp_汇报PPT_v1.0.pptx"
ASSETS = ROOT / ".tmp" / "ppt-assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# 16:9, 13.333 x 7.5 in
W, H = 13.333, 7.5
NAVY = RGBColor(0x07, 0x0D, 0x18)
PANEL = RGBColor(0x0E, 0x19, 0x29)
PANEL_2 = RGBColor(0x12, 0x21, 0x36)
LINE = RGBColor(0x24, 0x38, 0x52)
MINT = RGBColor(0x4D, 0xE2, 0xC5)
MINT_DIM = RGBColor(0x1F, 0x62, 0x5A)
BLUE = RGBColor(0x5B, 0xA8, 0xFF)
AMBER = RGBColor(0xFF, 0xC4, 0x6B)
RED = RGBColor(0xFF, 0x7D, 0x8D)
TEXT = RGBColor(0xED, 0xF4, 0xFF)
MUTED = RGBColor(0x8F, 0xA4, 0xBF)
FAINT = RGBColor(0x5D, 0x74, 0x8F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "微软雅黑"

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def slide() -> object:
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY
    # 顶部细线与左下装饰
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(W), Inches(0.035))
    bar.fill.solid()
    bar.fill.fore_color.rgb = MINT_DIM
    bar.line.fill.background()
    return s


def panel(s, x, y, w, h, fill=PANEL, line=LINE, radius=True):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(0.8)
    return shape


def text(
    s,
    content,
    x,
    y,
    w,
    h,
    size=14,
    color=TEXT,
    bold=False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font=FONT,
    spacing=1.12,
    margins=(0.02, 0.02, 0.02, 0.02),
):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    lines = str(content).split("\n")
    for index, line in enumerate(lines):
        paragraph = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        paragraph.text = line
        paragraph.alignment = align
        paragraph.line_spacing = spacing
        paragraph.space_after = Pt(2)
        for run in paragraph.runs:
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
    return box


def header(s, eyebrow, title, subtitle=""):
    text(s, eyebrow.upper(), 0.6, 0.34, 9.5, 0.25, 9, MINT, True)
    text(s, title, 0.6, 0.58, 12.1, 0.65, 28, TEXT, True, spacing=1.0)
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.34), Inches(1.1), Inches(0.035))
    line.fill.solid()
    line.fill.fore_color.rgb = MINT
    line.line.fill.background()
    if subtitle:
        text(s, subtitle, 0.6, 1.45, 12.0, 0.3, 11, MUTED)


def footer(s, index):
    text(s, "SmartTemp · 智温云控", 0.6, 7.12, 5.0, 0.2, 8, FAINT)
    text(s, f"{index:02d} / 12", 11.8, 7.12, 0.9, 0.2, 8, FAINT, align=PP_ALIGN.RIGHT)


def bullet(s, items, x, y, w, h, size=12.5, color=TEXT, gap=5):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.text = item
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = color


def pill(s, content, x, y, w, color=MINT, fill=MINT_DIM):
    shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.3))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = color
    shape.line.width = Pt(0.7)
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = content
    r.font.name = FONT
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = color


def arrow(s, x, y, w=0.3, h=0.22, color=FAINT):
    shape = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def crop_asset(src, dst, ratio):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    current = w / h
    if current > ratio:
        new_w = int(h * ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / ratio)
        im = im.crop((0, 0, w, new_h))
    im.save(dst, quality=92)
    return dst


def add_image(s, path, x, y, w=None, h=None):
    kwargs = {"left": Inches(x), "top": Inches(y)}
    if w is not None:
        kwargs["width"] = Inches(w)
    if h is not None:
        kwargs["height"] = Inches(h)
    return s.shapes.add_picture(str(path), **kwargs)


def notes(s, content):
    s.notes_slide.notes_text_frame.text = content


# ------------------------------------------------------------------ 1 cover
s = slide()
cover = crop_asset(ROOT / "docs/assets/dashboard-live.png", ASSETS / "cover.png", 1.0)
add_image(s, cover, 7.55, 0.45, w=5.35, h=5.35)
frame = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.55), Inches(0.45), Inches(5.35), Inches(5.35))
frame.fill.background(); frame.line.color.rgb = LINE; frame.line.width = Pt(1)
text(s, "LIVE DASHBOARD  /  实机仪表盘", 7.75, 5.95, 5.0, 0.25, 8.5, FAINT)
text(s, "SMARTTEMP  /  COURSE PROJECT · REVIEW EDITION", 0.7, 0.7, 6.3, 0.3, 9, MINT, True)
text(s, "SmartTemp", 0.7, 1.35, 6.5, 0.9, 44, TEXT, True)
text(s, "智温云控", 0.7, 2.2, 6.5, 0.7, 30, MINT, True)
text(s, "基于 ESP32-S3 与 MQTT 的\n远程环境监测与温控系统", 0.7, 3.05, 6.3, 0.95, 19, TEXT, False, spacing=1.1)
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(4.18), Inches(1.4), Inches(0.04))
line.fill.solid(); line.fill.fore_color.rgb = MINT; line.line.fill.background()
text(s, "不只看温度，而是把采集、控制、存储、展示\n连成一条可验证、可交接的闭环。", 0.7, 4.4, 6.3, 0.9, 12.5, MUTED, spacing=1.25)
text(s, "作者：龙昊翔    学号：23089055    课程项目提交版    2026.12.07", 0.7, 6.5, 6.3, 0.25, 10, FAINT)
text(s, "教师查阅版 · 建议顺序：02 问题 → 03 架构 → 05 实物 → 08 界面 → 09 测试 → 11 交付", 0.7, 1.1, 6.3, 0.22, 7.5, MINT)
text(s, "项目组：汤梓俊 23089054 · 张文杰 23089053 · 奚俊戈 23089052", 0.7, 6.8, 6.5, 0.22, 8, FAINT)
text(s, "01 / 12", 11.8, 7.12, 0.9, 0.2, 8, FAINT, align=PP_ALIGN.RIGHT)
notes(s, "开场：我们做的是 SmartTemp，一个基于 ESP32-S3 和 MQTT 的远程环境监测与温控系统。它不是只显示温度，而是把采集、控制、存储、展示和交接连成闭环。")

# ------------------------------------------------------------------ 2 pain
s = slide()
header(s, "01 / 背景与问题", "温度看得见，为什么还是管不好？", "从课程示例的单页看板，走到一个能控制、能回看、能交付的系统。")
cards = [
    ("01", "看不见趋势", "只有一个当前值，没有历史曲线，\n不知道温度是在上升还是已经稳定。", "课程示例：单页 + 模拟数据"),
    ("02", "控不了设备", "只能看，不能设定目标温度；\n继电器/风扇始终是手动状态。", "缺少「页面 → 设备」的下行链路"),
    ("03", "留不住数据", "刷新即丢，无法复盘；\n换人接手时没有接口文档和测试。", "数据、代码、材料散落在个人电脑"),
]
for idx, (num, title, desc, foot) in enumerate(cards):
    x = 0.6 + idx * 4.05
    panel(s, x, 1.9, 3.8, 3.35)
    text(s, num, x + 0.25, 2.08, 0.7, 0.3, 12, MINT, True)
    text(s, title, x + 0.25, 2.45, 3.3, 0.4, 17, TEXT, True)
    text(s, desc, x + 0.25, 2.98, 3.3, 1.1, 11.5, MUTED, spacing=1.3)
    text(s, foot, x + 0.25, 4.55, 3.3, 0.4, 9, FAINT)
panel(s, 0.6, 5.55, 12.1, 1.05, PANEL_2)
text(s, "课程基线", 0.9, 5.75, 1.5, 0.3, 10, AMBER, True)
text(s, "能看一条温湿度", 0.9, 6.02, 1.8, 0.3, 11, MUTED)
text(s, "→", 2.85, 5.78, 0.5, 0.4, 22, MINT, True)
text(s, "SmartTemp", 3.35, 5.75, 1.6, 0.3, 10, MINT, True)
text(s, "采集 · 控制 · 存储 · 展示 · 测试 · 交接", 3.35, 6.02, 5.8, 0.3, 11, TEXT)
text(s, "让「演示」变成「可复现」", 9.65, 5.86, 2.8, 0.3, 10, MUTED, align=PP_ALIGN.RIGHT)
footer(s, 2)
notes(s, "痛点只讲三个：看不见、控不了、留不住。最后落到课程示例和本项目的差别：从单页 Demo 变成可复现的闭环。")

# ------------------------------------------------------------------ 3 goals
s = slide()
header(s, "02 / 目标与范围", "把「看温度」做成一条可验证的闭环", "目标不是堆功能，而是每个承诺都有验收方式。")
goals = [
    ("实时可见", "3 秒内页面更新，SSE 推送 + 轮询降级"),
    ("远程可控", "5–40℃ 目标，滞回控制，命令留痕"),
    ("历史可查", "1/6/24h 曲线，时间桶降采样，CSV 导出"),
    ("断网可降级", "模拟器兜底，传感器/ Broker 故障有提示"),
]
for idx, (title, desc) in enumerate(goals):
    col, row = idx % 2, idx // 2
    x, y = 0.6 + col * 3.4, 1.9 + row * 1.62
    panel(s, x, y, 3.2, 1.42)
    text(s, title, x + 0.22, y + 0.18, 2.8, 0.35, 14, MINT, True)
    text(s, desc, x + 0.22, y + 0.6, 2.8, 0.65, 10.5, MUTED, spacing=1.25)
panel(s, 7.65, 1.9, 5.05, 3.9, PANEL_2)
text(s, "IN SCOPE", 7.95, 2.1, 2.0, 0.3, 9, MINT, True)
bullet(s, [
    "设备端：DHT11 / OLED / 继电器 / MQTT",
    "服务端：校验、SQLite、滞回、趋势、REST/SSE",
    "Web：实时曲线、目标设定、事件流、CSV",
    "工程：37 测试、CI、演示脚本、交接文档",
], 7.95, 2.45, 4.4, 1.5, 10.5)
text(s, "OUT OF SCOPE", 7.95, 4.05, 2.4, 0.3, 9, AMBER, True)
text(s, "原生 App · 多租户 · 深度学习平台 · 高可用集群", 7.95, 4.35, 4.4, 0.5, 10.5, MUTED)
metrics = [("≤3s", "页面更新"), ("5–40℃", "目标范围"), ("37", "自动化测试"), ("0", "硬件也能演示")]
for idx, (value, label) in enumerate(metrics):
    x = 0.6 + idx * 3.04
    panel(s, x, 6.05, 2.85, 0.78, PANEL_2)
    text(s, value, x + 0.18, 6.13, 1.1, 0.4, 18, MINT, True)
    text(s, label, x + 1.3, 6.2, 1.45, 0.3, 9, MUTED)
footer(s, 3)
notes(s, "目标四句话：实时可见、远程可控、历史可查、断网可降级。范围也明确：不做 App、不做多租户、不做深度学习平台。")

# ------------------------------------------------------------------ 4 architecture
s = slide()
header(s, "03 / 总体方案", "一条链路，三种运行模式", "同一套 API，模拟器与真实设备可以切换。")
nodes = [
    ("DHT11", "温湿度采集", BLUE),
    ("ESP32-S3", "MicroPython 固件", BLUE),
    ("MQTT", "发布 / 订阅 / LWT", AMBER),
    ("Flask", "校验 / 控制 / 存储", MINT),
    ("Web", "SSE + Canvas", MINT),
]
for idx, (title, sub, color) in enumerate(nodes):
    x = 0.55 + idx * 2.5
    panel(s, x, 2.5, 2.0, 1.35, PANEL_2)
    text(s, title, x + 0.15, 2.68, 1.7, 0.35, 15, color, True, align=PP_ALIGN.CENTER)
    text(s, sub, x + 0.15, 3.08, 1.7, 0.35, 9.5, MUTED, align=PP_ALIGN.CENTER)
    if idx < 4:
        arrow(s, x + 2.05, 3.05, 0.32, 0.24, color)
# storage + control loop
panel(s, 5.7, 4.35, 3.6, 0.85, PANEL_2, LINE)
text(s, "SQLite", 5.9, 4.5, 1.0, 0.25, 10, MINT, True)
text(s, "readings / commands / events", 6.9, 4.5, 2.2, 0.25, 9, MUTED)
text(s, "控制回路：Web → Flask → MQTT → ESP32（set_temperature）", 3.0, 5.55, 7.3, 0.3, 10.5, MUTED)
text(s, "遥测：ESP32 → MQTT → Flask → SQLite → SSE → Web", 3.0, 5.2, 7.3, 0.3, 10.5, MUTED)
for idx, (label, color) in enumerate([("DEMO 模拟器", AMBER), ("MQTT 真机", MINT), ("HTTP 降级", BLUE)]):
    pill(s, label, 9.9, 5.15 + idx * 0.42, 1.85, color, PANEL_2)
text(s, "设计原则：单一装配入口 · 纯函数优先 · 失败可降级 · 无构建前端", 0.6, 6.5, 12.0, 0.3, 9.5, FAINT)
footer(s, 4)
notes(s, "这张图只讲一条链路：DHT11 到 ESP32，MQTT 到 Flask，SQLite 落库，SSE 到浏览器；反向是目标下发。三种模式共用一套 API，演示模式不是另一个系统。")

# ------------------------------------------------------------------ 5 hardware
s = slide()
header(s, "04 / 硬件设计", "边缘端：采集、显示、执行", "ESP32-S3 + DHT11 已实测；OLED 与继电器未接。")
# schematic
panel(s, 0.6, 1.85, 6.5, 4.45, PANEL_2)
esp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.75), Inches(3.1), Inches(2.2), Inches(1.35))
esp.fill.solid(); esp.fill.fore_color.rgb = PANEL; esp.line.color.rgb = MINT; esp.line.width = Pt(1.2)
text(s, "ESP32-S3", 2.95, 3.28, 1.8, 0.35, 14, MINT, True, align=PP_ALIGN.CENTER)
text(s, "MicroPython", 2.95, 3.68, 1.8, 0.25, 9, MUTED, align=PP_ALIGN.CENTER)
for label, x, y in [("DHT11\nGPIO4", 1.05, 2.3), ("SSD1306\nI2C 8/9", 1.05, 4.55), ("继电器\nGPIO5/6", 5.45, 3.35)]:
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(1.3), Inches(0.85))
    box.fill.solid(); box.fill.fore_color.rgb = PANEL; box.line.color.rgb = BLUE; box.line.width = Pt(0.9)
    text(s, label, x + 0.08, y + 0.16, 1.15, 0.55, 9, TEXT, align=PP_ALIGN.CENTER)
# connectors
for x1, y1, x2, y2 in [(2.4, 2.72, 2.8, 3.2), (2.4, 5.0, 2.8, 4.05), (4.95, 3.75, 5.4, 3.75)]:
    conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = FAINT
    conn.line.width = Pt(1)
# 实拍图覆盖示意图，保留右侧接线表
img = add_image(s, ROOT / "docs/assets/hardware-dht11-bright.jpg", 0.6, 1.85, 6.5, 4.45)
img.line.color.rgb = MINT
img.line.width = Pt(1)
text(s, "实拍：DHT11 模块 VCC→3V3，DATA→GPIO4，GND→GND", 0.7, 6.34, 6.4, 0.22, 7.8, FAINT)
# wiring table
panel(s, 7.35, 1.85, 5.35, 3.0, PANEL_2)
rows = [
    ("DHT11 DATA", "GPIO4", "已接，3s 采样"),
    ("DHT11 VCC/GND", "3V3 / GND", "模块自带上拉"),
    ("OLED SDA/SCL", "GPIO8/9", "未接（可选）"),
    ("继电器", "GPIO5/6", "未接（可选）"),
]
for idx, (a, b, c) in enumerate(rows):
    y = 2.1 + idx * 0.58
    text(s, a, 7.6, y, 1.55, 0.25, 9.5, MUTED)
    text(s, b, 9.2, y, 0.95, 0.25, 9.5, MINT, True)
    text(s, c, 10.15, y, 2.3, 0.25, 8.2, FAINT)
panel(s, 7.35, 5.05, 5.35, 1.25, PANEL_2, AMBER)
text(s, "安全说明", 7.6, 5.2, 1.2, 0.25, 10, AMBER, True)
text(s, "实物只接了 DHT11；OLED/继电器未接，不声称已验收。\n接线前断电；强电部分不做，避免安全风险。", 7.6, 5.5, 4.8, 0.65, 9, MUTED, spacing=1.25)
footer(s, 5)
notes(s, "硬件这页讲三件事：怎么接、采什么、怎么安全。左侧是实拍，不是示意图；DHT11 已实测 24–26℃/48–52%，OLED 和继电器没有接，报告中明确说明。")

# ------------------------------------------------------------------ 6 software
s = slide()
header(s, "05 / 软件设计", "分层、契约、可替换", "前端只消费 API，模拟器和真实设备实现同一套协议。")
layers = [
    ("展示层", "HTML / CSS / Canvas · SSE + 轮询降级", MINT),
    ("接口层", "REST + SSE + CSV · 统一错误格式", BLUE),
    ("业务层", "Snapshot / Control / Trend / Validation", TEXT),
    ("数据层", "SQLite WAL · Store · 时间桶聚合", AMBER),
    ("运行时", "ThermalSimulator / MqttWorker / Runtime", MUTED),
]
for idx, (name, desc, color) in enumerate(layers):
    y = 1.9 + idx * 0.82
    panel(s, 0.6, y, 6.2, 0.66, PANEL_2)
    text(s, name, 0.82, y + 0.13, 1.15, 0.3, 11, color, True)
    text(s, desc, 2.0, y + 0.13, 4.55, 0.3, 9.5, MUTED)
text(s, "依赖方向：api → snapshot → db；control / trend / validation 是纯函数", 0.6, 6.15, 6.2, 0.35, 8.8, FAINT)
# interface cards
cards = [
    ("MQTT", "<prefix>/get_temperature\n<prefix>/set_temperature\n<prefix>/status", AMBER),
    ("REST", "GET  /api/snapshot\nPOST /api/target\nGET  /api/health", BLUE),
    ("SSE", "GET /api/stream\n2s 心跳 / 10s 兜底快照\n3 次失败 → 轮询", MINT),
]
for idx, (title, body, color) in enumerate(cards):
    x = 7.25
    y = 1.9 + idx * 1.55
    panel(s, x, y, 5.4, 1.35, PANEL_2)
    text(s, title, x + 0.22, y + 0.16, 0.9, 0.3, 11, color, True)
    text(s, body, x + 1.15, y + 0.15, 4.0, 1.0, 8.8, MUTED, font="Consolas", spacing=1.25)
text(s, "接口契约在 docs/03，前后端可以并行开发；字段变更必须同步测试与文档。", 7.25, 6.5, 5.4, 0.3, 8.5, FAINT)
footer(s, 6)
notes(s, "软件分五层：展示、接口、业务、数据、运行时。关键不是分层本身，而是依赖方向清楚、模拟器和真机可替换。接口卡只放最常用的三个。")

# ------------------------------------------------------------------ 7 key tech
s = slide()
header(s, "06 / 关键技术", "可解释的控制与降级", "三个实现点：滞回、趋势 ETA、SSE 降级。")
# hysteresis
panel(s, 0.6, 1.9, 3.85, 4.25, PANEL_2)
text(s, "01  滞回控制", 0.82, 2.08, 2.8, 0.3, 13, MINT, True)
text(s, "±0.5℃ 死区，避免临界点\n反复启停继电器。", 0.82, 2.5, 3.3, 0.75, 11, MUTED, spacing=1.25)
for idx, (cond, action, color) in enumerate([
    ("temp > target + 0.5", "制冷", BLUE),
    ("|temp-target| ≤ 0.5", "待机", MINT),
    ("temp < target - 0.5", "加热", AMBER),
]):
    y = 3.45 + idx * 0.66
    text(s, cond, 0.82, y, 2.1, 0.25, 8.8, MUTED, font="Consolas")
    text(s, action, 3.05, y - 0.02, 0.8, 0.3, 10, color, True)
text(s, "代价：稳态误差 ≤0.5℃，但保护执行器。", 0.82, 5.55, 3.3, 0.35, 8.6, FAINT)
# trend
panel(s, 4.72, 1.9, 3.85, 4.25, PANEL_2)
text(s, "02  趋势 ETA", 4.94, 2.08, 2.8, 0.3, 13, MINT, True)
text(s, "对最近 30 分钟做一元线性回归，\n只在朝目标靠近时给 ETA。", 4.94, 2.5, 3.3, 0.75, 11, MUTED, spacing=1.25)
text(s, "slope = Σ((x-x̄)(y-ȳ)) / Σ((x-x̄)²)", 4.94, 3.55, 3.3, 0.3, 8.8, BLUE, font="Consolas")
text(s, "置信度 = R² × min(1, n/12)", 4.94, 3.95, 3.3, 0.3, 8.8, BLUE, font="Consolas")
text(s, "局限：短期线性，不冒充深度学习；\n剧烈波动时 ETA 可能不可靠。", 4.94, 4.65, 3.3, 0.75, 9, FAINT, spacing=1.25)
text(s, "可解释 · 无需训练 · 可逐行核验", 4.94, 5.55, 3.3, 0.35, 8.6, MINT)
# SSE
panel(s, 8.84, 1.9, 3.85, 4.25, PANEL_2)
text(s, "03  SSE 降级", 9.06, 2.08, 2.8, 0.3, 13, MINT, True)
text(s, "主路径是 SSE；失败后自动\n切轮询，恢复后再切回。", 9.06, 2.5, 3.3, 0.75, 11, MUTED, spacing=1.25)
steps = [("SSE", "实时推送", MINT), ("×3 失败", "关闭连接", AMBER), ("轮询 5s", "保证可用", BLUE), ("30s 重试", "自动恢复", MUTED)]
for idx, (title, sub, color) in enumerate(steps):
    y = 3.45 + idx * 0.55
    pill(s, title, 9.2, y, 0.95, color, PANEL)
    text(s, sub, 10.3, y + 0.02, 1.9, 0.3, 9, MUTED)
    if idx < 3:
        text(s, "↓", 9.57, y + 0.3, 0.3, 0.2, 10, FAINT)
footer(s, 7)
notes(s, "这页是创新点：滞回解决抖动，趋势 ETA 从看数变成判断，SSE 失败自动降级。强调可解释，不把线性回归说成 AI。")

# ------------------------------------------------------------------ 8 demo
s = slide()
header(s, "07 / 功能演示", "页面上的每一次变化，都能在链路里找到原因", "实机 MQTT 截图；DHT11 实时数据，source=mqtt。")
desktop = crop_asset(ROOT / "docs/assets/dashboard-live.png", ASSETS / "demo-desktop.png", 1.44)
mobile = crop_asset(ROOT / "docs/assets/dashboard-mobile-live.png", ASSETS / "demo-mobile.png", 0.325)
add_image(s, desktop, 0.55, 1.82, w=5.95, h=4.13)
add_image(s, mobile, 6.7, 1.82, w=1.45, h=4.45)
# frames
for x, y, w, h in [(0.55, 1.82, 5.95, 4.13), (6.7, 1.82, 1.45, 4.45)]:
    frame = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    frame.fill.background(); frame.line.color.rgb = LINE; frame.line.width = Pt(1)
pill(s, "实机 MQTT", 1.0, 5.98, 1.1, MINT, PANEL)
text(s, "同一套 API；页面 source=mqtt，温度/湿度来自 DHT11。", 2.2, 6.02, 5.0, 0.25, 8.6, FAINT)
panel(s, 8.55, 1.82, 4.2, 4.45, PANEL_2)
callouts = [
    ("01", "实时仪表", "当前温湿度、目标、控制状态"),
    ("02", "历史曲线", "1/6/24h，温度/湿度切换"),
    ("03", "目标设定", "5–40℃ 校验，命令留痕"),
    ("04", "事件流", "启动 / 目标 / 控制可追溯"),
]
for idx, (num, title, desc) in enumerate(callouts):
    y = 2.05 + idx * 0.95
    text(s, num, 8.78, y, 0.4, 0.3, 10, MINT, True)
    text(s, title, 9.25, y - 0.02, 2.8, 0.3, 11, TEXT, True)
    text(s, desc, 9.25, y + 0.28, 3.1, 0.3, 8.8, MUTED)
text(s, "操作示例：24 → 22℃ → 控制状态变化 → 事件新增", 0.6, 6.55, 7.7, 0.3, 9.5, MUTED)
footer(s, 8)
notes(s, "演示页不要念功能，直接指出四个区域：仪表、曲线、目标、事件。当前截图是 DHT11 真机、source=mqtt；如现场演示，操作一次设目标；网络不稳时播放实机视频。")

# ------------------------------------------------------------------ 9 reliability
s = slide()
header(s, "08 / 可靠性与测试", "先证明它不会轻易坏，再证明它好用", "自动化覆盖核心逻辑；手工项如实标注。")
panel(s, 0.6, 1.9, 4.1, 4.25, PANEL_2)
text(s, "37", 0.9, 2.05, 1.2, 0.8, 48, MINT, True)
text(s, "passed", 2.05, 2.42, 1.5, 0.3, 14, MUTED)
bullet(s, [
    "校验：范围 / NaN / 时钟 / 设备名",
    "控制：滞回边界",
    "趋势：升温 / 降温 / 平稳",
    "数据：SQLite / 时间桶",
    "接口：REST / SSE / CSV / Token",
], 0.9, 3.05, 3.5, 2.6, 10.5, TEXT, gap=6)
text(s, "运行：.\\.venv\\Scripts\\python -m pytest -q", 0.9, 5.75, 3.6, 0.3, 8, FAINT, font="Consolas")
# matrix
matrix = [
    ("传感器失败", "丢弃越界值，不重启；恢复后继续"),
    ("Broker 断开", "页面离线；固件继续本地控制；自动重连"),
    ("SSE 断开", "3 次失败 → 5s 轮询 → 30s 重试"),
    ("非法数据", "422 / 丢弃 + 事件，不污染数据库"),
    ("命令未下发", "published=false，明确提示，不假装成功"),
]
for idx, (fault, behavior) in enumerate(matrix):
    y = 1.95 + idx * 0.82
    panel(s, 5.1, y, 7.6, 0.68, PANEL if idx % 2 == 0 else PANEL_2)
    text(s, fault, 5.3, y + 0.19, 1.6, 0.25, 9.5, AMBER, True)
    text(s, behavior, 7.0, y + 0.17, 5.45, 0.3, 9, MUTED)
text(s, "已实测：DHT11 + broker.emqx.io（10 分钟）；OLED/继电器未接，实物照片见第 5 页。", 0.6, 6.45, 12.0, 0.3, 9, FAINT)
footer(s, 9)
notes(s, "先给数字：37 个测试。再讲故障矩阵：传感器坏、Broker 断、SSE 断、非法数据、命令未下发，每条都有行为。最后说明 DHT11/MQTT 已实测 10 分钟，OLED/继电器未接。")

# ------------------------------------------------------------------ 10 innovation
s = slide()
header(s, "09 / 亮点", "五个能被验证的改进", "不是「用了新技术」，而是每个亮点都能在代码/页面里找到证据。")
items = [
    ("滞回控制", "±0.5℃ 死区，减少无效启停；边界值测试通过。", "test_control.py"),
    ("趋势 ETA", "线性回归 + R² 置信度，只在朝目标靠近时给结论。", "trend.py"),
    ("SSE 降级", "SSE → 轮询 → 重试，弱网/断网仍可用。", "app.js"),
    ("无硬件演示", "90 分钟种子 + 热力学模拟器，便于复现与评审。", "simulator.py"),
    ("独立可复现", "看板 / 交接单 / 37 测试，一个人也能被接手。", "project/"),
]
for idx, (title, desc, evidence) in enumerate(items):
    y = 1.9 + idx * 0.82
    text(s, f"0{idx + 1}", 0.65, y + 0.08, 0.5, 0.3, 10, MINT, True)
    text(s, title, 1.2, y + 0.04, 2.3, 0.3, 12, TEXT, True)
    text(s, desc, 3.5, y + 0.05, 4.0, 0.3, 9, MUTED)
    text(s, evidence, 7.55, y + 0.08, 1.6, 0.25, 8, FAINT, font="Consolas")
# comparison
panel(s, 9.35, 1.9, 3.35, 4.55, PANEL_2)
text(s, "对比课程基线", 9.58, 2.08, 2.6, 0.3, 11, MINT, True)
text(s, "基线", 9.58, 2.55, 0.7, 0.25, 9, AMBER, True)
text(s, "单页 / 模拟数据 / 无控制\n无数据库 / 无测试 / 无交接", 10.25, 2.52, 2.2, 0.7, 8.5, MUTED)
text(s, "本项目", 9.58, 3.55, 0.8, 0.25, 9, MINT, True)
text(s, "实时链路 / 远程控制 / SQLite\nSSE 降级 / 37 测试 / 交接包", 10.25, 3.52, 2.2, 0.7, 8.5, MUTED)
text(s, "从「能演示」\n到「能复现、能接手」", 9.58, 4.75, 2.6, 0.8, 13, TEXT, True, spacing=1.2)
text(s, "不是功能更多，而是每个功能都有证据。", 9.58, 5.85, 2.7, 0.35, 8.5, FAINT)
footer(s, 10)
notes(s, "五个亮点：滞回、ETA、SSE 降级、无硬件演示、交接体系。每个都给出代码位置，不讲空话。对比基线一句话收尾：从能演示到能复现、能接手。")

# ------------------------------------------------------------------ 11 management
s = slide()
header(s, "10 / 项目管理", "署名如实，交付可复现", "课程分组保留，最终交付由龙昊翔完成；用 Git、任务清单、文档和固定发布流程降低单点风险。")
# git diagram
panel(s, 0.6, 1.9, 6.2, 3.1, PANEL_2)
text(s, "main", 0.85, 2.05, 0.7, 0.25, 9, MINT, True)
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.45), Inches(2.2), Inches(4.9), Inches(0.03))
line.fill.solid(); line.fill.fore_color.rgb = MINT; line.line.fill.background()
for x in [1.6, 2.5, 3.4, 4.3, 5.2, 6.1]:
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.16), Inches(0.1), Inches(0.1))
    dot.fill.solid(); dot.fill.fore_color.rgb = MINT; dot.line.fill.background()
text(s, "develop", 0.85, 2.6, 0.9, 0.25, 9, BLUE, True)
line2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.45), Inches(2.75), Inches(4.9), Inches(0.03))
line2.fill.solid(); line2.fill.fore_color.rgb = BLUE; line2.line.fill.background()
for x in [1.7, 2.7, 3.7, 4.7, 5.7, 6.4]:
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.71), Inches(0.1), Inches(0.1))
    dot.fill.solid(); dot.fill.fore_color.rgb = BLUE; dot.line.fill.background()
for idx, (label, x) in enumerate([("feature/hardware", 1.55), ("feature/backend", 2.75), ("feature/frontend", 3.95)]):
    text(s, label, x, 3.2 + idx * 0.42, 2.2, 0.25, 8.2, MUTED, font="Consolas")
    branch = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 0.85), Inches(2.77), Inches(x + 0.85), Inches(3.25 + idx * 0.42))
    branch.line.color.rgb = FAINT
    branch.line.width = Pt(0.8)
text(s, "main 只放可演示版本；develop 日常集成；feature 短分支；合并前跑 check.ps1。", 0.85, 5.95, 5.7, 0.3, 8.2, FAINT)
# stats
panel(s, 7.0, 1.9, 5.7, 1.35, PANEL_2)
for idx, (value, label) in enumerate([("39", "任务"), ("29", "完成"), ("2", "阻塞"), ("0", "进行中")]):
    x = 7.18 + idx * 1.37
    text(s, value, x, 2.05, 0.7, 0.4, 18, MINT, True)
    text(s, label, x, 2.5, 0.7, 0.2, 8, MUTED)
# RACI
panel(s, 7.0, 3.35, 5.7, 2.15, PANEL_2)
text(s, "五个工作包，最终由作者完成", 7.2, 3.48, 3.7, 0.25, 9, MINT, True)
raci = [
    ("01", "规划 / 整合 / 发布"),
    ("02", "硬件 / 固件 / 联调"),
    ("03", "后端 / 数据 / 测试"),
    ("04", "前端 / 可视化 / 截图"),
    ("05", "文档 / PPT / 报告"),
]
for idx, (role, duty) in enumerate(raci):
    y = 3.78 + idx * 0.27
    text(s, role, 7.2, y, 0.4, 0.22, 8.5, MINT, True)
    text(s, duty, 7.65, y, 3.6, 0.22, 8.5, MUTED)
text(s, "单点风险 → 文档 / 测试 / Git 兜底", 10.0, 3.48, 2.5, 0.3, 8, FAINT, align=PP_ALIGN.RIGHT)
# handoff
panel(s, 0.6, 5.65, 12.1, 1.1, PANEL_2, MINT)
text(s, "个人交付，保留分组名单", 0.85, 5.8, 2.7, 0.3, 10, MINT, True)
text(s, "最终交付：龙昊翔；课程分组：汤梓俊、张文杰、奚俊戈。任何人按 HANDOFF.md 可复现。", 3.55, 5.82, 8.5, 0.3, 9, MUTED)
text(s, "所有材料：HANDOFF.md · project/ · docs/ · 项目管理跟踪表.xlsx", 0.85, 6.25, 7.0, 0.3, 8, FAINT)
footer(s, 11)
notes(s, "课程分组名单保留，最终交付由龙昊翔完成；R1-R5 是五类工作包，不是五个人。重点讲如何用 Git、任务清单、测试和交接文档降低单点风险。")

# ------------------------------------------------------------------ 12 closing
s = slide()
header(s, "11 / 总结", "把温度做成一条可验证的闭环", "")
text(s, "我们完成了", 0.6, 1.8, 4.0, 0.3, 11, MINT, True)
text(s, "采集 → 传输 → 校验 → 存储 → 控制 → 展示 → 测试 → 交接", 0.6, 2.12, 12.0, 0.5, 22, TEXT, True)
for idx, (title, desc) in enumerate([
    ("完整闭环", "ESP32 + MQTT + Flask + SQLite + Web，三级降级"),
    ("可解释亮点", "滞回控制、趋势 ETA、SSE 降级"),
    ("独立可复现", "37 测试、看板、交接手册与发布包"),
]):
    x = 0.6 + idx * 4.05
    panel(s, x, 2.95, 3.8, 1.45, PANEL_2)
    text(s, title, x + 0.22, 3.12, 3.3, 0.35, 13, MINT, True)
    text(s, desc, x + 0.22, 3.55, 3.3, 0.55, 9.5, MUTED, spacing=1.2)
panel(s, 0.6, 4.7, 7.6, 1.55, PANEL_2)
text(s, "限制与下一步", 0.82, 4.86, 2.0, 0.3, 10, AMBER, True)
text(s, "限制：DHT11 未做标准温度计校准、无继电器/OLED、SQLite 单机。\n下一步：24h 稳定性 → 执行器/告警 → 云部署与 OTA。", 0.82, 5.18, 7.0, 0.85, 9.5, MUTED, spacing=1.3)
panel(s, 8.5, 4.7, 4.2, 1.55, PANEL_2, MINT)
text(s, "谢谢审阅", 8.75, 4.95, 3.6, 0.5, 22, MINT, True)
text(s, "仓库：smarttemp-iot\n演示：http://127.0.0.1:5000", 8.75, 5.5, 3.6, 0.55, 9, MUTED, font="Consolas")
text(s, "交付物：可运行代码 / 项目报告 / 12 页 PPT / 视频（DHT11+MQTT 实机）", 0.6, 6.55, 9.0, 0.3, 8.5, FAINT)
footer(s, 12)
notes(s, "收尾三句话：完整闭环、可解释亮点、可交接工程。限制主动说，下一步给方向。最后谢谢，进入提问。")

# ------------------------------------------------------------------ save
OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.0f} KB，{len(prs.slides)} 页）")
