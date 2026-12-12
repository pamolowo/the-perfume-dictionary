# Progress

## Phase 3 — free cloud preview (in review)

**Built:** deploy, preview, catalogue-load and uptime workflows; smoke test; Vercel config for both apps; runbooks
(`cloud-setup`, `deploy-and-rollback`, `api-not-ready`, `failed-migration`); ADR 0012.

**Verified here:** smoke test passes against the local API (real 1,479-perfume catalogue, migration 0004) and the
production build of the website, and fails as it should on a wrong migration; all workflows pass actionlint with
shellcheck; 145 API tests; serverless engine mode (NullPool, no prepared statements) connects; web lint, typecheck,
25 unit tests and production build (standalone output still produced off Vercel).

**Not verifiable here (no Vercel or Neon account in this workspace):** `vercel build` of either project, the
workflows' first runs, DNS. The first real run is the owner's setup (`docs/runbooks/cloud-setup.md`); report any
failing step and it gets fixed in a follow-up PR.

**Owner to do:** accounts, secrets and DNS per `cloud-setup.md`; approve each production deploy.


## Redesign (in review)

**Verified here:** lint and typecheck clean; 25 web unit tests; production build; 28 end-to-end runs (desktop + mobile,
axe accessibility scans on every redesigned and new page) against the sample data as in CI; Lighthouse budgets pass;
every page checked in a browser against the real 1,479-perfume catalogue with no console errors.

**Owner to review:** Privacy and Terms drafts (contact email, governing law).


## Catalogue sync (in review)

**Verified here:** migration 0004 up/down/up, `alembic check` clean; 145 API tests (38 new: source rules, polite
fetching, robots.txt, 429, conditional requests, snapshot, Wikidata fill/conflict/ambiguity/perfumers, feeds, page
watch baseline, runner isolation, dry run). Live: the Scento snapshot check against GitHub reports "up to date at
086769e".

**Not verifiable here:** a live Wikidata query (this build environment can't reach query.wikidata.org); it runs on
the owner's computer with `make catalogue-sync`. No feed or house page is enabled yet: each needs its terms read first.


## Phase 1.6 — full catalogue (in review)

**Verified here:** fresh database, migrations to 0003, seed without samples, batches 1 and 2 published twice:
1,479 perfumes, 160 houses, 414 notes, 0 sent to review, 0 uncited facts, 0 duplicates, identical on re-run (about
40 s). Aventus → Woody, Oud Wood and Santal 33 present with unordered notes, Sauvage Elixir → Elixir; home page shows
the newest dated releases (Angel Stellar 2025 first); "Showing 18 of 1,479 perfumes". 107 API tests, 23 web unit tests,
26 end-to-end tests (sample data, as CI), lint and typecheck clean; npm audit 0 vulnerabilities.

**Not done:** a weekly scheduled check for new Scento data that opens an issue was blocked by an automated safety
check in the build environment; left for the owner to decide.


## Phase 1.5 — real catalogue (batch 1 approved; ready to publish)

**Verified here:** migration 0002 up/down/up with data and `alembic check` clean; 79 API tests (22 new for the
pipeline); batch 1 dry run on a production-like database (no synthetic seed): 100 new, 0 review, catalogue untouched;
publish of the same 100 in a scratch database, twice — identical counts (100 perfumes, 56 houses, 189 notes, 722
accord links, 1,094 citations), 0 uncited facts, 0 duplicates; the real YSL Libre page shows source, licence, credit
and 8 per-fact citations; web lint/build and 26 e2e runs pass.

**Not verifiable here:** the CI download of the pinned dataset from GitHub (works from this workspace via the clone).

**Owner decisions (2026-11-30):** batch 1 approved (all 100); affordable perfumes to be hand-researched and cited to
house pages; keep all 8 families (Chypre/Fougère by hand); Amouage counts as Middle Eastern; **every record is checked
by a person against the house's own page** — built and tested, then **deferred** the same day: `make
catalogue-publish` currently skips it, records show as not yet verified (95 API tests).

**Next:** owner runs `make catalogue-publish b=1` locally (real batch 1, verified here twice: 100 published, 0
uncited, 0 duplicates, 100 unverified). Claude drafts batch 2 and starts the hand-researched affordable records.


## Phase 2 — website ✅ released v0.3.0

**Verified here:** 22 unit tests; 26 Playwright runs (13 scenarios × mobile/desktop) with axe, run twice; Lighthouse on
8 page types — accessibility 100, best practices 100, performance 80–100; production build; the web image's
build and runtime steps rehearsed from exactly the files to be committed and run as UID 10001; 57 API tests;
manifests (incl. the new image-tag guard) and workflows valid; Trivy misconfiguration scan 0 findings; npm audit
and pip-audit clean.

**Not verifiable here:** the GitHub Actions run itself (first run of the Lighthouse step on GitHub's Chrome).

**Next:** Phase 1.5 (real catalogue), then Phase 3 (free cloud preview at perfume.pambydesign.net).


## Phase 1 — catalogue database & API ✅ released v0.2.0 (2026-11-25)

**Verified here**
- 57 API tests pass against PostgreSQL 16: endpoints, filters, pagination across all sorts, search (accents, typos,
  aliases, LIKE-wildcard escaping), error schema, validation, metrics labels, check/FK constraints, cascade rules,
  seed idempotency and its production guard, migration/model drift.
- Migration 0001 goes up → down → up cleanly; `alembic check` reports no drift; search uses the trigram index
  (verified with EXPLAIN).
- The installed package (as built in the image) contains the reference data; migrate + seed ran from it outside
  the source tree.
- Typed client regenerated; web lint, typecheck, unit tests, build and e2e pass against a seeded API.
- Workflows pass actionlint; all Kustomize overlays (now with the seed Job locally and `perfume.pambydesign.net`
  hostnames for cloud) validate with kubeconform.

**Not verifiable here (no Docker daemon or cluster):** `docker compose up`, the GitHub Actions run and `make k8s-up`.

**Decisions recorded:** AWS as the eventual cloud (ADR 0005), free-tier hosting first (ADR 0007), Similar Perfumes
instead of Dupes (ADR 0006), domain `pambydesign.net` → `perfume.` / `api.perfume.` subdomains.

**Next:** owner approval → Phase 2 (website pages for the catalogue).

## Phase 0 — walking skeleton ✅ approved 2026-11-23
