"use client";

import { useActionState } from "react";
import { runLifecycleNow, saveLifecycleSettings, type LifecycleSettingsState } from "../actions";

export type LifecycleConfig = { survey_reminder?: boolean; re_engagement?: boolean; progress_note?: string; repermission?: { active?: boolean; daily?: number; started_at?: string | null } };

export default function LifecycleSettings({ cfg, eligible }: { cfg: LifecycleConfig; eligible: number }) {
  const [state, action, pending] = useActionState<LifecycleSettingsState, FormData>(saveLifecycleSettings, {});
  const [runState, runAction, running] = useActionState<LifecycleSettingsState, FormData>(runLifecycleNow, {});
  const active = cfg.repermission?.active === true;
  return (
    <div className="stack">
      <form action={action} className="stack">
        <fieldset className="stack" style={{ border: 0, padding: 0, margin: 0 }}>
          <legend><strong>One-time "still interested?" email to the original waitlist</strong></legend>
          <p className="muted">
            {eligible} people are eligible: original waitlist, not yet confirmed, subscribed, no flagged email, not an applicant, and not you.
            It goes out 20 a day, once per person. Pressing "Yes, keep me on the list" confirms their email and records fresh consent.
          </p>
          <label className="check">
            <input type="checkbox" name="repermission" defaultChecked={active} />
            Send it (20 a day) {active && <span className="tag tag-ok">running</span>}
          </label>
          {!active && (
            <label className="check">
              <input type="checkbox" name="repermission_ok" />
              I've read the wording and I'm happy for it to go to {eligible} people.
            </label>
          )}
        </fieldset>
        <label className="check"><input type="checkbox" name="survey_reminder" defaultChecked={!!cfg.survey_reminder} /> Survey reminder: 3 days after confirming, if the survey isn't done (once)</label>
        <label className="check"><input type="checkbox" name="re_engagement" defaultChecked={!!cfg.re_engagement} /> Re-engagement: 45 days after their last step, if no beta invitation (once)</label>
        <label>
          One honest sentence of progress for the re-engagement email <span className="hint">required before it can send</span>
          <input name="progress_note" defaultValue={cfg.progress_note ?? ""} maxLength={300} />
        </label>
        <div className="row">
          <button type="submit" className="btn" disabled={pending}>{pending ? "Saving…" : "Save"}</button>
          {state.message && <span className="saved" role="status">{state.message}</span>}
          {state.error && <span className="form-error" role="alert">{state.error}</span>}
        </div>
      </form>
      <form action={runAction} className="row">
        <button type="submit" className="btn btn-secondary" disabled={running}>{running ? "Sending…" : "Send today's batch now"}</button>
        <span className="muted">Does what the daily run would do, once, and respects every switch above.</span>
        {runState.message && <span className="saved" role="status">{runState.message}</span>}
        {runState.error && <span className="form-error" role="alert">{runState.error}</span>}
      </form>
    </div>
  );
}
