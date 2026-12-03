"""Treino e avaliação do classificador de acidentes fatais.

O alvo é `acidente_fatal` (1 quando `mortos >= 1`). As colunas que descrevem o
desfecho das vítimas são excluídas das features para evitar vazamento de dados.

Exemplos de uso:

    python train.py                          # regressão logística
    python train.py --model rf               # random forest
    python train.py --model baseline         # referência (classe majoritária)
    python train.py --model logistic --test-size 0.3 --threshold 0.4
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from features import (
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    RAW_FEATURES,
    TARGET,
    add_features,
)


def load_data(path: Path) -> pd.DataFrame:
    """Lê o CSV da PRF e monta o alvo `acidente_fatal`."""
    df = pd.read_csv(path, sep=";", encoding="latin1", low_memory=False)

    if "mortos" not in df.columns:
        raise ValueError(f"Coluna 'mortos' não encontrada em {path}")

    df[TARGET] = (df["mortos"] >= 1).astype(int)
    return df


def build_preprocessor(min_frequency: float) -> ColumnTransformer:
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "onehot",
                OneHotEncoder(
                    handle_unknown="infrequent_if_exist",
                    min_frequency=min_frequency,
                    sparse_output=True,
                ),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric, NUMERIC_FEATURES),
            ("cat", categorical, CATEGORICAL_FEATURES),
        ]
    )


def build_model(name: str, seed: int):
    if name == "baseline":
        return DummyClassifier(strategy="prior")
    if name == "logistic":
        return LogisticRegression(
            class_weight="balanced", max_iter=2000, random_state=seed
        )
    if name == "rf":
        return RandomForestClassifier(
            n_estimators=300,
            min_samples_leaf=5,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=seed,
        )
    raise ValueError(f"Modelo desconhecido: {name}")


def evaluate(model: Pipeline, X_test, y_test, threshold: float) -> dict:
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= threshold).astype(int)

    return {
        "threshold": threshold,
        "n_test": int(len(y_test)),
        "positive_rate_test": float(y_test.mean()),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred, zero_division=0)),
        "f1": float(f1_score(y_test, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, proba)),
        "average_precision": float(average_precision_score(y_test, proba)),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
    }


def feature_importance(model: Pipeline, top_n: int = 30) -> pd.Series:
    preprocessor: ColumnTransformer = model.named_steps["preprocessor"]
    names = preprocessor.get_feature_names_out()
    estimator = model.named_steps["model"]

    if hasattr(estimator, "feature_importances_"):
        values = estimator.feature_importances_
        label = "importance"
    elif hasattr(estimator, "coef_"):
        values = np.abs(estimator.coef_[0])
        label = "abs_coef"
    else:
        return pd.Series(dtype=float, name="importance")

    series = pd.Series(values, index=names, name=label)
    return series.sort_values(ascending=False).head(top_n)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Treina um classificador de acidentes fatais da PRF."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "acidentes2025.csv",
        help="Caminho do CSV de acidentes (padrão: data/acidentes2025.csv).",
    )
    parser.add_argument(
        "--model",
        choices=["baseline", "logistic", "rf"],
        default="logistic",
        help="Modelo a treinar (padrão: logistic).",
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Fração da base separada para teste (padrão: 0.2).",
    )
    parser.add_argument(
        "--seed", type=int, default=42, help="Semente aleatória (padrão: 42)."
    )
    parser.add_argument(
        "--min-frequency",
        type=float,
        default=0.001,
        help=(
            "Categorias raras (fração das linhas) são agrupadas em 'infrequent'. "
            "Padrão: 0.001."
        ),
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.5,
        help="Limiar de probabilidade para classificar como fatal (padrão: 0.5).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Diretório de saída (padrão: outputs/<modelo>).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    output_dir = args.output or Path(__file__).resolve().parent / "outputs" / args.model
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Lendo {args.data} ...")
    df = load_data(args.data)
    X = df[RAW_FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, stratify=y, random_state=args.seed
    )

    print(f"Treino: {len(X_train):,} linhas | Teste: {len(X_test):,} linhas")
    print(f"Taxa de fatais no treino: {y_train.mean():.2%}")

    pipeline = Pipeline(
        steps=[
            ("features", FunctionTransformer(add_features, validate=False)),
            ("preprocessor", build_preprocessor(args.min_frequency)),
            ("model", build_model(args.model, args.seed)),
        ]
    )

    print(f"Treinando modelo '{args.model}' ...")
    pipeline.fit(X_train, y_train)

    metrics = evaluate(pipeline, X_test, y_test, args.threshold)
    proba = pipeline.predict_proba(X_test)[:, 1]
    pred = (proba >= args.threshold).astype(int)
    report = classification_report(
        y_test, pred, target_names=["nao_fatal", "fatal"], zero_division=0
    )

    print("\nMétricas no teste:")
    for key in [
        "accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
        "average_precision",
    ]:
        print(f"  {key:>17}: {metrics[key]:.4f}")
    print("\nMatriz de confusão [[TN, FP], [FN, TP]]:")
    print(f"  {metrics['confusion_matrix']}")
    print("\n" + report)

    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (output_dir / "classification_report.txt").write_text(report, encoding="utf-8")

    importance = feature_importance(pipeline)
    if not importance.empty:
        importance.to_csv(output_dir / "feature_importance.csv")
        print("Top 10 features:")
        print(importance.head(10).to_string())

    joblib.dump(pipeline, output_dir / "model.joblib")
    print(f"\nArtefatos salvos em: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
