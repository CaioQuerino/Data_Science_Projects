from sqlalchemy import String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimLoja(Base):
    __tablename__ = "dim_loja"

    id_loja: Mapped[int] = mapped_column(primary_key=True)

    loja_id: Mapped[str] = mapped_column(String(80), unique=True)

    nome_loja: Mapped[str] = mapped_column(String(150))

    cidade: Mapped[str] = mapped_column(String(80))
    estado: Mapped[str] = mapped_column(String(2))
    regiao: Mapped[str] = mapped_column(String(30))

    vendas = relationship("FatoVendas", back_populates="loja")