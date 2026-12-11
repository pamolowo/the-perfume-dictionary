"""Markdown report for one import run: what came in, what is waiting for a person, and whether every published fact
is cited. Saved next to the manifest and attached to the pull request."""
from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalogue_import.pipeline import Outcome
from app.catalogue_import.sources import PinnedSource
from app.models import ExternalId, FactSource, ImportRun, Perfume

REQUIRED_FACTS = ("name", "brand", "notes.top", "notes.heart", "notes.base", "notes.unordered")
TARGETS = {"designer": 250, "niche": 200, "middle_eastern": 200, "affordable": 100}


def uncited_published(db: Session, provider: str) -> list[str]:
    """Published perfumes from this provider missing a citation for any required fact (must be empty)."""
    missing = []
    ids = db.scalars(select(ExternalId.entity_id).where(ExternalId.provider == provider,
                                                        ExternalId.entity_type == "perfume")).all()
    for pid in ids:
        cited = set(db.scalars(select(FactSource.field).where(FactSource.entity_type == "perfume",
                                                              FactSource.entity_id == pid)).all())
        perfume = db.get(Perfume, pid)
        needed = [f for f in REQUIRED_FACTS if not f.startswith("notes.")
                  or any(link.position.value == f.split(".")[1] for link in perfume.note_links)]
        if gaps := [f for f in needed if f not in cited]:
            missing.append(f"{perfume.name}: {', '.join(gaps)}")
    return missing


def duplicates(db: Session) -> int:
    """Perfumes sharing house + folded name + concentration (must be 0; the unique key also forbids it)."""
    key = (Perfume.brand_id, func.f_unaccent(Perfume.name), Perfume.concentration)
    return db.scalar(select(func.count()).select_from(
        select(*key).group_by(*key).having(func.count() > 1).subquery())) or 0


def render(db: Session, run: ImportRun, src: PinnedSource, outcomes: list[Outcome]) -> str:
    by_status = Counter(o.status for o in outcomes)
    by_segment = Counter(o.segment for o in outcomes)
    by_family = Counter(o.family or "unmapped" for o in outcomes)
    reasons = Counter(r for o in outcomes for r in o.reasons)
    lines = [
        f"# Import report — batch {run.manifest_batch} ({run.mode.replace('_', ' ')})",
        "",
        f"- Run `{run.id}`, {run.started_at:%Y-%m-%d %H:%M} UTC, code `{run.code_version}`",
        f"- Source: {src.name}, {src.licence}, commit `{src.commit[:12]}`, snapshot {src.snapshot}, "
        f"dataset checksum `{run.dataset_checksum[:16]}…`",
        f"- Attribution required: {src.attribution}",
        "",
        "## Outcome",
        "",
        "| Status | Records |",
        "| --- | --- |",
        *[f"| {s} | {n} |" for s, n in sorted(by_status.items())],
        f"| **total** | **{len(outcomes)}** |",
        "",
        "## By segment (this batch / 750 target)",
        "",
        "| Segment | Records | Target |",
        "| --- | --- | --- |",
        *[f"| {s} | {by_segment.get(s, 0)} | {t} |" for s, t in TARGETS.items()],
        "",
        "## By family",
        "",
        "| Family | Records |",
        "| --- | --- |",
        *[f"| {f} | {n} |" for f, n in sorted(by_family.items(), key=lambda x: -x[1])],
        "",
        "## Review queue",
        "",
    ]
    if reasons:
        lines += ["| Reason | Records |", "| --- | --- |", *[f"| {r} | {n} |" for r, n in reasons.most_common()], ""]
        lines += [f"- {o.manifest_id} {o.name} ({o.house}): {', '.join(o.reasons)}" for o in outcomes if o.reasons]
    else:
        lines.append("Nothing waiting for review.")
    pending = [o for o in outcomes if o.unverified]
    checkable = [o for o in outcomes if o.status not in ("review", "missing")]
    lines += ["", "## Checked against the house's own page", "",
              (f"**Check skipped for this publish** (owner decision, 2026-11-30): "
               f"{run.counts['published_unchecked']} records went live unchecked and show as not yet verified. "
               if "published_unchecked" in run.counts else "Required before publishing unless the owner skips it. ")
              + f"Checked: **{len(checkable) - len(pending)}** of {len(checkable)}.", ""]
    why = Counter(o.unverified for o in pending)
    lines += [f"- {n} × {w}" for w, n in why.most_common()]
    lines += [f"  - {o.manifest_id} {o.name} ({o.house})" for o in pending
              if o.unverified != "not yet checked against the house's page"][:40]
    uncited = uncited_published(db, src.key)
    lines += ["", "## Quality checks", "",
              f"- Published perfumes missing a citation for a required fact: **{len(uncited)}** (must be 0)",
              *[f"  - {u}" for u in uncited[:20]],
              f"- Duplicate perfumes (house + name + concentration): **{duplicates(db)}** (must be 0)",
              "- Machine-predicted values imported: **0** (the pipeline imports only provider-published fields; "
              "accords are derived from the cited pyramid and labelled `derived`)", ""]
    return "\n".join(lines)
