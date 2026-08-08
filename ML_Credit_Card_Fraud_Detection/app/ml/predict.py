"""
============================================================
PREDIÇÃO EM LOTE
============================================================

Responsável por:

✓ Carregar modelo treinado
✓ Receber DataFrame
✓ Gerar predições
✓ Gerar probabilidades
✓ Retornar DataFrame enriquecido

============================================================
"""

from pathlib import Path

import pandas as pd

from app.ml.registry import load_model

OUTPUT_DIR = Path("app/artifacts/predictions")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# PREDIÇÃO
# ============================================================

def predict_dataframe(
    dataframe: pd.DataFrame,
    model_name: str = "fraud_detector",
) -> pd.DataFrame:
    """
    Executa predição sobre um DataFrame.
    """

    model = load_model(model_name)

    predictions = model.predict(dataframe)

    probabilities = model.predict_proba(dataframe)[:, 1]

    result = dataframe.copy()

    result["prediction"] = predictions

    result["fraud_probability"] = probabilities

    return result


# ============================================================
# RESUMO
# ============================================================

def prediction_summary(
    dataframe: pd.DataFrame,
) -> None:

    total = len(dataframe)

    frauds = int(dataframe["prediction"].sum())

    legitimate = total - frauds

    print("=" * 60)
    print("RESUMO DAS PREDIÇÕES")
    print("=" * 60)

    print(f"Total...............: {total:,}")

    print(f"Fraudes.............: {frauds:,}")

    print(f"Legítimas...........: {legitimate:,}")

    print(
        f"Percentual Fraude...: {(frauds / total) * 100:.4f}%"
    )

    print("=" * 60)


# ============================================================
# EXPORTAÇÃO
# ============================================================

def save_predictions(
    dataframe: pd.DataFrame,
    filename: str = "predictions.csv",
):

    output = OUTPUT_DIR / filename

    dataframe.to_csv(
        output,
        index=False,
    )

    print(f"Arquivo salvo em:\n{output}")


# ============================================================
# PIPELINE
# ============================================================

def predict(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    predictions = predict_dataframe(dataframe)

    prediction_summary(predictions)

    return predictions