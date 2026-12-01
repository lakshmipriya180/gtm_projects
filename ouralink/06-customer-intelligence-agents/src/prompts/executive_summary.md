You are writing a concise executive summary of product intelligence for Ouralink's leadership
team, covering {{ period_label }}.

Top opportunities (ranked by score):
{% for o in opportunities %}
- {{ o.title }} (score {{ "%.1f"|format(o.total_score) }}) — {{ o.summary }}
{% endfor %}

Top pain points by frequency:
{% for p in pain_points %}
- {{ p.label }} ({{ p.count }} mentions)
{% endfor %}

Top feature requests by frequency:
{% for f in feature_requests %}
- {{ f.label }} ({{ f.count }} mentions)
{% endfor %}

Write a tight executive summary (250-400 words, markdown) covering: what's new/changed this
period, the 2-3 things leadership should act on, and any risk signals (rising complaints,
competitor mentions, retention risk). Be direct and specific — cite the evidence above, don't
add claims beyond it. No preamble like "Here is a summary" — start directly with the content.
