"""Spot-related API routes."""

from __future__ import annotations

from math import sqrt
from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models.spot import Spot
from ..models.spot_feature import SpotFeature
from ..models.user_vector import UserVector
from ..schemas.spot import SpotRead, SpotRecommendation

router = APIRouter(prefix="/api/spots", tags=["spots"])


@router.get("", response_model=list[SpotRead])
async def list_spots(
    category_main: str | None = Query(default=None),
    city: str | None = Query(default=None),
    price_level_max: int | None = Query(default=None, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[SpotRead]:
    """Return spots filtered by category, city, and price level."""

    filters = []
    if category_main:
        filters.append(Spot.category_main == category_main)
    if city:
        filters.append(Spot.city == city)
    if price_level_max is not None:
        filters.append(Spot.price_level <= price_level_max)

    stmt = select(Spot).where(*filters).order_by(Spot.id).offset(offset).limit(limit)
    result = await session.execute(stmt)
    spots = result.scalars().all()
    return list(spots)


@router.get("/{spot_id}", response_model=SpotRead)
async def get_spot(spot_id: int, session: AsyncSession = Depends(get_db)) -> SpotRead:
    """Return a single spot by primary key."""

    spot = await session.get(Spot, spot_id)
    if spot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spot not found")

    return spot


@router.get("/recommendations", response_model=list[SpotRecommendation])
async def recommend_spots(
    user_id: int = Query(..., ge=1),
    weather: str | None = Query(default=None),
    hour: int | None = Query(default=None, ge=0, le=23),
    max_distance_km: float | None = Query(default=None, gt=0),
    session: AsyncSession = Depends(get_db),
) -> list[SpotRecommendation]:
    """Return top recommendations for a user after context adjustments."""

    user_vector = await _load_user_vector(session, user_id)
    if user_vector is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User vector not found")

    candidates = await _load_spot_vectors(session)
    scored: list[tuple[float, Spot, float | None]] = []

    for spot, feature_vector, distance_km in candidates:
        if max_distance_km is not None and distance_km is not None and distance_km > max_distance_km:
            continue

        try:
            similarity = cosine_similarity(user_vector, feature_vector)
        except ValueError:
            continue

        score = apply_context(similarity, weather=weather, hour=hour, distance_km=distance_km)
        scored.append((score, spot, distance_km))

    scored.sort(key=lambda item: item[0], reverse=True)
    top = scored[:20]

    return [
        SpotRecommendation(
            id=spot.id,
            name=spot.name,
            category_main=spot.category_main,
            city=spot.city,
            price_level=spot.price_level,
            score=score,
            distance_km=distance_km,
        )
        for score, spot, distance_km in top
    ]


def cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    """Compute cosine similarity between two equal-length vectors."""

    if len(vec_a) != len(vec_b):
        raise ValueError("Vector length mismatch")

    dot = sum(i * j for i, j in zip(vec_a, vec_b))
    norm_a = sqrt(sum(i * i for i in vec_a))
    norm_b = sqrt(sum(j * j for j in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def apply_context(
    base_score: float,
    *,
    weather: str | None,
    hour: int | None,
    distance_km: float | None,
) -> float:
    """Adjust the similarity score with contextual factors."""

    score = base_score

    if weather:
        weather = weather.lower()
        if weather in {"rain", "snow"}:
            score *= 0.85
        elif weather in {"clear", "sunny"}:
            score *= 1.05

    if hour is not None:
        if 6 <= hour < 12:
            score *= 1.02
        elif 18 <= hour < 24:
            score *= 1.03
        elif 0 <= hour < 6:
            score *= 0.95

    if distance_km is not None:
        score -= min(distance_km, 50.0) / 200.0

    return max(score, 0.0)


async def _load_user_vector(session: AsyncSession, user_id: int) -> list[float] | None:
    stmt = select(UserVector.vector).where(UserVector.user_id == user_id)
    result = await session.execute(stmt)
    vector = result.scalar_one_or_none()
    if vector is None:
        return None
    return [float(value) for value in vector]


async def _load_spot_vectors(
    session: AsyncSession,
) -> list[tuple[Spot, list[float], float | None]]:
    stmt = (
        select(Spot, SpotFeature.vector, SpotFeature.distance_km)
        .join(SpotFeature, Spot.id == SpotFeature.spot_id)
        .order_by(Spot.id)
    )
    result = await session.execute(stmt)
    rows = result.all()
    return [
        (spot, [float(value) for value in vector], distance)
        for spot, vector, distance in rows
    ]
