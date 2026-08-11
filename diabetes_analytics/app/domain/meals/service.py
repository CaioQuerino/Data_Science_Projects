from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.database.connection import connection_scope, utc_now_iso
from app.database.models import MealPeriod, MealTotals
from app.database.repositories.base import RepositoryBase
from app.database.repositories.foods import FoodRepository
from app.database.repositories.users import UserRepository


class MealService:
    def __init__(self, db_path: str | Path | None = None):
        self.db_path = db_path
        self.users = UserRepository(db_path)
        self.foods = FoodRepository(db_path)
        self.base = RepositoryBase(db_path)

    def _user_id(self) -> int:
        return int(self.users.ensure_default()["id"])

    def create_meal(self, consumed_at: str | datetime, period: str | MealPeriod, premeal_glucose_mg_dl: float | None = None, notes: str | None = None) -> int:
        normalized_period = MealPeriod.coerce(period)
        timestamp = consumed_at.isoformat() if isinstance(consumed_at, datetime) else str(consumed_at)
        return self.base.execute(
            """INSERT INTO meals(user_id, consumed_at, period, premeal_glucose_mg_dl, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (self._user_id(), timestamp, normalized_period, premeal_glucose_mg_dl, notes, utc_now_iso()),
        )

    def add_item(self, meal_id: int, food_id: int, quantity: float) -> int:
        if quantity <= 0:
            raise ValueError("A quantidade do item deve ser positiva.")
        food = self.foods.get(food_id)
        if food is None:
            raise ValueError("Alimento não encontrado.")
        return self.base.execute(
            """INSERT INTO meal_items(meal_id, food_id, quantity, carbohydrates_g, protein_g, fat_g, fiber_g, calories_kcal)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (meal_id, food_id, quantity, food["carbohydrates_g"], food["protein_g"], food["fat_g"], food["fiber_g"], food["calories_kcal"]),
        )

    def get_meal(self, meal_id: int) -> dict:
        meal = self.base.fetchone("SELECT * FROM meals WHERE id = ?", (meal_id,))
        if meal is None:
            raise ValueError("Refeição não encontrada.")
        items = self.base.fetchall(
            """SELECT meal_items.*, foods.name, foods.serving_description FROM meal_items
               JOIN foods ON foods.id = meal_items.food_id WHERE meal_id = ? ORDER BY meal_items.id""",
            (meal_id,),
        )
        totals = MealTotals(
            carbohydrates_g=sum(row["quantity"] * row["carbohydrates_g"] for row in items),
            protein_g=sum(row["quantity"] * row["protein_g"] for row in items),
            fat_g=sum(row["quantity"] * row["fat_g"] for row in items),
            fiber_g=sum(row["quantity"] * row["fiber_g"] for row in items),
            calories_kcal=sum(row["quantity"] * row["calories_kcal"] for row in items),
        )
        return {"meal": dict(meal), "items": [dict(row) for row in items], "totals": totals}

    def list_meals(self, limit: int = 100):
        user_id = self._user_id()
        return self.base.fetchall("SELECT * FROM meals WHERE user_id = ? ORDER BY consumed_at DESC LIMIT ?", (user_id, int(limit)))
