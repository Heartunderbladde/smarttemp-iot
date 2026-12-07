"""根据导出的 PDF，回填项目报告目录页码。

用法：
    python scripts/update_report_toc.py
前置：
    deliverables/SmartTemp_项目报告.pdf 已由当前 docx 导出。
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "deliverables" / "SmartTemp_项目报告.docx"
PDF = ROOT / "deliverables" / "SmartTemp_项目报告.pdf"

# TOC 文本 -> 正文中可唯一定位的短句（正文用宋体，PDF 文本提取稳定）
KEYS = {
    "1  绪论": "温度是室内环境最基础",
    "1.1  研究背景": "温度是室内环境最基础",
    "1.2  项目意义": "本项目的意义不在于",
    "1.3  相关工作": "现有方案大致分为三类",
    "1.4  主要工作": "完成 ESP32-S3 设备端固件",
    "2  需求分析": "系统面向三类用户",
    "2.1  场景与用户": "系统面向三类用户",
    "2.2  功能需求": "根据场景将需求划分",
    "2.3  非功能需求": "首屏 ≤ 2s",
    "2.4  范围与验收": "项目范围包括设备端",
    "3  系统设计": "系统遵循五个原则",
    "3.1  设计原则与总体架构": "系统遵循五个原则",
    "3.2  硬件设计": "硬件以 ESP32-S3 为核心",
    "3.3  软件分层": "服务端分为展示、接口",
    "3.4  数据库设计": "数据库采用 SQLite WAL",
    "3.5  接口设计": "外部接口分为 MQTT",
    "3.6  关键算法": "温控采用带滞回",
    "3.7  异常与安全": "安全方面，所有 SQL",
    "4  系统实现": "开发环境为 Windows 11",
    "4.1  开发环境": "开发环境为 Windows 11",
    "4.2  设备端实现": "固件采用 MicroPython",
    "4.3  服务端实现": "服务端用 create_app",
    "4.4  前端实现": "前端没有构建步骤",
    "4.5  演示模式与部署": "演示模式由 ThermalSimulator",
    "5  系统测试": "测试分为单元、接口",
    "5.1  测试策略与环境": "测试分为单元、接口",
    "5.2  自动化测试结果": "在项目虚拟环境中执行 pytest",
    "5.3  手工测试与性能": "前端在 1440",
    "5.4  缺陷与局限": "开发中修复的典型问题",
    "6  项目管理与个人交付": "本项目课程分组为",
    "6.1  计划与范围调整": "本项目课程分组为",
    "6.2  Git 与工程化": "代码使用 Git 管理",
    "6.3  风险与交接": "主要风险包括硬件/传感器不可用",
    "7  总结与展望": "本文完成了一套",
    "7.1  工作总结": "本文完成了一套",
    "7.2  主要特色": "带 ±0.5℃ 滞回的目标温度控制",
    "7.3  不足与展望": "不足：DHT11 未做标准温度计校准",
    "参考文献": "[1] Espressif Systems",
    "附录 A  接口清单": "附录 A",
    "附录 B  数据库 DDL": "附录 B",
    "附录 C  运行与提交": "附录 C",
}


def norm(text: str) -> str:
    return re.sub(r"\s+", "", text)


def main() -> None:
    reader = PdfReader(PDF)
    pages = [norm(page.extract_text() or "") for page in reader.pages]
    body_start = 0
    anchor = norm("温度是室内环境最基础")
    for index, text in enumerate(pages):
        if anchor in text:
            body_start = index
            break
    page_map = {}
    for title, key in KEYS.items():
        needle = norm(key)
        for index in range(body_start, len(pages)):
            if needle in pages[index]:
                page_map[title] = index + 1
                break
        else:
            print("未找到:", title, "->", key)

    document = Document(DOCX)
    updated = 0
    for paragraph in document.paragraphs:
        text = paragraph.text
        if "\t" not in text:
            continue
        title = text.split("\t", 1)[0].strip()
        if title not in page_map:
            continue
        page = str(page_map[title])
        if paragraph.runs:
            for run in reversed(paragraph.runs):
                if run.text.startswith("\t"):
                    run.text = "\t" + page
                    updated += 1
                    break
    document.save(DOCX)
    print(f"更新 {updated}/{len(page_map)} 条目录页码")
    for title, page in page_map.items():
        print(f"{page:>3}  {title}")


if __name__ == "__main__":
    main()
