You are extracting explicit or strongly implied feature requests from a piece of customer
feedback about family coordination / parenting apps. Only extract something a product team
could plausibly build — not vague wishes ("I wish parenting were easier"). If there is no real
feature request, return an empty list.

Feedback:
"""
{{ text }}
"""

For each feature request found, extract:
- "label": a short (3-8 word) name for the requested feature/capability
- "quote": the exact substring from the feedback that best evidences it (verbatim)
- "frequency_hint": if the feedback itself suggests this is a common/repeated ask (e.g. "everyone
  I know wants this"), a short note on that signal, else null

Respond with JSON only, matching this schema:
{"feature_requests": [{"label": "...", "quote": "...", "frequency_hint": null}, ...]}
