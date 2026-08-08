"""
============================================================
AVALIAÇÃO DO MODELO
============================================================

Responsável por:

✓ Carregar modelo salvo
✓ Carregar dataset tratado
✓ Executar inferência
✓ Calcular métricas
✓ Salvar métricas

============================================================
"""

from pathlib import Path
import sqlite3

import pandas as pd

from sklearn.model_selection import train_test_split

from app.ml.metrics import evaluate_predictions
from app.ml.registry import (
    load_model,
    load_metadata,
)

DATABASE_PATH = Path("app/data/database.db")


# ============================================================
# DATASET
# ============================================================

def load_dataset() -> pd.DataFrame:
    """
    Carrega os dados tratados.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    dataframe = pd.read_sql(
        "SELECT * FROM cleaned_transactions",
        connection,
    )

    connection.close()

    return dataframe


# ============================================================
# SPLIT
# ============================================================

def split_dataset(
    dataframe: pd.DataFrame,
):

    X = dataframe.drop(
        columns=["Class"]
    )

    y = dataframe["Class"]

    return train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )


# ============================================================
# AVALIAÇÃO
# ============================================================

def evaluate_model() -> None:

    print("=" * 60)
    print("AVALIAÇÃO DO MODELO")
    print("=" * 60)

    metadata = load_metadata()

    print(
        "\nModelo:",
        metadata.get(
            "algorithm",
            "Desconhecido",
        ),
    )

    dataframe = load_dataset()

    _, X_test, _, y_test = split_dataset(
        dataframe
    )

    model = load_model()

    predictions = model.predict(
        X_test
    )

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

    evaluate_predictions(

        y_true=y_test,

        y_pred=predictions,

        y_probability=probabilities,

    )

    print("\nAvaliação concluída.")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    evaluate_model()