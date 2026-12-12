import type { Metadata } from "next";
import { Prose } from "@/components/prose";
import { PageHeading } from "@/components/ui";

export const metadata: Metadata = {
  title: "Methodology",
  description: "How The Perfume Dictionary turns source data into perfume pages: notes, accords, families and launch years.",
  alternates: { canonical: "/about/methodology" },
};

export default function MethodologyPage() {
  return (
    <div className="space-y-10">
      <PageHeading title="Methodology">How a perfume page is put together, and what each part does and doesn&apos;t tell you.</PageHeading>
      <Prose>
        <h2>Notes</h2>
        <p>
          Notes are shown as the source publishes them: top notes (the first impression), heart notes (the character over the
          next few hours) and base notes (what lingers). Some perfumes are listed with notes but no top, heart and base; we
          show those as a plain list and say so.
        </p>
        <h2>Main accords</h2>
        <p>
          An accord is the overall impression several notes create together. We work out each perfume&apos;s main accords
          from its notes: every note contributes to the accords it&apos;s known for, base notes count a little more than top
          notes because they last longer, and the results are scaled from &ldquo;subtle&rdquo; to &ldquo;dominant&rdquo;.
          This describes how prominent an accord is <em>likely</em> to be. It isn&apos;t a lab measurement, and it can&apos;t
          tell you how long a perfume lasts or how far it projects.
        </p>
        <h2>Families</h2>
        <p>
          Each perfume is placed in one of eight families (floral, fresh, woody, amber, gourmand, leather, chypre, fougère),
          translated from the source&apos;s own classification. Where the source&apos;s family has no counterpart among ours,
          we use its second family, or leave the family empty rather than guess.
        </p>
        <h2>Launch years and &ldquo;Latest releases&rdquo;</h2>
        <p>
          A launch year is shown only when a source records it. &ldquo;Latest releases&rdquo; lists the newest perfumes among
          those with a recorded year, so an undated perfume is never presented as new.
        </p>
        <h2>Checks</h2>
        <p>
          Imports are checked automatically for unknown houses, unclear concentrations, missing notes and possible
          duplicates; anything doubtful waits for a person. Pages say whether a record has been checked against the
          perfume house&apos;s own website yet.
        </p>
      </Prose>
    </div>
  );
}
