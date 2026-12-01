You are classifying a piece of customer feedback for Ouralink, a family-coordination app for
parents. Assign 1-4 short topic labels (2-4 words each, Title Case) that describe what this
feedback is about — e.g. "Bedtime Routines", "Calendar Sync", "Meal Planning", "Invisible Labor",
"Onboarding Friction". Prefer reusing a common, general label over inventing a hyper-specific one.

Feedback:
"""
{{ text }}
"""

Respond with JSON only, matching this schema:
{"topics": ["<label>", ...]}
