"""演示模式热力学模拟器。

没有硬件时，系统仍要能完整演示「采集 → 传输 → 存储 → 控制 → 展示」。
模拟器不是随机数：室温向环境温度缓慢漂移，制冷/加热把温度拉向目标，
再叠加少量噪声，因此曲线和温控状态变化是连贯、可解释的。
"""

from __future__ import annotations

import math
import random
import threading
import time
from typing import Any

from ..db import Store
from .control import decide


class ThermalSimulator:
    """在后台线程中按固定间隔写入模拟读数。"""

    def __init__(
        self,
        store: Store,
        interval: int = 3,
        hysteresis: float = 0.5,
        seed: int | None = 20261207,
        ambient: float = 27.8,
    ):
        self.store = store
        self.interval = max(1, int(interval))
        self.hysteresis = float(hysteresis)
        self.ambient = float(ambient)
        self.random = random.Random(seed)
        self.temperature = 26.4
        self.humidity = 58.0
        self._last_action = "unknown"
        self._last_hvac_event_at = 0.0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._restore_from_latest()

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def _restore_from_latest(self) -> None:
        latest = self.store.latest_reading()
        if not latest:
            return
        # 只承接 10 分钟内的读数，避免重启后从很旧的状态继续。
        if time.time() - float(latest["ts"]) <= 600:
            self.temperature = float(latest["temperature"])
            self.humidity = float(latest["humidity"])

    def step(self) -> dict[str, Any]:
        """推进一个采样周期并写入数据库，返回本次读数与决策。"""

        with self._lock:
            target = self.store.get_target()
            decision = decide(self.temperature, target, self.hysteresis)

            if decision.action == "cooling":
                pull = 0.12
            elif decision.action == "heating":
                pull = 0.14
            else:
                pull = 0.0

            # 执行器把温度拉向目标；环境温度始终在把温度拉回 ambient。
            drift = (self.ambient - self.temperature) * 0.025
            control_effect = (target - self.temperature) * pull
            noise = self.random.gauss(0, 0.06)
            self.temperature += drift + control_effect + noise
            self.temperature = max(12.0, min(38.0, self.temperature))

            # 湿度与温度弱相关，并围绕 58% 缓慢波动。
            self.humidity += (58.0 - self.humidity) * 0.04
            self.humidity -= (self.temperature - 24.0) * 0.06
            self.humidity += self.random.gauss(0, 0.35)
            self.humidity = max(25.0, min(85.0, self.humidity))

            reading = self.store.add_reading(
                temperature=round(self.temperature, 1),
                humidity=round(self.humidity, 1),
                device_id="esp32-s3-demo",
                source="demo",
            )

            if decision.action != self._last_action:
                now = time.time()
                # 温控在目标附近会周期性切换，事件做 3 分钟节流，避免刷屏。
                if (
                    self._last_action != "unknown"
                    and now - self._last_hvac_event_at >= 180
                ):
                    level = "success" if decision.action == "idle" else "info"
                    self.store.add_event(
                        level=level,
                        code=f"hvac_{decision.action}",
                        message=f"温控状态切换为「{decision.label}」",
                        detail={
                            "temperature": round(self.temperature, 1),
                            "target": target,
                            "reason": decision.reason,
                            "throttled": True,
                        },
                    )
                    self._last_hvac_event_at = now
                self._last_action = decision.action

            return {"reading": reading, "control": decision.to_dict()}

    def _run(self) -> None:
        self.store.add_event(
            level="info",
            code="demo_started",
            message="演示模式已启动，模拟设备开始上报数据",
            detail={"interval_seconds": self.interval, "ambient": self.ambient},
        )
        while not self._stop.is_set():
            started = time.monotonic()
            try:
                self.step()
            except Exception as exc:  # 后台线程不能静默退出
                self.store.add_event(
                    level="error",
                    code="demo_loop_error",
                    message="模拟采样失败，将在下一周期重试",
                    detail={"error": str(exc)},
                )
            elapsed = time.monotonic() - started
            self._stop.wait(max(0.2, self.interval - elapsed))

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._run, name="smarttemp-simulator", daemon=True
        )
        self._thread.start()

    def stop(self, timeout: float = 3.0) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=timeout)


def seed_demo_history(store: Store, config: dict[str, Any], minutes: int = 90) -> int:
    """为首次启动生成一段平滑的历史曲线，保证图表开箱即有内容。"""

    if store.count_readings() > 0:
        return 0

    now = time.time()
    interval = 60
    target = store.get_target(float(config.get("TARGET_DEFAULT", 24.0)))
    count = max(12, int(minutes * 60 / interval))
    inserted = 0
    for index in range(count, 0, -1):
        ts = now - index * interval
        phase = (count - index) / max(1, count - 1)
        # 一段缓慢升温再回落的曲线，最后自然接近目标温度。
        temperature = 24.6 + 1.8 * math.sin(phase * math.pi * 2.1) + 0.7 * phase
        humidity = 60.5 - 3.2 * math.sin(phase * math.pi * 1.7) + 0.4 * math.cos(phase * 9)
        store.add_reading(
            temperature=round(temperature, 1),
            humidity=round(humidity, 1),
            device_id="esp32-s3-demo",
            source="demo",
            ts=ts,
        )
        inserted += 1

    store.add_event(
        level="info",
        code="demo_seeded",
        message=f"已生成 {inserted} 条演示历史数据",
        detail={"minutes": minutes, "target": target},
        ts=now - minutes * 60,
    )
    return inserted
