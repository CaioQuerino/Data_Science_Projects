"""
============================================================
MÓDULO DE MÉTRICAS
============================================================

Responsável por calcular e exibir todas as métricas de
avaliação dos modelos de Machine Learning.

Pode ser utilizado por:

- train.py
- evaluate.py
- predict.py
- notebooks
- dashboard Streamlit

============================================================
"""

from pathlib import Path
import json

import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)

ARTIFACTS_DIR = Path("app/artifacts")
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def calculate_metrics(
    y_true,
    y_pred,
    y_probability,
) -> dict:
    """
    Calcula todas as métricas do modelo.
    """

    metrics = {

        "accuracy":
            accuracy_score(
                y_true,
                y_pred,
            ),

        "precision":
            precision_score(
                y_true,
                y_pred,
                zero_division=0,
            ),

        "recall":
            recall_score(
                y_true,
                y_pred,
                zero_division=0,
            ),

        "f1_score":
            f1_score(
                y_true,
                y_pred,
                zero_division=0,
            ),

        "roc_auc":
            roc_auc_score(
                y_true,
                y_probability,
            )

    }

    return metrics


def classification_dataframe(
    y_true,
    y_pred,
) -> pd.DataFrame:
    """
    Retorna o Classification Report em DataFrame.
    """

    report = classification_report(
        y_true,
        y_pred,
        output_dict=True,
        zero_division=0,
    )

    return pd.DataFrame(report).transpose()


def get_confusion_matrix(
    y_true,
    y_pred,
):
    """
    Calcula a matriz de confusão.
    """

    return confusion_matrix(
        y_true,
        y_pred,
    )


def print_metrics(metrics: dict) -> None:
    """
    Exibe métricas no terminal.
    """

    print("=" * 60)
    print("MÉTRICAS")
    print("=" * 60)

    for metric, value in metrics.items():

        print(
            f"{metric:<15}: {value:.5f}"
        )

    print("=" * 60)


def save_metrics(metrics: dict) -> None:
    """
    Salva métricas em JSON.
    """

    output = ARTIFACTS_DIR / "metrics.json"

    with open(
        output,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metrics,
            file,
            indent=4,
        )

    print(f"Métricas salvas em: {output}")


def save_classification_report(
    report_df: pd.DataFrame,
) -> None:
    """
    Salva o Classification Report em CSV.
    """

    output = (
        ARTIFACTS_DIR
        / "classification_report.csv"
    )

    report_df.to_csv(
        output,
        index=True,
    )

    print(f"Classification Report salvo em: {output}")


def evaluate_predictions(
    y_true,
    y_pred,
    y_probability,
):
    """
    Pipeline completo de avaliação.
    """

    metrics = calculate_metrics(
        y_true,
        y_pred,
        y_probability,
    )

    report = classification_dataframe(
        y_true,
        y_pred,
    )

    matrix = get_confusion_matrix(
        y_true,
        y_pred,
    )

    print_metrics(metrics)

    print("\nMatriz de Confusão\n")
    print(matrix)

    save_metrics(metrics)

    save_classification_report(report)

    return metrics