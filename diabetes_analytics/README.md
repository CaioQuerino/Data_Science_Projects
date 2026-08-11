# Diabetes Personal Analytics

## Visão geral

O **Diabetes Personal Analytics** é uma aplicação Python local para registrar glicemias, refeições, alimentos, aplicações de insulina e parâmetros configuráveis; consolidar macronutrientes; estimar IOB; analisar impacto histórico; e treinar um baseline temporal de Machine Learning para tendência glicêmica. O histórico é preservado em SQLite e a arquitetura separa persistência, domínio, serviços e camada de ML.

> **Aviso de segurança:** sou uma aplicação de registro e análise pessoal. Os cálculos de insulina e as previsões são resultados matemáticos/estatísticos baseados nos parâmetros armazenados; não são prescrição, diagnóstico nem instrução médica. Decisões clínicas devem ser confirmadas com profissional de saúde.

## Estrutura

| Diretório/arquivo | Responsabilidade |
|---|---|
| `app/database` | Schema SQLite, conexão, inicialização e repositórios |
| `app/domain` | Regras de glicemia, refeições, alimentos e insulina |
| `app/services` | Integração USDA e análises históricas |
| `app/ml` | Engenharia de features, divisão temporal, treinamento e previsão |
| `streamlit_app.py` | Interface local opcional |
| `notebooks` | Ponto de partida para análise exploratória |
| `tests` | Testes unitários de persistência e regras principais |
| `docs` | ERD e dicionário de dados |

## Instalação

Recomenda-se Python 3.11 ou superior e um ambiente virtual. No diretório do projeto, execute:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m scripts.init_db
```

O banco `data/diabetes.db` é criado com usuário principal, alvo de 110 mg/dL, fator de sensibilidade de 40 mg/dL/U, relação I:C padrão de 15 g/U, duração de IOB de 4 horas e uma relação I:C inicial para cada período alimentar.

## Execução

Para usar a interface local:

```bash
streamlit run streamlit_app.py
```

Para usar a CLI:

```bash
python -m app.main init
python -m app.main glucose 145 --at 2026-08-11T12:30:00+00:00
python -m app.main insulin 2 --at 2026-08-11T12:30:00+00:00 --type rapid
```

A API USDA FoodData Central é opcional. Para habilitá-la, preencha `USDA_API_KEY` no `.env`; sem a chave, ainda é possível cadastrar alimentos manualmente por meio dos serviços Python. A consulta usa o endpoint oficial de busca e armazena no SQLite os valores retornados para rastreabilidade local.

## Refeições e períodos

O banco aceita exclusivamente `CAFÉ DA MANHÃ`, `COLAÇÃO`, `ALMOÇO`, `LANCHE`, `JANTAR` e `CEIA`. A validação existe em dois níveis: `MealPeriod` na camada de domínio e `CHECK` no SQLite. Cada item é armazenado com um snapshot dos nutrientes, quantidade e vínculo ao alimento.

## Cálculos

A relação I:C pode variar por período. O serviço de análise expõe os componentes de forma separada: carboidratos divididos pela relação I:C, correção matemática baseada em alvo e sensibilidade, IOB ativa e total estimado não negativo após subtração da IOB. A IOB da primeira versão é uma aproximação linear configurada pela duração da ação. Esses componentes devem ser interpretados como transparência do cálculo, não como recomendação de dose.

## Machine Learning

O baseline usa `Ridge` dentro de um `Pipeline` Scikit-Learn com imputação, padronização e codificação one-hot do período alimentar. As features incluem glicose atual/anterior, hora, período, carboidratos, proteína, gordura, fibra, insulina ativa, bolus e tempo desde a última aplicação. O target padrão é a primeira glicemia observada aproximadamente 60 minutos depois, com tolerância de 30 minutos.

A separação é cronológica: os registros antigos formam treino e os mais recentes formam teste. Não há `train_test_split` aleatório nem embaralhamento. Para treinar:

```bash
python -m scripts.train_model
```

Ou pelo módulo:

```bash
python -m app.main train
python -m app.main predict
```

O artefato fica em `data/model.pkl` e seus metadados, métricas MAE/RMSE/R² e intervalos temporais ficam em `data/model_metadata.json`. O modelo exige pelo menos seis exemplos pareados entre leitura atual e futura.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes verificam a restrição dos períodos, integridade referencial, multiplicação de nutrientes por quantidade, histórico de glicemia, decaimento linear da IOB, matemática por período e separação temporal.

## Evolução planejada

A versão 0.1 deixa a base pronta para importar dados de sensores, adicionar horizontes de previsão de 30/90/120 minutos, usar modelos temporais mais sofisticados, expandir análises causais com mais observações e conectar outras fontes nutricionais. Qualquer evolução deve manter a separação temporal e a explicabilidade do baseline.
