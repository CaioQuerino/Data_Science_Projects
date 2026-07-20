# 🗺️ Roadmap do Projeto de Data Analytics & Engineering

Este documento apresenta o plano de desenvolvimento, progresso e arquitetura do projeto, mapeando desde a concepção do problema de negócio até a entrega dos KPIs.

---

## 📌 Status do Projeto

- [x] **Kaggle (Definição da fonte dos dados)**
- [x] **Análise Exploratória de Dados (EDA)**
- [x] **README (Problema Real) (Alinhamento de negócio e documentação)**
- [x] **Data Analytics (Estrutura de Pastas) (data/processed/csv's e /raw)**
- [x] **Engenharia de Dados (ETL/ELT) Fase E**
- [x] **Transformação dos dados (Limpeza dos dados) Fase T**
- [x] **Carregar dados na tabela, Fase L**
- [x] **Modelagem dimensional**
- [x] **Diagrama de Entidade-Relacionamento (Mermaid)**
- [x] **Criar Tabelas dimensionais (dim_entidade)**
- [x] **Criar Tabela Fato**
- [x] **Banco de Dados (Armazenamento final em Data Warehouse/Lakehouse)**
- [x] **KPIs & Analytics (Visualização e métricas de negócio)**

---

## 🚀 Fases do Desenvolvimento

### 1. Concepção e Governança
- [x] **Definição da Fonte**: Escolha e validação do dataset no **Kaggle**.
- [x] **Documentação de Negócio**: Criação do `README.md` detalhando o **Problema Real** a ser resolvido.
- [x] **Estrutura de Diretórios**: Organização do Data Lake local:
  - `data/raw/` (Dados brutos/originais)
  - `data/processed/` (Dados limpos e tratados em CSV/Parquet)

### 2. Pipeline de Dados (ETL)
- [x] **Extração (E)**: Script de ingestão automatizada dos dados da fonte para a pasta `data/raw/`.
- [x] **Transformação (T)**: Limpeza de dados, tratamento de valores nulos/duplicados e padronização de tipos (Data Cleaning).
- [x] **Carga (L)**: Processamento final e persistência dos dados tratados na pasta `data/processed/`.

### 3. Modelagem de Dados e Armazenamento
- [x] **Modelagem Dimensional**: Desenho da arquitetura de dados utilizando o modelo **Star Schema** (Tabelas Fato e Dimensão).
- [x] **Documentação Visual**: Criação do diagrama de Entidade-Relacionamento utilizando **Mermaid ERD**.
- [x] **DDL (Data Definition Language)**: Criação dos scripts SQL para estruturação das tabelas:
  - Tabelas de Dimensão (`dim_entidade`)
  - Tabela Fato (`fato_evento`)
- [x] **Data Warehouse**: Configuração e carga do modelo dimensional no Banco de Dados.

### 4. Analytics & Business Intelligence 🕒 *(Em Andamento)*
- [ ] **Definição de Métricas**: Mapeamento dos **KPIs** estratégicos para o negócio.
- [ ] **Construção do Dashboard**: Criação dos relatórios visuais para tomada de decisão.

---

## 📐 Arquitetura do Modelo Dimensional (Preview)

```mermaid
erDiagram
    dim_entidade ||--o{ fato_evento : "1:N"
    fato_evento {
        int id_fato PK
        int id_dimensao FK
        float metrica_valor
    }
    dim_entidade {
        int id_dimensao PK
        string atributo
    }
```

---

## 🛠️ Tecnologias Utilizadas

* **Fonte**: Kaggle API
* **Linguagem Principal**: Python (Pandas / Polars)
* **Banco de Dados**: [Inserir o seu Banco, ex: PostgreSQL / DuckDB / MySQL]
* **Visualização**: [Inserir a ferramenta, ex: Power BI / Looker Studio / Streamlit]
