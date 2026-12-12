import type * as React from "react";

/** Long-form text pages (about, legal): readable measure, editorial headings. */
export function Prose({ children }: { children: React.ReactNode }) {
  return (
    <div className="max-w-prose space-y-5 text-[17px] leading-relaxed text-foreground [&_a]:text-accent [&_a]:underline [&_a]:underline-offset-4 [&_h2]:pt-4 [&_h2]:font-display [&_h2]:text-3xl [&_h2]:font-semibold [&_li]:ml-5 [&_li]:list-disc [&_ul]:space-y-2">
      {children}
    </div>
  );
}

export function DraftNotice({ children }: { children: React.ReactNode }) {
  return <p role="note" className="rounded-2xl border border-butter bg-[color-mix(in_srgb,var(--butter)_22%,white)] px-5 py-3 text-sm">{children}</p>;
}
