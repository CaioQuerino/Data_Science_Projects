"""
Inicialização dos models do Data Warehouse.
Importar este módulo registra todos os models no Base.metadata.
"""

from .base import Base

from .dim_avaliacao import DimAvaliacao
from .dim_cliente import DimCliente
from .dim_envio import DimEnvio
from .dim_forma_pagamento import DimFormaPagamento
from .dim_loja import DimLoja
from .dim_produto import DimProduto
from .dim_tempo import DimTempo
from .dim_vendedor import DimVendedor
from .fato_vendas import FatoVendas

__all__ = [
    "Base",
    "DimTempo",
    "DimCliente",
    "DimProduto",
    "DimLoja",
    "DimVendedor",
    "DimFormaPagamento",
    "DimEnvio",
    "DimAvaliacao",
    "FatoVendas",
]