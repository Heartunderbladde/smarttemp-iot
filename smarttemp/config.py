"""环境配置。

原则：所有可变参数走环境变量，代码中只保留安全的默认值；
密钥不写入仓库，示例见 ``.env.example``。
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _as_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _as_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _as_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _load_dotenv() -> None:
    """读取项目根目录 .env（不覆盖已存在的系统环境变量）。

    只实现 KEY=VALUE 与简单引号，避免为了一个配置文件再引入依赖。
    """

    path = BASE_DIR / ".env"
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def load_config() -> dict:
    """把环境变量转换成 Flask config 字典。"""

    _load_dotenv()

    mqtt_enabled = _as_bool("MQTT_ENABLED", False)
    student_id = os.getenv("MQTT_STUDENT_ID", "0000").strip() or "0000"
    prefix = os.getenv("MQTT_TOPIC_PREFIX", f"sc104/{student_id}").strip()

    return {
        "SECRET_KEY": os.getenv("SECRET_KEY", "dev-only-change-me"),
        "DATABASE_PATH": os.getenv(
            "DATABASE_PATH", str(BASE_DIR / "data" / "smarttemp.db")
        ),
        "DEMO_MODE": _as_bool("SMARTTEMP_DEMO", not mqtt_enabled),
        "MQTT_ENABLED": mqtt_enabled,
        "MQTT_HOST": os.getenv("MQTT_HOST", "broker.emqx.io"),
        "MQTT_PORT": _as_int("MQTT_PORT", 1883),
        "MQTT_USERNAME": os.getenv("MQTT_USERNAME", ""),
        "MQTT_PASSWORD": os.getenv("MQTT_PASSWORD", ""),
        "MQTT_TLS": _as_bool("MQTT_TLS", False),
        "MQTT_TOPIC_PREFIX": prefix,
        "MQTT_CLIENT_ID": os.getenv("MQTT_CLIENT_ID", f"smarttemp-server-{os.getpid()}"),
        "TARGET_DEFAULT": _as_float("TARGET_DEFAULT", 24.0),
        "CONTROL_HYSTERESIS": _as_float("CONTROL_HYSTERESIS", 0.5),
        "SAMPLE_INTERVAL": _as_int("SAMPLE_INTERVAL", 3),
        "STALE_AFTER": _as_int("STALE_AFTER", 20),
        "RETENTION_DAYS": _as_int("RETENTION_DAYS", 14),
        "START_BACKGROUND": _as_bool("START_BACKGROUND", True),
        "CONTROL_TOKEN": os.getenv("CONTROL_TOKEN", ""),
        "HOST": os.getenv("HOST", "127.0.0.1"),
        "PORT": _as_int("PORT", 5000),
        "DEBUG": _as_bool("FLASK_DEBUG", False),
    }
