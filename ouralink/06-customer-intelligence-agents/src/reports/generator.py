"""Formats an AnalyticsState into a markdown report and persists it as a Report row.
Weekly and monthly share this formatter — see src/pipelines/reporting_graph.py for why a
separate 'Monthly Strategy' pipeline isn't warranted at MVP scale."""

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from src.agents.state import AnalyticsState
from src.database.models import Report

_TITLES = {"weekly": "Weekly Product Report", "monthly": "Monthly Product Review"}


def format_report_markdown(state: AnalyticsState, report_type: str) -> str:
    title = _TITLES.get(report_type, "Product Report")
    window_days = state.get("window_days", 7)
    generated_at = datetime.now(UTC).strftime("%Y-%m-%d")

    lines = [f"# {title}", f"_Generated {generated_at} — last {window_days} days_", ""]

    lines += [
        "## Executive Summary",
        "",
        state.get("executive_summary", "_No summary generated._"),
        "",
    ]

    lines += ["## Top Opportunities", ""]
    opportunities = state.get("opportunities", [])[:10]
    if opportunities:
        for i, opp in enumerate(opportunities, start=1):
            lines.append(
                f"{i}. **{opp['title']}** (score: {opp['total_score']:.1f}) — {opp['summary']}"
            )
    else:
        lines.append("_No opportunities scored this period._")
    lines.append("")

    trends = state.get("trends", [])
    for category, heading in (
        ("pain_point", "## Top Pain Points"),
        ("feature_request", "## Top Feature Requests"),
        ("topic", "## Trending Topics"),
    ):
        lines += [heading, ""]
        rows = [t for t in trends if t["category"] == category][:10]
        if rows:
            for t in rows:
                delta = f"{t['delta_pct']:+.0f}%" if t["delta_pct"] is not None else "new"
                lines.append(
                    f"- **{t['label']}** — {t['current_count']} mentions ({delta}, {t['direction']})"
                )
        else:
            lines.append("_No data this period._")
        lines.append("")

    return "\n".join(lines)


def persist_report(db: Session, report_type: str, window_days: int, content_md: str) -> Report:
    now = datetime.now(UTC)
    report = Report(
        type=report_type,
        period_start=now - timedelta(days=window_days),
        period_end=now,
        content_md=content_md,
    )
    db.add(report)
    db.commit()
    return report
