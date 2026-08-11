from __future__ import annotations

from app.database.connection import connection_scope, utc_now_iso
from app.database.repositories.base import RepositoryBase


class FoodRepository(RepositoryBase):
    def upsert(self, food: dict) -> int:
        with connection_scope(self.db_path) as connection:
            existing = None
            if food.get("external_id") is not None:
                existing = connection.execute(
                    "SELECT id FROM foods WHERE source = ? AND external_id = ?",
                    (food.get("source", "manual"), str(food["external_id"])),
                ).fetchone()
            if existing:
                connection.execute(
                    """UPDATE foods SET name = ?, serving_description = ?, carbohydrates_g = ?, protein_g = ?,
                       fat_g = ?, fiber_g = ?, calories_kcal = ?, fetched_at = ? WHERE id = ?""",
                    (food["name"], food.get("serving_description", ""), food.get("carbohydrates_g", 0),
                     food.get("protein_g", 0), food.get("fat_g", 0), food.get("fiber_g", 0),
                     food.get("calories_kcal", 0), utc_now_iso(), existing["id"]),
                )
                return int(existing["id"])
            cursor = connection.execute(
                """INSERT INTO foods(source, external_id, name, serving_description, carbohydrates_g, protein_g,
                   fat_g, fiber_g, calories_kcal, fetched_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (food.get("source", "manual"), str(food["external_id"]) if food.get("external_id") is not None else None,
                 food["name"], food.get("serving_description", ""), food.get("carbohydrates_g", 0),
                 food.get("protein_g", 0), food.get("fat_g", 0), food.get("fiber_g", 0),
                 food.get("calories_kcal", 0), utc_now_iso()),
            )
            return int(cursor.lastrowid)

    def add_manual(self, name: str, carbohydrates_g: float, protein_g: float = 0, fat_g: float = 0, fiber_g: float = 0, calories_kcal: float = 0, serving_description: str = "") -> int:
        if not name.strip():
            raise ValueError("O nome do alimento é obrigatório.")
        return self.upsert({
            "source": "manual", "name": name.strip(), "serving_description": serving_description,
            "carbohydrates_g": carbohydrates_g, "protein_g": protein_g, "fat_g": fat_g,
            "fiber_g": fiber_g, "calories_kcal": calories_kcal,
        })

    def get(self, food_id: int):
        return self.fetchone("SELECT * FROM foods WHERE id = ?", (food_id,))

    def search_local(self, query: str, limit: int = 20):
        return self.fetchall("SELECT * FROM foods WHERE name LIKE ? ORDER BY name LIMIT ?", (f"%{query}%", int(limit)))
