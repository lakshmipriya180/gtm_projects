"""Sends a generated report by email — SMTP-based, provider-agnostic (defaults to Gmail's
SMTP server + an app password, since that's this platform's first real delivery target; any
SMTP provider works by changing SMTP_HOST/PORT). This is what turns "a report exists in the
database" into "a report lands in someone's inbox" — the reporting graph itself only persists
the report; sending is a deliberately separate step, invoked by
scripts/generate_and_email_report.py (what Railway cron calls) or on demand.
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from src.config.settings import get_settings
from src.core.logging import get_logger
from src.reports.exporters import export_html

logger = get_logger(__name__)


class EmailNotConfigured(RuntimeError):
    pass


def send_report_email(content_md: str, report_type: str, period_label: str) -> None:
    """Raises EmailNotConfigured if SMTP credentials or a recipient aren't set — fails loudly
    rather than silently skipping, since a cron job silently not sending an expected weekly
    report is a worse failure mode than a visible startup error."""
    settings = get_settings()
    smtp_username = settings.smtp_username
    smtp_password = settings.smtp_password
    smtp_from_email = settings.smtp_from_email
    report_recipient_email = settings.report_recipient_email

    missing = [
        name
        for name, value in (
            ("SMTP_USERNAME", smtp_username),
            ("SMTP_PASSWORD", smtp_password),
            ("SMTP_FROM_EMAIL", smtp_from_email),
            ("REPORT_RECIPIENT_EMAIL", report_recipient_email),
        )
        if not value
    ]
    if (
        missing
        or not smtp_username
        or not smtp_password
        or not smtp_from_email
        or not report_recipient_email
    ):
        raise EmailNotConfigured(f"Missing required email settings: {', '.join(missing)}")

    subject = f"Ouralink {report_type.title()} Product Report — {period_label}"

    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = smtp_from_email
    message["To"] = report_recipient_email
    message.attach(MIMEText(content_md, "plain"))
    message.attach(MIMEText(export_html(content_md), "html"))

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.sendmail(smtp_from_email, [report_recipient_email], message.as_string())

    logger.info(
        "report_email_sent", report_type=report_type, recipient=settings.report_recipient_email
    )
