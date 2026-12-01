"""Golden test for PII redaction — the gate everything downstream trusts. If this test needs
loosening to pass, that's a signal the redaction patterns regressed, not the test."""

from src.core.pii import redact


def test_redacts_email():
    result = redact("Reach me at jane.doe@example.com anytime.")
    assert "jane.doe@example.com" not in result.redacted_text
    assert "[REDACTED_EMAIL]" in result.redacted_text
    assert "email" in result.categories_found


def test_redacts_phone_number():
    result = redact("Call me at 555-987-6543 if you want to hear more.")
    assert "555-987-6543" not in result.redacted_text
    assert "[REDACTED_PHONE]" in result.redacted_text
    assert "phone" in result.categories_found


def test_redacts_ssn():
    result = redact("My SSN is 123-45-6789 for reference.")
    assert "123-45-6789" not in result.redacted_text
    assert "ssn" in result.categories_found


def test_redacts_multiple_categories():
    result = redact("Email jane@example.com or call 555-123-4567.")
    assert set(result.categories_found) == {"email", "phone"}
    assert "jane@example.com" not in result.redacted_text
    assert "555-123-4567" not in result.redacted_text


def test_leaves_clean_text_untouched():
    text = "The bedtime routine feature has been a huge help for our family."
    result = redact(text)
    assert result.redacted_text == text
    assert result.categories_found == []


def test_does_not_over_redact_short_numbers():
    result = redact("We have 3 kids and 2 dogs.")
    assert result.categories_found == []
