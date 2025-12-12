"""Favorite model definition."""

from __future__ import annotations

from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from . import Base


class Favorite(Base):
    """Association between a user and a spot they like."""

    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "spot_id", name="uq_favorites_user_spot"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    spot_id = Column(Integer, ForeignKey("spots.id", ondelete="CASCADE"), nullable=False)

    user = relationship("User", backref="favorites")
    spot = relationship("Spot", backref="favorited_by")
