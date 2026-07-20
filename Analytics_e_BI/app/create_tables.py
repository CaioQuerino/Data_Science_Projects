"""
Criação da estrutura física do Data Warehouse.

Este módulo garante que todas as tabelas definidas pelos Models
sejam criadas no banco de dados. Caso uma tabela já exista, o schema
é comparado com a definição atual dos models; se houver divergência
(colunas faltantes ou a mais), a tabela é DROPped e recriada para
garantir sincronia entre DataFrame e tabela.
"""

from __future__ import annotations

import logging

from sqlalchemy import inspect, text

from app.database import engine
from app.models.base import Base

# ==============================================================================
# IMPORTAÇÃO DOS MODELS
# ==============================================================================

import app.models

# ==============================================================================

logger = logging.getLogger(__name__)


def _get_model_columns(table_name: str) -> set[str]:
    """
    Retorna o conjunto de nomes de colunas definidos pelo model
    SQLAlchemy para a tabela informada.
    """

    table = Base.metadata.tables.get(table_name)

    if table is None:
        return set()

    return {col.name for col in table.columns}


def _schema_is_synced(table_name: str) -> bool:
    """
    Compara o schema físico da tabela com o schema esperado pelo model.

    Retorna True se as colunas forem idênticas (mesmo conjunto de nomes).
    """

    inspector = inspect(engine)

    physical_columns = {
        column["name"]
        for column in inspector.get_columns(table_name)
    }

    model_columns = _get_model_columns(table_name)

    return physical_columns == model_columns


def _drop_and_recreate_table(table_name: str) -> None:
    """
    Remove e recria uma tabela individual, respeitando dependências
    de Foreign Keys (temporariamente desabilita FKs no SQLite).
    """

    logger.info("Dropping and recreating table '%s'...", table_name)

    with engine.begin() as conn:
        conn.execute(text("PRAGMA foreign_keys = OFF"))
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
        conn.execute(text("PRAGMA foreign_keys = ON"))

    Base.metadata.tables[table_name].create(bind=engine)


def create_tables() -> None:
    """
    Cria todas as tabelas do Data Warehouse.

    Comportamento:
    - Tabelas que não existem: são criadas.
    - Tabelas que existem com schema desatualizado: são recriadas.
    - Tabelas que existem com schema sincronizado: são ignoradas.
    """

    inspector = inspect(engine)

    existing_tables = set(inspector.get_table_names())

    metadata_tables = set(Base.metadata.tables.keys())

    # ==========================================================
    # Tabelas faltantes
    # ==========================================================

    missing_tables = metadata_tables - existing_tables

    if missing_tables:
        logger.info("Criando %s novas tabelas...", len(missing_tables))
        Base.metadata.create_all(bind=engine)
        logger.info("%s tabelas novas criadas.", len(missing_tables))

    # ==========================================================
    # Tabelas existentes com schema desatualizado
    # ==========================================================

    stale_tables = existing_tables & metadata_tables

    recreated = []

    for table_name in sorted(stale_tables):
        if not _schema_is_synced(table_name):
            _drop_and_recreate_table(table_name)
            recreated.append(table_name)

    if recreated:
        logger.info(
            "%s tabelas recriadas (schema estava desatualizado): %s",
            len(recreated),
            ", ".join(recreated),
        )
    else:
        logger.info("Banco já estruturado e sincronizado.")
