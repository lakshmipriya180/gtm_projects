import smtplib

import pytest
from src.reports.emailer import EmailNotConfigured, send_report_email


def test_raises_when_not_configured(monkeypatch):
    # setenv to an empty string, not delenv — pydantic-settings reads straight from the .env
    # file (see SettingsConfigDict(env_file=".env")), so delenv alone doesn't unset a value
    # that's actually present in .env; an env var explicitly set to "" does take precedence.
    monkeypatch.setenv("SMTP_USERNAME", "")
    monkeypatch.setenv("SMTP_PASSWORD", "")
    monkeypatch.setenv("SMTP_FROM_EMAIL", "")
    monkeypatch.setenv("REPORT_RECIPIENT_EMAIL", "")

    from src.config import settings as settings_module

    settings_module.get_settings.cache_clear()
    try:
        with pytest.raises(EmailNotConfigured, match="SMTP_USERNAME"):
            send_report_email("# Report", report_type="weekly", period_label="July 18, 2026")
    finally:
        settings_module.get_settings.cache_clear()


def test_sends_via_smtp_when_configured(monkeypatch):
    monkeypatch.setenv("SMTP_USERNAME", "bot@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "app-password")
    monkeypatch.setenv("SMTP_FROM_EMAIL", "bot@example.com")
    monkeypatch.setenv("REPORT_RECIPIENT_EMAIL", "owner@example.com")

    from src.config import settings as settings_module

    settings_module.get_settings.cache_clear()

    sent = {}

    class FakeSMTP:
        def __init__(self, host, port):
            sent["host"] = host
            sent["port"] = port

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self):
            sent["starttls"] = True

        def login(self, username, password):
            sent["login"] = (username, password)

        def sendmail(self, from_addr, to_addrs, message):
            sent["from_addr"] = from_addr
            sent["to_addrs"] = to_addrs
            sent["message"] = message

    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)

    try:
        send_report_email(
            "# Weekly Report\n\nHello.", report_type="weekly", period_label="July 18, 2026"
        )
    finally:
        settings_module.get_settings.cache_clear()

    assert sent["starttls"] is True
    assert sent["login"] == ("bot@example.com", "app-password")
    assert sent["from_addr"] == "bot@example.com"
    assert sent["to_addrs"] == ["owner@example.com"]
    assert "Weekly Report" in sent["message"]
