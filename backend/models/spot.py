"""Spot model definition."""

from sqlalchemy import Column, Integer, String

from . import Base


class Spot(Base):
    """Persisted spot record."""

    __tablename__ = "spots"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category_main = Column(String(100), nullable=True, index=True)
    city = Column(String(100), nullable=True, index=True)
    price_level = Column(Integer, nullable=True, index=True)
