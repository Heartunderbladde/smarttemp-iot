"""REST + SSE API。

约定：
- 成功返回 JSON 对象；失败返回 ``{"error": {"code": "...", "message": "..."}}``。
- 时间字段同时给 Unix 秒 ``ts`` 与 ISO 8601 ``timestamp``，前端不需要猜时区。
- 控制类接口可通过 ``CONTROL_TOKEN`` 保护；未配置时便于课堂演示。
"""

from __future__ import annotations

import csv
import hmac
import io
import json
import time
import uuid
from typing import Any, Iterator

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    request,
    stream_with_context,
)
from werkzeug.exceptions import HTTPException

from .services.snapshot import build_snapshot, iso_time
from .services.validation import (
    ValidationError,
    parse_reading,
    parse_target,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")

ALLOWED_HOURS = {1, 6, 24}


def _store():
    return current_app.extensions["store"]


def _runtime():
    return current_app.extensions.get("runtime")


def _error(code: str, message: str, status: int = 400):
    return jsonify({"error": {"code": code, "message": message}}), status


def _hours() -> int:
    raw = request.args.get("hours", "1")
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError("hours 必须是 1、6 或 24") from exc
    if value not in ALLOWED_HOURS:
        raise ValidationError("hours 必须是 1、6 或 24")
    return value


def _limit(default: int, maximum: int) -> int:
    raw = request.args.get("limit", str(default))
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError("limit 必须是整数") from exc
    if value < 1:
        raise ValidationError("limit 必须大于 0")
    return min(maximum, value)


def _snapshot(hours: int | None = None) -> dict[str, Any]:
    runtime = _runtime()
    return build_snapshot(
        _store(),
        current_app.config,
        hours or _hours(),
        runtime.status() if runtime else None,
    )


def _require_control_token() -> Response | None:
    token = current_app.config.get("CONTROL_TOKEN") or ""
    if not token:
        return None
    supplied = request.headers.get("X-Control-Token", "")
    if not hmac.compare_digest(str(supplied), str(token)):
        return _error("unauthorized", "缺少或错误的 X-Control-Token", 401)
    return None


@api_bp.errorhandler(ValidationError)
def handle_validation_error(exc: ValidationError):
    return _error("validation_error", str(exc), 422)


@api_bp.errorhandler(HTTPException)
def handle_http_error(exc: HTTPException):
    return _error(exc.name.lower().replace(" ", "_"), exc.description or "", exc.code or 500)


@api_bp.get("/health")
def health():
    store = _store()
    db_ok = store.check()
    runtime = _runtime()
    payload = {
        "status": "ok" if db_ok else "degraded",
        "version": current_app.config.get("APP_VERSION"),
        "time": iso_time(time.time()),
        "uptime_seconds": round(
            time.time() - float(current_app.config.get("START_TIME", time.time())), 1
        ),
        "database": "ok" if db_ok else "error",
        "runtime": runtime.status() if runtime else {},
    }
    return jsonify(payload), (200 if db_ok else 503)


@api_bp.get("/snapshot")
def snapshot():
    return jsonify(_snapshot())


@api_bp.get("/history")
def history():
    hours = _hours()
    store = _store()
    now = time.time()
    limit = _limit(500, 2000)
    rows = store.readings_since(now - hours * 3600, limit=limit)
    points = [
        {
            "ts": round(float(row["ts"]), 3),
            "timestamp": iso_time(row["ts"]),
            "temperature": round(float(row["temperature"]), 1),
            "humidity": round(float(row["humidity"]), 1),
            "device_id": row["device_id"],
            "source": row["source"],
        }
        for row in rows
    ]
    return jsonify(
        {
            "hours": hours,
            "count": len(points),
            "stats": store.stats_since(now - hours * 3600),
            "points": points,
        }
    )


@api_bp.get("/events")
def events():
    limit = _limit(20, 100)
    rows = _store().recent_events(limit=limit)
    events = []
    for row in rows:
        detail = None
        if row.get("detail"):
            try:
                detail = json.loads(row["detail"])
            except (TypeError, ValueError):
                detail = {"raw": row["detail"]}
        events.append(
            {
                "id": row["id"],
                "ts": round(float(row["ts"]), 3),
                "timestamp": iso_time(row["ts"]),
                "level": row["level"],
                "code": row["code"],
                "message": row["message"],
                "detail": detail,
            }
        )
    return jsonify({"count": len(events), "events": events})


@api_bp.post("/target")
def set_target():
    unauthorized = _require_control_token()
    if unauthorized:
        return unauthorized

    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError("请求体必须是 JSON，例如 {\"target_temperature\": 24.0}")
    target = parse_target(payload)
    request_id = uuid.uuid4().hex[:12]
    runtime = _runtime()
    published, message = (
        runtime.publish_target(target, request_id)
        if runtime
        else (False, "运行时未初始化，仅保存目标值")
    )
    command = _store().set_target(
        target,
        source="api",
        request_id=request_id,
        published=published,
    )
    _store().add_event(
        level="success" if published else "info",
        code="target_changed",
        message=f"目标温度已更新为 {target:.1f}℃",
        detail={
            "target_temperature": target,
            "published": published,
            "request_id": request_id,
            "note": message,
        },
    )
    return jsonify(
        {
            "ok": True,
            "target": target,
            "published": published,
            "message": message,
            "command": {
                "id": command["id"],
                "request_id": request_id,
                "published": bool(command["published"]),
            },
            "snapshot": _snapshot(),
        }
    )


@api_bp.post("/telemetry")
def telemetry():
    """HTTP 上报通道，作为 MQTT 不可用时的降级方案。"""

    unauthorized = _require_control_token()
    if unauthorized:
        return unauthorized

    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError("请求体必须是 JSON")
    reading = parse_reading(payload)
    row = _store().add_reading(
        temperature=reading["temperature"],
        humidity=reading["humidity"],
        device_id=reading["device_id"],
        source="http",
        seq=reading["seq"],
        ts=reading["ts"],
    )
    from .services.control import decide

    decision = decide(reading["temperature"], _store().get_target())
    return (
        jsonify(
            {
                "ok": True,
                "reading_id": row["id"],
                "received_at": iso_time(row["ts"]),
                "control": decision.to_dict(),
            }
        ),
        201,
    )


@api_bp.get("/readings.csv")
def readings_csv():
    hours = _hours()
    rows = _store().readings_since(time.time() - hours * 3600, limit=10000)
    buffer = io.StringIO()
    buffer.write("\ufeff")  # 让 Excel 正确识别 UTF-8 中文
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["时间(ISO8601)", "温度(℃)", "湿度(%)", "设备", "来源"])
    for row in rows:
        writer.writerow(
            [
                iso_time(row["ts"]),
                f"{float(row['temperature']):.1f}",
                f"{float(row['humidity']):.1f}",
                row["device_id"],
                row["source"],
            ]
        )
    response = Response(buffer.getvalue(), mimetype="text/csv; charset=utf-8")
    response.headers["Content-Disposition"] = (
        f"attachment; filename=smarttemp-{hours}h.csv"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@api_bp.get("/stream")
def stream():
    """SSE 推送：有变化时推快照，无变化时每 2 秒发心跳。"""

    hours = _hours()
    store = _store()
    runtime = _runtime()

    def generate() -> Iterator[str]:
        last_signature: tuple[Any, ...] | None = None
        last_push = 0.0
        yield "retry: 3000\n\n"
        while True:
            try:
                snap = build_snapshot(
                    store,
                    current_app.config,
                    hours,
                    runtime.status() if runtime else None,
                )
                latest = snap.get("current") or {}
                event_head = (snap.get("events") or [{}])[0]
                signature = (
                    latest.get("id"),
                    snap["target"]["value"],
                    event_head.get("id"),
                )
                # 即使没有新读数，也每 10 秒重发一次，让在线状态/运行时长能刷新。
                stale = time.monotonic() - last_push >= 10
                if signature != last_signature or stale:
                    last_signature = signature
                    last_push = time.monotonic()
                    yield f"data: {json.dumps(snap, ensure_ascii=False)}\n\n"
                else:
                    yield ": keep-alive\n\n"
                time.sleep(2)
            except GeneratorExit:
                break
            except Exception as exc:  # 后台推送不能把整个服务打挂
                current_app.logger.exception("SSE 生成失败")
                yield (
                    "event: error\n"
                    f"data: {json.dumps({'message': str(exc)}, ensure_ascii=False)}\n\n"
                )
                time.sleep(5)

    response = Response(stream_with_context(generate()), mimetype="text/event-stream")
    response.headers["Cache-Control"] = "no-cache, no-store"
    response.headers["X-Accel-Buffering"] = "no"
    response.headers["Connection"] = "keep-alive"
    return response
