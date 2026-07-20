from datetime import date

from sqlalchemy import Boolean, Integer, String, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimTempo(Base):
    __tablename__ = "dim_tempo"

    id_tempo: Mapped[int] = mapped_column(primary_key=True)

    data: Mapped[date] = mapped_column(Date, unique=True)

    dia: Mapped[int] = mapped_column(Integer)
    mes: Mapped[int] = mapped_column(Integer)
    trimestre: Mapped[int] = mapped_column(Integer)
    ano: Mapped[int] = mapped_column(Integer)

    dia_semana: Mapped[str] = mapped_column(String(20))
    feriado: Mapped[bool] = mapped_column(Boolean, default=False)

    vendas = relationship("FatoVendas", back_populates="tempo")