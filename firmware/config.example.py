# ---------------------------------------------------------------------------
# SmartTemp ESP32-S3 配置模板
# 复制本文件为 config.py 后再填写；config.py 已被 .gitignore 排除。
# ---------------------------------------------------------------------------

WIFI_SSID = "your-wifi-ssid"
WIFI_PASSWORD = "your-wifi-password"

# MQTT Broker：课堂可使用 broker.emqx.io:1883；也可换成本机 Mosquitto。
MQTT_HOST = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_USERNAME = ""
MQTT_PASSWORD = ""
MQTT_TLS = False

# 课程约定：sc104/学号后4位。必须与服务端 MQTT_TOPIC_PREFIX 完全一致。
TOPIC_PREFIX = "sc104/0000"
DEVICE_ID = "esp32-s3-01"
CLIENT_ID = "smarttemp-esp32-0000"

# 采集与控制周期（秒）。DHT11 建议不低于 2 秒，这里默认 5 秒。
SAMPLE_INTERVAL = 5
CONTROL_HYSTERESIS = 0.5
DEFAULT_TARGET = 24.0

# 接线（按实际开发板调整，务必核对引脚编号）
DHT_PIN = 4
STATUS_LED_PIN = 2
COOLER_PIN = 5      # 风扇/半导体制冷片继电器，-1 表示不接
HEATER_PIN = 6      # 加热片继电器，-1 表示不接
RELAY_ACTIVE_LOW = False

# SSD1306 OLED（可选）。没有屏幕时设为 False。
OLED_ENABLED = True
OLED_SDA_PIN = 8
OLED_SCL_PIN = 9
OLED_ADDR = 0x3C
