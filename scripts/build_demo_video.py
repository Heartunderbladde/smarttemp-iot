"""把 Playwright 录制的 webm 加上片头/片尾，导出 MP4。

用法：
    python scripts/build_demo_video.py
输入：
    .tmp/*.webm（record_demo.py 生成，取最新）
输出：
    deliverables/SmartTemp_演示视频.mp4
依赖：
    Pillow、imageio-ffmpeg
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / ".tmp"
VIDEO = ROOT / "deliverables" / "SmartTemp_演示视频.mp4"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1280, 720
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
NAVY = (7, 13, 24)
MINT = (77, 226, 197)
TEXT = (237, 244, 255)
MUTED = (143, 164, 191)
FAINT = (93, 116, 143)
AMBER = (255, 196, 107)


def font(path: str, size: int):
    return ImageFont.truetype(path, size)


def canvas():
    image = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(image)
    # subtle grid
    for x in range(0, W, 64):
        draw.line((x, 0, x, H), fill=(11, 21, 35), width=1)
    for y in range(0, H, 64):
        draw.line((0, y, W, y), fill=(11, 21, 35), width=1)
    draw.rectangle((0, 0, W, 8), fill=(31, 98, 90))
    return image, draw


def make_title(path: Path) -> None:
    image, draw = canvas()
    draw.text((90, 80), "SMARTTEMP  /  LIVE", font=font(FONT_BOLD, 26), fill=MINT)
    draw.text((90, 190), "SmartTemp 智温云控", font=font(FONT_BOLD, 80), fill=TEXT)
    draw.text(
        (90, 300),
        "基于 ESP32-S3 与 MQTT 的远程环境监测与温控系统",
        font=font(FONT_REG, 32),
        fill=MUTED,
    )
    draw.rectangle((90, 380, 220, 386), fill=MINT)
    draw.text((90, 430), "实机演示  ·  DHT11 + MQTT 真实数据", font=font(FONT_REG, 26), fill=AMBER)
    draw.text((90, 612), "自动演示  ·  2026.12.07  ·  龙昊翔 23089055", font=font(FONT_REG, 22), fill=FAINT)
    image.save(path)


def make_end(path: Path) -> None:
    image, draw = canvas()
    draw.text((90, 150), "演示结束", font=font(FONT_BOLD, 72), fill=MINT)
    draw.text((90, 260), "可运行代码  ·  37 tests  ·  项目报告  ·  12 页 PPT", font=font(FONT_REG, 30), fill=TEXT)
    draw.text((90, 330), "Git tag v1.0.0  ·  SmartTemp 智温云控", font=font(FONT_REG, 24), fill=MUTED)
    draw.text((90, 370), "课程分组：汤梓俊 · 张文杰 · 奚俊戈", font=font(FONT_REG, 20), fill=FAINT)
    draw.rectangle((90, 410, 220, 416), fill=MINT)
    draw.text((90, 460), "真实设备数据（DHT11）", font=font(FONT_REG, 24), fill=AMBER)
    draw.text((90, 612), "谢谢观看  /  Q&A", font=font(FONT_REG, 22), fill=FAINT)
    image.save(path)


def run(cmd: list[str]) -> None:
    print(">", " ".join(str(part) for part in cmd[:6]), "...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2000:])


def duration(path: Path) -> str:
    result = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True)
    match = re.search(r"Duration: (\d\d:\d\d:\d\d\.\d+)", result.stderr)
    return match.group(1) if match else "unknown"


def main() -> None:
    videos = sorted(TMP.glob("*.webm"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not videos:
        raise SystemExit("未找到 .tmp/*.webm，请先运行 scripts/record_demo.py")
    raw = videos[0]
    title_png = TMP / "demo-title.png"
    end_png = TMP / "demo-end.png"
    title_mp4 = TMP / "demo-title.mp4"
    main_mp4 = TMP / "demo-main.mp4"
    end_mp4 = TMP / "demo-end.mp4"
    make_title(title_png)
    make_end(end_png)

    common = ["-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
    run([FFMPEG, "-y", "-loop", "1", "-i", str(title_png), "-t", "3", *common, str(title_mp4)])
    run(
        [
            FFMPEG, "-y", "-i", str(raw),
            "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30",
            "-an", *common, str(main_mp4),
        ]
    )
    run([FFMPEG, "-y", "-loop", "1", "-i", str(end_png), "-t", "3", *common, str(end_mp4)])

    concat = TMP / "demo-concat.txt"
    concat.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in (title_mp4, main_mp4, end_mp4)) + "\n",
        encoding="utf-8",
    )
    VIDEO.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-c", "copy", "-movflags", "+faststart", str(VIDEO),
        ]
    )
    print(f"已生成 {VIDEO}（{VIDEO.stat().st_size / 1024 / 1024:.1f} MB，{duration(VIDEO)}）")


if __name__ == "__main__":
    main()
