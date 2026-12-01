import { NextResponse, type NextRequest } from "next/server";
import { updateSession } from "@/lib/supabase/middleware";

export const VARIANT_COOKIE = "ol_join_v";

export async function middleware(request: NextRequest) {
  if (request.nextUrl.pathname === "/join") return assignVariant(request);
  return updateSession(request);
}

/**
 * Headline experiment on /join: each new browser gets A or B at random (50/50) and keeps it for 90 days, so a returning
 * visitor always sees the same headline. The page reads the choice from the request cookie, so there's no flicker.
 */
function assignVariant(request: NextRequest) {
  const existing = request.cookies.get(VARIANT_COOKIE)?.value;
  if (existing === "A" || existing === "B") return NextResponse.next();
  const v = crypto.getRandomValues(new Uint8Array(1))[0] < 128 ? "A" : "B";
  request.cookies.set(VARIANT_COOKIE, v);
  const res = NextResponse.next({ request });
  res.cookies.set(VARIANT_COOKIE, v, { maxAge: 60 * 60 * 24 * 90, sameSite: "lax", secure: true, httpOnly: true, path: "/" });
  return res;
}

export const config = {
  // Admin areas (session refresh) and the waitlist page (headline experiment). Other public pages never hit this.
  matcher: ["/crm/:path*", "/admin/:path*", "/join"],
};
