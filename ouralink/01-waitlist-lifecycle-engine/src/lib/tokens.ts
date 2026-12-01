import { createHash, randomBytes } from "node:crypto";
import { publicClient } from "@/lib/supabase/public";

export const SITE = (process.env.NEXT_PUBLIC_SITE_URL ?? "https://ouralink-funnel-hq.vercel.app").replace(/\/$/, "");

export const hashToken = (raw: string) => createHash("sha256").update(raw).digest("hex");

/**
 * Issues a confirm/survey link token for a contact. Only a hash is stored. Returns the raw token to put in an email,
 * or null if one was already issued in the last 12 hours (so repeated form submissions don't cause repeat emails).
 */
export async function issueToken(contactId: string, opts: { force?: boolean } = {}): Promise<string | null> {
  const key = (process.env.JOURNEY_TOKEN ?? "").trim();
  if (!key) { console.error("issueToken: JOURNEY_TOKEN is not set"); return null; }
  const raw = randomBytes(32).toString("base64url");
  const { data, error } = await publicClient().rpc("confirmation_create", { p_token: key, p_contact: contactId, p_hash: hashToken(raw), p_force: !!opts.force });
  if (error) { console.error("confirmation_create failed:", error.message); return null; }
  return data === true ? raw : null;
}

export const confirmUrl = (raw: string) => `${SITE}/confirm/${raw}`;
export const surveyUrl = (raw: string) => `${SITE}/survey/${raw}`;
