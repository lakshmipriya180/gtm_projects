"use server";

import { publicClient } from "@/lib/supabase/public";
import { hashToken } from "@/lib/tokens";
import { SURVEY_FEATURES, FAMILY_STRUCTURES, CHILDREN, YES_MAYBE_NO, PARTNER } from "@/lib/waitlist-survey";
import { sendSurveyThanksEmail } from "@/lib/waitlist-emails";
import { notifyBetaCandidate, notifySurveyCompleted } from "@/lib/activity-notify";

export type SurveyState = { ok?: boolean; error?: string };

const oneOf = (v: string, list: readonly string[]) => (list.includes(v) ? v : "");

export async function submitSurvey(token: string, _prev: SurveyState, formData: FormData): Promise<SurveyState> {
  if (String(formData.get("website") ?? "") !== "") return { ok: true }; // bot trap
  if (!/^[A-Za-z0-9_-]{20,100}$/.test(token)) return { error: "This link isn't valid. Please use the link in your email." };
  const text = (k: string, max: number) => String(formData.get(k) ?? "").trim().slice(0, max);

  const challenge = text("biggest_challenge", 2000);
  const will = oneOf(text("beta_willingness", 10), YES_MAYBE_NO);
  const partner = oneOf(text("partner_willing", 12), PARTNER);
  const features = formData.getAll("features_interest").map(String).filter((f) => (SURVEY_FEATURES as readonly string[]).includes(f));
  if (!challenge) return { error: "Please tell us what's hardest about family life right now." };
  if (!text("household_methods", 1000)) return { error: "Please tell us what you use today to keep track of it all." };
  if (features.length === 0) return { error: "Please choose at least one thing you'd find useful." };
  if (!will) return { error: "Please tell us whether you'd like to try an early version." };
  if (!partner) return { error: "Please tell us whether your partner would try it with you." };

  const answers = {
    biggest_challenge: challenge,
    household_methods: text("household_methods", 1000),
    features_interest: features,
    beta_willingness: will,
    partner_willing: partner,
    family_structure: oneOf(text("family_structure", 100), FAMILY_STRUCTURES),
    number_of_children: oneOf(text("number_of_children", 30), CHILDREN),
    additional_feedback: text("additional_feedback", 3000),
  };
  const { data, error } = await publicClient().rpc("submit_waitlist_survey", { p_hash: hashToken(token), p_answers: answers });
  if (error) {
    console.error("submit_waitlist_survey failed:", error.message);
    return { error: "We couldn't save your answers just now. Please try again." };
  }
  if (data?.status !== "ok") return { error: "This link has expired. Join the waitlist again for a fresh one." };

  const firstName = String(data.first_name ?? "");
  const email = String(data.email ?? "");
  const contactId = String(data.contact_id ?? "");
  if (data.first_time === true) {
    if (data.unsubscribed !== true) {
      const sent = await sendSurveyThanksEmail(firstName, email);
      if (sent !== "sent") console.warn(`Survey thanks email: ${sent}`);
    }
    await notifySurveyCompleted({ email, firstName: firstName || "Someone", interest: will, contactId });
  }
  if (data.became_candidate === true) await notifyBetaCandidate({ email, firstName: firstName || "Someone", contactId });
  return { ok: true };
}
