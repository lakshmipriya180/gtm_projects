"""Research Chat Agent: retrieve relevant feedback via semantic search, then synthesize a
cited answer grounded only in the retrieved excerpts."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from src.core.llm_client import complete
from src.core.prompt_loader import render_prompt
from src.rag.search import semantic_search


@dataclass
class ChatResult:
    answer: str
    citations: list[dict]


def answer_question(db: Session, question: str, top_k: int = 8) -> ChatResult:
    results = semantic_search(db, question, top_k=top_k)

    if not results:
        return ChatResult(
            answer="No matching feedback found in the knowledge base yet for this question.",
            citations=[],
        )

    answer = complete(render_prompt("research_chat", question=question, results=results))
    return ChatResult(answer=answer, citations=results)
