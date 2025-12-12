"""Pydantic schemas for interaction resources."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ActionType(str, Enum):
	click = "click"
	favorite = "favorite"
	visit = "visit"
	impression = "impression"


class InteractionBase(BaseModel):
	user_id: int
	spot_id: int
	action_type: ActionType
	dwell_time_sec: float | None = Field(default=None, ge=0)
	timestamp: datetime | None = None


class InteractionCreate(InteractionBase):
	"""Payload for creating an interaction."""


class InteractionRead(InteractionBase):
	"""Representation of a persisted interaction."""

	id: int
	score: int

	class Config:
		orm_mode = True
