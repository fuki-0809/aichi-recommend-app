"""User model definition."""

from sqlalchemy import Column, Integer, String

from . import Base


class User(Base):
    """Persisted user record."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nickname = Column(String(255), nullable=False)
    age_group = Column(String(50), nullable=False)
    area = Column(String(255), nullable=False)
    transport_mode = Column(String(100), nullable=False)
