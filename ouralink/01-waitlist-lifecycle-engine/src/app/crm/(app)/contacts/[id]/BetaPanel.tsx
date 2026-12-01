"use client";

import { useActionState } from "react";
import { sendBetaInvitation, setBetaStep, type FormState } from "../../actions";

export function BetaInvite({ id, firstName, invited }: { id: string; firstName: string; invited: boolean }) {
  const [state, action, pending] = useActionState<FormState, FormData>(sendBetaInvitation, {});
  if (invited || state.ok) return <p className="muted">Invitation sent{state.ok ? " just now" : ""}.</p>;
  return (
    <form action={action} className="stack">
      <input type="hidden" name="id" value={id} />
      <label>
        Private join link for {firstName || "them"} <span className="hint">you create this link yourself</span>
        <input name="link" type="url" placeholder="https://…" required />
      </label>
      <div className="row">
        <button type="submit" className="btn" disabled={pending}>{pending ? "Sending…" : "Send invitation"}</button>
        {state.error && <span className="form-error" role="alert">{state.error}</span>}
      </div>
    </form>
  );
}

export function BetaSteps({ id, status }: { id: string; status: string }) {
  const next = status === "invited" ? [["accepted", "Mark accepted"], ["declined", "Mark declined"]] : status === "accepted" ? [["onboarded", "Mark onboarded"]] : [];
  if (!next.length) return null;
  return (
    <div className="row">
      {next.map(([s, label]) => (
        <form key={s} action={setBetaStep}>
          <input type="hidden" name="id" value={id} />
          <input type="hidden" name="status" value={s} />
          <button className="btn btn-secondary" type="submit">{label}</button>
        </form>
      ))}
    </div>
  );
}
