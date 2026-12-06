# 交接手册索引

> 先读根目录 [`HANDOFF.md`](../../HANDOFF.md)，再按角色深入。每份交接文档都按同一结构写：
> **现状 → 文件地图 → 怎么跑 → 怎么验证 → 已知问题 → 下一步 → 验收清单**。

## 1. 按角色选择

| 你接手 | 先读 | 再读 | 第一件事 |
|---|---|---|---|
| 硬件 / 固件 | [01-硬件与固件](01-硬件与固件.md) | `firmware/README.md` | 用设备模拟器打通 MQTT，再接线 |
| 后端 / 数据 | [02-后端与数据](02-后端与数据.md) | `docs/02`、`docs/03`、`docs/04` | 跑测试，读 `api.py`/`snapshot.py` |
| 前端 / 可视化 | [03-前端与可视化](03-前端与可视化.md) | `templates/index.html`、`static/js/app.js` | 改一个文案并截图 |
| 文档 / 答辩 | [04-文档与答辩](04-文档与答辩.md) | `docs/10`、`docs/11`、`docs/12` | 按大纲建 PPT 骨架 |
| 项目负责人 | 全部 + `project/` | `project/RACI.md`、`MILESTONES.md` | 确认名册、看板、关键路径 |

## 2. 30 / 60 / 90 分钟上手

### 0–30 分钟：能跑

- [ ] clone 仓库，`git log --oneline -8` 看历史；
- [ ] `.\scripts\setup.ps1`；
- [ ] `.\scripts\run-demo.ps1`，浏览器打开；
- [ ] `.\scripts\test.ps1`，看到 37 passed；
- [ ] 在 `project/BACKLOG.csv` 认领一个 `Ready` 任务。

### 30–60 分钟：能看懂

- [ ] 画一遍「设备→Broker→Flask→SQLite→SSE→浏览器」；
- [ ] 打开 `/api/snapshot`，对照页面字段；
- [ ] 读 `control.py` / `trend.py`，能解释滞回和 ETA；
- [ ] 读 `db.py`，能说出 4 张表的作用；
- [ ] 读 `app.js` 的 `applySnapshot`，知道数据怎么进 DOM。

### 60–90 分钟：能改

- [ ] 改一个页面文案或新增一个测试；
- [ ] 从 `develop` 切分支、提交、开 PR；
- [ ] 跑 `check.ps1`，请人 Review；
- [ ] 在 `HANDOFF_LOG.md` 记录第一次交接。

## 3. 交接时必须交付的东西

| 类别 | 具体 |
|---|---|
| 代码 | `main`/`develop` 最新 commit，工作区干净 |
| 运行 | 一条命令启动；测试通过；已知问题清单 |
| 数据 | 不提交数据库；说明如何重建/备份 |
| 配置 | `.env.example` 完整；真实密钥私聊传递 |
| 文档 | 设计/接口/数据库与代码一致 |
| 账号 | GitHub、Broker（如有）通过密码管理器转移 |
| 记录 | `project/HANDOFF_LOG.md` 双方签字 |

## 4. 交接的反模式（不要做）

- ❌ 只发一个 zip，没有 Git 历史；
- ❌ 「我电脑上能跑」但没写环境；
- ❌ 把 `.env`、数据库、WiFi 密码一起打包；
- ❌ 口头说「这里改一下就行」，没有文档；
- ❌ 接收人没跑过测试就签字；
- ❌ 截止前 2 小时换主力开发。

## 5. 交接后的 24 小时

- 原负责人作为备份答疑，但不直接改代码；
- 接收人遇到问题先查文档/测试，再问人；
- 任何新发现写进 `docs/handoff/` 对应文档或 `RISK_REGISTER.md`；
- 24 小时后，按 RACI 的备份人正式接手。
