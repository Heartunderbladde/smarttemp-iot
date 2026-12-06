# ESP32-S3 固件说明

本目录是 SmartTemp 的硬件端代码，运行于 **MicroPython + ESP32-S3**。没有硬件时，用
`tools/device_simulator.py` 模拟同一套 MQTT 协议即可完成演示。

## 1. 硬件清单与接线

| 器件 | 引脚 | 说明 |
|---|---|---|
| DHT11 VCC | 3V3 | 3.3V 供电 |
| DHT11 GND | GND | 共地 |
| DHT11 DATA | GPIO4 | 建议 10kΩ 上拉；裸传感器需 10k |
| SSD1306 SDA | GPIO8 | 可选，I2C0 |
| SSD1306 SCL | GPIO9 | 可选，I2C0 |
| 风扇/制冷继电器 IN | GPIO5 | 可选；高电平触发，按模块修改 `RELAY_ACTIVE_LOW` |
| 加热继电器 IN | GPIO6 | 可选；与制冷二选一，注意强电安全 |
| 状态 LED | GPIO2 | 板载 LED 因板而异 |

> **安全提示**：继电器、加热片和强电部分必须由有经验的同学接线，断电操作；
> 课程演示优先使用 USB 小风扇/半导体制冷片等低压负载，不要直接开关 220V。

引脚以实际开发板丝印为准。不同 ESP32-S3 开发板的 GPIO 编号可能不同，接线前查原理图。

## 2. 烧录与上传

1. 用 esptool 烧录 MicroPython ESP32-S3 固件（约 4MB Flash 版本）。
2. 在 VSCode 安装 **Pymakr**，连接开发板串口。
3. 把本目录的 `boot.py`、`main.py`、`pymakr.conf` 上传到开发板根目录。
4. 复制 `config.example.py` 为 `config.py`，填写 WiFi 与 MQTT 参数，再上传。
5. 需要 OLED 时，用 Thonny/Pymakr 把 `ssd1306.py` 上传到开发板；没有屏幕可把
   `OLED_ENABLED = False`。
6. 复位开发板，串口应看到 WiFi/MQTT 连接日志。

`config.py` 含密码，已在 `.gitignore` 中排除，**不要提交**。

## 3. MQTT 主题契约

| 方向 | 主题 | Payload |
|---|---|---|
| 设备 → 服务端 | `<prefix>/get_temperature` | `{"temperature": 25.6, "humidity": 58, "device_id": "esp32-s3-01", "seq": 12}` |
| 服务端 → 设备 | `<prefix>/set_temperature` | `{"target_temperature": 24.0}` |
| 设备 → 服务端 | `<prefix>/status` | `{"status": "online", "device_id": "esp32-s3-01"}`，LWT 为 offline |

`prefix` 必须与服务端 `MQTT_TOPIC_PREFIX` 一致，默认 `sc104/0000`。
课堂公网 Broker `broker.emqx.io` 是共享环境，**不要发送个人信息**，并给主题加学号避免撞车。

## 4. 本地控制逻辑

- 温度高于目标 `+0.5℃`：制冷继电器吸合；
- 温度低于目标 `-0.5℃`：加热继电器吸合；
- 区间内：全部断开，避免临界点频繁启停；
- MQTT 断开：继续采集和本地温控，OLED 显示 `OFF`，状态灯快闪；
- 目标温度写入 `target.json`，断电重启不丢失。

## 5. 常见问题

| 现象 | 排查 |
|---|---|
| DHT11 返回 `None` / 0 | 检查上拉电阻、供电、采样间隔是否 ≥2s；DHT11 精度约 ±2℃ |
| MQTT 连不上 | 公网 Broker 可能限流；换成本机 Mosquitto 或稍后重试；检查 1883 端口 |
| 中文乱码 | 串口工具使用 UTF-8；OLED 只显示 ASCII，勿直接写中文 |
| 上传后一直重启 | 看串口报错，通常是 `config.py` 缺失或引脚编号错误 |
| 设备显示离线 | 看服务端 `MQTT_TOPIC_PREFIX` 是否与固件一致；检查 Last Will 主题 |
