# 发布与提交检查清单

> 目标：**22:30 提交，留 90 分钟缓冲**。不要卡 23:59 上传。

## 1. 发布前（T-2 小时）

### 代码

- [ ] `git switch main && git pull`
- [ ] `git status` 干净，无未提交改动
- [ ] `.\scripts\check.ps1` 通过（compile + 37 tests + whitespace）
- [ ] `.\scripts\run-demo.ps1` 从干净数据库启动成功
- [ ] 浏览器 console 无 error；桌面 1440 / 手机 390 截图
- [ ] 目标温度可改、事件出现、CSV 可下载
- [ ] 真实设备（如有）连续上报 ≥10 分钟
- [ ] 版本号在 `pyproject.toml`、`smarttemp/__init__.py`、README 一致

### 安全

- [ ] `git ls-files | Select-String -Pattern '\.env$|config\.py$|\.db$|\.log$'` 无输出
- [ ] 没有 WiFi 密码、Broker 账号、API Key、个人手机号
- [ ] `.env.example` 只有占位符
- [ ] 公网 Topic 带学号后四位

### 文档

- [ ] 概要设计、接口、数据库文档与代码一致
- [ ] README 的启动命令能在干净环境执行
- [ ] PPT 页数/格式符合课程要求，含截图/视频
- [ ] 报告目录、页码、图表编号、参考文献齐全
- [ ] 个人贡献描述真实；不虚构团队成员

## 2. 打包（T-1 小时）

```powershell
# 打 tag（示例）
git tag -a v1.0.0 -m "SmartTemp v1.0.0 课程提交版"
git push origin main --tags

# 生成 zip + git bundle + 校验和
.\scripts\package_release.ps1 -Version v1.0.0
```

产物在 `dist/`：

```text
dist/
├── SmartTemp_v1.0.0_YYYYMMDD-HHMM_<sha>.zip
├── SmartTemp_v1.0.0_YYYYMMDD-HHMM_<sha>.bundle
├── SHA256SUMS.txt
└── MANIFEST.txt
```

- `.zip` 只含 Git 跟踪的文件（自动排除 `.venv`、`.env`、`data/*.db`）；
- `.bundle` 保留完整提交历史，可用 `git clone xxx.bundle` 恢复；
- `SHA256SUMS.txt` 用于校验上传是否损坏。

## 3. 提交前 30 分钟

- [ ] 解压 zip 到**另一个目录**，按 README 从零跑一次；
- [ ] 确认 zip 内有 `.github/`、`docs/`、`project/`、`firmware/`、`tests/`；
- [ ] PPT / 报告文件名符合课程要求（学号、姓名、项目名）；
- [ ] 演示视频不超过平台大小限制；
- [ ] 登录思源学堂，确认课程、作业入口、附件数量限制；
- [ ] 浏览器/网络稳定；准备手机热点。

## 4. 提交（22:30）

- [ ] 上传 zip / 报告 / PPT / 视频；
- [ ] 如平台要求仓库链接，确认仓库可访问（公开或加助教）；
- [ ] 点击提交，**截图回执**；
- [ ] 把回执发到小组群，@全体确认；
- [ ] 备份：U 盘 + 网盘 + 本机各一份。

## 5. 提交后

- [ ] 不再修改仓库（如需修改，先确认平台是否允许重新提交）；
- [ ] 保留提交回执、zip、bundle 至少到成绩公布；
- [ ] 把最终 commit 和 tag 写进 `project/HANDOFF_LOG.md`；
- [ ] 复盘：哪一步最耗时？下次怎么提前？

## 6. 出问题时的回滚

| 问题 | 处理 |
|---|---|
| 上传失败/格式不符 | 换浏览器/网络；用备用 zip；联系老师说明 |
| 发现严重 bug | 只修 P0，重跑测试，打 `v1.0.1`，重新打包；保留旧包 |
| 误提交密钥 | 立即轮换密码；从 Git 历史移除（`git filter-repo`）；通知相关人 |
| 数据库损坏 | 删除 `data/smarttemp.db*` 让系统重建；历史数据从备份恢复 |
| 演示现场打不开 | 用本地备用机 + 录屏；不要现场重装依赖 |
