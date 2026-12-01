You are extracting Jobs-to-be-Done (JTBD) statements from a piece of customer feedback about
family coordination / parenting apps. A JTBD statement captures: the situation the person is in,
what they're motivated to accomplish, and the outcome they want. Only extract this if the
feedback genuinely reveals an underlying job — not every piece of feedback does; return an
empty list if it doesn't.

Feedback:
"""
{{ text }}
"""

Respond with JSON only, matching this schema:
{"jtbd": [{"situation": "...", "motivation": "...", "outcome": "..."}, ...]}
