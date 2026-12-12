#!/usr/bin/env bash
# Smoke-test a deployment before it serves traffic, and again after promotion.
#   scripts/smoke.sh api https://perfume-api-xxxx.vercel.app
#   scripts/smoke.sh web https://perfume-web-xxxx.vercel.app
# Optional environment:
#   BYPASS            Vercel "Protection Bypass for Automation" secret (deployment URLs are protected on Vercel)
#   EXPECT_MIGRATION  Alembic revision the API must report as applied (the deploy workflow passes `alembic heads`)
#   SMOKE_ATTEMPTS    tries per check, 10 s apart (default 12, about 2 minutes for cold starts and a waking database)
set -euo pipefail
kind="${1:?api|web}"; base="${2:?base URL}"; base="${base%/}"
headers=(-H "User-Agent: perfume-dictionary-smoke")
[ -n "${BYPASS:-}" ] && headers+=(-H "x-vercel-protection-bypass: ${BYPASS}")

fetch() { curl -s --max-time 20 "${headers[@]}" "$base$1"; }
status_ok() { [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "${headers[@]}" "$base$1")" = "200" ]; }
body_has() { local body; body="$(fetch "$1")" || return 1; grep -q -- "$2" <<<"$body"; }

try() { # try <description> <command...>
  local what="$1"; shift
  for i in $(seq 1 "${SMOKE_ATTEMPTS:-12}"); do
    if "$@"; then echo "✓ $what"; return 0; fi
    echo "… $what: not yet (attempt $i), retrying in 10 s"; sleep 10
  done
  echo "✗ $what failed at $base"; return 1
}

case "$kind" in
  api)
    try "API ready (database reachable)" status_ok /health/ready
    if [ -n "${EXPECT_MIGRATION:-}" ]; then
      try "database at migration ${EXPECT_MIGRATION}" body_has /health/ready "\"migration\":\"${EXPECT_MIGRATION}\""
    fi
    try "perfume list answers" body_has "/api/v1/perfumes?limit=1" '"data":\[{'
    try "API metadata" body_has /api/v1/meta '"version"'
    ;;
  web)
    try "web health" status_ok /healthz
    try "home page renders" body_has / "The Perfume Dictionary"
    try "perfumes page renders" status_ok /perfumes
    try "notes page renders" status_ok /notes
    if [ "${ALLOW_INDEXING:-false}" != "true" ]; then
      try "search engines kept out (robots.txt disallows)" body_has /robots.txt "Disallow: /"
    fi
    ;;
  *) echo "unknown kind: $kind (use api or web)"; exit 2 ;;
esac
