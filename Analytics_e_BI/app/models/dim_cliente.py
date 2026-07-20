from sqlalchemy import String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimCliente(Base):
    __tablename__ = "dim_cliente"

    id_cliente: Mapped[int] = mapped_column(primary_key=True)

    customer_id: Mapped[str] = mapped_column(String(80), unique=True)
    customer_unique_id: Mapped[str] = mapped_column(String(80))

    cidade: Mapped[str] = mapped_column(String(80))
    estado: Mapped[str] = mapped_column(String(2))
    regiao: Mapped[str] = mapped_column(String(30))

    vendas = relationship("FatoVendas", back_populates="cliente")