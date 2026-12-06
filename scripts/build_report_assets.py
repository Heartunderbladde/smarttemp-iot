"""生成项目报告用的架构/硬件/控制/ER/测试图。

输出：docs/assets/report/*.png
依赖：matplotlib、numpy
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

matplotlib.use("Agg")
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
matplotlib.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets" / "report"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#0E1929"
MINT = "#2E9E83"
MINT_L = "#E5F7F2"
BLUE = "#2F6FED"
BLUE_L = "#E8F2FF"
AMBER = "#B7791F"
AMBER_L = "#FFF4DE"
RED = "#C0392B"
GRAY = "#6B7C93"
BG = "#F7F9FC"
LINE = "#C9D6E5"


def box(ax, x, y, w, h, title, sub="", color=MINT, fill="#FFFFFF", title_size=12, sub_size=9):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        linewidth=1.2, edgecolor=color, facecolor=fill, zorder=2,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=title_size,
            color=NAVY, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=sub_size,
                color=GRAY, zorder=3)


def arrow(ax, x1, y1, x2, y2, color=MINT, style="-|>", ls="-", rad=0.0, lw=1.6):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=15,
            linewidth=lw, color=color, linestyle=ls, connectionstyle=f"arc3,rad={rad}", zorder=4,
        )
    )


def architecture():
    fig, ax = plt.subplots(figsize=(14, 7.2), dpi=180)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    fig.patch.set_facecolor(BG)

    ax.text(0.2, 6.85, "SmartTemp 端到端架构", fontsize=18, fontweight="bold", color=NAVY)
    ax.text(0.2, 6.5, "同一套 API，演示模拟器与真实 MQTT 设备可切换", fontsize=10, color=GRAY)

    labels = [
        (0.35, "感知层"), (2.9, "网络层"), (5.35, "服务层"), (8.85, "数据层"), (11.25, "展示层")
    ]
    for x, label in labels:
        ax.text(x, 5.75, label, fontsize=9, color=GRAY, fontweight="bold")

    box(ax, 0.35, 3.8, 1.9, 1.55, "DHT11", "温度 / 湿度", BLUE, BLUE_L)
    box(ax, 2.55, 3.8, 2.1, 1.55, "ESP32-S3", "MicroPython 固件", BLUE, BLUE_L)
    box(ax, 5.0, 3.8, 2.0, 1.55, "MQTT", "发布 / 订阅 / LWT", AMBER, AMBER_L)
    box(ax, 7.35, 3.8, 2.2, 1.55, "Flask", "校验 / 控制 / API", MINT, MINT_L)
    box(ax, 9.9, 3.8, 1.55, 1.55, "SQLite", "readings 等 4 表", MINT, MINT_L)
    box(ax, 11.8, 3.8, 1.85, 1.55, "Web", "SSE + Canvas", MINT, MINT_L)

    arrow(ax, 2.25, 4.57, 2.55, 4.57, BLUE)
    arrow(ax, 4.65, 4.57, 5.0, 4.57, BLUE)
    arrow(ax, 7.0, 4.57, 7.35, 4.57, AMBER)
    arrow(ax, 9.55, 4.57, 9.9, 4.57, MINT)
    arrow(ax, 11.45, 4.57, 11.8, 4.57, MINT)

    # 反向控制
    arrow(ax, 8.45, 3.65, 3.55, 3.65, RED, ls="--", rad=-0.18)
    ax.text(5.95, 3.15, "set_temperature：目标温度下发", ha="center", fontsize=9, color=RED)

    # 可选外设
    box(ax, 1.0, 1.55, 1.55, 0.85, "SSD1306", "本地显示（可选）", GRAY, "#FFFFFF", 9, 7.5)
    box(ax, 3.25, 1.55, 1.75, 0.85, "继电器", "风扇 / 加热（可选）", GRAY, "#FFFFFF", 9, 7.5)
    arrow(ax, 2.55, 1.98, 2.75, 3.75, GRAY, lw=1)
    arrow(ax, 4.15, 1.98, 4.25, 3.75, GRAY, lw=1)

    ax.text(0.35, 0.55, "数据：source = demo / mqtt / http    时间：Unix 秒（展示层转 ISO 8601）",
            fontsize=9, color=GRAY)
    fig.tight_layout()
    fig.savefig(OUT / "architecture.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def hardware():
    fig, ax = plt.subplots(figsize=(12, 7), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.text(0.2, 6.65, "ESP32-S3 接线示意", fontsize=17, fontweight="bold", color=NAVY)
    ax.text(0.2, 6.3, "低压演示；实际引脚以开发板丝印/原理图为准", fontsize=9.5, color=GRAY)

    box(ax, 4.1, 2.7, 3.8, 2.1, "ESP32-S3", "MicroPython 固件", MINT, "#FFFFFF", 15, 10)
    box(ax, 0.55, 4.25, 2.3, 1.1, "DHT11", "DATA → GPIO4", BLUE, BLUE_L, 12, 8.5)
    box(ax, 0.55, 1.45, 2.3, 1.1, "SSD1306", "SDA/SCL → GPIO8/9", BLUE, BLUE_L, 11, 7.5)
    box(ax, 9.15, 3.85, 2.3, 1.1, "继电器", "IN → GPIO5/6", AMBER, AMBER_L, 12, 8.5)
    box(ax, 9.15, 1.45, 2.3, 1.1, "状态 LED", "GPIO2", GRAY, "#FFFFFF", 11, 8.5)

    arrow(ax, 2.85, 4.8, 4.05, 4.35, BLUE)
    ax.text(3.25, 4.75, "3V3 / GND / DATA", fontsize=8, color=BLUE)
    arrow(ax, 2.85, 2.0, 4.05, 2.95, BLUE)
    ax.text(2.75, 2.25, "I2C0", fontsize=8, color=BLUE)
    arrow(ax, 7.95, 4.0, 9.1, 4.35, AMBER)
    ax.text(8.1, 4.15, "高/低电平", fontsize=8, color=AMBER)
    arrow(ax, 7.95, 3.45, 9.1, 2.05, GRAY)

    ax.text(0.55, 0.55, "供电：3V3 / GND 共地；DHT11 DATA 建议 10kΩ 上拉；强电部分必须有人指导。",
            fontsize=9, color=GRAY)
    fig.tight_layout()
    fig.savefig(OUT / "hardware.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def hysteresis():
    rng = np.random.default_rng(7)
    minutes = np.arange(0, 121)
    temp = 24.0 + 1.3 * np.sin(minutes / 8.5) + rng.normal(0, 0.05, len(minutes))
    target = 24.0
    h = 0.5
    action = np.where(temp > target + h, 1, np.where(temp < target - h, -1, 0))

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10, 6.2), dpi=180, sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1]},
    )
    fig.patch.set_facecolor("white")
    ax1.axhspan(target - h, target + h, color=MINT_L, zorder=0, label="±0.5℃ 滞回区")
    ax1.plot(minutes, temp, color=NAVY, linewidth=2, label="温度")
    ax1.axhline(target, color=MINT, linewidth=1.4, linestyle="--", label="目标 24℃")
    ax1.set_ylabel("温度 / ℃")
    ax1.set_ylim(22.2, 25.8)
    ax1.legend(loc="upper right", frameon=False, fontsize=8, ncol=3)
    ax1.grid(axis="y", color="#E6EDF5", linewidth=0.8)
    ax1.set_title("滞回控制：目标附近不反复启停", fontsize=13, color=NAVY, fontweight="bold")

    ax2.step(minutes, action, where="post", color=BLUE, linewidth=1.5)
    ax2.set_yticks([-1, 0, 1], ["加热", "待机", "制冷"])
    ax2.set_xlabel("时间 / 分钟")
    ax2.set_ylim(-1.6, 1.6)
    ax2.grid(axis="y", color="#E6EDF5", linewidth=0.8)
    for spine in ("top", "right"):
        ax1.spines[spine].set_visible(False)
        ax2.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "hysteresis.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def er():
    fig, ax = plt.subplots(figsize=(11, 6), dpi=180)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.text(0.2, 5.7, "SQLite 数据模型", fontsize=16, fontweight="bold", color=NAVY)

    def table(x, y, w, h, title, fields, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#FFFFFF", edgecolor=color, linewidth=1.2, zorder=2))
        ax.add_patch(Rectangle((x, y + h - 0.38), w, 0.38, facecolor=color, edgecolor=color, zorder=3))
        ax.text(x + 0.12, y + h - 0.19, title, fontsize=9, color="white", fontweight="bold", va="center", zorder=4)
        for i, field in enumerate(fields):
            ax.text(x + 0.12, y + h - 0.62 - i * 0.28, field, fontsize=7.4, color=NAVY, va="center", zorder=4)

    table(0.35, 2.6, 2.7, 2.5, "readings", ["id INTEGER PK", "ts REAL (index)", "temperature REAL", "humidity REAL", "device_id TEXT", "source TEXT", "seq INTEGER", "created_at REAL"], MINT)
    table(3.55, 3.65, 2.4, 1.45, "settings", ["key TEXT PK", "value TEXT", "updated_at REAL"], BLUE)
    table(3.55, 1.4, 2.4, 2.0, "commands", ["id INTEGER PK", "ts REAL", "target_temperature", "request_id", "published INTEGER"], AMBER)
    table(6.55, 2.2, 3.9, 2.9, "events", ["id INTEGER PK", "ts REAL (index)", "level TEXT", "code TEXT", "message TEXT", "detail TEXT (JSON)"], "#8E7CC3")

    arrow(ax, 3.55, 4.35, 3.05, 4.0, GRAY, style="-")
    arrow(ax, 3.55, 3.9, 3.05, 3.7, GRAY, style="-")
    arrow(ax, 3.55, 2.7, 3.05, 3.2, GRAY, style="-")
    arrow(ax, 5.95, 4.0, 6.55, 4.0, GRAY, style="-")
    ax.text(0.35, 0.55, "四张表是「追加日志 + 当前配置」模型；无外键，逻辑关联通过 ts/device_id 建立。",
            fontsize=8.5, color=GRAY)
    fig.tight_layout()
    fig.savefig(OUT / "er.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def tests():
    labels = ["API", "数据库", "控制", "趋势", "校验", "演示"]
    counts = [17, 6, 5, 4, 4, 1]
    colors = [MINT, BLUE, AMBER, "#8E7CC3", "#5BA8FF", GRAY]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=180)
    fig.patch.set_facecolor("white")
    bars = ax.barh(labels, counts, color=colors, height=0.58)
    for bar, count in zip(bars, counts):
        ax.text(count + 0.25, bar.get_y() + bar.get_height() / 2, str(count), va="center", fontsize=10, color=NAVY)
    ax.set_xlim(0, 20)
    ax.set_xlabel("用例数")
    ax.set_title("自动化测试分布（37 个用例全部通过）", fontsize=13, color=NAVY, fontweight="bold")
    ax.grid(axis="x", color="#E6EDF5", linewidth=0.8)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "tests.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    hardware()
    hysteresis()
    er()
    tests()
    print("figures:", *(p.name for p in sorted(OUT.glob("*.png"))))
