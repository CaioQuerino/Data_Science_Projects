"""
Configuração da camada de persistência da aplicação.

Responsabilidades
-----------------
- Criar a Engine do SQLAlchemy.
- Configurar a SessionLocal.
- Habilitar Foreign Keys no SQLite.
- Disponibilizar sessões para ETL e FastAPI.
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

# ==============================================================================
# Caminhos
# ==============================================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

DATABASE_PATH = DATA_DIR / "database.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# ==============================================================================
# Engine
# ==============================================================================

engine: Engine = create_engine(
    DATABASE_URL,
    future=True,
    echo=False,
    pool_pre_ping=True,
)

# ==============================================================================
# Session Factory
# ==============================================================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

# ==============================================================================
# SQLite Configuration
# ==============================================================================


@event.listens_for(engine, "connect")
def enable_foreign_keys(
    dbapi_connection,
    connection_record,
) -> None:
    """
    Habilita suporte a Foreign Keys no SQLite.
    """

    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# ==============================================================================
# Session Helpers
# ==============================================================================


def get_session() -> Session:
    """
    Retorna uma nova sessão do banco.
    """

    return SessionLocal()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency utilizada pelo FastAPI.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()