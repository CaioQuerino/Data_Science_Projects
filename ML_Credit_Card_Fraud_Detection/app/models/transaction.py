from sqlalchemy import Float, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class CleanedTransaction(Base):
    """
    Modelo ORM que reflete a tabela 'cleaned_transactions' 
    gerada após o pré-processamento do dataset do Kaggle.
    """
    __tablename__ = "cleaned_transactions"

    # Definimos uma chave primária autoincrementada para controle do banco
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # As duas colunas transformadas pelo Feature Engineering
    scaled_amount: Mapped[float] = mapped_column(Float, nullable=False)
    scaled_time: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Coluna Alvo (Target): 0 para legítima, 1 para fraude
    Class: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

# Injeção dinâmica das colunas V1 até V28 nos metadados do SQLAlchemy
# Isso evita código repetitivo e mantém o modelo enxuto.
for i in range(1, 29):
    column_name = f"V{i}"
    setattr(
        CleanedTransaction, 
        column_name, 
        mapped_column(Float, nullable=False)
    )
