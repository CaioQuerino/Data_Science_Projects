from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.database.repositories.base import RepositoryBase
from app.database.repositories.configuration import ConfigurationRepository
from app.database.repositories.users import UserRepository
from app.domain.insulin.service import InsulinService, parse_datetime
from app.domain.meals.service import MealService

FEATURE_COLUMNS = [
    "glucose_current", "glucose_previous", "hour", "meal_period", "carbohydrates",
    "protein", "fat", "fiber", "active_insulin", "insulin_bolus", "time_since_insulin",
]
TARGET_COLUMN = "glucose_future"


def _closest_meal(meals, moment: datetime):
    candidates = []
    for meal in meals:
        meal_time = parse_datetime(meal["consumed_at"])
        delta_minutes = (moment - meal_time).total_seconds() / 60
        if -60 <= delta_minutes <= 240:
            candidates.append((abs(delta_minutes), meal))
    return min(candidates, key=lambda item: item[0])[1] if candidates else None


def _meal_features(meal, meal_service: MealService) -> dict:
    if meal is None:
        return {"meal_period": "SEM REFEIÇÃO", "carbohydrates": 0.0, "protein": 0.0, "fat": 0.0, "fiber": 0.0}
    totals = meal_service.get_meal(meal["id"])["totals"]
    return {"meal_period": meal["period"], "carbohydrates": totals.carbohydrates_g, "protein": totals.protein_g, "fat": totals.fat_g, "fiber": totals.fiber_g}


def build_feature_rows(db_path: str | Path | None = None, horizon_minutes: int = 60, tolerance_minutes: int = 30) -> list[dict]:
    users = UserRepository(db_path)
    user = users.ensure_default()
    user_id = int(user["id"])
    base = RepositoryBase(db_path)
    readings = base.fetchall("SELECT * FROM glucose_readings WHERE user_id = ? ORDER BY measured_at ASC, id ASC", (user_id,))
    meals = base.fetchall("SELECT * FROM meals WHERE user_id = ? ORDER BY consumed_at ASC", (user_id,))
    insulin_rows = base.fetchall("SELECT * FROM insulin_applications WHERE user_id = ? ORDER BY applied_at ASC", (user_id,))
    insulin_service = InsulinService(db_path)
    meal_service = MealService(db_path)
    config = ConfigurationRepository(db_path).get_for_user(user_id)
    duration_hours = float(config["iob_duration_hours"] if config else 4.0)
    rows = []
    for index, current in enumerate(readings):
        current_time = parse_datetime(current["measured_at"])
        target_time = current_time + timedelta(minutes=horizon_minutes)
        future_candidates = []
        for future in readings[index + 1:]:
            future_time = parse_datetime(future["measured_at"])
            difference = (future_time - target_time).total_seconds() / 60
            if abs(difference) <= tolerance_minutes:
                future_candidates.append((abs(difference), future))
        if not future_candidates:
            continue
        future = min(future_candidates, key=lambda pair: pair[0])[1]
        previous = readings[index - 1]["glucose_mg_dl"] if index else current["glucose_mg_dl"]
        meal = _closest_meal(meals, current_time)
        meal_values = _meal_features(meal, meal_service)
        active = insulin_service.iob_at(current_time)
        bolus_window_start = current_time - timedelta(hours=duration_hours)
        bolus = 0.0
        last_insulin_time = None
        for application in insulin_rows:
            applied_time = parse_datetime(application["applied_at"])
            if applied_time <= current_time and applied_time >= bolus_window_start and application["insulin_type"] in {"rapid", "short"}:
                bolus += float(application["units"])
            if applied_time <= current_time and (last_insulin_time is None or applied_time > last_insulin_time):
                last_insulin_time = applied_time
        rows.append({
            "timestamp": current_time.isoformat(), "glucose_current": float(current["glucose_mg_dl"]),
            "glucose_previous": float(previous), "hour": current_time.hour + current_time.minute / 60,
            **meal_values, "active_insulin": round(active, 4), "insulin_bolus": round(bolus, 4),
            "time_since_insulin": round((current_time - last_insulin_time).total_seconds() / 60, 2) if last_insulin_time else 9999.0,
            TARGET_COLUMN: float(future["glucose_mg_dl"]),
        })
    return rows


def build_live_feature_row(db_path: str | Path | None = None) -> dict:
    users = UserRepository(db_path)
    user = users.ensure_default()
    user_id = int(user["id"])
    base = RepositoryBase(db_path)
    readings = base.fetchall("SELECT * FROM glucose_readings WHERE user_id = ? ORDER BY measured_at ASC, id ASC", (user_id,))
    if not readings:
        raise ValueError("Registre pelo menos uma glicemia antes de solicitar uma previsão.")
    current = readings[-1]
    current_time = parse_datetime(current["measured_at"])
    meals = base.fetchall("SELECT * FROM meals WHERE user_id = ? ORDER BY consumed_at ASC", (user_id,))
    meal = _closest_meal(meals, current_time)
    meal_values = _meal_features(meal, MealService(db_path))
    insulin_rows = base.fetchall("SELECT * FROM insulin_applications WHERE user_id = ? ORDER BY applied_at ASC", (user_id,))
    previous = readings[-2]["glucose_mg_dl"] if len(readings) > 1 else current["glucose_mg_dl"]
    insulin_service = InsulinService(db_path)
    last = None
    bolus = 0.0
    for row in insulin_rows:
        applied = parse_datetime(row["applied_at"])
        if applied <= current_time:
            if row["insulin_type"] in {"rapid", "short"} and applied >= current_time - timedelta(hours=4):
                bolus += float(row["units"])
            if last is None or applied > last:
                last = applied
    return {
        "timestamp": current_time.isoformat(), "glucose_current": float(current["glucose_mg_dl"]),
        "glucose_previous": float(previous), "hour": current_time.hour + current_time.minute / 60,
        **meal_values, "active_insulin": insulin_service.iob_at(current_time), "insulin_bolus": bolus,
        "time_since_insulin": (current_time - last).total_seconds() / 60 if last else 9999.0,
    }
