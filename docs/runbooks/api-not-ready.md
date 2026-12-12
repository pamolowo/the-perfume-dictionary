# API not ready (`/health/ready` failing)

**Symptoms.** `/health/ready` answers 503 or times out; the website shows "The catalogue service is unavailable";
the deploy or uptime smoke test stops at "API ready".

## Checks, in order
1. **Is it just waking up?** Neon suspends compute after 5 idle minutes; the first request takes a few seconds.
   The smoke test retries for 2 minutes. `curl -s https://api.perfume.pambydesign.net/health/ready` again.
2. **What does readiness say?** The 503 body names the failing dependency (`database`).
3. **Neon dashboard**: is the project **suspended for quota** (100 CU-hours or 1 GB on the free plan)? Is there an
   incident on neonstatus.com? Compute resumes at the start of the next month on the free plan.
4. **Vercel → perfume-api → Logs** (or `npx vercel@69.1.0 logs <deployment-url>`): JSON logs, filter by
   `request_id`. Look for connection errors (`password authentication failed`, `too many connections`, SSL).
5. **Connection string**: the API must use the **pooled** URL (`-pooler` host) with `DB_POOLING=none`. A changed
   Neon password means updating `NEON_DATABASE_URL` in GitHub (environment `production`) and re-running **deploy**.
6. **Migrations**: readiness reports the applied revision. If it is behind the code (`alembic heads`), see
   `failed-migration.md`.

## Fix and verify
Fix the cause, re-run **Actions → deploy** if settings changed (each deployment carries its own settings), then
`scripts/smoke.sh api https://api.perfume.pambydesign.net`.

## Locally
`docker compose ps` and `docker compose logs api db`; `make db-shell` to reach the database.
