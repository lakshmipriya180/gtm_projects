# Case study: Ouralink's waitlist-to-beta engine

## The situation

- 117 people had joined Ouralink's waitlist over 17 months through a website form. None had ever been emailed.
- Signups lived in a website database with no CRM, no attribution beyond the form name, and no record of consent.
- The founder had no way to see how many people were genuinely interested, what they needed, or which message worked.
- The goal was to turn the waitlist into a measurable pipeline (signup → confirmed → survey → beta candidate → invited → accepted → onboarded), and feed what people said back into the product roadmap.

## What I built

```mermaid
flowchart LR
  subgraph Acquisition
    W[ouralink.com] --> J["/join (headline A/B test)"]
    Q[Quiz and free guides] --> FHQ
    C[Community and partner links, UTM-tagged] --> Q
  end
  J --> FHQ[(Funnel HQ: Supabase Postgres)]
  FHQ -->|Email 1: welcome + confirm| E[Resend]
  E --> CF["/confirm/:token (button press only)"]
  CF -->|Email 2: survey invite| SV["/survey/:token"]
  SV -->|rule: confirmed + survey + yes to testing + partner willing| BC[Beta candidate]
  BC -->|founder sends private link| BI[Beta invited → accepted → onboarded]
  FHQ -->|daily cron| L[Lifecycle: re-permission, survey reminder, re-engagement]
  FHQ -->|daily one-way sync| H[HubSpot: 18 properties, 8 segments]
  FHQ --> D[Founder dashboard: funnel, breakdowns, stuck contacts, A/B results]
  FHQ -->|founder alerts| T[Team inbox]
```

1. **Preserved the original waitlist exactly.** I imported 121 raw rows into an untouched archive table, then deduplicated them into 117 contacts with their original signup dates and sources. A checksum verified that nothing changed. Two mistyped addresses were flagged for manual review, not "fixed" by guessing.
2. **Built a consent-safe signup flow** ([01](01-waitlist-lifecycle-engine)):
   - **Tokens:** confirmation tokens are stored only as hashes.
   - **Confirmation:** a page that confirms only when the person presses the button, so email security scanners can't confirm for them.
   - **Repeat signups:** a 12-hour guard stops repeat confirmation emails.
   - **Unsubscribe:** one-click unsubscribe on every email.
3. **Defined beta qualification as one SQL rule:** confirmed, survey completed, yes to testing, and partner willing. The founder gets an alert the moment someone qualifies.
4. **Wrote and automated the lifecycle emails:**
   - **Re-permission:** a one-time "still interested?" email to the original waitlist, which goes out 20 a day, once per person, and excludes flagged addresses, applicants and the founder.
   - **Follow-ups:** a 3-day survey reminder, and a 45-day re-engagement email that can't send until the founder writes one sentence of real progress.
   - **Safeguards:** every send is claimed in the database first, so nothing can go out twice. Across all sequences, no one gets more than one email a day.
5. **Mirrored everything to HubSpot** ([02](02-hubspot-crm-mirror)): 18 custom properties and 8 segments, from new and unconfirmed through to inactive. Batch upserts by email never create duplicates. Rejected addresses are recorded as permanent failures, not retried forever.
6. **Removed overlaps in the existing email journeys.** An "inactive" email would have hit the whole legacy list with "do nothing means yes" wording, so I made it manual. I also stopped nurture sequences for people already in the beta pipeline.
7. **Launched a headline A/B test** ([03](03-headline-ab-test)):
   - **Assignment:** a random 50/50 split at the edge, sticky for 90 days.
   - **Counting:** unique-visitor exposures, and QA links are excluded.
   - **Results:** a two-proportion z-test that says "too early to call" until there's enough data.
8. **Built the founder dashboard** ([04](04-founder-funnel-dashboard)):
   - **Funnel:** six SQL views, with each person counted once at their furthest step.
   - **Breakdowns:** by source, campaign, variant, signup month and cohort.
   - **Survey insights:** counts only, never free text.
   - **Needs attention:** stuck-contact counts.
9. **Planned the first acquisition tests** ([05](05-gtm-playbooks/acquisition-channel-tests.md)): founder-led community posts and trusted-partner shares of the mental-load quiz. Each test has a hypothesis, UTM links, and keep-going and stop criteria.

## Results so far (honest status, 1 December 2026)

- **Live:**
  - **Funnel:** the signup, confirmation and survey flow.
  - **Alerts:** founder notifications.
  - **HubSpot:** the mirror, with 117 contacts and 8 segments.
  - **Measurement:** the dashboard and the A/B test.
  - **Tested end to end:** the survey reminder.
  - **Verified:** every path was checked with test addresses and rolled-back database tests, including the 20-a-day cap, no double sends, and exclusions.
- **Re-permission send started on 1 December 2026:**
  - **First batch:** 20 of 114 eligible people emailed, with 0 failures.
  - **Exclusions held:** after the send I checked who received it. None went to a non-waitlist contact, a flagged address, an applicant, the founder, or anyone without consent.
  - **The rest:** about 20 a day, so the full list will be reached in about 6 days.
  - **Deliverability:** SPF and DKIM are verified in Resend, and the founder has added a DMARC record.
- **Waiting on responses:** confirmation rate, survey completion and beta candidates will be added here as people respond, whatever the numbers turn out to be.
- **Not yet:** acquisition tests, a winner for the A/B test, and the survey-driven feedback loop all need traffic and answers first.

## What I'd point a hiring manager to

- [`lifecycle.ts`](01-waitlist-lifecycle-engine/src/lib/lifecycle.ts): claim, send, then mark. Database-enforced idempotency in about 50 lines.
- [`middleware.ts`](03-headline-ab-test/src/middleware.ts): flicker-free experiment assignment at the edge.
- [`sql/funnel-views.sql`](04-founder-funnel-dashboard/sql/funnel-views.sql): a person-level funnel that can't double count.
- [`hubspot.ts`](02-hubspot-crm-mirror/src/lib/hubspot.ts): schema-as-code for CRM properties and segments.
