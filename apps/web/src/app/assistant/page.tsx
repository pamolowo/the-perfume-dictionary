import type { Metadata } from "next";
import type * as React from "react";
import Link from "next/link";
import { PageHeading, buttonClass } from "@/components/ui";

export const metadata: Metadata = {
  title: "Personal Fragrance Assistant",
  description: "Coming soon: find perfumes based on what you actually enjoy, check a blind buy, layer your collection and build your scent profile.",
  alternates: { canonical: "/assistant" },
};

const Icon = ({ d }: { d: string }) => (
  <svg aria-hidden viewBox="0 0 24 24" className="size-6 text-foreground" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
    <path d={d} />
  </svg>
);
// Simple line icons (refinement PRD §28): sparkle-search, bag-check, overlapping drops, profile.
const ICONS = {
  find: "M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15Zm5.3-2.2L21 21M10.5 6.5l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z",
  blind: "M5 8h14l-1.2 12.2a1 1 0 0 1-1 .8H7.2a1 1 0 0 1-1-.8zM9 8V6a3 3 0 0 1 6 0v2M9.5 14.5l1.8 1.8 3.4-3.6",
  layer: "M9 3.5s-4.5 5-4.5 8.3a4.5 4.5 0 0 0 9 0C13.5 8.5 9 3.5 9 3.5ZM15 6.5s4.5 5 4.5 8.3a4.5 4.5 0 0 1-6.8 3.9",
  profile: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-7 8.5c.8-3.4 3.7-5.5 7-5.5s6.2 2.1 7 5.5",
};
// Soft card colours (refinement PRD §26); text stays espresso.
const FEATURES = [
  { title: "Find My Perfume", bg: "#fff0e8", icon: ICONS.find, text: "Tell it a few perfumes you love and what you're in the mood for; it suggests perfumes from the dictionary and explains why, using their notes and accords." },
  { title: "Blind Buy Check", bg: "#ffe4ee", icon: ICONS.blind, text: "Before buying something you haven't smelled, compare it with what you already enjoy: shared notes, accords and family." },
  { title: "Layer My Collection", bg: "#f2ebfa", icon: ICONS.layer, text: "Ideas for wearing two of your perfumes together, including how their notes and accords complement each other and suggested spray ratios." },
  { title: "Build My Scent Profile", bg: "#e6f5f0", icon: ICONS.profile, text: "Your favourite notes, accords and families in one place, in the same colours you see across the dictionary." },
];

export default function AssistantPage() {
  return (
    <div className="space-y-12">
      <PageHeading eyebrow={<span className="font-medium text-accent">Coming soon</span>} title="Personal Fragrance Assistant">
        Discover fragrances based on what you actually enjoy. We&apos;re building it on top of the dictionary, so every
        suggestion will come with the notes and accords behind it.
      </PageHeading>
      <ul className="grid gap-4 sm:grid-cols-2">
        {FEATURES.map((f) => (
          <li key={f.title} style={{ "--card": f.bg } as React.CSSProperties}
            className="assistant-card rounded-xl border p-6">
            <Icon d={f.icon} />
            <h2 className="mt-3 font-display text-2xl font-semibold">{f.title}</h2>
            <p className="mt-2 text-muted">{f.text}</p>
          </li>
        ))}
      </ul>
      <p className="text-muted">
        It isn&apos;t available yet. Until then, the dictionary already lets you explore by note, accord and house.
      </p>
      <p className="flex flex-wrap gap-3">
        <Link href="/perfumes" className={buttonClass("primary")}>Browse perfumes</Link>
        <Link href="/accords" className={buttonClass("outline")}>Explore accords</Link>
      </p>
    </div>
  );
}
