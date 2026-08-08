"""
============================================================
INFERÊNCIA DO MODELO
============================================================

Responsável por:

✓ Carregar o modelo uma única vez
✓ Validar os dados de entrada
✓ Executar inferência
✓ Retornar probabilidades
✓ Classificar nível de risco

============================================================
"""

from __future__ import annotations

from typing import Dict, Any

import pandas as pd

from app.ml.registry import (
    load_model,
    load_metadata,
)

# ============================================================
# CACHE DO MODELO
# ============================================================

_MODEL = None
_METADATA = None


def get_model():
    """
    Carrega o modelo apenas uma vez.
    """

    global _MODEL

    if _MODEL is None:
        _MODEL = load_model()

    return _MODEL


def get_metadata():
    """
    Carrega os metadados apenas uma vez.
    """

    global _METADATA

    if _METADATA is None:
        _METADATA = load_metadata()

    return _METADATA


# ============================================================
# RISCO
# ============================================================

def risk_level(probability: float) -> str:

    if probability < 0.20:
        return "LOW"

    if probability < 0.50:
        return "MEDIUM"

    if probability < 0.80:
        return "HIGH"

    return "CRITICAL"


# ============================================================
# VALIDAÇÃO
# ============================================================

def validate_transaction(
    transaction: Dict[str, Any],
) -> pd.DataFrame:
    """
    Converte o dicionário para DataFrame.
    """

    return pd.DataFrame([transaction])


# ============================================================
# INFERÊNCIA
# ============================================================

def predict_transaction(
    transaction: Dict[str, Any],
) -> Dict[str, Any]:

    model = get_model()

    metadata = get_metadata()

    dataframe = validate_transaction(
        transaction
    )

    prediction = int(
        model.predict(dataframe)[0]
    )

    probability = float(
        model.predict_proba(dataframe)[0][1]
    )

    return {

        "prediction": prediction,

        "fraud_probability": round(
            probability,
            6,
        ),

        "risk_level": risk_level(
            probability
        ),

        "algorithm": metadata.get(
            "algorithm",
            "Unknown",
        )

    }


# ============================================================
# MÚLTIPLAS TRANSAÇÕES
# ============================================================

def predict_batch(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    model = get_model()

    result = dataframe.copy()

    result["prediction"] = model.predict(
        dataframe
    )

    result["fraud_probability"] = model.predict_proba(
        dataframe
    )[:, 1]

    result["risk_level"] = result[
        "fraud_probability"
    ].apply(
        risk_level
    )

    return result