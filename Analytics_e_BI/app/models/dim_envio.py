from sqlalchemy import Integer, String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimEnvio(Base):
    __tablename__ = "dim_envio"

    id_envio: Mapped[int] = mapped_column(primary_key=True)

    modalidade_envio: Mapped[str] = mapped_column(String(80))
    transportadora: Mapped[str] = mapped_column(String(100))
    prazo_entrega_dias: Mapped[int] = mapped_column(Integer)

    vendas = relationship("FatoVendas", back_populates="envio")