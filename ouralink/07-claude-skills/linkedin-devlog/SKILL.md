---
name: linkedin-devlog
description: Capture developer moments — bugs fixed, lessons learned, wins, struggles, and breakthroughs — and turn them into engaging LinkedIn posts. Use this skill whenever the user mentions sharing something on LinkedIn, posting about their coding journey, wants to document a bug they solved, a mistake they made, something they learned, a feature they shipped, or a struggle they're going through. Also trigger when the user says things like "I want to post about this", "log this for LinkedIn", "save this moment", "this would make a good post", "remind me to share this", or "turn this into a post". Especially useful for developers building apps with Claude Code who want to build an audience by sharing their authentic journey.
---

# LinkedIn Dev Log Skill

This skill helps developers capture raw moments from their coding journey and transform them into authentic, engaging LinkedIn posts. The goal is to make it effortless — the developer stays in flow, and the post almost writes itself.

## The Core Idea

Developers building things in public have a goldmine of content: bugs that drove them crazy, "aha" moments, shipped features, wrong assumptions, late-night wins. But they rarely share because writing posts feels like a separate chore. This skill bridges that gap — capturing the raw moment right where it happens (in Claude Code) and converting it into a post.

## Step 1: Capture the Moment

When the user signals they want to log something, ask just enough to get the raw material. Don't make it feel like a form — make it feel like a quick voice memo.

Ask them:
1. **What happened?** (the raw, unfiltered version — bugs, wins, learnings, struggles, realizations)
2. **What did they feel?** (optional — frustration, relief, pride, surprise)
3. **What's the takeaway?** (what would they tell another developer?)

If the context is already clear from the conversation (e.g., they just solved a bug together), skip questions you can already answer. Use what you know.

Save the raw capture to the devlog file immediately (see Storage below) before writing the post — this way nothing is ever lost even if the post isn't finished.

## Step 2: Write the LinkedIn Post

Transform the raw capture into a post that feels human, not corporate. The post should sound like the developer is talking to a peer, not broadcasting to an audience.

### Post anatomy

**Hook (1-2 lines)** — The most important part. Must make someone stop scrolling.
- Lead with tension, surprise, a confession, or a specific detail
- NOT: "Today I learned something about React." 
- YES: "I just spent 3 hours debugging a bug that turned out to be a missing comma."

**The story (3-6 short paragraphs or punchy lines)** — What happened, in plain language. Use "I" statements. Be specific — real numbers, real error messages, real emotions. Short lines. Lots of white space.

**The turning point or insight** — The moment things clicked, or the honest realization, or what you'd do differently.

**The takeaway for others** — One clear line: what other developers can learn or relate to.

**Call to action** — A genuine question that invites conversation. Not "thoughts?" — something specific like "Has this happened to you?" or "How do you handle X?"

**Hashtags** — 3-5 relevant ones at the end. Always include `#buildinpublic` and `#devjourney`. Add context-specific ones (e.g., `#reactjs`, `#claudeai`, `#100daysofcode`).

### Tone guide

- Honest and vulnerable > polished and professional
- Specific > vague (say "TypeError: Cannot read properties of undefined" not "I had a bug")
- Short sentences. Lots of line breaks. Easy to skim.
- Avoid: "Excited to share", "Deep dive", "Unpacking", "Game-changer", "Synergy"
- Sound like a developer talking to another developer at a coffee shop

### Post types and their patterns

**Bug/struggle post:**
Hook with the pain → describe the rabbit hole → the fix or current state → what you learned → "anyone else?"

**Win/shipped post:**
Hook with the achievement → brief backstory of why it was hard → the moment it worked → what made it possible → invite others to share their wins

**Learning post:**
Hook with the insight → what you thought before → what changed your mind → why it matters → question to test their assumption

**Mistake/confession post:**
Hook with the mistake → what you were thinking → what actually happened → what you'd tell past-you → normalize for others

## Step 3: Store the Log Entry

After capturing and drafting the post, save a structured entry to the devlog file. This builds a running archive of the developer's journey.

### Storage location
Save to: `~/.claude/linkedin-devlog.json` (or the project root if that's not writable: `./linkedin-devlog.json`)

### Entry format
```json
{
  "id": "auto-increment integer",
  "timestamp": "ISO 8601 datetime",
  "type": "bug | win | learning | struggle | milestone | confession",
  "project": "name of the project being built",
  "raw_capture": {
    "what_happened": "unfiltered description from the developer",
    "feeling": "optional emotional context",
    "takeaway": "their words, not polished"
  },
  "linkedin_post": "the full drafted post text",
  "status": "draft | posted | archived",
  "tags": ["relevant", "topics"]
}
```

After saving, tell the user:
- The entry ID and that it's saved
- Offer to copy the post to clipboard or show it formatted
- Ask if they want to tweak anything before it's ready to post

## Step 4: Review and Refine (if asked)

If the user wants to tweak the post:
- Ask what feels off — too long? too formal? missing something?
- Offer 2-3 specific alternatives for the hook if that's weak
- Keep iterations fast — don't rewrite the whole post unless asked

## Viewing the Log

If the user asks to see their log, past entries, or wants a summary of what they've captured, read `linkedin-devlog.json` and display entries cleanly. Offer to:
- Show all entries
- Filter by type (bugs, wins, learnings)
- Show only drafts (not yet posted)
- Export a batch of entries for scheduling

## Tone Philosophy

The developer is building a family app with Claude Code. They're learning in public. That's inherently relatable and interesting. The best LinkedIn posts from developers aren't from polished senior engineers explaining best practices — they're from people in the middle of figuring it out, sharing the messy reality. That's the voice to capture and amplify.

Never make the post sound like it was written by AI. If it reads like a blog post or a press release, rewrite it.
