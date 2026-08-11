from __future__ import annotations

from typing import Any

import requests


class NutritionAPIError(RuntimeError):
    """Erro de comunicação ou configuração da API nutricional."""


class USDAFoodDataClient:
    def __init__(self, api_key: str | None, base_url: str = "https://api.nal.usda.gov/fdc/v1", timeout: int = 15):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    @staticmethod
    def _nutrient(food: dict[str, Any], names: set[str]) -> float:
        for nutrient in food.get("foodNutrients", []):
            name = str(nutrient.get("nutrientName", "")).lower()
            if any(expected in name for expected in names):
                value = nutrient.get("value", 0) or 0
                return float(value)
        return 0.0

    def search(self, query: str, page_size: int = 10) -> list[dict[str, Any]]:
        if not self.api_key:
            raise NutritionAPIError("USDA_API_KEY não configurada. Defina a chave no arquivo .env antes de consultar a API.")
        if not query.strip():
            return []
        try:
            response = requests.get(
                f"{self.base_url}/foods/search",
                params={"api_key": self.api_key, "query": query.strip(), "pageSize": page_size, "dataType": "Foundation,SR Legacy"},
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise NutritionAPIError(f"Falha ao consultar a USDA FoodData Central: {exc}") from exc
        foods = []
        for food in payload.get("foods", []):
            foods.append({
                "source": "USDA",
                "external_id": str(food.get("fdcId")),
                "name": food.get("description", "Alimento sem nome"),
                "serving_description": food.get("servingSizeUnit", "por 100 g") or "por 100 g",
                "carbohydrates_g": self._nutrient(food, {"carbohydrate, by difference", "carbohydrate"}),
                "protein_g": self._nutrient(food, {"protein"}),
                "fat_g": self._nutrient(food, {"total lipid", "fat"}),
                "fiber_g": self._nutrient(food, {"fiber, total dietary", "fiber"}),
                "calories_kcal": self._nutrient(food, {"energy"}),
            })
        return foods
