import Link from "next/link";
import { Suspense } from "react";
import { JsonLd } from "@/components/json-ld";
import { PerfumeList } from "@/components/perfume-entry";
import { ListSkeleton } from "@/components/states";
import { AccordChip } from "@/components/accord-chip";
import { SectionHeader, buttonClass } from "@/components/ui";
import { api, loadOptional } from "@/lib/api";
import { SITE_NAME, SITE_URL } from "@/lib/site";

export default function Home() {
  return (
    <div className="space-y-20 pt-14">
      <section className="space-y-7">
        <h1 className="font-display text-[clamp(3rem,9vw,6.25rem)] font-semibold leading-[0.9] tracking-tight">
          Every perfume, <span className="italic text-raspberry">explained</span>.
        </h1>
        <p className="max-w-prose text-lg text-muted">
          Look up a fragrance and see what&apos;s in it: its notes from first spray to dry-down, its main accords,
          the house that made it and the perfumer behind it.
        </p>
        <form action="/search" role="search" className="flex max-w-2xl gap-3 rounded-full border border-rule-strong bg-surface p-1.5 shadow-[0_8px_30px_-18px_rgb(43_27_29/0.45)] focus-within:border-accent">
          <label htmlFor="home-q" className="sr-only">Search perfumes, notes, houses and perfumers</label>
          <input id="home-q" name="q" type="search" required placeholder="Try “vanilla”, “oud”, “Delina” or a perfume house"
            className="h-12 min-w-0 flex-1 rounded-full bg-transparent px-5 text-base placeholder:text-subtle focus:outline-none" />
          <button type="submit" className={buttonClass("primary", "h-12 px-7 text-base")}>Search</button>
        </form>
      </section>

      <AssistantCard />

      <section aria-labelledby="new-h" className="space-y-5">
        <SectionHeader id="new-h" title="Latest releases"
          action={<Link href="/perfumes?sort=-release_year&year_from=1900" className="text-sm font-medium text-accent underline-offset-4 hover:underline">All by launch year</Link>}>
          The most recent launches among perfumes whose launch year is recorded and sourced.
        </SectionHeader>
        <Suspense fallback={<ListSkeleton rows={6} label="Loading perfumes" />}>
          <Newest />
        </Suspense>
      </section>

      <section aria-labelledby="accords-h" className="space-y-5">
        <SectionHeader id="accords-h" title="Browse by accord">
          An accord is the overall impression a perfume gives. Pick one to see the perfumes built around it.
        </SectionHeader>
        <Suspense fallback={<ListSkeleton rows={3} label="Loading accords" />}>
          <Accords />
        </Suspense>
      </section>

      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "WebSite",
          name: SITE_NAME,
          url: SITE_URL,
          potentialAction: { "@type": "SearchAction", target: `${SITE_URL}/search?q={search_term_string}`, "query-input": "required name=search_term_string" },
        }}
      />
    </div>
  );
}

const ASSISTANT_ACTIONS = ["Find My Perfume", "Blind Buy Check", "Layer My Collection", "Build My Scent Profile"];

/** PRD §12: the Assistant's entry point. The feature isn't built yet, so it leads to a "coming soon" page. */
function AssistantCard() {
  return (
    <section aria-labelledby="assistant-h"
      className="group card-lift relative overflow-hidden rounded-3xl border border-rule bg-[linear-gradient(120deg,color-mix(in_srgb,var(--peach)_45%,white),color-mix(in_srgb,var(--raspberry)_28%,white)_50%,color-mix(in_srgb,var(--lilac)_70%,white))] p-8 sm:p-10">
      <div className="max-w-xl space-y-4">
        <p className="inline-flex rounded-full bg-surface/80 px-3 py-1 text-xs font-medium text-foreground">Coming soon</p>
        <h2 id="assistant-h" className="font-display text-4xl font-semibold leading-tight sm:text-5xl">
          Meet your Personal Fragrance Assistant
        </h2>
        <p className="text-lg text-foreground/85">Discover fragrances based on what you actually enjoy.</p>
        <Link href="/assistant" className={buttonClass("primary", "h-12 px-7 text-base after:absolute after:inset-0")}>Find My Perfume</Link>
      </div>
      <ul aria-label="What the Assistant will do"
        className="mt-6 flex flex-wrap gap-2 transition-opacity duration-200 md:absolute md:bottom-10 md:right-10 md:mt-0 md:max-w-xs md:flex-col md:items-end md:opacity-0 md:group-hover:opacity-100 md:group-focus-within:opacity-100">
        {ASSISTANT_ACTIONS.map((a) => (
          <li key={a} className="rounded-full bg-surface/90 px-4 py-1.5 text-sm font-medium text-foreground">{a}</li>
        ))}
      </ul>
    </section>
  );
}

async function Newest() {
  // Only perfumes with a recorded launch year: an undated perfume isn't a "latest release".
  const res = await loadOptional(
    api.GET("/api/v1/perfumes", { params: { query: { sort: "-release_year", year_from: 1900, limit: 6 } } }),
  );
  if (!res) return <p className="text-sm text-muted">Perfumes couldn&apos;t be loaded right now.</p>;
  if (res.data.length === 0) return <p className="text-sm text-muted">No launch years recorded yet.</p>;
  return <PerfumeList perfumes={res.data} label="Latest releases" />;
}

async function Accords() {
  const accords = await loadOptional(api.GET("/api/v1/accords"));
  if (!accords) return <p className="text-sm text-muted">Accords couldn&apos;t be loaded right now.</p>;
  return (
    <ul className="flex flex-wrap gap-2.5">
      {accords.map((a) => (
        <li key={a.slug}><AccordChip name={a.name} tone={a.slug} href={`/accords/${a.slug}`} /></li>
      ))}
    </ul>
  );
}
