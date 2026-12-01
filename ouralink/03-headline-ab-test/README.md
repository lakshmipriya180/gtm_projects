# 03 · Headline A/B test on the waitlist page

- **A:** "Running a family shouldn't live in one person's head."
- **B:** "Build a family life that feels more connected, together."

| Variant A | Variant B | Variant B on iPhone 13 |
|---|---|---|
| ![A](screenshots/variant-a.png) | ![B](screenshots/variant-b.png) | ![B mobile](screenshots/variant-b-mobile.png) |

## How it works

1. **Assignment at the edge** ([`middleware.ts`](src/middleware.ts)):
   - **Split:** a new browser gets A or B 50/50 from a cryptographic random byte.
   - **Stickiness:** an httpOnly cookie keeps it for 90 days.
   - **No flicker:** the page reads the cookie on the same request, so there's no layout shift.
2. **Exposure:** once the page renders, the browser records one exposure per (experiment, anonymous visitor id). The first variant seen wins. No name, email or IP address is stored.
3. **QA links are excluded.** `?v=A` / `?v=B` force a headline for checking, and those views don't count. Signups from them carry no variant.
4. **Results** ([`sql/experiment.sql`](sql/experiment.sql)):
   - **Per variant:** unique visitors, first-time signups, confirmed and surveyed.
   - **Verdict:** a two-proportion z-test that says "too early to call" until each arm has 200 visitors and there are 20 signups in total.

## Stated limits

- One browser is one visitor, so the same person on a phone and a laptop counts twice.
- Visitors who block storage aren't counted.
- Confirmation and survey rates will be too small to compare for a while, so decide on signup rate first.

Verified live: 12 fresh browsers got both variants, each kept its variant on reload, and forced links recorded nothing. Test data was cleared and the experiment restarted from zero.
