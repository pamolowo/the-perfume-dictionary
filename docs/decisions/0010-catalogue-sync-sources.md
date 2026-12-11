# 0010 — Keeping the catalogue current: licensed fact sources and lead-only watchers

Status: accepted (owner decision, 2026-12-11). Builds on ADR 0008 and 0009.

**Context.** The owner wants the dictionary to update itself from perfume databases, house (designer) sites and
marketing sites. Most perfume database APIs don't allow copying their data into ours (Scento's API: lookups only;
FragDB/ParfumDB: Fragrantica-derived; Fragella: machine-predicted values). House sites' terms often forbid automated
copying, and their product catalogues can be protected as databases in the UK/EU even where single facts aren't;
descriptions and photos are copyrighted. Press-release feeds are published for others to pick up.

**Decision.**
1. Every source is listed in `data/catalogue/sources.toml` with its terms URL, the date a person read them, licence,
   and an on/off switch. The tool refuses to run a source that doesn't meet the rules (`make catalogue-sources`).
2. **Fact sources** — only CC0 data (Wikidata) — may write launch years and perfumers for perfumes we already have,
   each with a citation and the Wikidata ID. They never overwrite a value we hold; a disagreement becomes a lead.
   Wikidata items are found through our houses' names (P1716 brand / P176 manufacturer), not by perfume class.
3. **Watchers** — dataset snapshots, press-release feeds, a house's own launches page — only create **leads**
   (`catalogue_leads`: title, link, house; no page text). A person decides; facts enter through the reviewed import
   with a citation, as before.
4. Watchers are polite: https only, a descriptive User-Agent with a contact URL, robots.txt honoured (feeds and pages),
   a minimum interval per site, ETag/Last-Modified, stop on HTTP 429, 5 MB cap. A page watch's first run records a
   baseline instead of reporting everything as new.
5. Nothing runs automatically yet: the database is on the owner's computer. `make catalogue-sync` runs it; a daily
   schedule follows the hosted database (Phase 3).
6. No scrapers for sites whose terms forbid automated access or reuse, whatever the convenience.

**Consequences.** Coverage of new launches depends on which feeds and house pages the owner enables after reading
their terms; Wikidata fills launch years only where its editors have recorded them.
