import pandas as pd

# 1. Le o arquivo bruto
df = pd.read_csv("data/sales.csv")
print("Linhas antes da limpeza:", len(df))

# 2. Remove linhas duplicadas
df = df.drop_duplicates()

# 3. Converte a coluna de data para formato de data
df["data"] = pd.to_datetime(df["data"])

# 4. Padroniza o status (minusculo, sem espacos e sem acento em 'concluido')
df["status"] = (
    df["status"]
    .str.strip()
    .str.lower()
    .replace({"concluído": "concluido"})
)

# 5. Cria a coluna receita (quantidade vezes preco_unitario)
df["receita"] = df["quantidade"] * df["preco_unitario"]

# 6. Salva o arquivo limpo com ';' como separador e ',' como decimal
df.to_csv("data/sales_limpo.csv", sep=";", decimal=",", index=False)

print("Linhas depois da limpeza:", len(df))
print(df["status"].value_counts())
print("Arquivo data/sales_limpo.csv salvo!")