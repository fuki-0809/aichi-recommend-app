"""User vector storage."""

from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.types import JSON

from . import Base


class UserVector(Base):
    """Embedding representing a user's preferences."""

    __tablename__ = "user_vectors"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    vector = Column(JSON, nullable=False)
