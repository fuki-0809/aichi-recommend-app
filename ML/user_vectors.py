"""Utilities for deriving user preference vectors."""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

FALLBACK_ACTIONS: tuple[str, ...] = ("favorite", "visit")


def compute_user_vector(
    user_id: int,
    *,
    spot_features: pd.DataFrame,
    favorites: pd.DataFrame | None = None,
    interactions: pd.DataFrame | None = None,
    positive_actions: Iterable[str] = FALLBACK_ACTIONS,
) -> np.ndarray:
    """Return the mean spot vector for the spots a user liked or visited."""

    _validate_feature_columns(spot_features)

    spot_ids: set[int] = set()

    if favorites is not None:
        fav_mask = favorites["user_id"] == user_id
        fav_ids = favorites.loc[fav_mask, "spot_id"].dropna().astype(int).unique()
        spot_ids.update(int(spot_id) for spot_id in fav_ids)

    if interactions is not None:
        actions = {action.lower() for action in positive_actions}
        action_series = interactions["action_type"].astype(str).str.lower()
        inter_mask = (interactions["user_id"] == user_id) & action_series.isin(actions)
        inter_ids = interactions.loc[inter_mask, "spot_id"].dropna().astype(int).unique()
        spot_ids.update(int(spot_id) for spot_id in inter_ids)

    if not spot_ids:
        raise ValueError(f"User {user_id} has no qualifying favorites or interactions.")

    subset = spot_features[spot_features["spot_id"].isin(spot_ids)]
    if subset.empty:
        raise ValueError("No feature vectors found for the collected spots.")

    vectors = subset["spot_vector"].apply(_to_numpy_vector)
    matrix = np.vstack(vectors.to_list())
    return matrix.mean(axis=0)


def _to_numpy_vector(value: object) -> np.ndarray:
    if isinstance(value, np.ndarray):
        return value
    if isinstance(value, list):
        return np.asarray(value, dtype=float)
    raise TypeError("spot_vector must be a list or numpy.ndarray")


def _validate_feature_columns(df: pd.DataFrame) -> None:
    missing = {"spot_id", "spot_vector"}.difference(df.columns)
    if missing:
        raise ValueError(f"spot_features is missing required columns: {sorted(missing)}")
