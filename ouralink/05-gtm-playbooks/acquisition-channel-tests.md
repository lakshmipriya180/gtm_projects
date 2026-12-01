# Acquisition channel tests (first round, December 2026)

**Status:** plan, not started. Written before any survey answers exist, so the channels are chosen from the competitor and research work in `ouralink-audit-2026-11.md`. Revisit once 20+ surveys are in (CRM → Waitlist → "What people told us") and swap a channel if the answers point elsewhere.

**Why these two:** Ouralink's opening is the *invisible* work: noticing, planning, owning. People don't search for a fix to a problem they haven't named, so the first channels have to name it for them, where couples already talk about it. Both tests cost £0 and use assets that already exist: the mental-load quiz, the free guide and the `/join` page with the headline experiment.

## Test 1: founder-led posts in communities where the mental load is already discussed

- **Where:** Reddit (r/Parenting, r/Mommit, r/daddit, r/EQUALRELATIONSHIPS, r/Marriage), LinkedIn (founder story), and one or two parenting Facebook groups you're already a member of. Read each community's rules first; several ban self-promotion, and there the post shares the quiz or guide, not the product.
- **What:** 3 posts a week for 2 weeks. Each one names one concrete invisible task ("someone notices the shoes are too small") and offers the free quiz as a way to see it at home.
- **Hypothesis:** naming the invisible work in the reader's own words gets quiz completions, and quiz-takers join the waitlist at a higher rate than cold visitors.
- **Links** (one per platform, so the funnel view can split them):
  - `https://ouralink-funnel-hq.vercel.app/quiz?utm_source=reddit&utm_medium=community&utm_campaign=ml_test1`
  - `https://ouralink-funnel-hq.vercel.app/quiz?utm_source=linkedin&utm_medium=founder_post&utm_campaign=ml_test1`
  - `https://ouralink-funnel-hq.vercel.app/quiz?utm_source=facebook&utm_medium=community&utm_campaign=ml_test1`
- **Measure:** visits, quiz completions, waitlist joins and confirmations by source (CRM → Analytics and CRM → Waitlist → Campaign).
- **Keep going if:** at least 30 quiz completions and 10 new waitlist joins from the 2 weeks. **Stop if:** fewer than 5 joins, or posts get removed for promotion.

## Test 2: partners who already teach shared ownership

- **Who:** 10 hand-picked people whose audience is couples with young children: Fair Play facilitators, couples therapists and coaches, and parenting newsletter writers.
- **Offer:** the mental-load quiz as a free tool for their audience, with their own link so they can see how many people used it. No affiliate fee at this stage.
- **Hypothesis:** an endorsement from someone couples already trust converts better than founder posts, and brings people who are more likely to want a beta place.
- **Link pattern:** `https://ouralink-funnel-hq.vercel.app/quiz?utm_source=<partner-name>&utm_medium=partner&utm_campaign=ml_test2`
- **Measure:** replies out of 10 asks, partners who share it, and joins, confirmations and beta candidates per partner.
- **Keep going if:** 2+ partners share it and their visitors confirm at a higher rate than Test 1's. **Stop if:** no shares after 2 follow-ups.

## Before either test starts

1. ouralink.com's waitlist buttons should point to `https://ouralink-funnel-hq.vercel.app/join`, so visitors enter the headline experiment and the new lifecycle. This needs a Lovable change.
2. Add the DMARC record in Namecheap, so the emails these signups trigger land in inboxes.
3. Every outreach message is written and sent by you. Nothing here sends automatically.
