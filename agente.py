import json
import os
import requests
from dotenv import load_dotenv
from metricas import (
    receita_total,
    total_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento,
    receita_por_mes,
    receita_media_por_cliente,
)

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

PARAM_CATEGORIA = {
    "type": "object",
    "properties": {
        "categoria": {
            "type": "string",
            "description": "Opcional. Categoria para filtrar (Eletronicos, Moda, Casa ou Livros).",
        }
    },
    "required": [],
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "receita_total",
            "description": "Calcula a receita total (em R$) apenas dos pedidos concluidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_pedidos",
            "description": "Conta o total de pedidos concluidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_medio",
            "description": "Calcula o ticket medio (receita media por pedido concluido, em R$).",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "clientes_unicos",
            "description": "Conta quantos clientes unicos fizeram pedidos concluidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Calcula a taxa de cancelamento (%) considerando todos os pedidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_por_mes",
            "description": "Retorna a receita total (em R$) agrupada mes a mes dos pedidos concluidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_media_por_cliente",
            "description": "Calcula a receita media por cliente unico (em R$) nos pedidos concluidos.",
            "parameters": PARAM_CATEGORIA,
        },
    },
]

SYSTEM_PROMPT = (
    "Voce e o Data Pilot, um assistente de analise de vendas em portugues do Brasil. "
    "Voce NUNCA deve inventar ou calcular numeros por conta propria: sempre chame uma "
    "ferramenta disponivel para obter os dados reais e depois explique o resultado de "
    "forma clara, curta e objetiva."
)


def aplicar_categoria(df, categoria):
    if not categoria or categoria.strip().lower() == "todas":
        return df
    return df[df["categoria"].str.lower() == categoria.strip().lower()]


def executar_ferramenta(nome, argumentos, df):
    df_alvo = aplicar_categoria(df, argumentos.get("categoria"))
    mapa = {
        "receita_total": lambda d: {"receita_total": receita_total(d)},
        "total_pedidos": lambda d: {"total_pedidos": total_pedidos(d)},
        "ticket_medio": lambda d: {"ticket_medio": ticket_medio(d)},
        "clientes_unicos": lambda d: {"clientes_unicos": clientes_unicos(d)},
        "taxa_cancelamento": lambda d: {"taxa_cancelamento_pct": taxa_cancelamento(d)},
        "receita_por_mes": lambda d: {"receita_por_mes": receita_por_mes(d).to_dict(orient="records")},
        "receita_media_por_cliente": lambda d: {"receita_media_por_cliente": receita_media_por_cliente(d)},
    }
    if nome not in mapa:
        return {"erro": f"Ferramenta desconhecida: {nome}"}
    return mapa[nome](df_alvo)


def responder_pergunta(pergunta, df):
    api_key = os.getenv("OPENROUTER_API_KEY")
    modelo = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not api_key or api_key == "cole_sua_chave_aqui":
        return "Configure sua OPENROUTER_API_KEY no arquivo .env primeiro.", []

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": pergunta},
    ]

    try:
        resp = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json={"model": modelo, "messages": messages, "tools": TOOLS, "tool_choice": "auto"},
            timeout=60,
        )
        resp.raise_for_status()
        msg = resp.json()["choices"][0]["message"]
    except Exception as e:
        return f"Erro ao consultar o OpenRouter (modelos gratuitos oscilam as vezes, tente de novo): {e}", []

    tool_calls = msg.get("tool_calls") or []
    ferramentas_usadas = []

    if not tool_calls:
        return msg.get("content") or "Nao consegui gerar uma resposta agora. Tente novamente.", []

    messages.append(msg)

    for tc in tool_calls:
        nome = tc["function"]["name"]
        try:
            argumentos = json.loads(tc["function"].get("arguments") or "{}")
        except json.JSONDecodeError:
            argumentos = {}

        resultado = executar_ferramenta(nome, argumentos, df)
        ferramentas_usadas.append({"ferramenta": nome, "argumentos": argumentos, "resultado": resultado})

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": json.dumps(resultado, ensure_ascii=False),
            }
        )

    try:
        resp2 = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json={"model": modelo, "messages": messages},
            timeout=60,
        )
        resp2.raise_for_status()
        texto = resp2.json()["choices"][0]["message"].get("content")
        return texto or "Nao consegui explicar o resultado agora.", ferramentas_usadas
    except Exception as e:
        return f"Erro na segunda etapa do OpenRouter: {e}", ferramentas_usadas