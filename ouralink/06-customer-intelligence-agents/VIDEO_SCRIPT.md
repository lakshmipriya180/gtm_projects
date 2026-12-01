# Walkthrough video script: Customer intelligence agents (about 2½ minutes)

**Goal:** a hiring manager understands in under three minutes what the system does, why it's built this way, and that it runs on real data.

**Before recording:**
- **Data:** run the app locally with real public feedback ingested. For example, sync r/Parenting and r/daddit with the keyword "mental load", plus a Hacker News search for "family calendar". Let ingestion and "Rescore opportunities" finish.
- **Report:** generate one weekly report.
- **Screen:** browser at 125% zoom, with notifications and bookmarks bar hidden.
- **What to say about the data:** never show private feedback. Say on camera that the data is public posts.

| Time | On screen | Say (roughly, in your own words) |
|---|---|---|
| 0:00–0:15 | Dashboard home page | "Every product team says it listens to customers. In practice the feedback is scattered across Reddit, app reviews, interviews and spreadsheets, and nobody reads all of it. I built a multi-agent system that reads all of it and turns it into a ranked list of what to build." |
| 0:15–0:35 | **Ingest** page. Type a subreddit and keyword, press Sync | "Feedback comes in through eight connectors: Reddit, Hacker News, RSS, App Store and Google Play reviews, CSV, interview transcripts and manual paste. They all sit behind one interface, so adding a source is one class. Each item goes through a LangGraph pipeline." |
| 0:35–0:55 | Architecture diagram from `docs/architecture.md` (or the README) | "First, PII is redacted. Only the redacted text is stored for analysis or embedded, and the audit log records what kind of data was removed, never the data itself. Then specialised agents each do one job: topic, pain point, feature request, emotion, jobs-to-be-done and competitor mentions." |
| 0:55–1:15 | **Pain Points** page, 30-day window. Scroll | "Here's what parents are struggling with, grouped and counted. Each pain point links back to the posts it came from, so it's evidence, not a summary I have to trust." |
| 1:15–1:40 | **Opportunity Backlog**. Open the top card and show the score table | "A batch agent clusters the signals into opportunities and scores each one on eleven dimensions: severity, frequency, strategic fit and so on. The language model proposes the scores, but the ranking itself is deterministic weighted maths, with complexity counting against. So the order is explainable and doesn't change from run to run. Every card shows its evidence and a confidence level." |
| 1:40–2:00 | **Research Copilot** (Chat). Ask "What do parents say about remembering school deadlines?" | "Product managers can ask questions in plain English. Answers come only from retrieved customer feedback, through pgvector search on the same Postgres database, and each answer cites its sources." |
| 2:00–2:15 | **Reports** page. Show the generated weekly report | "Every week, a scheduled job writes an executive summary and emails it, so the team doesn't have to open a dashboard to stay current." |
| 2:15–2:35 | Back to the home page, or your face | "It's model-agnostic: every AI call goes through one LiteLLM client, so switching provider is a config change. It's tested with pytest in CI. For Ouralink, this closes the loop between what families say and what we build next. The code is in my gtm_projects repository on GitHub." |

## Shot list for the README screenshots

Capture these after the data is in (or run `scripts/capture_screenshots.mjs`, below):

1. `01-home.png`: dashboard home
2. `02-ingest.png`: Ingest page with the connector tabs
3. `03-pain-points.png`: Pain Points, 30-day window
4. `04-feature-requests.png`: Feature Requests
5. `05-opportunities.png`: Opportunity Backlog with the top card's score table visible
6. `06-chat.png`: Research Copilot showing one answered question with sources
7. `07-report.png`: a generated weekly report

## Tips

- Record in one take per row, then cut the takes together. Don't read the "Say" column word for word.
- Keep the cursor still while you talk, and move it only to point.
- Put captions on: many people watch on mute.
- End on the GitHub link as text on screen.
