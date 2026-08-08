"""
============================================================
MODEL REGISTRY
============================================================

Responsável por:

- Salvar modelos treinados
- Carregar modelos
- Salvar scaler
- Carregar scaler
- Salvar metadados
- Carregar metadados
- Versionamento simples

============================================================
"""

from __future__ import annotations

from pathlib import Path
from datetime import datetime
import json

import joblib

MODEL_DIR = Path("app/models")
ARTIFACTS_DIR = Path("app/artifacts")

MODEL_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# MODELOS
# ============================================================

def save_model(model, model_name: str = "fraud_detector") -> Path:
    """
    Salva o modelo treinado.
    """

    path = MODEL_DIR / f"{model_name}.pkl"

    joblib.dump(model, path)

    print(f"Modelo salvo em:\n{path}")

    return path


def load_model(model_name: str = "fraud_detector"):
    """
    Carrega um modelo salvo.
    """

    path = MODEL_DIR / f"{model_name}.pkl"

    if not path.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado:\n{path}"
        )

    return joblib.load(path)


# ============================================================
# SCALER
# ============================================================

def save_scaler(scaler) -> Path:

    path = MODEL_DIR / "scaler.pkl"

    joblib.dump(scaler, path)

    print(f"Scaler salvo em:\n{path}")

    return path


def load_scaler():

    path = MODEL_DIR / "scaler.pkl"

    if not path.exists():
        raise FileNotFoundError(
            "Scaler não encontrado."
        )

    return joblib.load(path)


# ============================================================
# METADADOS
# ============================================================

def save_metadata(metadata: dict):

    path = ARTIFACTS_DIR / "metadata.json"

    metadata["created_at"] = datetime.now().isoformat()

    with open(
        path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print(f"Metadata salvo em:\n{path}")


def load_metadata():

    path = ARTIFACTS_DIR / "metadata.json"

    if not path.exists():
        return {}

    with open(
        path,
        encoding="utf-8",
    ) as file:

        return json.load(file)


# ============================================================
# REGISTRO
# ============================================================

def register_training(
    model,
    metrics: dict,
    algorithm: str,
):
    """
    Registra um treinamento completo.
    """

    save_model(model)

    metadata = {

        "algorithm": algorithm,

        "metrics": metrics,

        "model_file": "fraud_detector.pkl",

    }

    save_metadata(metadata)


# ============================================================
# STATUS
# ============================================================

def model_exists(
    model_name: str = "fraud_detector",
) -> bool:

    path = MODEL_DIR / f"{model_name}.pkl"

    return path.exists()


def latest_model_path() -> Path:

    path = MODEL_DIR / "fraud_detector.pkl"

    if not path.exists():

        raise FileNotFoundError(
            "Nenhum modelo treinado encontrado."
        )

    return path