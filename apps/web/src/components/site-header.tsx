import Link from "next/link";
import { Suspense } from "react";
import { cn } from "@/lib/cn";
import { NavLinks, type NavItem } from "@/components/nav-links";

export const NAV: NavItem[] = [
  { href: "/perfumes", label: "Perfumes" },
  { href: "/notes", label: "Notes" },
  { href: "/accords", label: "Accords" },
  { href: "/brands", label: "Houses" },
  { href: "/perfumers", label: "Perfumers" },
];
const HEADER_NAV: NavItem[] = [...NAV, { href: "/assistant", label: "Assistant", accent: true }];

/** Same links without the "current page" marker: shown while the pathname is resolved (Next.js cache components). */
function PlainLinks({ items, variant }: { items: NavItem[]; variant: "desktop" | "mobile" }) {
  return items.map((n) => (
    <Link key={n.href} href={n.href} className={cn(
      variant === "desktop" ? "-my-2 inline-block py-2 font-medium" : "border-b border-rule py-3 font-display text-2xl last:border-0",
      n.accent ? "text-accent" : "text-foreground hover:text-accent")}>
      {n.label}
    </Link>
  ));
}

function Nav({ variant }: { variant: "desktop" | "mobile" }) {
  return (
    <Suspense fallback={<PlainLinks items={HEADER_NAV} variant={variant} />}>
      <NavLinks items={HEADER_NAV} variant={variant} />
    </Suspense>
  );
}

function SearchIcon() {
  return (
    <svg aria-hidden viewBox="0 0 24 24" className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-subtle" fill="none" stroke="currentColor" strokeWidth="2">
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.5-3.5" />
    </svg>
  );
}

/** Light header, sticky on desktop (PRD §24). Works without JavaScript: the mobile menu is a native <details>. */
export function SiteHeader() {
  return (
    <header className="z-30 border-b border-rule bg-background/95 backdrop-blur md:sticky md:top-0">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-[max(1rem,env(safe-area-inset-left))]">
        <Link href="/" className="-my-2 py-2 font-display text-[1.5rem] font-semibold leading-none tracking-tight text-foreground">
          The Perfume Dictionary
        </Link>
        <nav aria-label="Main" className="ml-auto hidden items-center gap-6 text-sm md:flex">
          <Nav variant="desktop" />
          <form action="/search" role="search" className="relative">
            <label htmlFor="header-q" className="sr-only">Search perfumes, notes and houses</label>
            <SearchIcon />
            <input id="header-q" name="q" type="search" placeholder="Search" required
              className="h-9 w-40 rounded-full border border-rule-strong bg-surface pl-9 pr-3 text-sm placeholder:text-subtle focus:border-accent lg:w-52" />
          </form>
        </nav>
        <details className="group relative ml-auto md:hidden">
          <summary className="cursor-pointer list-none rounded-full border border-rule-strong bg-surface px-4 py-2 text-sm font-medium [&::-webkit-details-marker]:hidden">
            <span className="group-open:hidden">Menu</span>
            <span className="hidden group-open:inline">Close</span>
          </summary>
          <div className="absolute right-0 top-12 z-20 w-[min(20rem,calc(100vw-2rem))] space-y-4 rounded-2xl border border-rule bg-surface p-4 shadow-lg">
            <form action="/search" role="search">
              <label htmlFor="mobile-q" className="sr-only">Search perfumes, notes and houses</label>
              <input id="mobile-q" name="q" type="search" placeholder="Search perfumes, notes, houses" required
                className="h-11 w-full rounded-full border border-rule-strong bg-surface px-4 text-base" />
            </form>
            <nav aria-label="Mobile" className="flex flex-col">
              <Nav variant="mobile" />
            </nav>
          </div>
        </details>
      </div>
    </header>
  );
}
