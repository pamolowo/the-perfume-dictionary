import type { Metadata } from "next";
import Link from "next/link";
import { AccordChip } from "@/components/accord-chip";
import { Suspense } from "react";
import type { Schemas } from "@tpd/api-client";
import { AccordBars } from "@/components/accord-bars";
import { Breadcrumbs } from "@/components/breadcrumbs";
import { JsonLd } from "@/components/json-ld";
import { NotePyramid } from "@/components/note-pyramid";
import { HeadingSkeleton } from "@/components/states";
import { Badge } from "@/components/ui";
import { api, load, loadOptional } from "@/lib/api";
import { concentrationLabel, longDate } from "@/lib/format";
import { absoluteUrl } from "@/lib/site";

const getPerfume = (slug: string) => api.GET("/api/v1/perfumes/{id_or_slug}", { params: { path: { id_or_slug: slug } } });

export async function generateMetadata({ params }: PageProps<"/perfumes/[slug]">): Promise<Metadata> {
  const { slug } = await params;
  const p = await loadOptional(getPerfume(slug));
  if (!p) return { title: "Perfume not found", robots: { index: false } };
  const notes = [...p.notes.top, ...p.notes.heart, ...p.notes.base].slice(0, 5).map((n) => n.name).join(", ");
  const description = `${p.name} by ${p.brand.name}${p.release_year ? ` (${p.release_year})` : ""}${p.family ? `, a ${p.family.name.toLowerCase()} fragrance` : ""}.${notes ? ` Notes: ${notes}.` : ""}`;
  return {
    title: `${p.name} by ${p.brand.name}`,
    description,
    alternates: { canonical: `/perfumes/${p.slug}` },
    openGraph: { title: `${p.name} by ${p.brand.name}`, description, url: `/perfumes/${p.slug}` },
    // Fictional sample records must never be indexed as if they were real products.
    robots: p.is_synthetic ? { index: false, follow: true } : undefined,
  };
}

export default function PerfumePage({ params }: PageProps<"/perfumes/[slug]">) {
  return (
    <Suspense fallback={<HeadingSkeleton label="Loading perfume" />}>
      <Perfume params={params} />
    </Suspense>
  );
}

async function Perfume({ params }: Pick<PageProps<"/perfumes/[slug]">, "params">) {
  const { slug } = await params;
  const p = await load(getPerfume(slug));
  return (
    <article className="space-y-16">
      <Breadcrumbs items={[{ name: "Perfumes", href: "/perfumes" }, { name: p.brand.name, href: `/brands/${p.brand.slug}` }, { name: p.name, href: `/perfumes/${p.slug}` }]} />
      <header className="space-y-4">
        <p className="text-sm text-muted">
          <Link href={`/brands/${p.brand.slug}`} className="underline-offset-4 hover:text-accent hover:underline">{p.brand.name}</Link>
        </p>
        <h1 className="font-display text-[clamp(3rem,9vw,6rem)] font-semibold leading-[0.9] tracking-tight">{p.name}</h1>
        <dl className="flex flex-wrap gap-x-8 gap-y-2 text-sm">
          {p.concentration && <Meta label="Concentration"><Link className="hover:text-accent" href={`/perfumes?concentration=${p.concentration}`}>{concentrationLabel(p.concentration)}</Link></Meta>}
          {p.family && <Meta label="Family"><AccordChip name={p.family.name} tone={p.family.slug} href={`/perfumes?family=${p.family.slug}`} size="sm" /></Meta>}
          {p.release_year && <Meta label="Released">{p.release_year}</Meta>}
          {p.perfumers.length > 0 && (
            <Meta label={p.perfumers.length > 1 ? "Perfumers" : "Perfumer"}>
              {p.perfumers.map((pf, i) => (
                <span key={pf.slug}>{i > 0 && ", "}<Link className="hover:text-accent" href={`/perfumers/${pf.slug}`}>{pf.name}</Link></span>
              ))}
            </Meta>
          )}
          {p.gender_positioning && <Meta label="Marketed as">{p.gender_positioning}</Meta>}
        </dl>
        {p.description && <p className="max-w-prose text-lg text-muted">{p.description}</p>}
        {p.is_synthetic && <Badge tone="sample">Sample record: this perfume is fictional</Badge>}
      </header>

      <div className="grid gap-12 lg:grid-cols-[3fr_2fr]">
        <NotePyramid notes={p.notes} />
        <AccordBars accords={p.accords} />
      </div>

      <Bottles variants={p.variants} />
      <Provenance p={p} />
      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "Product",
          name: p.name,
          url: absoluteUrl(`/perfumes/${p.slug}`),
          brand: { "@type": "Brand", name: p.brand.name },
          category: "Fragrance",
          ...(p.description ? { description: p.description } : {}),
          ...(p.release_year ? { releaseDate: String(p.release_year) } : {}),
          ...(p.variants.some((v) => v.gtin) ? { gtin: p.variants.find((v) => v.gtin)!.gtin } : {}),
        }}
      />
    </article>
  );
}

function Meta({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <dt className="text-xs text-subtle">{label}</dt>
      <dd className="first-letter:uppercase">{children}</dd>
    </div>
  );
}

function Bottles({ variants }: { variants: Schemas["VariantOut"][] }) {
  return (
    <section aria-labelledby="bottles-h" className="max-w-xl space-y-4">
      <h2 id="bottles-h" className="font-display text-3xl font-semibold">Bottles</h2>
      {variants.length === 0 ? (
        <p className="text-sm text-muted">No bottle sizes recorded yet.</p>
      ) : (
        <ul className="divide-y divide-rule border-y border-rule">
          {variants.map((v) => (
            <li key={v.id} className="flex items-baseline justify-between gap-4 py-3">
              <span>{concentrationLabel(v.concentration)}{v.edition ? `, ${v.edition}` : ""}</span>
              <span className="tabular text-muted">{v.volume_ml} ml</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

const FACT_LABEL: Record<string, string> = {
  name: "Name", brand: "House", concentration: "Concentration", release_year: "Launch year", perfumers: "Perfumers",
  "notes.top": "Top notes", "notes.heart": "Heart notes", "notes.base": "Base notes", "notes.unordered": "Notes", family: "Family",
  description: "Description",
};

/** Where every fact on the page comes from, and the licence credit the source requires. */
function Provenance({ p }: { p: Schemas["PerfumeDetail"] }) {
  const ds = p.data_source;
  const sources = p.sources ?? [];
  return (
    <aside aria-label="About this record" className="space-y-3 rounded-2xl border border-rule bg-vanilla-2 px-5 py-4 text-sm text-muted">
      <p>
        Source: {ds?.name ?? "not recorded"}
        {ds?.licence_url && <>, licensed <a href={ds.licence_url} className="underline underline-offset-4" rel="license">{ds.licence.split(".")[0]}</a></>}.{" "}
        {p.last_verified_at ? <>Last verified <time dateTime={p.last_verified_at}>{longDate(p.last_verified_at)}</time>.</> : "Not yet verified against the house's own page."}
      </p>
      {ds?.attribution_text && !ds.is_synthetic && (
        <p>Credit: {ds.attribution_text}. Main accords are derived by The Perfume Dictionary from the published notes.</p>
      )}
      {sources.length > 0 && (
        <details>
          <summary className="cursor-pointer">Sources for each fact ({sources.length})</summary>
          <ul className="mt-2 space-y-1">
            {sources.map((s) => (
              <li key={`${s.field}-${s.source}`}>
                {FACT_LABEL[s.field] ?? s.field}:{" "}
                {s.source_url ? <a href={s.source_url} className="underline underline-offset-4">{s.source}</a> : s.source},
                retrieved <time dateTime={s.retrieved_at}>{longDate(s.retrieved_at)}</time>
                {s.verified_at && <>, verified <time dateTime={s.verified_at}>{longDate(s.verified_at)}</time></>}
              </li>
            ))}
          </ul>
        </details>
      )}
    </aside>
  );
}
