# 01 · Waitlist lifecycle engine

The full path from signup to beta, with consent and idempotency built into the database.

## Screenshots (live site)

| Waitlist page | Inline validation | Mental-load quiz (lead magnet) |
|---|---|---|
| ![Waitlist page](screenshots/join-page.png) | ![Validation](screenshots/join-validation.png) | ![Quiz](screenshots/quiz.png) |

## Flow

| Step | Page / job | Email | Guard |
|---|---|---|---|
| Join | `/join` | 1: welcome + confirm | Repeat signups within 12 hours send nothing; unsubscribed people are never emailed |
| Confirm | `/confirm/:token` | 2: survey invite | Confirms only on button press (scanner-proof); token stored as a SHA-256 hash |
| Survey | `/survey/:token` | 4: thank you | Required fields validated; becomes a beta candidate only if confirmed + survey + yes to testing + partner willing |
| Re-permission | daily cron | "Still interested?" | Original waitlist only, 20 a day, once per person; excludes flagged emails, applicants and the founder |
| Survey reminder | daily cron | 3 | 3 days after confirming, once |
| Re-engagement | daily cron | 7 | 45 days after the last step, once; can't send until the founder writes one progress sentence |
| Beta invitation | CRM contact page | 5 | Founder pastes a private link; candidates only; once per person |

## Design decisions

- **Claim, send, mark.** `lifecycle_claim_due` inserts a row into `lifecycle_sends`, which is unique per (contact, email), before anything is sent. Retries and overlapping runs can't double send. See [`sql/lifecycle.sql`](sql/lifecycle.sql) and [`src/lib/lifecycle.ts`](src/lib/lifecycle.ts).
- **Cross-sequence pacing.** No one gets more than one email in 20 hours across the journey and lifecycle sequences.
- **Server-key guard.** The public site can only call these functions with a key whose hash matches a stored hash, so the database never trusts the browser.
- **Off by default.** Every automated send has a CRM switch that starts off, and the re-permission switch needs an explicit "I've read the wording" tick.
- **Placeholder guard.** A draft containing `[LIKE THIS]` refuses to send.

## Files

- `src/lib/lifecycle.ts`: runs the lifecycle emails that are due.
- `src/lib/lifecycle-emails.ts` and `src/lib/waitlist-emails.ts`: the email templates.
- `src/lib/tokens.ts`: hashed, single-purpose link tokens.
- `src/app/join`, `src/app/confirm`, `src/app/survey`: the public pages and server actions.
- `src/app/crm/...`: the founder's switches and beta panel.
- `vercel.json`: the two daily crons.
