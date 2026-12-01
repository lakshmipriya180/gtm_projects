"use server";

import { publicClient } from "@/lib/supabase/public";
import { EMAIL_RE, parseAttribution } from "@/lib/attribution";
import { issueToken } from "@/lib/tokens";
import { sendWelcomeEmail } from "@/lib/waitlist-emails";
import { notifyWaitlistJoined } from "@/lib/activity-notify";

export type JoinState = { ok?: boolean; error?: string; emailedTo?: string; alreadyConfirmed?: boolean };

export async function joinWaitlist(_prev: JoinState, formData: FormData): Promise<JoinState> {
  if (String(formData.get("website") ?? "") !== "") return { ok: true }; // bot trap
  const email = String(formData.get("email") ?? "").trim().toLowerCase();
  const firstName = String(formData.get("first_name") ?? "").trim().slice(0, 100);
  const variant = String(formData.get("variant") ?? "");
  if (!firstName) return { error: "Please enter your first name." };
  if (!EMAIL_RE.test(email) || email.length > 254) return { error: "Please enter a valid email address." };

  const attr = parseAttribution(formData);
  const { data, error } = await publicClient().rpc("join_waitlist", {
    p_email: email, p_first_name: firstName, p_source: attr.source, p_page: "/join", p_utm: attr.utm, p_variant: variant,
  });
  if (error) {
    console.error("join_waitlist failed:", error.message);
    return { error: "We couldn't save your details just now. Please try again in a moment." };
  }
  const contactId = String(data?.contact_id ?? "");
  const isNew = data?.is_new === true;

  // Nobody is told whether this address was already on the list, and unsubscribed people are never emailed.
  let emailedTo: string | undefined;
  if (contactId && data?.confirmed !== true && data?.unsubscribed !== true) {
    const raw = await issueToken(contactId);
    if (raw) {
      const sent = await sendWelcomeEmail(firstName, email, raw);
      if (sent === "sent") emailedTo = email;
      else console.warn(`Welcome email: ${sent}`);
    }
  }
  if (isNew) await notifyWaitlistJoined({ email, firstName, variant: variant || null, source: attr.source, contactId });
  return { ok: true, emailedTo, alreadyConfirmed: data?.confirmed === true };
}
