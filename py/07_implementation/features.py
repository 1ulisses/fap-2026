"""Definição das features e engenharia compartilhada entre treino e inferência.

Este módulo é importado por `train.py`. Manter `add_features` aqui (em vez de
`__main__`) permite que o pipeline salvo em `model.joblib` seja recarregado em
outro processo sem erros de pickle.
"""

from __future__ import annotations

import pandas as pd

TARGET = "acidente_fatal"

# Colunas usadas como features. Deliberadamente fora da lista:
#   mortos, feridos, feridos_leves, feridos_graves, ilesos, ignorados, pessoas
#       -> descrevem o desfecho das vítimas (vazamento do alvo).
#   classificacao_acidente -> rótulo derivado de mortos/feridos.
#   id, data_inversa, horario -> identificadores/brutos; usamos apenas mês e hora.
#   regional, delegacia, uop -> administrativas, alta cardinalidade e sem poder preditivo.
#   latitude, longitude -> geolocalização bruta, redundante com município/uf.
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

# Colunas de entrada do pipeline (as demais features numéricas são derivadas).
RAW_FEATURES = CATEGORICAL_FEATURES + [
    "br",
    "km",
    "veiculos",
    "data_inversa",
    "horario",
]


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extrai mês/hora/minuto e converte km para número (vírgula decimal)."""
    df = df.copy()

    data = pd.to_datetime(df["data_inversa"], format="%d/%m/%Y", errors="coerce")
    horario = pd.to_datetime(df["horario"], format="%H:%M:%S", errors="coerce")
    df["mes"] = data.dt.month
    df["hora"] = horario.dt.hour
    df["minuto"] = horario.dt.minute

    df["km"] = pd.to_numeric(
        df["km"].astype(str).str.replace(",", ".", regex=False), errors="coerce"
    )

    return df
