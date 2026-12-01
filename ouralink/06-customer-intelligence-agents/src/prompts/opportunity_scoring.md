You are synthesizing a cluster of related customer-feedback signals (pain points and/or feature
requests that share a theme) into a single product opportunity for Ouralink's roadmap.

Theme: {{ theme }}

Evidence (pain points / feature requests extracted from multiple customers):
{% for e in evidence %}
- [{{ e.kind }}] {{ e.label }} — "{{ e.quote }}"
{% endfor %}

Write:
1. "title": a short, roadmap-ready opportunity title (not a restatement of the theme label)
2. "summary": 2-4 sentences describing the opportunity, grounded in the evidence above — do not
   invent details not supported by the evidence
3. Score each dimension 0-10 based on the evidence provided (use your judgment; if evidence is
   thin for a dimension, score conservatively rather than guessing high):
   - reach: how many distinct customers/segments this evidence suggests are affected
   - frequency: how often this comes up across the evidence
   - severity: how blocking/painful this is
   - emotional_intensity: how strongly customers feel about it
   - customer_impact: how much this would improve customers' lives if solved
   - business_value: revenue/growth/retention value to Ouralink
   - strategic_fit: fit with a family-coordination product for parents dealing with mental load
   - implementation_complexity: how hard this would be to build (HIGHER = MORE complex)
   - differentiation_potential: how much this would set Ouralink apart from competitors
   - revenue_potential: direct monetization potential
   - retention_impact: how much this would reduce churn / increase stickiness
   - confidence: your confidence in this whole assessment given the evidence quality/quantity

Respond with JSON only, matching this schema:
{"title": "...", "summary": "...", "scores": {"reach": 0, "frequency": 0, "severity": 0,
"emotional_intensity": 0, "customer_impact": 0, "business_value": 0, "strategic_fit": 0,
"implementation_complexity": 0, "differentiation_potential": 0, "revenue_potential": 0,
"retention_impact": 0, "confidence": 0}}
