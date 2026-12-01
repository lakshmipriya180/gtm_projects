---
name: content-engine
description: >
  Turn one pillar piece of content into 8 platform-ready formats: LinkedIn post,
  X/Twitter thread, Instagram caption, email newsletter, short-form video script,
  blog intro, pull-quote carousel, and cold outreach opener. Infused with Family OS
  domain knowledge — mental load, invisible labor, household fairness, and Lakshmi's
  LinkedIn positioning for founders/CTOs/CEOs/recruiters. Use this skill whenever
  the user wants to repurpose content, spin one article into multi-platform posts,
  says "repurpose this," "turn this into posts," "create content from this," or wants
  to distribute a piece across channels. Also trigger when the user pastes a long-form
  piece and asks what to do with it, mentions content distribution or content calendar
  filling, or is creating content for Family OS, Ouralink, mental load, invisible labor,
  or household coordination themes.
allowed-tools: Read, Write
---

# Content Engine — Family OS Edition

One pillar. Eight formats. Voice-consistent. Domain-sharp.

---

## Step 1: Load voice profile

Check for a voice profile in this order:
1. `C:\Users\priya\Desktop\voice-profile.md`
2. `~/.claude/voice-profile.md`
3. Look for `voice-profile.md` alongside this SKILL.md

If found, read it fully. Hold the Snapshot, Signature Moves, and Anti-patterns in mind for every output you draft. Do not reference the file aloud — just use it.

If no profile is found, surface this warning before continuing:

> ⚠️ **No voice profile found.** Run `/voice-dna` first for best results. Continuing with neutral defaults.

---

## Step 2: Load Family OS domain context

Read `references/fml-principles.md` always — it's the conceptual backbone of every piece.

Then load based on what the pillar is about:
- **LinkedIn post in the output?** → Read `references/fml-linkedin-angles.md`
- **Carousel or newsletter in the output?** → Read `references/fml-formats.md`
- **Unclear who the audience pain point is?** → Read `references/fml-pain-points.md`

For a full repurpose run (all 8 formats), read all four reference files. It takes a moment but prevents generic output.

Apply what you learn silently — don't recite the reference files, use them.

---

## Step 3: Get the pillar piece

Ask the user:

> Paste your pillar content below, or give me a file path and I'll read it.

If a path is given, read the full file. Do not summarize or truncate — you need the complete text to extract strong hooks.

---

## Step 4: Diagnose the content

Before drafting anything, identify:

- **Principle activated** — which core concept from `fml-principles.md` is this about? (e.g. "the reminders trap," "ownership vs. assistance," "visibility paradox")
- **Audience pain point** — whose friction does this address? (Operating Partner? Underloaded Partner? Lakshmi's LinkedIn audience of founders/CTOs?)
- **Emotional tension** — what's the underlying feeling? (invisibility, resentment, exhaustion, ambiguity, identity loss, etc.)
- **Hook candidates** — scan the pillar for the 2–3 strongest hooks:
  - Most contrarian claim
  - Most specific proof point or concrete detail
  - Most relatable pain point
  - Most surprising reframe

Note the principle, pain point, and tension — you'll tag each output with them. Assign different hooks to different formats so the 8 outputs don't all open the same way.

---

## Step 5: Draft all 8 formats

**Hard rule: each format must open with a different hook.** Rotate through your candidates.

Apply the voice profile to all of them. Apply FML domain knowledge where it sharpens the angle. If the pillar is about mental load / Family OS, every format should feel like it comes from the same coherent intellectual position — not a generic content repurpose.

Lead each drafted output with the 3-line tag block:
```
Principle: [name from fml-principles.md]
Pain point: [friction]
Tension: [feeling]
```
(Skip the tag block only for ultra-short outputs or if the user says "just the content.")

---

### Format 1 — LinkedIn Post

- ~1,300 characters
- Hook line (1 sentence, standalone — draw from `fml-linkedin-angles.md` contrarian engine if relevant)
- Body: line break every 1–2 sentences, no walls of text
- For Lakshmi's audience (founders/CTOs/CEOs/recruiters): frame the personal insight as a market/systems signal, not a confession
- Closing: real question or real claim — never "thoughts?" (see `fml-linkedin-angles.md` → "What to never do on LinkedIn")
- **No hashtags. No emojis** unless the voice profile uses them.

---

### Format 2 — X / Twitter Thread

- 5–7 posts, each under 280 characters
- Post 1 = hook (standalone, makes someone stop scrolling)
- Post 2 = setup / the dynamic named
- Posts 3–6 = payoff (one idea per post — draw from FML principles for sharp framing)
- Final post = takeaway or CTA (follow / Family OS waitlist)
- **No "Thread:" or "1/" prefix** unless the voice profile uses them

---

### Format 3 — Instagram Caption

- All lowercase except "I" and proper nouns
- 2–3 emojis, placed naturally (not stacked at the end)
- Casual, conversational register — peer sharing, not teaching
- 4–8 short paragraphs
- Hook opener, soft CTA close (save this / tag someone / comment below)

---

### Format 4 — Email Newsletter

- Subject line: under 50 characters, curiosity-led
- Body: 200–400 words
- Use the newsletter three-part structure from `fml-formats.md`:
  1. What I'm noticing
  2. What it means for households
  3. One thing to try
- Written like a message to one person, not a broadcast

---

### Format 5 — Short-Form Video Script

- 45–75 seconds spoken aloud (110–180 words)
- 4-beat structure:
  1. Hook (first 5 seconds — the named pain or contrarian claim)
  2. Context (the dynamic, named using FML language)
  3. Reveal (the reframe or insight)
  4. CTA (one clear next step — follow / waitlist)
- Plain spoken text only — no stage directions, no camera notes

---

### Format 6 — Blog Intro

- First ~200 words that earn the read
- By word 1: hook with a promised payoff
- By word 75: stakes are clear (why does this matter to the reader?)
- By word 150: framework or structure teased (name a concept from FML principles)
- Final line: forward-pull

---

### Format 7 — Pull-Quote Carousel

- 6–10 slides (use `fml-formats.md` carousel structure)
- Slide 1: hook (the named-pain claim)
- Slides 2–3: name the dynamic (draw from principles)
- Slides 4–6: reframe / the lens
- Slides 7–8: actionable shift
- Final slide: one-line takeaway + soft CTA
- Max ~25 words per slide
- **Quotes must come from the pillar, not invented.**

---

### Format 8 — Cold Outreach Opener

- 60 words max (DM or email opener)
- Infer the persona from the pillar — for FML content this is likely: overloaded founder-parent, recruiter losing senior women, CTO with two-career household
- Lead with relevance: show you understand their world using FML language (not jargon-heavy)
- End on a low-friction ask (reply, click, or yes/no)
- No fluff, no "I hope this finds you well"

---

## Step 6: Save outputs

Create the directory:
```
./content-engine-output/<YYYY-MM-DD-HHMM>/
```

Write one file per format:

| File | Contents |
|------|----------|
| `00-hooks.md` | Hook candidates + principle/pain point/tension tags + hook-to-format assignments |
| `01-linkedin.md` | LinkedIn post |
| `02-twitter-thread.md` | X/Twitter thread |
| `03-instagram.md` | Instagram caption |
| `04-email.md` | Subject line + email body |
| `05-short-form-script.md` | Video script |
| `06-blog-intro.md` | Blog intro |
| `07-carousel.md` | Pull-quote carousel (one slide per section) |
| `08-cold-outreach.md` | Cold outreach opener + inferred persona note |

---

## Step 7: Print to chat

Paste all 8 outputs in the conversation. Lead with the hook candidates and assignments from `00-hooks.md`, then each format in order, clearly labeled.

If the voice profile was missing, repeat the warning at the bottom:

> ⚠️ **No voice profile was loaded.** Run `/voice-dna` to capture your voice for future runs.
