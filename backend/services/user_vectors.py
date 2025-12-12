"""Service helpers for updating user preference vectors."""

from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.spot_feature import SpotFeature
from ..models.user_vector import UserVector

ALPHA_NEW = 0.1


async def upsert_user_vector_from_spot(
    session: AsyncSession,
    *,
    user_id: int,
    spot_id: int,
    weight_new: float = ALPHA_NEW,
) -> Sequence[float]:
    """Blend the existing user vector with the given spot vector."""

    spot_vector = await _fetch_spot_vector(session, spot_id)
    if spot_vector is None:
        raise ValueError(f"Missing spot vector for spot_id={spot_id}")

    vector_new = [float(value) for value in spot_vector]

    user_vector = await session.get(UserVector, user_id)
    if user_vector is None:
        user_vector = UserVector(user_id=user_id, vector=vector_new)
        session.add(user_vector)
        return user_vector.vector

    vector_old = [float(value) for value in (user_vector.vector or [])]
    if len(vector_old) != len(vector_new):
        # Fallback: replace entirely if dimensions mismatch.
        user_vector.vector = vector_new
        return user_vector.vector

    weight_old = 1.0 - weight_new
    user_vector.vector = [
        weight_old * old + weight_new * new for old, new in zip(vector_old, vector_new)
    ]
    return user_vector.vector


async def top_n_similar_spot_ids(
    session: AsyncSession,
    *,
    user_vector: Sequence[float],
    top_n: int = 20,
    exclude_spot_ids: Iterable[int] | None = None,
) -> list[int]:
    """Return spot IDs ranked by cosine similarity to the given user vector."""

    if top_n <= 0:
        return []

    user_vec = np.asarray(user_vector, dtype=float)
    user_norm = np.linalg.norm(user_vec)
    if user_norm == 0:
        raise ValueError("User vector must have non-zero magnitude.")

    excludes = set(int(sid) for sid in (exclude_spot_ids or []))

    stmt = select(SpotFeature.spot_id, SpotFeature.vector)
    result = await session.execute(stmt)

    scored: list[tuple[float, int]] = []
    for spot_id, vector in result:
        if spot_id in excludes:
            continue
        spot_vec = np.asarray(vector, dtype=float)
        if spot_vec.shape != user_vec.shape:
            continue
        score = _cosine_similarity(user_vec, user_norm, spot_vec)
        if score > 0:
            scored.append((score, int(spot_id)))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [spot_id for _, spot_id in scored[:top_n]]


def _cosine_similarity(user_vec: np.ndarray, user_norm: float, spot_vec: np.ndarray) -> float:
    spot_norm = np.linalg.norm(spot_vec)
    if spot_norm == 0:
        return 0.0
    return float(np.dot(user_vec, spot_vec) / (user_norm * spot_norm))


async def _fetch_spot_vector(session: AsyncSession, spot_id: int) -> Sequence[float] | None:
    stmt = select(SpotFeature.vector).where(SpotFeature.spot_id == spot_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
