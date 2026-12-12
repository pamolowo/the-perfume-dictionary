# Deploy and roll back (free cloud preview)

How code reaches perfume.pambydesign.net, and how to undo a bad release. Design: ADR 0012.

## Normal deploy
1. Merge a PR to main. `ci` runs; when it passes, **deploy** starts and waits for you.
2. GitHub emails you (and the run shows **Review deployments**). Open the run, check what is going out (the commit
   list since the last deploy), and **Approve**. This is the production approval (CLAUDE.md rule 12).
3. The job: migrate Neon → stage API → smoke → stage website → smoke → promote both → smoke the public domains.
   The run summary lists the deployment URLs and the migration.

Manual re-deploy of a commit on main: **Actions → deploy → Run workflow**, optionally with a commit SHA.

## Symptoms that call for a rollback
- The deploy job failed at **Smoke-test public domains** (it was already promoted).
- **uptime** failed, or users report errors right after a deploy.

## Roll back (website and the API it uses, together)
The website calls the exact API deployment it was released with, so rolling back the website rolls back both.
1. Vercel → **perfume-web → Deployments** → find the previous production deployment (marked *Production*, older)
   → **⋯ → Promote** (or *Instant Rollback* on the project overview). From a terminal:
   `npx vercel@69.1.0 rollback --token <token>` in a folder linked to `perfume-web`.
2. If third parties use **api.perfume.pambydesign.net** directly, roll back **perfume-api** the same way.
3. Check: `scripts/smoke.sh web https://perfume.pambydesign.net` and
   `scripts/smoke.sh api https://api.perfume.pambydesign.net` (or wait for **uptime**).

**Do not roll back the database.** Migrations are expand-only for one release (rule 15), so the previous code runs
against the newer schema. If a migration itself is the problem: `failed-migration.md`.

## Afterwards
- Vercel keeps the rolled-back-to deployment serving until the next promote. The next merge to main deploys normally,
  so fix forward in a PR (revert the bad commit if needed) before approving another deploy.
- Write a short note in `docs/progress.md`: what broke, how it was noticed, what changes so it can't recur.
