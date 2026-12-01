"""Research Chat node (chat graph): retrieve relevant items via semantic search, then
synthesize a cited answer. See src/rag/chat.py for the retrieval + synthesis implementation."""

from sqlalchemy.orm import Session

from src.agents.state import ChatState
from src.rag.chat import answer_question


def research_chat_node(state: ChatState, db: Session) -> dict:
    result = answer_question(db, question=state["question"], top_k=state.get("top_k", 8))
    return {"results": result.citations, "answer": result.answer}
