/** Landing-page copy for the /join experiment. Everything else on the page is identical in both variants. */
export type Variant = "A" | "B";

export const VARIANTS: Record<Variant, { name: string; headline: string; lead: string; cta: string }> = {
  A: {
    name: "Mental load positioning",
    headline: "Running a family shouldn’t live in one person’s head.",
    lead: "Ouralink helps couples make the invisible work of family life visible, share responsibilities, and feel more appreciated.",
    cta: "Join the waitlist",
  },
  B: {
    name: "Couples wellness positioning",
    headline: "Build a family life that feels more connected, together.",
    lead: "Ouralink helps couples organize everyday responsibilities, take ownership together, and make more room for each other.",
    cta: "Join the waitlist",
  },
};

export const isVariant = (v: unknown): v is Variant => v === "A" || v === "B";
