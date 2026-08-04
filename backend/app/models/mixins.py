"""
Shared mixins so every model gets a consistent primary key + timestamp
pattern instead of redefining it per-model (Rules.md -> Reusable Code).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column


class UUIDPrimaryKeyMixin:
    # `Uuid` is SQLAlchemy's portable UUID type: native `uuid` on Postgres
    # (our production target, Neon), CHAR(32) elsewhere (e.g. SQLite in
    # tests/local dev) -- see CodingStandards.md.
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
