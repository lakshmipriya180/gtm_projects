# ADR 0003: Local Postgres for now, Supabase migration deferred

## Status
Accepted

## Context
The existing Ouralink infrastructure has one Supabase project (`ouralink_2`, ref
`<supabase-project-ref>`) for the family-coordination app's data — profiles, family members,
meal plans, points ledgers, etc. This platform's data (Reddit posts, customer feedback,
interview transcripts, extracted pain points/opportunities) is a different domain entirely:
product/customer research data, not family/child data.

Provisioning a new Supabase project is a real cloud-cost/org decision, not something to do
silently mid-build.

## Decision
Run against a plain local Postgres (`docker/docker-compose.yml`, `pgvector/pgvector:pg16`) for
MVP. Do **not** reuse the `ouralink_2` Supabase project — mixing customer-research data into the
same project as family/child data would blur two different privacy postures and RLS policies
that should stay independently reasoned-about.

`DATABASE_URL` is a plain Postgres connection string (`src/config/settings.py`), with no
Supabase-specific code anywhere in `src/database/` — SQLAlchemy + Alembic + pgvector all work
identically against Supabase's managed Postgres. Migrating later is a connection-string change,
not a rewrite.

## Consequences
- No new cloud resource or cost was introduced by this build.
- The eventual move to Supabase (see `docs/deployment-guide.md`) requires: provisioning a new,
  separate Supabase project, enabling the `vector` extension, pointing `DATABASE_URL` at it,
  and running `alembic upgrade head`.
- Until that migration happens, this platform has no managed backups, auth, or realtime
  features — acceptable for local-only MVP use, not for a production internal tool serving
  multiple people. Revisit before broader internal rollout.
