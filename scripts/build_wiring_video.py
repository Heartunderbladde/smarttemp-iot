"""生成 60 秒接线讲解视频（无配音，字幕即旁白）。"""

from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PHOTO = ROOT / "docs" / "assets" / "hardware-dht11-bright.jpg"
USER_VIDEO = Path(r"E:\新建文件夹 (3)\wechat\xwechat_files\wxid_fs8u5ztyvhvs22_49d5\temp\RWTemp\2026-12\45c92777bb63b70835f6e4f7294ea688\a0c25886f7b093a18dd85bcab1f1681b.mp4")
TMP = ROOT / ".tmp" / "wiring"
OUT = ROOT / "deliverables" / "SmartTemp_接线讲解_1分钟.mp4"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H = 1280, 720
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
NAVY = (7, 13, 24)
PANEL = (14, 25, 42)
PANEL_2 = (18, 31, 50)
MINT = (77, 226, 197)
BLUE = (107, 168, 255)
TEXT = (237, 244, 255)
MUTED = (143, 164, 191)
FAINT = (93, 116, 143)
AMBER = (255, 196, 107)
LINE = (42, 64, 88)


def font(path: str, size: int):
    return ImageFont.truetype(path, size)


def base() -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 64):
        d.line((x, 0, x, H), fill=(10, 20, 33), width=1)
    for y in range(0, H, 64):
        d.line((0, y, W, y), fill=(10, 20, 33), width=1)
    d.rectangle((0, 0, W, 8), fill=(31, 98, 90))
    return img


def text(d, xy, value, size=20, color=TEXT, bold=False, spacing=1.25):
    f = font(FONT_BOLD if bold else FONT_REG, size)
    d.multiline_text(xy, value, font=f, fill=color, spacing=int(size * (spacing - 1) + 6))


def panel(d, box, fill=PANEL, outline=LINE, radius=18):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=1)


def photo(img, crop, box):
    pic = Image.open(PHOTO).convert("RGB")
    if crop:
        pic = pic.crop(crop)
    pic = ImageOps.fit(pic, (box[2] - box[0], box[3] - box[1]), method=Image.LANCZOS)
    img.paste(pic, (box[0], box[1]))


def header(d, kicker, title, sub):
    text(d, (56, 42), kicker, 15, MINT, True)
    text(d, (56, 76), title, 42, TEXT, True)
    text(d, (58, 142), sub, 20, MUTED)


def caption(d, value):
    d.rectangle((0, 616, W, H), fill=(5, 10, 18))
    d.rectangle((0, 616, W, 619), fill=(31, 98, 90))
    # simple wrap by width
    f = font(FONT_REG, 25)
    words = list(value)
    lines, current = [], ""
    for ch in words:
        if d.textlength(current + ch, font=f) > 1160:
            lines.append(current)
            current = ch
        else:
            current += ch
    if current:
        lines.append(current)
    y = 640
    for line in lines[:2]:
        d.text((56, y), line, font=f, fill=TEXT)
        y += 38


def slide1():
    img = base()
    d = ImageDraw.Draw(img)
    header(d, "WIRING  /  实物接线", "ESP32-S3 + DHT11", "3 根线：VCC、DATA、GND")
    text(d, (56, 220), "本次只接温湿度传感器", 25, MINT, True)
    text(d, (56, 266), "VCC  →  3V3", 24, TEXT)
    text(d, (56, 306), "DATA →  GPIO4", 24, TEXT)
    text(d, (56, 346), "GND  →  GND", 24, TEXT)
    text(d, (56, 412), "模块自带 10k 上拉电阻\n不需要再外接电阻", 20, MUTED, spacing=1.3)
    panel(d, (520, 70, 1230, 600), PANEL_2)
    photo(img, None, (532, 82, 1218, 588))
    d.rectangle((532, 82, 1218, 588), outline=(58, 96, 112), width=2)
    text(d, (56, 548), "实拍 · 2026-12-07", 15, FAINT)
    caption(d, "这是我们这次实物的接线：主板 ESP32-S3，传感器 DHT11。")
    return img


def slide2():
    img = base()
    d = ImageDraw.Draw(img)
    header(d, "DHT11  /  引脚", "DHT11 的三个脚", "模块正面从左到右：VCC、DATA、GND")
    rows = [
        ("VCC", "3V3", "3.3V 供电"),
        ("DATA", "GPIO4", "单总线数据"),
        ("GND", "GND", "共地"),
    ]
    y = 220
    for name, pin, note in rows:
        panel(d, (56, y, 530, y + 78), PANEL)
        text(d, (78, y + 12), name, 22, MINT, True)
        text(d, (210, y + 12), "→  " + pin, 22, TEXT, True)
        text(d, (380, y + 16), note, 16, MUTED)
        y += 96
    text(d, (56, 510), "模块自带上拉，不需要再加 10k 电阻。", 19, AMBER)
    panel(d, (570, 70, 1230, 600), PANEL_2)
    photo(img, (60, 1120, 780, 1773), (582, 84, 1218, 586))
    d.rectangle((582, 84, 1218, 586), outline=(58, 96, 112), width=2)
    caption(d, "DHT11 模块自带 10k 上拉，不需要再加电阻；接线前先断电。")
    return img


def slide3():
    img = base()
    d = ImageDraw.Draw(img)
    header(d, "接线  /  开发板", "接到 ESP32-S3", "认丝印，不要只按位置数")
    rows = [
        ("VCC", "3V3", "左上角两个 3V3 任选一个"),
        ("DATA", "GPIO4", "左侧排针，丝印 4"),
        ("GND", "GND", "左下角或右侧任一 GND"),
    ]
    y = 210
    for name, pin, note in rows:
        panel(d, (56, y, 610, y + 76), PANEL)
        text(d, (78, y + 10), name, 21, MINT, True)
        text(d, (180, y + 10), "→ " + pin, 21, TEXT, True)
        text(d, (78, y + 42), note, 15, MUTED)
        y += 94
    text(d, (56, 500), "先断电再接线；只用 3.3V，不要接 5V。", 19, AMBER)
    panel(d, (650, 70, 1230, 600), PANEL_2)
    photo(img, (900, 60, 1650, 800), (662, 84, 1218, 586))
    d.rectangle((662, 84, 1218, 586), outline=(58, 96, 112), width=2)
    caption(d, "VCC 接 3V3，DATA 接 GPIO4，GND 接 GND；只用 3.3 伏，不要接 5 伏。")
    return img


def slide4():
    img = base()
    d = ImageDraw.Draw(img)
    header(d, "数据  /  链路", "数据怎么走", "从 GPIO4 到网页，每一段都可核对")
    boxes = [
        ("DHT11", "GPIO4", 56, 250, 170),
        ("ESP32-S3", "WiFi", 270, 250, 200),
        ("MQTT", "broker", 514, 250, 160),
        ("Flask + SQLite", "存储/控制", 718, 250, 250),
        ("Web", "实时页面", 1012, 250, 190),
    ]
    for title, sub, x, y, w in boxes:
        panel(d, (x, y, x + w, y + 110), PANEL)
        text(d, (x + 16, y + 18), title, 20, MINT, True)
        text(d, (x + 16, y + 54), sub, 16, MUTED)
    for x in [226, 470, 674, 968]:
        d.line((x, 305, x + 42, 305), fill=BLUE, width=3)
        d.polygon([(x + 42, 298), (x + 42, 312), (x + 54, 305)], fill=BLUE)
    text(d, (56, 420), "每 3 秒采集一次；页面显示 source=mqtt。", 22, TEXT)
    text(d, (56, 466), "温度、湿度、控制状态和事件流都从同一条链路来。", 18, MUTED)
    caption(d, "数据从 GPIO4 读进来，ESP32 通过 WiFi 连到 MQTT，服务器写入 SQLite，网页实时显示。")
    return img


def slide5():
    img = base()
    d = ImageDraw.Draw(img)
    header(d, "边界  /  如实说明", "本次接线的边界", "只接 DHT11，不把执行器写成已验收")
    text(d, (56, 220), "已接", 20, MINT, True)
    text(d, (56, 256), "DHT11 → GPIO4", 24, TEXT, True)
    text(d, (56, 300), "VCC → 3V3，GND → GND", 19, MUTED)
    text(d, (56, 372), "未接", 20, AMBER, True)
    text(d, (56, 408), "OLED / TFT", 22, TEXT)
    text(d, (56, 444), "继电器 / 加热器", 22, TEXT)
    text(d, (56, 500), "所以只讲采集与上报，\n不声称执行器已经验收。", 19, MUTED, spacing=1.3)
    panel(d, (660, 80, 1230, 560), PANEL_2)
    photo(img, None, (672, 92, 1218, 548))
    d.rectangle((672, 92, 1218, 548), outline=(58, 96, 112), width=2)
    text(d, (56, 568), "谢谢观看。", 28, MINT, True)
    caption(d, "只接 DHT11；OLED 和继电器未接，不声称执行器已验收。谢谢观看。")
    return img


def live_overlay() -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 616, W, H), fill=(5, 10, 18, 238))
    d.rectangle((0, 616, W, 619), fill=(31, 98, 90, 255))
    f = font(FONT_REG, 25)
    d.text((56, 642), "先看实物：板子上电后，DHT11 的 VCC、DATA、GND 三根线接到开发板。", font=f, fill=TEXT)
    d.rounded_rectangle((52, 46, 330, 98), radius=10, fill=(14, 25, 42, 225), outline=(58, 96, 112, 255), width=1)
    d.text((72, 58), "实拍  /  用户素材", font=font(FONT_BOLD, 18), fill=MINT)
    path = TMP / "live-overlay.png"
    img.save(path)
    return path


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    if not USER_VIDEO.exists():
        raise SystemExit(f"未找到用户视频：{USER_VIDEO}")
    overlay = live_overlay()
    live_mp4 = TMP / "live.mp4"
    subprocess.run(
        [
            FFMPEG, "-y", "-ss", "0.35", "-t", "14", "-i", str(USER_VIDEO),
            "-loop", "1", "-i", str(overlay),
            "-filter_complex",
            "[0:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p[v0];"
            "[v0][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
            "-map", "[v]", "-an", "-t", "14", "-r", "30",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(live_mp4),
        ],
        check=True, capture_output=True,
    )

    slides = [
        (slide1(), 8),
        (slide2(), 10),
        (slide3(), 11),
        (slide4(), 9),
        (slide5(), 8),
    ]
    segment_files = []
    for i, (img, seconds) in enumerate(slides, 1):
        png = TMP / f"slide-{i}.png"
        mp4 = TMP / f"slide-{i}.mp4"
        img.save(png)
        subprocess.run(
            [
                FFMPEG, "-y", "-loop", "1", "-i", str(png), "-t", str(seconds),
                "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", str(mp4),
            ],
            check=True, capture_output=True,
        )
        segment_files.append(mp4)
    # order: title, live B-roll, pins, board, data path, boundary
    ordered = [segment_files[0], live_mp4, segment_files[1], segment_files[2], segment_files[3], segment_files[4]]
    concat = TMP / "concat.txt"
    concat.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in ordered) + "\n",
        encoding="utf-8",
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(OUT)],
        check=True, capture_output=True,
    )
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024 / 1024:.1f} MB）")


if __name__ == "__main__":
    main()
