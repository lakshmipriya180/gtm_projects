"use client";

import { useActionState } from "react";
import { keepValues } from "@/lib/keep-values";
import { SURVEY_FEATURES, FAMILY_STRUCTURES, CHILDREN } from "@/lib/waitlist-survey";
import { submitSurvey, type SurveyState } from "./actions";

type Answers = Partial<{
  biggest_challenge: string; household_methods: string; features_interest: string[]; beta_willingness: string; partner_willing: string;
  family_structure: string; number_of_children: string; additional_feedback: string;
}>;

export default function SurveyForm({ token, firstName, confirmed, answers }: { token: string; firstName: string; confirmed: boolean; answers: Answers | null }) {
  const [state, action, pending] = useActionState<SurveyState, FormData>(submitSurvey.bind(null, token), {});
  const a = answers ?? {};

  if (state.ok) {
    return (
      <div className="form-card" role="status">
        <h2>Thank you{firstName ? `, ${firstName}` : ""}.</h2>
        <p>Your answers are saved, and they'll help shape what we build. We invite small groups of families to try an early version. If you said you'd like to and there's a good fit, we'll write to you personally.</p>
        {!confirmed && <p className="note">One more step: please <a href={`/confirm/${token}`}>confirm your email</a> so you don't miss anything.</p>}
      </div>
    );
  }
  return (
    <form onSubmit={keepValues(action)} className="form-card">
      <div className="hp" aria-hidden="true"><label>Website<input name="website" tabIndex={-1} autoComplete="off" /></label></div>
      {!confirmed && <p className="note">You haven't confirmed your email yet. <a href={`/confirm/${token}`}>Confirm it here</a> (it takes one click).</p>}
      <label>
        What's the hardest part of running family life right now?
        <textarea name="biggest_challenge" rows={4} required maxLength={2000} defaultValue={a.biggest_challenge ?? ""} />
      </label>
      <label>
        What do you use today to keep track of it all? <span className="hint">apps, a shared calendar, paper, your head</span>
        <input name="household_methods" required maxLength={1000} defaultValue={a.household_methods ?? ""} />
      </label>
      <fieldset className="stack" style={{ border: 0, padding: 0, margin: 0 }}>
        <legend>What would you find most useful? <span className="hint">choose all that apply</span></legend>
        {SURVEY_FEATURES.map((f) => (
          <label key={f} className="check">
            <input type="checkbox" name="features_interest" value={f} defaultChecked={a.features_interest?.includes(f)} />
            <span>{f}</span>
          </label>
        ))}
      </fieldset>
      <label>
        Would you like to try an early version of Ouralink with your family?
        <select name="beta_willingness" required defaultValue={a.beta_willingness ?? ""}>
          <option value="" disabled>Choose…</option>
          <option value="yes">Yes, I'd love to</option>
          <option value="maybe">Maybe, tell me more</option>
          <option value="no">Not right now</option>
        </select>
      </label>
      <label>
        Would your partner try it with you?
        <select name="partner_willing" required defaultValue={a.partner_willing ?? ""}>
          <option value="" disabled>Choose…</option>
          <option value="yes">Yes</option>
          <option value="maybe">Maybe</option>
          <option value="no">No</option>
          <option value="no_partner">I don't have a partner</option>
        </select>
      </label>
      <label>
        Your family set-up <span className="hint">optional</span>
        <select name="family_structure" defaultValue={a.family_structure ?? ""}>
          <option value="">Prefer not to say</option>
          {FAMILY_STRUCTURES.map((o) => <option key={o} value={o}>{o}</option>)}
        </select>
      </label>
      <label>
        How many children? <span className="hint">optional</span>
        <select name="number_of_children" defaultValue={a.number_of_children ?? ""}>
          <option value="">Prefer not to say</option>
          {CHILDREN.map((o) => <option key={o} value={o}>{o}</option>)}
        </select>
      </label>
      <label>
        Anything else you'd like us to know? <span className="hint">optional</span>
        <textarea name="additional_feedback" rows={3} maxLength={3000} defaultValue={a.additional_feedback ?? ""} />
      </label>
      {state.error && <p className="form-error" role="alert">{state.error}</p>}
      <button type="submit" className="btn btn-lg" disabled={pending}>{pending ? "Sending…" : "Send my answers"}</button>
      <p className="fine">Please don't include private details about your children. See our <a href="/privacy">privacy policy</a>.</p>
    </form>
  );
}
