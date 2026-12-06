# 贡献指南

> 目标：让小组/个人都能安全地小步修改，不互相覆盖。
> 本项目最终为个人独立完成；仍保留分支、提交、自检规范，后续如多人接手可直接沿用。
> 更完整的 Git 流程见 [`docs/08-Git协作规范.md`](docs/08-Git协作规范.md)。

## 1. 第一次加入

```powershell
git clone <仓库地址> smarttemp-iot
cd smarttemp-iot
.\scripts\setup.ps1

git config user.name "你的姓名"
git config user.email "你的邮箱"
```

先读 [`HANDOFF.md`](HANDOFF.md)，跑通 `.\scripts\run-demo.ps1` 和 `.\scripts\test.ps1`，
再去 `project/BACKLOG.csv` 领取任务。

## 2. 分支约定

| 分支 | 用途 | 谁能推 |
|---|---|---|
| `main` | 可演示、可提交的稳定版本 | 仅负责人合并 PR |
| `develop` | 日常集成分支 | 开发者合并 PR/自检 |
| `feature/<模块>-<简述>` | 新功能，如 `feature/frontend-mobile` | 功能负责人 |
| `fix/<问题>` | 缺陷修复 | 修复人 |
| `docs/<主题>` | 文档 / PPT 大纲 | 文档负责人 |

从 `develop` 切分支：

```powershell
git switch develop
git pull --rebase
git switch -c feature/firmware-reconnect
```

## 3. 提交信息

使用 Conventional Commits，中文描述即可：

```text
feat(api): 增加目标温度范围校验
fix(frontend): 修复 SSE 断线后图表不刷新
docs(design): 补充 MQTT 接口时序图
test(control): 覆盖滞回边界值
chore(repo): 添加 CI 工作流
```

一个提交只做一件事；不要提交 `.env`、`data/*.db`、`firmware/config.py`。

## 4. 合并前检查

```powershell
.\scripts\check.ps1
git diff --check
```

PR 描述中写清楚：

- 改了什么、为什么；
- 怎么验证（命令 / 截图 / 录屏）；
- 影响哪些接口或文档；
- 是否更新了 `CHANGELOG.md` 和看板。

## 5. 代码风格

- Python：PEP 8，函数和模块写中文 docstring；类型标注优先；异常不要裸 `except`；
- JavaScript：IIFE + `const/let`，DOM 更新用 `textContent`，避免把用户输入拼进 `innerHTML`；
- HTML/CSS：语义化标签、`aria-label`、移动端断点；不引入 CDN（答辩现场可能断网）；
- 注释解释「为什么」，不复述「是什么」；
- 新增接口必须同步 `docs/03-接口设计.md`，新增配置必须同步 `.env.example`。

## 6. 数据与隐私

- 公网 Broker 是共享环境，Topic 必须带学号后四位，不发送姓名、手机号、定位；
- 截图和 PPT 不出现真实 WiFi 密码、Broker 账号、API Key；
- 演示数据库可以删除重建，不要把它当作长期存储。

## 7. 遇到冲突

```powershell
git switch develop
git pull --rebase
git switch feature/your-branch
git rebase develop
# 解决冲突后
git add <文件>
git rebase --continue
```

不要用 `git push --force` 推 `main` / `develop`；需要回滚先在看板记录，再找负责人。
