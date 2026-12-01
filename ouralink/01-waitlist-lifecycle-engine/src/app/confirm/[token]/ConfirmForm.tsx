"use client";

import { useActionState } from "react";
import { confirmEmailAction, type ConfirmState } from "./actions";

export default function ConfirmForm({ token, firstName, renew = false }: { token: string; firstName: string; renew?: boolean }) {
  const [state, action, pending] = useActionState<ConfirmState, FormData>(confirmEmailAction.bind(null, token), {});
  const name = state.firstName || firstName;

  if (state.status === "confirmed" || state.status === "already") {
    return (
      <div className="form-card" role="status">
        <h2>{state.status === "confirmed" ? `Thank you${name ? `, ${name}` : ""}. You're confirmed.` : "You're already confirmed."}</h2>
        <p>
          {state.surveyDone
            ? "You've also finished the survey. We'll be in touch with the next steps."
            : "One last thing: a short survey about family life at home. It takes about two minutes, and it shapes what we build first."}
        </p>
        {!state.surveyDone && <a className="btn btn-lg" href={`/survey/${token}`}>Take the 2-minute survey</a>}
      </div>
    );
  }
  if (state.status === "expired") return <div className="form-card" role="alert"><h2>This link has expired.</h2><p>Join again at <a href="/join">ouralink waitlist</a> and we'll send a fresh one.</p></div>;
  if (state.status === "unsubscribed") return <div className="form-card" role="status"><h2>You've unsubscribed.</h2><p>We won't email you. If you'd like to rejoin, use the <a href="/join">waitlist form</a>.</p></div>;
  if (state.status === "invalid") return <div className="form-card" role="alert"><h2>We couldn't use this link.</h2><p>It may have been copied incompletely. You can <a href="/join">join the waitlist</a> again for a fresh one.</p></div>;

  return (
    <form action={action} className="form-card">
      <h2>{renew ? `${name ? `Hi ${name}, w` : "W"}e'd love to keep you on the list` : `${name ? `Hi ${name}, ` : ""}confirm your email`}</h2>
      <p>{renew ? "Press the button to confirm that this is your email address and that you still want to hear from Ouralink." : "Press the button to confirm that this is your email address and that you'd like to hear from Ouralink."}</p>
      {state.status === "error" && <p className="form-error" role="alert">Something went wrong. Please try again.</p>}
      <button type="submit" className="btn btn-lg" disabled={pending}>{pending ? "Confirming…" : renew ? "Yes, keep me on the list" : "Confirm my email"}</button>
    </form>
  );
}
