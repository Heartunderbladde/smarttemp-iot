# 项目管理包使用说明

这是 SmartTemp 的「项目操作系统」：**计划、任务、责任、风险、交接、发布** 都在这里，
不依赖某个人的聊天记录。组员换人、电脑重装、答辩前夜合并代码，都从这一页开始。

## 1. 每天只做三件事

1. **早上 5 分钟**：看 [`PROJECT_BOARD.md`](PROJECT_BOARD.md) 的「今日目标」和自己的卡片；
2. **开工前**：在 [`BACKLOG.csv`](BACKLOG.csv) 把任务改成 `Doing`，只同时做 1 件事；
3. **收工前**：提交代码 + 写一句进展 + 把卡片移到 `Review`/`Done`，有阻塞写进看板「阻塞区」。

## 2. 文件地图

| 文件 | 解决什么问题 | 更新频率 |
|---|---|---|
| [`TEAM.md`](TEAM.md) | 谁在组里、怎么联系、怎么协作、DoD | 入组 / 变更时 |
| [`RACI.md`](RACI.md) | 每项工作谁负责、谁拍板、谁备份 | 分工变化时 |
| [`PROJECT_BOARD.md`](PROJECT_BOARD.md) | 现在做什么、卡在哪里、今天目标 | 每天 |
| [`BACKLOG.csv`](BACKLOG.csv) | 全部任务、优先级、工时、验收标准 | 领取 / 完成时 |
| [`MILESTONES.md`](MILESTONES.md) | 截止时间、关键路径、冻结与降级 | 计划变化时 |
| [`RISK_REGISTER.md`](RISK_REGISTER.md) | 可能翻车的地方和预案 | 每周 / 出问题时 |
| [`MEETING_NOTES.md`](MEETING_NOTES.md) | 会议结论、行动项 | 每次会议 |
| [`HANDOFF_LOG.md`](HANDOFF_LOG.md) | 交接给谁、交接了什么、怎么验证 | 每次交接 |
| [`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md) | 提交前逐项打勾，避免漏交 | 发布时 |
| [`SmartTemp_项目管理跟踪表.xlsx`](SmartTemp_项目管理跟踪表.xlsx) | 看板/任务/风险/分工/交接/提交，一表管理 | 每天打开 |

## 3. 状态定义（看板列）

| 状态 | 含义 | 进入条件 |
|---|---|---|
| `Backlog` | 想到了，但还没准备做 | 有任务 ID 和一句话目标 |
| `Ready` | 可以立刻开工 | 验收标准、依赖、负责人明确 |
| `Doing` | 正在做 | 已切分支；每人最多 2 张 |
| `Review` | 代码/文档完成，等待复核 | 自测通过，PR 已开 |
| `Done` | 已合并到 `develop` 或已交付 | 验收标准全部满足 |
| `Blocked` | 被外部条件卡住 | 写明卡点、找谁、最晚何时升级 |

> 「Done」不是「我写完了」，而是「别人按验收标准验证过」。

## 4. 和 GitHub / Excel 的配合

- **GitHub Projects**：新建 Project → 导入 `BACKLOG.csv` → 把 `Status` 映射为列；
- **Excel / WPS**：直接打开 `BACKLOG.csv`，筛选 `Owner=R2` 就是个人任务清单；
- **Issue**：用 `.github/ISSUE_TEMPLATE/task.yml` 建任务，标题写 `[BE-02] ...`；
- **PR**：必须关联任务 ID，合并后由 Review 人把卡片移到 Done。

## 5. 交接的硬规则

1. 任何模块换人，必须填 [`HANDOFF_LOG.md`](HANDOFF_LOG.md)，接收人**亲手跑通**启动和测试；
2. 只交接 `main` / `develop` 上已提交的内容，不交接「我电脑上能跑」的代码；
3. 密码、WiFi、Broker 账号通过私聊/密码管理器传递，**不写进仓库和群公告**；
4. 交接后 24 小时内，原负责人仍作为备份答疑；超过 24 小时由 RACI 的备份人接手；
5. 答辩前 12 小时冻结代码，只允许修 P0 缺陷，并在看板记录。

## 6. 当前冲刺（2026-12-06 → 12-07）

- **冲刺目标**：在 12/07 22:30 前提交一个可运行、可演示、文档齐全的版本；
- **基线**：v0.2.0 已可无硬件运行，37 个测试通过；
- **最大缺口**：真实硬件/MQTT 联调、PPT 定稿、报告定稿、演示视频；
- **降级方案**：硬件不可用 → 演示模式 + 录屏 + 接线图；公网 Broker 不稳定 → 本机 Mosquitto 或纯演示模式。

具体卡片见 [`PROJECT_BOARD.md`](PROJECT_BOARD.md)。
