# 04 · Founder funnel dashboard

One page that answers "how is the waitlist doing and where are people getting stuck?"

- **Funnel:** signed up → confirmed → survey → beta candidate → invited → accepted → onboarded, with the conversion from each step to the next. Each person is counted once at their furthest step, so repeat signups never inflate a number.
- **Breakdowns:** source, campaign, landing variant, signup month, and original waitlist vs new signups.
- **Needs attention:**
  - Unconfirmed after 3 days
  - No survey after 3 days
  - Candidates not yet invited
  - Invited 7 or more days ago with no answer
- **What people told us:** pain points, features wanted, family structure and willingness to test, as counts only, never names or free text.
- **12-week trend** and the **A/B test** results (see project 03).

The views use `security_invoker`, so the underlying tables' admin-only row-level security still applies. Signed-out visitors and the public API can't read them.
