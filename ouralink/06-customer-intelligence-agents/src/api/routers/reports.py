from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from src.api.deps import authenticated, get_db_session
from src.database.models import Report
from src.pipelines.reporting_graph import run_reporting_graph
from src.reports.exporters import export_html, export_pdf

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{report_type}/latest")
def latest_report(
    report_type: str,
    format: str = "markdown",
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    report = (
        db.query(Report).filter_by(type=report_type).order_by(Report.generated_at.desc()).first()
    )
    if not report:
        raise HTTPException(status_code=404, detail=f"No {report_type} report generated yet")

    if format == "html":
        return Response(content=export_html(report.content_md), media_type="text/html")
    if format == "pdf":
        return Response(
            content=export_pdf(report.content_md),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={report_type}_report.pdf"},
        )
    return {
        "id": report.id,
        "type": report.type,
        "generated_at": report.generated_at,
        "content_md": report.content_md,
    }


@router.post("/generate")
def generate_report(
    report_type: str = "weekly",
    db: Session = Depends(get_db_session),
    _auth: None = Depends(authenticated),
):
    if report_type not in ("weekly", "monthly"):
        raise HTTPException(status_code=400, detail="report_type must be 'weekly' or 'monthly'")
    content_md = run_reporting_graph(db, report_type=report_type)
    return {"type": report_type, "content_md": content_md}
