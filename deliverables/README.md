# 交付物清单（v1.0.0）

| 文件 | 状态 | 说明 |
|---|---|---|
| `SmartTemp_汇报PPT_v1.0.pptx` | ✅ | 12 页，16:9，含讲者备注、真实界面截图、架构/接线示意 |
| `SmartTemp_汇报PPT_v1.0.pdf` | ✅ | PPT 导出备份，防止答辩电脑字体缺失 |
| `SmartTemp_项目报告.docx` | ✅ | 25 页，含摘要、目录、7 章、参考文献、附录 |
| `SmartTemp_项目报告.pdf` | ✅ | 报告导出备份 |
| `SmartTemp_演示视频.mp4` | ✅ | 35 秒，1280×720，含片头/片尾与目标下发操作 |
| 硬件实物照片 | ⬜ | 无实物设备；第 5 页保留接线示意，答辩时明确说明 |

## 文件用途

- **PPT**：答辩主讲；第 8 页展示仪表盘截图，演示视频可单独播放；
- **报告**：课程提交；正文约 1.2 万字（含图表/附录），按 A4 排版；
- **视频**：无硬件时的效果演示；建议现场先操作页面，再播放视频兜底；
- **PDF**：防止现场 Office 字体/版本差异。

## 答辩前检查

- [ ] 封面姓名/学号正确：雷悦 / 23021035；
- [ ] 12 页 PPT 无溢出、无错别字；
- [ ] 第 8 页截图与最终页面一致（当前为演示模式）；
- [ ] 第 5 页无实物照片时，讲解中明确「接线示意，非实物」；
- [ ] 第 9 页测试数字与报告一致（37 passed）；
- [ ] 第 11 页任务数字与看板一致（39 任务 / 24 完成 / 5 阻塞）；
- [ ] 演示视频本地可播放（Media Player / PotPlayer）；
- [ ] 报告目录页码与正文一致（已回填）；
- [ ] 导出 PDF 已检查，无空白页；
- [ ] 最终 zip/bundle 已生成并校验 SHA256。

## 重新生成

```powershell
# PPT（python-pptx + Pillow）
python scripts/build_deck.py

# 报告（python-docx）
python scripts/build_report.py
# 导出 PDF 后回填目录页码
python scripts/update_report_toc.py

# 演示视频（需先启动 demo 并录制）
python scripts/record_demo.py
python scripts/build_demo_video.py
```

## 真实性说明

- 所有界面截图来自本机演示模式（`source=demo`），页面显示「演示模式」；
- 未连接真实 ESP32/DHT11，报告与 PPT 均未声称「实物已验收」；
- 硬件接线图为设计示意，真实引脚以开发板丝印/原理图为准；
- 37 个自动化测试为本机实际运行结果，可用 `test.bat` 复现。
