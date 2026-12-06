"""支持 ``python -m smarttemp`` 启动。"""

from . import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host=app.config["HOST"],
        port=int(app.config["PORT"]),
        debug=bool(app.config["DEBUG"]),
        use_reloader=False,
        threaded=True,
    )
