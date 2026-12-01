import type { SupabaseClient } from "@supabase/supabase-js";
import { issueToken } from "@/lib/tokens";
import { sendRepermissionEmail, sendSurveyReminderEmail, sendReengagementEmail } from "@/lib/lifecycle-emails";
import { PLACEHOLDER } from "@/lib/journeys";

type Due = { id: string; contact_id: string; key: string; email: string; first_name: string | null; signed_up_at: string; progress_note: string };

/**
 * Claims and sends the waitlist lifecycle emails that are due: the one-time re-permission email (a daily batch, only once
 * you've started it in the CRM), the survey reminder and the re-engagement email. The database decides who is due, never
 * sends anyone the same email twice, and returns nothing while the switches are off. Never throws.
 */
export async function runLifecycle(db: SupabaseClient, limit = 50) {
  const token = (process.env.JOURNEY_TOKEN ?? "").trim();
  const tally = { due: 0, sent: 0, failed: 0, skipped: 0 };
  if (!token) return { ...tally, error: "JOURNEY_TOKEN is not set" };
  const { data, error } = await db.rpc("lifecycle_claim_due", { p_token: token, p_limit: limit });
  if (error) { console.error("lifecycle_claim_due failed:", error.message); return { ...tally, error: "claim failed" }; }
  const due = (Array.isArray(data) ? data : []) as Due[];
  tally.due = due.length;
  for (const d of due) {
    let result: string;
    try {
      const first = d.first_name ?? "";
      if (d.key === "re_engagement") {
        result = PLACEHOLDER.test(d.progress_note) ? "skipped: unfinished draft" : await sendReengagementEmail(first, d.email, d.progress_note);
      } else {
        const raw = await issueToken(d.contact_id, { force: true });
        if (!raw) result = "failed: could not create a link";
        else if (d.key === "repermission") result = await sendRepermissionEmail(first, d.email, raw, d.signed_up_at);
        else if (d.key === "survey_reminder") result = await sendSurveyReminderEmail(first, d.email, raw);
        else result = "skipped: unknown email";
      }
    } catch (e) {
      result = `failed: ${e instanceof Error ? e.message : String(e)}`;
    }
    const status = result === "sent" ? "sent" : result.startsWith("skipped") ? "skipped" : "failed";
    tally[status]++;
    const { error: markErr } = await db.rpc("lifecycle_mark", { p_token: token, p_id: d.id, p_status: status, p_detail: status === "sent" ? null : result });
    if (markErr) console.error("lifecycle_mark failed:", markErr.message);
    if (status !== "sent") console.warn(`Lifecycle ${d.key}: ${result}`);
  }
  return tally;
}
