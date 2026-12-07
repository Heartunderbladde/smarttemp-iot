"""生成 90 秒完整演示：实物接线 + 网页快速演示 + 数据链路 + 边界。

视频无配音，字幕即旁白，供项目成员自己录制人声。
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_wiring_video as bw  # noqa: E402

TMP = ROOT / ".tmp" / "product"
OUT = ROOT / "deliverables" / "SmartTemp_完整演示_90秒.mp4"
USER_VIDEO = bw.USER_VIDEO
SCREEN_VIDEO = ROOT / "deliverables" / "SmartTemp_网页演示_36秒.mp4"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H = 1280, 720
FONT_REG = bw.FONT_REG
FONT_BOLD = bw.FONT_BOLD
TEXT = bw.TEXT
MUTED = bw.MUTED
MINT = bw.MINT
FAINT = bw.FAINT
NAVY = (5, 10, 18)


def overlay_png(text: str, path: Path, badge: str | None = None) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 612, W, H), fill=(5, 10, 18, 240))
    d.rectangle((0, 612, W, 615), fill=(31, 98, 90, 255))
    f = ImageFont.truetype(FONT_REG, 24)
    lines, current = [], ""
    for ch in text:
        if d.textlength(current + ch, font=f) > 1160:
            lines.append(current)
            current = ch
        else:
            current += ch
    if current:
        lines.append(current)
    y = 636
    for line in lines[:2]:
        d.text((56, y), line, font=f, fill=TEXT)
        y += 36
    if badge:
        d.rounded_rectangle((52, 42, 340, 94), radius=10, fill=(14, 25, 42, 230), outline=(58, 96, 112, 255), width=1)
        d.text((72, 54), badge, font=ImageFont.truetype(FONT_BOLD, 17), fill=MINT)
    img.save(path)
    return path


def image_segment(image: Image.Image, caption: str, seconds: float, name: str) -> Path:
    ov = overlay_png(caption, TMP / f"{name}-ov.png")
    composed = Image.alpha_composite(image.convert("RGBA"), Image.open(ov).convert("RGBA")).convert("RGB")
    png = TMP / f"{name}.png"
    mp4 = TMP / f"{name}.mp4"
    composed.save(png)
    subprocess.run(
        [
            FFMPEG, "-y", "-loop", "1", "-i", str(png), "-t", str(seconds),
            "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
            "-pix_fmt", "yuv420p", str(mp4),
        ],
        check=True, capture_output=True,
    )
    return mp4


def video_segment(source: Path, start: float, seconds: float, caption: str, name: str, badge: str) -> Path:
    ov = overlay_png(caption, TMP / f"{name}-ov.png", badge=badge)
    mp4 = TMP / f"{name}.mp4"
    subprocess.run(
        [
            FFMPEG, "-y", "-ss", str(start), "-t", str(seconds), "-i", str(source),
            "-loop", "1", "-i", str(ov),
            "-filter_complex",
            "[0:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p[v0];"
            "[v0][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
            "-map", "[v]", "-an", "-t", str(seconds), "-r", "30",
            "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", str(mp4),
        ],
        check=True, capture_output=True,
    )
    return mp4


def main() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    segments: list[Path] = []

    # 1) intro + full photo (8s)
    segments.append(image_segment(
        bw.slide1(),
        "SmartTemp 是一个可直接使用的网页温控系统：ESP32-S3 + DHT11 + MQTT。",
        8,
        "01-intro",
    ))

    # 2) user's wiring footage, 12s
    segments.append(video_segment(
        USER_VIDEO,
        0.35,
        12,
        "这是实物接线：DHT11 的 VCC 接 3V3，DATA 接 GPIO4，GND 接 GND。",
        "02-wiring",
        "实拍  /  接线",
    ))

    # 3) DHT11 pins (8s)
    segments.append(image_segment(
        bw.slide2(),
        "模块自带 10k 上拉，接线前先断电，只用 3.3 伏。",
        8,
        "03-dht",
    ))

    # 4) board connection (10s)
    segments.append(image_segment(
        bw.slide3(),
        "板子上认丝印：3V3、GPIO4、GND；不要接 5 伏。",
        10,
        "04-board",
    ))

    # 5) website demo: 30s, split into four captions
    web_specs = [
        (0.3, 8.0, "打开网页，顶部是当前温湿度、设备在线状态和数据来源。", "05-web1"),
        (8.3, 8.0, "曲线可以切换 1、6、24 小时，也可以切换温度/湿度。", "06-web2"),
        (16.3, 8.0, "把目标从 24 调到 22，点击应用更改；命令通过 MQTT 下发。", "07-web3"),
        (24.3, 5.5, "事件流记录这次操作，CSV 也在同一页面导出。", "08-web4"),
    ]
    for start, seconds, caption, name in web_specs:
        segments.append(video_segment(SCREEN_VIDEO, start, seconds, caption, name, None))

    # 6) data path (12s)
    segments.append(image_segment(
        bw.slide4(),
        "数据链路：DHT11 → GPIO4 → ESP32 → MQTT → Flask → SQLite → 浏览器。",
        12,
        "09-data",
    ))

    # 7) boundary (10s)
    segments.append(image_segment(
        bw.slide5(),
        "37 个测试通过；只接 DHT11，OLED/继电器未接，不声称执行器验收。谢谢观看。",
        10,
        "10-close",
    ))

    concat = TMP / "concat.txt"
    concat.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in segments) + "\n",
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
