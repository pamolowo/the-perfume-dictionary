"""Catalogue import CLI.

  python -m app.catalogue_import run --batch 1                 # dry run: stage, match, report; catalogue untouched
  python -m app.catalogue_import run --batch 1 --publish       # publish approved, checked, review-free records
  python -m app.catalogue_import run --batch 1 --publish --skip-house-check   # ...including unchecked ones
  python -m app.catalogue_import draft --batch 2 [--approve-by NAME]   # add every eligible record not yet listed
  python -m app.catalogue_import checklist --batch 1           # what to check on each house's page
  python -m app.catalogue_import verify M0001 --url https://... --by "name" [--fields name,concentration,notes]
  python -m app.catalogue_import review                        # list open review items
  python -m app.catalogue_import review --decide <id> approve|reject --by "name"
"""
import argparse
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select

from app.catalogue_import import manifest as M
from app.catalogue_import.adapters import ScentoDataset
from app.catalogue_import.pipeline import Importer, ManifestRow
from app.catalogue_import.report import render
from app.catalogue_import.sources import DATA_DIR, load_lock, materialise
from app.core.config import get_settings
from app.models import ReviewItem, StagingRecord


def _code_version() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,  # noqa: S607
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return get_settings().git_sha


def cmd_run(args) -> int:
    from app.db import SessionLocal

    src = load_lock("scento")
    directory = materialise(src, Path(args.dataset_dir) if args.dataset_dir else None)
    rows = ManifestRow.read(Path(args.manifest))
    with SessionLocal() as db:
        importer = Importer(db, src, ScentoDataset(directory).load(), code_version=_code_version())
        run, outcomes = importer.run(rows, str(args.batch), "publish" if args.publish else "dry_run",
                                     require_check=not args.skip_house_check)
        report = render(db, run, src, outcomes)
        db.commit()
    out = Path(args.report or DATA_DIR / "reports" / f"batch-{args.batch}-{run.mode}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report)
    print(f"{run.mode}: {run.counts} → {out}")
    return 0


def cmd_review(args) -> int:
    from app.db import SessionLocal

    with SessionLocal() as db:
        if args.decide:
            item_id, verdict = args.decide
            item = db.get(ReviewItem, item_id)
            if item is None or verdict not in ("approve", "reject") or not args.by:
                print("usage: review --decide <id> approve|reject --by <name>")
                return 2
            item.status = {"approve": "approved", "reject": "rejected"}[verdict]
            item.decided_by, item.decided_at = args.by, datetime.now(UTC)
            db.commit()
            print(f"{item.reason} → {item.status}")
            return 0
        q = select(ReviewItem, StagingRecord).join(StagingRecord).where(ReviewItem.status == "open")
        for item, sr in db.execute(q):
            print(f"{item.id}  {item.reason:<24} {sr.external_id:<40} {item.details}")
    return 0


def cmd_verify(args) -> int:
    path = Path(args.manifest)
    rows = M.read(path)
    row = next((r for r in rows if r["manifest_id"] == args.manifest_id), None)
    if row is None:
        print(f"{args.manifest_id} is not in {path}")
        return 2
    row.update(brand_page_url=args.url, verified_fields=",".join(M.expand_fields(args.fields)),
               verified_by=args.by, verified_on=args.on or datetime.now(UTC).date().isoformat(),
               verification_note=args.note or "")
    fields, why_not = M.verification(ManifestRow(**{k: row[k] for k in ManifestRow.__dataclass_fields__}))
    if why_not:
        print(f"not recorded: {why_not}")
        return 2
    M.write(rows, path)
    print(f"{args.manifest_id} {row['brand']} {row['perfume']}: checked {', '.join(fields)} on {row['verified_on']}")
    return 0


def cmd_draft(args) -> int:
    """Append every eligible perfume of the pinned dataset that the manifest doesn't list yet, as one batch."""
    src = load_lock("scento")
    cat = ScentoDataset(materialise(src, Path(args.dataset_dir) if args.dataset_dir else None)).load()
    path = Path(args.manifest)
    rows = M.read(path) if path.exists() else []
    taken = {r["scento_id"] for r in rows}
    start = max((int(r["manifest_id"][1:]) for r in rows), default=0) + 1
    unlimited = {seg: 10**6 for seg in ("designer", "niche", "middle_eastern", "affordable")}
    new = M.draft(cat, str(args.batch), unlimited, unlimited, taken, start_id=start)
    if args.approve_by:
        for r in new:
            r["status"] = "approved"
            r["notes"] = f"{r['notes']}; approved by {args.approve_by} (all eligible records)"
    skipped = [r.external_id for r in cat.perfumes.values() if r.external_id not in taken and not M.eligible(r)]
    M.write(rows + new, path)
    print(f"batch {args.batch}: {len(new)} added ({'approved' if args.approve_by else 'proposed'}), "
          f"{len(skipped)} not eligible{': ' + ', '.join(skipped[:10]) if skipped else ''}")
    return 0


def cmd_checklist(args) -> int:
    src = load_lock("scento")
    cat = ScentoDataset(materialise(src, Path(args.dataset_dir) if args.dataset_dir else None)).load()
    rows = [r for r in ManifestRow.read(Path(args.manifest)) if r.batch == str(args.batch)
            and r.status == "approved" and M.verification(r)[1]]
    out = [f"# Batch {args.batch} — check against each house's own page ({len(rows)} to do)", "",
           "For each perfume, find it on the house's own website. Confirm the name and concentration, and the notes "
           "if the page lists them. Record only what the page shows:", "",
           "```bash", "make catalogue-verify id=M0001 url=https://<the perfume on the house's site> by=<your name>",
           "make catalogue-verify id=M0002 url=https://... by=<your name> fields=name,concentration",
           "```", "",
           "Only list in `fields` what the page actually shows (name, concentration, notes, release_year, perfumers). "
           "If the page contradicts the record (other notes or concentration, or the perfume isn't there), don't "
           "verify it: change the row's status to `rejected` in `data/catalogue/manifest.csv`, or tell Claude.", ""]
    for r in rows:
        p = cat.perfumes[r.scento_id].payload if r.scento_id in cat.perfumes else {}
        out += [f"## {r.manifest_id} — {r.brand}, {r.perfume} ({r.concentration or 'concentration not recorded'})",
                "", f"- Top: {p.get('top_notes', '—')}", f"- Heart: {p.get('heart_notes', '—')}",
                f"- Base: {p.get('base_notes', '—')}", f"- Scento record: {p.get('url', '—')}", ""]
    text = "\n".join(out)
    target = Path(args.out or DATA_DIR / "reports" / f"batch-{args.batch}-checklist.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    print(f"{len(rows)} to check → {target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m app.catalogue_import")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--batch", required=True)
    r.add_argument("--publish", action="store_true")
    r.add_argument("--skip-house-check", action="store_true",
                   help="publish approved rows not yet checked against the house page (they show as unverified)")
    r.add_argument("--manifest", default=str(DATA_DIR / "manifest.csv"))
    r.add_argument("--dataset-dir", help="local copy of the pinned dataset (checksums still verified)")
    r.add_argument("--report")
    v = sub.add_parser("review")
    v.add_argument("--decide", nargs=2, metavar=("ID", "VERDICT"))
    v.add_argument("--by")
    d = sub.add_parser("draft")
    d.add_argument("--batch", required=True)
    d.add_argument("--approve-by", help="owner name: mark the drafted rows approved (owner decision)")
    d.add_argument("--manifest", default=str(DATA_DIR / "manifest.csv"))
    d.add_argument("--dataset-dir")
    c = sub.add_parser("checklist")
    c.add_argument("--batch", required=True)
    c.add_argument("--manifest", default=str(DATA_DIR / "manifest.csv"))
    c.add_argument("--dataset-dir")
    c.add_argument("--out")
    f = sub.add_parser("verify")
    f.add_argument("manifest_id")
    f.add_argument("--url", required=True, help="https link to the perfume on the house's own website")
    f.add_argument("--by", required=True)
    f.add_argument("--fields", default="name,concentration,notes", help="facts the page confirms")
    f.add_argument("--on", help="date checked, YYYY-MM-DD (default today)")
    f.add_argument("--note")
    f.add_argument("--manifest", default=str(DATA_DIR / "manifest.csv"))
    args = p.parse_args(argv)
    commands = {"run": cmd_run, "review": cmd_review, "checklist": cmd_checklist, "draft": cmd_draft,
                "verify": cmd_verify}
    return commands[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
