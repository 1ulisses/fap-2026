# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

# %% [markdown]
# ### Etapa 1
#
# O problema é identificar quais características dos acidentes registrados pela PRF em
# 2025 estão associadas à ocorrência de vítimas fatais. A base tem 72.529 ocorrências e
# 31 colunas; o alvo será construído a partir de `mortos`.
#
# As variáveis mais relevantes para a análise são `tipo_acidente`, `causa_acidente`,
# `fase_dia`, `uso_solo`, `tipo_pista`, `tracado_via`, `sentido_via`, `condicao_metereologica`,
# `uf`, `br`, `km` e `veiculos`: elas descrevem o contexto do acidente, a via e os veículos
# sem usar diretamente o desfecho (mortos/feridos), evitando vazamento do alvo.

# %%
RAW_FILE = Path("../data/acidentes2025.csv")
df = pd.read_csv(RAW_FILE, sep=";", encoding="latin1", low_memory=False)

# %%
df.head()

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

# %% [markdown]
# ### Etapa 2

# %%
df["acidente_fatal"] = np.where(df["mortos"] >= 1, 1, 0)

# %%
distribuicao = df["acidente_fatal"].value_counts().sort_index()
print(
    distribuicao.rename("registros")
    .to_frame()
    .assign(percentual=(distribuicao / len(df) * 100).round(2))
)

distribuicao.plot.bar(color=["tab:blue", "tab:red"])
plt.title("Distribuição da variável acidente_fatal")
plt.xlabel("Acidente fatal (0 = não, 1 = sim)")
plt.ylabel("Registros")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

# %% [markdown]
# Existe desbalanceamento: cerca de 92,8% dos registros não são fatais e apenas 7,2% são
# fatais. Consequências: a acurácia isolada seria enganosa (um modelo que sempre prevê
# "não fatal" já acertaria ~92,8%); por isso usamos divisão estratificada,
# `class_weight="balanced"`, F1 e recall, e damos atenção especial aos falsos negativos.

# %% [markdown]
# ### Etapa 3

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
    "pessoas",
    "ignorados",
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
# regional, delegacia e uop: apenas replicam a jurisdição já codificada em uf/br/km/municipio
# latitude/longitude: com precisão total funcionam como identificador único do acidente.
# pessoas e ignorados: também descrevem o desfecho das vítimas e vazam o alvo; municipio: alta cardinalidade e risco de overfitting — por isso foram removidos.
#
# Mantidas como preditoras: `dia_semana`, `uf`, `causa_acidente`, `tipo_acidente`, `fase_dia`,
# `sentido_via`, `condicao_metereologica`, `tipo_pista`, `tracado_via`, `uso_solo`, `br`,
# `km`, `veiculos` e `mes`. Todas descrevem contexto, via ou veículo sem usar o desfecho;
# `municipio` foi removido por alta cardinalidade, e as colunas de vítimas e administrativas
# ficaram fora para evitar vazamento e memorização.

# %% [markdown]
# ### Etapa 4

# %%
TARGET = "acidente_fatal"

# %%
CATEGORICAL_FEATURES = [
    "dia_semana",
    "uf",
    "causa_acidente",
    "tipo_acidente",
    "fase_dia",
    "sentido_via",
    "condicao_metereologica",
    "tipo_pista",
    "tracado_via",
    "uso_solo",
    "br",
]

NUMERIC_FEATURES = ["km", "veiculos", "mes"]

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES

# %%
X = df[FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# %%
numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, NUMERIC_FEATURES),
        ("cat", categorical_transformer, CATEGORICAL_FEATURES),
    ],
    remainder="drop",
)

X_train_prepared = preprocessor.fit_transform(X_train)
X_test_prepared = preprocessor.transform(X_test)

# %% [markdown]
# TARGET = "acidente_fatal": fixa o nome do alvo em uma constante. O modelo prevê morte (1) ou não (0), sem repetir a string pelo código.
# CATEGORICAL_FEATURES: mantém o contexto do acidente (dia, UF, causa, tipo, fase do dia, sentido, clima, pista, traçado, uso do solo e br). `municipio` foi removido por alta cardinalidade e risco de overfitting; colunas de desfecho e administrativas ficam fora para evitar vazamento do alvo.
# NUMERIC_FEATURES: usa `km`, `veiculos` e `mes` como numéricas; `km` foi convertido de vírgula para ponto e `mes` deriva de `data_inversa`.
# FEATURES: entrada final do modelo — categóricas + numéricas; `data_inversa` e `horario` brutos não entram.
# X/y e train_test_split: separam treino e teste de forma estratificada para preservar a proporção de acidentes fatais.
# preprocessor: imputa valores, codifica categóricas com one-hot e padroniza numéricas; o ajuste ocorre apenas no treino.
# Valores ausentes: as features selecionadas não apresentam nulos relevantes; ainda assim, a imputação (mediana para numéricas e moda para categóricas) permanece por robustez. `km` foi convertido de texto com vírgula para número, e `mes` foi derivado de `data_inversa`.

# %% [markdown]
# ### Etapa 5

# %%
model = Pipeline(
    [
        ("preprocessor", preprocessor),
        (
            "tree",
            DecisionTreeClassifier(
                max_depth=3,
                min_samples_leaf=50,
                min_samples_split=100,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ]
)

param_grid = {
    "tree__max_depth": [3, 4],
    "tree__min_samples_leaf": [20, 50, 100],
    "tree__min_samples_split": [50, 100, 200],
}

grid = GridSearchCV(model, param_grid, cv=5, scoring="f1", n_jobs=-1)
grid.fit(X_train, y_train)
best_model = grid.best_estimator_

# %% [markdown]
# Divisão 80/20 estratificada (random_state=42): preserva a proporção de ~7,2% de acidentes fatais no treino e no teste.
# Pré-processamento dentro do Pipeline: imputação, one-hot e padronização são ajustadas apenas no treino e reajustadas em cada fold da validação cruzada, evitando vazamento.
# max_depth=3 como ponto de partida: produz uma árvore pequena e interpretável para a Etapa 6; a busca também testa max_depth=4.
# min_samples_leaf=50 e min_samples_split=100: evitam folhas com poucos casos e regras instáveis, reduzindo overfitting.
# class_weight="balanced": como só ~7,2% dos registros são fatais, o peso compensa o desbalanceamento e prioriza o recall da classe fatal. O custo esperado é mais falsos positivos e menor precisão.
# GridSearchCV com 5 folds e scoring="f1": a acurácia seria enganosa com classes desbalanceadas; F1 equilibra precisão e recall. A busca ocorre apenas no treino.
# Resultado da busca: max_depth=4, min_samples_leaf=50, min_samples_split=50, com F1 médio de validação ≈0,279 e 16 folhas. A árvore continua pequena e interpretável.

# %% [markdown]
# ### Etapa 7

# %%
y_pred = best_model.predict(X_test)
y_proba = best_model.predict_proba(X_test)[:, 1]
cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
tn, fp, fn, tp = cm.ravel()

print(f"TN={tn} FP={fp} FN={fn} TP={tp}")
print(f"Acurácia: {accuracy_score(y_test, y_pred):.3f}")
print(f"Precisão: {precision_score(y_test, y_pred, zero_division=0):.3f}")
print(f"Recall: {recall_score(y_test, y_pred, zero_division=0):.3f}")
print(f"F1: {f1_score(y_test, y_pred, zero_division=0):.3f}")
print(f"PR-AUC: {average_precision_score(y_test, y_proba):.3f}")

print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Não fatal", "Fatal"],
        zero_division=0,
    )
)
ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Não fatal", "Fatal"],
).plot(cmap="Blues")
plt.title("Matriz de confusão")
plt.tight_layout()
plt.show()

# %% [markdown]
# Na matriz de confusão: TN=10.486 (não fatais corretamente classificados), FP=2.978
# (alertas fatais falsos), FN=386 (fatais não detectados) e TP=656 (fatais detectados).
#
# A precisão é enganosa porque uma linha de base “sempre não fatal” já atingiria cerca
# de 92,8%; aqui, a precisão cai porque class_weight="balanced" prioriza os casos fatais.
# Uma taxa de recall de 63% significa que o modelo detecta cerca de dois terços dos
# acidentes fatais, mas deixa de detectar 386. Uma precisão de 18% significa que a
# maioria dos alertas fatais são falsos positivos, o que é a compensação esperada.
# O F1 de 0,281 é a média harmônica entre precisão e recall: resume o equilíbrio entre
# detectar fatais e evitar alarmes falsos; ele é baixo porque a classe fatal é rara e o
# modelo foi ajustado para não ignorá-la.
#
# Os falsos negativos costumam ser o erro mais oneroso nas avaliações de
# segurança viária, enquanto um número elevado de falsos positivos ainda pode sobrecarregar
# os recursos operacionais.

# %% [markdown]
# ### Etapa 6 e 8

# %%
tree = best_model.named_steps["tree"]
pre = best_model.named_steps["preprocessor"]
feature_names = pre.get_feature_names_out()

plt.figure(figsize=(24, 12))
plot_tree(
    tree,
    feature_names=list(feature_names),
    class_names=["Não fatal", "Fatal"],
    filled=True,
    rounded=True,
    impurity=False,
    fontsize=8,
)
plt.title("Árvore de decisão treinada (max_depth=4)")
plt.tight_layout()
plt.show()

print(export_text(tree, feature_names=list(feature_names), decimals=2))

# %% [markdown]
# **Interpretação dos principais nós (Etapa 6)**
#
# A primeira divisão separa `tipo_acidente = Colisão frontal` do restante. No ramo
# "não frontal", o segundo corte é `Atropelamento de Pedestre`; no ramo "frontal", o
# segundo corte é `uso_solo` (rural/urbano). Essas duas variáveis aparecem no topo porque
# concentram a maior heterogeneidade de letalidade.
#
# Padrões relevantes: colisão frontal rural em pista simples, especialmente por
# "transitar na contramão", forma o grupo mais letal; atropelamento fora do pleno dia,
# sobretudo em área rural, também tem alta letalidade; já os acidentes não frontais e não
# atropelamento com até 2,5 veículos concentram a maior massa de casos não fatais.
#
# Complexidade: a árvore final tem profundidade 4 e 16 folhas, o que continua interpretável.
# Ainda assim, algumas folhas têm n < 200 (53, 87, 101, 160 e 190 casos) e taxas menos
# estáveis; `min_samples_leaf=50` limita esse risco, mas não o elimina. A árvore é útil para
# triagem e leitura de interações, não para decisões automatizadas sem validação externa.

# %% [markdown]
# | classe | regra                                                                                                                                  | n     | fatais | taxa_fatal_% |
# | ------ | -------------------------------------------------------------------------------------------------------------------------------------- | ----- | ------ | ------------ |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente == "Transitar na contramão" E tipo_pista == "Simples"          | 805   | 392    | 48.695652    |
# | 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo == "Não"        | 723   | 332    | 45.919779    |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos > 2.50 E km > 60.00                                                  | 190   | 63     | 33.157895    |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente != "Transitar na contramão" E tipo_pista == "Simples"          | 1698  | 525    | 30.918728    |
# | 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo != "Não"        | 886   | 250    | 28.216704    |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente == "Transitar na contramão" E tipo_pista != "Simples"          | 87    | 24     | 27.586207    |
# | 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia == "Pleno dia" E uso_solo == "Não"        | 290   | 74     | 25.517241    |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos <= 2.50 E km > 42.40                                                 | 681   | 95     | 13.950073    |
# | 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia == "Pleno dia" E uso_solo != "Não"        | 564   | 70     | 12.411348    |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente != "Transitar na contramão" E tipo_pista != "Simples"          | 101   | 10     | 9.900990     |
# | 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos > 2.50 E km <= 60.00                                                 | 53    | 5      | 9.433962     |
# | 1      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos > 2.50 E tipo_acidente != "Engavetamento" | 8538  | 789    | 9.241040     |
# | 0      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos <= 2.50 E km <= 42.40                                                | 160   | 8      | 5.000000     |
# | 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos <= 2.50 E fase_dia != "Pleno dia"         | 18415 | 919    | 4.990497     |
# | 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos <= 2.50 E fase_dia == "Pleno dia"         | 23869 | 594    | 2.488584     |
# | 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos > 2.50 E tipo_acidente == "Engavetamento" | 963   | 18     | 1.869159     |
#
# **Cinco regras em formato SE–ENTÃO (condições redundantes omitidas):**
#
# 1. SE `tipo_acidente = Colisão frontal` E `uso_solo != Sim` E `causa_acidente = Transitar na contramão` E `tipo_pista = Simples` ENTÃO o acidente é fatal.
# 2. SE `tipo_acidente = Atropelamento de Pedestre` E `fase_dia != Pleno dia` E `uso_solo = Não` ENTÃO o acidente é fatal.
# 3. SE `tipo_acidente = Colisão frontal` E `uso_solo = Sim` E `veiculos > 2,5` E `km > 60` ENTÃO o acidente é fatal.
# 4. SE `tipo_acidente = Colisão frontal` E `uso_solo != Sim` E `causa_acidente != Transitar na contramão` E `tipo_pista = Simples` ENTÃO o acidente é fatal.
# 5. SE `tipo_acidente = Atropelamento de Pedestre` E `fase_dia != Pleno dia` E `uso_solo = Sim` ENTÃO o acidente é fatal.
#
# A regra mais forte combina colisão frontal, área rural, pista simples e causa "transitar
# na contramão": 48,7% dos casos foram fatais. Isso sugere que a ausência de separação
# física entre fluxos opostos, somada à invasão da pista contrária em vias de alta
# velocidade, gera o cenário de maior energia cinética e letalidade.
#
# A segunda regra combina atropelamento de pedestre, área rural e ocorrência fora do
# período diurno: 45,9% de letalidade. Isso indica que a alta velocidade das rodovias
# somada à baixa visibilidade noturna elimina a chance de reação do motorista e a
# sobrevivência do pedestre.
#
# A terceira regra envolve colisão frontal, área urbana, três ou mais veículos e
# ocorrência acima do km 60: 33,2% de letalidade. O km aqui atua como localizador de
# trechos específicos da rodovia dentro de perímetro urbano — provavelmente segmentos
# periféricos onde a BR atravessa o município sem urbanização plena. A leitura correta é
# que o modelo isolou um conjunto de trechos com características locais não medidas no
# dataset (geometria, iluminação, sinalização, volume), e não que a quilometragem em si
# eleve o risco.
#
# A quarta regra mostra colisão frontal em pista simples rural, mesmo sem ser por contramão:
# 30,9% de letalidade. Isso confirma que a simples ausência de barreiras físicas ou
# canteiro central em rodovias de mão dupla já é um fator de risco estrutural severo,
# independentemente da falha humana específica.
#
# A quinta regra aponta atropelamento de pedestre em área urbana fora do período diurno: 28,2%
# de letalidade. O dado evidencia que a falta de iluminação pública e a velocidade em
# vias arteriais tornam o pedestre urbano noturno altamente vulnerável, contrariando a
# suposta segurança do ambiente urbano.

# %% [markdown]
# ### Etapa 9


# %%
def rule_metrics(name, mask):
    n = int(mask.sum())
    fatal = int(y_test[mask].sum())
    coverage = n / len(y_test)
    confidence = fatal / n if n else 0
    lift = confidence / y_test.mean() if n else 0
    return {
        "regra": name,
        "n": n,
        "fatais": fatal,
        "cobertura_%": round(100 * coverage, 2),
        "confianca_%": round(100 * confidence, 2),
        "lift": round(lift, 2),
    }


m1 = (
    X_test["tipo_acidente"].str.contains("frontal", case=False, na=False)
    & (X_test["uso_solo"] != "Sim")
    & X_test["causa_acidente"].str.contains("contram", case=False, na=False)
    & (X_test["tipo_pista"] == "Simples")
)

m2 = (
    X_test["tipo_acidente"].str.contains("frontal", case=False, na=False)
    & (X_test["uso_solo"] != "Sim")
    & ~X_test["causa_acidente"].str.contains("contram", case=False, na=False)
    & (X_test["tipo_pista"] == "Simples")
)

m3 = (
    (X_test["tipo_acidente"] == "Atropelamento de Pedestre")
    & (X_test["fase_dia"] != "Pleno dia")
    & (X_test["uso_solo"] != "Sim")
)

m4 = (
    (X_test["tipo_acidente"] == "Atropelamento de Pedestre")
    & (X_test["fase_dia"] != "Pleno dia")
    & (X_test["uso_solo"] == "Sim")
)

m5 = (
    X_test["tipo_acidente"].str.contains("frontal", case=False, na=False)
    & (X_test["uso_solo"] == "Sim")
    & (X_test["veiculos"] > 2.5)
    & (X_test["km"] > 60)
)

step9 = pd.DataFrame(
    [
        rule_metrics("Frontal rural simples + contramão", m1),
        rule_metrics("Frontal rural simples + outras causas", m2),
        rule_metrics("Atropelamento fora do pleno dia + rural", m3),
        rule_metrics("Atropelamento fora do pleno dia + urbano", m4),
        rule_metrics("Frontal urbano + mais de 2,5 veículos + km>60", m5),
    ]
)

print(step9.to_string(index=False))

# %% [markdown]
# A avaliação abaixo usa o conjunto de teste (14.506 registros), cuja taxa global de
# acidentes fatais é de 7,18%. A Cobertura é a proporção de registros do teste que
# satisfazem a regra; a Confiança é a proporção de acidentes fatais dentro da regra; e o
# Lift é a Confiança dividida pela taxa global.
#
# | Regra | Registros | Fatais | Cobertura | Confiança | Lift |
# |---|---:|---:|---:|---:|---:|
# | Colisão frontal + rural + pista simples + transitar na contramão | 206 | 99 | 1,42% | 48,06% | 6,69 |
# | Atropelamento + fora do pleno dia + rural | 162 | 77 | 1,12% | 47,53% | 6,62 |
# | Colisão frontal + rural + pista simples + outras causas | 424 | 121 | 2,92% | 28,54% | 3,97 |
# | Atropelamento + fora do pleno dia + urbano | 247 | 71 | 1,70% | 28,74% | 4,00 |
# | Colisão frontal + urbano + mais de 2,5 veículos + km>60 | 54 | 15 | 0,37% | 27,78% | 3,87 |
#
# As duas primeiras regras têm o maior Lift (6,69 e 6,62): nesses grupos, a proporção de
# acidentes fatais é quase sete vezes a taxa global. Porém, cobrem apenas 1,12% a 1,42%
# do teste. As regras de colisão frontal rural em pista simples e de atropelamento rural
# fora do pleno dia são as mais específicas para ações prioritárias.
#
# As regras de colisão frontal e atropelamento com Lift próximo de 4,0 equilibram
# confiança e cobertura: alcançam entre 1,70% e 2,92% do teste e capturam 71 a 121
# acidentes fatais. São as mais úteis para priorização intermediária.
#
# A quinta regra (colisão frontal urbana com mais de 2,5 veículos e km>60) tem Lift 3,87,
# mas cobre apenas 0,37% do teste (54 casos, 15 fatais). Ela ilustra por que a relevância
# não deve ser decidida apenas pelo Lift: o grupo é pequeno e a estimativa é menos estável.
# A regra de colisão frontal rural em pista simples sem contramão tem Lift ligeiramente
# maior (3,97), cobertura quase oito vezes superior (2,92%) e captura 121 acidentes fatais;
# para priorização, ela é mais robusta.
#
# Em conjunto, as cinco regras selecionadas cobrem 7,53% do teste e 36,8% dos acidentes
# fatais. A combinação de alto Lift nas regras específicas com cobertura maior nas regras
# intermediárias mostra que a escolha depende do objetivo: ações focadas usam alto Lift;
# triagem ampla usa maior cobertura.

# %% [markdown]
# ### Etapa 10
#
# Base: 58.023 registros de treino, 7,18% fatais.
#
# Convergências
# - EDA: mediana de mortos = 0, maioria não fatal. Árvore: maiores folhas com 2,5% a 9,2%. Justifica class_weight e F1.
# - tipo_acidente é central nas duas análises.
# - Cauda longa das contagens (até 76 pessoas) aparece como corte em veiculos > 2.5.
#
# Divergências
# - Volume ≠ risco: colisão traseira é a mais frequente (14.360) mas fica em 4,48%, abaixo da base. Tarde lidera volume; "pleno dia" tem a menor letalidade (2,49%).
# - uf e dia_semana lideram os rankings da EDA e não foram selecionadas em nenhum corte.
# - Hipótese do engavetamento refutada: é a folha menos letal (1,87%), 4,9x abaixo dos demais multi-veículo. Muitos feridos, poucos mortos.
# - fase_dia da EDA é faixa de relógio; a da árvore é luminosidade. Variáveis diferentes.
#
# Só o modelo viu
# - Frontal + rural + contramão + pista simples: 48,7% (6,8x a base).
# - Pista simples sem contramão: 30,9% vs 9,9%. Infraestrutura pesa mesmo sem falha humana.
# - Urbano só protege com luz: penalidade rural cai de 2,06x (dia) para 1,63x (noite).
# - veiculos inverte de sinal conforme o tipo de acidente.
#
# Ganho da modelagem
# A EDA diz onde os acidentes acontecem; a árvore diz quais matam. As 5 regras selecionadas cobrem 7,4% do treino e 37,5% dos óbitos do treino. Nenhuma folha passa de 48,7% — sem leakage residual.
#
# Limite: 36,9% dos óbitos caem em folhas classificadas como 0. Profundidade 4 descreve extremos, mas ainda não captura toda a massa.

# %% [markdown]
# ### Etapa 11
#
# Ausência de variáveis relevantes. Faltam dados críticos: velocidade no momento do impacto,
# uso de cinto/capacete/airbag, idade e experiência do condutor, volume de tráfego,
# geometria da via (curvas, declives), sinalização e qualidade do pavimento. Sem exposição
# (VKT), não dá para calcular risco real — apenas contagens brutas.
#
# Qualidade dos registros. A PRF coleta dados via formulário preenchido por agentes no
# local. Isso introduz inconsistências: causa_acidente é "presumível", não investigada;
# fase_dia usa classificação própria da PRF (luminosidade), não horário; km só é
# comparável dentro da mesma BR; variáveis de vítima são por pessoa, exigindo agregação
# prévia que pode gerar duplicidade se feita errado. Os nulos são poucos (máx 38 em 72.529),
# mas o viés de preenchimento não é quantificável.
#
# Vieses de preenchimento. Agentes tendem a atribuir causas visíveis ("transitar na
# contramão") e negligenciar fatores sistêmicos (fadiga, manutenção do veículo). Áreas
# rurais podem ter registro menos detalhado. Mortos são contabilizados imediatamente;
# feridos que morrem dias depois podem ou não atualizar o registro. O viés de confirmacão
# pode inflar categorias "óbvias" em detrimento de causas complexas.
#
# Observações reduzidas. Folhas com n < 200 (53, 87, 101, 160, 190) são estatisticamente
# frágeis. A regra "frontal + urbana + >2 veículos + km>60" tem só 190 casos e 63 mortos —
# um único engavetamento grave poderia distorcer a taxa. Categorias raras (pista múltipla,
# causas específicas) nem aparecem na
# árvore.
#
# Limitações da Árvore de Decisão. Captura interações de baixa ordem (até depth=4,
# interações de até 4 variáveis) mas perde relações complexas. É instável: pequenas mudanças
# nos dados geram cortes diferentes (por isso o grid busca estabilidade, não otimalidade).
# Não quantifica incerteza: uma taxa de 48,7% em 805 casos tem intervalo de confiança que
# pode ir de 45% a 52%, mas o modelo trata como ponto fixo.
#
# Correlação não é causalidade. A árvore encontra padrões estatísticos: acidentes com
# certas combinações de características *apresentaram* maior proporção de óbitos nesta
# base específica. Isso não prova que pista simples *causa* mortes, nem que contramão
# provoca acidentes fatais. Podem ser proxies de fatores não medidos (velocidade média da
# rodovia, tipo de veículo predominante) ou confundidores (rodovias com pista simples são as mais antigas, com pior manutenção).
#
# Interpretação correta. Os resultados descrevem associações observadas nos dados
# analisados, úteis para priorizar fiscalização e estudos epidemiológicos. Não são
# recomendações de engenharia de tráfego sem validação externa. Para inferir causalidade,
# seria necessário: (1) dados longitudinais antes/depois de intervenções, (2) variáveis
# instrumentais, ou (3) modelos causais com controle de confundidores — nenhum dos quais foi feito aqui.

# %% [markdown]
# ### Etapa 12
#
# Nos 58.023 registros de treino (7,18% fatais), a letalidade não acompanha o volume:
# colisão traseira, tarde e fins de semana lideram contagens, mas não aparecem entre os
# grupos de risco. Os padrões se concentram no tipo de acidente e no contexto da via. A
# regra mais forte — colisão frontal, rural, pista simples, contramão — tem cobertura
# 1,39%, confiança 48,70% e lift 6,78. O atropelamento rural fora de pleno dia alcança
# lift 6,39 (confiança 45,92%), e a colisão frontal em pista simples rural sem contramão,
# lift 4,30 (confiança 30,92%), com o maior recall individual: 12,6% dos óbitos. As cinco
# regras selecionadas cobrem 7,41% do treino e concentram 37,5% das mortes. No outro extremo,
# o engavetamento tem lift 0,26: alta frequência, baixa letalidade. A árvore converteu
# contagens em taxas condicionais e revelou interações que as tabelas marginais não
# mostravam. São associações estatísticas, não causas: faltam dados de exposição e
# velocidade, e 36,9% dos óbitos seguem em folhas não fatais.
