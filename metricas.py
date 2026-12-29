import pandas as pd


def carregar_dados(caminho="data/sales_limpo.csv"):
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["data"])


def apenas_concluidos(df):
    return df[df["status"] == "concluido"]


def receita_total(df):
    return round(float(apenas_concluidos(df)["receita"].sum()), 2)


def total_pedidos(df):
    return int(len(apenas_concluidos(df)))


def ticket_medio(df):
    pedidos = total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return round(receita_total(df) / pedidos, 2)


def clientes_unicos(df):
    return int(apenas_concluidos(df)["cliente_id"].nunique())


def taxa_cancelamento(df):
    if len(df) == 0:
        return 0.0
    cancelados = len(df[df["status"] == "cancelado"])
    return round((cancelados / len(df)) * 100, 2)


def receita_por_mes(df):
    concluidos = apenas_concluidos(df).copy()
    concluidos["mes"] = concluidos["data"].dt.to_period("M").astype(str)
    return concluidos.groupby("mes", as_index=False)["receita"].sum()



def receita_media_por_cliente(df):
    clientes = clientes_unicos(df)
    if clientes == 0:
        return 0.0
    return round(receita_total(df)/clientes, 2)


if __name__ == "__main__":
    dados = carregar_dados()
    print("Receita total:", receita_total(dados))
    print("Pedidos concluidos:", total_pedidos(dados))
    print("Ticket medio:", ticket_medio(dados))
    print("Clientes unicos:", clientes_unicos(dados))
    print("Taxa de cancelamento (%):", taxa_cancelamento(dados))
    print("Receita media por cliente:", receita_media_por_cliente(dados))