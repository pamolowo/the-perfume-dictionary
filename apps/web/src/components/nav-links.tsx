"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/cn";

export type NavItem = { href: string; label: string; accent?: boolean };

/** Main navigation with the current section marked (raspberry + aria-current), PRD §24–25. */
export function NavLinks({ items, variant }: { items: NavItem[]; variant: "desktop" | "mobile" }) {
  const path = usePathname() ?? "/";
  return items.map((n) => {
    const active = path === n.href || path.startsWith(`${n.href}/`);
    return (
      <Link
        key={n.href}
        href={n.href}
        aria-current={active ? "page" : undefined}
        className={cn(
          variant === "desktop"
            ? "relative -my-2 inline-block py-2 font-medium after:absolute after:inset-x-0 after:bottom-0 after:h-0.5 after:origin-left after:scale-x-0 after:rounded-full after:bg-accent after:transition-transform hover:after:scale-x-100"
            : "border-b border-rule py-3 font-display text-2xl last:border-0",
          active ? "text-accent after:scale-x-100" : n.accent ? "text-accent" : "text-foreground hover:text-accent",
        )}
      >
        {n.label}
      </Link>
    );
  });
}
