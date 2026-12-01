# Ouralink: website audit, funnel repair and conversion copy

November 2026. This covers www.ouralink.com (built in Lovable) and Funnel HQ (ouralink-funnel-hq.vercel.app), which handles every signup on the site.

**How to read the status labels**
- **Fixed and verified:** changed and tested with real submissions.
- **Fixed, not fully verified:** changed, but a final check needs something I don't have.
- **Blocked:** needs your account, credentials or approval.
- **Recommended:** on the Lovable site. I can't edit it from here, so section 8 has a ready-to-paste Lovable prompt.

---

## 1. Executive summary

**The site works mechanically. Its biggest risks are trust and positioning, not code.**

### Critical
1. **No confirmation email after applying.**
   - Root cause: the application form saved to the database and added a Kit tag, but no code anywhere sent an email. Kit only sends one when an automation is built for that tag, and none is.
   - Nobody on the team was notified either.
   - Status: **fixed in code and verified locally.** Live sending is **blocked** until a Resend account and the ouralink.com DNS records are set up (section 7).
2. **The homepage shows statistics and testimonials that the real data does not support.** For example:
   - "2,847 husbands on the waitlist"
   - "8,412 school forms… picked up this week"
   - "4,203 'She Noticed' stickers earned"
   - "63% of wives say he 'finally gets it'"
   - "500 spots · 247 already claimed"
   - Five quoted "What wives are saying" reviews.

   The CRM, which receives every signup from the site, holds 2 applications. The founding offer in Funnel HQ is 25 places, not 500.
   - Unless these numbers come from somewhere I can't see, they read as invented.
   - The FTC rule on fake reviews and testimonials (in force since 21 October 2024) allows civil penalties per violation. ([FTC announcement](https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials))
   - It also breaks your own rule: never invent testimonials, results or numbers.
   - **Recommendation: remove them before driving any more traffic.**
3. **The security claims can't be backed up by anything published.**
   - The claims are "Bank-grade encryption" and "never used to train AI models".
   - The privacy policy doesn't say either.
   - Keep only the claims you can point to evidence for (section 5 FAQ).

### Major conversion issues
4. **The positioning is gendered and casts one partner as the problem.**
   - Examples: "The app husbands are using to support their wives", "He took the mental load off her plate", "For wives… Invite him", "King behavior", "Husband of the week".
   - This contradicts your stated principles: inclusive, no blame, shared ownership, reciprocal appreciation.
   - It also excludes same-sex couples and households where he is the default parent. That is roughly half of anyone who might share the link.
5. **Appreciation is framed as a transaction.**
   - Examples: "she sends him a sticker", "a hundred points… the subscription is on us".
   - That makes appreciation one-directional and earned through chores, which you explicitly want to avoid.
6. **The offer is inconsistent across pages.**
   - Founding size: 500 vs 25.
   - What the button promises: "waitlist" vs "founding member" vs "test".
   - Discount: "50% off" vs a fixed $5.99/$12.99.
   - "You'll get a confirmation" on /founder-story, which wasn't true until this fix.
   - People notice when the same promise changes between pages.
7. **Three different calls to action compete in the hero:** quiz, test, and founding member. The visitor has to choose before they understand the product.

### Minor issues
8. **Broken tracking script.** The Lovable site still loads a tracking script that calls a deleted Base44 app (`superagent-…base44.app/functions/ouralinkFunnelTrack`). Every page view fires a request that goes nowhere. Remove it.
9. **Missing pages return HTTP 200.** They show a "404" message, but search engines are told the page exists.
10. **The page title is off-message.** "Ouralink – Your Family Wellness Companion" doesn't match the positioning.
11. **Resubmitting created duplicate applications.** **Fixed and verified.**

---

## 2. Funnel audit

```
Visit www.ouralink.com → understand problem → understand Ouralink → trust → CTA → Funnel HQ form → success screen → confirmation email → next steps
```

| Stage | Visitor expects | What happened | Leak / risk | Status |
|---|---|---|---|---|
| Land on home | "Is this for us?" | Hero speaks only to husbands supporting wives | Anyone else leaves; some women read it as condescending | Recommended (copy below) |
| Understand problem | Recognition | Strong ideas ("invisible work doesn't get done, it gets carried") buried under gamification | Problem framing is diluted | Recommended |
| Understand product | What it does | Mostly stickers, points and badges | Reads like a chore game, not a family workspace | Recommended |
| Trust | Honest proof | Large live-looking numbers and named-style quotes for a pre-launch product | Sceptical visitors and regulators | **Critical**, recommended removal |
| CTA | One clear next step | 3–4 different CTAs; "waitlist", "founding", "test" used loosely | Decision friction | Recommended |
| Form | Short, clear | 10 questions, all clear, with good validation | Fine. Mobile works. | Verified |
| Submit twice | No mess | Created a second application | CRM noise | **Fixed and verified** |
| Success screen | Reassurance + next step | Generic "Thank you" | Mild | **Fixed and verified** (your copy) |
| Confirmation email | Email within a minute | **Nothing sent** | Applicant thinks it failed and may not apply again | **Fixed in code; blocked on Resend + DNS** |
| Team notified | Team knows to act | Nothing | Slow responses lose testers | **Fixed in code; blocked on Resend** |
| Next steps | Clear timeline | "We'll be in touch" | OK | Verified |

---

## 3. Competitor research

Sources are listed at the end of this section. Prices change often, and several sources are affiliate or competitor blogs: treat the figures as indicative.

| Product | Target audience | Main promise | Core features | Emotional benefit | Positioning gap |
|---|---|---|---|---|---|
| **Cozi** | Busy parents | One place for the family schedule | Shared calendar, shopping and to-do lists, meals; Gold ≈ $39/yr | "We're organised" | Coordinates *what*, never *who carries it*. Reviews complain about ads, the free calendar window being cut, sync bugs and a dated UI. |
| **FamilyWall** | Families | A private family hub | Calendar, lists, location (Premium ≈ $4.99/mo) | Safety, togetherness | A hub for information, not for ownership |
| **Maple** | Parents (often mums) | A free all-in-one family assistant | AI meal plans, grocery lists, scheduling | Relief | AI does the tasks, but who notices and owns them stays unchanged |
| **Ohai.ai** (Care.com founder) | Parents and caregivers | An AI household assistant ("O") that carries the mental load | Calendar, reminders, meal planning, booking, via text and web | Being taken care of | Outsources the load to an assistant instead of sharing it between partners; privacy concerns noted |
| **Tody / Sweepy** | Households and roommates | Fair, visible cleaning | Effort-weighted chores, schedules | "We're even" | Cleaning only; measures doing, not thinking |
| **Nipto / Flatastic** | Couples, roommates | Split chores; a game | Points, chore rotation, shared costs | Fairness, fun | Points-for-chores feels like scorekeeping; built for roommates |
| **Fair Play** (Eve Rodsky) + apps like FairShift | Couples | Whole-task ownership ("conception, planning, execution") | 100-card deck, book-based | Fairness, reclaiming time | The method is powerful but heavy: a book plus a card ritual, with little day-to-day software |
| **Paired / Lasting / Agapé** | Couples | Relationship connection | Daily questions, therapist-built courses (Paired ≈ $12.99/mo) | Closeness | About feelings, not the logistics that erode them |

### Answers

1. **Where it's crowded:** shared calendars, shopping lists, chore trackers and AI assistants that do tasks for you.
2. **Overused language:**
   - "All-in-one"
   - "Stay organised"
   - "Never miss a thing"
   - "Command centre"
   - "AI-powered"
   - "Effortless"
3. **What people still struggle with** (Daminger's research, *American Sociological Review* 2019):
   - Couples can split physical chores roughly evenly while the cognitive work of anticipating, noticing, deciding and monitoring stays with one person. In her study, women did more of it in 26 of 32 different-sex couples.
   - Tools that track tasks don't touch this.
4. **Underserved:**
   - Whole ownership, meaning noticing through to finishing, between two partners, in everyday software rather than a book.
   - Feeling appreciated for invisible effort. No organiser does this; couples apps do appreciation but not logistics.
5. **Ouralink's opening:** the only product at the intersection of the family workspace (Cozi), whole-task ownership (Fair Play) and mutual appreciation (couples apps).

   **Proposed line:** *"Ouralink helps couples share the invisible work of running a family, and feel more appreciated while doing it."*
6. **Don't compete on:**
   - The best calendar
   - The most AI
   - Location tracking
   - Chore points
   - Relationship therapy

   Integrate or keep these light. Win on visibility, ownership and appreciation.

### Sources
- [FTC final rule on fake reviews (Aug 2024)](https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials)
- [Daminger, "The Cognitive Dimension of Household Labor" (Harvard)](https://inequality.hks.harvard.edu/publications/cognitive-dimension-household-labor)
- [Radcliffe: The unseen inequity of cognitive labor](https://www.radcliffe.harvard.edu/news-and-ideas/the-unseen-inequity-of-cognitive-labor)
- [UW–Madison: how invisible labor affects relationships](https://ls.wisc.edu/news/how-invisible-labor-affects-relationships)
- [Maple on the App Store](https://apps.apple.com/us/app/-/id1551070188)
- [Axios on Ohai.ai](https://www.axios.com/2024/01/22/ohai-ai-virtual-assistant-startup-sheila-lirio-marcelo-care)
- [Partnership on AI: can AI apps carry the mental load?](https://partnershiponai.org/can-ai-apps-help-carry-the-mental-load-for-moms/)
- [Cozi user feedback analysis](https://kimola.com/reports/explore-in-depth-user-feedback-analysis-on-cozi-family-organizer-app-store-us-148390)
- [Cozi on Trustpilot](https://nz.trustpilot.com/review/cozi.com)
- [Family calendar roundup 2026](https://blog.mailfence.com/best-family-calendar-app/)
- [Nipto on the App Store](https://apps.apple.com/us/app/id1504877473)
- [Flatastic on the App Store](https://apps.apple.com/us/app/id840810742)
- [Chore apps roundup](https://www.itechguides.com/best/chore-apps/)
- [GMA on Fair Play](https://www.goodmorningamerica.com/family/story/mom-author-creates-rules-card-game-divide-household-66107574)
- [Lasting review](https://www.choosingtherapy.com/lasting-app-review/)
- [Couples apps 2026](https://habi.app/insights/best-couple-apps/)
- [Resend pricing](https://www.resend.com/pricing.md)

---

## 4. Hero options and recommendation

| # | Headline | Strength | Risk |
|---|---|---|---|
| **A (recommended)** | **Running a family takes two. So should the mental load.** | Names the problem and the fix in nine words. Inclusive, no villain, memorable. | Needs the subhead to explain "mental load" |
| B | Share the work of family life. Feel more appreciated along the way. | Leads with the emotional differentiator | Softer; could be any app |
| C | Less mental load. More shared ownership. More appreciation. | Clear list of outcomes | Reads like a feature list; no hook |
| D | The family to-do list lives in someone's head. Let's give it a home you can both see. | Very relatable | Long |

**Why A:**
- It speaks to both partners at once: the one carrying the load feels seen, and the other is invited in rather than blamed.
- It sits clearly outside the calendar and to-do category.

---

## 5. Final website copy (www.ouralink.com)

Only features already described on your live site or present in the earlier app are used. Before publishing, **confirm each item marked ⚑ exists in the current app.**

### Hero
- **Eyebrow:** A shared family workspace for couples
- **H1:** Running a family takes two. So should the mental load.
- **Subhead:** From remembering appointments and planning meals to keeping up with everything in between, Ouralink helps couples make the invisible work of family life visible, take ownership together and appreciate each other's everyday effort.
- **Primary CTA:** Apply to test Ouralink → `https://ouralink-funnel-hq.vercel.app/platform-testers`
- **Secondary CTA:** See how it works → `#how-it-works`
- **Under the buttons:** Free private test · for couples running a home together · takes 3 minutes to apply
- **Third, quieter link:** Not sure where you stand? Take the 2-minute mental load reflection → `/quiz`

### Problem: "It's not always the task that's exhausting"
**H2:** It's not always the task that's exhausting. It's everything that goes into remembering it.

Noticing the school form. Knowing the dentist is due. Deciding what's for dinner on Thursday. Keeping track of the bill, the birthday, the refill, and the thing that has to happen before the other thing.

Even when you both pitch in, one of you often ends up holding the whole list in your head: noticing, remembering, planning, reminding, following up. It's not that anyone doesn't care. It's that this work is invisible, and **invisible work doesn't get shared. It gets carried.**

### Solution: "Make the invisible visible"
**H2:** Make the invisible visible. Then share it.

Ouralink gives your family's responsibilities a home you can both see, so the list stops living in one person's head.

1. **Put it all on one shared plate.** The appointments, forms, meals, bills and recurring jobs, in one calm place you both open.
2. **Take ownership together.** Pick up whole responsibilities, start to finish, so nobody has to assign, remind or follow up.
3. **Notice each other.** When someone picks something up, the other can say so. Small, optional, and it goes both ways.

### How it works (`#how-it-works`)
1. **Add what's on your family's plate.** Start with what's already in your head this week.
2. **Decide who owns what.** Owning means the whole thing, including remembering it, not just doing it when asked.
3. **See what needs attention.** Both of you can see what's coming, what's covered and what isn't.
4. **Say thanks when it matters.** Appreciation is built in, optional and mutual.

### Features (benefit-first)
| Feature | Copy |
|---|---|
| Shared responsibilities | **Know what's on your family's plate.** Every recurring responsibility in one place you can both see, so nothing depends on one person's memory. |
| Ownership | **Own it, start to finish.** Take a whole job, like the dentist, school forms or Saturday's party, so the other person can genuinely let it go. |
| Family calendar ⚑ | **See the week before it arrives.** Appointments and plans alongside the responsibilities behind them. |
| Meal planning ⚑ | **Answer "what's for dinner?" once a week, not every night.** Plan meals together and share the thinking, not just the cooking. |
| Family inbox ⚑ | **Get it out of your head.** Drop a thought the moment you notice it, and decide later who owns it. |
| Bills and recurring admin ⚑ | **Stop being the family's memory.** Renewals, bills and recurring admin stay visible, so they don't silently fall to one person. |
| Appreciation | **Feel seen for what you already do.** Send a quick note or sticker when your partner picks something up. Optional, mutual and never a scoreboard. |

### Appreciation section
**H2:** Sometimes it's not about doing more. It's about feeling seen for what you already do.

So much of family life happens quietly: the booking nobody noticed, the form signed before the deadline, the gift remembered in time. Ouralink makes that effort visible and gives you a small, easy way to say "I noticed."

It's optional, and it goes both ways. Nobody earns affection through chores here. It's simply easier to feel like a team when the effort is seen.

> **Recommendation:** reframe or drop "100 points and the month is on us". Tying money to chores contradicts this section. If you keep points, present them as a light, shared family goal, never as one partner rewarding the other.

### Trust and privacy (keep only what you can verify)
- Your family space is visible only to the people you invite.
- We don't sell your data or use your family details for advertising.
- Built for adults: please don't add private details about your children.
- Read our [privacy policy](https://ouralink-funnel-hq.vercel.app/privacy).

*(Add "encrypted in transit and at rest" only once your engineer confirms it. Supabase does encrypt at rest by default, but confirm the app's setup. Drop "bank-grade". Add "never used to train AI" only if it is written into the privacy policy.)*

### Social proof (honest version, until you have real testimonials)
**H2:** Built with the first families, not for them.

We're inviting a small group of couples to test Ouralink and tell us the truth. What they find confusing, missing or useful decides what we build next.

*(When testers give written permission, add real quotes with first name or initials. Never invent or edit them.)*

### Founding families
**H2:** Help build a lighter way to run family life together.

We're inviting **25** founding families to shape Ouralink with us: try it free, tell us what your family needs, and keep a founding price for as long as you stay.

- Founding price, locked in for as long as you stay
- Early access to new features, and a real say in what comes next
- A direct line to the founders, and a real reply

**CTA:** Apply for a founding place

*(Show the live "places left" number only from the CRM. Funnel HQ's /founding-members page already does this.)*

### FAQ
**What is Ouralink?**
A shared family workspace for couples. It makes the invisible work of running a home visible (the remembering, planning and following up), so you can share ownership of it and appreciate each other's effort.

**Who is it for?**
Any two adults running a home together, with or without kids, married or not, in any family set-up.

**Isn't this just another shared to-do list?**
No. A to-do list tracks tasks someone has already thought of. Ouralink is built around the thinking: noticing what needs to happen, and who owns it from start to finish.

**How is it different from a shared calendar?**
A calendar shows *when* things happen. Ouralink shows *what* your family is responsible for and *who* is carrying it, including the things that never make it onto a calendar.

**Can both partners use it?**
Yes, it's designed for two. You each have your own view of the same family space.

**Do both of us need to join?**
It works best with both of you, but one person can start, add what's on their plate and invite their partner when ready.

**How does it help with the mental load?**
It moves the list out of one person's head into a place you both see, and it makes ownership explicit. When something is owned, the other person can genuinely stop thinking about it.

**Can we organise appointments and family responsibilities?** ⚑
Yes. Add appointments, recurring jobs and one-off tasks, and decide who owns each.

**How does appreciation work?**
When your partner picks something up, you can send a quick note or sticker. It's optional, it goes both ways, and it isn't a score.

**Is my family's information private?**
Your family space is visible only to the people you invite. We don't sell your data or use it for advertising. See our privacy policy for the details.

**How do I get started?**
Apply to join the free private test. It takes about three minutes, and we invite couples in small groups.

### Footer tagline
Ouralink: a shared space for the invisible work of family life.

*(This replaces "The app for husbands who carry more, and the wives who notice.")*

### Page title and meta description
- **Title:** Ouralink: share the invisible work of running a family
- **Description:** A shared family workspace for couples. Make the mental load visible, take ownership together, and feel more appreciated along the way.

### /for-wives page
**Recommendation:** retire it, or replace it with a gender-neutral "Carrying most of it?" page.
- **H1:** Carrying most of it? You shouldn't have to project-manage your own family.
- **CTA:** "Send this to your partner" (a share link to the homepage).

---

## 6. Funnel HQ copy (implemented and live on the preview)

- **/platform-testers H1:** Running a family takes two. So should the mental load. *(Full page rewritten: problem, what Ouralink does, what you get, fit, and the form.)*
- **Primary CTA:** Apply to test Ouralink · micro-copy "Takes about 3 minutes · free · no card needed"
- **Success screen (testers):** *You're on your way to trying Ouralink!* Thank you for your interest in making family life feel a little lighter. We've received your application and will be in touch with the next steps soon.
  - It then says "We've sent a confirmation to …" **only when the email really went out.** Otherwise it says "Your application is safely saved."
- **Success screen (founding):** *You're on your way to becoming a founding family!* (or *You're on the waiting list!* when full), with the same body.
- **Repeat applicants:** "We already had an application from you, so we've updated it with these answers. There's no need to apply again."
- **Applicant email:** subject "Your Ouralink application is in!", your copy, signed "Warmly, Team Ouralink", with Reply-To set to the team inbox.
- **Team email:** "New private test application: {first name}", with name, email and a button to the CRM. Full answers stay in the CRM.

---

## 7. Technical fixes

| What was broken | Root cause | Change | Files | Verified by |
|---|---|---|---|---|
| No applicant confirmation email | No sending code. Kit only sends via automations, and none exist. | Transactional mailer through Resend; applicant email sent after a successful save | `src/lib/mailer.ts`, `src/lib/application-emails.ts`, `src/app/apply-actions.ts` | Local run: email built, the send attempted, status recorded. Real delivery: **blocked (no Resend account)** |
| No team notification | Same | Team email to `TEAM_NOTIFY_EMAIL` | same | Same |
| A failed or unconfigured email was invisible | No record kept | New columns `confirmation_email` and `team_notification` (sent / not_configured / failed), shown as badges in CRM → Applications; a setup card in CRM → Emails | Migration `application_emails`; `crm/(app)/applications/page.tsx`; `crm/(app)/emails/page.tsx` | DB rows show `not_configured` and `failed: fetch failed` in the matching tests |
| Resubmitting duplicated applications | `submit_application` always inserted a new row | New `submit_application_v2` updates the unreviewed application and counts resubmissions; the old function is kept, nothing dropped | Migration `application_emails` | Double-click plus an upper-case resubmit gave **1 row, submit_count 2** |
| Generic success screen | Old copy | Your copy; heading focused for screen readers; honest email line | `src/components/ApplicationForm.tsx`, page files | Playwright |
| Dead tracking call on the Lovable site | Base44 app deleted | **Recommended:** remove the script in Lovable | Lovable | Seen failing in browser logs |

**Deliverability (SPF, DKIM, DMARC):**
- I couldn't check ouralink.com's DNS from here because lookups are blocked in this environment.
- When you add the domain in Resend, it gives you the SPF and DKIM records to add.
- Also add a DMARC record, starting with `v=DMARC1; p=none; rua=mailto:you@yourdomain` and tightening it later.
- Send from `hello@ouralink.com` (or similar) on the verified domain, never from a Gmail address.

---

## 8. Ready-to-paste Lovable prompt

> Update the Ouralink marketing site copy and remove unverifiable claims. Keep the existing design system, colours, fonts, logo, illustrations, layout patterns and mobile layout. Change words, not design.
>
> 1. Remove every statistic that isn't from real data: "2,847 husbands on the waitlist", "1,200+ school forms…", "63% of wives…", the "This week, husbands on Ouralink…" number grid, and "500 spots · 247 already claimed". Remove all quoted testimonials in "What wives are saying" and on /for-wives. Replace the testimonials section with: H2 "Built with the first families, not for them." Body: "We're inviting a small group of couples to test Ouralink and tell us the truth. What they find confusing, missing or useful decides what we build next." Button: "Apply to test Ouralink".
> 2. Replace the hero: eyebrow "A shared family workspace for couples"; H1 "Running a family takes two. So should the mental load."; subhead "From remembering appointments and planning meals to keeping up with everything in between, Ouralink helps couples make the invisible work of family life visible, take ownership together and appreciate each other's everyday effort."; primary button "Apply to test Ouralink" linking to https://ouralink-funnel-hq.vercel.app/platform-testers; secondary button "See how it works" scrolling to the how-it-works section; small text "Free private test · for couples running a home together · takes 3 minutes to apply"; small text link "Not sure where you stand? Take the 2-minute mental load reflection" to https://ouralink-funnel-hq.vercel.app/quiz. Remove the other hero buttons.
> 3. Make all copy gender-neutral: no "husbands/wives/he/she" framing, no "King behavior", "Husband of the week", "Lawn King". Use "you", "your partner", "both of you".
> 4. Rewrite "How it happens" as the 4 steps: "Add what's on your family's plate", "Decide who owns what", "See what needs attention", "Say thanks when it matters", using the copy in section 5 of the audit.
> 5. Replace the reward section with the appreciation section in section 5 of the audit. Remove "Hit 100 points in a month → that month's on us".
> 6. Trust section: keep only "Your family space is visible only to the people you invite", "We don't sell your data or use your family details for advertising", "Built for adults: please don't add private details about your children" and a privacy policy link. Remove "Bank-grade encryption" and "never used to train AI models".
> 7. Founding section: 25 founding families (not 500). Button "Apply for a founding place" linking to https://ouralink-funnel-hq.vercel.app/founding-members. Remove the claimed-spots counter.
> 8. Add the FAQ section from the audit.
> 9. Footer tagline: "Ouralink: a shared space for the invisible work of family life." Page title: "Ouralink: share the invisible work of running a family". Meta description: "A shared family workspace for couples. Make the mental load visible, take ownership together, and feel more appreciated along the way."
> 10. On /founder-story, rename "Join the waitlist" and "Get early access" to "Apply for a founding place". Change the FAQ answer "What happens after I join the waitlist?" to: "You'll get a confirmation email straight away. We invite founding families in small groups and will email you the next steps." Remove "50% off" (the founding price is shown on the application page).
> 11. Remove the script or code that calls `superagent-e87a53ce.base44.app/functions/ouralinkFunnelTrack` (that service no longer exists).
> 12. Replace /for-wives with a gender-neutral page: H1 "Carrying most of it? You shouldn't have to project-manage your own family." and a "Send this to your partner" share button. Or remove the page and its nav link.

The founder story itself is genuine and moving. Keep its structure. Changing "my husband" to "my partner" isn't required: it's your real story. Just keep the calls to action and the claims honest.

---

## 9. QA test matrix

Runs on 17 Nov 2026: local production build against the live Supabase database, plus live www.ouralink.com. Test submissions used reserved `qa+…@example.com` addresses, which cannot reach a real inbox.

| Test | Expected | Actual | Status |
|---|---|---|---|
| Homepage loads (ouralink.com) | Loads | Loads; one dead Base44 tracking request | Pass (minor issue) |
| Navigation (home + sub-pages) | Scrolls to sections | Works from home and sub-pages | Pass |
| Mobile menu | Opens, links work | Opens; all links present | Pass |
| Mobile layout (iPhone 13) | No sideways scroll | 0px overflow | Pass |
| Primary CTAs | Correct destination | All point to Funnel HQ pages | Pass |
| Founder story CTAs | Correct destination | → /founding-members (labels say "waitlist") | Pass (copy issue) |
| Resources "Read more" / download | Article opens / file downloads | Article opens; .docx downloads | Pass |
| Footer links | Work | Work | Pass |
| Unknown URL | 404 status | Page says 404 but returns HTTP 200 | Minor |
| Images have alt text | All | 7 of 7 | Pass |
| Tester page loads | New copy | Loads | **Fixed and verified** |
| Empty form | Blocked | Blocked by browser | Pass |
| Invalid email (server) | Rejected | "Please enter a valid email address." | Pass |
| Missing answer (server) | Rejected | "Please answer: …" | Pass |
| Values kept after an error | Kept | Kept | Pass |
| Valid submission | Saved + success | Saved; success screen with your copy | **Fixed and verified** |
| Double-click submit | One application | One row | Pass |
| Duplicate submission | No duplicate row; told so | Row updated (count 2); message shown | **Fixed and verified** |
| Database record | Saved | Saved, with email status | **Fixed and verified** |
| Confirmation email | Applicant receives it | Code path verified; real send not possible yet | **Blocked: Resend key + DNS** |
| Team notification | Team receives it | Same | **Blocked: Resend key + team inbox** |
| Email service down | Application still saved; no false promise | Saved in 0.8s; "safely saved" wording; status `failed: fetch failed` | **Fixed and verified** |
| Mobile submission | Works | Works | Pass |
| Success screen accessibility | Focus moves to the message | Heading focused | Pass |
| Preview deployment | Builds | Built and Ready on Vercel (this environment can't open preview URLs) | Fixed, not fully verified |
| FAQ expand/collapse (Lovable) | Works | No FAQ on the homepage yet (recommended) | N/A |

---

## 10. Outstanding: what needs you

1. **Approve the production deploy.**
   - The fix is on branch `fix/application-emails` and has a ready Vercel preview.
   - Merging to `main` puts it live. Nothing changes for visitors until you approve.
2. **Create a Resend account and verify ouralink.com** (free tier: 3,000 emails a month).
   - Add the DNS records Resend gives you wherever ouralink.com's DNS is managed (often the domain registrar, or Lovable's domain settings).
   - Add DMARC as well.
3. **Add three settings in Vercel** (Production and Preview), then redeploy:
   - `RESEND_API_KEY`
   - `EMAIL_FROM` (e.g. `Ouralink <hello@ouralink.com>`)
   - `TEAM_NOTIFY_EMAIL`

   The CRM → Emails page shows when these are set.
4. **Apply the Lovable changes** (section 8). The fake statistics and testimonials are the urgent part.
5. **Confirm the ⚑ features** exist in the current app before publishing their copy.
6. **Delete the test records** if you want a clean CRM. They are 4 contacts at `qa+…@example.com` from this audit, plus the temporary admin login `fhq-setup-temp@example.com` from the last session. I need your OK to delete them.

---

## 11. Final status (19 November 2026)

This section supersedes the "Status" and "Outstanding" columns above. Everything below was retested on the live sites on 19 Nov 2026. Test submissions used Resend's test address (`delivered@resend.dev`) and were deleted afterwards. The database holds only real data: 1 contact, 2 applications, 1 admin.

### Fixed and verified (live)
| Item | Evidence |
|---|---|
| Application confirmation email | Resend domain ouralink.com **verified**; live application recorded `confirmation_email = sent` |
| Team notification email | Recorded `team_notification = sent`; alerts go to team-inbox@example.com |
| Freebie delivery email (was missing: Kit automations unavailable on the plan) | Live signup: "We've also emailed a copy to …"; no send warnings in production logs |
| Quiz result email (new) | Live quiz completed; no send warnings in production logs |
| Duplicate applications | Resubmitting updates the existing application (`submit_count` 2) |
| Honest success screens | "Emailed" wording appears only when the email actually sent |
| Fake statistics, testimonials and claimed-spots counter | None found on any page (crawler check for all flagged phrases) |
| Unverifiable security claims ("bank-grade", "never trains AI") | Removed |
| Gendered positioning on the homepage, the replaced /for-wives page, the FAQ and the footer | Rewritten (Lovable) |
| Dead Base44 tracking call | Gone: no failed requests on any page |
| Social previews (homepage, resources, every article) | Crawlers get each page's own title, description and image; each tag appears once |
| Mental-load guide share image and share buttons | 1200×630 image live; 8 share options with correct campaign tags; "Copy link" works |
| Guide renamed "…to Your Partner" | No "husband" anywhere on the page, in its tags or in its JSON-LD |
| Privacy policy lists Resend | Updated 19 Nov 2026 |
| Funnel HQ home page heading | Now has a top-level heading |

### Regression matrix (live, desktop and iPhone 13)
| Test | Result |
|---|---|
| All 22 pages on both sites load (200) | Pass |
| Mobile: no horizontal scroll on any page | Pass (0px on all 22) |
| Images have alt text (decorative logo correctly empty) | Pass |
| Navigation + mobile menu | Pass |
| FAQ accordion (10 questions, desktop + mobile) | Pass |
| Homepage CTAs → tester page, quiz, founding page | Pass |
| Tester and founding applications: validation, success, duplicates, emails | Pass |
| Freebie signup + PDF link + email | Pass |
| Quiz: 10 cards → result → email | Pass |
| Feedback form | Pass |
| Story form | Pass |
| Unsubscribe | Pass |
| Empty-form blocking on all 5 forms | Pass |
| Funnel HQ unknown URL → 404 | Pass |
| ouralink.com unknown URL → 404 status | **Fail**: shows a 404 page but returns HTTP 200 (minor, SEO) |
| Outside citation links | Not verifiable from this environment (hosts blocked); see below |

### Still open: needs you
1. **Article bylines "Marcus" and "Priya"** (4 articles). If they aren't real people who wrote or approved those pieces, change them to "Lakshmi" or "Team Ouralink". Invented authors carry the same trust risk as invented testimonials.
2. **Citations that point at organisations' home pages** (5 older articles), e.g. "University of Minnesota longitudinal research" → `umn.edu`, "McKinsey (2024)" → `mckinsey.com`. Link each to the specific study, or remove the claim.
3. **Founder story headline** "Good husbands don't just help." Your story itself is personal and should stay as written. The headline is the one gendered line left in the site's main positioning; consider "Good partners don't just help."
4. **Confirm the ⚑ features** (calendar, meal planning, family inbox, bills) exist in the current app before the copy describing them goes up.
5. **DMARC record**: add a TXT record in Namecheap with host `_dmarc` and value `v=DMARC1; p=none; rua=mailto:team-inbox@example.com`. It protects ouralink.com from spoofing and helps inbox placement.
6. **ouralink.com 404 status**: see the Lovable prompt in chat (low priority).
7. **First real emails**: if they land in spam, mark them "Not spam". New sending domains build reputation over the first few weeks.

### Update: 19 November 2026 (evening)
- **Quiz results** all have a next step: Overloaded Household Manager and Default Parent → Invisible Work Map; Family Planner and Supporting Partner → Weekly Couple's Check-In; Shared Responsibility Team → Apply to test.
- **Freebies** have a next step: Weekly Check-In → the quiz; Invisible Work Map → Apply to test.
- **Follow-up email journeys** are now sent by Funnel HQ through Resend: a daily run at about 9am Eastern, at most one email per person per day, never to unsubscribed people, and freebie and quiz emails stop once someone applies. Placeholders are filled with Lakshmi and real links; drafts that still contain a `[PLACEHOLDER]` are never sent.
  - Verified live with a test address: the day-2 email sent, and a second run sent nothing more. The switch was then turned back **off**. Switch it on in CRM → Emails.
  - The tester journey stays off until `[ACCESS INSTRUCTIONS]` is written. The founding day-7 email is sent by hand.
- **Privacy contact**: team-inbox@example.com, shown on /privacy.
- **Unsubscribe links** in emails open the unsubscribe page with the address already filled in, and emails carry a List-Unsubscribe header.
