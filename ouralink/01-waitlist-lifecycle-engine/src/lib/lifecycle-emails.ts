import { esc } from "@/lib/mailer";
import { SITE, confirmUrl, surveyUrl } from "@/lib/tokens";
import { button, p, sign, footer, send } from "@/lib/waitlist-emails";

const unsub = (email: string) => `${SITE}/unsubscribe?email=${encodeURIComponent(email)}`;
const plain = (paras: string[], email: string, extra: string[] = []) =>
  [...paras, ...extra, "Warmly,\nLakshmi\nFounder, Ouralink", `Unsubscribe: ${unsub(email)}`].join("\n\n");

/** One-time "still interested?" email to the original waitlist. The button confirms the email and refreshes consent. */
export function repermissionEmail(firstName: string, email: string, rawToken: string, signedUpAt: string) {
  const name = firstName || "there";
  const when = new Date(signedUpAt).toLocaleDateString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
  const link = `${confirmUrl(rawToken)}?r=1`;
  const paras = [
    `Hi ${name},`,
    `You joined the Ouralink waitlist back in ${when}, and I haven't written to you since. That's on me. I wanted to have something real to show you first.`,
    "I'm Lakshmi, the founder. Ouralink is a shared family space for couples, built around one idea: the remembering, planning and following up of family life shouldn't live in one person's head.",
    "I'm now getting ready to invite a small first group of families to try it. Before I email you about anything else, I'd like to check you still want to hear from me.",
  ];
  const after = "If not, no problem at all. Do nothing and I won't email you again, or use the link below to unsubscribe straight away.";
  const html = paras.map(p).join("") + button(link, "Yes, keep me on the list") + p(after) + sign +
    `<p style="margin:24px 0 0;font-size:13px;color:#5e554d;">You're getting this because you joined the Ouralink waitlist in ${esc(when)}. <a href="${esc(unsub(email))}" style="color:#5e554d;">Unsubscribe</a>.</p>`;
  const text = plain(paras, email, [`Yes, keep me on the list: ${link}`, after]);
  return { subject: `Still want to hear from Ouralink, ${name}?`, html, text, preheader: "One click to stay on the list. Otherwise I won't email again." };
}
export const sendRepermissionEmail = (f: string, e: string, t: string, at: string) => { const m = repermissionEmail(f, e, t, at); return send(e, m.subject, m.html, m.text, m.preheader); };

/** Email 3: survey reminder, once, 3 days after confirming. */
export function surveyReminderEmail(firstName: string, email: string, rawToken: string) {
  const name = firstName || "there";
  const link = surveyUrl(rawToken);
  const paras = [
    `Hi ${name},`,
    "Thanks again for confirming your email. I haven't seen your answers yet, so here's the link in case the first email got buried.",
  ];
  const after = "Your answers decide what we build first, and who I invite to try it. If now isn't a good time, no worries, I won't keep nudging.";
  const html = paras.map(p).join("") + button(link, "Take the 2-minute survey") + p(after) + sign + footer(email);
  return { subject: "Two minutes for Ouralink?", html, text: plain(paras, email, [`Take the 2-minute survey: ${link}`, after]), preheader: "Your answers decide what we build first." };
}
export const sendSurveyReminderEmail = (f: string, e: string, t: string) => { const m = surveyReminderEmail(f, e, t); return send(e, m.subject, m.html, m.text, m.preheader); };

/** Email 7: re-engagement, once. `progress` is the founder's one honest sentence, written in the CRM. */
export function reengagementEmail(firstName: string, email: string, progress: string) {
  const name = firstName || "there";
  const paras = [
    `Hi ${name},`,
    `A short note to say Ouralink is still moving, and that your answers are part of why. ${progress.trim()}`,
    "If family life at home has changed since you joined (new baby, new job, a different pain point), I'd love to hear it. Just reply to this email, I read every one.",
    "If you'd rather not hear from us, you can unsubscribe below with no hard feelings.",
  ];
  const html = paras.map(p).join("") + sign + footer(email);
  return { subject: "A quick update from Ouralink", html, text: plain(paras, email), preheader: "Still moving, and your answers are part of why." };
}
export const sendReengagementEmail = (f: string, e: string, progress: string) => { const m = reengagementEmail(f, e, progress); return send(e, m.subject, m.html, m.text, m.preheader); };

/** Email 5: beta invitation, sent by the founder from the contact page with a private link. */
export function betaInvitationEmail(firstName: string, email: string, joinLink: string) {
  const name = firstName || "there";
  const paras = [
    `Hi ${name},`,
    "You told me you'd like to try Ouralink, and that your partner is open to it too, so I'd love to invite you both.",
    "This first group is small and free. In return I'm asking for honest feedback, including what's confusing or missing.",
    "Here's your private link to join:",
  ];
  const after = "It's for you and your partner only, please don't share it. Reply with any questions.";
  const html = paras.map(p).join("") + button(joinLink, "Join the first families") + p(after) + sign + footer(email);
  return { subject: `${name}, would you like to try Ouralink early?`, html, text: plain(paras, email, [joinLink, after]), preheader: "A private invitation for you and your partner." };
}
export const sendBetaInvitationEmail = (f: string, e: string, link: string) => { const m = betaInvitationEmail(f, e, link); return send(e, m.subject, m.html, m.text, m.preheader); };
