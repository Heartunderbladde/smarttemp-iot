"""页面路由。"""

from __future__ import annotations

from flask import Blueprint, current_app, render_template

web_bp = Blueprint("web", __name__)


@web_bp.get("/")
def index():
    return render_template(
        "index.html",
        app_version=current_app.config.get("APP_VERSION", "dev"),
        demo_mode=bool(current_app.config.get("DEMO_MODE")),
    )
