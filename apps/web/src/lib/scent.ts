import type { CSSProperties } from "react";

/** Accords and families that have their own colour token (globals.css, PRD §9). */
const TONES = new Set([
  "floral", "fruity", "gourmand", "citrus", "green", "aquatic", "woody", "amber", "musky", "powdery", "spicy",
  "smoky", "leather", "aromatic", "white-floral", "earthy", "fresh", "chypre", "fougere",
]);
const ALIASES: Record<string, string> = { musk: "musky", powder: "powdery", fougère: "fougere", oriental: "amber" };

/** "White floral", "white_floral" and "white-floral" all map to the same tone; unknown names get a neutral one. */
export function toneKey(slugOrName?: string | null): string {
  const k = (slugOrName ?? "").trim().toLowerCase().replace(/[\s_]+/g, "-");
  const key = ALIASES[k] ?? k;
  return TONES.has(key) ? key : "other";
}

/** Style that sets --tone for .tone-chip / .tone-card / .tone-dot (and anything using var(--tone)). */
export function toneStyle(slugOrName?: string | null): CSSProperties {
  return { "--tone": `var(--accord-${toneKey(slugOrName)})` } as CSSProperties;
}
