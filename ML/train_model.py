"""Train a learning-to-rank model that uses user and spot embeddings."""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import ndcg_score
from sklearn.model_selection import GroupShuffleSplit

try:
    from xgboost import XGBRanker

    HAS_XGBOOST = True
except ImportError:  # pragma: no cover - optional dependency
    HAS_XGBOOST = False

DATA_DIR = Path("data")
RANKING_SAMPLES_PATH = DATA_DIR / "ranking_samples.parquet"
SPOT_FEATURES_PATH = DATA_DIR / "features.parquet"
USER_VECTORS_PATH = DATA_DIR / "user_vectors.parquet"
MODEL_PATH = DATA_DIR / "ranking_model.pkl"
FEATURE_METADATA_PATH = DATA_DIR / "ranking_feature_info.json"

LABEL_COLUMN = "relevance"
USER_ID_COLUMN = "user_id"
SPOT_ID_COLUMN = "spot_id"


def main() -> None:
    """Load datasets, train a ranking model, and persist it with metadata."""

    _ensure_exists(RANKING_SAMPLES_PATH)
    _ensure_exists(SPOT_FEATURES_PATH)
    _ensure_exists(USER_VECTORS_PATH)

    samples = pd.read_parquet(RANKING_SAMPLES_PATH)
    spot_features = pd.read_parquet(SPOT_FEATURES_PATH)
    user_vectors = pd.read_parquet(USER_VECTORS_PATH)

    required_cols = {USER_ID_COLUMN, SPOT_ID_COLUMN, LABEL_COLUMN}
    missing = required_cols - set(samples.columns)
    if missing:
        raise ValueError(f"ranking_samples missing columns: {sorted(missing)}")

    joined = (
        samples.merge(spot_features[[SPOT_ID_COLUMN, "spot_vector"]], on=SPOT_ID_COLUMN, how="inner")
        .merge(user_vectors[[USER_ID_COLUMN, "user_vector"]], on=USER_ID_COLUMN, how="inner")
    )

    if len(joined) != len(samples):
        missing_rows = len(samples) - len(joined)
        raise ValueError(f"Unable to resolve {missing_rows} samples due to missing vectors")

    joined = joined.sort_values([USER_ID_COLUMN, SPOT_ID_COLUMN]).reset_index(drop=True)

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(splitter.split(joined, groups=joined[USER_ID_COLUMN]))

    train_df = joined.iloc[train_idx].copy()
    test_df = joined.iloc[test_idx].copy()

    X_train, y_train, group_train = _build_matrix(train_df)
    X_test, y_test, group_test = _build_matrix(test_df)

    model = _train_ranker(X_train, y_train, group_train, X_test, y_test, group_test)

    y_pred = model.predict(X_test)
    ndcg = _mean_group_ndcg(test_df, y_test, y_pred, k=10)
    print(f"Validation NDCG@10: {ndcg:.3f}")

    MODEL_PATH.parent.mkdir(exist_ok=True)
    with MODEL_PATH.open("wb") as f:
        pickle.dump({"model": model, "feature_dim": X_train.shape[1]}, f)

    feature_info = {
        "user_vector_length": len(train_df.iloc[0]["user_vector"]),
        "spot_vector_length": len(train_df.iloc[0]["spot_vector"]),
        "interaction_features": ["elementwise_product", "absolute_diff"],
    }
    FEATURE_METADATA_PATH.write_text(json.dumps(feature_info, ensure_ascii=False, indent=2))


def _build_matrix(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, list[int]]:
    df = df.sort_values(USER_ID_COLUMN).reset_index(drop=True)

    user_matrix = np.vstack(df["user_vector"].apply(_to_array))
    spot_matrix = np.vstack(df["spot_vector"].apply(_to_array))

    if user_matrix.shape != spot_matrix.shape:
        raise ValueError("User and spot vectors must have identical dimensions")

    interaction = user_matrix * spot_matrix
    abs_diff = np.abs(user_matrix - spot_matrix)

    features = np.hstack([user_matrix, spot_matrix, interaction, abs_diff])
    labels = df[LABEL_COLUMN].astype(float).to_numpy()
    group_sizes = df.groupby(USER_ID_COLUMN).size().astype(int).tolist()

    return features, labels, group_sizes


def _train_ranker(
    X_train: np.ndarray,
    y_train: np.ndarray,
    group_train: list[int],
    X_test: np.ndarray,
    y_test: np.ndarray,
    group_test: list[int],
):
    if HAS_XGBOOST:
        model = XGBRanker(
            objective="rank:pairwise",
            learning_rate=0.1,
            n_estimators=300,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,
            tree_method="hist",
            random_state=42,
        )
        model.fit(
            X_train,
            y_train,
            group=group_train,
            eval_set=[(X_test, y_test)],
            eval_group=[group_test],
            verbose=False,
        )
        return model

    # Fallback to RandomForestRegressor if xgboost is unavailable.
    print("XGBoost not available. Falling back to RandomForestRegressor for ranking.")
    model = RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    return model


def _mean_group_ndcg(
    df: pd.DataFrame,
    y_true: Sequence[float],
    y_score: Sequence[float],
    *,
    k: int,
) -> float:
    y_true = np.asarray(y_true)
    y_score = np.asarray(y_score)

    start = 0
    scores: list[float] = []
    for _, group_df in df.groupby(USER_ID_COLUMN):
        size = len(group_df)
        end = start + size
        true_slice = y_true[start:end]
        score_slice = y_score[start:end]
        if size > 1:
            scores.append(float(ndcg_score([true_slice], [score_slice], k=min(k, size))))
        start = end

    if not scores:
        return 0.0
    return float(np.mean(scores))


def _to_array(value: object) -> np.ndarray:
    if isinstance(value, np.ndarray):
        return value.astype(float)
    if isinstance(value, list):
        return np.asarray(value, dtype=float)
    raise TypeError("Vector columns must contain list or numpy.ndarray values")


def _ensure_exists(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required file missing: {path}")


if __name__ == "__main__":
    main()
