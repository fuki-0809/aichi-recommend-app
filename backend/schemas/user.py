"""Pydantic schemas for user resources."""

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    nickname: str = Field(..., min_length=1)
    age_group: str = Field(..., min_length=1)
    area: str = Field(..., min_length=1)
    transport_mode: str = Field(..., min_length=1)


class UserCreate(UserBase):
    """Payload for creating a user."""


class UserRead(UserBase):
    """Representation of a persisted user."""

    id: int

    class Config:
        orm_mode = True
