# Roadmap

## Phase 0 — Foundations (done)

Repo scaffold, CLAUDE.md, CI, Docker Compose (Postgres+pgvector), config/settings, DB schema +
Alembic migrations, `core/llm_client.py`, `core/pii.py`.

## Phase 1 — MVP (done)

Reddit + CSV + manual-transcript/paste connectors, all 4 LangGraph graphs with real node logic,
FastAPI (ingest/search/chat/opportunities/reports/trends routers), Streamlit dashboard (Ingest,
Search, Pain Points, Feature Requests, Opportunities, Reports, Chat), weekly/monthly report
generation, pytest coverage for connectors/nodes/scoring/security, full docs.

## Phase 1.5 — More automated sources, pulled forward (done)

Hacker News (Algolia public search API, no credentials) and RSS/blog feeds (any public feed,
no credentials) — both live-verified against real external endpoints. Apple App Store reviews
(official App Store Connect API, JWT) and Google Play reviews (official Android Publisher API,
service account) — real, registered connectors; they have nothing to pull until Ouralink's app
is actually published to the respective stores, but the code is not a stub. `POST /sync/*`
routes and dashboard Ingest tabs added for all four.

## Phase 2 — Remaining compliant automated sources (not built)

- **Quora / Facebook groups**: stay `manual_import`-only (see `docs/connectors.md`) unless a
  compliant automated path becomes available.
- **Survey exports**: Typeform, Google Forms, SurveyMonkey, Qualtrics — likely CSV-export-based
  initially, reusing the existing CSV connector pattern before building dedicated API connectors.
- **Support tickets**: Zendesk, Intercom, Freshdesk, HelpScout — CSV/email exports first, API
  connectors once volume justifies the maintenance cost.
- **Product Hunt**: public GraphQL API, requires an OAuth app registration (unlike HN/RSS).

## Phase 3 — CRM and analytics (not built)

- **CRM**: HubSpot, Salesforce, Pipedrive — customer notes as a feedback source.
- **Analytics platforms**: Mixpanel, PostHog, Amplitude, GA4 — feature usage, retention, funnels
  as *signals* feeding opportunity scoring (e.g. "this pain point correlates with a churn
  cohort"), not raw feedback text.
- **Interview automation**: Otter.ai / Fireflies.ai webhooks feeding the transcript connector
  automatically instead of manual file upload.

## Phase 4 — Internal sources and maturity (not built)

- **Internal sources**: Slack exports, Notion research, Confluence, Linear issues, GitHub
  Issues, roadmap documents — these often carry different privacy/access expectations than
  external customer feedback; scope a proper internal-data policy before building.
- **Full monitoring stack**: OpenTelemetry tracing, Prometheus/Grafana — see
  `docs/monitoring.md`.
- **Product Copilot**: PRD generation, UX/onboarding/pricing-experiment suggestions grounded in
  the accumulated evidence base — a natural extension of the Research Chat Agent once there's
  enough ingested data to ground it well.
- **Supabase migration**: move off local Postgres to a dedicated Supabase project — see
  `docs/adr/0003-local-postgres-deferred-supabase.md` and `docs/deployment-guide.md`.

## Phase 5+ — Long tail (not built, not prioritized)

Discord, WhatsApp Business exports, Telegram, YouTube/Instagram/TikTok comments, LinkedIn
posts, Canny, Productboard, Dovetail, Airtable, Jira, Asana, ClickUp, Monday.com, Snowflake,
BigQuery. Build any of these when there's an actual need driving it — see
`docs/connectors.md` for the authoring pattern; don't scaffold ahead of demand.

## Guiding principle

Every phase after this one gets built the same way Phase 1 was: pick a real, currently-needed
source, implement it fully (connector + tests), not a stub. The `BaseConnector` interface and
4-graph pipeline are designed so this never requires touching the ingestion graph itself —
adding a source is additive.
