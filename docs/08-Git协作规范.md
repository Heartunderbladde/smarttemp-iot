# Git 协作规范

> 课程明确要求「使用 Git 进行版本控制与管理」。本规范的目标不是背命令，而是：
> **即使只有一个人开发，也能看懂改了什么、为什么改、怎么回滚、怎么交接。**
>
> 本项目最终为个人独立完成：仍保留分支与 PR 规范作为方法；个人开发时可用“自检清单 + commit”
> 替代他人 Review，但发布前必须跑 `check.bat` 并打 tag。

## 1. 仓库初始化（组长做一次）

```powershell
cd smarttemp-iot
git init
git config user.name "你的姓名"
git config user.email "你的邮箱"
git add .
git commit -m "chore: 初始化 SmartTemp 可运行基线"
git branch -M main
```

如果已有远程仓库：

```powershell
git remote add origin <仓库地址>
git push -u origin main
```

创建集成分支：

```powershell
git switch -c develop
git push -u origin develop
```

## 2. 分支模型（简化 Git Flow）

```text
main       ●────────●────────────●────────●  只放可演示/可提交版本
            \      /              \      /
develop      ●────●────●────●──────●────●    日常集成
              \  /      \  /
feature/*      ●─●        ●─●                功能分支，短生命周期
```

| 分支 | 命名 | 谁推 | 规则 |
|---|---|---|---|
| `main` | `main` | 仅 R1 合并 | 每次合并打 tag；必须通过测试 |
| `develop` | `develop` | 组员提 PR | 集成目标；保持可运行 |
| 功能 | `feature/<模块>-<简述>` | 功能负责人 | 从 develop 切，1–2 天合回 |
| 修复 | `fix/<问题>` | 修复人 | 可热修；合并后同步 main |
| 文档 | `docs/<主题>` | R5 | 可只改 md |

示例：

```text
feature/firmware-reconnect
feature/frontend-mobile
feature/api-history
fix/sse-reconnect
docs/ppt-outline
```

## 3. 每日工作流

```powershell
# 1. 同步
git switch develop
git pull --rebase

# 2. 开分支
git switch -c feature/frontend-mobile

# 3. 小步改、小步提交
git add static/css/app.css templates/index.html
git commit -m "feat(frontend): 适配 390px 手机布局"

# 4. 提交前自检
.\scripts\check.ps1

# 5. 推送
git push -u origin feature/frontend-mobile

# 6. 开 PR → Review → 合并到 develop
```

合并后删本地/远程分支：

```powershell
git switch develop
git pull --rebase
git branch -d feature/frontend-mobile
git push origin --delete feature/frontend-mobile
```

## 4. 提交信息规范

采用 Conventional Commits：

```text
<type>(<scope>): <subject>

<body 可选：为什么、影响>
<footer 可选：关联任务 / BREAKING CHANGE>
```

### type

| type | 用途 | 示例 |
|---|---|---|
| `feat` | 新功能 | `feat(api): 增加目标温度范围校验` |
| `fix` | 修复缺陷 | `fix(frontend): 修复 SSE 断线后图表不刷新` |
| `docs` | 文档 | `docs(design): 补充 MQTT 时序图` |
| `test` | 测试 | `test(control): 覆盖滞回边界` |
| `refactor` | 重构（不改行为） | `refactor(api): 提取 limit 校验` |
| `chore` | 构建/依赖/杂项 | `chore(repo): 添加 CI 工作流` |
| `style` | 格式（不改逻辑） | `style: 统一引号` |

### 好的提交 vs 坏的提交

```text
✅ feat(firmware): 增加 MQTT 断线 10 秒重连
✅ fix(db): 修复 24h 查询只返回最近 180 条
✅ docs(handoff): 补充硬件交接清单

❌ update
❌ 改了一下
❌ 最终版
❌ 最终版2
```

一个提交只做一件事。不要把「格式化整个仓库」和「改接口」混在一起，Review 会看不懂。

## 5. PR / 合并检查

PR 模板在 `.github/PULL_REQUEST_TEMPLATE.md`，至少包含：

- 关联任务 ID（如 `BE-05`）；
- 改了什么、为什么；
- 怎么验证（命令/截图）；
- 是否影响接口/文档；
- 无密钥/数据文件。

Review 人检查：

- [ ] 代码能跑，`check.ps1` 通过；
- [ ] 没有破坏已有接口；
- [ ] 测试覆盖了新增逻辑；
- [ ] 文档/`.env.example` 同步；
- [ ] 提交信息可读。

小团队至少「作者以外 1 人」Review；只有 2 人时互相 Review，不允许自己合并自己。

## 6. 冲突处理

```powershell
git switch develop
git pull --rebase
git switch feature/your-branch
git rebase develop

# 冲突文件会标记 <<<<<<< ======= >>>>>>>
# 手动保留正确内容，删除标记
git add <文件>
git rebase --continue

# 如果搞砸了，回到 rebase 前
git rebase --abort
```

原则：

- **不要** `git push --force` 到 `main`/`develop`；
- 功能分支必须 force 时用 `--force-with-lease`，并提前在群里说；
- 冲突解决后重新跑测试，不能只看「没冲突标记」；
- 大改动提前分工，避免两人同时改 `api.py` / `app.js`。

## 7. 标签与发布

```powershell
# 候选
git tag -a v1.0.0-rc.1 -m "SmartTemp 课程提交候选版"
git push origin v1.0.0-rc.1

# 正式
git tag -a v1.0.0 -m "SmartTemp v1.0.0 课程提交版"
git push origin main --tags
```

发布包：

```powershell
.\scripts\package_release.ps1 -Version v1.0.0
```

生成 `zip` + `bundle` + `SHA256SUMS.txt`，详见 `project/RELEASE_CHECKLIST.md`。

## 8. 忽略规则与敏感信息

`.gitignore` 已排除：

```text
.venv/  __pycache__/  .pytest_cache/
.env    firmware/config.py
data/   *.db  *.db-wal  *.db-shm
logs/   *.log
```

提交前自检：

```powershell
git status
git diff --cached
git ls-files | Select-String -Pattern "\.env$|config\.py$|\.db$"
```

如果不小心提交了密码：

1. **立即轮换密码**（Broker、WiFi、API Key）；
2. 从当前提交移除文件；
3. 用 `git filter-repo` 清理历史（不要在答辩前夜做，先备份）；
4. 通知组员重新 clone；
5. 在 `project/RISK_REGISTER.md` 记录。

## 9. 大文件与二进制

- 截图（PNG）可以提交，单张控制在 1–2MB；
- 视频（MP4）不要直接进 Git，放网盘/Release，仓库只放链接和封面；
- 数据库、虚拟环境、日志绝不提交；
- 如必须版本化大文件，使用 Git LFS，并在 README 说明。

## 10. 回滚与撤销

| 场景 | 命令 |
|---|---|
| 撤销工作区未暂存修改 | `git restore <文件>` |
| 取消暂存 | `git restore --staged <文件>` |
| 撤销最近一次提交（保留改动） | `git reset --soft HEAD~1` |
| 撤销最近一次提交（丢弃改动） | `git reset --hard HEAD~1`（谨慎） |
| 反转某次提交 | `git revert <sha>`（已推送时优先） |
| 找回误删分支 | `git reflog` → `git switch -c rescue <sha>` |

答辩前不要做 `reset --hard` 到未知提交；先 `git branch backup-xxx`。

## 11. 提交历史建议（本仓库）

```text
chore: 初始化项目骨架与配置
feat(core): 实现 SQLite 存储与数据校验
feat(api): 增加 REST 快照、历史与 SSE 推送
feat(control): 实现滞回控制与趋势估计
feat(ui): 完成响应式仪表盘与 Canvas 曲线
feat(firmware): 增加 ESP32-S3 采集与 MQTT 固件
test: 覆盖校验、控制、趋势、API 与数据库
docs: 补充需求、概要设计、接口与数据库文档
docs(pm): 增加看板、RACI、风险与交接资料
chore(release): 发布 v1.0.0 课程提交版
```

分阶段提交比「一个 giant commit」更能体现 Git 使用能力，也方便回溯。

## 12. 课程考核点自查

- [ ] 仓库有 ≥10 次有意义的提交，信息可读；
- [ ] 有 `main` 和至少一个功能分支/合并记录；
- [ ] 有 `.gitignore`，无密钥/数据库；
- [ ] 有 README 启动说明；
- [ ] 有 tag 或 release；
- [ ] 组员能说清自己提交了哪些 commit；
- [ ] 最终包可用 `git bundle` 恢复历史。
