"""WSGI 入口，供 gunicorn / waitress 等生产服务器使用。

示例：
    waitress-serve --listen=0.0.0.0:5000 wsgi:app
"""

from smarttemp import create_app

app = create_app()
