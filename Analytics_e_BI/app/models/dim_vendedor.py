from sqlalchemy import String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimVendedor(Base):
    __tablename__ = "dim_vendedor"

    id_vendedor: Mapped[int] = mapped_column(primary_key=True)

    vendedor_id: Mapped[str] = mapped_column(String(80), unique=True)

    nome: Mapped[str] = mapped_column(String(150))
    equipe: Mapped[str] = mapped_column(String(100))
    gerente: Mapped[str] = mapped_column(String(100))

    vendas = relationship("FatoVendas", back_populates="vendedor")