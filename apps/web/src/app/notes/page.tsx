import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { ListSkeleton } from "@/components/states";
import { Input, PageHeading, buttonClass } from "@/components/ui";
import { api, load } from "@/lib/api";
import { loadAll } from "@/lib/paging";
import { humanise, one } from "@/lib/format";
import { toneStyle } from "@/lib/scent";
import { ToneDot } from "@/components/accord-chip";

export const metadata: Metadata = {
  title: "Notes dictionary",
  description: "Perfume notes from bergamot to vetiver, grouped by family, with their other names.",
  alternates: { canonical: "/notes" },
};

export default function NotesPage({ searchParams }: PageProps<"/notes">) {
  return (
    <div className="space-y-10">
      <PageHeading title="Notes">
        The raw materials and impressions perfumes are described with, grouped by family. Many have other names: search
        for orris and you&apos;ll find iris.
      </PageHeading>
      <Suspense fallback={<ListSkeleton rows={12} label="Loading notes" />}>
        <Notes searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

async function Notes({ searchParams }: Pick<PageProps<"/notes">, "searchParams">) {
  const q = one((await searchParams).q)?.trim().slice(0, 100) ?? "";
  // Every note, grouped by family: follow the API's pages (100 at a time) to the end.
  const page = (query: { q?: string }) => loadAll((cursor) =>
    load(api.GET("/api/v1/notes", { params: { query: { limit: 100, ...query, ...(cursor ? { cursor } : {}) } } })));
  // A search keeps the whole dictionary on screen and highlights the matches in place (refinement PRD §19).
  // Matching uses the API, so a note's other names count: "orris" finds Iris.
  const [notes, matches] = await Promise.all([page({}), q ? page({ q }) : Promise.resolve([])]);
  const matched = new Set(matches.map((n) => n.slug));
  const byFamily = new Map<string, typeof notes>();
  for (const n of notes) byFamily.set(n.family, [...(byFamily.get(n.family) ?? []), n]);
  const families = [...byFamily.keys()].sort();

  return (
    <div className="space-y-10">
      <form action="/notes" role="search" className="flex max-w-xl gap-3 rounded-full border border-rule-strong bg-surface p-1.5 focus-within:border-accent">
        <label htmlFor="notes-q" className="sr-only">Search notes</label>
        <Input id="notes-q" name="q" type="search" defaultValue={q} placeholder="Search notes — e.g. vanilla, rose, orris"
          className="h-11 rounded-full border-0 bg-transparent px-5 text-base focus:outline-none" />
        <button type="submit" className={buttonClass("primary", "h-11 px-6")}>Search</button>
      </form>
      {q && (
        <div className="space-y-2 text-sm" aria-live="polite">
          <p className="text-muted">
            {matches.length} note{matches.length === 1 ? "" : "s"} matching “{q}”{matches.length ? ", highlighted below" : ""}.{" "}
            <Link href="/notes" className="underline">Clear search</Link>
          </p>
          {matches.length > 0 && (
            <p className="flex flex-wrap gap-x-3 gap-y-1">
              <span className="text-muted">Jump to:</span>
              {matches.map((n) => <a key={n.slug} href={`#note-${n.slug}`} className="font-medium text-accent underline underline-offset-4">{n.name}</a>)}
            </p>
          )}
        </div>
      )}
      <div>
        {families.map((family) => {
          const list = byFamily.get(family)!;
          return (
            <section key={family} aria-labelledby={`fam-${family}`} style={toneStyle(family)}
              className="family-rule scroll-mt-24 border-t py-8 first:border-t-0 first:pt-2 sm:py-9">
              <div className="mb-4 flex flex-wrap items-baseline gap-x-4 gap-y-1">
                <h2 id={`fam-${family}`} className="flex items-center gap-2.5 font-display text-[1.75rem] font-semibold leading-none">
                  <ToneDot tone={family} />{humanise(family)}
                </h2>
                <span className="text-xs text-subtle">{list.length} note{list.length === 1 ? "" : "s"}</span>
              </div>
              <ul className="flex flex-wrap gap-x-5 gap-y-2">
                {list.map((n) => (
                  <li key={n.slug} id={`note-${n.slug}`} className="scroll-mt-28">
                    {matched.has(n.slug) ? (
                      <mark className="rounded-md bg-accent-wash px-1.5 py-0.5">
                        <Link href={`/notes/${n.slug}`} className="text-[15px] font-semibold text-accent underline underline-offset-4">{n.name}</Link>
                      </mark>
                    ) : (
                      <Link href={`/notes/${n.slug}`} className="tone-link text-[15px]">{n.name}</Link>
                    )}
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </div>
    </div>
  );
}
