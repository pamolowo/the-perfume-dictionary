import type { Metadata } from "next";
import { Suspense } from "react";
import { Directory } from "@/components/directory";
import { ListSkeleton } from "@/components/states";
import { PageHeading } from "@/components/ui";
import { api, load } from "@/lib/api";
import { loadAll } from "@/lib/paging";
import { countryName, one } from "@/lib/format";

export const metadata: Metadata = {
  title: "Perfume houses",
  description: "Every perfume house in the dictionary, with where they're based and how many of their perfumes we list.",
  alternates: { canonical: "/brands" },
};

export default function BrandsPage({ searchParams }: PageProps<"/brands">) {
  return (
    <div className="space-y-10">
      <PageHeading title="Houses">The perfume houses in the dictionary: search by name or browse A–Z.</PageHeading>
      <Suspense fallback={<ListSkeleton rows={9} label="Loading houses" />}>
        <Brands searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

async function Brands({ searchParams }: Pick<PageProps<"/brands">, "searchParams">) {
  const q = one((await searchParams).q)?.trim().slice(0, 100) ?? "";
  const brands = await loadAll((cursor) =>
    load(api.GET("/api/v1/brands", { params: { query: { limit: 100, ...(cursor ? { cursor } : {}) } } })),
  );
  const items = brands.map((b) => ({
    href: `/brands/${b.slug}`,
    name: b.name,
    meta: [countryName(b.country), `${b.perfume_count} perfume${b.perfume_count === 1 ? "" : "s"}`].filter(Boolean).join(" · "),
  }));
  return <Directory label="Houses" items={items} q={q} path="/brands" searchLabel="Search houses" placeholder="Search houses — e.g. Lattafa, Guerlain" />;
}
