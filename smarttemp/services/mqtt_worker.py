"""MQTT 服务端桥接。

主题契约（与课程讲义一致）：
    设备 → 服务端  <prefix>/get_temperature   {"temperature": 26.4, "humidity": 58}
    服务端 → 设备  <prefix>/set_temperature   {"target_temperature": 24.0}
    设备 → 服务端  <prefix>/status             {"status": "online"}

生产环境可把 ``MQTT_ENABLED=true`` 指向 EMQX / Mosquitto；
``<prefix>`` 由 ``MQTT_TOPIC_PREFIX`` 配置，默认 ``sc104/0000``。
"""

from __future__ import annotations

import json
import logging
import threading
import time
from typing import Any

from ..db import Store
from .validation import ValidationError, parse_reading

logger = logging.getLogger(__name__)


class MqttWorker:
    """封装 paho-mqtt 客户端，隔离网络细节，便于替换 Broker。"""

    def __init__(self, store: Store, config: dict[str, Any]):
        self.store = store
        self.config = config
        self.prefix = str(config.get("MQTT_TOPIC_PREFIX", "sc104/0000")).rstrip("/")
        self.telemetry_topic = f"{self.prefix}/get_temperature"
        self.command_topic = f"{self.prefix}/set_temperature"
        self.status_topic = f"{self.prefix}/status"
        # 服务端自己的状态用独立主题，不能和设备 LWT 抢同一个 retained 主题。
        self.server_status_topic = f"{self.prefix}/server_status"
        self.client = None
        self.connected = False
        self.last_error: str | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        try:
            import paho.mqtt.client as mqtt
        except ImportError:
            self.last_error = "paho-mqtt 未安装，MQTT 功能不可用"
            logger.warning(self.last_error)
            return

        client_id = str(self.config.get("MQTT_CLIENT_ID", "smarttemp-server"))
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=client_id,
            clean_session=True,
        )
        username = self.config.get("MQTT_USERNAME")
        if username:
            self.client.username_pw_set(username, self.config.get("MQTT_PASSWORD") or None)
        if self.config.get("MQTT_TLS"):
            self.client.tls_set()

        self.client.will_set(
            self.server_status_topic,
            json.dumps({"status": "offline", "role": "server"}),
            qos=1,
            retain=True,
        )
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

        try:
            self.client.connect_async(
                str(self.config.get("MQTT_HOST", "broker.emqx.io")),
                int(self.config.get("MQTT_PORT", 1883)),
                keepalive=30,
            )
            self.client.loop_start()
            self.store.add_event(
                level="info",
                code="mqtt_connecting",
                message="正在连接 MQTT Broker",
                detail={
                    "host": self.config.get("MQTT_HOST"),
                    "port": self.config.get("MQTT_PORT"),
                    "prefix": self.prefix,
                },
            )
        except Exception as exc:
            self.last_error = str(exc)
            self.store.add_event(
                level="error",
                code="mqtt_connect_error",
                message="MQTT 连接失败，系统继续提供 Web 服务",
                detail={"error": str(exc)},
            )

    # ---------------------------------------------------------------- callbacks
    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        if reason_code == 0:
            self.connected = True
            self.last_error = None
            client.subscribe([(self.telemetry_topic, 1), (self.status_topic, 1)])
            client.publish(
                self.server_status_topic,
                json.dumps({"status": "online", "role": "server"}),
                qos=1,
                retain=True,
            )
            self.store.add_event(
                level="success",
                code="mqtt_connected",
                message="MQTT Broker 连接成功，已订阅遥测主题",
                detail={"topic": self.telemetry_topic},
            )
        else:
            self.connected = False
            self.last_error = f"CONNACK {reason_code}"
            self.store.add_event(
                level="error",
                code="mqtt_rejected",
                message="MQTT Broker 拒绝连接",
                detail={"reason": str(reason_code)},
            )

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        self.connected = False
        if reason_code != 0:
            self.last_error = f"disconnect {reason_code}"
            self.store.add_event(
                level="warning",
                code="mqtt_disconnected",
                message="MQTT 连接断开，paho 将自动重连",
                detail={"reason": str(reason_code)},
            )

    def _on_message(self, client, userdata, message):
        try:
            payload = json.loads(message.payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.store.add_event(
                level="warning",
                code="mqtt_bad_json",
                message="收到无法解析的 MQTT 消息",
                detail={"topic": message.topic},
            )
            return

        if message.topic == self.status_topic:
            status = payload.get("status") if isinstance(payload, dict) else "unknown"
            self.store.add_event(
                level="info",
                code="device_status",
                message=f"设备状态上报：{status}",
                detail=payload if isinstance(payload, dict) else None,
            )
            return

        if message.topic != self.telemetry_topic:
            return

        try:
            reading = parse_reading(payload)
        except ValidationError as exc:
            self.store.add_event(
                level="warning",
                code="mqtt_invalid_reading",
                message=f"丢弃非法遥测数据：{exc}",
                detail={"topic": message.topic},
            )
            return

        self.store.add_reading(
            temperature=reading["temperature"],
            humidity=reading["humidity"],
            device_id=reading["device_id"],
            source="mqtt",
            seq=reading["seq"],
            ts=reading["ts"],
        )
        # 不按每条数据写事件：5 秒一条会在一天内产生 1.7 万条事件，页面和数据库都会被刷爆。
        # 温控状态切换由 Runtime/控制侧按需记录，数据本身在 readings 表可查。

    # ---------------------------------------------------------------- commands
    def publish_target(
        self, target: float, request_id: str | None = None
    ) -> tuple[bool, str]:
        if not self.connected or self.client is None:
            return False, "MQTT 未连接，目标温度已保存，设备上线后需重新下发"
        payload = {
            "target_temperature": round(float(target), 1),
            "request_id": request_id,
            "issued_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        with self._lock:
            info = self.client.publish(
                self.command_topic,
                json.dumps(payload, ensure_ascii=False),
                qos=1,
                retain=True,
            )
        if info.rc != 0:
            return False, f"MQTT 发布失败（rc={info.rc}）"
        return True, "命令已发布到设备"

    def status(self) -> dict[str, Any]:
        return {
            "mqtt_enabled": True,
            "mqtt_connected": self.connected,
            "mqtt_error": self.last_error,
            "mqtt_telemetry_topic": self.telemetry_topic,
            "mqtt_command_topic": self.command_topic,
        }

    def stop(self) -> None:
        if self.client is None:
            return
        try:
            if self.connected:
                self.client.publish(
                    self.server_status_topic,
                    json.dumps({"status": "offline", "role": "server"}),
                    qos=1,
                    retain=True,
                )
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            logger.exception("关闭 MQTT 客户端时出错")
        finally:
            self.connected = False
