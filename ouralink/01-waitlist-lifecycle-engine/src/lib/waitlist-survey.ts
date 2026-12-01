/** Options for the waitlist survey. Stored as plain text so reports can group by them. */
export const SURVEY_FEATURES = [
  "Seeing who is carrying what",
  "Sharing whole responsibilities with a clear owner",
  "Meal planning",
  "Family calendar and appointments",
  "Reminders so nobody has to nag",
  "Bills and recurring admin",
  "Important family documents",
  "Saying thank you to each other",
  "A weekly family check-in",
] as const;

export const FAMILY_STRUCTURES = [
  "Two partners, with children",
  "Two partners, no children yet",
  "Single parent",
  "Multi-generational household",
  "Other",
] as const;

export const CHILDREN = ["None", "1", "2", "3", "4 or more"] as const;
export const YES_MAYBE_NO = ["yes", "maybe", "no"] as const;
export const PARTNER = ["yes", "maybe", "no", "no_partner"] as const;
