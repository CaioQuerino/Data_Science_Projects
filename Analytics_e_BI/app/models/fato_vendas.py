from decimal import Decimal
from sqlalchemy import ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base


class FatoVendas(Base):
    __tablename__ = "fato_vendas"

    id_fato: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # ===============================
    # CHAVES ESTRANGEIRAS
    # ===============================

    id_tempo: Mapped[int] = mapped_column(
        ForeignKey("dim_tempo.id_tempo"),
        nullable=False,
    )

    id_cliente: Mapped[int] = mapped_column(
        ForeignKey("dim_cliente.id_cliente"),
        nullable=False,
    )

    id_produto: Mapped[int] = mapped_column(
        ForeignKey("dim_produto.id_produto"),
        nullable=False,
    )

    id_loja: Mapped[int] = mapped_column(
        ForeignKey("dim_loja.id_loja"),
        nullable=False,
    )

    id_vendedor: Mapped[int] = mapped_column(
        ForeignKey("dim_vendedor.id_vendedor"),
        nullable=False,
    )

    id_forma_pagamento: Mapped[int] = mapped_column(
        ForeignKey("dim_forma_pagamento.id_forma_pagamento"),
        nullable=False,
    )

    id_envio: Mapped[int] = mapped_column(
        ForeignKey("dim_envio.id_envio"),
        nullable=False,
    )

    id_avaliacao: Mapped[int] = mapped_column(
        ForeignKey("dim_avaliacao.id_avaliacao"),
        nullable=True,
    )

    # ===============================
    # MEDIDAS
    # ===============================

    quantidade: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    valor_unitario: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    desconto: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=0,
    )

    frete: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=0,
    )

    valor_total: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    custo_total: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    lucro: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    dias_entrega: Mapped[int] = mapped_column(
        Integer,
        nullable=True,
    )

    atraso_dias: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    # ===============================
    # RELACIONAMENTOS
    # ===============================

    tempo = relationship(
        "DimTempo",
        back_populates="vendas",
    )

    cliente = relationship(
        "DimCliente",
        back_populates="vendas",
    )

    produto = relationship(
        "DimProduto",
        back_populates="vendas",
    )

    loja = relationship(
        "DimLoja",
        back_populates="vendas",
    )

    vendedor = relationship(
        "DimVendedor",
        back_populates="vendas",
    )

    forma_pagamento = relationship(
        "DimFormaPagamento",
        back_populates="vendas",
    )

    envio = relationship(
        "DimEnvio",
        back_populates="vendas",
    )

    avaliacao = relationship(
        "DimAvaliacao",
        back_populates="vendas",
    )