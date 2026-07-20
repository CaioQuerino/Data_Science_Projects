import logging

from app.create_tables import create_tables

from app.etl.extract import (
    download_dataset,
    load_all_csvs,
)

from app.etl.load import load_dataframe

from app.etl.save_processed import (
    save_processed_dataframe,
)

from app.etl.transform import (
    create_dim_cliente,
    create_dim_produto,
    create_dim_tempo,
    create_dim_vendedor,
    create_dim_forma_pagamento,
    create_dim_envio,
    create_dim_loja,
    create_dim_avaliacao,
    create_fato_vendas,
)

logger = logging.getLogger(__name__)


def run_pipeline():

    logger.info("=" * 80)
    logger.info("INICIANDO PIPELINE ETL")
    logger.info("=" * 80)

    try:

        # ======================================================
        # BANCO
        # ======================================================

        logger.info("Criando tabelas...")

        create_tables()

        # ======================================================
        # EXTRAÇÃO
        # ======================================================

        logger.info("Baixando dataset...")

        download_dataset()

        logger.info("Lendo arquivos CSV...")

        data = load_all_csvs()

        # ======================================================
        # TRANSFORMAÇÃO
        # ======================================================

        logger.info("Criando dimensões...")

        dim_cliente = create_dim_cliente(
            data["customers"]
        )

        # Passa o DataFrame de tradução para preencher categoria_en
        dim_produto = create_dim_produto(
            data["products"],
            translation=data.get("category_translation"),
        )

        dim_tempo = create_dim_tempo(
            data["orders"]
        )

        dim_vendedor = create_dim_vendedor(
            data["order_items"]
        )

        dim_pagamento = create_dim_forma_pagamento(
            data["payments"]
        )

        dim_envio = create_dim_envio(
            data["orders"]
        )

        dim_loja = create_dim_loja()

        dim_avaliacao = create_dim_avaliacao(
            data["reviews"]
        )

        # ======================================================
        # CARGA DAS DIMENSÕES
        # ======================================================

        logger.info("Carregando dimensões...")

        dimensoes = [
            ("dim_cliente", dim_cliente),
            ("dim_produto", dim_produto),
            ("dim_tempo", dim_tempo),
            ("dim_vendedor", dim_vendedor),
            ("dim_forma_pagamento", dim_pagamento),
            ("dim_envio", dim_envio),
            ("dim_loja", dim_loja),
            ("dim_avaliacao", dim_avaliacao),
        ]

        for nome, dataframe in dimensoes:

            logger.info(f"Carregando {nome}")

            load_dataframe(
                dataframe,
                nome,
                clear_before_load=True,
            )

            save_processed_dataframe(
                dataframe,
                nome,
            )

        # ======================================================
        # FATO
        # ======================================================

        logger.info("Criando fato_vendas...")

        fato_vendas = create_fato_vendas(
            orders=data["orders"],
            order_items=data["order_items"],
            payments=data["payments"],
            customers=data["customers"],
            products=data["products"],
            reviews=data["reviews"],
            dim_tempo=dim_tempo,
            dim_cliente=dim_cliente,
            dim_produto=dim_produto,
            dim_vendedor=dim_vendedor,
            dim_pagamento=dim_pagamento,
            dim_envio=dim_envio,
            dim_avaliacao=dim_avaliacao,
            dim_loja=dim_loja,
        )

        logger.info("Carregando fato_vendas...")

        load_dataframe(
            fato_vendas,
            "fato_vendas",
            clear_before_load=True,
        )

        save_processed_dataframe(
            fato_vendas,
            "fato_vendas",
        )

        logger.info("=" * 80)
        logger.info("PIPELINE FINALIZADO COM SUCESSO")
        logger.info("=" * 80)

    except Exception as e:

        logger.exception(e)

        raise


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    run_pipeline()
