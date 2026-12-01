# Phase 4 email drafts (for approval, nothing is built or sent yet)

All emails: plain, from Lakshmi, reply-to the team inbox, one-click unsubscribe link and List-Unsubscribe header, no tracking pixels (we measure confirmations and survey completions, not opens). Anyone unsubscribed, flagged `email_needs_review`, or already past that step is skipped. Each email is sent at most once per person (unique per contact + email).

---

## R. Re-permission: "still interested?" (one-time, the original waitlist)

- **Who:** original waitlist contacts who are not confirmed, not unsubscribed, not flagged `email_needs_review`. Currently **116** people (this includes your own address and one real tester applicant; I'd exclude both, leaving about 114).
- **Trigger:** manual only. A single "Send" button in the CRM that shows the recipient count first. Sent in batches of 20 per day so any problem shows early.
- **Success metric:** % who press "Yes, keep me on the list" (this also records confirmation and fresh consent). Non-responders get nothing more from this email and are marked inactive after 30 days, never deleted.
- **Duplicate prevention:** one send per contact, ever.

**Subject:** Still want to hear from Ouralink, {name}?

> Hi {name},
>
> You joined the Ouralink waitlist back in {month year}, and I haven't written to you since. That's on me. I wanted to have something real to show you first.
>
> I'm Lakshmi, the founder. Ouralink is a shared family space for couples, built around one idea: the remembering, planning and following up of family life shouldn't live in one person's head.
>
> I'm now getting ready to invite a small first group of families to try it. Before I email you about anything else, I'd like to check you still want to hear from me.
>
> **[Yes, keep me on the list]**
>
> If not, no problem at all. Do nothing and I won't email you again, or use the link below to unsubscribe straight away.
>
> Warmly,
> Lakshmi
> Founder, Ouralink

Footer: "You're getting this because you joined the Ouralink waitlist on {date}. Unsubscribe."

On press: page confirms the email, email 2 (survey invite) follows as normal.

---

## Email 3: survey reminder

- **Trigger:** confirmed, survey not completed, 3 days after confirmation.
- **Exclusions:** unsubscribed, survey completed, already sent. One reminder only.
- **Success metric:** survey completion rate within 7 days.

**Subject:** Two minutes for Ouralink?

> Hi {name},
>
> Thanks again for confirming your email. I haven't seen your answers yet, so here's the link in case the first email got buried.
>
> **[Take the 2-minute survey]**
>
> Your answers decide what we build first, and who I invite to try it. If now isn't a good time, no worries, I won't keep nudging.
>
> Warmly,
> Lakshmi

---

## Email 7: re-engagement

- **Trigger:** confirmed or surveyed, no beta invitation, and 45 days since their last step.
- **Exclusions:** unsubscribed, beta invited/accepted/onboarded, already sent. Once only.
- **Success metric:** replies and clicks; if no response in 30 days the contact is marked inactive (segment G), not deleted.

**Subject:** A quick update from Ouralink

> Hi {name},
>
> A short note to say Ouralink is still moving, and that your answers are part of why. [One honest sentence on progress, written by you before sending.]
>
> If family life at home has changed since you joined (new baby, new job, a different pain point), I'd love to hear it. Just reply to this email, I read every one.
>
> If you'd rather not hear from us, you can unsubscribe below with no hard feelings.
>
> Warmly,
> Lakshmi

The progress sentence is a deliberate placeholder: the sender refuses to send while `[LIKE THIS]` markers remain.

---

## Email 5: beta invitation (you send it, one person at a time)

- **Trigger:** manual, from the contact page, for beta candidates only (confirmed + survey + yes to testing + partner willing).
- **You paste the private join link** (per your decision 6). Sets `beta_status = invited`.
- **Success metric:** invited → accepted.

**Subject:** {name}, would you like to try Ouralink early?

> Hi {name},
>
> You told me you'd like to try Ouralink, and that your partner is open to it too, so I'd love to invite you both.
>
> This first group is small and free. In return I'm asking for honest feedback, including what's confusing or missing.
>
> Here's your private link to join: **[JOIN LINK]**
>
> It's for you and your partner only, please don't share it. Reply with any questions.
>
> Warmly,
> Lakshmi

---

## Email 6: beta onboarding (superseded)

> Superseded: the existing tester sequence (CRM → Emails, D) already covers onboarding, so no separate Email 6 will be built. Its day-0 text was updated to offer a resend of the private link. The old "inactive" journey email is now manual only; the re-permission email above replaces it.

- **Trigger:** manual, once you mark the contact `accepted`. Sets nothing itself; `onboarded` is set when you mark them active.

**Subject:** You're in. Here's how to get started

> Hi {name},
>
> Welcome to the first Ouralink families. Three things to do this week:
>
> 1. Both of you sign in and add your family.
> 2. Add one task you usually carry alone, and hand it over.
> 3. Tell me what felt clumsy. Reply here or use the feedback button.
>
> I'll check in after a week. Thank you for trusting us this early.
>
> Warmly,
> Lakshmi

---

## What I will build once you approve the wording

1. `lifecycle_sends` table (unique per contact + email key) and claim function, so no email can send twice.
2. A daily lifecycle cron for emails 3 and 7, **off by default** until you switch it on.
3. CRM buttons: "Send re-permission email" (count shown, batch of 20/day), "Send beta invitation" (paste link), "Send onboarding".
4. A stuck-contact summary in your weekly email.

---

## Build status (29 Nov 2026)

Built and deployed, **everything off by default**: `lifecycle_sends` log (unique per person and email), `lifecycle_claim_due` / `lifecycle_mark`, `src/lib/lifecycle*.ts`, CRM → Emails → "Waitlist emails" card, beta panel on the contact page, `?r=1` wording on the confirm page. The daily run shares the existing journeys cron (Hobby plan allows two crons).

Tested: claim logic rolled back in the database (off = 0, on = exactly 20, second call same day = 0, never your own address, flagged addresses or non-waitlist contacts; 114 eligible); live survey reminder to a throwaway test address (sent, one link created); test data deleted afterwards. Not yet tested live: the beta invitation button (needs a signed-in CRM session) and the re-permission email itself (deliberately not sent to anyone).
