from __future__ import annotations

from datetime import datetime
from app.database.connection import connection_scope, utc_now_iso
from app.database.repositories.base import RepositoryBase


class InsulinRepository(RepositoryBase):
    def add(self, user_id: int, applied_at: str | datetime, units: float, insulin_type: str = "rapid", notes: str | None = None) -> int:
        if units <= 0 or units > 200:
            raise ValueError("A aplicação deve estar entre 0 e 200 unidades.")
        if insulin_type not in {"rapid", "short", "basal", "other"}:
            raise ValueError("Tipo de insulina inválido.")
        timestamp = applied_at.isoformat() if isinstance(applied_at, datetime) else str(applied_at)
        return self.execute(
            """INSERT INTO insulin_applications(user_id, applied_at, units, insulin_type, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, timestamp, float(units), insulin_type, notes, utc_now_iso()),
        )

    def list(self, user_id: int, limit: int = 200):
        return self.fetchall(
            "SELECT * FROM insulin_applications WHERE user_id = ? ORDER BY applied_at DESC LIMIT ?",
            (user_id, int(limit)),
        )

    def before(self, user_id: int, at: str | datetime):
        timestamp = at.isoformat() if isinstance(at, datetime) else str(at)
        return self.fetchall(
            "SELECT * FROM insulin_applications WHERE user_id = ? AND applied_at <= ? ORDER BY applied_at DESC",
            (user_id, timestamp),
        )
