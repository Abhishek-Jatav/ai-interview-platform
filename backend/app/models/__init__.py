"""
Import every model here so that:
1. `Base.metadata` (used by Alembic autogenerate) knows about all tables.
2. Relationship string references (e.g. "Meeting") resolve correctly at
   mapper configuration time, regardless of which module is imported first.
"""

from app.database.base import Base
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.embedding import Embedding
from app.models.meeting import Meeting, MeetingFileType, MeetingStatus
from app.models.search_history import SearchHistory
from app.models.transcript import Transcript
from app.models.user import User

__all__ = [
    "Base",
    "User",
    "Meeting",
    "MeetingStatus",
    "MeetingFileType",
    "Transcript",
    "ActionItem",
    "Decision",
    "Embedding",
    "SearchHistory",
]
