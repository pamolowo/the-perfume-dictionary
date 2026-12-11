# Catalogue data

- `sources.lock.json` — every external dataset we import, pinned to a commit with SHA-256 per file and its licence.
- `manifest.csv` — the perfumes chosen for the catalogue, in batches. Rows start `proposed`; the owner changes a row
  to `approved` (or `rejected`). A row is published only when it is `approved` **and** a person has checked it
  against the perfume house's own page (`brand_page_url`, `verified_fields`, `verified_by`, `verified_on`).
- `reports/` — the report from each import run (also attached to the pull request by CI).
- `manual/` — hand-researched records (CSV, same columns as the Scento perfumes file plus `source_url`).

## Approving and publishing a batch

```bash
make catalogue-dry-run b=1        # stage + check; the live catalogue is not touched
# edit manifest.csv: proposed → approved (or rejected) for each row you accept
make catalogue-checklist b=1      # reports/batch-1-checklist.md: what the record says, to compare with the house page
make catalogue-verify id=M0001 url=https://www.ysl.com/... by=pamolowo            # page shows name, concentration, notes
make catalogue-verify id=M0002 url=https://... by=pamolowo fields=name,concentration  # page lists no notes
# commit manifest.csv in a PR
make catalogue-publish b=1        # publishes approved rows with no open review items
                                  # (house-page check currently skipped by the owner: unchecked rows publish as
                                  #  "not yet verified"; remove --skip-house-check in the Makefile to require it)
make catalogue-review             # anything waiting for a decision
```

What a check means: the person opened the perfume on the house's own website (not a retailer, database or
encyclopaedia; the tool refuses Scento, Fragrantica, Parfumo, Basenotes, Wikipedia, Amazon and eBay) and confirmed
the listed facts match. Each confirmed fact gets a second citation to that page with who checked it and when; the
site shows "Last verified" with the date. Facts the page doesn't show stay cited to the open dataset only.

## Keeping the catalogue current (ADR 0010)

`sources.toml` lists every update source with its terms, licence and an on/off switch.

```bash
make catalogue-sources    # which sources may run, and why not
make catalogue-sync       # run them (add d=1 for a dry run); report in reports/sync-<date>.md
make catalogue-leads      # what's waiting for a person
cd apps/api && .venv/bin/python -m app.catalogue_sync leads --done <id> --by <name>   # or --dismiss
```

- **Wikidata** (CC0) fills missing launch years and perfumers for perfumes we have, cited; disagreements become leads.
- **Scento** new data → a lead; bringing it in stays a reviewed import (below).
- **Press feeds / house launch pages**: add one by copying a template in `sources.toml`, read the site's terms, fill
  in `terms_url`, `terms_checked_at` (and `permission` for a page), then set `enabled = true`. They only create leads.
- Never add a site whose terms forbid automated access or reuse.

## Adding a new snapshot of the source

```bash
# after updating sources.lock.json to the new commit and checksums
cd apps/api && .venv/bin/python -m app.catalogue_import draft --batch 3 --approve-by <owner>
make catalogue-dry-run b=3 && make catalogue-publish b=3
```
`draft` adds every eligible record the manifest doesn't list yet (ADR 0009).

Selection rule for drafted batches: per segment, best known first (`popularity_rank`), full pyramid, mapped
concentration, at most 3 per house (6 for Middle Eastern houses), never repeating an earlier batch
(`app/catalogue_import/manifest.py`).
