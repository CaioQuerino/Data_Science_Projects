"""
============================================================
MAIN
============================================================

Ponto de entrada do projeto.

Comandos disponíveis:

python main.py etl
python main.py train
python main.py evaluate
python main.py predict
python main.py pipeline

============================================================
"""

from __future__ import annotations

import argparse
import sys


# ============================================================
# IMPORTS
# ============================================================

from app.etl.pipeline import run_pipeline

from app.ml.train import run_training

from app.ml.evaluate import evaluate_model


# ============================================================
# COMANDOS
# ============================================================

def run_etl():

    run_pipeline()


def run_train():

    run_training()


def run_evaluate():

    evaluate_model()


def run_predict():

    print(
        "\nUse o módulo inference.py ou a API para realizar predições."
    )


def run_full_pipeline():

    print("=" * 60)
    print("PIPELINE COMPLETO")
    print("=" * 60)

    run_pipeline()

    run_training()

    evaluate_model()

    print("=" * 60)
    print("PIPELINE FINALIZADO")
    print("=" * 60)


# ============================================================
# CLI
# ============================================================

def build_parser():

    parser = argparse.ArgumentParser(
        description="ML Credit Card Fraud Detection"
    )

    parser.add_argument(

        "command",

        choices=[
            "etl",
            "train",
            "evaluate",
            "predict",
            "pipeline",
        ],

        help="""
etl       -> Executa ETL

train     -> Treina o modelo

evaluate  -> Avalia o modelo

predict   -> Informação sobre inferência

pipeline  -> Executa ETL + Train + Evaluate
""",

    )

    return parser


# ============================================================
# MAIN
# ============================================================

def main():

    parser = build_parser()

    args = parser.parse_args()

    commands = {

        "etl": run_etl,

        "train": run_train,

        "evaluate": run_evaluate,

        "predict": run_predict,

        "pipeline": run_full_pipeline,

    }

    commands[args.command]()


if __name__ == "__main__":

    sys.exit(main())