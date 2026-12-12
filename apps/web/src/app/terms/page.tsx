import type { Metadata } from "next";
import Link from "next/link";
import { DraftNotice, Prose } from "@/components/prose";
import { PageHeading } from "@/components/ui";

export const metadata: Metadata = {
  title: "Terms",
  description: "The terms for using The Perfume Dictionary.",
  alternates: { canonical: "/terms" },
  robots: { index: false },
};

// DRAFT (2026-12-12): plain-language outline for the owner to review before launch. Not legal advice.
export default function TermsPage() {
  return (
    <div className="space-y-10">
      <PageHeading title="Terms">The ground rules for using the dictionary.</PageHeading>
      <DraftNotice>Draft — this page is being reviewed before the site launches.</DraftNotice>
      <Prose>
        <h2>Information, not advice</h2>
        <p>
          The Perfume Dictionary describes perfumes from published sources. We work to keep it accurate, but details can be
          incomplete or change (perfumes are reformulated), so please check with the perfume house before relying on
          something important, such as an ingredient you need to avoid.
        </p>
        <h2>Content and credits</h2>
        <p>
          Perfume data from the Scento Perfume Database is used under CC BY 4.0, and data from Wikidata under CC0; see{" "}
          <Link href="/about/data-sources">Data sources</Link>. Perfume and brand names belong to their owners; using them here
          to describe perfumes doesn&apos;t imply any endorsement.
        </p>
        <h2>Fair use of the site</h2>
        <p>Please don&apos;t try to disrupt the service or scrape it at a rate that affects other visitors.</p>
        <h2>Changes</h2>
        <p>We may update these terms as the site grows; the date of the latest version will be shown here.</p>
        <h2>Governing law</h2>
        <p>[To be confirmed before launch.]</p>
      </Prose>
    </div>
  );
}
