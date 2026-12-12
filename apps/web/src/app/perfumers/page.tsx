import type { Metadata } from "next";
import { Suspense } from "react";
import { Directory } from "@/components/directory";
import { ListSkeleton } from "@/components/states";
import { PageHeading } from "@/components/ui";
import { api, load } from "@/lib/api";
import { one } from "@/lib/format";
import { loadAll } from "@/lib/paging";

export const metadata: Metadata = {
  title: "Perfumers",
  description: "The noses behind the perfumes in the dictionary.",
  alternates: { canonical: "/perfumers" },
};

export default function PerfumersPage({ searchParams }: PageProps<"/perfumers">) {
  return (
    <div className="space-y-10">
      <PageHeading title="Perfumers">The noses behind the perfumes: search by name or browse A–Z.</PageHeading>
      <Suspense fallback={<ListSkeleton rows={6} label="Loading perfumers" />}>
        <Perfumers searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

async function Perfumers({ searchParams }: Pick<PageProps<"/perfumers">, "searchParams">) {
  const q = one((await searchParams).q)?.trim().slice(0, 100) ?? "";
  const perfumers = await loadAll((cursor) =>
    load(api.GET("/api/v1/perfumers", { params: { query: { limit: 100, ...(cursor ? { cursor } : {}) } } })),
  );
  const items = perfumers.map((p) => ({ href: `/perfumers/${p.slug}`, name: p.name }));
  return <Directory label="Perfumers" items={items} q={q} path="/perfumers" searchLabel="Search perfumers" placeholder="Search perfumers — e.g. Quentin Bisch" />;
}
