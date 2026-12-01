"use client";

import { useActionState } from "react";
import AttributionField from "@/components/AttributionField";
import { keepValues } from "@/lib/keep-values";
import { joinWaitlist, type JoinState } from "./actions";

export default function JoinForm({ variant, cta }: { variant: string; cta: string }) {
  const [state, action, pending] = useActionState<JoinState, FormData>(joinWaitlist, {});
  if (state.ok) {
    return (
      <div className="form-card form-done" role="status" aria-live="polite" id="join">
        <h2>{state.alreadyConfirmed ? "You're already on the list." : "You're on the list!"}</h2>
        {state.emailedTo ? (
          <p>
            We've sent an email to <strong>{state.emailedTo}</strong>. Please click the button inside to confirm your email. If you don't see it in a few
            minutes, check your spam or promotions folder.
          </p>
        ) : state.alreadyConfirmed ? (
          <p>Your email is confirmed. We'll be in touch with the next steps.</p>
        ) : (
          <p>Thank you. We've saved your details and will be in touch with the next steps.</p>
        )}
        <p className="note">Next: confirm your email, answer a few short questions about family life, and we'll tell you how to try Ouralink.</p>
      </div>
    );
  }
  return (
    <form onSubmit={keepValues(action)} className="form-card" id="join">
      <input type="hidden" name="variant" value={variant} />
      <AttributionField />
      <div className="hp" aria-hidden="true">
        <label>Website<input name="website" tabIndex={-1} autoComplete="off" /></label>
      </div>
      <label>
        First name
        <input name="first_name" autoComplete="given-name" required maxLength={100} />
      </label>
      <label>
        Email
        <input name="email" type="email" autoComplete="email" required maxLength={254} />
      </label>
      {state.error && <p className="form-error" role="alert">{state.error}</p>}
      <button type="submit" className="btn btn-lg" disabled={pending}>{pending ? "Joining…" : cta}</button>
      <p className="fine">
        Free, and not a purchase. By joining you agree to receive emails from Ouralink about the waitlist. We never sell your details, and you can unsubscribe at
        any time. See our <a href="/privacy">privacy policy</a>.
      </p>
    </form>
  );
}
