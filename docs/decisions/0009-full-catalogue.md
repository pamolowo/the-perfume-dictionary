# 0009 — Import the whole open dataset; samples off the local site

Status: accepted (owner decision, 2026-12-11: "show all perfumes available, growing a comprehensive dictionary").
Builds on ADR 0008.

**Decision.**
1. Every eligible record of the pinned Scento dataset is imported (1,479 at commit `086769e`): batch 2 in
   `data/catalogue/manifest.csv`, drafted by `python -m app.catalogue_import draft --batch 2 --approve-by pamolowo`.
   New snapshots are brought in the same way: bump the lock, draft the next batch, dry-run, publish.
2. Records whose notes are listed without top/heart/base are imported with note position `unordered` (91 records,
   e.g. Tom Ford Oud Wood) and shown as a plain notes list saying so; accords are derived from them as usual.
3. `elixir` is a concentration (9 records).
4. Family mapping correction: Scento's *Orchard Fruit* and *Skin Musk* have no counterpart among our 8 families and
   were wrongly mapped to Floral (Creed Aventus showed as Floral). They now use the record's secondary family, or no
   family when there is none (20 records).
5. Two records the same source lists separately are never treated as near-duplicates of each other (Club de Nuit
   Intense Man / Woman); the trigram check still applies against records from any other source.
6. "Latest releases" on the home page lists only perfumes with a sourced launch year (80 of 1,479 today), newest
   first; undated perfumes are not presented as new.
7. The local stack no longer loads the fictional sample perfumes (`SEED_SAMPLES=false`); CI end-to-end tests set it
   to true. `make remove-samples` deletes samples from an existing local database; `make seed` restores them.

**Consequences.** One source sets the ceiling until another licensed source is added (Wikidata, hand-researched
records cited to house pages). Launch years remain sparse; adding them (cited) is the main way to grow "Latest
releases".
