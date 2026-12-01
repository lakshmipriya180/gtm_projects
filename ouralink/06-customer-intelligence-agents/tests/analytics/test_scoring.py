from src.analytics.scoring import compute_total_score


def test_high_scores_low_complexity_yields_high_total():
    scores = {
        "reach": 9,
        "frequency": 9,
        "severity": 9,
        "emotional_intensity": 8,
        "customer_impact": 9,
        "business_value": 9,
        "strategic_fit": 9,
        "implementation_complexity": 1,  # low complexity = good
        "differentiation_potential": 8,
        "revenue_potential": 8,
        "retention_impact": 8,
        "confidence": 10,
    }
    assert compute_total_score(scores) > 8.0


def test_high_complexity_reduces_score():
    base = {
        "reach": 8,
        "frequency": 8,
        "severity": 8,
        "emotional_intensity": 8,
        "customer_impact": 8,
        "business_value": 8,
        "strategic_fit": 8,
        "differentiation_potential": 8,
        "revenue_potential": 8,
        "retention_impact": 8,
        "confidence": 10,
    }
    low_complexity = compute_total_score({**base, "implementation_complexity": 1})
    high_complexity = compute_total_score({**base, "implementation_complexity": 10})
    assert low_complexity > high_complexity


def test_low_confidence_dampens_score():
    base = {
        "reach": 9,
        "frequency": 9,
        "severity": 9,
        "emotional_intensity": 9,
        "customer_impact": 9,
        "business_value": 9,
        "strategic_fit": 9,
        "implementation_complexity": 1,
        "differentiation_potential": 9,
        "revenue_potential": 9,
        "retention_impact": 9,
    }
    high_confidence = compute_total_score({**base, "confidence": 10})
    low_confidence = compute_total_score({**base, "confidence": 0})
    assert low_confidence < high_confidence
    assert low_confidence == round(high_confidence * 0.5, 2)


def test_missing_dimensions_default_low():
    # All dims default to 0 except implementation_complexity (inverted: 10-0=10) and
    # confidence (defaults to a neutral 5) — so an empty dict scores low but non-zero.
    assert 0 < compute_total_score({}) < 1.5
