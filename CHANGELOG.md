# Changelog

All notable changes are recorded here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [SemVer](https://semver.org/).

## [Unreleased]

### Added — free cloud preview (Phase 3, ADR 0012)
- `deploy.yml`: after CI on main and the owner's approval, migrate Neon → stage API and website on Vercel → smoke →
  promote → smoke the public domains (perfume.pambydesign.net, api.perfume.pambydesign.net).
- `preview.yml`: per-PR Neon branch, preview API and website, smoke-tested; branch deleted when the PR closes.
- `catalogue-load.yml`: manual, dry-run-first load of the real catalogue into the cloud database.
- `uptime.yml`: smoke test of the public site every 3 hours.
- `scripts/smoke.sh` and `make smoke`; runbooks for setup, deploy/rollback, API not ready and failed migrations.
- API runs on Vercel as one Python function (`[tool.vercel] entrypoint`); serverless mode disables prepared
  statements for Neon's pooler. The website can send Vercel's protection-bypass header to a preview API.

### Changed — Notes & Assistant refinement (refinement PRD, ADR 0011)
- Notes: open one-family-per-row layout with colour dots, light separators and family-coloured hover; search
  highlights matches in place with jump links.
- Houses and Perfumers: open A–Z lists instead of cards.
- Home Assistant card 20 % shorter with the new gradient; Assistant page cards with soft colours, line icons and hover.
- Full navigation from 1024 px (tablets use the menu).

### Changed — bright editorial redesign (UI/UX PRD v1.0, ADR 0011)
- Warm vanilla light theme replaces the automatic dark theme; espresso banner and footer; raspberry accent
  (accessible `#C2255C` for links and buttons, `#E83E72` for display type).
- Scent colour system: one colour per accord and family, as tinted chips/cards with a colour dot; accord bars on
  perfume pages use each accord's colour.
- Home: larger search, Personal Fragrance Assistant card, Latest releases as cards, colourful accord chips.
- Perfumes: filters in a white panel, results as cards. Notes: one coloured card per family, prominent search.
  Accords: coloured cards. Houses and Perfumers: search and A–Z browsing. Search: friendlier empty state.
- Light, sticky header with the current section marked and an Assistant link; new footer (Explore, About).
- New pages: Assistant (coming soon), Data sources, Methodology, Privacy (draft), Terms (draft).
- Developer build info only outside production. 28 end-to-end tests with accessibility scans; Lighthouse budgets pass.

### Fixed
- Notes page showed only the first 100 notes (alphabetically, so every family stopped around "C"); it now follows
  the API's pages and lists all of them.

### Added — catalogue sync (keeping the dictionary current)
- `data/catalogue/sources.toml`: every update source with terms, licence and an on/off switch; rules enforced
  before a source runs (`make catalogue-sources`).
- Wikidata (CC0): fills missing launch years and perfumers for perfumes we have, cited, never overwriting; recent
  Wikidata perfumes of our houses and disagreements become leads.
- Watchers that only create leads: new Scento snapshots, press-release feeds (RSS/Atom), a house's own launches page
  (robots.txt, ETag/Last-Modified, rate limits, baseline on first run).
- `make catalogue-sync`, `make catalogue-leads`; migration 0004 (`catalogue_leads`, `source_states`); ADR 0010.
  38 new tests (145 API tests).

### Added — Phase 1.6: full catalogue
- All 1,479 perfumes of the pinned open dataset (batch 2, approved by the owner), 160 houses; `draft` command to add
  every eligible record of a new snapshot as one batch.
- Notes listed without a pyramid (91 perfumes) are kept as unordered notes and shown as a plain list; `Elixir`
  concentration (migration 0003, expand-only).
- Home page "Latest releases": newest perfumes with a sourced launch year. Lists say "Showing 18 of 1,479".
  Perfume pages show the concentration. API list responses include `page.total`.
- `make remove-samples`; local stack loads no fictional samples by default (`SEED_SAMPLES`).
- Roadmap: user reviews, perfume blog, perfume mixing wheel AI, scent profile.

### Fixed
- Families: Scento "Orchard Fruit"/"Skin Musk" were mapped to Floral (Aventus); now the secondary family is used.
- Concentration filter ignored imported perfumes (it only looked at bottle variants).
- Same-source perfumes with close names (Man / Woman flankers) no longer go to review.
- Dev dependencies: cross-spawn (critical, Windows) and minimatch updated (`npm audit`: 0).


### Added — Phase 1.5: real catalogue pipeline (batch 1 drafted, awaiting approval)
- Migration 0002 (expand-only): external IDs, per-fact sources, brand aliases, factual perfume relations ("inspired by"
  rejected by the database), import runs, staging records, review queue; brand segment, perfume concentration and
  status, accord method, data-source licence fields.
- Offline import pipeline `python -m app.catalogue_import` on the Scento Perfume Database (CC BY 4.0) pinned to a
  commit with SHA-256 checks: stage → normalise → match → review → publish; idempotent; report per run.
- Batch 1 manifest: 100 perfumes (33 designer / 27 niche / 27 Middle Eastern / 13 affordable), drafted by a stated rule.
- Perfume API: per-fact `sources`, accord `method`, `concentration`, licence and attribution on the data source.
- Website: licence credit, per-fact sources and "derived from the published notes" labelling; footer credit.
- Publishing requires a person's check against the perfume house's own page (`make catalogue-checklist`,
  `make catalogue-verify`); checked facts get a verified citation and the perfume a "last verified" date. The owner
  deferred the requirement: `make catalogue-publish` skips it for now (`--skip-house-check`) and reports the count.
- Batch 1 approved by the owner; Amouage counted as Middle Eastern.
- CI: catalogue dry run against the pinned dataset with the report kept as an artifact. 38 new tests (95 total).


### Added — Phase 2: website
- Pages: home, perfumes (filters + pagination), perfume profile (pyramid, accords, bottles, provenance), houses,
  notes (grouped by family, alias search), accords, perfumers, site-wide search, not-found and error states.
- SEO: per-page titles/descriptions/canonicals, Open Graph, JSON-LD (Product, Brand, Person, BreadcrumbList,
  WebSite search), request-time sitemap and robots; fictional records and search results are noindex;
  `ALLOW_INDEXING` keeps previews out of search engines.
- Accessibility: skip link, landmarks, heading order, 24px targets, no-JS mobile menu; axe on every page type.
- Tests: 22 unit tests, 13 end-to-end scenarios × mobile/desktop; Lighthouse budgets in CI (accessibility and
  best practices ≥ 95, SEO basics, performance warning below 80).

### Fixed
- Overlays now deploy the image tags they pin (the base renamed images first, so staging/production would have
  run `edge`); CI fails if an environment deploys anything else.
- All 17 code-scanning findings resolved: non-root UID/GID 10001 everywhere, explicit tags/namespaces, two
  documented exceptions in `.trivyignore`.
- Playwright packages aligned (1.65.1) without an override.


## [0.2.0] - 2026-11-25

### Added — Phase 1: catalogue database & API
- Schema (migration 0001): data sources, families, brands, perfumers, notes + aliases, accords, perfumes, variants,
  pyramid/accord/perfumer links; check constraints, FK rules, provenance and synthetic flags.
- Endpoints for perfumes (filters, sort, cursor pagination), brands, notes (alias lookup), accords, perfumers,
  families, data sources and cross-catalogue search (pg_trgm + unaccent: accent- and typo-tolerant).
- Reference data: 75 notes (70 aliases), 16 accords. Synthetic demo catalogue: 8 brands, 5 perfumers, 24 perfumes.
- Idempotent seed (`python -m app.seed`) as a compose service and local kind Job; refuses production.
- CI: migrations up/down/up + `alembic check`; compose stack must serve the 24 seeded perfumes.
- `DB_POOLING=none` for serverless hosting.

### Fixed
- Web image: the build stage lost nested workspace `node_modules` (e.g. `apps/web/node_modules`), so the type
  check failed in Docker only. It now builds on top of the install stage.

### Changed
- CI: security gate works on private repos (CodeQL/SARIF only when public); image builds no longer cancel each
  other; Dependabot limited to grouped minor/patch updates; Compose builds the API image once.
- Hosting plan: local → free cloud preview (Vercel Hobby + Neon Free, `perfume.pambydesign.net`) → AWS (ADR 0007).
- "Dupes" becomes **Similar Perfumes** (ADR 0006).

### Added — Phase 0: walking skeleton and delivery pipeline
- API skeleton: `/health`, `/health/ready` (database + migration revision), `/api/v1/meta`, `/metrics`; JSON logs
  with request IDs; Alembic baseline; 11 tests.
- Website skeleton: home page showing live API status; `/healthz`; Vitest and Playwright (mobile + desktop, axe).
- Typed API client generated from OpenAPI.
- Dockerfiles (multi-stage, non-root) and Docker Compose stack (db → migrate → api → web).
- GitHub Actions: CI, image build/scan/SBOM/sign to GHCR, CodeQL, Dependabot.
- Kubernetes: Kustomize base and local/staging/production overlays, Gateway API routing, network policies,
  migration Job as Argo CD PreSync hook, Argo CD Applications, kind-based local cluster.
- Docs: architecture, DevOps design, ADRs 0001–0006, roadmap.
