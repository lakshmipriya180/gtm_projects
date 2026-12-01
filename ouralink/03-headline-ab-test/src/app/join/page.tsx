import type { Metadata } from "next";
import Link from "next/link";
import Logo from "@/components/Logo";
import JoinForm from "./JoinForm";
import { cookies } from "next/headers";
import { VARIANTS, isVariant } from "@/lib/join-variants";
import Exposure from "./Exposure";

export const dynamic = "force-dynamic";
export const metadata: Metadata = {
  title: "Join the Ouralink waitlist",
  description: "A shared family space for couples. Join the waitlist and help shape Ouralink.",
};

export default async function JoinPage({ searchParams }: { searchParams: Promise<{ v?: string }> }) {
  const { v } = await searchParams;
  // ?v=A or ?v=B forces a headline for checking the page. Forced views are not counted in the experiment.
  const forced = isVariant(v);
  const assigned = (await cookies()).get("ol_join_v")?.value;
  const variant = forced ? v : isVariant(assigned) ? assigned : "A";
  const copy = VARIANTS[variant];
  return (
    <div className="pub">
      <header className="pub-top">
        <Link href="/" className="logo-link"><Logo /></Link>
      </header>
      <main className="long">
        <section className="long-hero">
          <p className="eyebrow">Ouralink waitlist</p>
          <h1>{copy.headline}</h1>
          <p className="pub-lead">{copy.lead}</p>
        </section>
        <section className="long-block">
          <JoinForm variant={forced ? "" : variant} cta={copy.cta} />
          {!forced && <Exposure variant={variant} />}
        </section>
        <section className="long-block">
          <h2>What happens next</h2>
          <ol className="steps">
            <li><strong>Confirm your email.</strong> We'll send you one email with a button to click.</li>
            <li><strong>Tell us about family life at home.</strong> A short survey. It's how we decide what to build first.</li>
            <li><strong>Try an early version.</strong> We invite small groups of families, and we'll write to you personally if you're one of them.</li>
          </ol>
        </section>
      </main>
    </div>
  );
}
