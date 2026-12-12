import Link from "next/link";
import { Suspense } from "react";
import { api, loadOptional } from "@/lib/api";
import { NAV } from "@/components/site-header";

const ABOUT = [
  { href: "/about/data-sources", label: "Data sources" },
  { href: "/about/methodology", label: "Methodology" },
  { href: "/privacy", label: "Privacy" },
  { href: "/terms", label: "Terms" },
];
const LINK = "text-on-dark-muted underline-offset-4 hover:text-on-dark hover:underline";

/** Espresso footer (PRD §27). "Personal" links appear here once those features exist; until then, /assistant. */
export function SiteFooter() {
  return (
    <footer className="mt-24 bg-espresso text-on-dark">
      <div className="mx-auto grid max-w-6xl gap-10 px-[max(1rem,env(safe-area-inset-left))] py-14 text-sm sm:grid-cols-2 lg:grid-cols-[2fr_1fr_1fr]">
        <div className="space-y-3">
          <p className="font-display text-3xl font-semibold">The Perfume Dictionary</p>
          <p className="max-w-prose text-on-dark-muted">Discover the scent. Understand the fragrance. Find what suits you.</p>
          <p className="max-w-prose text-on-dark-muted">
            Perfume notes include the <a href="https://www.scento.com/perfume-database" className="underline underline-offset-4 hover:text-on-dark">Scento Perfume Database</a>{" "}
            (<a href="https://creativecommons.org/licenses/by/4.0/" rel="license" className="underline underline-offset-4 hover:text-on-dark">CC BY 4.0</a>) and Wikidata.
          </p>
        </div>
        <nav aria-label="Explore" className="flex flex-col gap-2">
          <p className="mb-1 font-display text-lg font-semibold text-on-dark">Explore</p>
          <Link href="/search" className={LINK}>Search</Link>
          {NAV.map((n) => <Link key={n.href} href={n.href} className={LINK}>{n.label}</Link>)}
          <Link href="/assistant" className={LINK}>Fragrance Assistant</Link>
        </nav>
        <nav aria-label="About" className="flex flex-col gap-2">
          <p className="mb-1 font-display text-lg font-semibold text-on-dark">About</p>
          {ABOUT.map((n) => <Link key={n.href} href={n.href} className={LINK}>{n.label}</Link>)}
        </nav>
      </div>
      <Suspense fallback={null}>
        <BuildInfo />
      </Suspense>
    </footer>
  );
}

/** Which API build this page was rendered against: shown outside production only (PRD §28). */
async function BuildInfo() {
  const meta = await loadOptional(api.GET("/api/v1/meta"));
  if (meta?.environment === "production") return null;
  return (
    <p role="status" className="tabular border-t border-white/10 px-4 py-3 text-center text-xs text-on-dark-muted">
      {meta ? `Development build · API ${meta.version} (${meta.git_sha.slice(0, 7)}) · ${meta.environment}` : "Development build · the catalogue API isn't reachable right now."}
    </p>
  );
}
