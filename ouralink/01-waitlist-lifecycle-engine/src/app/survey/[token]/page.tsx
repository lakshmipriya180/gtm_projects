import type { Metadata } from "next";
import Link from "next/link";
import Logo from "@/components/Logo";
import { publicClient } from "@/lib/supabase/public";
import { hashToken } from "@/lib/tokens";
import SurveyForm from "./SurveyForm";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Tell us about family life", robots: { index: false } };

export default async function SurveyPage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  let ctx: { status?: string; first_name?: string; confirmed?: boolean; answers?: Record<string, unknown> | null } = {};
  if (/^[A-Za-z0-9_-]{20,100}$/.test(token)) {
    const { data } = await publicClient().rpc("survey_context", { p_hash: hashToken(token) });
    ctx = data ?? {};
  }
  const ok = ctx.status === "ok";
  return (
    <div className="pub">
      <header className="pub-top"><Link href="/" className="logo-link"><Logo /></Link></header>
      <main className="long" style={{ maxWidth: 640 }}>
        {ok ? (
          <>
            <section className="long-hero">
              <p className="eyebrow">Ouralink waitlist</p>
              <h1>Tell us about family life at home</h1>
              <p className="pub-lead">Two minutes. There are no right answers, and what you share decides what we build first and who we invite to try it.</p>
            </section>
            <SurveyForm token={token} firstName={String(ctx.first_name ?? "")} confirmed={ctx.confirmed === true} answers={(ctx.answers as never) ?? null} />
          </>
        ) : (
          <div className="form-card" role="alert">
            <h2>We couldn't use this link.</h2>
            <p>It may have expired or been copied incompletely. You can <a href="/join">join the waitlist</a> again and we'll send a fresh link.</p>
          </div>
        )}
      </main>
    </div>
  );
}
