from __future__ import annotations

from datetime import datetime
from app.database.connection import connection_scope, utc_now_iso
from app.database.repositories.base import RepositoryBase


class GlucoseRepository(RepositoryBase):
    def add(self, user_id: int, measured_at: str | datetime, glucose_mg_dl: float, source: str = "manual", context: str | None = None, notes: str | None = None) -> int:
        if glucose_mg_dl <= 0 or glucose_mg_dl > 1000:
            raise ValueError("A glicemia deve estar entre 0 e 1000 mg/dL.")
        timestamp = measured_at.isoformat() if isinstance(measured_at, datetime) else str(measured_at)
        if source not in {"manual", "sensor", "import"}:
            raise ValueError("Fonte inválida. Use manual, sensor ou import.")
        return self.execute(
            """INSERT INTO glucose_readings(user_id, measured_at, glucose_mg_dl, source, context, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, timestamp, float(glucose_mg_dl), source, context, notes, utc_now_iso()),
        )

    def list(self, user_id: int, limit: int = 200):
        return self.fetchall(
            "SELECT * FROM glucose_readings WHERE user_id = ? ORDER BY measured_at DESC LIMIT ?",
            (user_id, int(limit)),
        )

    def chronological(self, user_id: int):
        return self.fetchall(
            "SELECT * FROM glucose_readings WHERE user_id = ? ORDER BY measured_at ASC, id ASC",
            (user_id,),
        )
