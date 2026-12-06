"""SQLite 持久层。

设计取舍：
- 不引入 ORM，课程项目依赖越少越容易交接；
- 每个请求/线程使用独立连接，开启 WAL，避免 Flask 多线程与 MQTT 线程竞争；
- 时间统一存 Unix 秒（REAL），展示层再转 ISO 8601，规避时区歧义。
"""

from __future__ import annotations

import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          REAL    NOT NULL,
    temperature REAL    NOT NULL,
    humidity    REAL    NOT NULL,
    device_id   TEXT    NOT NULL DEFAULT 'esp32-01',
    source      TEXT    NOT NULL DEFAULT 'mqtt',
    seq         INTEGER,
    created_at  REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_readings_ts ON readings(ts);

CREATE TABLE IF NOT EXISTS settings (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS commands (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    ts                 REAL    NOT NULL,
    target_temperature REAL    NOT NULL,
    source             TEXT    NOT NULL,
    request_id         TEXT,
    published          INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_commands_ts ON commands(ts);

CREATE TABLE IF NOT EXISTS events (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ts      REAL    NOT NULL,
    level   TEXT    NOT NULL DEFAULT 'info',
    code    TEXT    NOT NULL,
    message TEXT    NOT NULL,
    detail  TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_ts ON events(ts);
"""


class Store:
    """面向业务的最小数据访问对象。"""

    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000")
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript(SCHEMA)

    # ------------------------------------------------------------------ readings
    def add_reading(
        self,
        temperature: float,
        humidity: float,
        device_id: str = "esp32-01",
        source: str = "mqtt",
        seq: int | None = None,
        ts: float | None = None,
    ) -> dict[str, Any]:
        timestamp = float(ts if ts is not None else time.time())
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO readings
                    (ts, temperature, humidity, device_id, source, seq, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    timestamp,
                    float(temperature),
                    float(humidity),
                    device_id,
                    source,
                    seq,
                    time.time(),
                ),
            )
            row = conn.execute(
                "SELECT * FROM readings WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return dict(row)

    def latest_reading(self) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM readings ORDER BY ts DESC, id DESC LIMIT 1"
            ).fetchone()
        return dict(row) if row else None

    def readings_since(
        self, since_ts: float, limit: int = 300
    ) -> list[dict[str, Any]]:
        """返回时间窗内最近 N 条，再按时间升序返回，适合直接画图。"""

        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM readings
                    WHERE ts >= ?
                    ORDER BY ts DESC, id DESC
                    LIMIT ?
                ) ORDER BY ts ASC, id ASC
                """,
                (float(since_ts), max(1, int(limit))),
            ).fetchall()
        return [dict(row) for row in rows]

    def readings_window(
        self, since_ts: float, now_ts: float, limit: int = 180
    ) -> list[dict[str, Any]]:
        """按时间桶聚合，保证长区间也能在固定点数内展示完整趋势。

        直接取「最近 N 条」会让 24 小时图只显示最后几分钟；这里把窗口切成
        ``limit`` 个桶，每桶取均值，横轴始终覆盖完整时间范围。
        """

        span = max(1.0, float(now_ts) - float(since_ts))
        bucket = max(1.0, span / max(1, int(limit)))
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT MAX(id)             AS id,
                       MAX(ts)             AS ts,
                       AVG(temperature)    AS temperature,
                       AVG(humidity)       AS humidity,
                       MAX(device_id)      AS device_id,
                       MAX(source)         AS source,
                       COUNT(*)            AS bucket_count
                FROM readings
                WHERE ts >= ?
                GROUP BY CAST((ts - ?) / ? AS INTEGER)
                ORDER BY ts ASC
                """,
                (float(since_ts), float(since_ts), bucket),
            ).fetchall()
        return [dict(row) for row in rows]

    def count_readings(self) -> int:
        with self.connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM readings").fetchone()
        return int(row["n"])

    def stats_since(self, since_ts: float) -> dict[str, Any]:
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*)              AS samples,
                       AVG(temperature)      AS avg_temperature,
                       MIN(temperature)      AS min_temperature,
                       MAX(temperature)      AS max_temperature,
                       AVG(humidity)         AS avg_humidity,
                       MIN(humidity)         AS min_humidity,
                       MAX(humidity)         AS max_humidity
                FROM readings WHERE ts >= ?
                """,
                (float(since_ts),),
            ).fetchone()

        def rounded(value: Any, digits: int = 1) -> float | None:
            return round(float(value), digits) if value is not None else None

        return {
            "samples": int(row["samples"]),
            "avg_temperature": rounded(row["avg_temperature"]),
            "min_temperature": rounded(row["min_temperature"]),
            "max_temperature": rounded(row["max_temperature"]),
            "avg_humidity": rounded(row["avg_humidity"]),
            "min_humidity": rounded(row["min_humidity"]),
            "max_humidity": rounded(row["max_humidity"]),
        }

    def purge_before(self, before_ts: float) -> int:
        with self.connect() as conn:
            cursor = conn.execute("DELETE FROM readings WHERE ts < ?", (before_ts,))
        return int(cursor.rowcount or 0)

    # ------------------------------------------------------------------ settings
    def get_target(self, default: float = 24.0) -> float:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT value FROM settings WHERE key = 'target_temperature'"
            ).fetchone()
        if not row:
            return float(default)
        try:
            return float(row["value"])
        except (TypeError, ValueError):
            return float(default)

    def ensure_default_target(self, value: float) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO settings (key, value, updated_at)
                VALUES ('target_temperature', ?, ?)
                ON CONFLICT(key) DO NOTHING
                """,
                (str(float(value)), time.time()),
            )

    def set_target(
        self,
        value: float,
        source: str = "api",
        request_id: str | None = None,
        published: bool = False,
    ) -> dict[str, Any]:
        now = time.time()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO settings (key, value, updated_at)
                VALUES ('target_temperature', ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
                """,
                (str(float(value)), now),
            )
            cursor = conn.execute(
                """
                INSERT INTO commands
                    (ts, target_temperature, source, request_id, published)
                VALUES (?, ?, ?, ?, ?)
                """,
                (now, float(value), source, request_id, int(published)),
            )
            row = conn.execute(
                "SELECT * FROM commands WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return dict(row)

    def last_command(self) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM commands ORDER BY ts DESC, id DESC LIMIT 1"
            ).fetchone()
        return dict(row) if row else None

    # ------------------------------------------------------------------ events
    def add_event(
        self,
        level: str,
        code: str,
        message: str,
        detail: dict[str, Any] | None = None,
        ts: float | None = None,
    ) -> dict[str, Any]:
        timestamp = float(ts if ts is not None else time.time())
        payload = json.dumps(detail, ensure_ascii=False) if detail else None
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO events (ts, level, code, message, detail)
                VALUES (?, ?, ?, ?, ?)
                """,
                (timestamp, level, code, message, payload),
            )
            row = conn.execute(
                "SELECT * FROM events WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return dict(row)

    def recent_events(self, limit: int = 10) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM events ORDER BY ts DESC, id DESC LIMIT ?",
                (max(1, int(limit)),),
            ).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------ health
    def check(self) -> bool:
        try:
            with self.connect() as conn:
                conn.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False
