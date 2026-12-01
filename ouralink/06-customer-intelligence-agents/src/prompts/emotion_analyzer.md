You are identifying the emotions expressed in a piece of customer feedback about family
coordination / parenting apps. Use a small, consistent vocabulary: frustration, overwhelm,
relief, gratitude, anxiety, resentment, hope, resignation, delight, confusion. Only include
emotions that are actually present — most feedback expresses 1-2, rarely more than 3.

Feedback:
"""
{{ text }}
"""

Respond with JSON only, matching this schema:
{"emotions": [{"emotion": "...", "intensity": 0.0}, ...]}
where intensity is 0.0-1.0.
