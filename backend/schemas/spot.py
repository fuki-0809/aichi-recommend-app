"""Pydantic schemas for spot resources."""

from pydantic import BaseModel


class SpotRead(BaseModel):
    id: int
    name: str
    category_main: str | None = None
    city: str | None = None
    price_level: int | None = None

    class Config:
        orm_mode = True


class SpotRecommendation(SpotRead):
    score: float
    distance_km: float | None = None
