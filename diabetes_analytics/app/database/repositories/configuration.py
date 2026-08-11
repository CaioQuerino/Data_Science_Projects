from __future__ import annotations

from app.database.connection import connection_scope, utc_now_iso
from app.database.models import MealPeriod
from app.database.repositories.base import RepositoryBase


class ConfigurationRepository(RepositoryBase):
    def get_for_user(self, user_id: int):
        return self.fetchone("SELECT * FROM configurations WHERE user_id = ?", (user_id,))

    def get_period_settings(self, configuration_id: int):
        rows = self.fetchall(
            "SELECT period, ic_ratio_g_per_u FROM period_settings WHERE configuration_id = ? ORDER BY rowid",
            (configuration_id,),
        )
        return {row["period"]: row["ic_ratio_g_per_u"] for row in rows}

    def update(self, user_id: int, target: float, sensitivity: float, default_ic: float, iob_hours: float, period_ratios: dict[str, float]) -> None:
        if target <= 0 or sensitivity <= 0 or default_ic <= 0 or iob_hours <= 0:
            raise ValueError("Os parâmetros da configuração devem ser positivos.")
        normalized = {MealPeriod.coerce(k): float(v) for k, v in period_ratios.items()}
        missing = set(MealPeriod.values()) - set(normalized)
        if missing or any(value <= 0 for value in normalized.values()):
            raise ValueError("Informe uma relação I:C positiva para cada período alimentar.")
        now = utc_now_iso()
        with connection_scope(self.db_path) as connection:
            connection.execute(
                """UPDATE configurations SET target_glucose_mg_dl = ?, sensitivity_mg_dl_per_u = ?,
                   default_ic_ratio_g_per_u = ?, iob_duration_hours = ?, updated_at = ? WHERE user_id = ?""",
                (target, sensitivity, default_ic, iob_hours, now, user_id),
            )
            config = connection.execute("SELECT id FROM configurations WHERE user_id = ?", (user_id,)).fetchone()
            if not config:
                raise ValueError("Configuração do usuário não encontrada.")
            for period, ratio in normalized.items():
                connection.execute(
                    "UPDATE period_settings SET ic_ratio_g_per_u = ? WHERE configuration_id = ? AND period = ?",
                    (ratio, config["id"], period),
                )

    def describe(self, user_id: int) -> dict:
        config = self.get_for_user(user_id)
        if not config:
            raise ValueError("Configuração do usuário não encontrada.")
        result = dict(config)
        result["period_ratios"] = self.get_period_settings(config["id"])
        return result
