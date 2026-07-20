from sqlalchemy import String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class DimProduto(Base):
    __tablename__ = "dim_produto"

    id_produto: Mapped[int] = mapped_column(primary_key=True)

    produto_id: Mapped[str] = mapped_column(String(80), unique=True)

    categoria: Mapped[str] = mapped_column(String(100))
    categoria_en: Mapped[str] = mapped_column(String(100), nullable=True)
    subcategoria: Mapped[str] = mapped_column(String(100))
    marca: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str] = mapped_column(String(255))

    # Atributos físicos (opcionais, mas presentes no DataFrame transformado)
    peso_g: Mapped[float] = mapped_column(nullable=True)
    comprimento_cm: Mapped[float] = mapped_column(nullable=True)
    altura_cm: Mapped[float] = mapped_column(nullable=True)
    largura_cm: Mapped[float] = mapped_column(nullable=True)

    vendas = relationship("FatoVendas", back_populates="produto")