from datetime import datetime
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base


class DimAvaliacao(Base):
    __tablename__ = "dim_avaliacao"

    id_avaliacao: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    avaliacao_id: Mapped[str] = mapped_column(
        String(80),
        unique=True,
        nullable=False,
    )

    order_id: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
        index=True,
    )

    nota: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    titulo: Mapped[str] = mapped_column(
        String(255),
        default="",
        nullable=False,
    )

    comentario: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    data_criacao: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    data_resposta: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    vendas = relationship(
        "FatoVendas",
        back_populates="avaliacao",
    )