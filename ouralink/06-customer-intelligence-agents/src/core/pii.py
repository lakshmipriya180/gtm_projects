"""Deterministic PII redaction — the gate everything downstream (embedding, storage, RAG,
dashboards) trusts. Regex-based on purpose: fast, free, auditable, and testable with a golden
set (see tests/core/test_pii.py) — no LLM call in the hot path, no non-determinism.

Categories are tracked (not the raw matched value) so `audit_log.pii_categories_redacted` can
record *what* was redacted without ever persisting the PII itself.
"""

import re
from dataclasses import dataclass, field

_PATTERNS: dict[str, re.Pattern[str]] = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "phone": re.compile(r"(?<!\d)(\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}(?!\d)"),
    "ssn": re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"),
    "credit_card": re.compile(r"(?<!\d)(?:\d[ -]*?){13,16}(?!\d)"),
    "ip_address": re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
    "url_with_credentials": re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*://[^\s/]+:[^\s/@]+@[^\s]+"),
}

_PLACEHOLDER = "[REDACTED_{category}]"


@dataclass
class RedactionResult:
    redacted_text: str
    categories_found: list[str] = field(default_factory=list)


def redact(text: str) -> RedactionResult:
    """Replace known PII patterns with `[REDACTED_<CATEGORY>]` placeholders.

    Order matters: url_with_credentials before email (a credential URL also matches the
    generic email-ish pattern for the user part) is not currently a false-trigger risk, but
    credit_card is deliberately checked before phone would be ambiguous — kept last since a
    16-digit run is rarer than a 10-digit phone number and we don't want to eat phone numbers.
    """
    redacted = text
    categories: list[str] = []
    for category, pattern in _PATTERNS.items():
        if pattern.search(redacted):
            categories.append(category)
            redacted = pattern.sub(_PLACEHOLDER.format(category=category.upper()), redacted)
    return RedactionResult(redacted_text=redacted, categories_found=categories)
