# Catalogue data

- `sources.lock.json` — every external dataset we import, pinned to a commit with SHA-256 per file and its licence.
- `manifest.csv` — the perfumes chosen for the catalogue, in batches. Rows start `proposed`; the owner changes a row
  to `approved` (or `rejected`). Only `approved` rows are ever published.
- `reports/` — the report from each import run (also attached to the pull request by CI).
- `manual/` — hand-researched records (CSV, same columns as the Scento perfumes file plus `source_url`).

## Approving and publishing a batch

```bash
make catalogue-dry-run b=1        # stage + check; the live catalogue is not touched
# edit manifest.csv: proposed → approved (or rejected) for each row you accept; commit it in a PR
make catalogue-publish b=1        # publishes approved rows with no open review items
make catalogue-review             # anything waiting for a decision
```

Selection rule for drafted batches: per segment, best known first (`popularity_rank`), full pyramid, mapped
concentration, at most 3 per house (6 for Middle Eastern houses), never repeating an earlier batch
(`app/catalogue_import/manifest.py`).
