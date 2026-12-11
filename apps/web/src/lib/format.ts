const CONCENTRATION: Record<string, string> = {
  extrait: "Extrait de parfum", parfum: "Parfum", edp: "Eau de parfum", edt: "Eau de toilette",
  edc: "Eau de cologne", cologne: "Cologne", body_mist: "Body mist", oil: "Perfume oil", elixir: "Elixir", other: "Other",
};
export const CONCENTRATIONS = ["extrait", "parfum", "elixir", "edp", "edt", "edc", "cologne"] as const;
export const concentrationLabel = (c: string) => CONCENTRATION[c] ?? c;

export function longDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
}

const REGIONS = new Intl.DisplayNames(["en-GB"], { type: "region", fallback: "code" });
/** ISO country code → English name ("SE" → "Sweden"); unknown codes are shown as given. */
export const countryName = (code?: string | null) => {
  if (!code) return null;
  try {
    const name = REGIONS.of(code.toUpperCase());
    return name && name !== "Unknown Region" ? name : code;
  } catch {
    return code;
  }
};

/** "white_floral" / "white-floral" → "White floral" */
export const humanise = (s: string) => {
  const t = s.replace(/[-_]/g, " ");
  return t.charAt(0).toUpperCase() + t.slice(1);
};

/** First value of a search param. */
export const one = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v);
