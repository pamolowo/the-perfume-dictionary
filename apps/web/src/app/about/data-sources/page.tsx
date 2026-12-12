import type { Metadata } from "next";
import { Prose } from "@/components/prose";
import { PageHeading } from "@/components/ui";

export const metadata: Metadata = {
  title: "Data sources",
  description: "Where The Perfume Dictionary's facts come from, under which licences, and how they're credited.",
  alternates: { canonical: "/about/data-sources" },
};

export default function DataSourcesPage() {
  return (
    <div className="space-y-10">
      <PageHeading title="Data sources">Every fact in the dictionary comes from a source we&apos;re allowed to use, and is credited.</PageHeading>
      <Prose>
        <h2>Scento Perfume Database</h2>
        <p>
          Perfume names, houses, concentrations, notes, families and descriptions come from the{" "}
          <a href="https://www.scento.com/perfume-database">Scento Perfume Database</a>, published under the{" "}
          <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">Creative Commons Attribution 4.0</a> licence.
          We import a fixed, checked version of the dataset and credit Scento on every perfume page.
        </p>
        <h2>Wikidata</h2>
        <p>
          Launch years and perfumers are filled in from <a href="https://www.wikidata.org/">Wikidata</a>, whose data is in
          the public domain (<a href="https://creativecommons.org/publicdomain/zero/1.0/" rel="license">CC0</a>). We only add
          a value where we don&apos;t already have one; where Wikidata disagrees with us, a person checks it.
        </p>
        <h2>Sources for each fact</h2>
        <p>
          Every perfume page has a <strong>Sources for each fact</strong> section listing where each detail came from and
          when we retrieved it. Main accords are worked out by us from the published notes and are labelled as such.
        </p>
        <h2>What we don&apos;t use</h2>
        <p>
          We don&apos;t copy content from sites whose terms forbid it, including perfume review databases and retailer
          sites, and we don&apos;t publish reviews, ratings, prices or photos we don&apos;t have the rights to.
        </p>
        <h2>Corrections</h2>
        <p>
          Spotted a mistake? Please open an issue on our{" "}
          <a href="https://github.com/pamolowo/the-perfume-dictionary/issues">GitHub project</a> with the perfume and a link to
          the house&apos;s own page.
        </p>
      </Prose>
    </div>
  );
}
