"""Catalogue import CLI.

  python -m app.catalogue_import run --batch 1                 # dry run: stage, match, report; catalogue untouched
  python -m app.catalogue_import run --batch 1 --publish       # publish approved, review-free records
  python -m app.catalogue_import review                        # list open review items
  python -m app.catalogue_import review --decide <id> approve|reject --by "name"
"""
import argparse
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select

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
        run, outcomes = importer.run(rows, str(args.batch), "publish" if args.publish else "dry_run")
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


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m app.catalogue_import")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--batch", required=True)
    r.add_argument("--publish", action="store_true")
    r.add_argument("--manifest", default=str(DATA_DIR / "manifest.csv"))
    r.add_argument("--dataset-dir", help="local copy of the pinned dataset (checksums still verified)")
    r.add_argument("--report")
    v = sub.add_parser("review")
    v.add_argument("--decide", nargs=2, metavar=("ID", "VERDICT"))
    v.add_argument("--by")
    args = p.parse_args(argv)
    return cmd_run(args) if args.cmd == "run" else cmd_review(args)


if __name__ == "__main__":
    sys.exit(main())
