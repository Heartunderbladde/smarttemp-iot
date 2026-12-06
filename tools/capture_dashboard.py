r"""生成文档 / PPT 用的整页仪表盘截图。

前置：
    pip install -r requirements-docs.txt
    .\scripts\run-demo.ps1       # 另开终端，默认 5000 端口

用法：
    python tools/capture_dashboard.py --url http://127.0.0.1:5000
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("缺少 playwright，请先 pip install -r requirements-docs.txt", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:5000")
    parser.add_argument("--out", default="docs/assets/dashboard.png")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=1100)
    parser.add_argument("--wait", type=int, default=3500)
    parser.add_argument(
        "--edge",
        default=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        help="本机 Edge 路径；不存在时退回 Playwright 自带 Chromium",
    )
    args = parser.parse_args()

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        launch = {"headless": True, "args": ["--disable-gpu"]}
        if Path(args.edge).exists():
            launch["executable_path"] = args.edge
        browser = playwright.chromium.launch(**launch)
        page = browser.new_page(
            viewport={"width": args.width, "height": args.height},
            device_scale_factor=1,
        )
        errors: list[str] = []
        page.on(
            "console",
            lambda message: errors.append(f"{message.type}: {message.text}")
            if message.type == "error"
            else None,
        )
        page.on("pageerror", lambda error: errors.append(f"pageerror: {error}"))

        page.goto(args.url, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(args.wait)
        page.screenshot(path=str(output), full_page=True)
        browser.close()

    print(f"已保存 {output}（{output.stat().st_size / 1024:.0f} KB）")
    if errors:
        print("浏览器控制台错误：")
        for error in errors:
            print(" -", error)


if __name__ == "__main__":
    main()
