# Projeto 1 — Analytics & BI
## Marketplace Analytics: Dashboard Executivo para E-commerce
### Problema de negócio

Uma empresa de e-commerce possui milhões de registros de pedidos, clientes, pagamentos e avaliações, mas os gestores não conseguem responder rapidamente perguntas como:

- [x] Quais produtos mais lucrativos?
- [x] Qual categoria vende mais?
- [x] Como está a retenção de clientes?
- [x] Quais estados geram mais receita?
- [x] O tempo de entrega influencia as avaliações?

### Análise Exploratória (EDA)
A Análise Exploratória de Dados (EDA) é o primeiro passo na ciência de dados. Ela investiga e resume as principais características de um dataset (conjunto de dados) por meio de métodos estatísticos e visuais. Seu objetivo é descobrir padrões, identificar anomalias (outliers), verificar suposições e guiar decisões antes de aplicar modelos formais.

### Formas Normais vs. Modelagem Dimensional: 

Em projetos de Business Intelligence (BI) e Data Warehouse, as Formas Normais (1FN, 2FN, 3FN) são usadas em bancos transacionais (OLTP). Na Modelagem Dimensional (Fato e Dimensão), nós seguimos o modelo Star Schema ou Snowflake, que são propositalmente desnormalizados. O termo "Formas Normais" não cabe aqui.

Você será o Analista de Dados responsável por construir toda a camada analítica.

### Dataset

Utilize o [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/data).

Esse dataset contém:

- Clientes
- Pedidos
- Produtos
- Pagamentos
- Reviews
- Geolocalização
- Vendedores

São aproximadamente 100 mil pedidos reais.

### Tecnologias
- [x] Python
- [x] Pandas
- [] NumPy
- [x] SQL
- [x] PostgreSQL
- [] Power BI ou Looker Studio
- [x] Docker
- [x] Git

### O que empresas querem ver
- [x] [ETL](/app/etl/)
- [x] [Limpeza de dados](/app/etl/transform.py)
- [x] [Modelagem dimensional](/doc/modelo_dimencional.png)
- [x] [KPIs](/reports/)
- [] Dashboard executivo
- [] Storytelling
- [] Entregáveis
- [x] [Pipeline ETL](/app/etl/pipeline.py)
- [x] [Banco PostgreSQL](/docker-compose.yml)
- [] Dashboard executivo
- [x] [Documentação](/README.md)
- [x] [README profissional](/doc/README.md)