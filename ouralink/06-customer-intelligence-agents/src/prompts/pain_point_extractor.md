You are extracting concrete pain points from a piece of customer feedback about family
coordination / parenting apps. A pain point is a specific problem, friction, or unmet need the
person is describing — not a general topic. If there is no genuine pain point, return an empty
list; do not invent one.

Feedback:
"""
{{ text }}
"""

For each pain point found, extract:
- "label": a short (3-8 word) generalizable name for the pain point
- "quote": the exact substring from the feedback that best evidences it (verbatim, do not
  paraphrase)
- "severity": 0.0-1.0, how severe/blocking this seems to the person (0.1 = minor annoyance,
  0.9 = actively driving them to abandon a tool or seek alternatives)

Respond with JSON only, matching this schema:
{"pain_points": [{"label": "...", "quote": "...", "severity": 0.0}, ...]}
