import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { ListSkeleton } from "@/components/states";
import { PageHeading } from "@/components/ui";
import { api, load } from "@/lib/api";
import { toneStyle } from "@/lib/scent";
import { ToneDot } from "@/components/accord-chip";

export const metadata: Metadata = {
  title: "Accords",
  description: "The main scent accords, from woody and citrus to gourmand and leather, and the perfumes where each stands out.",
  alternates: { canonical: "/accords" },
};

export default function AccordsPage() {
  return (
    <div className="space-y-10">
      <PageHeading title="Accords">
        An accord is the overall impression several notes create together: woody, citrus, powdery. It&apos;s the quickest
        way to describe what a perfume smells like.
      </PageHeading>
      <Suspense fallback={<ListSkeleton rows={9} label="Loading accords" />}>
        <Accords />
      </Suspense>
    </div>
  );
}

async function Accords() {
  const accords = await load(api.GET("/api/v1/accords"));
  return (
    <ul aria-label="Accords" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {accords.map((a) => (
        <li key={a.slug} style={toneStyle(a.slug)} className="tone-card card-lift group relative flex flex-col gap-2 rounded-2xl border p-5">
          <h2 className="flex items-center gap-2.5 font-display text-2xl font-semibold">
            <ToneDot tone={a.slug} className="size-3" />
            <Link href={`/accords/${a.slug}`} className="after:absolute after:inset-0 after:rounded-2xl group-hover:text-accent">{a.name}</Link>
          </h2>
          {a.description && <p className="text-sm text-muted">{a.description}</p>}
          <p aria-hidden className="mt-auto pt-2 text-sm font-medium text-accent">Explore {a.name.toLowerCase()} perfumes →</p>
        </li>
      ))}
    </ul>
  );
}
