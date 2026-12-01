from fastapi import FastAPI

from src.api.routers import chat, ingest, opportunities, reports, search, sync, trends
from src.core.logging import configure_logging

configure_logging()

app = FastAPI(
    title="Ouralink Parent Intelligence Platform",
    description="Internal product/customer intelligence API. Private — internal use only.",
    version="0.1.0",
)

app.include_router(ingest.router)
app.include_router(sync.router)
app.include_router(search.router)
app.include_router(chat.router)
app.include_router(opportunities.router)
app.include_router(reports.router)
app.include_router(trends.router)


@app.get("/health")
def health():
    return {"status": "ok"}
