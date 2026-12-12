# Failed migration

**Symptoms.** The deploy job fails at **Migrate Neon**; or readiness reports an older revision than `alembic heads`.

Because the migration runs *before* anything is staged or promoted, a failed migration means **the live site is
still the previous release** and nothing needs rolling back in Vercel.

## Checks
1. Read the step log: Alembic prints the revision and the SQL error.
2. Postgres runs each migration in a transaction, so a failed one normally leaves **no partial change**. Exception:
   statements in an `autocommit_block` (e.g. `ALTER TYPE … ADD VALUE` in 0003) are kept even if later steps fail.
3. See where the database is: with `NEON_DATABASE_URL_DIRECT`,
   `psql "$URL" -c "select version_num from alembic_version"` (or the Neon SQL editor).

## Fix
- **Fix forward in a PR.** Correct the migration (or add a new one) so it applies to the database *as it is now*.
  The PR's preview runs it on a fresh Neon branch copied from main, which is the rehearsal.
- Make it idempotent where an autocommit part may already have applied (`ADD VALUE IF NOT EXISTS`, `IF NOT EXISTS`).
- Never edit `alembic_version` by hand or run `downgrade` against Neon without the owner's explicit approval
  (destructive; CLAUDE.md "ask before destructive actions").

## If data was damaged (last resort)
Neon keeps history (free plan: a short restore window). In the Neon console, **Branches → main → Restore** to a time
before the deploy, or create a branch at that time and compare first. Owner approval required; record it in
`docs/progress.md`.

## Verify
Re-run **deploy**; the smoke test checks that readiness reports the expected revision.
