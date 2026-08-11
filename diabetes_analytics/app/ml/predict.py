from __future__ import annotations

import json
import pickle
from pathlib import Path

from app.config.settings import Settings
from app.ml.features import FEATURE_COLUMNS, build_live_feature_row


def predict_latest(db_path: str | Path | None = None, model_path: str | Path | None = None, metadata_path: str | Path | None = None) -> dict:
    settings = Settings.from_env()
    target_model_path = Path(model_path or settings.model_path)
    target_metadata_path = Path(metadata_path or settings.metadata_path)
    if not target_model_path.exists() or not target_metadata_path.exists():
        raise FileNotFoundError("Modelo não encontrado. Treine o baseline antes de prever.")
    with target_model_path.open("rb") as handle:
        model = pickle.load(handle)
    metadata = json.loads(target_metadata_path.read_text(encoding="utf-8"))
    row = build_live_feature_row(db_path)
    import pandas as pd
    frame = pd.DataFrame([{column: row[column] for column in FEATURE_COLUMNS}])
    prediction = float(model.predict(frame)[0])
    return {"prediction_glucose_mg_dl": round(prediction, 2), "horizon_minutes": metadata["horizon_minutes"], "features": row, "metadata": metadata}
