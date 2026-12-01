import type { Metadata } from "next";
import Link from "next/link";
import Logo from "@/components/Logo";
import { publicClient } from "@/lib/supabase/public";
import { hashToken } from "@/lib/tokens";
import ConfirmForm from "./ConfirmForm";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Confirm your email", robots: { index: false } };

export default async function ConfirmPage({ params, searchParams }: { params: Promise<{ token: string }>; searchParams: Promise<{ r?: string }> }) {
  const { token } = await params;
  const renew = (await searchParams).r === "1";
  // Looking at the page changes nothing. Confirming only happens when the button is pressed.
  let firstName = "";
  let valid = /^[A-Za-z0-9_-]{20,100}$/.test(token);
  if (valid) {
    const { data } = await publicClient().rpc("survey_context", { p_hash: hashToken(token) });
    valid = data?.status === "ok";
    firstName = String(data?.first_name ?? "");
  }
  return (
    <div className="pub">
      <header className="pub-top"><Link href="/" className="logo-link"><Logo /></Link></header>
      <main className="long" style={{ maxWidth: 520 }}>
        {valid ? (
          <ConfirmForm token={token} firstName={firstName} renew={renew} />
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
