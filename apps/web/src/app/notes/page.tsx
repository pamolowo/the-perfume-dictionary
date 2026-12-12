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
  // Show every note, grouped by family: follow the API's pages (100 at a time) to the end.
  const notes = await loadAll((cursor) =>
    load(api.GET("/api/v1/notes", { params: { query: { limit: 100, ...(q ? { q } : {}), ...(cursor ? { cursor } : {}) } } })),
  );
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
      {q && <p className="text-sm text-muted" aria-live="polite">{notes.length} note{notes.length === 1 ? "" : "s"} matching “{q}”. <Link href="/notes" className="underline">Show all</Link></p>}
      <div className="grid gap-4 md:grid-cols-2">
      {families.map((family) => (
        <section key={family} aria-labelledby={`fam-${family}`} style={toneStyle(family)} className="tone-card space-y-3 rounded-2xl border p-5">
          <h2 id={`fam-${family}`} className="flex items-center gap-2.5 font-display text-2xl font-semibold">
            <ToneDot tone={family} className="size-3" />{humanise(family)}
            <span className="ml-auto font-sans text-xs font-medium text-muted">{byFamily.get(family)!.length} notes</span>
          </h2>
          <ul className="flex flex-wrap gap-x-4 gap-y-1.5">
            {byFamily.get(family)!.map((n) => (
              <li key={n.slug}>
                <Link href={`/notes/${n.slug}`} className="text-[15px] underline decoration-foreground/25 underline-offset-4 hover:text-accent hover:decoration-accent">{n.name}</Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
      </div>
    </div>
  );
}
