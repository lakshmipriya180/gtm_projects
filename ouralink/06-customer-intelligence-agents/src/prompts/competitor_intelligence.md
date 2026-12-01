You are detecting mentions of competing products, tools, or workarounds in a piece of customer
feedback about family coordination / parenting apps (e.g. Cozi, FamilyWall, Google Calendar,
shared spreadsheets, group texts, paper planners used as a substitute). Only extract an actual
named tool/product/workaround the person mentions using or comparing against — not a generic
reference to "other apps."

Feedback:
"""
{{ text }}
"""

For each mention found, extract:
- "competitor": the name of the product/tool/workaround
- "sentiment": one of "positive", "negative", "neutral" — how the person feels about it
- "quote": the exact substring from the feedback that best evidences it (verbatim)

Respond with JSON only, matching this schema:
{"competitor_mentions": [{"competitor": "...", "sentiment": "...", "quote": "..."}, ...]}
