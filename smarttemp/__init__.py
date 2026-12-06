"""SmartTemp 应用工厂。

保持 ``create_app`` 为唯一装配入口，测试、WSGI 和命令行都复用它，
避免出现「本机能跑、部署环境另一套逻辑」的问题。
"""

from __future__ import annotations

import time
from pathlib import Path

from flask import Flask

from .api import api_bp
from .config import load_config
from .db import Store
from .runtime import Runtime
from .services.simulator import seed_demo_history
from .web import web_bp

__version__ = "0.2.0"

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(overrides: dict | None = None) -> Flask:
    """创建并装配 Flask 应用。

    Args:
        overrides: 仅测试或特殊部署使用的配置覆盖，优先级最高。

    Returns:
        已完成数据库、蓝图和后台运行时初始化的 Flask 实例。
    """

    app = Flask(
        __name__,
        static_folder=str(BASE_DIR / "static"),
        template_folder=str(BASE_DIR / "templates"),
    )
    app.config.from_mapping(load_config())
    if overrides:
        app.config.update(overrides)

    app.config["START_TIME"] = time.time()
    app.config["APP_VERSION"] = __version__
    app.json.ensure_ascii = False

    database_path = app.config["DATABASE_PATH"]
    store = Store(database_path)
    store.init_schema()
    store.ensure_default_target(float(app.config["TARGET_DEFAULT"]))
    app.extensions["store"] = store

    # 演示模式首次启动时补一段历史数据，让图表和答辩演示不是空白。
    if app.config["DEMO_MODE"] and store.count_readings() == 0:
        seed_demo_history(store, app.config)

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    runtime = Runtime(app, store)
    app.extensions["runtime"] = runtime
    if app.config["START_BACKGROUND"] and not app.config["TESTING"]:
        runtime.start()

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; "
            "style-src 'self' 'unsafe-inline'; script-src 'self'; "
            "connect-src 'self'; font-src 'self'; frame-ancestors 'none'",
        )
        return response

    return app
