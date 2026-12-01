# 02 · HubSpot CRM mirror

A one-way, daily mirror of the Postgres source of truth into HubSpot, so the founder can segment and report in a familiar CRM without HubSpot ever becoming a second, conflicting copy of the data.

- **Schema as code.** `ensureSchema()` creates the property group and 18 custom properties on first run, then leaves them alone. They cover original signup date and source, campaign, medium, landing variant, stage, confirmed, survey completed, beta interest and status, pain point, features wanted, family structure, consent and unsubscribe.
- **Segments A–H:**
  - New and unconfirmed
  - Confirmed with no survey
  - Survey done
  - Beta candidate
  - Beta active
  - Original waitlist
  - Inactive
  - Unsubscribed
- **No duplicates.** Batch upsert by email (`/crm/v3/objects/contacts/batch/upsert`, `idProperty=email`). If a batch fails it falls back to one contact at a time, and `INVALID_EMAIL` is recorded as a permanent failure, not retried forever.
- **Claim and mark.** The cron claims up to 300 changed contacts a run (`hubspot_claim_pending`), then marks each one synced or failed. The last run's status is shown in the CRM.
- **HubSpot never emails anyone.** All email goes through the main system, so consent lives in one place.

Verified live: 117 contacts mirrored with their original dates, and segment sizes matched the source database.
