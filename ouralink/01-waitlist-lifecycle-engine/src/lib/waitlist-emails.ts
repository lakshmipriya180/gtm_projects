import { esc, layout, sendEmail, TEAM_EMAIL, type SendResult } from "@/lib/mailer";
import { SITE, confirmUrl, surveyUrl } from "@/lib/tokens";

export const button = (href: string, label: string) =>
  `<p style="margin:8px 0 22px;"><a href="${esc(href)}" style="display:inline-block;background:#652d90;color:#fff;text-decoration:none;padding:13px 24px;border-radius:999px;font-weight:600;">${esc(label)}</a></p>`;
export const p = (t: string) => `<p style="margin:0 0 16px;">${esc(t)}</p>`;
export const footer = (email: string) =>
  `<p style="margin:24px 0 0;font-size:13px;color:#5e554d;">You're getting this because you joined the Ouralink waitlist. <a href="${SITE}/unsubscribe?email=${encodeURIComponent(email)}" style="color:#5e554d;">Unsubscribe</a>.</p>`;
export const sign = `<p style="margin:24px 0 0;">Warmly,<br><strong>Lakshmi</strong><br><span style="color:#5e554d;">Founder, Ouralink</span></p>`;

export function send(to: string, subject: string, html: string, text: string, preheader: string): Promise<SendResult> {
  return sendEmail({ to, subject, html: layout(html, preheader), text, replyTo: TEAM_EMAIL || undefined, headers: { "List-Unsubscribe": `<${SITE}/unsubscribe?email=${encodeURIComponent(to)}>` } });
}

/** Email 1: welcome + confirm your email. Sent once per signup (repeat submissions within 12 hours send nothing). */
export function welcomeEmail(firstName: string, email: string, rawToken: string) {
  const name = firstName || "there";
  const link = confirmUrl(rawToken);
  const paras = [
    `Hi ${name},`,
    "Welcome, and thank you for joining the Ouralink waitlist. I'm Lakshmi, the founder.",
    "Ouralink is a shared family space for couples. So much of family life (the remembering, the planning, the following up) ends up in one person's head. I'm building Ouralink to make that invisible work visible, so you can share it, take ownership together, and feel more appreciated along the way.",
    "One quick thing: please confirm your email, so I know it's really you and you don't miss the next steps.",
  ];
  const next = ["You confirm your email.", "I'll ask you a few short questions about family life at home. That's how we decide what to build first.", "We invite small groups of families to try an early version. If you're one of them, I'll write to you personally."];
  const html =
    paras.map(p).join("") + button(link, "Confirm my email") +
    `<p style="margin:0 0 8px;font-weight:600;">What happens next</p><ol style="margin:0 0 16px;padding-left:20px;">${next.map((n) => `<li style="margin:0 0 6px;">${esc(n)}</li>`).join("")}</ol>` +
    p("No spam, and you can unsubscribe at any time. If you didn't sign up, just ignore this email.") + sign + footer(email);
  const text = [...paras, `Confirm my email: ${link}`, "What happens next:\n" + next.map((n, i) => `${i + 1}. ${n}`).join("\n"), "No spam, and you can unsubscribe at any time. If you didn't sign up, just ignore this email.", "Warmly,\nLakshmi\nFounder, Ouralink", `Unsubscribe: ${SITE}/unsubscribe?email=${encodeURIComponent(email)}`].join("\n\n");
  return { subject: `Welcome to Ouralink, ${name}. Please confirm your email`, html, text, preheader: "One click to confirm, then we'll tell you what's next." };
}
export const sendWelcomeEmail = (firstName: string, email: string, rawToken: string) => {
  const e = welcomeEmail(firstName, email, rawToken);
  return send(email, e.subject, e.html, e.text, e.preheader);
};

/** Email 2: thank you for confirming, and invite to the survey. */
export function confirmedEmail(firstName: string, email: string, rawToken: string) {
  const name = firstName || "there";
  const link = surveyUrl(rawToken);
  const paras = [
    `Hi ${name},`,
    "Thank you for confirming your email. You're officially on the Ouralink waitlist.",
    "Could you take two minutes to tell me about family life at your home? There are no right answers. What you share directly shapes what we build first, and who we invite to try it.",
  ];
  const html = paras.map(p).join("") + button(link, "Take the 2-minute survey") + p("Please don't include private details about your children.") + sign + footer(email);
  const text = [...paras, `Take the 2-minute survey: ${link}`, "Please don't include private details about your children.", "Warmly,\nLakshmi\nFounder, Ouralink", `Unsubscribe: ${SITE}/unsubscribe?email=${encodeURIComponent(email)}`].join("\n\n");
  return { subject: "You're confirmed. Could I ask you a small favour?", html, text, preheader: "A 2-minute survey that shapes what we build." };
}
export const sendConfirmedEmail = (firstName: string, email: string, rawToken: string) => {
  const e = confirmedEmail(firstName, email, rawToken);
  return send(email, e.subject, e.html, e.text, e.preheader);
};

/** Email 4: thank you for the survey, and what happens next. */
export function surveyThanksEmail(firstName: string, email: string) {
  const name = firstName || "there";
  const paras = [
    `Hi ${name},`,
    "Thank you for sharing. I read every answer myself, and what you've told me helps decide what Ouralink does first.",
    "Here's what happens next: we're inviting small groups of families to try an early version, free of charge. If you said you'd like to, and there's a good fit, I'll write to you personally with a private link. I can't promise a place, because we're starting small, but your voice is already shaping what we build.",
    "If there's anything you'd like to add, just reply to this email.",
  ];
  const html = paras.map(p).join("") + sign + footer(email);
  const text = [...paras, "Warmly,\nLakshmi\nFounder, Ouralink", `Unsubscribe: ${SITE}/unsubscribe?email=${encodeURIComponent(email)}`].join("\n\n");
  return { subject: `Thank you, ${name}`, html, text, preheader: "Your answers are already shaping Ouralink." };
}
export const sendSurveyThanksEmail = (firstName: string, email: string) => {
  const e = surveyThanksEmail(firstName, email);
  return send(email, e.subject, e.html, e.text, e.preheader);
};
