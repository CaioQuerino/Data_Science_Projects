from __future__ import annotations

import json
import pickle
from datetime import datetime, timezone
from pathlib import Path

from app.config.settings import Settings
from app.ml.features import FEATURE_COLUMNS, TARGET_COLUMN, build_feature_rows
from app.ml.preprocessing import build_pipeline, split_temporal


def train_from_database(db_path: str | Path | None = None, model_path: str | Path | None = None, metadata_path: str | Path | None = None, horizon_minutes: int = 60) -> dict:
    rows = build_feature_rows(db_path, horizon_minutes=horizon_minutes)
    train_rows, test_rows = split_temporal(rows)
    pipeline = build_pipeline()
    import pandas as pd
    X_train = pd.DataFrame([{column: row[column] for column in FEATURE_COLUMNS} for row in train_rows])
    y_train = [row[TARGET_COLUMN] for row in train_rows]
    X_test = pd.DataFrame([{column: row[column] for column in FEATURE_COLUMNS} for row in test_rows])
    y_test = [row[TARGET_COLUMN] for row in test_rows]
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    errors = [float(prediction - actual) for prediction, actual in zip(predictions, y_test)]
    mae = sum(abs(error) for error in errors) / len(errors)
    rmse = (sum(error * error for error in errors) / len(errors)) ** 0.5
    actual_mean = sum(y_test) / len(y_test)
    ss_tot = sum((actual - actual_mean) ** 2 for actual in y_test)
    r2 = 1 - (sum(error * error for error in errors) / ss_tot) if ss_tot else None
    settings = Settings.from_env()
    target_model_path = Path(model_path or settings.model_path)
    target_metadata_path = Path(metadata_path or settings.metadata_path)
    target_model_path.parent.mkdir(parents=True, exist_ok=True)
    target_metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with target_model_path.open("wb") as handle:
        pickle.dump(pipeline, handle)
    metadata = {
        "trained_at": datetime.now(timezone.utc).isoformat(), "horizon_minutes": horizon_minutes,
        "features": FEATURE_COLUMNS, "target": TARGET_COLUMN, "train_size": len(train_rows), "test_size": len(test_rows),
        "train_start": train_rows[0]["timestamp"], "train_end": train_rows[-1]["timestamp"],
        "test_start": test_rows[0]["timestamp"], "test_end": test_rows[-1]["timestamp"],
        "metrics": {"mae_mg_dl": round(mae, 3), "rmse_mg_dl": round(rmse, 3), "r2": round(r2, 3) if r2 is not None else None},
        "method": "Ridge interpretável com divisão temporal; sem embaralhamento",
    }
    target_metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata
