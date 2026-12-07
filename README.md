# SmartTemp · 智温云控

> 基于 **ESP32-S3 + DHT11 + MQTT + Flask + SQLite** 的远程环境监测与温控系统。
> 课程项目实战仓库 · v1.0.0 实机版（DHT11 + MQTT）
> 项目概览：[`SmartTemp_项目概览.pdf`](deliverables/SmartTemp_项目概览.pdf)（2 页，项目整体说明）

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Flask](https://img.shields.io/badge/Flask-3.x-000000)
![Tests](https://img.shields.io/badge/tests-37%20passed-4de2c5)

作者：龙昊翔（23089055） · 项目组：汤梓俊（23089054）、张文杰（23089053）、奚俊戈（23089052）

![SmartTemp 实机仪表盘](docs/assets/dashboard-live.png)

---

## 1. 项目背景

宿舍、实验室、温室等小空间常常「人在才开空调，人走忘了关」：温度不可见、设备不可控、
历史数据留不下来。课程示例给出了 DHT11 + ESP32 + MQTT 的最小链路，但只有一个静态页面，
无法支撑「完整系统功能设计与实现」的考核要求。

SmartTemp 在最小链路之上补齐了 **采集、传输、校验、存储、控制、可视化、测试、交付** 八个环节：

- 硬件端采集温湿度，通过 MQTT 上报；断网时仍可本地温控；
- 服务端校验数据、写入 SQLite、计算滞回控制与趋势；
- Web 端实时展示曲线，可远程设定目标温度，支持 CSV 导出；
- 没有任何硬件时，一条命令启动演示模式，完整复现数据链路。

> 选题属于「温度监控系统的改进版本」：加入 JavaScript 实时更新、数据库持久化，
> 并用可解释的最小二乘趋势估计替代重型机器学习，兼顾课程要求与可演示性。

## 2. 功能一览

| 模块 | 已实现能力 |
|---|---|
| 设备端 | DHT11 采集、SSD1306 显示（可选）、继电器控制、WiFi/MQTT 自动重连、Last Will 离线标记、目标温度掉电保存 |
| 接入层 | MQTT 订阅/发布、HTTP 降级上报、Topic 契约与课程 `sc104/学号后4位` 对齐 |
| 业务层 | 范围校验、NaN/时钟异常拦截、±0.5℃ 滞回控制、30 分钟趋势与 ETA、在线/离线判定 |
| 数据层 | SQLite WAL、时序索引、时间桶降采样、14 天保留策略、CSV 导出 |
| 展示层 | SSE 实时推送（断线降级轮询）、响应式仪表盘、温度仪表、曲线、事件流、系统链路 |
| 工程化 | 37 个自动化测试、应用工厂、配置分离、CI、演示模拟器、一键脚本、交接文档 |
| 项目管理 | WBS、看板、RACI、里程碑、风险登记、Git 规范、交接手册、Excel 跟踪表 |

## 3. 系统架构

```mermaid
flowchart LR
    subgraph Edge["边缘端 · ESP32-S3"]
        DHT["DHT11<br/>温湿度"] --> ESP["ESP32-S3<br/>MicroPython"]
        ESP --> OLED["SSD1306<br/>本地显示"]
        ESP --> RELAY["继电器<br/>风扇 / 加热"]
    end

    subgraph Cloud["服务端 · Python"]
        BROKER[("MQTT Broker<br/>EMQX / Mosquitto")]
        FLASK["Flask<br/>REST + SSE"]
        DB[("SQLite<br/>时序数据")]
        FLASK <--> DB
        FLASK <--> BROKER
    end

    WEB["Web Dashboard<br/>Canvas / EventSource"]
    ESP -- "get_temperature" --> BROKER
    BROKER -- "订阅遥测" --> FLASK
    FLASK -- "set_temperature" --> BROKER
    BROKER -- "下发目标" --> ESP
    WEB <-- "REST + SSE" --> FLASK
```

### 数据流

1. ESP32 每 5 秒读取 DHT11，发布 `sc104/<学号后4位>/get_temperature`；
2. 服务端校验后写入 SQLite，并计算 `heating / cooling / idle`；
3. 浏览器通过 `/api/stream` 接收 SSE 快照，Canvas 绘制曲线；
4. 用户在页面设定目标温度，服务端发布 `.../set_temperature`，设备继电器动作；
5. 无硬件时，`ThermalSimulator` 用热力学模型驱动同一条链路。

## 4. 三分钟启动（无需硬件）

前置：Python 3.10+、Windows PowerShell（macOS/Linux 可使用 `make`）。

```powershell
# 1. 安装依赖并生成 .env
.\setup.bat

# 2. 启动演示模式
.\run-demo.bat

# 3. 浏览器打开 http://127.0.0.1:5000
```

> Windows 默认可能禁止运行 `.ps1`。此时可直接双击 `setup.bat`、`run-demo.bat`（内部用
> `-ExecutionPolicy Bypass`），或在当前终端执行：
> `Set-ExecutionPolicy -Scope Process Bypass`。

也可以手动执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
$env:SMARTTEMP_DEMO="1"
.\.venv\Scripts\python.exe app.py
```

首次启动会生成 90 分钟演示历史，随后每 3 秒写入一条新数据。页面右上角显示
`演示模式`，所有数据均标注为模拟数据，不会冒充真实传感器读数。

### 运行测试

```powershell
.\test.bat
# 37 passed
```

### 接入真实设备（可选）

1. 按 [`firmware/README.md`](firmware/README.md) 接线、烧录、填写 `config.py`；
2. 复制 `.env.example` 为 `.env`，设置：
   ```dotenv
   SMARTTEMP_DEMO=0
   MQTT_ENABLED=1
   MQTT_TOPIC_PREFIX=sc104/你的学号后4位
   ```
3. 运行 `.\scripts\run-live.ps1`；
4. 没有硬件时，可先跑设备模拟器验证 MQTT 全链路：
   ```powershell
   .\.venv\Scripts\python.exe tools\device_simulator.py --host broker.emqx.io --prefix sc104/0000
   ```

## 5. 接口速查

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/api/health` | 健康检查（数据库、运行时、版本） |
| GET | `/api/snapshot?hours=1` | 页面全量快照（当前值、目标、控制、趋势、历史、事件） |
| GET | `/api/history?hours=6&limit=500` | 历史原始点 |
| GET | `/api/stream?hours=1` | SSE 实时推送（2 秒心跳，10 秒兜底快照） |
| POST | `/api/target` | 设定目标温度 `{"target_temperature": 24.0}` |
| POST | `/api/telemetry` | HTTP 降级上报 |
| GET | `/api/readings.csv?hours=24` | 导出 CSV（UTF-8 BOM） |
| GET | `/api/events?limit=20` | 事件流 |

完整字段、错误码与示例见 [`docs/03-接口设计.md`](docs/03-接口设计.md)。

MQTT 主题：

| 方向 | 主题 | 示例 Payload |
|---|---|---|
| 设备 → 服务端 | `<prefix>/get_temperature` | `{"temperature": 25.6, "humidity": 58}` |
| 服务端 → 设备 | `<prefix>/set_temperature` | `{"target_temperature": 24.0}` |
| 设备 → 服务端 | `<prefix>/status` | `{"status": "online"}` |

## 6. 目录结构

```text
smarttemp-iot/
├── app.py / wsgi.py          # 本地入口 / WSGI 入口
├── smarttemp/                # 应用工厂、API、运行时、数据层
│   ├── api.py                # REST + SSE
│   ├── db.py                 # SQLite 数据访问
│   ├── runtime.py            # 模拟器 / MQTT 生命周期
│   └── services/             # 校验、控制、趋势、快照、MQTT、模拟器
├── templates/index.html      # 单页仪表盘
├── static/                   # CSS / JS / favicon
├── firmware/                 # ESP32-S3 MicroPython 固件
├── tools/                    # 设备模拟器、截图工具
├── tests/                    # 37 个 pytest 用例
├── scripts/                  # setup / run-demo / run-live / test / check
├── project/                  # 看板、WBS、RACI、风险、交接记录
├── docs/                     # 需求、设计、接口、数据库、测试、PPT/报告大纲
├── .github/                  # CI、PR / Issue 模板
├── HANDOFF.md                # 接手项目先读这一页
└── CHANGELOG.md
```

## 7. 项目管理入口

> **新成员 / 接手人先读 [`HANDOFF.md`](HANDOFF.md)，10 分钟跑起来，再按角色看交接手册。**

| 想做什么 | 去哪里 |
|---|---|
| 看当前进度、本周任务 | [`project/PROJECT_BOARD.md`](project/PROJECT_BOARD.md) |
| 用 Excel 管理任务/风险/交接 | [`project/SmartTemp_项目管理跟踪表.xlsx`](project/SmartTemp_项目管理跟踪表.xlsx) |
| 领取任务、看验收标准 | [`project/BACKLOG.csv`](project/BACKLOG.csv) |
| 看谁负责什么、怎么补位 | [`project/RACI.md`](project/RACI.md) |
| 看个人交付信息/工作包 | [`project/TEAM.md`](project/TEAM.md) |
| 看截止时间和关键路径 | [`project/MILESTONES.md`](project/MILESTONES.md) |
| 看风险与降级方案 | [`project/RISK_REGISTER.md`](project/RISK_REGISTER.md) |
| 学 Git 分支 / 提交 / PR | [`docs/08-Git协作规范.md`](docs/08-Git协作规范.md) |
| 按角色接手代码 | [`docs/handoff/`](docs/handoff/) |
| 写概要设计 / 接口文档 | [`docs/02-概要设计.md`](docs/02-概要设计.md) / [`docs/03-接口设计.md`](docs/03-接口设计.md) |
| 看最终 PPT / 报告 / 视频 | [`deliverables/`](deliverables/)（PPT、报告、演示视频） |
| 评审问答库 | [`docs/12-评审问答库.md`](docs/12-评审问答库.md) |

### 个人交付说明

作者/汇报人为 **龙昊翔（23089055）**；课程分组名单还包括汤梓俊（23089054）、张文杰（23089053）、
奚俊戈（23089052）。最终代码、文档、PPT、视频由龙昊翔完成；R1–R5 是五类工作包（规划、硬件、
后端、前端、文档），不是五个成员。原团队分工资料保留在 `project/` 中，作为工作包划分与交接方法的记录。

## 8. 设计取舍与亮点

| 决策 | 原因 | 代价 |
|---|---|---|
| SQLite 而不是 MySQL | 零运维、单文件、便于离线拷贝 | 不适合高并发多实例 |
| SSE 而不是 WebSocket | 单向数据流足够，浏览器原生支持，Flask 无需额外依赖 | 不能双向推送 |
| 滞回控制而非单阈值 | 避免临界点频繁启停，保护继电器 | 稳态误差略大 |
| 最小二乘趋势而非 LSTM | 可解释、无需训练、可逐行核验 | 只能做短期线性估计 |
| 内置模拟器 | 无硬件也能完整演示，降低演示风险 | 数据必须明确标注为模拟 |
| 应用工厂 | 测试、WSGI、脚本共用一套装配 | 多一层间接 |

## 9. 已知缺口（接手后优先处理）

- [x] ESP32-S3 + DHT11 接线、烧录与公网 MQTT 联调（2026-12-07 实测）；
- [x] 10 分钟稳定性观察：24–26℃、48–52%RH，无掉线/重启；
- [ ] DHT11 未用标准温度计做点校准，精度按模块标称 ±2℃/±5%RH；
- [ ] OLED 与继电器未接，执行器链路未验收；
- [ ] 24 小时长稳与正式彩排/最终上传；
- [ ] 若部署到 Render/Railway，SQLite 需挂载持久磁盘，否则重启丢数据。

已完成并随仓库提交：12 页 PPT、26 页项目报告、89.5 秒完整演示视频、37 个测试、发布脚本；36 秒原片与 60 秒接线版保留。
未完成项不得写成「已验收」；评审时按 `docs/12-评审问答库.md` 如实说明。

## 10. 提交清单

- [x] Git 仓库与提交历史
- [x] 可运行代码、注释、测试
- [x] 概要设计、接口设计、数据库设计
- [x] 项目管理资料与交接手册
- [x] 项目概览（2 页，PDF）
- [x] 项目汇报 PPT（12 页，课程项目提交版，含备注）
- [x] 项目报告（26 页，DOCX + PDF）
- [x] 完整演示视频（89.5 秒，MP4，接线 + 网页快速演示；36 秒原片保留）
- [x] 硬件实物照片（DHT11 + ESP32-S3，`docs/assets/hardware-dht11.jpg`）
- [ ] 思源学堂最终提交并保留回执

## 11. 许可与致谢

仅用于上海对外经贸大学《移动物联网》课程项目学习。第三方依赖遵循其原始许可：
Flask（BSD-3-Clause）、paho-mqtt（EPL-2.0）、MicroPython（MIT）。
