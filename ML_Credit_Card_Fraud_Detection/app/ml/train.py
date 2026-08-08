"""
============================================================
TREINAMENTO DO MODELO
============================================================

Responsável por:

✓ Carregar o dataset tratado
✓ Dividir treino e teste
✓ Selecionar algoritmo
✓ Treinar o modelo
✓ Avaliar desempenho
✓ Registrar métricas
✓ Salvar modelo

============================================================
"""

from pathlib import Path
import sqlite3

import pandas as pd

from sklearn.model_selection import train_test_split

from app.ml.metrics import evaluate_predictions
from app.ml.models import (
    get_model,
    model_exists,
    list_models,
)
from app.ml.registry import register_training

DATABASE_PATH = Path("app/data/database.db")


# ============================================================
# DATASET
# ============================================================

def load_dataset() -> pd.DataFrame:
    """
    Carrega os dados tratados do SQLite.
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
    """
    Divide o dataset em treino e teste.
    """

    X = dataframe.drop(columns=["Class"])

    y = dataframe["Class"]

    return train_test_split(
        X,
        y,
        test_size=0.20,
        stratify=y,
        random_state=42,
    )


# ============================================================
# TREINAMENTO
# ============================================================

def train_model(
    algorithm: str,
    X_train,
    y_train,
):
    """
    Treina qualquer modelo cadastrado em models.py.
    """

    if not model_exists(algorithm):

        raise ValueError(
            f"""
Modelo '{algorithm}' não encontrado.

Modelos disponíveis:

{list_models()}
"""
        )

    model = get_model(algorithm)

    model.fit(
        X_train,
        y_train,
    )

    return model


# ============================================================
# PIPELINE
# ============================================================

def run_training(
    algorithm: str = "random_forest",
) -> None:

    print("=" * 60)
    print("TREINAMENTO DO MODELO")
    print("=" * 60)

    print(f"\nAlgoritmo: {algorithm}")

    print("\nCarregando dataset...")

    dataframe = load_dataset()

    print(f"Registros: {len(dataframe):,}")

    X_train, X_test, y_train, y_test = split_dataset(
        dataframe
    )

    print("\nTreinando modelo...")

    model = train_model(
        algorithm,
        X_train,
        y_train,
    )

    print("Treinamento concluído.\n")

    predictions = model.predict(X_test)

    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = evaluate_predictions(
        y_true=y_test,
        y_pred=predictions,
        y_probability=probabilities,
    )

    register_training(
        model=model,
        metrics=metrics,
        algorithm=algorithm,
    )

    print("\n" + "=" * 60)
    print("TREINAMENTO FINALIZADO COM SUCESSO")
    print("=" * 60)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    run_training()