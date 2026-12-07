# 接手 SmartTemp：一页纸交接

> 适用场景：个人项目交接、电脑重装、提交前复查、老师/助教复现。
> 说明：作者/汇报人 **龙昊翔（23089055）**；课程分组：汤梓俊（23089054）、张文杰（23089053）、
> 奚俊戈（23089052）。最终交付由龙昊翔完成，R1–R5 是工作包而非五个人。
> 目标：**10 分钟跑起来，30 分钟知道去哪里改，2 小时能独立完成一次修改。**

## 0. 先确认你拿到的是哪一版

| 项目 | 应该是什么 |
|---|---|
| 分支 | `main`（稳定）或 `develop`（集成） |
| 最新 tag | `v1.0.0`（基线为 `v0.2.0`，以 `git tag` 为准） |
| 工作区 | `git status` 干净；没有未提交的改动 |
| Python | 3.10+ |
| 浏览器 | Chrome / Edge 近两年版本 |
| 硬件 | DHT11 已实测；OLED/继电器未接；无硬件仍可用演示模式 |

```powershell
git log --oneline -8
git status
git tag
```

如果 `git status` 有未提交改动，先让原负责人提交或明确丢弃，**不要直接覆盖**。

## 1. 十分钟跑起来（无硬件）

```powershell
cd smarttemp-iot
.\setup.bat          # 建 .venv、装依赖、复制 .env
.\run-demo.bat       # 启动演示模式
```

如果提示「禁止运行脚本」，直接双击 `setup.bat` / `run-demo.bat`，或执行
`Set-ExecutionPolicy -Scope Process Bypass`；也可以继续用 `scripts/*.ps1`。

浏览器打开 <http://127.0.0.1:5000>，应该看到：

- 当前温度/湿度在 3 秒内变化；
- 曲线有历史数据；
- 右侧目标温度可以 +/−，点「应用更改」后有 toast；
- 底部事件流出现「目标温度已更新」；
- 右上角是「演示模式」，不是「实时运行」。

再开一个终端：

```powershell
.\scripts\test.ps1
# 期望：37 passed
```

**跑不通先看 [`docs/06-部署与演示.md`](docs/06-部署与演示.md) 的「常见故障」**，不要急着重装系统。

## 2. 三十分钟看懂

```text
浏览器
  └─ GET /                 templates/index.html + static/css + static/js
  └─ GET /api/snapshot     快照：当前值/目标/控制/趋势/历史/事件
  └─ GET /api/stream       SSE：有新数据或每 10 秒推送
  └─ POST /api/target      设定目标温度

Flask（smarttemp/__init__.py 装配）
  ├─ api.py                路由、校验、错误格式、CSV、SSE
  ├─ services/snapshot.py  拼装页面数据
  ├─ services/control.py   ±0.5℃ 滞回：heating/cooling/idle
  ├─ services/trend.py     最小二乘趋势 + ETA
  ├─ db.py                 SQLite（readings/settings/commands/events）
  └─ runtime.py            演示模拟器 / MQTT 桥接二选一

ESP32-S3（firmware/）
  └─ DHT11 → MQTT get_temperature → 服务端
  └─ set_temperature → 继电器 / OLED
```

### 三条必须知道的规则

1. **时间统一存 Unix 秒**，展示层才转 ISO；不要往数据库塞本地时间字符串。
2. **主题前缀必须一致**：固件 `TOPIC_PREFIX` = 服务端 `MQTT_TOPIC_PREFIX`，默认 `sc104/9055`。
3. **演示数据必须标注**：`source=demo`，页面显示「演示模式」；PPT 不得把它说成真实采集。

## 3. 你要改什么，去哪里

| 需求 | 改哪里 | 别忘了 |
|---|---|---|
| 改目标温度范围 | `smarttemp/services/validation.py` + `templates/index.html` 的 slider + `static/js/app.js` 常量 | 同步测试和接口文档 |
| 加一个传感器字段 | `db.py` 表结构 + 迁移；`validation.py`；`snapshot.py`；前端 | 旧库要能升级，写迁移脚本 |
| 改页面布局/配色 | `templates/index.html`、`static/css/app.css` | 桌面 1440 + 手机 390 截图 |
| 换 MQTT Broker | `.env` 的 `MQTT_HOST/PORT/TOPIC_PREFIX` | 先跑 `tools/device_simulator.py` |
| 改控制策略 | `smarttemp/services/control.py` | 补边界测试，说明滞回原因 |
| 加 REST 接口 | `smarttemp/api.py` | 统一错误格式、更新 `docs/03-接口设计.md` |
| 换数据库 | `smarttemp/db.py` + `Store` 接口 | 这是 ADR-0001，先看取舍 |
| 改 PPT/报告 | `deliverables/` + `scripts/build_deck.py` / `scripts/build_report.py` | 数字、截图、接口保持一致 |

## 4. 当前状态（别重复劳动）

| 模块 | 状态 | 说明 |
|---|---|---|
| 后端 / 数据库 / API / SSE | ✅ 可用 | 37 测试通过 |
| 前端仪表盘 / 图表 | ✅ 可用 | 无 CDN，断网也能展示 |
| 演示模拟器 | ✅ 可用 | 首次启动生成 90 分钟历史 |
| 设备模拟器 | ✅ 可用 | `tools/device_simulator.py` |
| ESP32 固件 | ✅ 已烧录并实测 DHT11/MQTT（10 分钟） | OLED/继电器未接，不声称执行器验收 |
| MQTT 真实 Broker | ✅ 已实测 `broker.emqx.io`（10 分钟） | 校园网不通时用手机热点/本机 Mosquitto |
| PPT / 报告 / 视频 | ✅ 已生成 | 12 页 PPT、26 页报告、36 秒实机视频；硬件照片已补 |
| 部署到公网 | ⚪ 未做 | SQLite 需持久磁盘，课程不强制 |

## 5. 不要做的事

- 不要提交 `.env`、`firmware/config.py`、`data/*.db`、`*.log`；
- 不要在 `main` 上直接改代码；从 `develop` 切分支；
- 不要为了「实时」把轮询间隔改成 0.2 秒，会打爆 SQLite；
- 不要在没有备份的情况下删 `data/smarttemp.db`；
- 不要把公网 Broker 当成私有服务，Topic 必须带学号；
- 不要让继电器直接开关 220V，强电必须有人指导。

## 6. 交接验收（接收人亲手做）

- [ ] 我拿到仓库/压缩包，能看到 Git 提交历史；
- [ ] 我在**干净目录**按 README 跑通了演示，不依赖原负责人的 `.venv`；
- [ ] 我跑通了 `.\scripts\test.ps1`，看到 37 passed；
- [ ] 我能指出「目标温度从页面到设备」经过的 5 个文件/模块；
- [ ] 我知道当前最大的 3 个风险，以及降级方案；
- [ ] 我完成了一次小改动（改文案/加测试），并成功提交 commit；
- [ ] 我们在 [`project/HANDOFF_LOG.md`](project/HANDOFF_LOG.md) 签了字。

## 7. 出问题找谁

| 问题 | 第一联系人 | 备用方式 |
|---|---|---|
| 硬件 / 接线 / 固件 | 龙昊翔（23089055） | `firmware/README.md` |
| 后端 / 数据库 / MQTT | 龙昊翔（23089055） | `docs/02`、`docs/03` |
| 页面 / 图表 / 截图 | 龙昊翔（23089055） | `docs/handoff/03` |
| 文档 / PPT / 提交 | 龙昊翔（23089055） | `deliverables/README.md` |
| 进度 / 决策 / 冲突 | 指导教师 / 助教 | `project/` |

> 个人项目没有第二联系人；用 Git 历史、测试和文档作为“可复现备份”。
