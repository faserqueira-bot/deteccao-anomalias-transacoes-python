# Detecção de Anomalias em Transações em Python

Projeto desenvolvido para o bootcamp **Santander - Dados com Python e IA**, da DIO.

O objetivo é detectar transações fraudulentas de cartão de crédito com machine learning, tratando o forte desbalanceamento entre transações normais e fraudes.

## Problema e desbalanceamento

A base possui 284.807 transações, das quais apenas 492 são fraudes (0,1727%). Por isso, acurácia isolada é uma métrica enganosa: prever “não é fraude” para todas as transações produziria cerca de 99,83% de acurácia, mas não detectaria nenhuma fraude.

A avaliação prioriza, para a classe de fraude:

- **Recall:** proporção das fraudes detectadas.
- **Precisão:** proporção dos alertas que realmente eram fraudes.
- **F1:** equilíbrio entre precisão e recall.
- **AUC-ROC e PR-AUC:** qualidade da ordenação das transações por risco, com destaque para PR-AUC por causa da classe rara.

## Base de dados

O notebook lê o arquivo `creditcard.csv` pelo link indicado no desafio:

https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv

O dataset não é incluído neste repositório.

## Preparação dos dados

1. Remoção de 1.081 linhas duplicadas, restando 283.726 registros.
2. Separação estratificada entre treino e teste na proporção de 80/20, com `random_state=42`.
3. Padronização de `Time` e `Amount` com `StandardScaler`, ajustado somente nos dados de treino.
4. Aplicação de SMOTE somente no conjunto de treino.
5. Conjunto de teste mantido desbalanceado, com 56.746 transações e 95 fraudes, para representar melhor o problema real.

## Modelos comparados

Foram treinados e comparados:

- Regressão Logística
- Random Forest
- XGBoost

Resultados no conjunto de teste, com o limiar padrão de 0,50:

| Modelo | Precisão | Recall | F1 | AUC-ROC | PR-AUC |
|---|---:|---:|---:|---:|---:|
| Regressão Logística | 0,0530 | 0,8737 | 0,1000 | 0,9619 | 0,6769 |
| Random Forest | 0,9231 | 0,7579 | 0,8324 | 0,9678 | 0,7983 |
| XGBoost | 0,5833 | 0,8105 | 0,6784 | 0,9740 | 0,8073 |

A Random Forest obteve o melhor F1 no limiar padrão. O XGBoost apresentou melhor AUC-ROC e PR-AUC, indicando melhor ordenação das transações por risco, e foi escolhido para otimização.

## Otimização do XGBoost

A busca de hiperparâmetros usou `RandomizedSearchCV`, validação cruzada estratificada e PR-AUC como métrica de seleção. O SMOTE foi colocado dentro do pipeline de validação para ser aplicado apenas nos dados de treino de cada dobra, evitando vazamento de dados.

Melhores parâmetros encontrados:

- `n_estimators=300`
- `max_depth=4`
- `learning_rate=0,1`

Melhor PR-AUC na validação cruzada: **0,8309**.

Resultado do XGBoost otimizado no teste, ainda com limiar 0,50:

- Precisão: **0,4938**
- Recall: **0,8316**
- F1: **0,6196**
- AUC-ROC: **0,9695**
- PR-AUC: **0,8162**
- Fraudes detectadas: **79 de 95**
- Fraudes perdidas: **16**
- Alarmes falsos: **81**

## Escolha do limiar de decisão

Também foram comparados três limiares para o XGBoost otimizado:

| Limiar | Precisão | Recall | F1 | Alarmes falsos | Fraudes perdidas |
|---:|---:|---:|---:|---:|---:|
| 0,30 | 0,3152 | 0,8526 | 0,4602 | 176 | 14 |
| 0,50 | 0,4938 | 0,8316 | 0,6196 | 81 | 16 |
| 0,70 | 0,6333 | 0,8000 | 0,7070 | 44 | 19 |

O limiar escolhido foi **0,70**, porque apresentou o melhor F1 entre os valores testados e reduziu fortemente os alarmes falsos, mantendo recall de 80%.

## Explicabilidade com SHAP

A análise SHAP do XGBoost otimizado indicou como variáveis mais importantes:

1. `V14`
2. `V4`
3. `V12`
4. `V1`
5. `V8`

As variáveis `V1` a `V28` são componentes anonimizados da base, portanto o resultado mostra quais padrões anonimizados mais influenciam o modelo, sem permitir uma interpretação direta de negócio para cada variável.

## Adaptações realizadas nesta implementação

- Uso de PR-AUC como métrica principal da busca de hiperparâmetros, por ser mais informativa para a classe rara.
- SMOTE dentro do pipeline de validação cruzada, evitando vazamento entre treino e validação.
- Comparação explícita de limiares de decisão, em vez de aceitar automaticamente o limiar padrão de 0,50.
- Inclusão das curvas ROC e Precision-Recall para comparar os modelos.
- Uso do SHAP para identificar as variáveis que mais influenciaram o modelo otimizado.

## Arquivo do projeto

- `deteccao_anomalias_transacoes.ipynb` — notebook com preparação dos dados, treinamento, avaliação, curvas, otimização e explicabilidade.

## Como executar

1. Abra o notebook no Google Colab ou em outro ambiente Jupyter.
2. Execute as células na ordem.
3. A célula de instalação baixa `imbalanced-learn`, `xgboost` e `shap`.
4. O dataset é lido diretamente pelo link indicado acima.

## Limitações

- As variáveis anonimizadas limitam a interpretação de negócio.
- A busca de hiperparâmetros foi reduzida para caber no tempo e nos recursos do ambiente.
- O limiar ideal em produção dependeria do custo relativo entre perder uma fraude e gerar um alarme falso.
