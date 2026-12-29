# Data Pilot — Painel de Vendas com Agente de IA

Aplicação em Python que combina um **painel interativo de vendas** (Streamlit + Plotly) com um **chat em linguagem natural** integrado ao **OpenRouter** usando chamada de ferramentas (*tool calling*), sem frameworks de agentes.

A regra principal do projeto: **o Python calcula todas as métricas, e a IA apenas escolhe qual função chamar e explica o resultado em português**, evitando números inventados.

Projeto final desenvolvido durante o Bootcamp **Santander - Dados com Python e IA** da [DIO](https://dio.me).

## Dados

O projeto utiliza uma base **sintética/fictícia** de vendas de uma loja (`data/sales.csv`), criada para fins educacionais, com 22 registros (incluindo 2 duplicados e variações de escrita no `status` para demonstrar a etapa de limpeza).

O script `limpeza.py` remove duplicados, converte datas, padroniza o `status` (`concluido`, `cancelado`, `pendente`), cria a coluna `receita` (`quantidade * preco_unitario`) e salva `data/sales_limpo.csv` com `;` como separador e `,` como decimal (20 registros únicos: 15 concluídos, 4 cancelados e 1 pendente).

## Estrutura do projeto

- `data/sales.csv` — dados brutos fictícios de vendas
- `data/sales_limpo.csv` — base tratada (`;` e decimal `,`)
- `limpeza.py` — preparação e limpeza com `pandas`
- `metricas.py` — funções de cálculo de negócio (sobre pedidos concluídos, exceto taxa de cancelamento)
- `agente.py` — integração direta com OpenRouter via `requests` e definição das ferramentas
- `app.py` — interface Streamlit com 2 menus (`Painel de Vendas` e `Chat com os Dados`)
- `.env.example` — modelo das variáveis de ambiente (sem chave real)
- `.gitignore` — protege o `.env` e arquivos temporários de irem para o repositório
- `requirements.txt` — dependências do projeto

## Ferramentas disponíveis para o agente

Todas as ferramentas aceitam filtro opcional por `categoria` (`Eletronicos`, `Moda`, `Casa` ou `Livros`):

- `receita_total` — soma da receita dos pedidos concluídos
- `total_pedidos` — quantidade de pedidos concluídos
- `ticket_medio` — receita média por pedido concluído
- `clientes_unicos` — clientes distintos com pedidos concluídos
- `taxa_cancelamento` — percentual de pedidos cancelados sobre o total
- `receita_por_mes` — receita mensal dos pedidos concluídos
- **`receita_media_por_cliente`** *(melhoria adicionada)* — receita total dividida pelos clientes únicos concluídos

## Melhoria escolhida

Foi implementada a métrica **`receita_media_por_cliente`** em `metricas.py`, exibida como card no painel (**R$ 863,20** no conjunto geral, distinta do ticket médio de **R$ 575,47**) e registrada como ferramenta no agente em `agente.py`. No teste pelo chat (*"Qual a receita média por cliente?"*), a IA chamou a função e retornou o mesmo valor exato do painel (**R$ 863,20**).

## Como instalar, configurar e rodar

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Crie uma conta gratuita em [openrouter.ai](https://openrouter.ai) e gere uma API key.
3. Copie `.env.example` para `.env` e preencha sua chave real:
   ```env
   OPENROUTER_API_KEY=sua_chave_aqui
   OPENROUTER_MODEL=openrouter/free
   ```
4. Execute a limpeza dos dados (opcional, para regenerar a base limpa):
   ```bash
   python limpeza.py
   ```
5. Inicie a aplicação com Streamlit:
   ```bash
   streamlit run app.py
   ```
   *(No Windows, se `streamlit` não for reconhecido, use `python -m streamlit run app.py`.)*

## Observações

- O modelo gratuito `openrouter/free` pode oscilar em velocidade ou limite de uso; caso falhe, basta tentar novamente.
- O arquivo `.env` está listado no `.gitignore` e **não** foi versionado.
