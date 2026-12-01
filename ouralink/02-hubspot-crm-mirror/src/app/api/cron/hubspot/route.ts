import { publicClient } from "@/lib/supabase/public";
import { ensureSchema, hubspotConfigured, listSizes, upsertContacts, type PendingContact } from "@/lib/hubspot";

/**
 * Copies new and changed contacts into HubSpot. Runs daily (see vercel.json) and can be triggered on demand.
 * Vercel sends "Authorization: Bearer <CRON_SECRET>"; the database only hands contacts to a caller holding JOURNEY_TOKEN.
 * Safe to run any number of times: contacts are upserted by email, and only changed contacts are sent.
 */
export const dynamic = "force-dynamic";
export const maxDuration = 60;

export async function GET(req: Request) {
  const secret = (process.env.CRON_SECRET ?? "").trim();
  const token = (process.env.JOURNEY_TOKEN ?? "").trim();
  if (!secret || req.headers.get("authorization") !== `Bearer ${secret}`) return new Response("Unauthorized", { status: 401 });
  if (!token) return Response.json({ error: "JOURNEY_TOKEN is not set" }, { status: 500 });

  const db = publicClient();
  const started = new Date().toISOString();
  const status: Record<string, unknown> = { last_run: started, configured: hubspotConfigured() };
  if (!hubspotConfigured()) {
    status.error = "HUBSPOT_PRIVATE_APP_TOKEN is not set";
    await db.rpc("hubspot_record_status", { p_token: token, p_status: status });
    return Response.json(status, { status: 500 });
  }

  const setup = await ensureSchema();
  status.schema = { ok: setup.ok, properties_created: setup.propertiesCreated, properties_existing: setup.propertiesExisting, lists: setup.lists, errors: setup.errors };

  let synced = 0, failed = 0;
  const errors: string[] = [];
  // Up to 3 batches of 100 per run so a run always finishes inside the time limit; the next run continues.
  for (let i = 0; i < 3 && setup.propertiesCreated + setup.propertiesExisting > 0; i++) {
    const { data, error } = await db.rpc("hubspot_claim_pending", { p_token: token, p_limit: 100 });
    if (error) { errors.push(`claim: ${error.message}`); break; }
    const batch = (Array.isArray(data) ? data : []) as PendingContact[];
    if (batch.length === 0) break;
    const results = await upsertContacts(batch);
    const { error: markErr } = await db.rpc("hubspot_mark", { p_token: token, p_results: results });
    if (markErr) errors.push(`mark: ${markErr.message}`);
    for (const r of results) {
      if (r.error) { failed++; if (errors.length < 5) errors.push(r.error); } else synced++;
    }
    if (batch.length < 100) break;
  }
  status.list_sizes = await listSizes(setup.lists);
  Object.assign(status, { synced_this_run: synced, failed_this_run: failed, errors: [...setup.errors, ...errors].slice(0, 8), finished: new Date().toISOString() });
  await db.rpc("hubspot_record_status", { p_token: token, p_status: status });
  return Response.json(status);
}
