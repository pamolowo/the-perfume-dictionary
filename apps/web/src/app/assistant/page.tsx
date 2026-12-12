import type { Metadata } from "next";
import Link from "next/link";
import { PageHeading, buttonClass } from "@/components/ui";

export const metadata: Metadata = {
  title: "Personal Fragrance Assistant",
  description: "Coming soon: find perfumes based on what you actually enjoy, check a blind buy, layer your collection and build your scent profile.",
  alternates: { canonical: "/assistant" },
};

const FEATURES = [
  { title: "Find My Perfume", tone: "var(--peach)", text: "Tell it a few perfumes you love and what you're in the mood for; it suggests perfumes from the dictionary and explains why, using their notes and accords." },
  { title: "Blind Buy Check", tone: "var(--raspberry)", text: "Before buying something you haven't smelled, compare it with what you already enjoy: shared notes, accords and family." },
  { title: "Layer My Collection", tone: "var(--lilac)", text: "Ideas for wearing two of your perfumes together, from how their accords combine. Suggestions, never chemistry." },
  { title: "Build My Scent Profile", tone: "var(--mint)", text: "Your favourite notes, accords and families in one place, in the same colours you see across the dictionary." },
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
          <li key={f.title} className="rounded-2xl border border-rule p-6" style={{ background: `color-mix(in srgb, ${f.tone} 18%, white)` }}>
            <h2 className="font-display text-2xl font-semibold">{f.title}</h2>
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
