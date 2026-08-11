from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from app.database.repositories.insulin import InsulinRepository
from app.database.repositories.users import UserRepository
from app.database.repositories.configuration import ConfigurationRepository


def parse_datetime(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    text = str(value).replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


class InsulinService:
    def __init__(self, db_path: str | Path | None = None):
        self.db_path = db_path
        self.users = UserRepository(db_path)
        self.insulin = InsulinRepository(db_path)
        self.config = ConfigurationRepository(db_path)

    def _user_id(self) -> int:
        return int(self.users.ensure_default()["id"])

    def register(self, units: float, applied_at: str | datetime, insulin_type: str = "rapid", notes: str | None = None) -> int:
        return self.insulin.add(self._user_id(), applied_at, units, insulin_type, notes)

    def iob_at(self, at: str | datetime, include_types: tuple[str, ...] = ("rapid", "short")) -> float:
        user_id = self._user_id()
        configuration = self.config.get_for_user(user_id)
        duration_hours = float(configuration["iob_duration_hours"] if configuration else 4.0)
        moment = parse_datetime(at)
        total = 0.0
        for row in self.insulin.before(user_id, at):
            if row["insulin_type"] not in include_types:
                continue
            applied = parse_datetime(row["applied_at"])
            elapsed_hours = (moment - applied).total_seconds() / 3600
            if 0 <= elapsed_hours < duration_hours:
                remaining_fraction = max(0.0, 1.0 - elapsed_hours / duration_hours)
                total += float(row["units"]) * remaining_fraction
        return round(total, 3)

    def history(self, limit: int = 100):
        return self.insulin.list(self._user_id(), limit)
