# Dashboard

Streamlit, native multi-page app. Entrypoint: `src/dashboard/app.py`. Pages auto-discovered
from `src/dashboard/pages/` (Streamlit's convention — filename prefix controls sidebar order).

| Page | File | Purpose |
|---|---|---|
| Home | `app.py` | API connectivity check, navigation overview |
| Ingest | `pages/0_Ingest.py` | Upload CSV/transcript, paste manual text, trigger Reddit sync |
| Search | `pages/1_Search.py` | Semantic search over everything ingested |
| Pain Points | `pages/2_Pain_Points.py` | Trend table, current vs. prior window |
| Feature Requests | `pages/3_Feature_Requests.py` | Same, for feature requests |
| Opportunities | `pages/4_Opportunities.py` | Ranked backlog + on-demand rescore |
| Reports | `pages/5_Weekly_Report.py` | View/generate weekly or monthly report, export HTML/PDF |
| Chat | `pages/6_Chat.py` | Research Copilot, chat UI with citations |

## Why it only talks to the API

`src/dashboard/api_client.py` is the single HTTP client (cached `httpx.Client` with the bearer
token attached). No dashboard page imports `src/database` — every read/write goes through the
same auth + rate-limiting + validation path as any other API client. This also means the
dashboard can be pointed at a remote deployment just by changing `API_BASE_URL`.

## No demo data

The dashboard shows exactly what's been ingested — there is no seed/sample data path. Empty
states on every page explicitly say so (e.g. "No opportunities scored yet") rather than showing
placeholder content.

## Running locally

```bash
make run-api          # terminal 1
make run-dashboard     # terminal 2 — Streamlit on :8501
```
