# Modelo Dimensional - Esquema Estrela

```mermaid
erDiagram

    FATO_VENDAS {
        int id_fato PK
        int id_tempo FK
        int id_cliente FK
        int id_produto FK
        int id_loja FK
        int id_vendedor FK
        int id_forma_pagamento FK
        int id_envio FK
        decimal quantidade
        decimal valor_unitario
        decimal desconto
        decimal frete
        decimal valor_total
        decimal custo_total
    }

    DIM_TEMPO {
        int id_tempo PK
        date data
        int dia
        int mes
        int trimestre
        int ano
        string dia_semana
        boolean feriado
    }

    DIM_CLIENTE {
        int id_cliente PK
        string customer_id
        string customer_unique_id
        string cidade
        string estado
        string regiao
    }

    DIM_PRODUTO {
        int id_produto PK
        string produto_id
        string categoria
        string subcategoria
        string marca
        string descricao
    }

    DIM_LOJA {
        int id_loja PK
        string loja_id
        string nome_loja
        string cidade
        string estado
        string regiao
    }

    DIM_VENDEDOR {
        int id_vendedor PK
        string vendedor_id
        string nome
        string equipe
        string gerente
    }

    DIM_FORMA_PAGAMENTO {
        int id_forma_pagamento PK
        string forma_pagamento
        string tipo_pagamento
        string parcelamento
    }

    DIM_ENVIO {
        int id_envio PK
        string modalidade_envio
        string transportadora
        int prazo_entrega_dias
    }

    DIM_TEMPO ||--o{ FATO_VENDAS : "id_tempo"

    DIM_CLIENTE ||--o{ FATO_VENDAS : "id_cliente"

    DIM_PRODUTO ||--o{ FATO_VENDAS : "id_produto"

    DIM_LOJA ||--o{ FATO_VENDAS : "id_loja"

    DIM_VENDEDOR ||--o{ FATO_VENDAS : "id_vendedor"

    DIM_FORMA_PAGAMENTO ||--o{ FATO_VENDAS : "id_forma_pagamento"

    DIM_ENVIO ||--o{ FATO_VENDAS : "id_envio"
```

---

## Cardinalidade

| Tabela Dimensão | Tabela Fato | Relacionamento |
|-----------------|-------------|----------------|
| DIM_TEMPO | FATO_VENDAS | 1:N |
| DIM_CLIENTE | FATO_VENDAS | 1:N |
| DIM_PRODUTO | FATO_VENDAS | 1:N |
| DIM_LOJA | FATO_VENDAS | 1:N |
| DIM_VENDEDOR | FATO_VENDAS | 1:N |
| DIM_FORMA_PAGAMENTO | FATO_VENDAS | 1:N |
| DIM_ENVIO | FATO_VENDAS | 1:N |

## Observações

- Modelo do tipo **Star Schema (Esquema Estrela)**.
- A tabela fato armazena as métricas do negócio.
- As dimensões armazenam os atributos utilizados para análise.
- Cada registro da tabela fato referencia exatamente um registro de cada dimensão.
- Cada dimensão pode estar associada a milhares de registros na tabela fato.