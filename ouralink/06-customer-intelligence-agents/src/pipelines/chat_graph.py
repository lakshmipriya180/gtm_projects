"""Synchronous, per-query graph for the Research Chat Agent. A single-node graph — kept as a
graph (rather than a plain function call) so it's consistent with the other three pipelines and
easy to extend later (e.g. adding a query-rewriting node) without changing the calling code in
src/api/routers/chat.py.
"""

from functools import partial

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from src.agents.nodes.research_chat import research_chat_node
from src.agents.state import ChatState


def _build_graph(db: Session):
    graph = StateGraph(ChatState)
    graph.add_node("research_chat", partial(research_chat_node, db=db))
    graph.add_edge(START, "research_chat")
    graph.add_edge("research_chat", END)
    return graph.compile()


def run_chat_graph(db: Session, question: str, top_k: int = 8) -> ChatState:
    graph = _build_graph(db)
    return graph.invoke({"question": question, "top_k": top_k})
