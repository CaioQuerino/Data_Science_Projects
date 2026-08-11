from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.database.repositories.glucose import GlucoseRepository
from app.database.repositories.users import UserRepository


class GlucoseService:
    def __init__(self, db_path: str | Path | None = None):
        self.users = UserRepository(db_path)
        self.readings = GlucoseRepository(db_path)

    def _user_id(self) -> int:
        user = self.users.ensure_default()
        return int(user["id"])

    def register(self, glucose_mg_dl: float, measured_at: str | datetime, source: str = "manual", context: str | None = None, notes: str | None = None) -> int:
        return self.readings.add(self._user_id(), measured_at, glucose_mg_dl, source, context, notes)

    def history(self, limit: int = 200):
        return self.readings.list(self._user_id(), limit)
