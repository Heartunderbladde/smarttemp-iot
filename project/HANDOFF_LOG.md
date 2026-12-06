# 交接记录

> 每次模块换人、电脑更换、答辩前交接，都复制一条记录并填写。
> 交接不是「发个压缩包」，而是**接收人亲手跑通并签字**。

## 记录模板

```markdown
### 交接 #NN · YYYY-MM-DD HH:MM

| 字段 | 内容 |
|---|---|
| 交出人 / 接收人 | 张三 → 李四 |
| 交接范围 | `firmware/` / `smarttemp/api.py` / PPT 第 4–7 页 |
| 分支 / Commit | `develop` @ `abc1234` |
| 环境 | Windows 11 / Python 3.12 / Edge 158 |
| 运行命令 | `.\scripts\run-demo.ps1` / `.\scripts\test.ps1` |
| 验证结果 | 37 passed；页面 3 秒刷新；目标温度可下发 |
| 已知问题 | 真实硬件未接；公网 Broker 未测 |
| 下一步 | 12/07 10:00 前完成接线 |
| 敏感信息 | 通过密码管理器单独传递，未写入仓库 |
| 交出人签字 / 时间 |  |
| 接收人签字 / 时间 |  |
```

## 交接 #01 · 2026-12-06 · 基线 v0.2.0

| 字段 | 内容 |
|---|---|
| 交出人 / 接收人 | 项目基线（初始化） → SmartTemp 项目组 |
| 交接范围 | 全部代码、设计文档、项目管理资料、仪表盘截图 |
| 分支 / Commit | `main` @ `<首次提交后填写>` |
| 环境 | Windows 11 / Python 3.12 / Edge 158 |
| 运行命令 | `.\scripts\setup.ps1` → `.\scripts\run-demo.ps1` → `.\scripts\test.ps1` |
| 验证结果 | 37 passed；浏览器无 console error；截图 `docs/assets/dashboard.png` |
| 已知问题 | 真实 ESP32/MQTT 未验收；PPT/报告未定稿；云部署未做 |
| 下一步 | 填 `TEAM.md`；R2 接线；R3 用 `tools/device_simulator.py` 联调；R5 做 PPT |
| 敏感信息 | 仓库不含 WiFi 密码、Broker 账号、`.env`、数据库 |
| 交出人签字 / 时间 |  |
| 接收人签字 / 时间 |  |

### 接收人自检

- [ ] 按 `HANDOFF.md` 从干净目录跑通；
- [ ] 能看到 `git log` 的分阶段提交；
- [ ] 知道 `data/` 是本地数据、不会提交；
- [ ] 知道硬件未验收，PPT 必须标注演示数据；
- [ ] 已认领 `BACKLOG.csv` 中的任务。

## 交接 #02 · 待填写

<!-- 复制模板到这里 -->
