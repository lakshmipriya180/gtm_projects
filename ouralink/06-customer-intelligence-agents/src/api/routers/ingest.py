"""Ingestion endpoints for the three MVP connectors: CSV, transcript, and manual paste.
Reddit sync is a separate route (src/api/routers/sync.py) since it doesn't take a file upload.

Uploaded files are written to a temp path only for the duration of the sync, then deleted —
raw customer text shouldn't sit on disk longer than the ingestion graph needs it (see
docs/security.md).
"""

import os
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.api.deps import authenticated, get_db_session
from src.core.schemas import ConnectorType
from src.ingestion.orchestrator import get_or_create_source, sync_source

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/csv")
async def ingest_csv(
    file: Annotated[UploadFile, File()],
    text_column: Annotated[str, Form()],
    source_name: Annotated[str, Form()] = "csv_upload",
    id_column: Annotated[str | None, Form()] = None,
    author_column: Annotated[str | None, Form()] = None,
    date_column: Annotated[str | None, Form()] = None,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    suffix = Path(file.filename or "upload.csv").suffix or ".csv"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        config = {
            "file_path": tmp_path,
            "text_column": text_column,
            "id_column": id_column,
            "author_column": author_column,
            "date_column": date_column,
        }
        source = get_or_create_source(db, ConnectorType.CSV, source_name, config)
        run = sync_source(db, source)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        os.unlink(tmp_path)

    return {"source_id": source.id, "run_id": run.id, "items_ingested": run.items_ingested}


@router.post("/transcript")
async def ingest_transcript(
    file: Annotated[UploadFile, File()],
    source_name: Annotated[str, Form()] = "transcript_upload",
    participant: Annotated[str | None, Form()] = None,
    interview_date: Annotated[str | None, Form()] = None,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    suffix = Path(file.filename or "transcript.txt").suffix or ".txt"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        config = {
            "file_path": tmp_path,
            "participant": participant,
            "interview_date": interview_date,
        }
        source = get_or_create_source(db, ConnectorType.TRANSCRIPT, source_name, config)
        run = sync_source(db, source)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        os.unlink(tmp_path)

    return {"source_id": source.id, "run_id": run.id, "items_ingested": run.items_ingested}


class ManualImportRequest(BaseModel):
    entries: list[dict]
    platform: str = "manual"
    source_name: str = "manual_import"


@router.post("/manual")
async def ingest_manual(
    body: ManualImportRequest,
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    """For sources with no compliant automated API (Quora, consent-gated Facebook groups) — a
    human pastes the text in, nothing is scraped. See docs/connectors.md."""
    config = {"entries": body.entries, "platform": body.platform}
    source = get_or_create_source(db, ConnectorType.MANUAL_IMPORT, body.source_name, config)
    try:
        run = sync_source(db, source)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"source_id": source.id, "run_id": run.id, "items_ingested": run.items_ingested}
