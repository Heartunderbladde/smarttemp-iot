# Changelog

遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与语义化版本。

## [0.2.0] - 2026-12-06

### Added

- 完整的 Flask 应用工厂、REST API、SSE 实时推送与 SQLite 持久化；
- 带 ±0.5℃ 滞回的温控决策、30 分钟线性趋势与 ETA；
- 演示模式热力学模拟器与 90 分钟历史种子数据；
- MQTT 服务端桥接、HTTP 降级上报、设备模拟器；
- ESP32-S3 MicroPython 固件（DHT11、SSD1306、继电器、重连、Last Will）；
- 深色响应式仪表盘、Canvas 曲线、事件流、系统链路、CSV 导出；
- 37 个 pytest 用例、CI 工作流、一键脚本；
- 项目管理资料、概要设计、接口/数据库/测试/部署文档、逐角色交接手册；
- 12 页汇报 PPT 初稿（含讲者备注）、PPT 与项目报告大纲、答辩问题库。

### Changed

- 以原 `IoT_Dashboard_3` 的单页 Demo 为视觉起点，重构为可运行的前后端一体系统；
- 目标温度输入范围统一为 5~40℃，API 与 UI 使用同一套校验；
- 历史曲线改为时间桶聚合，长区间不会只显示最近几分钟。

### Known issues

- 真实硬件与公网 MQTT 尚未完成端到端验收；
- 最终 PPT / 报告未定稿；
- 公网部署时 SQLite 需要持久磁盘。

## [0.1.0] - 2026-11-08

### Added

- Flask 单页温湿度看板原型（模拟数据、目标温度表单）。
