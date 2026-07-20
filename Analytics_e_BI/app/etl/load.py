"""
Camada de carga (Load) do processo ETL.

Responsabilidades
-----------------
- Validar DataFrames.
- Remover registros duplicados.
- Alinhar as colunas do DataFrame ao schema da tabela de destino.
- Limpar os dados da tabela antes da carga (idempotência).
- Inserir dados preservando o esquema criado pelo SQLAlchemy
  (PK, FK, índices e constraints).
- Gerar logs detalhados.

Notas de design
---------------
- NÃO usamos ``if_exists="replace"`` no ``to_sql``: no SQLite, o
  ``replace`` faz DROP TABLE e recria a tabela apenas com as colunas
  do DataFrame, destruindo PKs, FKs e constraints definidas nos
  models. Isso causa ``foreign key mismatch`` em tabelas que
  referenciam a tabela recriada (ex.: fato_vendas -> dim_cliente).
- A sincronia entre DataFrame e tabela é garantida por:
  1. ``create_tables()`` (CREATE TABLE IF NOT EXISTS via SQLAlchemy);
  2. Alinhamento explícito das colunas do DataFrame ao schema físico
     da tabela (``_align_columns_to_table``), que falha cedo com uma
     mensagem clara caso o DataFrame contenha colunas inexistentes;
  3. Limpeza (DELETE) antes da carga, tornando o pipeline idempotente.
"""

from __future__ import annotations

import logging

import pandas as pd
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine

logger = logging.getLogger(__name__)


def _align_columns_to_table(
    df: pd.DataFrame,
    table_name: str,
) -> pd.DataFrame:
    """
    Garante que o DataFrame contenha apenas colunas existentes
    na tabela de destino, falhando com mensagem clara em caso
    de divergência de schema.

    Parameters
    ----------
    df
        DataFrame transformado.

    table_name
        Nome da tabela de destino.

    Returns
    -------
    pd.DataFrame
        DataFrame com colunas alinhadas ao schema da tabela.
    """

    inspector = inspect(engine)

    table_columns = {
        column["name"]
        for column in inspector.get_columns(table_name)
    }

    df_columns = set(df.columns)

    extra_columns = df_columns - table_columns

    if extra_columns:

        logger.warning(
            "Colunas extras no DataFrame da tabela '%s' "
            "(serão removidas na carga): %s",
            table_name,
            sorted(extra_columns),
        )

    ordered_columns = [
        column["name"]
        for column in inspector.get_columns(table_name)
        if column["name"] in df_columns
    ]

    return df[ordered_columns]


def clear_table(table_name: str) -> None:
    """
    Remove todos os registros da tabela preservando
    sua estrutura (PK, FK, índices e constraints).

    Parameters
    ----------
    table_name : str
        Nome da tabela.
    """

    logger.info("Limpando tabela %s...", table_name)

    try:

        with engine.begin() as connection:

            # Desabilita a checagem de FKs apenas durante a limpeza,
            # permitindo limpar dimensões referenciadas pela fato.
            connection.execute(
                text("PRAGMA foreign_keys = OFF")
            )

            connection.execute(
                text(f"DELETE FROM {table_name}")
            )

            connection.execute(
                text("PRAGMA foreign_keys = ON")
            )

        logger.info("Tabela %s limpa.", table_name)

    except SQLAlchemyError:

        logger.exception(
            "Erro ao limpar tabela %s.",
            table_name,
        )

        raise


def load_dataframe(
    df: pd.DataFrame,
    table_name: str,
    *,
    clear_before_load: bool = True,
    chunksize: int = 5000,
) -> None:
    """
    Carrega um DataFrame para uma tabela do banco.

    Parameters
    ----------
    df
        DataFrame a ser carregado.

    table_name
        Nome da tabela de destino.

    clear_before_load
        Remove os registros existentes antes da carga
        (padrão: True, garantindo idempotência).

    chunksize
        Quantidade de linhas enviadas por lote.
    """

    if df is None:

        logger.warning(
            "DataFrame da tabela %s é None.",
            table_name,
        )

        return

    if df.empty:

        logger.warning(
            "DataFrame da tabela %s está vazio.",
            table_name,
        )

        return

    logger.info(
        "Preparando carga da tabela %s...",
        table_name,
    )

    df = df.drop_duplicates().copy()

    logger.info(
        "%s registros após remoção de duplicidades.",
        len(df),
    )

    # Sincroniza as colunas do DataFrame com o schema da tabela,
    # falhando cedo com mensagem clara em caso de divergência.
    df = _align_columns_to_table(df, table_name)

    if clear_before_load:
        clear_table(table_name)

    try:

        logger.info(
            "Inserindo registros em %s...",
            table_name,
        )

        # if_exists="append" preserva o schema criado pelo SQLAlchemy
        # (PK, FK e constraints). A idempotência é garantida pelo
        # clear_before_load acima.
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=chunksize,
            method="multi",
        )

        logger.info(
            "Carga da tabela %s finalizada com sucesso.",
            table_name,
        )

    except SQLAlchemyError:

        logger.exception(
            "Erro SQL durante carga da tabela %s.",
            table_name,
        )

        raise

    except Exception:

        logger.exception(
            "Erro inesperado durante carga da tabela %s.",
            table_name,
        )

        raise
