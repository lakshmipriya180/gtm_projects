import { requireAdmin } from "@/lib/auth";

export const dynamic = "force-dynamic";
export const metadata = { title: "Waitlist funnel" };

type Funnel = { signed_up: number; confirmed: number; survey_completed: number; beta_candidates: number; beta_invited: number; beta_accepted: number; beta_onboarded: number; unsubscribed: number };
type By = { dimension: string; value: string; signed_up: number; confirmed: number; survey_completed: number; beta_candidates: number; beta_invited: number; beta_accepted: number; beta_onboarded: number };
type Insight = { kind: string; value: string; people: number };
type Trend = { week: string; signups: number; confirmations: number; surveys: number };

const pct = (a: number, b: number) => (b > 0 ? `${Math.round((a / b) * 100)}%` : "–");
const TITLES: Record<string, string> = { cohort: "Original waitlist vs new signups", source: "Source", campaign: "Campaign", variant: "Landing page variant", signup_month: "Month they first signed up" };
const INSIGHT_TITLES: Record<string, string> = { pain_point: "Biggest challenge at home", feature: "Features people want", family_structure: "Family structure", beta_willingness: "Willing to test early", partner_willing: "Partner willing" };

export default async function WaitlistFunnelPage() {
  const { supabase, isAdmin } = await requireAdmin("/crm/waitlist");
  if (!isAdmin) return null;
  const [f, by, ins, trend, stuck, exp] = await Promise.all([
    supabase.from("waitlist_funnel").select("*").single(),
    supabase.from("waitlist_funnel_by").select("*"),
    supabase.from("waitlist_insights").select("*").order("people", { ascending: false }),
    supabase.from("waitlist_trend").select("*").order("week", { ascending: false }).limit(12),
    supabase.from("waitlist_stuck").select("*"),
    supabase.from("experiment_join_headline").select("*").order("variant"),
  ]);
  const arms = (exp.data ?? []) as { variant: string; visitors: number; signups: number; confirmed: number; surveyed: number; started_at: string }[];
  const verdict = abVerdict(arms);
  const fun = (f.data ?? {}) as Funnel;
  const steps: [string, number][] = [
    ["Signed up", fun.signed_up ?? 0],
    ["Confirmed email", fun.confirmed ?? 0],
    ["Finished survey", fun.survey_completed ?? 0],
    ["Beta candidate", fun.beta_candidates ?? 0],
    ["Beta invited", fun.beta_invited ?? 0],
    ["Beta accepted", fun.beta_accepted ?? 0],
    ["Beta onboarded", fun.beta_onboarded ?? 0],
  ];
  const top = Math.max(1, steps[0][1]);
  const groups = (by.data ?? []) as By[];
  const insights = (ins.data ?? []) as Insight[];

  return (
    <main className="content">
      <h1>Waitlist funnel</h1>
      <p className="muted">
        Each person is counted once, at the furthest step they've reached. Confirmed means they pressed the confirm button, not that an email was opened.
        {fun.unsubscribed ? ` ${fun.unsubscribed} unsubscribed.` : ""}
      </p>

      <section className="card stack" aria-label="Funnel">
        {steps.map(([label, n], i) => (
          <div key={label} style={{ display: "grid", gridTemplateColumns: "150px 1fr 110px", gap: 12, alignItems: "center" }}>
            <span>{label}</span>
            <div style={{ background: "#efe6d8", borderRadius: 8, height: 22 }} aria-hidden>
              <div style={{ width: `${(n / top) * 100}%`, minWidth: n > 0 ? 6 : 0, height: 22, borderRadius: 8, background: "#652d90" }} />
            </div>
            <span><strong>{n}</strong> <span className="muted">{i === 0 ? "" : `${pct(n, steps[i - 1][1])} of previous`}</span></span>
          </div>
        ))}
      </section>

      <section className="card stack">
        <h2>Needs attention</h2>
        <ul>
          {((stuck.data ?? []) as { label: string; people: number }[]).map((s) => (
            <li key={s.label}><strong>{s.people}</strong> {s.label.toLowerCase()}</li>
          ))}
        </ul>
      </section>

      <section className="card stack">
        <h2>Headline experiment on /join</h2>
        <p className="muted">
          A: "Running a family shouldn't live in one person's head." B: "Build a family life that feels more connected, together."
          Each new browser is shown one at random and keeps it. Running since {arms[0]?.started_at ? new Date(arms[0].started_at).toISOString().slice(0, 10) : "–"}.
        </p>
        <div className="table-wrap">
          <table className="table">
            <thead><tr><th>Variant</th><th>Unique visitors</th><th>Signed up</th><th>Signup rate</th><th>Confirmed</th><th>Survey</th></tr></thead>
            <tbody>{arms.map((a) => (
              <tr key={a.variant}><td>{a.variant}</td><td>{a.visitors}</td><td>{a.signups}</td><td>{pct(a.signups, a.visitors)}</td><td>{a.confirmed}</td><td>{a.surveyed}</td></tr>
            ))}</tbody>
          </table>
        </div>
        <p><strong>{verdict}</strong></p>
        <p className="muted">
          Limits: a visitor is one browser, so the same person on phone and laptop counts twice. Visitors who block storage aren't counted.
          Links with ?v=A or ?v=B are for checking the page and are left out. Decide on signup rate first; confirmed and survey numbers will be too small to compare for a while.
        </p>
      </section>

      {Object.keys(TITLES).map((dim) => {
        const rows = groups.filter((g) => g.dimension === dim).sort((a, b) => (dim === "signup_month" ? b.value.localeCompare(a.value) : b.signed_up - a.signed_up));
        if (!rows.length) return null;
        return (
          <section className="card stack" key={dim}>
            <h2>{TITLES[dim]}</h2>
            {dim === "variant" && <p className="muted">All-time signups by variant. The headline experiment below is the fair comparison.</p>}
            <div className="table-wrap">
              <table className="table">
                <thead><tr><th>{TITLES[dim]}</th><th>Signed up</th><th>Confirmed</th><th>Survey</th><th>Candidates</th><th>Invited</th><th>Accepted</th><th>Onboarded</th></tr></thead>
                <tbody>
                  {rows.map((r) => (
                    <tr key={r.value}>
                      <td>{r.value}</td><td>{r.signed_up}</td>
                      <td>{r.confirmed} <span className="muted">{pct(r.confirmed, r.signed_up)}</span></td>
                      <td>{r.survey_completed}</td><td>{r.beta_candidates}</td><td>{r.beta_invited}</td><td>{r.beta_accepted}</td><td>{r.beta_onboarded}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        );
      })}

      <section className="card stack">
        <h2>What people told us</h2>
        {insights.length === 0 ? <p className="muted">No survey answers yet. They'll appear here as people finish the survey. Counts only, never names or free text.</p> : (
          Object.keys(INSIGHT_TITLES).map((k) => {
            const rows = insights.filter((i) => i.kind === k);
            if (!rows.length) return null;
            return (
              <div key={k}>
                <h3>{INSIGHT_TITLES[k]}</h3>
                <ul>{rows.map((r) => <li key={r.value}>{r.value} <strong>{r.people}</strong></li>)}</ul>
              </div>
            );
          })
        )}
      </section>

      <section className="card stack">
        <h2>Last 12 weeks</h2>
        <div className="table-wrap">
          <table className="table">
            <thead><tr><th>Week starting</th><th>Signed up</th><th>Confirmed</th><th>Survey</th></tr></thead>
            <tbody>{((trend.data ?? []) as Trend[]).map((t) => <tr key={t.week}><td>{t.week}</td><td>{t.signups}</td><td>{t.confirmations}</td><td>{t.surveys}</td></tr>)}</tbody>
          </table>
        </div>
      </section>
    </main>
  );
}

/** Two-proportion z-test on signup rate. Says plainly when there isn't enough data to call it. */
function abVerdict(arms: { variant: string; visitors: number; signups: number }[]) {
  const a = arms.find((x) => x.variant === "A"), b = arms.find((x) => x.variant === "B");
  if (!a || !b) return "No data yet.";
  const MIN_VISITORS = 200, MIN_SIGNUPS = 20;
  if (a.visitors < MIN_VISITORS || b.visitors < MIN_VISITORS || a.signups + b.signups < MIN_SIGNUPS) {
    return `Too early to call. Wait for at least ${MIN_VISITORS} visitors on each headline and ${MIN_SIGNUPS} signups in total (now ${a.visitors} / ${b.visitors} visitors, ${a.signups + b.signups} signups).`;
  }
  const p1 = a.signups / a.visitors, p2 = b.signups / b.visitors;
  const p = (a.signups + b.signups) / (a.visitors + b.visitors);
  const se = Math.sqrt(p * (1 - p) * (1 / a.visitors + 1 / b.visitors));
  const z = se > 0 ? (p2 - p1) / se : 0;
  const pval = 2 * (1 - normalCdf(Math.abs(z)));
  const leader = p2 > p1 ? "B" : "A";
  return pval < 0.05
    ? `${leader} is ahead and the difference is unlikely to be chance (p = ${pval.toFixed(3)}).`
    : `No clear winner yet (p = ${pval.toFixed(2)}). ${leader} is ahead, but the gap could still be chance.`;
}

function normalCdf(x: number) {
  // Abramowitz and Stegun approximation of the standard normal CDF.
  const t = 1 / (1 + 0.2316419 * x);
  const d = 0.3989423 * Math.exp((-x * x) / 2);
  const q = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return 1 - q;
}
