from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MealPeriod(str, Enum):
    CAFE_DA_MANHA = "CAFÉ DA MANHÃ"
    COLACAO = "COLAÇÃO"
    ALMOCO = "ALMOÇO"
    LANCHE = "LANCHE"
    JANTAR = "JANTAR"
    CEIA = "CEIA"

    @classmethod
    def values(cls) -> tuple[str, ...]:
        return tuple(period.value for period in cls)

    @classmethod
    def coerce(cls, value: str | "MealPeriod") -> str:
        if isinstance(value, cls):
            return value.value
        normalized = str(value).strip().upper()
        for period in cls:
            if normalized == period.value:
                return period.value
        raise ValueError(f"Período alimentar inválido: {value!r}. Use: {', '.join(cls.values())}.")


@dataclass(frozen=True)
class FoodNutrition:
    name: str
    carbohydrates_g: float
    protein_g: float
    fat_g: float
    fiber_g: float = 0.0
    calories_kcal: float = 0.0
    serving_description: str = ""
    source: str = "manual"
    external_id: str | None = None


@dataclass(frozen=True)
class MealTotals:
    carbohydrates_g: float
    protein_g: float
    fat_g: float
    fiber_g: float
    calories_kcal: float


@dataclass(frozen=True)
class InsulinMathResult:
    carbohydrate_component_u: float
    correction_component_u: float
    iob_u: float
    estimated_total_u: float
    target_glucose_mg_dl: float
    sensitivity_mg_dl_per_u: float
    ic_ratio_g_per_u: float
    disclaimer: str = "Resultado matemático baseado na configuração; não é prescrição médica."
