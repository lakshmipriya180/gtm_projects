#!/usr/bin/env python
"""Generates a report from whatever has actually been ingested, then emails it.

This is the script a Railway cron job should call for scheduled report delivery — see
docs/deployment-guide.md for wiring it up to run every Monday at 10am. Also runnable by hand:

    python scripts/generate_and_email_report.py --type weekly
"""

import argparse
from datetime import UTC, datetime

from src.core.logging import configure_logging, get_logger
from src.database.session import get_session_factory
from src.pipelines.reporting_graph import run_reporting_graph
from src.reports.emailer import EmailNotConfigured, send_report_email

configure_logging()
logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--type", choices=["weekly", "monthly"], default="weekly")
    args = parser.parse_args()

    db = get_session_factory()()
    try:
        content_md = run_reporting_graph(db, report_type=args.type)
    finally:
        db.close()

    period_label = datetime.now(UTC).strftime("%B %-d, %Y")
    try:
        send_report_email(content_md, report_type=args.type, period_label=period_label)
        print(f"Sent {args.type} report for {period_label}.")
    except EmailNotConfigured as exc:
        logger.error("report_email_not_configured", error=str(exc))
        raise SystemExit(
            f"Report generated but not emailed — {exc}. "
            "Set SMTP_USERNAME/SMTP_PASSWORD/SMTP_FROM_EMAIL/REPORT_RECIPIENT_EMAIL in .env."
        ) from exc


if __name__ == "__main__":
    main()
