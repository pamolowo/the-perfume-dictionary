import Link from "next/link";
import { EmptyState } from "@/components/states";
import { buttonClass, Input } from "@/components/ui";

export type DirectoryItem = { href: string; name: string; meta?: string };

const fold = (s: string) => s.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
const letterOf = (name: string) => {
  const c = fold(name).trim().charAt(0).toUpperCase();
  return c >= "A" && c <= "Z" ? c : "#";
};
const LETTERS = [..."ABCDEFGHIJKLMNOPQRSTUVWXYZ", "#"];

/** Search + A–Z browsing for a whole collection (PRD §22–23): houses, perfumers. Works without JavaScript. */
export function Directory({ label, items, q, path, searchLabel, placeholder }: {
  label: string; items: DirectoryItem[]; q: string; path: string; searchLabel: string; placeholder: string;
}) {
  const shown = q ? items.filter((i) => fold(i.name).includes(fold(q))) : items;
  const groups = new Map<string, DirectoryItem[]>();
  for (const i of shown) groups.set(letterOf(i.name), [...(groups.get(letterOf(i.name)) ?? []), i]);

  return (
    <div className="space-y-8">
      <form action={path} role="search" className="flex max-w-xl gap-3 rounded-full border border-rule-strong bg-surface p-1.5 focus-within:border-accent">
        <label htmlFor="dir-q" className="sr-only">{searchLabel}</label>
        <Input id="dir-q" name="q" type="search" defaultValue={q} placeholder={placeholder}
          className="h-11 rounded-full border-0 bg-transparent px-5 text-base focus:outline-none" />
        <button type="submit" className={buttonClass("primary", "h-11 px-6")}>Search</button>
      </form>

      <nav aria-label="Browse A to Z" className="flex flex-wrap gap-1.5">
        {LETTERS.map((L) =>
          groups.has(L) ? (
            <a key={L} href={`#letter-${L}`} className="grid size-9 place-items-center rounded-full border border-rule-strong bg-surface text-sm font-medium hover:border-accent hover:text-accent">{L}</a>
          ) : (
            <span key={L} aria-hidden className="grid size-9 place-items-center rounded-full text-sm text-subtle/60">{L}</span>
          ),
        )}
      </nav>

      <p className="text-sm text-muted" aria-live="polite">
        {q ? <>{shown.length} of {items.length} matching “{q}”. <Link href={path} className="underline">Show all</Link></> : `${items.length} in the dictionary.`}
      </p>

      {shown.length === 0 ? (
        <EmptyState title={`No ${label.toLowerCase()} match “${q}”`}>Try another spelling, or browse A–Z.</EmptyState>
      ) : (
        <section aria-label={label} className="space-y-10">
          {LETTERS.filter((L) => groups.has(L)).map((L) => (
            <div key={L} id={`letter-${L}`} className="scroll-mt-24 space-y-2">
              <h2 className="font-display text-3xl font-semibold text-raspberry">{L}</h2>
              {/* Directories are reference lists: open entries with thin rules, not cards (refinement PRD §35). */}
              <ul className="grid gap-x-8 sm:grid-cols-2 lg:grid-cols-3">
                {groups.get(L)!.map((i) => (
                  <li key={i.href} className="family-rule group relative border-t py-3">
                    <h3 className="font-display text-xl font-semibold leading-tight">
                      <Link href={i.href} className="after:absolute after:inset-0 group-hover:text-accent">{i.name}</Link>
                    </h3>
                    {i.meta && <p className="text-sm text-muted">{i.meta}</p>}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
