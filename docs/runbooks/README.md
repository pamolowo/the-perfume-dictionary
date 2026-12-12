# Runbooks

Operational procedures. Each runbook: symptoms → checks → fix → verification → follow-up.

Free cloud preview (Phase 3, Vercel + Neon):
- `cloud-setup.md` — one-time accounts, secrets, catalogue load and DNS
- `deploy-and-rollback.md`
- `api-not-ready.md` (readiness failing: database, migrations)
- `failed-migration.md` (includes the Neon restore as a last resort)

Planned (written as the matching capability goes live):
- `certificate-renewal.md`, `high-error-rate.md` / `high-latency.md` (linked from alerts) — AWS move (Phase 8);
  on Vercel, TLS is automatic and there are no alerts beyond the uptime check
- `rotate-secrets.md` — Phase 11
- `incident-response.md` — Phase 11

Until then: `docker compose logs <service>` locally; `kubectl -n perfume logs deploy/perfume-api` on kind.
