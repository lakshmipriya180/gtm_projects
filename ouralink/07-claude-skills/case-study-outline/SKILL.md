---
name: case-study-outline
description: >
  Turns a topic into a fully-researched business/marketing case study outline
  plus a draft introduction, with cited sources. Use whenever the user asks for
  a case study, case study outline, client story, success story structure, or
  says "turn this topic into a case study," "outline a case study on," "case
  study about," or wants to showcase a challenge → approach → results narrative
  for consulting, sales, or LinkedIn content. Also trigger when the user names
  a company, client, campaign, or business phenomenon and wants a structured
  story with evidence behind it.
allowed-tools: Bash, Read, Write, WebSearch, Skill
compatibility: Best with the deep-research skill + Tavily MCP; falls back to built-in web search if unavailable.
---

# Case Study Outline

Topic in → researched, cited, business/marketing case study outline + draft intro out.

The output is a working document a consultant or marketer can draft from immediately: every section comes pre-loaded with the facts and sources found during research, not empty headings.

---

## Step 1: Frame the case

A case study is a *story with evidence*. Before researching, pin down the story frame:

- **Subject** — a company, client, campaign, product, or phenomenon. If the topic is abstract ("remote onboarding"), pick 1–2 concrete real-world examples during research to anchor it.
- **Audience** — who reads this? (prospects, LinkedIn followers, internal team)
- **Transformation** — what changed? Every case study is before → after.

If the topic gives no hint of audience or angle, ask **one** question, then proceed. Don't interrogate.

## Step 2: Research

**Preferred path:** invoke the `deep-research` skill on the topic. It runs Tavily searches, extracts top sources, and produces a brief with Executive Summary, Key Findings (cited), Counterpoints, and Gaps. That brief is your raw material — reuse its citations directly.

**Fallback path** (deep-research or Tavily unavailable): run 3 web searches yourself —
1. `<topic>` + current year — state of play
2. `<topic> results data case study` — numbers and outcomes
3. `<topic> challenges failure lessons` — the friction that makes the story honest

Collect 5–8 sources with URLs. A case study without numbers is a testimonial; prioritize sources with specific figures (%, $, time saved, growth).

## Step 3: Build the outline

Write the outline to a markdown file. ALWAYS use this exact structure:

```markdown
# [Working title — outcome-first, e.g. "How X cut onboarding time 40%"]

**Audience:** … | **Angle:** … | **Sources:** N cited

## 1. Executive Snapshot
- One-paragraph summary of the whole story (the "skim version")
- 3 headline metrics or facts, each cited

## 2. Background & Context
- Who the subject is, market situation, why this matters now
- Key points to make (bulleted, with citations)

## 3. The Challenge
- The specific problem, its cost, and what was at stake
- Evidence: numbers/quotes from sources

## 4. The Approach
- What was done, step by step or decision by decision
- Why this approach over alternatives (use Counterpoints from research)

## 5. Results
- Quantified outcomes — every claim cited
- Honest limits: what didn't improve or is unproven (use research Gaps)

## 6. Lessons & Takeaways
- 3–5 transferable lessons for the reader
- One "what would we do differently"

## 7. Call to Action
- What the reader should do next (tailored to audience)

## Sources
- [Name](url) — one line on what it supports
```

Under each section heading, write the actual key points and evidence as bullets — the researcher already did the work; don't leave the drafter with blank sections.

## Step 4: Draft the introduction

Below the outline (separated by `---`), write **"Draft Introduction"**: 120–180 words of finished prose covering the hook, the subject, the stakes, and a one-line preview of the result. Match the audience's register — punchy for LinkedIn, measured for client deliverables. No bullets; this is the piece's actual opening.

## Step 5: Save and hand off

Save to `case-studies/YYYY-MM-DD-<slug>.md` (2–4 word kebab-case slug).

In chat, show: the working title, the 3 headline metrics, and the draft intro. Give the file path for the rest. Offer one next step: "Want me to draft the full case study from this outline?"
