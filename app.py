"""本地启动入口：``python app.py``。

刻意关闭 Flask 自动重载器：演示模拟器是后台线程，重载会创建两份运行时，
导致数据重复写入。需要热重载时请使用 ``flask run --no-reload``。
"""

from __future__ import annotations

from smarttemp import create_app

app = create_app()

if __name__ == "__main__":
    config = app.config
    print("=" * 62)
    print("  SmartTemp 智温云控 · 环境监测与温控系统")
    print(f"  模式: {'DEMO 演示' if config['DEMO_MODE'] else 'LIVE'}")
    print(f"  访问: http://{config['HOST']}:{config['PORT']}")
    print(f"  文档: README.md  |  健康检查: /api/health")
    print("=" * 62)
    app.run(
        host=config["HOST"],
        port=int(config["PORT"]),
        debug=bool(config["DEBUG"]),
        use_reloader=False,
        threaded=True,
    )
