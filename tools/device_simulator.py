"""无硬件联调：模拟一块 ESP32-S3 发布遥测、订阅目标温度。

用法：
    python tools/device_simulator.py --once
    python tools/device_simulator.py --interval 3
    python tools/device_simulator.py --host 127.0.0.1 --prefix sc104/0000

它会发布 retained 的 online 状态和 Last Will offline，与固件行为一致。
"""

from __future__ import annotations

import argparse
import json
import os
import random
import signal
import sys
import threading
import time
from typing import Any

try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("缺少 paho-mqtt，请先执行：pip install -r requirements.txt", file=sys.stderr)
    raise SystemExit(1)


class DeviceSimulator:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.prefix = args.prefix.rstrip("/")
        self.telemetry_topic = f"{self.prefix}/get_temperature"
        self.command_topic = f"{self.prefix}/set_temperature"
        self.status_topic = f"{self.prefix}/status"
        self.temperature = 26.4
        self.humidity = 58.0
        self.target = 24.0
        self.ambient = 27.8
        self.sequence = 0
        self.running = True
        self.lock = threading.Lock()
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=args.client_id,
            clean_session=True,
        )
        if args.username:
            self.client.username_pw_set(args.username, args.password or None)
        self.client.will_set(
            self.status_topic,
            json.dumps({"status": "offline", "device_id": args.device_id}),
            qos=1,
            retain=True,
        )
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = lambda *args, **kwargs: print("[device] MQTT 断开")

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        if reason_code != 0:
            print(f"[device] 连接失败：{reason_code}")
            return
        print(f"[device] 已连接 {self.args.host}:{self.args.port}，主题 {self.prefix}")
        client.subscribe(self.command_topic, qos=1)
        client.publish(
            self.status_topic,
            json.dumps({"status": "online", "device_id": self.args.device_id}),
            qos=1,
            retain=True,
        )

    def _on_message(self, client, userdata, message):
        try:
            payload = json.loads(message.payload.decode("utf-8"))
            target = float(payload["target_temperature"])
            if not 5 <= target <= 40:
                raise ValueError("目标温度越界")
            with self.lock:
                self.target = round(target, 1)
            print(f"[device] 收到目标温度 {self.target:.1f}°C")
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            print(f"[device] 忽略非法命令：{exc}")

    def step(self) -> dict[str, Any]:
        with self.lock:
            target = self.target
        delta = self.temperature - target
        if delta > 0.5:
            action = "cooling"
            pull = 0.12
        elif delta < -0.5:
            action = "heating"
            pull = 0.14
        else:
            action = "idle"
            pull = 0.0

        self.temperature += (self.ambient - self.temperature) * 0.025
        self.temperature += (target - self.temperature) * pull
        self.temperature += random.gauss(0, 0.06)
        self.temperature = max(12.0, min(38.0, self.temperature))
        self.humidity += (58.0 - self.humidity) * 0.04
        self.humidity += random.gauss(0, 0.3)
        self.humidity = max(25.0, min(85.0, self.humidity))
        self.sequence += 1
        return {
            "temperature": round(self.temperature, 1),
            "humidity": round(self.humidity, 1),
            "device_id": self.args.device_id,
            "seq": self.sequence,
        }

    def run(self) -> None:
        self.client.connect(self.args.host, self.args.port, keepalive=30)
        self.client.loop_start()
        try:
            while self.running:
                payload = self.step()
                self.client.publish(
                    self.telemetry_topic,
                    json.dumps(payload, ensure_ascii=False),
                    qos=1,
                )
                print(
                    f"[device] T={payload['temperature']:.1f}°C "
                    f"H={payload['humidity']:.0f}% seq={payload['seq']}"
                )
                if self.args.once:
                    break
                time.sleep(self.args.interval)
        finally:
            self.client.publish(
                self.status_topic,
                json.dumps({"status": "offline", "device_id": self.args.device_id}),
                qos=1,
                retain=True,
            )
            time.sleep(0.2)
            self.client.loop_stop()
            self.client.disconnect()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SmartTemp 设备模拟器")
    parser.add_argument("--host", default=os.getenv("MQTT_HOST", "broker.emqx.io"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MQTT_PORT", "1883")))
    parser.add_argument("--prefix", default=os.getenv("MQTT_TOPIC_PREFIX", "sc104/0000"))
    parser.add_argument("--device-id", default=os.getenv("DEVICE_ID", "esp32-s3-sim"))
    parser.add_argument("--client-id", default="smarttemp-device-sim")
    parser.add_argument("--username", default=os.getenv("MQTT_USERNAME", ""))
    parser.add_argument("--password", default=os.getenv("MQTT_PASSWORD", ""))
    parser.add_argument("--interval", type=float, default=3.0)
    parser.add_argument("--once", action="store_true", help="只发布一条后退出")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    simulator = DeviceSimulator(args)

    def stop(_signum, _frame):
        simulator.running = False

    signal.signal(signal.SIGINT, stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, stop)
    simulator.run()


if __name__ == "__main__":
    main()
