import type { Metadata } from "next";
import { DraftNotice, Prose } from "@/components/prose";
import { PageHeading } from "@/components/ui";

export const metadata: Metadata = {
  title: "Privacy",
  description: "What The Perfume Dictionary does and doesn't collect.",
  alternates: { canonical: "/privacy" },
  robots: { index: false },
};

// DRAFT (2026-12-12): written from what the site does today; to be reviewed by the owner before launch. Not legal advice.
export default function PrivacyPage() {
  return (
    <div className="space-y-10">
      <PageHeading title="Privacy">In short: you can use the dictionary without an account, and we don&apos;t track you.</PageHeading>
      <DraftNotice>Draft — this page is being reviewed before the site launches.</DraftNotice>
      <Prose>
        <h2>What we collect</h2>
        <ul>
          <li>No accounts: you don&apos;t need to sign up, and we don&apos;t ask for your name or email.</li>
          <li>No cookies, analytics or advertising trackers are set by this site.</li>
          <li>Searches you type are used to show results and are not stored against you.</li>
        </ul>
        <h2>Server logs</h2>
        <p>
          Like any website, the servers that host it record basic technical information about requests (such as IP address,
          browser type and the page requested) to keep the service running and secure. These logs are kept only for a short
          period by our hosting provider.
        </p>
        <h2>Future features</h2>
        <p>
          Planned features such as the Personal Fragrance Assistant and saving your collection will need some personal data.
          Before they launch, this page will explain exactly what is collected, why, how long it is kept, and how to delete it.
        </p>
        <h2>Contact</h2>
        <p>Questions about privacy: [contact email to be added before launch].</p>
      </Prose>
    </div>
  );
}
