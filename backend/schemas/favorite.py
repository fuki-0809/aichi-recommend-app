"""Pydantic schemas for favorite resources."""

from pydantic import BaseModel


class FavoriteBase(BaseModel):
    user_id: int
    spot_id: int


class FavoriteCreate(FavoriteBase):
    """Payload for registering a favorite."""


class FavoriteRead(FavoriteBase):
    """Representation of a persisted favorite."""

    id: int

    class Config:
        orm_mode = True
