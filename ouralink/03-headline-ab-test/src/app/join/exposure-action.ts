"use server";

import { publicClient } from "@/lib/supabase/public";

export async function recordExposure(visitor: string, variant: string) {
  if (variant !== "A" && variant !== "B") return;
  await publicClient().rpc("record_exposure", { p_experiment: "join_headline", p_visitor: String(visitor).slice(0, 40), p_variant: variant });
}
