"""输入校验。

所有来自设备、HTTP、MQTT 的数据都必须先过这一层，避免 NaN、越界值
或超长设备名污染数据库，也避免把用户输入直接带入页面。
"""

from __future__ import annotations

import math
import time
from typing import Any

TEMPERATURE_MIN = -20.0
TEMPERATURE_MAX = 60.0
HUMIDITY_MIN = 0.0
HUMIDITY_MAX = 100.0
TARGET_MIN = 5.0
TARGET_MAX = 40.0


class ValidationError(ValueError):
    """输入不符合接口契约。"""


def _number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValidationError(f"{field} 必须是数字")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} 必须是数字") from exc
    if not math.isfinite(number):
        raise ValidationError(f"{field} 不能是 NaN 或无穷大")
    return number


def parse_reading(payload: Any, now: float | None = None) -> dict[str, Any]:
    """校验一条遥测数据，返回可直接入库的标准化字典。"""

    if not isinstance(payload, dict):
        raise ValidationError("遥测数据必须是 JSON 对象")

    temperature = _number(payload.get("temperature"), "temperature")
    humidity = _number(payload.get("humidity"), "humidity")

    if not TEMPERATURE_MIN <= temperature <= TEMPERATURE_MAX:
        raise ValidationError(
            f"temperature 超出范围 [{TEMPERATURE_MIN:g}, {TEMPERATURE_MAX:g}]"
        )
    if not HUMIDITY_MIN <= humidity <= HUMIDITY_MAX:
        raise ValidationError(
            f"humidity 超出范围 [{HUMIDITY_MIN:g}, {HUMIDITY_MAX:g}]"
        )

    current_time = float(now if now is not None else time.time())
    raw_ts = payload.get("ts")
    if raw_ts is None:
        timestamp = current_time
    else:
        timestamp = _number(raw_ts, "ts")
        # 允许设备时钟小幅漂移，但拒绝明显来自错误时钟的数据。
        if timestamp > current_time + 300:
            raise ValidationError("ts 不能晚于服务器时间 5 分钟以上")
        if timestamp < current_time - 86400 * 7:
            raise ValidationError("ts 过期超过 7 天")

    device_id = str(payload.get("device_id") or "esp32-01").strip()
    if not device_id or len(device_id) > 64:
        raise ValidationError("device_id 长度必须在 1~64 之间")

    seq = payload.get("seq")
    if seq is not None:
        if isinstance(seq, bool) or not isinstance(seq, (int, float)):
            raise ValidationError("seq 必须是整数")
        seq = int(seq)
        if seq < 0:
            raise ValidationError("seq 不能为负数")

    return {
        "temperature": round(temperature, 2),
        "humidity": round(humidity, 1),
        "device_id": device_id,
        "seq": seq,
        "ts": timestamp,
    }


def parse_target(payload: Any) -> float:
    """校验目标温度；支持 ``{"target_temperature": 24}`` 或直接数字。"""

    if isinstance(payload, dict):
        if "target_temperature" not in payload:
            raise ValidationError("缺少字段 target_temperature")
        raw = payload["target_temperature"]
    else:
        raw = payload

    target = _number(raw, "target_temperature")
    if not TARGET_MIN <= target <= TARGET_MAX:
        raise ValidationError(
            f"target_temperature 超出范围 [{TARGET_MIN:g}, {TARGET_MAX:g}]"
        )
    return round(target, 1)
