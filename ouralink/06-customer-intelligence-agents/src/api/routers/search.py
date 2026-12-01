from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.deps import authenticated, get_db_session
from src.core.schemas import SearchResult
from src.rag.search import semantic_search

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=list[SearchResult])
def search(
    q: str,
    top_k: int = 8,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    return semantic_search(db, query=q, top_k=top_k)
