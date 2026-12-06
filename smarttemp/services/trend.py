"""轻量趋势分析：一元线性回归 + 到达目标时间估计。

这是课程要求中「采用机器学习预测」的轻量替代方案：不引入 sklearn，
用可解释的最小二乘拟合给出斜率、拟合优度和 ETA，方便在答辩中讲清楚。
"""

from __future__ import annotations

import math
from typing import Any


def _regression(points: list[tuple[float, float]]) -> tuple[float, float, float]:
    """返回 (slope_per_second, intercept, r_squared)。"""

    n = len(points)
    if n < 2:
        return 0.0, points[0][1] if points else 0.0, 0.0

    mean_x = sum(x for x, _ in points) / n
    mean_y = sum(y for _, y in points) / n
    sxx = sum((x - mean_x) ** 2 for x, _ in points)
    if sxx == 0:
        return 0.0, mean_y, 0.0
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in points)
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x

    ss_tot = sum((y - mean_y) ** 2 for _, y in points)
    ss_res = sum((y - (slope * x + intercept)) ** 2 for x, y in points)
    r_squared = 0.0 if ss_tot == 0 else max(0.0, min(1.0, 1.0 - ss_res / ss_tot))
    return slope, intercept, r_squared


def analyze_trend(
    readings: list[dict[str, Any]],
    target: float | None,
    now: float,
    window_seconds: int = 1800,
    max_points: int = 24,
) -> dict[str, Any]:
    """分析最近半小时温度走势，并估计到达目标所需分钟数。"""

    points: list[tuple[float, float]] = []
    for reading in readings[-max_points:]:
        try:
            ts = float(reading["ts"])
            temperature = float(reading["temperature"])
        except (KeyError, TypeError, ValueError):
            continue
        if now - ts <= window_seconds:
            points.append((ts, temperature))

    if len(points) < 3:
        return {
            "direction": "unknown",
            "label": "数据不足",
            "slope_per_min": None,
            "eta_minutes": None,
            "confidence": 0.0,
            "sample_size": len(points),
        }

    slope_per_second, _, r_squared = _regression(points)
    slope_per_min = slope_per_second * 60.0
    last_ts, last_temp = points[-1]

    if abs(slope_per_min) < 0.02:
        direction, label = "stable", "平稳"
    elif slope_per_min > 0:
        direction, label = "rising", "升温"
    else:
        direction, label = "falling", "降温"

    eta_minutes: float | None = None
    if target is not None:
        delta = float(target) - last_temp
        # 只有趋势正在朝目标靠近时才给 ETA，避免给出负值或荒谬结论。
        if abs(slope_per_min) >= 0.02 and delta * slope_per_min > 0:
            eta_minutes = delta / slope_per_min
            if eta_minutes < 0 or eta_minutes > 120:
                eta_minutes = None
            else:
                eta_minutes = round(eta_minutes, 1)

    # 样本量与拟合优度共同决定置信度，向答辩老师解释时更诚实。
    confidence = min(0.99, r_squared * min(1.0, len(points) / 12.0))

    return {
        "direction": direction,
        "label": label,
        "slope_per_min": round(slope_per_min, 2),
        "eta_minutes": eta_minutes,
        "confidence": round(confidence, 2),
        "sample_size": len(points),
        "last_temperature": round(last_temp, 1),
        "last_ts": round(last_ts, 3),
        "window_seconds": window_seconds,
    }


def estimate_eta_text(trend: dict[str, Any]) -> str:
    """把趋势结果转成一句适合展示的中文。"""

    if trend.get("direction") == "unknown":
        return "正在积累数据"
    if trend.get("eta_minutes") is None:
        return "暂未接近目标"
    minutes = float(trend["eta_minutes"])
    if minutes < 1:
        return "预计 1 分钟内达到"
    return f"预计 {math.ceil(minutes)} 分钟达到目标"
