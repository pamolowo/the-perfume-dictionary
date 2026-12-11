"""Catalogue sync command line.

  python -m app.catalogue_sync sources                 # every source, whether it may run, and why not
  python -m app.catalogue_sync run [--only KEY] [--dry-run]
  python -m app.catalogue_sync leads [--all]           # what's waiting for a person
  python -m app.catalogue_sync leads --done ID --by NAME | --dismiss ID --by NAME
"""
from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select

from app.catalogue_import.sources import DATA_DIR
from app.catalogue_sync import registry
from app.catalogue_sync.http import Fetcher
from app.catalogue_sync.runner import render, run
from app.db import SessionLocal
from app.models import CatalogueLead


def cmd_sources(args) -> int:
    lock = registry.lock_data()
    for s in registry.load(Path(args.registry)):
        problems = s.problems(lock=lock)
        state = "ON " if s.enabled and not problems else "off"
        print(f"[{state}] {s.key:<22} {s.kind:<17} {s.name}")
        for p in problems:
            print(f"        ✗ {p}")
    return 0


def cmd_run(args) -> int:
    sources = registry.load(Path(args.registry))
    with SessionLocal() as db:
        rep = run(db, sources, Fetcher(), registry.lock_data(), only=args.only, dry_run=args.dry_run)
    text = render(rep)
    out = Path(args.report or DATA_DIR / "reports" / f"sync-{datetime.now(UTC):%Y-%m-%d}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"report → {out}")
    return 1 if any(r.status.startswith("error") for r in rep.results) else 0


def cmd_leads(args) -> int:
    with SessionLocal() as db:
        if args.done or args.dismiss:
            lead = db.get(CatalogueLead, args.done or args.dismiss)
            if lead is None or not args.by:
                print("lead not found" if lead is None else "--by NAME is required")
                return 2
            lead.status, lead.decided_by, lead.decided_at = ("done" if args.done else "dismissed"), args.by, \
                datetime.now(UTC)
            db.commit()
            print(f"{lead.id} {lead.status}")
            return 0
        q = select(CatalogueLead).order_by(CatalogueLead.created_at.desc())
        if not args.all:
            q = q.where(CatalogueLead.status == "open")
        rows = db.scalars(q).all()
        for lead in rows:
            print(f"{lead.id}  [{lead.kind}] {lead.title}\n    {lead.url or ''}  ({lead.source_key}, {lead.status})")
        print(f"{len(rows)} lead(s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m app.catalogue_sync", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--registry", default=str(registry.REGISTRY))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sources")
    r = sub.add_parser("run")
    r.add_argument("--only")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--report")
    lp = sub.add_parser("leads")
    lp.add_argument("--all", action="store_true")
    lp.add_argument("--done")
    lp.add_argument("--dismiss")
    lp.add_argument("--by")
    args = p.parse_args(argv)
    return {"sources": cmd_sources, "run": cmd_run, "leads": cmd_leads}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
