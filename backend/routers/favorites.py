"""Favorite-related API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models.favorite import Favorite
from ..schemas.favorite import FavoriteCreate, FavoriteRead

router = APIRouter(prefix="/api/favorites", tags=["favorites"])


@router.post("", response_model=FavoriteRead, status_code=status.HTTP_201_CREATED)
async def create_favorite(
    payload: FavoriteCreate, session: AsyncSession = Depends(get_db)
) -> FavoriteRead:
    """Register a favorite for a user and spot pair."""

    stmt = select(Favorite).where(
        Favorite.user_id == payload.user_id, Favorite.spot_id == payload.spot_id
    )
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Favorite already exists")

    favorite = Favorite(**payload.model_dump())
    session.add(favorite)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Favorite already exists")

    await session.refresh(favorite)
    return favorite
