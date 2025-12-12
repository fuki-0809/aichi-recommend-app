"""User-related API routes."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models.favorite import Favorite
from ..models.user import User
from ..schemas.favorite import FavoriteRead
from ..schemas.user import UserCreate, UserRead
from ..services.user_vectors import upsert_user_vector_from_spot

router = APIRouter(prefix="/api/users", tags=["users"])

logger = logging.getLogger(__name__)


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate, session: AsyncSession = Depends(get_db)
) -> UserRead:
    """Create a new user record and return it."""

    user = User(**payload.model_dump())
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, session: AsyncSession = Depends(get_db)) -> UserRead:
    """Fetch a user by primary key."""

    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return user


@router.post(
    "/{user_id}/favorites/{spot_id}",
    response_model=FavoriteRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_favorite_for_user(
    user_id: int, spot_id: int, session: AsyncSession = Depends(get_db)
) -> FavoriteRead:
    """Register a favorite spot for the given user."""

    stmt = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.spot_id == spot_id,
    )
    result = await session.execute(stmt)
    favorite = result.scalar_one_or_none()
    if favorite is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Favorite already exists")

    favorite = Favorite(user_id=user_id, spot_id=spot_id)
    session.add(favorite)
    try:
        await upsert_user_vector_from_spot(session, user_id=user_id, spot_id=spot_id)
    except ValueError as exc:
        logger.warning("Skipping user vector update for user=%s spot=%s: %s", user_id, spot_id, exc)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Favorite already exists") from exc

    await session.refresh(favorite)
    return favorite


@router.delete("/{user_id}/favorites/{spot_id}")
async def delete_favorite(
    user_id: int, spot_id: int, session: AsyncSession = Depends(get_db)
):
    """Remove a favorite entry for a user/spot pair."""

    stmt = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.spot_id == spot_id,
    )
    result = await session.execute(stmt)
    favorite = result.scalar_one_or_none()
    if favorite is None:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"deleted": False, "message": "Favorite not found"},
        )

    await session.delete(favorite)
    await session.commit()

    return {"deleted": True}
