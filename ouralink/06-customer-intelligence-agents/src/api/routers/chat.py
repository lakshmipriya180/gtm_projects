from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.deps import authenticated, get_db_session
from src.core.schemas import ChatRequest, ChatResponse
from src.pipelines.chat_graph import run_chat_graph

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    state = run_chat_graph(db, question=body.question, top_k=body.top_k)
    return ChatResponse(answer=state["answer"], citations=state["results"])
