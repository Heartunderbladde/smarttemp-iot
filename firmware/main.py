"""SmartTemp ESP32-S3 固件（MicroPython）。

数据流：
    DHT11 → ESP32-S3 → MQTT get_temperature → Flask → SQLite → Web
    Web → Flask → MQTT set_temperature → ESP32-S3 → 继电器/OLED

设计要点：
- 断网自动重连；MQTT 掉线不影响本地采集与温控；
- 目标温度持久化到 target.json，重启后不丢失；
- 使用 MQTT Last Will 标记设备离线；
- OLED 为可选外设，没有屏幕也能运行。

上传：将本目录全部文件上传到 ESP32-S3 根目录，复制 config.example.py
为 config.py 并填写 WiFi / Broker，复位运行。
"""

import json
import time

import network
from machine import Pin
from umqtt.simple import MQTTClient

try:
    from config import (
        WIFI_SSID, WIFI_PASSWORD, MQTT_HOST, MQTT_PORT, MQTT_USERNAME,
        MQTT_PASSWORD, MQTT_TLS, TOPIC_PREFIX, DEVICE_ID, CLIENT_ID,
        SAMPLE_INTERVAL, CONTROL_HYSTERESIS, DEFAULT_TARGET, DHT_PIN,
        STATUS_LED_PIN, COOLER_PIN, HEATER_PIN, RELAY_ACTIVE_LOW,
        OLED_ENABLED, OLED_SDA_PIN, OLED_SCL_PIN, OLED_ADDR,
    )
except ImportError:
    raise SystemExit("缺少 config.py，请复制 config.example.py 并填写配置")

from dht import DHT11

TOPIC_TELEMETRY = TOPIC_PREFIX + "/get_temperature"
TOPIC_COMMAND = TOPIC_PREFIX + "/set_temperature"
TOPIC_STATUS = TOPIC_PREFIX + "/status"

led = Pin(STATUS_LED_PIN, Pin.OUT) if STATUS_LED_PIN >= 0 else None
sensor = DHT11(Pin(DHT_PIN))
cooler = Pin(COOLER_PIN, Pin.OUT) if COOLER_PIN >= 0 else None
heater = Pin(HEATER_PIN, Pin.OUT) if HEATER_PIN >= 0 else None
oled = None
target_temperature = DEFAULT_TARGET
sequence = 0
mqtt_client = None


def log(message):
    print("[SmartTemp]", message)


def relay_value(on):
    """兼容高电平/低电平触发的继电器模块。"""
    active = 1 if on else 0
    if RELAY_ACTIVE_LOW:
        return 0 if active else 1
    return active


def set_actuators(action):
    if cooler:
        cooler.value(relay_value(action == "cooling"))
    if heater:
        heater.value(relay_value(action == "heating"))


def load_target():
    try:
        with open("target.json", "r") as handle:
            value = float(json.load(handle).get("target_temperature"))
        if 5 <= value <= 40:
            return value
    except (OSError, ValueError, TypeError):
        pass
    return DEFAULT_TARGET


def save_target(value):
    try:
        with open("target.json", "w") as handle:
            json.dump({"target_temperature": value}, handle)
    except OSError as exc:
        log("保存目标温度失败: %s" % exc)


def init_oled():
    global oled
    if not OLED_ENABLED:
        return
    try:
        from machine import I2C
        import ssd1306

        i2c = I2C(0, scl=Pin(OLED_SCL_PIN), sda=Pin(OLED_SDA_PIN), freq=400000)
        oled = ssd1306.SSD1306_I2C(128, 64, i2c, addr=OLED_ADDR)
        oled.fill(0)
        oled.text("SmartTemp", 24, 4)
        oled.text("booting...", 16, 28)
        oled.show()
    except Exception as exc:  # OLED 是可选件，失败不能影响主流程
        oled = None
        log("OLED 初始化失败: %s" % exc)


def display(temperature, humidity, action, online):
    if not oled:
        return
    try:
        oled.fill(0)
        oled.text("SmartTemp", 24, 0)
        if temperature is None:
            oled.text("Sensor error", 12, 18)
        else:
            oled.text("Temp: %.1f C" % temperature, 4, 18)
            oled.text("Humi: %.0f %%" % humidity, 4, 30)
        oled.text("Target: %.1f C" % target_temperature, 4, 42)
        oled.text(("NET " if online else "OFF ") + action.upper(), 4, 54)
        oled.show()
    except Exception as exc:
        log("OLED 刷新失败: %s" % exc)


def connect_wifi(timeout=20):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        return wlan
    log("连接 WiFi: %s" % WIFI_SSID)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    started = time.time()
    while not wlan.isconnected():
        if time.time() - started > timeout:
            log("WiFi 连接超时")
            return wlan
        time.sleep(1)
    log("WiFi 已连接: %s" % wlan.ifconfig()[0])
    return wlan


def on_message(topic, payload):
    global target_temperature
    try:
        data = json.loads(payload.decode("utf-8"))
        value = float(data.get("target_temperature"))
        if not 5 <= value <= 40:
            raise ValueError("目标温度超出 5~40 范围")
        target_temperature = round(value, 1)
        save_target(target_temperature)
        log("收到目标温度: %.1f C" % target_temperature)
    except (ValueError, TypeError, UnicodeDecodeError) as exc:
        log("忽略非法命令 %r: %s" % (payload, exc))


def connect_mqtt():
    global mqtt_client
    try:
        client = MQTTClient(
            CLIENT_ID,
            MQTT_HOST,
            port=MQTT_PORT,
            user=MQTT_USERNAME or None,
            password=MQTT_PASSWORD or None,
            keepalive=30,
            ssl=MQTT_TLS,
        )
        client.set_last_will(TOPIC_STATUS, b'{"status":"offline"}', retain=True, qos=1)
        client.set_callback(on_message)
        client.connect()
        client.subscribe(TOPIC_COMMAND, qos=1)
        client.publish(
            TOPIC_STATUS,
            json.dumps({"status": "online", "device_id": DEVICE_ID}),
            retain=True,
            qos=1,
        )
        mqtt_client = client
        log("MQTT 已连接 %s:%s" % (MQTT_HOST, MQTT_PORT))
        return True
    except Exception as exc:
        mqtt_client = None
        log("MQTT 连接失败: %s" % exc)
        return False


def control_action(temperature):
    if temperature is None:
        return "idle"
    delta = temperature - target_temperature
    if delta > CONTROL_HYSTERESIS:
        return "cooling"
    if delta < -CONTROL_HYSTERESIS:
        return "heating"
    return "idle"


def read_sensor():
    for _ in range(2):
        try:
            sensor.measure()
            temperature = sensor.temperature()
            humidity = sensor.humidity()
            # DHT11 上电首次读取偶尔返回 0/0，必须丢弃，避免污染历史曲线。
            if (
                temperature is not None
                and humidity is not None
                and 0 <= temperature <= 50
                and 5 <= humidity <= 99
            ):
                return float(temperature), float(humidity)
            log("DHT11 数据越界，丢弃: T=%s H=%s" % (temperature, humidity))
        except Exception as exc:
            log("DHT11 读取失败: %s" % exc)
            time.sleep(1)
    return None, None


def publish_reading(temperature, humidity, action):
    global sequence
    sequence += 1
    payload = {
        "temperature": round(temperature, 1),
        "humidity": round(humidity, 0),
        "device_id": DEVICE_ID,
        "seq": sequence,
    }
    if mqtt_client:
        mqtt_client.publish(TOPIC_TELEMETRY, json.dumps(payload), qos=1)


def main():
    global target_temperature, mqtt_client
    target_temperature = load_target()
    init_oled()
    connect_wifi()
    connect_mqtt()
    if led:
        led.value(1)

    last_sample = time.time() - SAMPLE_INTERVAL
    last_reconnect = time.time()
    temperature = None
    humidity = None

    while True:
        now = time.time()

        # MQTT 掉线时每 10 秒重连一次；WiFi 断了先重连 WiFi。
        wlan = network.WLAN(network.STA_IF)
        if not wlan.isconnected():
            if now - last_reconnect > 10:
                connect_wifi()
                last_reconnect = now
        elif mqtt_client is None and now - last_reconnect > 10:
            connect_mqtt()
            last_reconnect = now

        if mqtt_client:
            try:
                mqtt_client.check_msg()
            except Exception as exc:
                log("MQTT 接收异常: %s" % exc)
                try:
                    mqtt_client.disconnect()
                except Exception:
                    pass
                mqtt_client = None

        if now - last_sample >= SAMPLE_INTERVAL:
            last_sample = now
            temperature, humidity = read_sensor()
            if temperature is not None:
                action = control_action(temperature)
                set_actuators(action)
                display(temperature, humidity, action, mqtt_client is not None)
                try:
                    publish_reading(temperature, humidity, action)
                except Exception as exc:
                    log("上报失败: %s" % exc)
                    mqtt_client = None
                log("T=%.1fC H=%.0f%% target=%.1f action=%s"
                    % (temperature, humidity, target_temperature, action))
            else:
                display(None, 0, "sensor error", mqtt_client is not None)

        if led:
            # 心跳灯：联网慢闪，离线快闪。
            period = 2.0 if mqtt_client else 0.4
            led.value(1 if (time.time() % period) < period / 2 else 0)

        time.sleep(0.1)


if __name__ == "__main__":
    main()
