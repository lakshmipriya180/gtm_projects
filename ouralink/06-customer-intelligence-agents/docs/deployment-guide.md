# Deployment Guide

## Current status

Not yet deployed anywhere — this platform runs locally today (`docker/docker-compose.yml` for
Postgres, `uvicorn`/`streamlit` directly for the app). This doc describes the intended path when
it's ready to deploy, matching the existing Ouralink infra conventions.

## Target: Railway

- `docker/Dockerfile` builds one image; `CMD` runs the FastAPI app bound to `0.0.0.0:$PORT`
  (Railway injects `$PORT` — never hardcode a port, never manually set `PORT` in Railway
  variables, matching the lesson from the existing Node services' 502 incidents).
- The Streamlit dashboard would deploy as a second Railway service from the same image, with
  `CMD` overridden to `streamlit run src/dashboard/app.py --server.port $PORT --server.address 0.0.0.0`.
- Scheduled jobs (Reddit sync, weekly/monthly reports, opportunity rescoring) belong on
  **Railway's built-in cron**, not in-process `APScheduler` (ties triggers to app uptime, breaks
  on redeploy/multi-instance) and not GitHub Actions scheduled workflows (15+ minute drift,
  blurs CI infra with runtime triggers). Point Railway cron at `scripts/run_pipeline.py` /
  `scripts/generate_report.py` directly, or at the equivalent API routes.

## Weekly report email (Railway cron)

`scripts/generate_and_email_report.py` runs the reporting graph and emails the result via SMTP
(`src/reports/emailer.py`) — this is the script Railway cron should call for a genuinely
unattended "every Monday at 10am" delivery. Claude Code's own scheduling (`CronCreate`) cannot
do this: those jobs are session-scoped, cap out at 7 days, and only fire while a chat session is
idle — not a substitute for a real cron trigger on a deployed service.

**Gmail SMTP setup** (default; any SMTP provider works by changing `SMTP_HOST`/`SMTP_PORT`):
1. The sending Google account needs 2-Step Verification enabled.
2. Generate an app password at https://myaccount.google.com/apppasswords (name it something
   like "Ouralink PIP reports").
3. Set these Railway environment variables:
   - `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`
   - `SMTP_USERNAME=` the sending Gmail address
   - `SMTP_PASSWORD=` the generated app password (not the account's login password)
   - `SMTP_FROM_EMAIL=` same as `SMTP_USERNAME` for Gmail
   - `REPORT_RECIPIENT_EMAIL=` where the report should land — can be the same Gmail account or
     a different one

**Railway cron configuration**: create a cron-triggered service (or a scheduled job on the
existing service, depending on Railway's current cron UI) with:
- Schedule: `0 10 * * 1` (10:00 every Monday, in Railway's configured timezone — set the
  project/service timezone explicitly, don't assume UTC)
- Command: `python scripts/generate_and_email_report.py --type weekly`
- Same environment/secrets as the main API service (it needs `DATABASE_URL`, the LLM key, and
  the SMTP settings above)

`send_report_email` raises `EmailNotConfigured` loudly (not a silent skip) if any required SMTP
setting is missing — a cron job that fails to send should be visible in Railway's logs, not a
report that quietly never arrives.

## Database: Supabase migration path

The platform currently runs against a plain local Postgres (Docker Compose) rather than the
existing Ouralink Supabase project, deliberately — see
`docs/adr/0003-local-postgres-deferred-supabase.md`. When ready:

1. Provision a **new, separate** Supabase project (not the `ouralink_2` one — different data
   domain, see `docs/security.md`).
2. Enable the `vector` extension (Supabase supports pgvector natively).
3. Point `DATABASE_URL` at the Supabase connection string.
4. Run `alembic upgrade head` against it — the schema is identical, this is a connection-string
   change, not a rewrite.

## Secrets in production

Every value in `.env.example` becomes a Railway environment variable. `ANTHROPIC_API_KEY`/
`OPENAI_API_KEY` never touch the client (there is no client — this is an internal
API+dashboard, not a mobile/web app shipping a bundle), consistent with the existing Ouralink
rule that these keys live only in the backend service's environment.

## Monitoring in production

See `docs/monitoring.md` — LangSmith tracing (`LANGSMITH_TRACING=true`) and structured JSON
logs (`structlog`) are wired up; Prometheus/Grafana/OpenTelemetry are documented as the next
step, not yet instrumented.
