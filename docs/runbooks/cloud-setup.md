# Cloud setup (one time): Neon, Vercel, GitHub, DNS

Puts the site online at **perfume.pambydesign.net** (website) and **api.perfume.pambydesign.net** (API) on free plans
(ADR 0007, ADR 0012). About 30–45 minutes. Nothing here costs money; neither service asks for a card on the free plan.
Until step 4 is finished the deploy and preview workflows skip themselves, so CI on main stays green.

Keep a scratch note open while you go: you will collect **4 secrets** and **4 IDs**. Never paste them into an
issue, a PR, a commit or a chat.

## 1. Neon (the database)

1. Sign up at neon.tech (GitHub sign-in is fine). Free plan.
2. **Create project**: name `perfume-dictionary`, **Postgres 16** (matches local), region **AWS Europe (London)**
   if offered, otherwise the closest EU region. Leave the database `neondb` and role `neondb_owner` as they are.
3. **Connect** (dashboard) → copy two connection strings:
   - with **Connection pooling ON** (host contains `-pooler`) → note as `NEON_DATABASE_URL`
   - with **Connection pooling OFF** → note as `NEON_DATABASE_URL_DIRECT` (migrations and imports use this one)
4. **Settings → General** → copy the **Project ID** → `NEON_PROJECT_ID`.
5. **Account settings → API keys → Create** (name `github-previews`) → `NEON_API_KEY`.

## 2. Vercel (website and API)

1. Sign up at vercel.com with GitHub. Choose **Hobby** (personal, non-commercial — see ADR 0007).
2. **Add New → Project → Import** `pamolowo/the-perfume-dictionary`, twice:
   - Project name `perfume-api`, **Root Directory `apps/api`**, framework **FastAPI**.
   - Project name `perfume-web`, **Root Directory `apps/web`**, framework **Next.js**.
   If Vercel offers to deploy straight away, let it; that first build may fail without settings, which is fine.
   Automatic deploys from Git are switched off by `vercel.json`; GitHub Actions does all deploys from now on.
3. In **each** project: **Settings → General** → copy the **Project ID** → `VERCEL_PROJECT_ID_API` /
   `VERCEL_PROJECT_ID_WEB`. The **Team ID** (starts `team_`) is under your team's **Settings → General** →
   `VERCEL_ORG_ID` (it is the same for both projects).
4. In **each** project: **Settings → Deployment Protection → Protection Bypass for Automation → Add** → copy the
   secret → `VERCEL_BYPASS_API` / `VERCEL_BYPASS_WEB`. Leave Vercel Authentication on (Standard Protection).
5. **Account settings → Tokens → Create**: name `github-actions`, scope your team, expiry 1 year (put a reminder in
   your calendar to rotate it) → `VERCEL_TOKEN`.

## 3. GitHub (where the secrets live)

Repository → **Settings**:
1. **Environments → New environment `production`**:
   - Deployment protection rules: **Required reviewers → pamolowo**; **Deployment branches → Selected → `main`**.
   - Environment secrets: `NEON_DATABASE_URL`, `NEON_DATABASE_URL_DIRECT`.
2. **Environments → New environment `preview`** (no reviewers).
3. **Secrets and variables → Actions → Secrets** (repository): `VERCEL_TOKEN`, `VERCEL_BYPASS_API`,
   `VERCEL_BYPASS_WEB`, `NEON_API_KEY`.
4. **Secrets and variables → Actions → Variables** (repository): `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID_API`,
   `VERCEL_PROJECT_ID_WEB`, `NEON_PROJECT_ID`.

## 4. Load the catalogue (before the first deploy)

The deploy's smoke test requires at least one perfume, so load the catalogue first.
1. **Actions → catalogue-load → Run workflow** with **Dry run** ticked → approve `production` when asked.
   Download the `catalogue-reports-…` artifact and read the batch reports (expect 1,479 perfumes, 0 review items).
2. Run it again with **Dry run unticked** → approve. This writes the catalogue to Neon.

## 5. First deploy

**Actions → deploy → Run workflow** (main) → approve `production`. When it is green, the run summary lists the
deployment URLs. From now on every merge to main waits for your approval, then deploys.

## 6. Domains (Squarespace DNS)

1. Vercel → `perfume-web` → **Settings → Domains → Add** `perfume.pambydesign.net`.
   Vercel → `perfume-api` → **Settings → Domains → Add** `api.perfume.pambydesign.net`.
   Each shows a **CNAME** target to use; copy them exactly as Vercel shows them.
2. Squarespace → **Domains → pambydesign.net → DNS → Custom records → Add**:
   - Host `perfume`, type `CNAME`, data = the target Vercel showed for the website.
   - Host `api.perfume`, type `CNAME`, data = the target Vercel showed for the API.
3. Wait for Vercel to show **Valid Configuration** (minutes, occasionally a few hours). TLS certificates are automatic.
4. Re-run **Actions → deploy** once so the final smoke test checks the public domains.

## 7. Check

- https://perfume.pambydesign.net shows the site; the footer build info is hidden in production.
- https://api.perfume.pambydesign.net/health/ready answers `"status":"ready"`.
- https://perfume.pambydesign.net/robots.txt says `Disallow: /` (search engines stay out until you decide).
- **Actions → uptime** runs every 3 hours; GitHub emails you if it fails.
