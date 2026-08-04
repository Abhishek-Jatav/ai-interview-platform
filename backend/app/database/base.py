"""
Declarative base for all SQLAlchemy models.

All models in app/models/ must inherit from `Base` so Alembic can discover
them via this single metadata object.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
