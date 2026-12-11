"""Runs every enabled, valid source; one transaction per source, so one failing source doesn't undo the others."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalogue_sync.http import BlockedByRobots, Fetcher, RateLimited
from app.catalogue_sync.leads import BrandIndex
from app.catalogue_sync.registry import Source
from app.catalogue_sync.sources import SourceResult, run_feed, run_page_watch, run_snapshot, run_wikidata
from app.models import CatalogueLead


@dataclass
class SyncReport:
    started: datetime
    dry_run: bool
    results: list[SourceResult] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)
    open_leads: int = 0


def run(db: Session, sources: list[Source], fetch: Fetcher, lock: dict, *, only: str | None = None,
        dry_run: bool = False) -> SyncReport:
    rep = SyncReport(datetime.now(UTC), dry_run)
    brands: BrandIndex | None = None
    for src in sources:
        if only and src.key != only:
            continue
        if not src.enabled:
            rep.skipped.append((src.key, "disabled"))
            continue
        if problems := src.problems(lock=lock):
            rep.skipped.append((src.key, "; ".join(problems)))
            continue
        try:
            if src.kind == "dataset_snapshot":
                res = run_snapshot(db, src, fetch, lock)
            elif src.kind == "wikidata":
                res = run_wikidata(db, src, fetch)
            elif src.kind == "feed":
                brands = brands or BrandIndex.build(db)
                res = run_feed(db, src, fetch, brands)
            else:
                res = run_page_watch(db, src, fetch)
        except (BlockedByRobots, RateLimited) as e:
            db.rollback()
            res = SourceResult(src.key, src.kind, status=f"{type(e).__name__}: {e}")
        except Exception as e:  # noqa: BLE001 - report the failure, keep going with the next source
            db.rollback()
            res = SourceResult(src.key, src.kind, status=f"error: {type(e).__name__}: {e}"[:300])
        else:
            db.rollback() if dry_run else db.commit()
        rep.results.append(res)
    rep.open_leads = db.scalar(select(func.count()).select_from(CatalogueLead)
                               .where(CatalogueLead.status == "open")) or 0
    return rep


def render(rep: SyncReport) -> str:
    lines = [f"# Catalogue sync — {rep.started:%Y-%m-%d %H:%M} UTC" + (" (dry run: nothing saved)" if rep.dry_run
                                                                       else ""), "",
             "| Source | Kind | Status | Checked | Facts written | New leads |", "|---|---|---|---|---|---|"]
    for r in rep.results:
        lines.append(f"| {r.key} | {r.kind} | {r.status} | {r.checked} | {r.facts} | {r.leads} |")
    for key, why in rep.skipped:
        lines.append(f"| {key} | — | skipped: {why} | — | — | — |")
    notes = [f"- **{r.key}:** {n}" for r in rep.results for n in r.notes]
    if notes:
        lines += ["", "## Notes", "", *notes]
    lines += ["", f"Open leads waiting for a person: **{rep.open_leads}** (`make catalogue-leads`)."]
    return "\n".join(lines) + "\n"
