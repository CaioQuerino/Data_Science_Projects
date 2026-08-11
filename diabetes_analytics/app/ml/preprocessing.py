from __future__ import annotations

from typing import Any


def split_temporal(rows: list[dict], test_fraction: float = 0.2, min_train: int = 5) -> tuple[list[dict], list[dict]]:
    """Divide dados antigos para treino e recentes para teste, sem embaralhamento."""
    ordered = sorted(rows, key=lambda row: row["timestamp"])
    if len(ordered) < min_train + 1:
        raise ValueError(f"São necessários pelo menos {min_train + 1} exemplos temporais para treinar.")
    test_size = max(1, int(round(len(ordered) * test_fraction)))
    split_index = len(ordered) - test_size
    if split_index < min_train:
        split_index = min_train
    return ordered[:split_index], ordered[split_index:]


def build_pipeline():
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    numeric = ["glucose_current", "glucose_previous", "hour", "carbohydrates", "protein", "fat", "fiber", "active_insulin", "insulin_bolus", "time_since_insulin"]
    categorical = ["meal_period"]
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric),
        ("categorical", categorical_pipeline, categorical),
    ])
    return Pipeline([( "preprocess", preprocessor), ("model", Ridge(alpha=1.0))])
