# Common tasks. `make help` lists them.
.DEFAULT_GOAL := help
SHA := $(shell git rev-parse --short HEAD 2>/dev/null || echo dev)
export GIT_SHA := $(SHA)

help: ## Show this help
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n",$$1,$$2}'

## ── Local stack (Docker Compose) ───────────────────────────────
up: ## Build and start db → migrate → api → web  (http://localhost:3000)
	docker compose up --build -d
	@echo "Web: http://localhost:3000   API: http://localhost:8000/docs"
down: ## Stop the stack (keeps the database volume)
	docker compose down
reset: ## Stop the stack AND delete the local database volume
	docker compose down -v
logs: ## Follow logs from every service
	docker compose logs -f
db-shell: ## Open a SQL prompt on the local database (\q to quit)
	docker compose exec db psql -U postgres -d perfume

## ── Development without Docker ─────────────────────────────────
install: ## Install API (venv) and web dependencies
	cd apps/api && python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
	npm ci
dev-api: ## Run the API with reload (needs Postgres and .env)
	cd apps/api && .venv/bin/alembic upgrade head && .venv/bin/uvicorn app.main:app --reload
seed: ## Load reference data + SYNTHETIC demo catalogue (idempotent)
	cd apps/api && .venv/bin/python -m app.seed
remove-samples: ## Delete the fictional sample perfumes from the local database (make seed brings them back)
	cd apps/api && .venv/bin/python -m app.seed --remove-samples
catalogue-dry-run: ## Dry-run an import batch: make catalogue-dry-run b=1 (catalogue untouched; report in data/catalogue/reports)
	cd apps/api && .venv/bin/python -m app.catalogue_import run --batch $(b)
# House-page check deferred by the owner (2026-11-30): remove --skip-house-check to require it again.
catalogue-publish: ## Publish approved rows of a batch (house-page check currently skipped): make catalogue-publish b=1
	cd apps/api && .venv/bin/python -m app.catalogue_import run --batch $(b) --publish --skip-house-check
catalogue-checklist: ## Write what to check on each house's page: make catalogue-checklist b=1
	cd apps/api && .venv/bin/python -m app.catalogue_import checklist --batch $(b)
catalogue-verify: ## Record a house-page check: make catalogue-verify id=M0001 url=https://... by=NAME [fields=name,concentration,notes]
	cd apps/api && .venv/bin/python -m app.catalogue_import verify $(id) --url "$(url)" --by "$(by)" --fields "$(or $(fields),name,concentration,notes)"
catalogue-sources: ## List update sources, whether each may run, and why not
	cd apps/api && .venv/bin/python -m app.catalogue_sync sources
catalogue-sync: ## Run every enabled update source (report in data/catalogue/reports); add d=1 for a dry run
	cd apps/api && .venv/bin/python -m app.catalogue_sync run $(if $(d),--dry-run,)
catalogue-leads: ## New launches, snapshots and disagreements waiting for a person
	cd apps/api && .venv/bin/python -m app.catalogue_sync leads
catalogue-review: ## List open review items from imports
	cd apps/api && .venv/bin/python -m app.catalogue_import review
smoke: ## Smoke-test a running site and API: make smoke [api=http://localhost:8000] [web=http://localhost:3000]
	scripts/smoke.sh api $(or $(api),http://localhost:8000)
	scripts/smoke.sh web $(or $(web),http://localhost:3000)
migration: ## Autogenerate a migration: make migration m="add perfume launch date"
	cd apps/api && .venv/bin/alembic revision --autogenerate -m "$(m)"
dev-web: ## Run the website with hot reload
	npm run dev:web

## ── Quality gates (same as CI) ─────────────────────────────────
lint: ## Lint API, web, Dockerfiles and workflows
	cd apps/api && .venv/bin/ruff check app tests alembic
	npm run lint -w apps/web && npm run typecheck -w apps/web
	hadolint apps/api/Dockerfile apps/web/Dockerfile
	actionlint
test: ## Unit and integration tests (API needs TEST_DATABASE_URL)
	cd apps/api && .venv/bin/pytest
	npm test -w apps/web
e2e: ## Playwright against the running compose stack
	E2E_BASE_URL=http://localhost:3000 npm run e2e -w apps/web
api-types: ## Regenerate the typed API client from the OpenAPI schema
	npm run api:types

## ── Kubernetes ─────────────────────────────────────────────────
k8s-validate: ## Render every overlay and validate against schemas
	bash scripts/validate-manifests.sh
k8s-up: ## Create a kind cluster, install add-ons, deploy the local overlay
	bash scripts/k8s-local.sh up
k8s-deploy: ## Rebuild images and redeploy to the kind cluster
	bash scripts/k8s-local.sh deploy
k8s-down: ## Delete the kind cluster
	bash scripts/k8s-local.sh down

.PHONY: help up down reset logs db-shell install dev-api seed remove-samples catalogue-dry-run catalogue-publish catalogue-checklist catalogue-verify catalogue-sources catalogue-sync catalogue-leads catalogue-review migration dev-web lint test e2e api-types k8s-validate k8s-up k8s-deploy k8s-down
