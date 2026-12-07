# 交付物清单（v1.0.0）

| 文件 | 状态 | 说明 |
|---|---|---|
| `SmartTemp_项目概览.pdf` | ✅ | 2 页，项目整体说明、文件清单、结果与边界 |
| `SmartTemp_汇报PPT_v1.0.pptx` | ✅ | 12 页，课程项目提交版，含备注、实机截图、架构/实物照片 |
| `SmartTemp_汇报PPT_v1.0.pdf` | ✅ | PPT 导出备份，避免评审电脑字体缺失 |
| `SmartTemp_项目报告.docx` | ✅ | 26 页，含摘要、目录、7 章、参考文献、附录 |
| `SmartTemp_项目报告.pdf` | ✅ | 报告导出备份 |
| `SmartTemp_演示视频.mp4` | ✅ | 35.8 秒，1280×720，DHT11 + MQTT 实机录屏（无字幕） |
| `SmartTemp_演示视频_字幕版.mp4` | ✅ | 同上，底部烧录旁白字幕，可直接对着念 |
| `SmartTemp_演示视频.srt` | ✅ | 字幕文件，可导入剪映/播放器 |
| `SmartTemp_视频旁白稿.pdf` | ✅ | 36 秒主视频的 1 页旁白稿 |
| `SmartTemp_完整演示_90秒.mp4` | ✅ | **最终主视频**：接线 + 网页快速演示 + 数据链路，89.5 秒，字幕即旁白 |
| `SmartTemp_完整演示_90秒.md` | ✅ | 90 秒逐句旁白稿 |
| `SmartTemp_网页演示_36秒.mp4` | ✅ | 干净网页录屏，供 90 秒版剪辑使用 |
| `SmartTemp_接线讲解_1分钟.mp4` | ✅ | 60 秒接线讲解，字幕已烧录，无配音 |
| `SmartTemp_接线讲解_1分钟.md` | ✅ | 1 分钟接线讲解逐句稿 |
| `docs/assets/hardware-dht11.jpg` | ✅ | DHT11 + ESP32-S3 实拍，已用于 PPT 第 5 页/报告图 5-2 |

## 文件用途

- **项目概览**：用于快速了解项目范围、结果和边界；
- **PPT**：概览；第 8 页展示实机界面，视频可单独播放；
- **报告**：课程提交；正文约 1.2 万字（含图表/附录），按 A4 排版；
- **视频**：`演示视频_字幕版.mp4` 已带字幕，可边看边念；`视频旁白稿.pdf` 为打印版；
- **配音**：录完用剪映/ffmpeg 把录音合到视频，保留 36 秒左右；
- **PDF**：防止评审电脑 Office 字体/版本差异。

## 提交前检查

- [ ] 封面姓名/学号正确：龙昊翔 / 23089055；课程分组：汤梓俊 / 张文杰 / 奚俊戈；
- [ ] 12 页 PPT 无溢出、无错别字；
- [ ] 第 8 页截图与最终页面一致（当前为实机 MQTT）；
- [ ] 第 5 页实拍照片清晰；正文/指南中说明 OLED/继电器未接；
- [ ] 第 9 页测试数字与报告一致（37 passed）；
- [ ] 第 11 页任务数字与看板一致（39 任务 / 29 完成 / 2 阻塞）；
- [ ] 演示视频本地可播放；字幕版/旁白稿已核对；
- [ ] 配音音量正常、无键盘/风扇噪音；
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

# 项目概览（DOCX + PDF）
python scripts/build_project_overview.py

# 视频旁白稿（DOCX + PDF）
python scripts/build_narration_script.py

# 演示视频（需先启动实机/演示页面并录制）
python scripts/record_demo.py
python scripts/build_demo_video.py
```

## 真实性说明

- 界面截图/视频来自本机实机页面，`source=mqtt`，设备为 ESP32-S3 + DHT11；
- DHT11 已实测（24–26℃、48–52%RH，10 分钟），未接 OLED/继电器，不声称执行器已验收；
- 硬件照片为实拍；接线以开发板丝印/本仓库 `firmware/README.md` 为准；
- 37 个自动化测试为本机实际运行结果，可用 `test.bat` 复现。
