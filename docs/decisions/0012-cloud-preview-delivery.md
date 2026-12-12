# 0012 — How the free cloud preview is delivered (Vercel + Neon from GitHub Actions)

Status: proposed (Phase 3, awaiting owner approval)

**Context.** ADR 0007 chose Vercel Hobby (website and API) and Neon Free (database) for the first public environment,
with deploys run from GitHub Actions in the order CI → migrate → deploy → smoke → promote. This records how.

**Decision.**
1. **Two Vercel projects** from this monorepo: `perfume-web` (root `apps/web`, Next.js) and `perfume-api`
   (root `apps/api`, FastAPI as one Python function via `[tool.vercel] entrypoint = "app.main:app"`).
   Vercel's own Git deploys are off (`git.deploymentEnabled: false` in each `vercel.json`): only Actions deploys.
2. **Production** (`deploy.yml`) runs after `ci` passes on a push to main, and waits for the owner to approve the
   GitHub `production` environment. One job, in order:
   `alembic upgrade head` on Neon's direct URL → `vercel build` + `vercel deploy --prebuilt --prod --skip-domain` for
   the API → smoke test (including the exact migration) → the same for the website → `vercel promote` both → smoke
   test the public domains. Nothing is rebuilt between test and promotion.
3. The website calls the **exact API deployment it was tested with** (its immutable URL), not the API domain. Rolling
   back the website therefore also rolls back the API it uses. Vercel protects deployment URLs, so the website sends
   the API project's *Protection Bypass for Automation* secret, server-side only (`API_PROTECTION_BYPASS`).
4. **Secrets live in GitHub**, not in Vercel: database URLs in the `production` environment, the Vercel token and
   bypass secrets as repository secrets. Each deployment receives its runtime settings with `vercel deploy --env`, so
   a Vercel rollback restores the settings that went with that deployment.
5. **Pull-request previews** (`preview.yml`): a Neon branch `preview/pr-<n>` (copy-on-write from main, expires after
   7 days, deleted when the PR closes) migrated with the PR's code, plus preview deployments of both projects,
   smoke-tested. Same-repository PRs only; forks and Dependabot get no secrets.
6. **Catalogue load** (`catalogue-load.yml`): manual, dry run by default, behind the `production` approval. Runs the
   same commands as locally (rule 25): reference notes/accords (never the fictional samples), approved batches with
   `--skip-house-check`, then the CC0 Wikidata sync. Reports are attached to the run.
7. **Uptime** (`uptime.yml`): the smoke tests against the public domains every 3 hours; GitHub emails on failure.
   Three wake-ups of the database a day is well inside Neon's free compute allowance.
8. Search engines stay out: `ALLOW_INDEXING=false` on every deployment, robots.txt disallows all, and the API sends
   `X-Robots-Tag: noindex`.

**Consequences.**
- £0/month. Each deploy needs one approval click; that click is the explicit production approval (rule 12).
- Previews copy the main database. Today it holds only public catalogue facts. **Before accounts or reviews exist
  (Phase 6), previews must switch to schema-only branches with the synthetic seed**, so no personal data is copied.
- Deployment URLs are private to the Vercel account (Standard Protection); the custom domains are public.
- The daily catalogue sync (ADR 0010) is not scheduled yet: production writes need the approval gate, which a
  schedule cannot click. Revisit with a separate, write-limited database role.
- The container path (images, Kubernetes, Argo CD) stays in CI for the later AWS move (ADR 0005).
