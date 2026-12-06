"""把数据库、配置、运行时状态组装成前端可直接消费的快照。"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any

from ..db import Store
from .control import decide
from .trend import analyze_trend, estimate_eta_text

RANGE_LIMITS = {1: 180, 6: 240, 24: 288}


def iso_time(ts: float | None) -> str | None:
    if ts is None:
        return None
    return (
        datetime.fromtimestamp(float(ts), tz=timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )


def _serialize_reading(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if not row:
        return None
    return {
        "id": row["id"],
        "ts": round(float(row["ts"]), 3),
        "timestamp": iso_time(row["ts"]),
        "temperature": round(float(row["temperature"]), 1),
        "humidity": round(float(row["humidity"]), 1),
        "device_id": row["device_id"],
        "source": row["source"],
        "seq": row.get("seq"),
    }


def _serialize_event(row: dict[str, Any]) -> dict[str, Any]:
    detail = None
    if row.get("detail"):
        try:
            detail = json.loads(row["detail"])
        except (TypeError, ValueError):
            detail = {"raw": row["detail"]}
    return {
        "id": row["id"],
        "ts": round(float(row["ts"]), 3),
        "timestamp": iso_time(row["ts"]),
        "level": row["level"],
        "code": row["code"],
        "message": row["message"],
        "detail": detail,
    }


def build_snapshot(
    store: Store,
    config: dict[str, Any],
    hours: int = 1,
    runtime_status: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """构建一次完整页面快照。

    ``hours`` 只接受 1/6/24，非法值在 API 层已经拦截；这里再兜底一次。
    """

    hours = hours if hours in RANGE_LIMITS else 1
    now = time.time()
    latest_row = store.latest_reading()
    latest = _serialize_reading(latest_row)
    target = store.get_target(float(config.get("TARGET_DEFAULT", 24.0)))
    last_command = store.last_command()

    temperature = latest["temperature"] if latest else None
    control = decide(
        temperature,
        target,
        float(config.get("CONTROL_HYSTERESIS", 0.5)),
    )

    history_rows = store.readings_window(
        now - hours * 3600, now, limit=RANGE_LIMITS[hours]
    )
    history = [_serialize_reading(row) for row in history_rows]
    stats = store.stats_since(now - 24 * 3600)
    events = [_serialize_event(row) for row in store.recent_events(12)]

    trend_rows = store.readings_since(now - 1800, limit=60)
    trend = analyze_trend(trend_rows, target, now)
    trend["eta_text"] = estimate_eta_text(trend)

    age_seconds = round(now - latest["ts"], 1) if latest else None
    stale_after = int(config.get("STALE_AFTER", 20))
    demo_mode = bool(config.get("DEMO_MODE", False))
    if demo_mode:
        online = latest is not None
    else:
        online = bool(latest and age_seconds is not None and age_seconds <= stale_after)

    device = {
        "id": latest["device_id"] if latest else "esp32-01",
        "online": online,
        "last_seen": latest["timestamp"] if latest else None,
        "age_seconds": age_seconds,
        "stale_after": stale_after,
        "source": latest["source"] if latest else None,
    }

    runtime_status = runtime_status or {}
    if demo_mode:
        mode = "demo"
    elif config.get("MQTT_ENABLED"):
        mode = "mqtt"
    else:
        mode = "http"
    system = {
        "mode": mode,
        "demo": demo_mode,
        "mqtt_enabled": bool(config.get("MQTT_ENABLED", False)),
        "mqtt_connected": bool(runtime_status.get("mqtt_connected", False)),
        "mqtt_broker": (
            f"{config.get('MQTT_HOST')}:{config.get('MQTT_PORT')}"
            if config.get("MQTT_ENABLED")
            else None
        ),
        "topic_prefix": config.get("MQTT_TOPIC_PREFIX"),
        "db_ok": store.check(),
        "version": config.get("APP_VERSION", "dev"),
        "uptime_seconds": round(now - float(config.get("START_TIME", now)), 1),
        "sample_interval": int(config.get("SAMPLE_INTERVAL", 3)),
        "retention_days": int(config.get("RETENTION_DAYS", 14)),
    }

    target_info = {
        "value": round(target, 1),
        "updated_at": iso_time(last_command["ts"]) if last_command else None,
        "source": last_command["source"] if last_command else "default",
        "request_id": last_command.get("request_id") if last_command else None,
    }

    return {
        "generated_at": iso_time(now),
        "now": round(now, 3),
        "range_hours": hours,
        "current": latest,
        "target": target_info,
        "control": control.to_dict(),
        "trend": trend,
        "stats": stats,
        "history": {
            "hours": hours,
            "points": history,
        },
        "events": events,
        "device": device,
        "system": system,
    }
