# Connectors

## Implemented

| Connector | File | Live/automated? | Compliance notes |
|---|---|---|---|
| Reddit | `src/ingestion/connectors/reddit.py` | Yes — API, needs app credentials | PRAW, read-only, authenticated app with a descriptive user agent — compliant with Reddit's API terms. Public data only. |
| Hacker News | `src/ingestion/connectors/hacker_news.py` | Yes — public API, **no credentials needed** | Algolia's public HN Search API (`hn.algolia.com`), no auth. |
| RSS / blogs | `src/ingestion/connectors/rss.py` | Yes — any public feed, **no credentials needed** | Standard RSS/Atom, publicly syndicated by design. Works for Medium (`/feed` suffix), most blogs/forums. |
| Apple App Store reviews | `src/ingestion/connectors/app_store_reviews.py` | Yes — official API, needs App Store Connect credentials | Official App Store Connect API (JWT/ES256). No scraping, no third-party aggregator. Needs a published app to have anything to pull. |
| Google Play reviews | `src/ingestion/connectors/google_play_reviews.py` | Yes — official API, needs a Play Console service account | Official Android Publisher API v3. Same caveat — needs a published app. |
| CSV/Excel | `src/ingestion/connectors/csv_import.py` | Upload-triggered, not polling | Ad-hoc uploads (support exports, survey dumps, review exports). No compliance concern — the operator supplies the file. |
| Transcript | `src/ingestion/connectors/transcript.py` | Upload-triggered, not polling | .txt/.md/.docx/.pdf, paragraph-chunked. Interview transcripts the team already has consent to use. |
| Manual paste | `src/ingestion/connectors/manual_import.py` | No — deliberately manual | For sources with **no compliant automated API** — see below. |

Every connector above except manual paste is registered with a live, working `fetch()` —
Hacker News and RSS were verified against real external endpoints during development (no
credentials required for either), Reddit needs app credentials, and the two app-review
connectors need real store credentials plus a published app before they'll return data.

## Why Quora and Facebook groups are manual-only, not automated

- **Quora** has no public API for reading answers/questions, and Quora's Terms of Service
  prohibit scraping. There is no compliant way to build an automated Quora connector today.
  Treat it as a `manual_import` source: a human reads a public answer and pastes the relevant
  text in (`platform: "quora"` in the entries config). Nothing is scraped or automated.
- **Facebook groups** require the Graph API with explicit group-admin permission and member
  consent for most data access; the vast majority of parenting groups are not accessible this
  way. Same treatment: `manual_import` with `platform: "facebook_group"`, and only after
  confirming the group's rules/consent allow it — this needs a compliance check per group, not
  a blanket policy.

If either platform's API access changes and a compliant automated path becomes available,
build a real connector following the pattern below — don't route around the ToS restriction
with scraping.

## BaseConnector contract

`src/ingestion/connectors/base.py`:

```python
class BaseConnector(ABC):
    connector_type: ConnectorType

    def __init__(self, source_id: str, config: dict): ...

    @abstractmethod
    def fetch(self, cursor: str | None = None) -> Iterator[RawItem]: ...

    next_cursor: str | None = None
```

`fetch()` yields `RawItem`s (see `src/core/schemas.py`) since the given `cursor`. Set
`self.next_cursor` before returning so the orchestrator can persist it on the `Source.config`
(via `_cursor` in the connector's own config namespace) for the next run.

## Adding a new connector

1. Subclass `BaseConnector` in a new module under `src/ingestion/connectors/`.
2. Decorate the class with `@register_connector(ConnectorType.YOUR_TYPE)` — add the enum value
   to `ConnectorType` in `src/core/schemas.py` first.
3. Import the new module in `src/ingestion/connectors/__init__.py` so it self-registers.
4. Add a route (or reuse `POST /sync/{connector}` style) in `src/api/routers/` if it needs an
   HTTP trigger, and/or a `--connector` case in `scripts/run_pipeline.py` for CLI/cron use.
5. Write connector-level tests (pure `fetch()` behavior against fixture files — no DB needed,
   see `tests/ingestion/test_csv_connector.py` for the pattern).
6. **Do not** add a connector as an empty stub "for later" — add it when it's actually being
   built. See `docs/roadmap.md` for what's planned and in what phase.

## Planned but not built

Surveys (Typeform/Google Forms/SurveyMonkey/Qualtrics exports), support tickets (Zendesk/
Intercom/Freshdesk/HelpScout), CRM (HubSpot/Salesforce/Pipedrive), analytics platforms
(Mixpanel/PostHog/Amplitude/GA4), internal sources (Slack/Notion/Linear/GitHub Issues), Product
Hunt, and the long tail (Discord, WhatsApp Business exports, Telegram, YouTube/Instagram/TikTok
comments, LinkedIn, Canny, Productboard, Dovetail, Airtable, Jira, Asana, ClickUp, Monday.com,
Snowflake, BigQuery). See `docs/roadmap.md` for phasing.

## Triggering a sync

- API: `POST /sync/{reddit|hacker-news|rss|app-store-reviews|google-play-reviews}` (see
  `docs/api-design.md`), or the dashboard's **Ingest** page.
- CLI/cron: `python scripts/run_pipeline.py --connector <type> --source-name <name> [...]` —
  see the script's docstring for a full example per connector. This is what a Railway cron job
  invokes in production.
