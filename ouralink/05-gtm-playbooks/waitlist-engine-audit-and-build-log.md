# Ouralink Waitlist Lifecycle & Activation Engine: Phase 1 Infrastructure Audit

29 November 2026. Read-only audit: no production data, settings or code were changed.

**Status labels:** ✅ Working · 🟡 Partially working · ❌ Missing · 🔧 Needs fixing · ♻️ Should be replaced

---

## 1. Summary

1. **The original waitlist is safe, but it's smaller than 150 and it isn't where new signups go.**
   - It lives in the Ouralink website's own Supabase project ("Lakshmi_priya"), in `cta_submissions`.
   - It holds **121 rows = 117 unique people**, signed up between **23 Jun 2025 and 14 Sep 2026**.
   - Since September, the website's CTAs point to Funnel HQ, a separate system. So the two lists have never been joined.
   - **The missing ~35 to reach "150+" are somewhere I can't see yet** (see §8, question 1).
2. **None of the original 117 ever got a welcome or confirmation email.** The website's email system was first used on 14 Sep 2026. All 117 signed up before that, and the email log shows a single confirmation ever sent.
3. **Nobody has ever confirmed their email.** Neither system has a "confirm your email" step. The most important activation stage in your funnel doesn't exist yet.
4. **HubSpot is connected but empty.** It holds 2 contacts, both HubSpot's sample records. The connection also lacks the permissions to create properties, lists or reports.
5. **No Make or n8n is connected to this workspace.** Automation today is Vercel Cron + Supabase functions inside Funnel HQ, and it works and is tested.
6. **⚠️ Risk to fix first:** the website database runs a weekly job (`send-newsletter-weekly`, Tuesdays 04:30 UTC) that would email **all 117 waitlist contacts**:
   - with **no unsubscribe link**;
   - ignoring the unsubscribe and suppression lists.
   - One newsletter from 18 June is still queued. If that job starts working, the June email goes to everyone at once.

---

## 2. What exists today

### 2.1 Systems map

```mermaid
flowchart LR
  subgraph Lovable["ouralink.com (Lovable)"]
    H[Homepage / articles]
    NL[Newsletter form on articles]
  end
  subgraph SB1["Supabase: Lakshmi_priya (website DB)"]
    CTA[(cta_submissions<br/>117 unique, 2025-06 → 2026-09)]
    ESL[(email_send_log: 6 rows)]
    CRON[[cron: send-newsletter-weekly]]
  end
  subgraph FHQ["Funnel HQ (Next.js on Vercel)"]
    Forms[Tester / founding / freebie / quiz / feedback / story forms]
    CRM[CRM at /crm]
    JCRON[[Vercel cron: daily journey emails, OFF]]
  end
  subgraph SB2["Supabase: Funnel HQ"]
    C[(contacts: 1)]
    A[(contact_activities)]
    AP[(applications: 2)]
    JS[(journey_sends)]
  end
  R[Resend: ouralink.com verified]
  K[Kit: list + tags]
  HS[HubSpot: empty]
  P[(Supabase: "Auralink selfcare app": PAUSED, not inspected)]

  H -- "Join / Apply / Quiz links" --> Forms
  NL --> CTA
  Forms --> C & A & AP
  Forms --> R
  Forms --> K
  JCRON --> R
  CRON -. would email all 117, no unsubscribe .-> R
```

### 2.2 Component status

| # | Component | What I found | Status |
|---|---|---|---|
| 1 | **Website** (ouralink.com) | Lovable (Vite/React SPA, Lovable hosting). All main CTAs link to Funnel HQ pages. Articles have a newsletter form that still writes to the **website DB**, not Funnel HQ (1 signup on 19 Nov). | 🟡 |
| 2 | **Original waitlist form** | The homepage "waitlist_section" form wrote to `cta_submissions`. Last waitlist signup was 14 Sep 2026. It no longer appears to be the main CTA. | 🟡 (data intact, flow retired) |
| 3 | **Original waitlist data** | 121 rows, 117 unique, 3 duplicated emails. Fields: name, email, `cta_type`, `source_page` (`/` = 89, `landing` = 31), `created_at`, and `additional_data` (user agent, IP and a timestamp for 90 rows; a free-text "location" such as "Chennai" for 31). **No UTM, campaign, referrer or survey answers.** | ✅ preserved · ❌ attribution is thin |
| 4 | **Website DB security** | RLS on for every table. The public can only insert; admins read. Supabase security advisor: 0 issues. Stores the browser's **user agent** per signup (the "IP" field only ever holds the text `client-side`, so no IP addresses are stored). | ✅ / 🔧 privacy note |
| 5 | **Website email pipeline** | Edge functions `send-transactional-email`, `handle-email-unsubscribe`, `handle-email-suppression`, `send-newsletter` (Resend). Used only on 14 Sep 2026: 1 confirmation and 2 admin notifications sent, 3 left "pending". | 🔧 (this is the original "Apply to Test / confirmation" failure) |
| 6 | **Weekly newsletter cron** | Active. Sends queued newsletters to every waitlist row. No unsubscribe link, no suppression check, no idempotency per recipient. | 🔧 **pause now** |
| 7 | **Funnel HQ app** | Next.js 15 on Vercel. Forms for tester and founding applications, freebies, quiz, feedback and stories, plus unsubscribe. CRM with contacts, activities, applications, journeys, analytics, lead magnets. All tested live on 19–28 Nov. | ✅ |
| 8 | **Funnel HQ database** | `contacts` already has *first-touch* attribution that never gets overwritten (`original_source`, `first_landing_page`, `first_utm`, `created_at`) plus latest-touch fields; normalised unique emails; `contact_activities` (an event log); applications with statuses; quiz responses; feedback; stories; `journey_sends`. RLS is admin-only; public writes go through locked-down functions. | ✅ (strong base; holds **1 real contact**) |
| 9 | **Email sending** (Funnel HQ) | Resend, with ouralink.com verified (DKIM/SPF/MX). Instant emails for application confirmation, freebie and quiz result, plus team notifications for every signup type. | ✅ |
| 10 | **Email journeys** (Funnel HQ) | 18 drafted emails in 5 journeys. Daily Vercel cron. At most 1 email per person per day, respects unsubscribes, never sends to anyone twice. Tested live. **Switched OFF.** | ✅ built · 🟡 not live |
| 11 | **Email confirmation (double opt-in)** | Doesn't exist anywhere. Funnel HQ treats submitting the form as consent. Kit double opt-in was turned off on 17 Nov. | ❌ |
| 12 | **Waitlist survey** ("tell us your family-life challenges") | No standalone survey. The nearest things are the quiz (10 cards, result, % share) and the application form questions ("biggest challenge", "current tools"). | ❌ (pieces exist) |
| 13 | **Kit** | Every Funnel HQ signup is synced with tags. Subscriber count unknown: this environment can't reach Kit's API. No Kit automations (blocked by plan). | 🟡 duplicate of the CRM's job |
| 14 | **HubSpot** | Portal <hubspot-portal-id>. 2 sample contacts. Connector permissions missing for queries, properties and lists. No sync code exists. | ❌ |
| 15 | **Make / n8n** | Not connected; no workflows found. | ❌ (and not needed, see §5) |
| 16 | **Analytics** | Funnel HQ: own page views, UTM capture, CRM analytics page with counts. No funnel views, no conversion rates by stage. Lovable site: no analytics found besides Lovable's own. | 🟡 |
| 17 | **A/B testing** | None. | ❌ |
| 18 | **Beta access** (app.ouralink.com) | Exists, but this environment's network rules block it, so it isn't inspected. No link between "invited" in the CRM and an actual account. | ❌ |
| 19 | **Paused Supabase project** "Auralink selfcare app" (Jun 2025) | Paused, so it can't be read without restoring it. It may hold early signups. | ❓ |
| 20 | **Founding-family feedback loop** | Feedback table, story table and CRM pages exist. No tagging of pain points or feature requests, and no roadmap view. | 🟡 |

### 2.3 The original "Apply to Test" / confirmation problem: root cause

1. **Before 14 Sep 2026:** the website saved signups but had **no email system at all**, so nobody got a confirmation (117 people).
2. **14 Sep 2026:** an email queue was added to the website DB. Half its messages stayed "pending" and were never delivered.
3. **Nov 2026:** "Apply to Test" moved to Funnel HQ, which saved the application but sent nothing.
4. **19 Nov 2026:** Funnel HQ application emails were fixed through Resend and verified live (`confirmation_email = sent`, `team_notification = sent`).

**What's still missing** is a *confirmation of the email address* (double opt-in), which is a different thing from a "we got your application" receipt.

---

## 3. Your three priorities against what exists

| Priority | Today | Gap |
|---|---|---|
| **1. Keep the original waitlist's attribution** | 117 people with original date and page (`/` vs `landing`); 31 with a self-typed location. No UTM, campaign or survey data was ever collected. | Copy them into Funnel HQ **with their original signup date and source**, keeping an untouched archive of the raw rows. Find the other ~35 and any survey answers (§8). Be honest in reporting: for most of the 117, the only known source is "website, organic". |
| **2. Track activation, not email opens** | Events exist for signup, application, quiz, feedback and invite. No "confirmed", no "survey completed", no "beta joined" link. | Add a confirmation step, a short waitlist survey, explicit beta stages, and SQL views that count each stage once per person. |
| **3. Founding-family feedback loop** | Feedback and stories are saved and the team is notified. | Tag every feedback item with pain point and feature request, roll them up in a roadmap view, and link feedback to beta cohort. |

---

## 4. Architecture decision: the simplest thing that meets the brief

**Recommendation: make Funnel HQ's Supabase the single source of truth, and don't add Make or n8n.**

1. **Database: extend Funnel HQ's existing tables rather than creating `waitlist_contacts`.**
   - `contacts` already *is* the waitlist table, with normalised unique emails and first-touch attribution that is never overwritten.
   - `contact_activities` already *is* `lifecycle_events`.
   - A second, parallel set of tables would create the same split-data problem the website DB has today.
   - We add only what's missing: confirmation fields, a survey table, a legacy-import archive, beta stages and A/B variant.
2. **Automation: keep it inside Funnel HQ** (server code + Vercel Cron + database functions). It already runs the journeys with duplicate protection, and it's version-controlled and tested.
   - Make or n8n would add a third place for logic to break, more credentials to manage, and a monthly bill, without doing anything the existing setup can't.
   - If you want a visual workflow tool for the portfolio, we can add one later as a mirror of the reporting, not as the critical path.
3. **CRM: HubSpot (free) as a one-way mirror for segments and a friendly contact view.**
   - Funnel HQ pushes each contact and their lifecycle properties to HubSpot after every change.
   - HubSpot never writes back. That avoids sync conflicts and keeps consent in one place.
4. **Email delivery: Resend through Funnel HQ, which is already verified and working.**
   - HubSpot's free marketing email has tight limits and branding.
   - This keeps one sender and one unsubscribe list.
5. **Kit:** recommend **retiring** it once HubSpot is mirroring. Keeping three contact lists (Funnel HQ, Kit, HubSpot) is how unsubscribes get lost. Until then it keeps receiving tags, which is harmless.
6. **A/B test:** run it on a Funnel HQ landing page (`/join`) that we control fully, with the homepage button linking there.
   - Testing on the Lovable homepage needs Lovable credits and its own tracking, and the CTA already leaves the site for Funnel HQ anyway.
7. **Website DB: freeze and archive.**
   - Pause the newsletter cron.
   - Point the article newsletter form at Funnel HQ.
   - Keep the database untouched as the original record.

```mermaid
flowchart LR
  Site[ouralink.com] -->|CTA links| Join[Funnel HQ /join<br/>A/B variant A or B]
  Join --> Act[Server action:<br/>validate, normalise,<br/>UTM + variant]
  Act --> DB[(Funnel HQ Supabase<br/>contacts · events · survey)]
  Act --> Mail[Resend]
  Mail -->|confirm link| Conf[/confirm/token/]
  Conf --> DB
  DB --> Survey[/survey/] --> DB
  DB --> Sync[HubSpot sync<br/>one-way, idempotent] --> HS[HubSpot<br/>properties + lists]
  Cron[[Vercel cron daily]] --> DB
  Cron --> Mail
  Cron -->|stuck-contact summary| Founder[Founder inbox]
  DB --> Views[(SQL funnel views)] --> Dash[CRM dashboard]
  Legacy[(Website DB<br/>117 legacy, read-only)] -.one-time import with<br/>original dates.-> DB
```

**Funnel stages** (counted once per person, from events, never from email opens):

`Signed up → Email confirmed → Survey completed → Beta interest → Beta invited → Beta accepted → Beta onboarded`

---

## 5. Gaps and technical debt

| Severity | Item |
|---|---|
| 🔴 | Website newsletter cron can mass-email 117 people with no unsubscribe link (CAN-SPAM/GDPR risk). |
| 🔴 | No email confirmation anywhere. Activation can't be measured, and list quality is unknown. |
| 🔴 | The waitlist is split across 2 databases, plus Kit and possibly a paused project. |
| 🟠 | The 117 legacy contacts never received any email since signing up. The first email they get should re-permission them ("still interested?"), not pitch them. |
| 🟠 | The article newsletter form on ouralink.com still writes to the old DB. |
| 🟠 | HubSpot connector lacks the needed permissions. |
| 🟡 | The website DB stores the browser user agent per signup (no real IP addresses). Low risk; mention it in the privacy policy if the form stays in use. |
| 🟡 | Kit duplicates the contact list. Unsubscribes in Kit don't flow back to Funnel HQ. |
| 🟡 | No A/B framework. |
| 🟡 | The website DB also hosts unrelated app functions (`generate-meal-plan`, `send-push`) and 9 app logins. It's shared with the product, so we must treat it as read-only. |

---

## 6. Implementation sequence (each phase verified before the next)

| Phase | What | Changes production? | Complexity |
|---|---|---|---|
| **0. Safety** | Pause the website newsletter cron. Point the article newsletter form at Funnel HQ (Lovable prompt). | Yes: cron pause (reversible) | Low |
| **1a. Legacy import** | Read-only export → new `legacy_waitlist_import` archive table in Funnel HQ → create contacts **with original signup date and source** (`source = legacy_website_waitlist`, page `/` or `landing`, location kept). Never touches the old DB. Dry run and counts reviewed with you first. | Adds rows (no deletes) | Low–Med |
| **1b. Find the rest** | Restore the paused project read-only, or import your Kit/other export, then reconcile duplicates (flag conflicts, don't auto-merge). | Depends on your answer | Low |
| **2. Schema additions** | `contacts`: `email_confirmed_at`, `beta_status`, `ab_variant`, `hubspot_contact_id`. New `waitlist_survey_responses` (JSONB answers). New event types: `email_confirmed`, `survey_completed`, `beta_invite_accepted`, `beta_onboarded`. Additive only. | Additive migration | Low |
| **3. Confirmation + survey** | Signed confirm link in the welcome email → `/confirm` → event. A 6-question survey (challenge, current tools, features wanted, beta willingness, optional family structure). | New pages | Med |
| **4. Lifecycle emails** | Rewrite the 7 emails in the brief onto the existing journey engine (welcome+confirm, confirmed→survey, survey reminder, survey thanks, beta invite, beta onboarding, re-engagement). Separate re-permission email for the legacy 117. | Emails go live only when you switch them on | Med |
| **5. HubSpot mirror** | Contact properties + 8 active lists (A–H). Sync after each change, retried by the daily cron. Duplicate-safe by email. | Writes to HubSpot | Med |
| **6. Funnel SQL views + dashboard** | Stage counts, rates with stated denominators, drop-off, source, campaign, variant, pain points, feature demand, weekly/monthly trends. | Read-only views | Med |
| **7. A/B test** | `/join` with variants A and B, sticky assignment, one exposure per visitor, variant saved on the contact. Primary metric: confirmed signups per unique visitor. | New page | Med |
| **8. Feedback loop** | Pain-point and feature tags on feedback and survey, roadmap view, beta cohort link. | Additive | Low–Med |
| **9. QA** | The 15 scenarios from the brief, run with test addresses, results recorded, test data removed. | Test rows, cleaned up | Med |
| **10. Docs** | Architecture, runbook, Loom script, portfolio case study (measured vs projected kept separate). | No | Low |

---

## 7. Build tracker

| Component | Status |
|---|---|
| Funnel HQ forms, CRM, Resend, team notifications | ✅ Built and tested |
| Journey engine (cron, dedupe, unsubscribe) | ✅ Built and tested · OFF · "inactive" journey also turned off so legacy contacts can't receive it before their re-permission email |
| Kit | ✅ Retired 29 Nov (key unlinked from Funnel HQ; Kit account untouched) |
| Quiz/freebie next steps, privacy contact | ✅ Done |
| Infrastructure audit | ✅ This document |
| Newsletter cron pause | ✅ Done 29 Nov (`active = false`, reversible) |
| Legacy waitlist import | ✅ Done 29 Nov: 121 rows archived (fingerprint matches source), 116 contacts created with original dates, 1 existing contact tagged, 121 `waitlist_joined` events at original times |
| Missing ~35 contacts / survey answers | ✅ Resolved: founder confirmed there are no other contacts; the real waitlist is 117 |
| Email confirmation | ✅ Done 29 Nov: confirms only when the button is pressed (scanner-proof), tokens stored hashed, 12-hour repeat-send guard, tested live |
| Waitlist survey | ✅ Done 29 Nov: 6 questions + optional family fields; candidate rule = confirmed + survey + yes to testing + partner yes; tested live |
| 7 lifecycle emails | ⏳ Pending |
| HubSpot mirror | ✅ Done 29 Nov: 18 Ouralink properties, 8 dynamic segments (A–H), 117 contacts synced with original signup dates; segment sizes A=117, B=117, G=115; 1 contact (mistyped email) held back; daily sync + idempotent upsert by email |
| Funnel SQL views + dashboard | ⏳ Pending |
| A/B experiment | ⏳ Pending |
| Feedback loop tagging | ⏳ Pending |
| Beta onboarding access steps | ✅ Decided: founder sends a private join link personally after the application |
| QA, docs, Loom script, case study | ⏳ Pending |

---

## 8. What I need from you

1. **Where are the other ~35 waitlist contacts, and any survey answers?** Likely candidates:
   - the paused "Auralink selfcare app" Supabase project;
   - a Google Form or Sheet, Typeform or Tally;
   - Mailchimp;
   - the old Base44 app;
   - a Kit export.

   Tell me which, or say "restore the paused project" and I'll restore it and read it without changing anything.
2. **Approve pausing the website newsletter cron.** It's reversible, and nothing is deleted.
3. **Approve the legacy import plan (1a).** I'll show you a dry-run count first.
4. **HubSpot access:** create a **Private App** in HubSpot (Settings → Integrations → Private Apps) with these scopes:
   - `crm.objects.contacts.read/write`
   - `crm.schemas.contacts.read/write`
   - `crm.lists.read/write`

   Then add its token in Vercel as `HUBSPOT_PRIVATE_APP_TOKEN`. I never see the value.
5. **Kit:** keep it or retire it? I recommend retiring it.
6. **Beta access:** how does an invited family actually get into the app (app.ouralink.com sign-up link? an invite code?). This is needed for the onboarding email.
7. **Beta selection criteria** for "Beta Candidate". My default suggestion: confirmed + survey done + said yes to testing + partner willing.


### Update: 29 November 2026 (Phases 2, 3 and 5 complete)
- **Phase 2 schema (additive only):** `contacts` gained email-confirmed, survey-completed, beta interest/status, A/B variant and HubSpot fields; new `waitlist_survey_responses`, `email_confirmations` (hashed tokens), `legacy_waitlist_import`; 7 new lifecycle event types; one stage function (`fhq_private.waitlist_stage`) used by HubSpot sync and reports.
- **Phase 3 (live):** `/join` (A/B copy built in; random assignment comes with the experiment), `/confirm/<token>`, `/survey/<token>`; welcome, confirmed and survey-thanks emails; founder alerts for join, confirmation, survey and new beta candidates.
- **Phase 5 (live):** HubSpot one-way mirror (see tracker).
- **Tested live with Resend test addresses (all passed):** invalid email, empty form, double click, repeat signup (one contact, one token, variant kept), form submit does **not** confirm, opening the link does **not** confirm, button press confirms once, second confirm = "already", incomplete survey, survey resubmission, bad token, unsubscribe then re-join (no email), mobile layout. Every lifecycle event was recorded exactly once. Test data deleted.
- **Data-quality flags for you:** two legacy emails look mistyped and are tagged `email_needs_review` (never emailed, never auto-edited): `...@gmail.con` and `...@gamil.com`.
- **Still to do:** Phase 4 remaining emails (survey reminder, re-engagement, beta invitation/onboarding templates) and the one-time re-permission email to the 115 legacy contacts (needs your approval before anything is sent); Phase 6 funnel views/dashboard; Phase 7 A/B test; Phase 8 feedback loop; Phase 9 QA; Phase 10 docs.
