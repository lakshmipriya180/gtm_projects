import { esc, layout, sendEmail, TEAM_EMAIL } from "@/lib/mailer";

const SITE = (process.env.NEXT_PUBLIC_SITE_URL ?? "https://ouralink-funnel-hq.vercel.app").replace(/\/$/, "");

/**
 * Short "someone just did X" emails to the team inbox, so you don't have to keep the CRM open to notice activity.
 * Application emails already exist (src/lib/application-emails.ts) and are unaffected by this file.
 * Every call here is fire-and-forget from the caller's point of view: it never throws, and a failure here must
 * never break the visitor's save.
 */
async function notify(headline: string, lines: string[], contactId?: string | null) {
  if (!TEAM_EMAIL) return; // no inbox configured yet; nothing to send
  const link = contactId ? `${SITE}/crm/contacts/${contactId}` : `${SITE}/crm`;
  const html = layout(
    `<p style="margin:0 0 16px;">${esc(headline)}</p>` +
      lines.map((l) => `<p style="margin:0 0 8px;">${esc(l)}</p>`).join("") +
      `<p style="margin:20px 0 0;"><a href="${esc(link)}" style="display:inline-block;background:#652d90;color:#fff;text-decoration:none;padding:10px 18px;border-radius:999px;font-weight:600;">${contactId ? "Open their contact" : "Open the CRM"}</a></p>`,
  );
  const text = [headline, ...lines, link].join("\n");
  try {
    const result = await sendEmail({ to: TEAM_EMAIL, subject: headline, html, text });
    if (result !== "sent") console.warn(`Activity notification "${headline}": ${result}`);
  } catch (e) {
    console.error("Activity notification failed:", e instanceof Error ? e.message : e);
  }
}

export const notifyFreebieDownload = (p: { email: string; firstName: string; name: string; contactId?: string | null }) =>
  notify(`${p.firstName} downloaded ${p.name}`, [`${p.firstName} (${p.email}) just downloaded "${p.name}".`], p.contactId);

export const notifyQuizCompleted = (p: { email: string; firstName: string; result: string; contactId?: string | null }) =>
  notify(`${p.firstName} completed the mental load quiz`, [`${p.firstName} (${p.email}) got the result "${p.result}".`], p.contactId);

export const notifyFeedbackSubmitted = (p: { email?: string; firstName?: string; anonymous: boolean; rating: number | null; category: string | null; contactId?: string | null }) =>
  notify(
    p.anonymous ? "Anonymous feedback submitted" : `${p.firstName} sent product feedback`,
    [
      p.anonymous ? "Someone submitted feedback anonymously." : `${p.firstName} (${p.email}) submitted feedback.`,
      p.rating != null ? `Would recommend: ${p.rating}/10` : "",
      p.category ? `Category: ${p.category}` : "",
    ].filter(Boolean),
    p.anonymous ? null : p.contactId,
  );

export const notifyStorySubmitted = (p: { email: string; firstName: string; displayName: string | null; contactId?: string | null }) =>
  notify(`${p.firstName} shared a story`, [`${p.firstName} (${p.email}) submitted a story${p.displayName ? `, to be shown as "${p.displayName}"` : ""}.`], p.contactId);

export const notifyWaitlistJoined = (p: { email: string; firstName: string; variant?: string | null; source?: string | null; contactId?: string | null }) =>
  notify(`${p.firstName} joined the waitlist`, [`${p.firstName} (${p.email}) joined the waitlist${p.source ? ` from ${p.source}` : ""}${p.variant ? `, page variant ${p.variant}` : ""}.`], p.contactId);

export const notifyEmailConfirmed = (p: { email: string; firstName: string; contactId?: string | null }) =>
  notify(`${p.firstName} confirmed their email`, [`${p.firstName} (${p.email}) confirmed their email address.`], p.contactId);

export const notifySurveyCompleted = (p: { email: string; firstName: string; interest: string; contactId?: string | null }) =>
  notify(`${p.firstName} completed the waitlist survey`, [`${p.firstName} (${p.email}) finished the survey.`, `Open to testing the beta: ${p.interest}`], p.contactId);

export const notifyBetaCandidate = (p: { email: string; firstName: string; contactId?: string | null }) =>
  notify(`New beta candidate: ${p.firstName}`, [`${p.firstName} (${p.email}) is ready for the beta: confirmed, survey done, says yes to testing, and their partner is willing.`, "Send them your private join link when you're ready."], p.contactId);
