from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    """Configurações imutáveis carregadas do ambiente."""

    project_root: Path = PROJECT_ROOT
    database_path: Path = PROJECT_ROOT / "data" / "diabetes.db"
    model_path: Path = PROJECT_ROOT / "data" / "model.pkl"
    metadata_path: Path = PROJECT_ROOT / "data" / "model_metadata.json"
    usda_api_key: str | None = None
    usda_base_url: str = "https://api.nal.usda.gov/fdc/v1"
    timezone: str = "America/Sao_Paulo"

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)
        root = Path(os.getenv("DIABETES_PROJECT_ROOT", str(PROJECT_ROOT))).expanduser().resolve()
        database = Path(os.getenv("DIABETES_DATABASE_PATH", str(root / "data" / "diabetes.db"))).expanduser()
        return cls(
            project_root=root,
            database_path=database,
            model_path=Path(os.getenv("DIABETES_MODEL_PATH", str(root / "data" / "model.pkl"))).expanduser(),
            metadata_path=Path(os.getenv("DIABETES_METADATA_PATH", str(root / "data" / "model_metadata.json"))).expanduser(),
            usda_api_key=os.getenv("USDA_API_KEY"),
            usda_base_url=os.getenv("USDA_BASE_URL", "https://api.nal.usda.gov/fdc/v1"),
            timezone=os.getenv("DIABETES_TIMEZONE", "America/Sao_Paulo"),
        )

    def ensure_directories(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
