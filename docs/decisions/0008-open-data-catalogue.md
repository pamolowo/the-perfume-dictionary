# 0008 — Real catalogue from open data, through a reviewed import pipeline

Status: accepted (owner decision, 2026-11-29). Plan: "Phase 1.5 — Curated Fragrance Catalogue: Audit & Plan".

**Context.** The site needs real perfumes (target 750: 250 designer, 200 niche, 200 Middle Eastern, 100 affordable).
Fragrantica forbids scraping and reuse without a written licence; datasets derived from Fragrantica or Parfumo
(FragDB, ParfumDB) inherit that problem; some commercial APIs publish no redistribution terms or fill gaps with
machine-predicted values.

**Decision.**
1. Primary source: the **Scento Perfume Database** dataset (CC BY 4.0), read from its GitHub repository at a pinned
   commit with SHA-256-verified files (`data/catalogue/sources.lock.json`). Scento's API and MCP server are for
   lookups only: their terms forbid copying them wholesale to rebuild a competing catalogue.
2. Wikidata (CC0) may add identifiers and facts later; brand pages are cited by hand to verify records.
3. What enters the catalogue is chosen in `data/catalogue/manifest.csv` by a stated rule and approved by the owner,
   row by row (`proposed` → `approved`).
4. An offline pipeline (`python -m app.catalogue_import`) stages, normalises, matches and publishes. The API never
   calls a provider. Re-running is a no-op. Unknown houses, unmapped concentrations, missing pyramids and near-duplicate
   names (trigram ≥ 0.7, calibrated on real names) open review items; nothing is merged or guessed.
5. Every published fact has a `fact_sources` row (source, URL, retrieval date); the site shows the licence credit and
   the per-fact sources. Accords are derived from the cited pyramid and labelled `derived`.
6. Scento's 14 families are mapped to our 8 (table in `app/catalogue_import/normalise.py`). No Scento family maps to
   Chypre or Fougère; the owner keeps all 8 families (2026-11-30) and those two are filled by hand-researched records.
7. **A person checks every record against the perfume house's own page before it is published** (owner decision,
   2026-11-30). The manifest records the page, the facts confirmed, who and when; publish refuses unchecked rows and
   pages that are not the house's own. Confirmed facts get a second, verified citation.
   **Deferred the same day by the owner:** `make catalogue-publish` passes `--skip-house-check`, so approved rows
   publish unchecked; they show "Not yet verified against the house's own page", each run's report states how many
   went live unchecked, and checks recorded later still add verified citations. Re-enable by removing the flag.
8. Owner segment decisions override the source's house type where they differ: Amouage is Middle Eastern.
9. "Inspired by" / "dupe" relations are rejected by a database check constraint (ADR 0006).

**Consequences.** Designer, niche and Middle Eastern targets can be met from one CC BY source (609 / 546 / 324
candidates). Affordable houses are thin (≈29 candidates; none from Zara, Bath & Body Works, The Body Shop) and need
hand research via `ManualCsv` (approved by the owner, 2026-11-30), each record cited to the house's own page.
Publishing pace is set by how fast a person can check records, by design. Launch years and perfumers are sparse (5 %) because Scento fills them only when
verified; we show them only where cited.
