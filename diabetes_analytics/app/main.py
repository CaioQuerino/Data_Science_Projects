from __future__ import annotations

import argparse
from datetime import datetime, timezone

from app.config.settings import Settings
from app.database.connection import initialize_database
from app.domain.glucose.service import GlucoseService
from app.domain.insulin.service import InsulinService
from app.ml.predict import predict_latest
from app.ml.train import train_from_database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Diabetes Personal Analytics — aplicação local")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Inicializa o banco e a configuração padrão")
    glucose = sub.add_parser("glucose", help="Registra uma glicemia")
    glucose.add_argument("value", type=float)
    glucose.add_argument("--at", default=None, help="Data/hora ISO; padrão: agora em UTC")
    glucose.add_argument("--source", choices=["manual", "sensor", "import"], default="manual")
    insulin = sub.add_parser("insulin", help="Registra uma aplicação")
    insulin.add_argument("units", type=float)
    insulin.add_argument("--at", default=None)
    insulin.add_argument("--type", choices=["rapid", "short", "basal", "other"], default="rapid")
    sub.add_parser("train", help="Treina o baseline temporal com os dados existentes")
    sub.add_parser("predict", help="Prevê a glicemia futura usando o último registro")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = Settings.from_env()
    initialize_database(settings.database_path)
    if args.command == "init":
        print(f"Banco inicializado em {settings.database_path}")
    elif args.command == "glucose":
        record_id = GlucoseService(settings.database_path).register(args.value, args.at or datetime.now(timezone.utc).isoformat(), args.source)
        print(f"Glicemia registrada com id={record_id}")
    elif args.command == "insulin":
        record_id = InsulinService(settings.database_path).register(args.units, args.at or datetime.now(timezone.utc).isoformat(), args.type)
        print(f"Aplicação registrada com id={record_id}")
    elif args.command == "train":
        metadata = train_from_database(settings.database_path)
        print(metadata)
    elif args.command == "predict":
        print(predict_latest(settings.database_path))


if __name__ == "__main__":
    main()
