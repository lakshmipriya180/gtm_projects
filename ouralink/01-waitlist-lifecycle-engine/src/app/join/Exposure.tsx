"use client";

import { useEffect } from "react";
import { recordExposure } from "./exposure-action";

/** Counts this browser once as having seen the variant, with the same anonymous id the page-view counter uses. */
export default function Exposure({ variant }: { variant: "A" | "B" }) {
  useEffect(() => {
    try {
      let id = localStorage.getItem("fhq_vid");
      if (!id) { id = crypto.randomUUID(); localStorage.setItem("fhq_vid", id); }
      void recordExposure(id, variant).catch(() => {});
    } catch {}
  }, [variant]);
  return null;
}
