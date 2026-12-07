"""录制 40–60 秒的实机/MQTT 操作视频（WebM）。

前置：
    .\run-live.bat
    pip install -r requirements-docs.txt

运行：
    python scripts/record_demo.py
输出：
    .tmp/demo-raw.webm
"""

from __future__ import annotations

from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".tmp" / "demo-raw.webm"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    with sync_playwright() as playwright:
        launch = {"headless": True, "args": ["--disable-gpu", "--no-sandbox"]}
        if Path(edge).exists():
            launch["executable_path"] = edge
        browser = playwright.chromium.launch(**launch)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(OUT.parent),
            record_video_size={"width": 1280, "height": 720},
        )
        page = context.new_page()
        page.goto("http://127.0.0.1:5000/", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(4000)

        # 1. 图表
        page.locator(".chart-card").scroll_into_view_if_needed()
        page.wait_for_timeout(2000)
        page.locator('#range-tabs button[data-hours="6"]').click()
        page.wait_for_timeout(2500)
        page.locator('#metric-tabs button[data-metric="humidity"]').click()
        page.wait_for_timeout(2200)
        page.locator('#metric-tabs button[data-metric="temperature"]').click()
        page.wait_for_timeout(1500)

        # 2. 目标下发
        page.locator(".control-card").scroll_into_view_if_needed()
        page.wait_for_timeout(1500)
        page.locator('[data-target="22"]').click()
        page.wait_for_timeout(1200)
        page.locator("#apply-target").click()
        page.wait_for_timeout(3500)

        # 3. 回到顶部 / 系统状态
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        page.wait_for_timeout(2500)
        page.locator(".system-card").scroll_into_view_if_needed()
        page.wait_for_timeout(3000)
        page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        page.wait_for_timeout(2500)

        video = page.video
        context.close()
        browser.close()
        assert video is not None
        source = Path(video.path())
        shutil.copyfile(source, OUT)
    print(f"已录制 {OUT}（{OUT.stat().st_size / 1024:.0f} KB）")


if __name__ == "__main__":
    main()
