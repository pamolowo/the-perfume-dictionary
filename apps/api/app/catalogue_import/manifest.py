"""Drafting a manifest batch by a stated rule, so the selection is reproducible and reviewable.

Rule (docs/plans, section 4): per segment, perfumes with a full pyramid and a mapped (or unrecorded) concentration,
best known first by the source's ``popularity_rank`` (unranked last, then by name), at most ``cap`` per house, and
never a perfume already in an earlier batch. Every drafted row starts as ``proposed``: the owner approves it."""
import csv
from pathlib import Path

from app.catalogue_import import normalise as N
from app.catalogue_import.adapters import Catalogue

FIELDS = ["manifest_id", "segment", "brand", "perfume", "concentration", "priority", "batch", "wikidata_qid",
          "scento_id", "brand_url", "status", "notes"]

# Houses the owner designates as affordable (mass-market / high street). Placeholder list until confirmed.
AFFORDABLE_HOUSES = {"ariana-grande", "lacoste", "guess", "juicy-couture", "sol-de-janeiro", "beyonce", "rihanna",
                     "taylor-swift", "hollister", "abercrombie-and-fitch", "nautica", "kenneth-cole", "tommy-hilfiger",
                     "jennifer-lopez"}


def segment_of(cat: Catalogue, house_id: str) -> str | None:
    if house_id in AFFORDABLE_HOUSES:
        return "affordable"
    house = cat.houses.get(house_id)
    return N.SEGMENTS.get(house["type"]) if house else None


def eligible(rec) -> bool:
    p = rec.payload
    conc = (p.get("concentration") or "").strip()
    return all(p.get(f"{pos}_notes", "").strip() for pos in ("top", "heart", "base")) and (
        not conc or conc in N.CONCENTRATIONS)


def draft(cat: Catalogue, batch: str, quotas: dict[str, int], caps: dict[str, int], taken: set[str],
          start_id: int = 1) -> list[dict]:
    def order(rec):
        rank = rec.payload.get("popularity_rank", "").strip()
        return (0, int(rank)) if rank.isdigit() else (1, 0), rec.payload["name"].lower()

    rows, n = [], start_id
    for segment, quota in quotas.items():
        per_house: dict[str, int] = {}
        pool = sorted((r for r in cat.perfumes.values()
                       if r.external_id not in taken and segment_of(cat, r.payload["house_id"]) == segment
                       and eligible(r)), key=order)
        for rec in pool:
            if sum(1 for row in rows if row["segment"] == segment) >= quota:
                break
            h = rec.payload["house_id"]
            if per_house.get(h, 0) >= caps.get(segment, 3):
                continue
            per_house[h] = per_house.get(h, 0) + 1
            p = rec.payload
            rank = p.get("popularity_rank", "").strip()
            rows.append({"manifest_id": f"M{n:04d}", "segment": segment, "brand": p["house"], "perfume": p["name"],
                         "concentration": N.CONCENTRATIONS.get(p.get("concentration", ""), ""),
                         "priority": 1 if rank.isdigit() and int(rank) <= 200 else 2, "batch": batch,
                         "wikidata_qid": "", "scento_id": rec.external_id,
                         "brand_url": cat.houses.get(p["house_id"], {}).get("url", ""), "status": "proposed",
                         "notes": f"popularity_rank {rank}" if rank else "unranked"})
            n += 1
    return rows


def write(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
