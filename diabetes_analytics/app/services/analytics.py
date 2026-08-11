from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.database.models import InsulinMathResult, MealPeriod
from app.database.repositories.base import RepositoryBase
from app.database.repositories.configuration import ConfigurationRepository
from app.database.repositories.users import UserRepository
from app.domain.insulin.service import InsulinService, parse_datetime
from app.domain.meals.service import MealService


class AnalyticsService:
    """Cálculos transparentes para análise pessoal, sem finalidade prescritiva."""

    def __init__(self, db_path: str | Path | None = None):
        self.db_path = db_path
        self.users = UserRepository(db_path)
        self.config = ConfigurationRepository(db_path)
        self.base = RepositoryBase(db_path)
        self.insulin = InsulinService(db_path)
        self.meals = MealService(db_path)

    def _user_id(self) -> int:
        return int(self.users.ensure_default()["id"])

    def calculate_insulin_math(self, glucose_mg_dl: float, carbohydrates_g: float, period: str | MealPeriod, at: str | datetime) -> InsulinMathResult:
        user_id = self._user_id()
        config = self.config.describe(user_id)
        normalized_period = MealPeriod.coerce(period)
        ic_ratio = float(config["period_ratios"].get(normalized_period, config["default_ic_ratio_g_per_u"]))
        target = float(config["target_glucose_mg_dl"])
        sensitivity = float(config["sensitivity_mg_dl_per_u"])
        carb_component = max(0.0, float(carbohydrates_g)) / ic_ratio
        correction = (float(glucose_mg_dl) - target) / sensitivity
        iob = self.insulin.iob_at(at)
        estimated_total = max(0.0, carb_component + correction - iob)
        return InsulinMathResult(round(carb_component, 3), round(correction, 3), round(iob, 3), round(estimated_total, 3), target, sensitivity, ic_ratio)

    def historical_macro_impact(self, limit: int = 500) -> list[dict]:
        user_id = self._user_id()
        meals = self.base.fetchall("SELECT * FROM meals WHERE user_id = ? ORDER BY consumed_at ASC LIMIT ?", (user_id, limit))
        readings = self.base.fetchall("SELECT * FROM glucose_readings WHERE user_id = ? ORDER BY measured_at ASC", (user_id,))
        output = []
        for meal in meals:
            meal_time = parse_datetime(meal["consumed_at"])
            meal_detail = self.meals.get_meal(meal["id"])
            before = []
            after = []
            for reading in readings:
                reading_time = parse_datetime(reading["measured_at"])
                delta_minutes = (reading_time - meal_time).total_seconds() / 60
                if -45 <= delta_minutes <= 0:
                    before.append(reading)
                if 45 <= delta_minutes <= 180:
                    after.append(reading)
            if not before or not after:
                continue
            baseline = float(sorted(before, key=lambda r: abs((parse_datetime(r["measured_at"]) - meal_time).total_seconds()))[0]["glucose_mg_dl"])
            post = float(sorted(after, key=lambda r: abs((parse_datetime(r["measured_at"]) - (meal_time + timedelta(minutes=90))).total_seconds()))[0]["glucose_mg_dl"])
            totals = meal_detail["totals"]
            output.append({
                "meal_id": meal["id"], "period": meal["period"], "carbohydrates_g": round(totals.carbohydrates_g, 2),
                "protein_g": round(totals.protein_g, 2), "fat_g": round(totals.fat_g, 2), "fiber_g": round(totals.fiber_g, 2),
                "baseline_glucose_mg_dl": baseline, "postmeal_glucose_mg_dl": post, "delta_mg_dl": round(post - baseline, 2),
            })
        return output
