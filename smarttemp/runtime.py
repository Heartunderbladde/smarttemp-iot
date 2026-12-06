"""应用运行时：按配置启动模拟器或 MQTT 桥接，并统一暴露状态。"""

from __future__ import annotations

import atexit
import logging
import threading
import time
from typing import Any

from flask import Flask

from .db import Store
from .services.mqtt_worker import MqttWorker
from .services.simulator import ThermalSimulator

logger = logging.getLogger(__name__)


class Runtime:
    def __init__(self, app: Flask, store: Store):
        self.app = app
        self.store = store
        self.config = app.config
        self.demo = bool(self.config.get("DEMO_MODE"))
        self.mqtt_enabled = bool(self.config.get("MQTT_ENABLED"))
        self.simulator: ThermalSimulator | None = None
        self.mqtt: MqttWorker | None = None
        self._started = False
        self._lock = threading.Lock()

        if self.demo:
            self.simulator = ThermalSimulator(
                store,
                interval=int(self.config.get("SAMPLE_INTERVAL", 3)),
                hysteresis=float(self.config.get("CONTROL_HYSTERESIS", 0.5)),
            )
        if self.mqtt_enabled:
            self.mqtt = MqttWorker(store, self.config)

    def start(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True

        self.store.purge_before(
            time.time() - int(self.config.get("RETENTION_DAYS", 14)) * 86400
        )
        self.store.add_event(
            level="info",
            code="app_started",
            message="SmartTemp 服务启动",
            detail={
                "mode": "demo" if self.demo else ("mqtt" if self.mqtt_enabled else "http"),
                "version": self.config.get("APP_VERSION"),
            },
        )
        if self.simulator:
            self.simulator.start()
            logger.info("演示模拟器已启动")
        if self.mqtt:
            self.mqtt.start()
            logger.info("MQTT 桥接已启动")
        atexit.register(self.stop)

    def stop(self) -> None:
        if self.simulator:
            self.simulator.stop()
        if self.mqtt:
            self.mqtt.stop()

    def publish_target(
        self, target: float, request_id: str | None = None
    ) -> tuple[bool, str]:
        if self.mqtt:
            return self.mqtt.publish_target(target, request_id)
        if self.demo:
            return False, "演示模式：目标值已写入本地数据库，模拟设备将在下一周期响应"
        return False, "未启用 MQTT：目标值已保存，接入设备后需通过命令主题下发"

    def status(self) -> dict[str, Any]:
        status: dict[str, Any] = {
            "demo": self.demo,
            "mqtt_enabled": self.mqtt_enabled,
            "mqtt_connected": False,
            "simulator_running": bool(
                self.simulator and self.simulator.is_running
            ),
        }
        if self.mqtt:
            status.update(self.mqtt.status())
        return status
