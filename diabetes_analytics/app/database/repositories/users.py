from __future__ import annotations

from app.database.connection import connection_scope, utc_now_iso
from app.database.repositories.base import RepositoryBase


class UserRepository(RepositoryBase):
    def get_default(self):
        return self.fetchone("SELECT * FROM users ORDER BY id LIMIT 1")

    def ensure_default(self, name: str = "Usuário principal", timezone_name: str = "America/Sao_Paulo"):
        user = self.get_default()
        if user:
            return user
        user_id = self.execute(
            "INSERT INTO users(name, timezone, created_at) VALUES (?, ?, ?)",
            (name, timezone_name, utc_now_iso()),
        )
        return self.fetchone("SELECT * FROM users WHERE id = ?", (user_id,))
