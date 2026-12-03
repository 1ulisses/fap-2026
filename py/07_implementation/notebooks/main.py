# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAW_FILE = Path("../data/acidentes2025.csv")
df = pd.read_csv(RAW_FILE, sep=";", encoding="latin1", low_memory=False)

# %%
df.shape

# %%
df.info()

# %%
df.dtypes[df.dtypes == "str"]

# %%
df.dtypes[df.dtypes == "int64"]

# %%
df.isna().sum()

# %%
print(df.duplicated(keep=False).sum())

# [markdown]
# id: Identificador do acidente
# data_inversa: Data da ocorrência (dd/mm/aaaa)
# dia_semana: Dia da semana da ocorrência
# horario: Horário da ocorrência (hh:mm:ss)
# uf: Unidade da Federação
# br: Identificador da rodovia federal
# km: Quilômetro da ocorrência
# municipio: Nome do município
# causa_acidente: Causa presumível do acidente
# tipo_acidente: Tipo do acidente
# classificacao_acidente: Gravidade (Sem Vítimas, Feridas, Fatais, Ignorado)
# fase_dia: Fase do dia
# sentido_via: Sentido da via (crescente/decrescente)
# condicao_metereologica: Condição meteorológica
# tipo_pista: Tipo de pista (dupla, simples, múltipla)
# tracado_via: Traçado da via
# uso_solo: Urbano (Sim) / Rural (Não)
# ilesos: Binário – envolvido ileso
# feridos_leves: Binário – envolvido ferido leve
# feridos_graves: Binário – envolvido ferido grave
# mortos: Binário – envolvido morto
# latitude: Latitude geodésica decimal
# longitude: Longitude geodésica decimal
# regional: Superintendência regional da PRF
# delegacia: Delegacia da PRF
# uop: Unidade operacional da PRF

# %%
df["acidente_fatal"] = np.where(df["mortos"] >= 1, 1, 0)

# %%
data = pd.to_datetime(df["data_inversa"], format="%d/%m/%Y", errors="coerce")
horario = pd.to_datetime(df["horario"], format="%H:%M:%S", errors="coerce")
df["mes"] = data.dt.month
df["hora"] = horario.dt.hour
df["minuto"] = horario.dt.minute

df["km"] = pd.to_numeric(
    df["km"].astype(str).str.replace(",", ".", regex=False), errors="coerce"
)

# %%
REMOVED_COLUMNS = [
    "classificacao_acidente",
    "mortos",
    "ilesos",
    "feridos_leves",
    "feridos_graves",
    "feridos",
    "id",
    "data_inversa",
    "regional",
    "delegacia",
    "uop",
    "latitude",
    "longitude",
]

df = df.drop(columns=REMOVED_COLUMNS, errors="ignore")

# %% [markdown]
# classificacao_acidente: contém "Fatais", é o rótulo.
# mortos: é o alvo.
# ilesos, feridos_leves, feridos_graves: desfecho das vítimas; feridos_graves é proxy quase perfeito.
# feridos : somam/ponderam mortos na fórmula.
# id: chave, permite memorização.
# data_inversa bruta: quase um ID; usar só o mês.

# %%
TARGET = "acidente_fatal"

# %%
CATEGORICAL_FEATURES = [
    "dia_semana",
    "uf",
    "municipio",
    "causa_acidente",
    "tipo_acidente",
    "fase_dia",
    "sentido_via",
    "condicao_metereologica",
    "tipo_pista",
    "tracado_via",
    "uso_solo",
]

NUMERIC_FEATURES = ["br", "km", "veiculos", "hora", "minuto", "mes"]

RAW_FEATURES = CATEGORICAL_FEATURES + [
    "br",
    "km",
    "veiculos",
    "data_inversa",
    "horario",
]

# %% [markdown]
# TARGET = "acidente_fatal": fixa o nome do alvo em uma constante. O modelo prevê morte (1) ou não (0), sem repetir a string pelo código.
# CATEGORICAL_FEATURES: mantém só o contexto do acidente (dia, UF, município, causa, tipo, fase do dia, sentido, clima, pista, traçado e uso do solo). Fora da lista ficam as colunas de desfecho (`classificacao_acidente`, `mortos`, `feridos*`, `ilesos`, `ignorados`, `pessoas`) para evitar vazamento do alvo, além de `id`, colunas administrativas e coordenadas brutas.
# NUMERIC_FEATURES: usa `br`, `km` e `veiculos` como numéricas e `hora`, `minuto` e `mes` como derivadas de data/hora. `km` foi convertido de vírgula para ponto.
# RAW_FEATURES: define a entrada do pipeline antes da engenharia — as categóricas + `br`, `km`, `veiculos`, `data_inversa` e `horario`. As duas últimas só servem para gerar `mes`, `hora` e `minuto` e não entram no modelo.
