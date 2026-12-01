import { publicClient } from "@/lib/supabase/public";
import { sendJourneyEmail } from "@/lib/journeys";
import { runLifecycle } from "@/lib/lifecycle";

/**
 * Daily follow-up email run, called by Vercel Cron (see vercel.json). Vercel sends
 * "Authorization: Bearer <CRON_SECRET>". The database only hands out due emails to a caller holding JOURNEY_TOKEN.
 * Nothing is sent while the switch in CRM → Emails is off.
 */
export const dynamic = "force-dynamic";
export const maxDuration = 60;

export async function GET(req: Request) {
  const secret = (process.env.CRON_SECRET ?? "").trim();
  const token = (process.env.JOURNEY_TOKEN ?? "").trim();
  if (!secret || req.headers.get("authorization") !== `Bearer ${secret}`) return new Response("Unauthorized", { status: 401 });
  if (!token) return Response.json({ error: "JOURNEY_TOKEN is not set" }, { status: 500 });

  const db = publicClient();
  const { data, error } = await db.rpc("journey_claim_due", { p_token: token, p_limit: 50 });
  if (error) {
    console.error("journey_claim_due failed:", error.message);
    return Response.json({ error: "claim failed" }, { status: 500 });
  }
  const due = (Array.isArray(data) ? data : []) as { id: string; journey: string; day: number; email: string; first_name: string | null; subject: string; body: string }[];
  const tally = { sent: 0, failed: 0, skipped: 0 };
  for (const d of due) {
    const result = await sendJourneyEmail({ email: d.email, firstName: d.first_name, subject: d.subject, body: d.body });
    const status = result === "sent" ? "sent" : result.startsWith("skipped") ? "skipped" : "failed";
    tally[status]++;
    const { error: markErr } = await db.rpc("journey_mark", { p_token: token, p_id: d.id, p_status: status, p_detail: status === "sent" ? null : result });
    if (markErr) console.error("journey_mark failed:", markErr.message);
    if (status !== "sent") console.warn(`Journey ${d.journey} day ${d.day}: ${result}`);
  }
  // Waitlist lifecycle emails (re-permission, survey reminder, re-engagement) share this daily run: Hobby plans allow two crons.
  const lifecycle = await runLifecycle(db);
  return Response.json({ due: due.length, ...tally, lifecycle });
}
