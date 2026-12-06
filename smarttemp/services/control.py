"""温控决策：带滞回区间的开关控制。

为什么不用简单的 ``temp < target``？
真实环境存在传感器噪声和执行器惯性，临界点反复启停会缩短设备寿命。
设置 ±0.5℃ 的滞回区间后，只有明显偏离才切换「加热/制冷」。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

ACTION_LABELS = {
    "heating": "加热中",
    "cooling": "制冷中",
    "idle": "待机",
    "unknown": "未知",
}


@dataclass(frozen=True)
class ControlDecision:
    action: str
    label: str
    target: float | None
    temperature: float | None
    delta: float | None
    hysteresis: float
    reason: str

    def to_dict(self) -> dict:
        return asdict(self)


def decide(
    temperature: float | None,
    target: float | None,
    hysteresis: float = 0.5,
) -> ControlDecision:
    """根据当前温度与目标温度计算执行器动作。"""

    safe_hysteresis = max(0.1, float(hysteresis))
    if temperature is None or target is None:
        return ControlDecision(
            action="unknown",
            label=ACTION_LABELS["unknown"],
            target=target,
            temperature=temperature,
            delta=None,
            hysteresis=safe_hysteresis,
            reason="缺少温度数据或目标温度",
        )

    delta = round(float(temperature) - float(target), 2)
    # 边界值归入待机区间，避免温度恰好在阈值上时反复启停。
    if delta < -safe_hysteresis:
        action = "heating"
        reason = f"低于目标 {abs(delta):.1f}℃，开启加热"
    elif delta > safe_hysteresis:
        action = "cooling"
        reason = f"高于目标 {delta:.1f}℃，开启制冷"
    else:
        action = "idle"
        reason = f"处于 ±{safe_hysteresis:g}℃ 滞回区间，保持待机"

    return ControlDecision(
        action=action,
        label=ACTION_LABELS[action],
        target=float(target),
        temperature=float(temperature),
        delta=delta,
        hysteresis=safe_hysteresis,
        reason=reason,
    )
