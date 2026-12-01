"use server";

import { publicClient } from "@/lib/supabase/public";
import { hashToken } from "@/lib/tokens";
import { sendConfirmedEmail } from "@/lib/waitlist-emails";
import { notifyBetaCandidate, notifyEmailConfirmed } from "@/lib/activity-notify";

export type ConfirmState = { status?: "confirmed" | "already" | "expired" | "invalid" | "unsubscribed" | "error"; firstName?: string; surveyDone?: boolean };

/** Runs only when the person presses the button, so email security scanners that merely open the link can't confirm for them. */
export async function confirmEmailAction(token: string, _prev: ConfirmState): Promise<ConfirmState> {
  if (!/^[A-Za-z0-9_-]{20,100}$/.test(token)) return { status: "invalid" };
  const { data, error } = await publicClient().rpc("confirm_email", { p_hash: hashToken(token) });
  if (error) {
    console.error("confirm_email failed:", error.message);
    return { status: "error" };
  }
  const status = String(data?.status ?? "invalid") as ConfirmState["status"];
  const firstName = String(data?.first_name ?? "");
  if (status === "confirmed") {
    // First confirmation only: "already" never re-sends, so a double click can't cause two emails.
    const email = String(data?.email ?? "");
    const contactId = String(data?.contact_id ?? "");
    const sent = await sendConfirmedEmail(firstName, email, token);
    if (sent !== "sent") console.warn(`Confirmed email: ${sent}`);
    await notifyEmailConfirmed({ email, firstName: firstName || "Someone", contactId });
    if (data?.became_candidate === true) await notifyBetaCandidate({ email, firstName: firstName || "Someone", contactId });
  }
  return { status, firstName, surveyDone: data?.survey_done === true };
}
