# Data Pilot — Análise Inteligente de Dados com Agentes de IA

Projeto final do bootcamp **Santander - Dados com Python e IA**, da DIO.

O Data Pilot é um painel de vendas em Python que também conversa: o usuário pergunta em português e um agente de IA responde usando métricas calculadas pelo código. A regra central é simples: **o Python calcula, a IA só explica**. Assim, o modelo não inventa números.

## O que o projeto faz

A aplicação tem dois menus:

1. **Painel de vendas**
   - Receita total
   - Pedidos concluídos
   - Ticket médio
   - Receita média por cliente
   - Filtro por categoria
   - Gráfico de receita por mês
   - Gráfico de receita por categoria
   - Gráfico das cinco cidades com maior receita

2. **Conversar com os dados**
   - Perguntas em linguagem natural
   - O modelo escolhe qual função de métrica chamar
   - O Python executa o cálculo
   - O modelo explica o resultado retornado pela função

Exemplos de perguntas:

- “Qual foi a receita total?”
- “Qual é o ticket médio de Eletrônicos?”
- “Quantos pedidos concluídos tivemos?”
- “Qual é a receita média por cliente?”
- “Quais são as cinco cidades que mais vendem?”

## Origem e preparação dos dados

Os dados estão em `data/sales.csv`, uma base de vendas criada para este projeto, com pedidos, datas, clientes, cidades, categorias, produtos, quantidades, preços e status.

O script `scripts/preparar_dados.py`:

1. Lê `data/sales.csv` com pandas.
2. Remove linhas duplicadas.
3. Converte a coluna de data.
4. Padroniza o status, removendo espaços, caixa alta e acentos.
5. Cria a coluna `receita`, calculada por `quantidade * preco_unitario`.
6. Salva `data/sales_tratado.csv` com `;` como separador e vírgula como decimal.

Todas as métricas consideram somente pedidos com status `concluido`.

## Melhoria escolhida

A melhoria implementada foi uma **métrica nova: receita média por cliente**, disponível tanto no painel quanto no chat por meio de uma ferramenta própria.

Também foi incluído um gráfico das cinco cidades com maior receita.

## Ferramentas que o modelo pode chamar

O agente usa function calling com estas ferramentas:

- `receita_total(categoria=None)`
- `total_pedidos(categoria=None)`
- `ticket_medio(categoria=None)`
- `receita_media_por_cliente(categoria=None)`
- `receita_por_mes(categoria=None)`
- `receita_por_categoria()`
- `top_cidades(limite=5)`

Cada ferramenta é descrita com nome, descrição e parâmetros. O modelo escolhe a ferramenta, o Python executa a função correspondente e o resultado volta para o modelo formular a resposta.

## Tecnologias

- Python
- pandas
- Streamlit
- Plotly
- OpenRouter
- Modelo gratuito `openrouter/free`
- Function calling

## Como instalar e rodar

Crie e ative um ambiente virtual, depois instale as dependências:

```bash
pip install -r requirements.txt
```

Prepare os dados:

```bash
python scripts/preparar_dados.py
```

Copie o arquivo de exemplo de variáveis de ambiente:

```bash
cp .env.example .env
```

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edite o `.env` e coloque sua chave do OpenRouter:

```text
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

O arquivo `.env` está no `.gitignore` e não deve ser enviado ao GitHub. Somente o `.env.example` é versionado.

Rode a aplicação com Streamlit:

```bash
streamlit run app.py
```

## Estrutura do projeto

```text
data-pilot/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── assets/
├── data/
│   ├── sales.csv
│   └── sales_tratado.csv
├── scripts/
│   └── preparar_dados.py
└── src/
    ├── __init__.py
    ├── agente.py
    └── metricas.py
```

## Evidências de funcionamento

Prints do painel e de uma conversa respondida serão adicionados à pasta `assets/` após a execução local e referenciados nesta seção.

## Observações

- O modelo gratuito do OpenRouter pode ter limite de uso e variação de velocidade; uma resposta do chat pode falhar ocasionalmente.
- Se a conta do OpenRouter já teve crédito, o roteador `openrouter/free` pode escolher um modelo pago em algumas situações. Convém acompanhar o saldo.
- Os números do chat e do painel vêm das mesmas funções em `src/metricas.py`, garantindo consistência entre as duas telas.
