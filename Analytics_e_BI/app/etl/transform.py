from __future__ import annotations

import numpy as np
import pandas as pd


# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================

def _create_surrogate_key(df: pd.DataFrame, column_name: str) -> pd.DataFrame:
    """
    Cria uma chave substituta sequencial.

    Exemplo:

    id_cliente
    id_produto
    id_tempo
    """

    df = df.reset_index(drop=True).copy()
    df.insert(0, column_name, np.arange(1, len(df) + 1))

    return df


def _safe_datetime(series: pd.Series) -> pd.Series:
    """
    Converte uma série para datetime.

    Datas inválidas tornam-se NaT.
    """

    return pd.to_datetime(
        series,
        errors="coerce",
    )


# ==========================================================
# DIM_CLIENTE
# ==========================================================

def create_dim_cliente(
    customers: pd.DataFrame,
) -> pd.DataFrame:

    dim = customers[
        [
            "customer_id",
            "customer_unique_id",
            "customer_city",
            "customer_state",
        ]
    ].head(1000).copy()

    dim.rename(
        columns={
            "customer_city": "cidade",
            "customer_state": "estado",
        },
        inplace=True,
    )

    regioes = {
        "AC": "Norte",
        "AL": "Nordeste",
        "AP": "Norte",
        "AM": "Norte",
        "BA": "Nordeste",
        "CE": "Nordeste",
        "DF": "Centro-Oeste",
        "ES": "Sudeste",
        "GO": "Centro-Oeste",
        "MA": "Nordeste",
        "MT": "Centro-Oeste",
        "MS": "Centro-Oeste",
        "MG": "Sudeste",
        "PA": "Norte",
        "PB": "Nordeste",
        "PR": "Sul",
        "PE": "Nordeste",
        "PI": "Nordeste",
        "RJ": "Sudeste",
        "RN": "Nordeste",
        "RS": "Sul",
        "RO": "Norte",
        "RR": "Norte",
        "SC": "Sul",
        "SP": "Sudeste",
        "SE": "Nordeste",
        "TO": "Norte",
    }

    dim["regiao"] = dim["estado"].map(regioes)

    dim = dim.drop_duplicates(
        subset="customer_id"
    )

    dim = _create_surrogate_key(
        dim,
        "id_cliente",
    )

    return dim


# ==========================================================
# DIM_PRODUTO
# ==========================================================

def create_dim_produto(
    products: pd.DataFrame,
    translation: pd.DataFrame | None = None,
) -> pd.DataFrame:

    dim = products.copy()

    dim.rename(
        columns={
            "product_id": "produto_id",
            "product_category_name": "categoria",
            "product_name_lenght": "nome_tamanho",
            "product_description_lenght": "descricao_tamanho",
            "product_photos_qty": "quantidade_fotos",
            "product_weight_g": "peso_g",
            "product_length_cm": "comprimento_cm",
            "product_height_cm": "altura_cm",
            "product_width_cm": "largura_cm",
        },
        inplace=True,
    )

    # Preenche categorias ausentes para satisfazer NOT NULL no schema
    dim["categoria"] = dim["categoria"].fillna("sem_categoria")

    if translation is not None:

        translation = translation.rename(
            columns={
                "product_category_name": "categoria",
                "product_category_name_english": "categoria_en",
            }
        )

        dim = dim.merge(
            translation,
            how="left",
            on="categoria",
        )

    else:

        dim["categoria_en"] = np.nan

    dim["subcategoria"] = "N/A"
    dim["marca"] = "N/A"

    dim["descricao"] = (
        dim["categoria"]
        .fillna("Produto")
        .astype(str)
    )

    dim = dim[
        [
            "produto_id",
            "categoria",
            "categoria_en",
            "subcategoria",
            "marca",
            "descricao",
            "peso_g",
            "comprimento_cm",
            "altura_cm",
            "largura_cm",
        ]
    ].copy()

    dim = dim.drop_duplicates(
        subset="produto_id"
    )

    dim = _create_surrogate_key(
        dim,
        "id_produto",
    )

    return dim


# ==========================================================
# DIM_TEMPO
# ==========================================================

def create_dim_tempo(
    orders: pd.DataFrame,
) -> pd.DataFrame:

    datas = _safe_datetime(
        orders["order_purchase_timestamp"]
    )

    dim = pd.DataFrame()

    dim["data"] = datas.dt.date
    dim["dia"] = datas.dt.day
    dim["mes"] = datas.dt.month
    dim["ano"] = datas.dt.year
    dim["trimestre"] = datas.dt.quarter

    dim["dia_semana"] = datas.dt.day_name()

    dim["feriado"] = False

    dim = dim.drop_duplicates(
        subset="data"
    )

    dim = dim.sort_values(
        "data"
    )

    dim = _create_surrogate_key(
        dim,
        "id_tempo",
    )

    return dim


# ==========================================================
# DIM_VENDEDOR
# ==========================================================

def create_dim_vendedor(
    order_items: pd.DataFrame,
) -> pd.DataFrame:

    dim = pd.DataFrame()

    dim["vendedor_id"] = (
        order_items["seller_id"]
        .drop_duplicates()
        .sort_values()
        .values
    )

    dim["nome"] = (
        "Vendedor "
        + dim["vendedor_id"].str[:8]
    )

    dim["equipe"] = "Marketplace"

    dim["gerente"] = "N/A"

    dim = _create_surrogate_key(
        dim,
        "id_vendedor",
    )

    return dim

# ==========================================================
# DIM_FORMA_PAGAMENTO
# ==========================================================

def create_dim_forma_pagamento(
    payments: pd.DataFrame,
) -> pd.DataFrame:

    dim = (
        payments[
            [
                "payment_type",
                "payment_installments",
            ]
        ]
        .drop_duplicates()
        .copy()
    )

    dim.rename(
        columns={
            "payment_type": "tipo_pagamento",
            "payment_installments": "parcelamento",
        },
        inplace=True,
    )

    dim["forma_pagamento"] = dim["tipo_pagamento"]

    dim = dim.sort_values(
        [
            "tipo_pagamento",
            "parcelamento",
        ]
    )

    dim = _create_surrogate_key(
        dim,
        "id_forma_pagamento",
    )

    return dim


# ==========================================================
# DIM_ENVIO
# ==========================================================

def create_dim_envio(
    orders: pd.DataFrame,
) -> pd.DataFrame:

    dim = orders[
        [
            "order_id",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ]
    ].copy()

    dim["data_compra"] = _safe_datetime(
        dim["order_purchase_timestamp"]
    )

    dim["data_entrega"] = _safe_datetime(
        dim["order_delivered_customer_date"]
    )

    dim["data_prevista"] = _safe_datetime(
        dim["order_estimated_delivery_date"]
    )

    dim["prazo_entrega_dias"] = (
        dim["data_entrega"] - dim["data_compra"]
    ).dt.days

    # Preenche NaN com 0 (pedidos não entregues)
    dim["prazo_entrega_dias"] = dim["prazo_entrega_dias"].fillna(0).astype(int)

    dim["atraso_dias"] = (
        dim["data_entrega"] - dim["data_prevista"]
    ).dt.days

    dim["atraso_dias"] = (
        dim["atraso_dias"]
        .fillna(0)
        .clip(lower=0)
    )

    dim["modalidade_envio"] = np.where(
        dim["prazo_entrega_dias"] <= 7,
        "Express",
        "Standard",
    )

    dim["transportadora"] = "Marketplace"

    # Mantém order_id para o merge na fato_vendas;
    # o load.py remove colunas extras via _align_columns_to_table.
    dim = dim[
        [
            "order_id",
            "modalidade_envio",
            "transportadora",
            "prazo_entrega_dias",
        ]
    ]

    dim = _create_surrogate_key(
        dim,
        "id_envio",
    )

    return dim


# ==========================================================
# DIM_LOJA
# ==========================================================

def create_dim_loja() -> pd.DataFrame:

    dim = pd.DataFrame(
        [
            {
                "loja_id": "olist_main",
                "nome_loja": "Olist Marketplace",
                "cidade": "Curitiba",
                "estado": "PR",
                "regiao": "Sul",
            }
        ]
    )

    dim = _create_surrogate_key(
        dim,
        "id_loja",
    )

    return dim


# ==========================================================
# DIM_AVALIACAO
# ==========================================================

def create_dim_avaliacao(
    reviews: pd.DataFrame,
) -> pd.DataFrame:

    dim = reviews.copy()

    dim.rename(
        columns={
            "review_id": "avaliacao_id",
            "review_score": "nota",
            "review_comment_title": "titulo",
            "review_comment_message": "comentario",
            "review_creation_date": "data_criacao",
            "review_answer_timestamp": "data_resposta",
        },
        inplace=True,
    )

    dim["data_criacao"] = _safe_datetime(
        dim["data_criacao"]
    )

    dim["data_resposta"] = _safe_datetime(
        dim["data_resposta"]
    )

    dim["titulo"] = (
        dim["titulo"]
        .fillna("")
        .astype(str)
    )

    dim["comentario"] = (
        dim["comentario"]
        .fillna("")
        .astype(str)
    )

    dim = dim[
        [
            "avaliacao_id",
            "order_id",
            "nota",
            "titulo",
            "comentario",
            "data_criacao",
            "data_resposta",
        ]
    ]

    dim = dim.drop_duplicates(
        subset="avaliacao_id"
    )

    dim = _create_surrogate_key(
        dim,
        "id_avaliacao",
    )

    return dim

# ==========================================================
# FATO_VENDAS
# ==========================================================

def create_fato_vendas(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    payments: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    reviews: pd.DataFrame,
    dim_tempo: pd.DataFrame,
    dim_cliente: pd.DataFrame,
    dim_produto: pd.DataFrame,
    dim_vendedor: pd.DataFrame,
    dim_pagamento: pd.DataFrame,
    dim_envio: pd.DataFrame,
    dim_avaliacao: pd.DataFrame,
    dim_loja: pd.DataFrame,
) -> pd.DataFrame:

    # =====================================================
    # BASE
    # =====================================================

    df = (
        order_items
        .merge(
            orders,
            on="order_id",
            how="left",
        )
        .merge(
            customers,
            on="customer_id",
            how="left",
        )
        .merge(
            payments,
            on="order_id",
            how="left",
        )
        .merge(
            reviews[
                [
                    "order_id",
                    "review_id",
                ]
            ],
            on="order_id",
            how="left",
        )
    )

    # =====================================================
    # MEDIDAS
    # =====================================================

    df["quantidade"] = 1

    df["valor_unitario"] = df["price"]

    df["frete"] = df["freight_value"]

    df["desconto"] = 0.0

    df["valor_total"] = (
        df["valor_unitario"]
        + df["frete"]
    )

    # Como o dataset Olist não possui custo,
    # utilizamos um percentual apenas para fins analíticos.
    df["custo_total"] = (
        df["valor_unitario"] * 0.70
    )

    df["lucro"] = (
        df["valor_total"]
        - df["custo_total"]
    )

    compra = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce",
    )

    entrega = pd.to_datetime(
        df["order_delivered_customer_date"],
        errors="coerce",
    )

    prevista = pd.to_datetime(
        df["order_estimated_delivery_date"],
        errors="coerce",
    )

    df["dias_entrega"] = (
        entrega - compra
    ).dt.days

    df["atraso_dias"] = (
        entrega - prevista
    ).dt.days

    df["atraso_dias"] = (
        df["atraso_dias"]
        .fillna(0)
        .clip(lower=0)
    )

    # =====================================================
    # LOOKUP TEMPO
    # =====================================================

    tempo_lookup = dim_tempo[
        [
            "id_tempo",
            "data",
        ]
    ].copy()

    tempo_lookup["data"] = pd.to_datetime(
        tempo_lookup["data"]
    ).dt.date

    df["data_compra"] = compra.dt.date

    df = df.merge(
        tempo_lookup,
        left_on="data_compra",
        right_on="data",
        how="left",
    )

    # =====================================================
    # LOOKUP CLIENTE
    # =====================================================

    df = df.merge(
        dim_cliente[
            [
                "id_cliente",
                "customer_id",
            ]
        ],
        on="customer_id",
        how="left",
    )

    # =====================================================
    # LOOKUP PRODUTO
    # =====================================================

    df = df.merge(
        dim_produto[
            [
                "id_produto",
                "produto_id",
            ]
        ],
        left_on="product_id",
        right_on="produto_id",
        how="left",
    )

    # =====================================================
    # LOOKUP VENDEDOR
    # =====================================================

    df = df.merge(
        dim_vendedor[
            [
                "id_vendedor",
                "vendedor_id",
            ]
        ],
        left_on="seller_id",
        right_on="vendedor_id",
        how="left",
    )

    # =====================================================
    # LOOKUP PAGAMENTO
    # =====================================================

    df = df.merge(
        dim_pagamento[
            [
                "id_forma_pagamento",
                "tipo_pagamento",
                "parcelamento",
            ]
        ],
        left_on=[
            "payment_type",
            "payment_installments",
        ],
        right_on=[
            "tipo_pagamento",
            "parcelamento",
        ],
        how="left",
    )

    # =====================================================
    # LOOKUP ENVIO
    # =====================================================

    df = df.merge(
        dim_envio[
            [
                "id_envio",
                "order_id",
            ]
        ],
        on="order_id",
        how="left",
    )

    # =====================================================
    # LOOKUP AVALIAÇÃO
    # =====================================================

    df = df.merge(
        dim_avaliacao[
            [
                "id_avaliacao",
                "avaliacao_id",
            ]
        ],
        left_on="review_id",
        right_on="avaliacao_id",
        how="left",
    )

    # =====================================================
    # LOJA
    # =====================================================

    id_loja = int(
        dim_loja.iloc[0]["id_loja"]
    )

    # =====================================================
    # FATO
    # =====================================================

    fato = pd.DataFrame()

    fato["id_fato"] = np.arange(
        1,
        len(df) + 1,
    )

    fato["id_tempo"] = df["id_tempo"]

    fato["id_cliente"] = df["id_cliente"]

    fato["id_produto"] = df["id_produto"]

    fato["id_loja"] = id_loja

    fato["id_vendedor"] = df["id_vendedor"]

    fato["id_forma_pagamento"] = (
        df["id_forma_pagamento"]
    )

    fato["id_envio"] = df["id_envio"]

    fato["id_avaliacao"] = (
        df["id_avaliacao"]
    )

    fato["quantidade"] = df["quantidade"]

    fato["valor_unitario"] = (
        df["valor_unitario"]
    )

    fato["desconto"] = df["desconto"]

    fato["frete"] = df["frete"]

    fato["valor_total"] = (
        df["valor_total"]
    )

    fato["custo_total"] = (
        df["custo_total"]
    )

    fato["lucro"] = df["lucro"]

    fato["dias_entrega"] = (
        df["dias_entrega"]
    )

    fato["atraso_dias"] = (
        df["atraso_dias"]
    )

    fato = fato.fillna(
        {
            "id_tempo": 0,
            "id_cliente": 0,
            "id_produto": 0,
            "id_vendedor": 0,
            "id_forma_pagamento": 0,
            "id_envio": 0,
            "id_avaliacao": 0,
        }
    )

    return fato