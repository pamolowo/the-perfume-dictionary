import Link from "next/link";
import type { Schemas } from "@tpd/api-client";
import { AccordChip } from "@/components/accord-chip";
import { cardClass } from "@/components/ui";

type Perfume = Schemas["PerfumeSummary"];

/** Fragrance card (PRD §13, §17): name leads, then house · year, then the family as a coloured chip. */
export function PerfumeEntry({ perfume, headingLevel = 3 }: { perfume: Perfume; headingLevel?: 2 | 3 }) {
  const H = headingLevel === 2 ? "h2" : "h3";
  return (
    <article className={cardClass(true, "group relative flex h-full flex-col gap-2 p-5")}>
      <H className="font-display text-2xl font-semibold leading-tight">
        <Link href={`/perfumes/${perfume.slug}`} className="after:absolute after:inset-0 after:rounded-2xl group-hover:text-accent">
          {perfume.name}
        </Link>
      </H>
      <p className="text-sm text-muted">
        {perfume.brand.name}
        {perfume.release_year ? <> · <span className="tabular">{perfume.release_year}</span></> : ""}
      </p>
      {perfume.family && (
        <p className="mt-auto pt-1"><AccordChip name={perfume.family.name} tone={perfume.family.slug} size="sm" /></p>
      )}
    </article>
  );
}

/** headingLevel: 2 when the list sits directly under the page title, 3 when it sits under a section heading. */
export function PerfumeList({ perfumes, label, headingLevel = 3 }: { perfumes: Perfume[]; label?: string; headingLevel?: 2 | 3 }) {
  return (
    <ul aria-label={label} className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {perfumes.map((p) => (
        <li key={p.id}>
          <PerfumeEntry perfume={p} headingLevel={headingLevel} />
        </li>
      ))}
    </ul>
  );
}
