from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.ai.search_service import search_meetings
from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.search_history import SearchHistory
from app.models.user import User
from app.schemas.search import SearchResponse, SearchResultItem

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search(
    q: str = Query(min_length=1, max_length=1000),
    top_k: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SearchResponse:
    hits = search_meetings(db=db, user_id=current_user.id, query_text=q, top_k=top_k)

    # PRD.md -> Analytics Dashboard: track search usage.
    db.add(SearchHistory(user_id=current_user.id, query_text=q, result_count=len(hits)))
    db.commit()

    return SearchResponse(
        query=q,
        results=[
            SearchResultItem(
                meeting_id=hit.meeting_id,
                chunk_text=hit.chunk_text,
                similarity_score=hit.similarity_score,
                timestamp_seconds=hit.timestamp_seconds,
            )
            for hit in hits
        ],
    )
