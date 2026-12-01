/**
 * One-to-one (transactional) emails, sent through Resend (resend.com).
 *
 * Kit handles marketing journeys. This file handles emails that must go out straight away to one person,
 * such as "your application is in" and the team notification. It needs:
 *   RESEND_API_KEY      Resend → API Keys
 *   EMAIL_FROM          A sender on a domain verified in Resend, e.g. "Ouralink <hello@ouralink.com>"
 *   TEAM_NOTIFY_EMAIL   Where new-application notifications go (also used as the Reply-To address)
 *
 * Without RESEND_API_KEY and EMAIL_FROM nothing is sent, and the result says "not_configured", so the CRM can
 * show the truth instead of pretending an email went out. sendEmail never throws.
 */
// Also accepts the lowercase name, which is how the key was first saved in Vercel.
const KEY = (process.env.RESEND_API_KEY ?? process.env.resend_api_key ?? "").trim();
const FROM = (process.env.EMAIL_FROM ?? "").trim();
export const TEAM_EMAIL = (process.env.TEAM_NOTIFY_EMAIL ?? "").trim();

export type SendResult = "sent" | "not_configured" | `failed: ${string}`;

export function mailerConfigured() {
  return KEY.length > 10 && FROM.includes("@");
}

export async function sendEmail(msg: { to: string; subject: string; html: string; text: string; replyTo?: string; headers?: Record<string, string> }): Promise<SendResult> {
  if (!mailerConfigured()) return "not_configured";
  try {
    const res = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: FROM,
        to: [msg.to],
        subject: msg.subject,
        html: msg.html,
        text: msg.text,
        ...(msg.replyTo ? { reply_to: msg.replyTo } : {}),
        ...(msg.headers ? { headers: msg.headers } : {}),
      }),
      signal: AbortSignal.timeout(8000),
      cache: "no-store",
    });
    if (!res.ok) {
      const body = (await res.text()).replace(/\s+/g, " ").slice(0, 160);
      console.error(`Resend ${res.status}: ${body}`);
      return `failed: ${res.status} ${body}`.slice(0, 200) as SendResult;
    }
    return "sent";
  } catch (e) {
    const reason = e instanceof Error ? e.message : String(e);
    console.error("Resend request failed:", reason);
    return `failed: ${reason}`.slice(0, 200) as SendResult;
  }
}

/** Escape text for safe use inside HTML email bodies. */
export function esc(s: string) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}

/** A simple, branded wrapper that renders well in Gmail, Apple Mail and Outlook. */
export function layout(bodyHtml: string, preheader = "") {
  return `<!doctype html><html><body style="margin:0;padding:0;background:#f3ece2;">
<span style="display:none;max-height:0;overflow:hidden;opacity:0;">${esc(preheader)}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f3ece2;padding:24px 12px;">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fffdf9;border:1px solid #e0d5c6;border-radius:16px;">
<tr><td style="padding:28px 28px 8px;font:700 20px/1.2 Georgia,serif;color:#652d90;">Ouralink</td></tr>
<tr><td style="padding:8px 28px 28px;font:16px/1.6 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#211d1a;">${bodyHtml}</td></tr>
</table>
<p style="font:12px/1.5 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#5e554d;margin:16px 0 0;">Ouralink · a shared space for the invisible work of family life</p>
</td></tr></table></body></html>`;
}

export type DomainRecord = { record: string; name: string; type: string; value: string; status: string; priority?: number };
export type DomainInfo = { id: string; name: string; status: string; region?: string; records: DomainRecord[] };

async function resend(path: string, method = "GET") {
  const res = await fetch(`https://api.resend.com${path}`, {
    method,
    headers: { Authorization: `Bearer ${KEY}` },
    signal: AbortSignal.timeout(8000),
    cache: "no-store",
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`${res.status}: ${body?.message ?? "Resend request failed"}`);
  return body;
}

/** Domains on the Resend account, with the DNS records Resend expects and whether it can see each one. */
export async function resendDomains(): Promise<{ domains: DomainInfo[]; error?: string }> {
  if (KEY.length <= 10) return { domains: [], error: "No Resend key is set." };
  try {
    const list = await resend("/domains");
    const domains: DomainInfo[] = [];
    for (const d of list?.data ?? []) {
      const full = await resend(`/domains/${d.id}`);
      domains.push({ id: d.id, name: d.name, status: d.status, region: d.region, records: full?.records ?? [] });
    }
    return { domains };
  } catch (e) {
    return { domains: [], error: e instanceof Error ? e.message : String(e) };
  }
}

/** Asks Resend to check the domain's DNS records again. */
export async function verifyResendDomain(id: string) {
  if (!/^[0-9a-f-]{20,40}$/i.test(id)) throw new Error("Invalid domain id");
  await resend(`/domains/${id}/verify`, "POST");
}

/** The configured sender, for display in the CRM (not secret). */
export const SENDER = FROM;
