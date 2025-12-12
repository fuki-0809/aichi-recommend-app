"""Spot feature vector storage."""

from sqlalchemy import Column, Float, ForeignKey, Integer
from sqlalchemy.types import JSON

from . import Base


class SpotFeature(Base):
    """Embedding and metadata for a spot."""

    __tablename__ = "spot_features"

    spot_id = Column(Integer, ForeignKey("spots.id", ondelete="CASCADE"), primary_key=True)
    vector = Column(JSON, nullable=False)
    distance_km = Column(Float, nullable=True)
