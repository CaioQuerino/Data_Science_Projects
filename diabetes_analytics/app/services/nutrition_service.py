from __future__ import annotations

from pathlib import Path

from app.config.settings import Settings
from app.database.repositories.foods import FoodRepository
from app.domain.nutrition.client import USDAFoodDataClient


class NutritionService:
    def __init__(self, db_path: str | Path | None = None, api_key: str | None = None):
        settings = Settings.from_env()
        self.foods = FoodRepository(db_path)
        self.client = USDAFoodDataClient(api_key if api_key is not None else settings.usda_api_key, settings.usda_base_url)

    def search_and_cache(self, query: str, limit: int = 10) -> list[dict]:
        results = self.client.search(query, limit)
        for food in results:
            food["id"] = self.foods.upsert(food)
        return results

    def add_manual(self, **kwargs) -> int:
        return self.foods.add_manual(**kwargs)

    def local_search(self, query: str, limit: int = 20):
        return self.foods.search_local(query, limit)
