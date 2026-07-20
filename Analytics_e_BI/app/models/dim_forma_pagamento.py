from sqlalchemy import String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimFormaPagamento(Base):
    __tablename__ = "dim_forma_pagamento"

    id_forma_pagamento: Mapped[int] = mapped_column(primary_key=True)

    forma_pagamento: Mapped[str] = mapped_column(String(50))
    tipo_pagamento: Mapped[str] = mapped_column(String(50))
    parcelamento: Mapped[str] = mapped_column(String(50))

    vendas = relationship(
        "FatoVendas",
        back_populates="forma_pagamento"
    )