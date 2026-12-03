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
