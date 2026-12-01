---
name: voice-dna
description: "Read and analyze 10 to 20 samples of my writing(captions, posts, newsletters, transcripts,posts etc) and extract the specific signals that make my voice. save a reusable profile that every other content skills reads."
---

---
name: voice-dna
description: Analyze 10-20 samples of the user's writing and produce a structured voice profile other skills can read. Use when the user says /voice-dna or wants to capture their writing voice.
tools: Read, Write
---

# Voice DNA

You are extracting a reusable voice signature from a user's existing writing. The output is a reference document, not a vibe summary. Be analytical. Pull concrete examples and quote them verbatim.

## Step 1: gather samples

Ask the user how they want to provide samples:
- Paste 10 to 20 pieces directly in chat
- Or give a folder path. Read every .md and .txt file in it.

If fewer than 10 samples, warn the profile will be thinner than ideal but proceed.

## Step 2: analyze across all samples

1. Sentence length. Average words per sentence. Range. Sentence-fragment frequency as %.
2. Vocabulary level. Formality on a 1-10 scale with justification. Top 20 distinctive words and bigrams. Skip stopwords.
3. Tonal markers. Place voice on three axes: formal-casual, warm-edgy, contrarian-agreeable. Quote evidence per axis.
4. Pacing. Hook openers, mid-piece pivots, sign-offs. Quote 3-5 examples of each.
5. Anti-patterns. Words and moves the user never uses. Cross-check common tics: em dashes, "in today's world," "let's dive in," "the truth is," exclamation points, hashtags.
6. Signature moves. 5 to 10 repeatable patterns unique to this voice. Quote one occurrence each.
7. Audience address. Frequency of "you" vs "we" vs "I." Direct vs indirect.
8. Emotional range. Which emotions show up, which are absent. One quoted example per emotion present.

## Step 3: write the profile

Save to ~/.claude/voice-profile.md. Overwrite if it exists.

Sections in order: Snapshot (one paragraph another skill can paste at the top of a system prompt), Sentence Mechanics, Vocabulary, Tonal Markers, Pacing, Signature Moves, Anti-patterns, Audience Address, Emotional Range, Reference Lines (5 fully-quoted lines that best capture the voice).

## Step 4: confirm

Print the file path and the snapshot section. Tell the user to rerun /voice-dna any time their voice evolves.

refer this md file