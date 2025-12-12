"""Interaction-related API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models.interaction import Interaction
from ..schemas.interaction import ActionType, InteractionCreate, InteractionRead

router = APIRouter(prefix="/api/interactions", tags=["interactions"])

_ACTION_SCORES: dict[ActionType, int] = {
    ActionType.click: 1,
    ActionType.favorite: 3,
    ActionType.visit: 5,
    ActionType.impression: 0,
}


@router.post("", response_model=InteractionRead, status_code=status.HTTP_201_CREATED)
async def create_interaction(
    payload: InteractionCreate, session: AsyncSession = Depends(get_db)
) -> InteractionRead:
    """Record a user interaction and derive its engagement score."""

    score = _ACTION_SCORES[payload.action_type]
    data = payload.model_dump()
    data["score"] = score

    if data.get("timestamp") is None:
        data.pop("timestamp", None)

    interaction = Interaction(**data)
    session.add(interaction)
    await session.commit()
    await session.refresh(interaction)
    return interaction
