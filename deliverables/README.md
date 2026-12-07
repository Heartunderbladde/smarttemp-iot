# 交付物清单（v1.0.0）

| 文件 | 状态 | 说明 |
|---|---|---|
| `SmartTemp_教师查阅指南.pdf` | ✅ | 2 页，异步评审导航、文件清单、结果与边界 |
| `SmartTemp_汇报PPT_v1.0.pptx` | ✅ | 12 页，教师查阅版，含备注、实机截图、架构/实物照片 |
| `SmartTemp_汇报PPT_v1.0.pdf` | ✅ | PPT 导出备份，避免评审电脑字体缺失 |
| `SmartTemp_项目报告.docx` | ✅ | 26 页，含摘要、目录、7 章、参考文献、附录 |
| `SmartTemp_项目报告.pdf` | ✅ | 报告导出备份 |
| `SmartTemp_演示视频.mp4` | ✅ | 36 秒，1280×720，DHT11 + MQTT 实机录屏，含目标下发 |
| `docs/assets/hardware-dht11.jpg` | ✅ | DHT11 + ESP32-S3 实拍，已用于 PPT 第 5 页/报告图 5-2 |

## 文件用途

- **教师查阅指南**：先读 2 页，按 3 分钟路径定位材料；
- **PPT**：概览；第 8 页展示实机界面，视频可单独播放；
- **报告**：课程提交；正文约 1.2 万字（含图表/附录），按 A4 排版；
- **视频**：实机页面录屏；可离线播放，不依赖在线演示；
- **PDF**：防止评审电脑 Office 字体/版本差异。

## 提交前检查

- [ ] 封面姓名/学号正确：龙昊翔 / 23089055；课程分组：汤梓俊 / 张文杰 / 奚俊戈；
- [ ] 12 页 PPT 无溢出、无错别字；
- [ ] 第 8 页截图与最终页面一致（当前为实机 MQTT）；
- [ ] 第 5 页实拍照片清晰；正文/指南中说明 OLED/继电器未接；
- [ ] 第 9 页测试数字与报告一致（37 passed）；
- [ ] 第 11 页任务数字与看板一致（39 任务 / 29 完成 / 2 阻塞）；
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

# 教师查阅指南（DOCX + PDF）
python scripts/build_reader_guide.py

# 演示视频（需先启动实机/演示页面并录制）
python scripts/record_demo.py
python scripts/build_demo_video.py
```

## 真实性说明

- 界面截图/视频来自本机实机页面，`source=mqtt`，设备为 ESP32-S3 + DHT11；
- DHT11 已实测（24–26℃、48–52%RH，10 分钟），未接 OLED/继电器，不声称执行器已验收；
- 硬件照片为实拍；接线以开发板丝印/本仓库 `firmware/README.md` 为准；
- 37 个自动化测试为本机实际运行结果，可用 `test.bat` 复现。
