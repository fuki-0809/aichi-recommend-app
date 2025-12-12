"""Evaluation utilities for recommendation quality metrics."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

DATA_DIR = Path("data")
FAVORITES_PATH = DATA_DIR / "favorites.parquet"
RECOMMENDATIONS_PATH = DATA_DIR / "recommendations.parquet"


def main() -> None:
    """Load favorites and recommendation results, then print Precision@K."""

    favorites = _load_frame(FAVORITES_PATH, required_columns={"user_id", "spot_id"})
    recommendations = _load_frame(RECOMMENDATIONS_PATH, required_columns={"user_id", "spot_id"})

    metrics, evaluated_users = compute_precision_at_k_metrics(
        favorites,
        recommendations,
        ks=(5, 10),
    )

    if evaluated_users == 0:
        print("No users with both favorites and recommendations were found.")
        return

    print(f"Users evaluated: {evaluated_users}")
    for k in sorted(metrics):
        print(f"Precision@{k}: {metrics[k]:.3f}")


def compute_precision_at_k_metrics(
    favorites: pd.DataFrame,
    recommendations: pd.DataFrame,
    *,
    ks: Iterable[int] = (5, 10),
) -> tuple[dict[int, float], int]:
    """Return macro-averaged Precision@K metrics and evaluated user count."""

    ks = [k for k in ks if k > 0]
    if not ks:
        raise ValueError("At least one positive K value is required.")

    favorites = favorites.dropna(subset=["user_id", "spot_id"]).copy()
    recommendations = recommendations.dropna(subset=["user_id", "spot_id"]).copy()

    favorites["user_id"] = favorites["user_id"].astype(int)
    favorites["spot_id"] = favorites["spot_id"].astype(int)
    recommendations["user_id"] = recommendations["user_id"].astype(int)
    recommendations["spot_id"] = recommendations["spot_id"].astype(int)

    favorites_map = favorites.groupby("user_id")["spot_id"].apply(lambda s: set(s.tolist())).to_dict()

    if "rank" in recommendations.columns:
        recommendations = recommendations.sort_values(["user_id", "rank"], ascending=[True, True])
    elif "score" in recommendations.columns:
        recommendations = recommendations.sort_values(["user_id", "score"], ascending=[True, False])
    else:
        recommendations = recommendations.sort_values(["user_id", "spot_id"], ascending=[True, True])

    recommendation_map = (
        recommendations.groupby("user_id")["spot_id"].apply(lambda s: list(s.tolist())).to_dict()
    )

    metrics_accumulator: dict[int, list[float]] = {k: [] for k in ks}
    evaluated_users = 0

    for user_id, recs in recommendation_map.items():
        relevant = favorites_map.get(user_id)
        if not relevant:
            continue

        evaluated_users += 1
        for k in ks:
            metrics_accumulator[k].append(_precision_at_k(recs, relevant, k))

    metrics = {
        k: (sum(values) / len(values) if values else 0.0)
        for k, values in metrics_accumulator.items()
    }

    return metrics, evaluated_users


def _precision_at_k(recommendations: list[int], relevant: set[int], k: int) -> float:
    if k <= 0:
        return 0.0
    top_k = recommendations[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for spot_id in top_k if spot_id in relevant)
    return hits / k


def _load_frame(path: Path, *, required_columns: set[str]) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing required dataset: {path}")

    if path.suffix == ".csv":
        frame = pd.read_csv(path)
    else:
        frame = pd.read_parquet(path)

    missing = required_columns - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset {path} missing columns: {sorted(missing)}")
    return frame


if __name__ == "__main__":
    main()
