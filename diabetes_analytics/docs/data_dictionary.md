# Dicionário de dados

A aplicação usa SQLite com chaves estrangeiras ativadas, restrições de domínio e índices temporais. Todos os instantes são armazenados como texto ISO 8601 com offset, preservando a ordem temporal sem depender do relógio da interface.

| Tabela | Finalidade | Restrições relevantes |
|---|---|---|
| `users` | Perfil local do usuário | Uma configuração por usuário |
| `configurations` | Alvo, sensibilidade, relação I:C padrão e duração da IOB | Valores positivos; duração até 12 h |
| `period_settings` | Relação I:C por período | Apenas os seis períodos definidos no PRD |
| `glucose_readings` | Histórico de glicemias | Fonte controlada e valor entre 0 e 1000 mg/dL |
| `foods` | Alimentos e nutrientes consultados | Fonte/ID externo únicos; nutrientes não negativos |
| `meals` | Cabeçalho da refeição | Período restrito e glicemia pré-refeição opcional |
| `meal_items` | Itens com snapshot nutricional | Quantidade positiva e integridade referencial |
| `insulin_applications` | Aplicações históricas | Tipo controlado e unidades positivas |

Os nutrientes de um item são copiados no momento da inclusão para preservar o histórico mesmo que uma fonte externa altere os valores posteriormente.
