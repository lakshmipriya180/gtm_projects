/**
 * HubSpot mirror. Funnel HQ is the source of truth; this copies contacts and their lifecycle into HubSpot so the
 * founder gets a friendly contact view and segments. It only ever writes TO HubSpot: nothing is read back, so
 * there are no sync conflicts and consent stays in one place. HubSpot never sends email for us (Resend does).
 *
 * Needs HUBSPOT_PRIVATE_APP_TOKEN (a HubSpot service key / private app token) with scopes:
 *   crm.objects.contacts.read/write · crm.schemas.contacts.read/write · crm.lists.read/write
 * Every call retries on rate limits and server errors, and contacts are upserted by email, so re-running is safe
 * and can never create duplicates.
 */
const TOKEN = (process.env.HUBSPOT_PRIVATE_APP_TOKEN ?? "").trim();
const BASE = "https://api.hubapi.com";

export const hubspotConfigured = () => TOKEN.length > 10;

type Res = { status: number; body: any };

async function hs(path: string, method = "GET", payload?: unknown): Promise<Res> {
  let last: Res = { status: 0, body: { message: "no response" } };
  for (let attempt = 0; attempt < 4; attempt++) {
    try {
      const res = await fetch(`${BASE}${path}`, {
        method,
        headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
        body: payload === undefined ? undefined : JSON.stringify(payload),
        signal: AbortSignal.timeout(20000),
        cache: "no-store",
      });
      const text = await res.text();
      let body: any = {};
      try { body = text ? JSON.parse(text) : {}; } catch { body = { message: text.slice(0, 200) }; }
      last = { status: res.status, body };
      if (res.status !== 429 && res.status < 500) return last;
    } catch (e) {
      last = { status: 0, body: { message: e instanceof Error ? e.message : String(e) } };
    }
    await new Promise((r) => setTimeout(r, 800 * 2 ** attempt)); // 0.8s, 1.6s, 3.2s, 6.4s
  }
  return last;
}

const msg = (r: Res) => `${r.status}: ${String(r.body?.message ?? JSON.stringify(r.body)).slice(0, 220)}`;

/** Text properties holding yes/no or a short value. Text (not checkbox) types keep list filters simple and reliable. */
export const PROPERTIES: { name: string; label: string; description: string; kind?: "textarea" | "date" }[] = [
  { name: "ouralink_funnelhq_id", label: "Funnel HQ ID", description: "The contact's ID in the Ouralink database (source of truth)." },
  { name: "ouralink_stage", label: "Waitlist stage", description: "signed_up, confirmed, survey_completed, beta_candidate, beta_invited, beta_accepted or beta_onboarded." },
  { name: "ouralink_signup_source", label: "Signup source", description: "Where the person first came from (never overwritten)." },
  { name: "ouralink_signup_campaign", label: "Signup campaign", description: "utm_campaign at first signup, if any." },
  { name: "ouralink_signup_medium", label: "Signup medium", description: "utm_medium at first signup, if any." },
  { name: "ouralink_signup_date", label: "Original signup date", description: "When they first joined, including legacy waitlist signups.", kind: "date" },
  { name: "ouralink_landing_variant", label: "Landing page variant", description: "A or B, from the landing-page experiment." },
  { name: "ouralink_email_confirmed", label: "Email confirmed", description: "yes once they clicked the confirmation link." },
  { name: "ouralink_survey_completed", label: "Survey completed", description: "yes once they finished the waitlist survey." },
  { name: "ouralink_beta_interest", label: "Beta interest", description: "yes, maybe or no, from the survey." },
  { name: "ouralink_beta_status", label: "Beta status", description: "none, candidate, invited, accepted, onboarded or declined." },
  { name: "ouralink_pain_point", label: "Biggest family-life challenge", description: "From the waitlist survey.", kind: "textarea" },
  { name: "ouralink_features_interest", label: "Features of interest", description: "From the waitlist survey." },
  { name: "ouralink_family_structure", label: "Family structure", description: "Only if they chose to share it." },
  { name: "ouralink_legacy_waitlist", label: "Legacy waitlist member", description: "yes if they joined the original ouralink.com waitlist." },
  { name: "ouralink_inactive", label: "Inactive 30+ days", description: "yes if they joined 30+ days ago and haven't progressed." },
  { name: "ouralink_consent_status", label: "Consent status", description: "none, granted or unsubscribed. Funnel HQ is the source of truth." },
  { name: "ouralink_unsubscribed", label: "Unsubscribed", description: "yes if they unsubscribed from Ouralink emails." },
];

/** The eight segments from the brief. All are dynamic, so they stay current with no manual work. */
const f = {
  eq: (property: string, value: string) => ({ filterType: "PROPERTY", property, operation: { operationType: "STRING", operator: "IS_EQUAL_TO", includeObjectsWithNoValueSet: false, value } }),
  known: (property: string) => ({ filterType: "PROPERTY", property, operation: { operationType: "ALL_PROPERTY", operator: "IS_KNOWN" } }),
};
export const SEGMENTS: { key: string; name: string; filters: object[] }[] = [
  { key: "A", name: "Ouralink | A. All waitlist members", filters: [f.known("ouralink_funnelhq_id")] },
  { key: "B", name: "Ouralink | B. New signups (not yet confirmed)", filters: [f.eq("ouralink_stage", "signed_up")] },
  { key: "C", name: "Ouralink | C. Confirmed members", filters: [f.eq("ouralink_email_confirmed", "yes")] },
  { key: "D", name: "Ouralink | D. Survey completed", filters: [f.eq("ouralink_survey_completed", "yes")] },
  { key: "E", name: "Ouralink | E. High beta interest", filters: [f.eq("ouralink_beta_interest", "yes")] },
  { key: "F", name: "Ouralink | F. Beta candidates", filters: [f.eq("ouralink_stage", "beta_candidate")] },
  { key: "G", name: "Ouralink | G. Inactive members", filters: [f.eq("ouralink_inactive", "yes")] },
  { key: "H", name: "Ouralink | H. Campaign signups (organic = A minus H)", filters: [f.known("ouralink_signup_campaign")] },
];

export type SetupResult = { ok: boolean; propertiesCreated: number; propertiesExisting: number; lists: Record<string, string>; errors: string[] };

/** Creates the property group, properties and segments if they don't exist yet. Safe to run every time. */
export async function ensureSchema(): Promise<SetupResult> {
  const out: SetupResult = { ok: true, propertiesCreated: 0, propertiesExisting: 0, lists: {}, errors: [] };

  const grp = await hs("/crm/v3/properties/contacts/groups", "POST", { name: "ouralink", label: "Ouralink", displayOrder: -1 });
  if (grp.status !== 201 && grp.status !== 409) out.errors.push(`property group ${msg(grp)}`);

  const existing = await hs("/crm/v3/properties/contacts");
  if (existing.status !== 200) {
    out.errors.push(`list properties ${msg(existing)}`);
    out.ok = false;
    return out;
  }
  const have = new Set<string>((existing.body.results ?? []).map((p: { name: string }) => p.name));
  for (const p of PROPERTIES) {
    if (have.has(p.name)) { out.propertiesExisting++; continue; }
    const r = await hs("/crm/v3/properties/contacts", "POST", {
      name: p.name, label: p.label, description: p.description, groupName: "ouralink",
      type: p.kind === "date" ? "date" : "string",
      fieldType: p.kind === "date" ? "date" : p.kind === "textarea" ? "textarea" : "text",
    });
    if (r.status === 201) out.propertiesCreated++;
    else if (r.status === 409) out.propertiesExisting++;
    else { out.errors.push(`property ${p.name} ${msg(r)}`); out.ok = false; }
  }

  for (const s of SEGMENTS) {
    const found = await hs(`/crm/v3/lists/object-type-id/0-1/name/${encodeURIComponent(s.name)}`);
    if (found.status === 200 && found.body?.list?.listId) { out.lists[s.key] = String(found.body.list.listId); continue; }
    const made = await hs("/crm/v3/lists", "POST", {
      name: s.name, objectTypeId: "0-1", processingType: "DYNAMIC",
      filterBranch: {
        filterBranchType: "OR", filters: [], filterBranchOperator: "OR",
        filterBranches: [{ filterBranchType: "AND", filterBranchOperator: "AND", filterBranches: [], filters: s.filters }],
      },
    });
    if (made.status === 200 || made.status === 201) out.lists[s.key] = String(made.body?.list?.listId ?? "created");
    else { out.errors.push(`list ${s.key} ${msg(made)}`); out.ok = false; }
  }
  return out;
}

export type PendingContact = {
  id: string; email: string; first_name: string | null; last_name: string | null; created_at: string; original_source: string | null;
  campaign: string | null; medium: string | null; ab_variant: string | null; consent_status: string;
  email_confirmed_at: string | null; survey_completed_at: string | null; beta_interest: string | null; beta_status: string;
  hubspot_contact_id: string | null; legacy: boolean; stage: string; biggest_challenge: string | null;
  features_interest: string | null; family_structure: string | null; unsubscribed: boolean; inactive: boolean;
};

const yn = (v: unknown) => (v ? "yes" : "no");
const midnightUtc = (iso: string) => String(Date.UTC(new Date(iso).getUTCFullYear(), new Date(iso).getUTCMonth(), new Date(iso).getUTCDate()));

export function toHubspot(c: PendingContact) {
  return {
    idProperty: "email",
    id: c.email,
    properties: {
      email: c.email,
      ...(c.first_name ? { firstname: c.first_name } : {}),
      ...(c.last_name ? { lastname: c.last_name } : {}),
      ouralink_funnelhq_id: c.id,
      ouralink_stage: c.stage,
      ouralink_signup_source: c.original_source ?? "",
      ouralink_signup_campaign: c.campaign ?? "",
      ouralink_signup_medium: c.medium ?? "",
      ouralink_signup_date: midnightUtc(c.created_at),
      ouralink_landing_variant: c.ab_variant ?? "",
      ouralink_email_confirmed: yn(c.email_confirmed_at),
      ouralink_survey_completed: yn(c.survey_completed_at),
      ouralink_beta_interest: c.beta_interest ?? "",
      ouralink_beta_status: c.beta_status,
      ouralink_pain_point: c.biggest_challenge ?? "",
      ouralink_features_interest: c.features_interest ?? "",
      ouralink_family_structure: c.family_structure ?? "",
      ouralink_legacy_waitlist: yn(c.legacy),
      ouralink_inactive: yn(c.inactive),
      ouralink_consent_status: c.consent_status,
      ouralink_unsubscribed: yn(c.unsubscribed),
    },
  };
}

/** Upserts up to 100 contacts by email. Returns a result per contact so failures are recorded individually. */
export type SyncResult = { id: string; hubspot_id: string; error: string; permanent?: boolean };

export async function upsertContacts(batch: PendingContact[]): Promise<SyncResult[]> {
  const res = await hs("/crm/v3/objects/contacts/batch/upsert", "POST", { inputs: batch.map(toHubspot) });
  if (res.status === 200 || res.status === 201) {
    const byEmail = new Map<string, string>();
    for (const r of res.body.results ?? []) {
      const email = String(r.properties?.email ?? "").toLowerCase();
      if (email) byEmail.set(email, String(r.id));
    }
    return batch.map((c) => {
      const id = byEmail.get(c.email.toLowerCase());
      return id ? { id: c.id, hubspot_id: id, error: "" } : { id: c.id, hubspot_id: "", error: "not returned by HubSpot" };
    });
  }
  // A whole-batch failure (e.g. one bad value) falls back to one-by-one so a single bad contact can't block the rest.
  if (batch.length > 1 && (res.status === 400 || res.status === 207)) {
    const out: SyncResult[] = [];
    for (const c of batch) out.push(...(await upsertContacts([c])));
    return out;
  }
  // INVALID_EMAIL will fail the same way every time, so it is recorded once and not retried until the contact changes.
  const permanent = JSON.stringify(res.body).includes("INVALID_EMAIL");
  return batch.map((c) => ({ id: c.id, hubspot_id: "", error: msg(res), permanent }));
}

/** Current size of each segment, so the founder can see them fill up. */
export async function listSizes(lists: Record<string, string>): Promise<Record<string, number | string>> {
  const out: Record<string, number | string> = {};
  for (const [key, id] of Object.entries(lists)) {
    const r = await hs(`/crm/v3/lists/${id}`);
    const size = r.body?.list?.size ?? r.body?.list?.additionalProperties?.hs_list_size;
    out[key] = r.status === 200 && size !== undefined ? Number(size) : `unknown (${r.status})`;
  }
  return out;
}
