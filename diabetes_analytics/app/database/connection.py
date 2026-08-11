from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from app.config.settings import Settings

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    settings = Settings.from_env()
    path = Path(db_path or settings.database_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


@contextmanager
def connection_scope(db_path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    connection = get_connection(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path | None = None) -> Path:
    settings = Settings.from_env()
    path = Path(db_path or settings.database_path).expanduser()
    with connection_scope(path) as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        user = connection.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()
        if user is None:
            connection.execute(
                "INSERT INTO users(name, timezone, created_at) VALUES (?, ?, ?)",
                ("Usuário principal", settings.timezone, utc_now_iso()),
            )
            user = connection.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()
        config = connection.execute("SELECT id FROM configurations WHERE user_id = ?", (user["id"],)).fetchone()
        if config is None:
            now = utc_now_iso()
            connection.execute(
                """INSERT INTO configurations
                   (user_id, target_glucose_mg_dl, sensitivity_mg_dl_per_u,
                    default_ic_ratio_g_per_u, iob_duration_hours, created_at, updated_at)
                   VALUES (?, 110, 40, 15, 4, ?, ?)""",
                (user["id"], now, now),
            )
            config_id = connection.execute("SELECT last_insert_rowid()").fetchone()[0]
            for period in ("CAFÉ DA MANHÃ", "COLAÇÃO", "ALMOÇO", "LANCHE", "JANTAR", "CEIA"):
                connection.execute(
                    "INSERT INTO period_settings(configuration_id, period, ic_ratio_g_per_u) VALUES (?, ?, 15)",
                    (config_id, period),
                )
    return path
