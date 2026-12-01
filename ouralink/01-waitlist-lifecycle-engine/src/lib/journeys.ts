import { esc, layout, sendEmail, TEAM_EMAIL, type SendResult } from "@/lib/mailer";

const SITE = (process.env.NEXT_PUBLIC_SITE_URL ?? "https://ouralink-funnel-hq.vercel.app").replace(/\/$/, "");

/** Any "[LIKE THIS]" left in a draft means it isn't finished, so it must never be sent. */
export const PLACEHOLDER = /\[[A-Z][A-Z0-9 :'-]{2,}\]/;

export { JOURNEY_NAMES } from "@/lib/journey-names";

const FIRST_NAME = /\{\{\s*subscriber\.first_name[^}]*\}\}/g;

function linkify(escaped: string) {
  return escaped.replace(/https?:\/\/[^\s<]+[^\s<.,;:!?)]/g, (u) => `<a href="${u}" style="color:#652d90;">${u}</a>`);
}

/** Turns a plain-text journey draft into the email that is sent. */
export function renderJourneyEmail(p: { email: string; firstName: string | null; subject: string; body: string }) {
  const name = (p.firstName ?? "").trim() || "there";
  const body = p.body.replace(FIRST_NAME, name).trim();
  const unsubscribe = `${SITE}/unsubscribe?email=${encodeURIComponent(p.email)}`;
  const paras = body.split(/\n{2,}/).map((para) => `<p style="margin:0 0 16px;">${linkify(esc(para)).replace(/\n/g, "<br>")}</p>`);
  const html = layout(
    paras.join("") +
      `<p style="margin:24px 0 0;font-size:13px;color:#5e554d;">You're getting this because you signed up on the Ouralink site. ` +
      `<a href="${esc(unsubscribe)}" style="color:#5e554d;">Unsubscribe</a>.</p>`,
    body.split("\n").find((l) => l.trim() && !/^hi\b/i.test(l.trim()))?.slice(0, 120) ?? "",
  );
  const text = `${body}\n\n—\nUnsubscribe: ${unsubscribe}`;
  return { subject: p.subject, html, text, unsubscribe };
}

/** Sends one journey email. Refuses unfinished drafts. Never throws. */
export async function sendJourneyEmail(p: { email: string; firstName: string | null; subject: string; body: string; preview?: boolean }): Promise<SendResult | "skipped: unfinished draft"> {
  if (PLACEHOLDER.test(p.body) || PLACEHOLDER.test(p.subject)) return "skipped: unfinished draft";
  const r = renderJourneyEmail(p);
  return sendEmail({
    to: p.email,
    subject: p.preview ? `[Preview] ${r.subject}` : r.subject,
    html: r.html,
    text: r.text,
    replyTo: TEAM_EMAIL || undefined,
    headers: p.preview ? undefined : { "List-Unsubscribe": `<${r.unsubscribe}>` },
  });
}
