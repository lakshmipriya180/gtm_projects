# GTM engineering projects

Go-to-market systems I've designed and built: the plumbing between "someone hears about the product" and "an active, paying customer", with every step measured.

Each project here is a working system running in production or ready to switch on, not a mock-up. Code is copied from private repositories, with credentials, project IDs and personal data removed.

## Ouralink

Ouralink is a shared family space for couples. It makes the invisible work of running a family (noticing, planning, following up) visible, so partners can share it and feel appreciated for it. When I started, it had a waitlist of 117 people who had never been emailed, no CRM, no attribution and no way to tell which messages worked.

**[Read the case study →](ouralink/README.md)**

| # | Project | What it does | Stack |
|---|---|---|---|
| 01 | [Waitlist lifecycle engine](ouralink/01-waitlist-lifecycle-engine) | Signup, double opt-in, survey, beta qualification and lifecycle emails, with idempotent sends and consent built in | Next.js, Supabase (Postgres, RLS, RPCs), Resend, Vercel Cron |
| 02 | [HubSpot CRM mirror](ouralink/02-hubspot-crm-mirror) | One-way sync of contacts, 18 custom properties and 8 lifecycle segments | HubSpot CRM API v3, batch upsert |
| 03 | [Headline A/B test](ouralink/03-headline-ab-test) | Random sticky assignment at the edge, unique-visitor exposures, significance check | Next.js middleware, Postgres |
| 04 | [Founder funnel dashboard](ouralink/04-founder-funnel-dashboard) | Person-level funnel, breakdowns by source, campaign, variant and cohort, and stuck-contact alerts | SQL views (security invoker), React Server Components |
| 05 | [GTM playbooks](ouralink/05-gtm-playbooks) | Website audit, competitor positioning, lifecycle email copy and acquisition channel tests | Research and copy |
| 06 | [Customer intelligence agents](ouralink/06-customer-intelligence-agents) | Multi-agent pipeline that turns raw feedback into scored product opportunities | Python, LangGraph, LiteLLM, pgvector, FastAPI, Streamlit |
| 07 | [Claude skills](ouralink/07-claude-skills) | Reusable AI agents for on-brand content, voice matching and build-in-public posts | Claude Agent Skills |

## How I work

- **Measure people, not opens.** Each funnel step is something a person did, such as pressing a confirm button or finishing a survey, and each person is counted once.
- **Never lose attribution.** The original signup date, source and campaign survive every import and sync.
- **Consent first.** Double opt-in with scanner-proof confirmation, one-click unsubscribe, no email to anyone who hasn't agreed, and re-permission before re-engaging old lists.
- **Idempotent automation.** Every send is claimed in the database before it goes out, so a retry or a double run can't email someone twice.
- **No invented results.** Where a system is built but not yet switched on, or has no data yet, the README says so.
