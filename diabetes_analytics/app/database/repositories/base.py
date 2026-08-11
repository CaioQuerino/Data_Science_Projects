from __future__ import annotations

from pathlib import Path
from typing import Any

from app.database.connection import connection_scope


class RepositoryBase:
    def __init__(self, db_path: str | Path | None = None):
        self.db_path = db_path

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        with connection_scope(self.db_path) as connection:
            cursor = connection.execute(sql, params)
            return int(cursor.lastrowid)

    def fetchone(self, sql: str, params: tuple[Any, ...] = ()):
        with connection_scope(self.db_path) as connection:
            return connection.execute(sql, params).fetchone()

    def fetchall(self, sql: str, params: tuple[Any, ...] = ()):
        with connection_scope(self.db_path) as connection:
            return connection.execute(sql, params).fetchall()
