"""Drafting a manifest batch by a stated rule, so the selection is reproducible and reviewable.

Rule (docs/plans, section 4): per segment, perfumes with a full pyramid and a mapped (or unrecorded) concentration,
best known first by the source's ``popularity_rank`` (unranked last, then by name), at most ``cap`` per house, and
never a perfume already in an earlier batch. Every drafted row starts as ``proposed``: the owner approves it."""
import csv
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from app.catalogue_import import normalise as N
from app.catalogue_import.adapters import Catalogue

FIELDS = ["manifest_id", "segment", "brand", "perfume", "concentration", "priority", "batch", "wikidata_qid",
          "scento_id", "scento_house_url", "status", "notes",
          # filled by the person who checks the record against the house's own page (owner decision, 2026-11-30)
          "brand_page_url", "verified_fields", "verified_by", "verified_on", "verification_note"]

# Facts a person can confirm on a house's page. "notes" is shorthand for the whole pyramid.
VERIFIABLE = ("name", "brand", "concentration", "release_year", "perfumers", "notes.top", "notes.heart", "notes.base",
              "notes.unordered")
NOT_A_HOUSE_PAGE = ("scento.com", "fragrantica.", "parfumo.", "basenotes.", "wikipedia.org", "wikidata.org",
                    "amazon.", "ebay.")

# Houses the owner designates as affordable (mass-market / high street). Placeholder list until confirmed.
AFFORDABLE_HOUSES = {"ariana-grande", "lacoste", "guess", "juicy-couture", "sol-de-janeiro", "beyonce", "rihanna",
                     "taylor-swift", "hollister", "abercrombie-and-fitch", "nautica", "kenneth-cole", "tommy-hilfiger",
                     "jennifer-lopez"}


# Owner's segment for a house where it differs from the source's type (2026-11-30: Amouage counts as Middle Eastern).
HOUSE_SEGMENT_OVERRIDES = {"amouage": "middle_eastern"}


def segment_of(cat: Catalogue, house_id: str) -> str | None:
    if house_id in AFFORDABLE_HOUSES:
        return "affordable"
    if house_id in HOUSE_SEGMENT_OVERRIDES:
        return HOUSE_SEGMENT_OVERRIDES[house_id]
    house = cat.houses.get(house_id)
    return N.SEGMENTS.get(house["type"]) if house else None


def eligible(rec) -> bool:
    p = rec.payload
    conc = (p.get("concentration") or "").strip()
    has_notes = all(p.get(f"{pos}_notes", "").strip() for pos in ("top", "heart", "base")) or bool(
        (p.get("notes") or "").strip())
    return has_notes and (not conc or conc in N.CONCENTRATIONS)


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
                         "scento_house_url": cat.houses.get(p["house_id"], {}).get("url", ""), "status": "proposed",
                         "notes": f"popularity_rank {rank}" if rank else "unranked"})
            n += 1
    return rows


def expand_fields(raw: str) -> list[str]:
    out: list[str] = []
    for f in (x.strip() for x in raw.replace(";", ",").split(",")):
        for g in ([f"notes.{p}" for p in ("top", "heart", "base", "unordered")] if f == "notes" else [f] if f else []):
            if g not in out:
                out.append(g)
    return out


def verification(row, today: date | None = None) -> tuple[list[str], str | None]:
    """The facts a person confirmed on the house's page, or why the row is not (validly) verified yet.
    Returns ([], reason) when unverified; (fields, None) when it may be published."""
    url, by, on = (row.brand_page_url or "").strip(), (row.verified_by or "").strip(), (row.verified_on or "").strip()
    if not (url or by or on or (row.verified_fields or "").strip()):
        return [], "not yet checked against the house's page"
    u = urlparse(url)
    if u.scheme != "https" or not u.netloc:
        return [], "brand_page_url must be an https link to the house's own page"
    if any(bad in u.netloc.lower() for bad in NOT_A_HOUSE_PAGE):
        return [], f"{u.netloc} is not the house's own page"
    if not by:
        return [], "verified_by is empty"
    try:
        when = date.fromisoformat(on)
    except ValueError:
        return [], "verified_on must be a date (YYYY-MM-DD)"
    if when > (today or date.today()):
        return [], "verified_on is in the future"
    fields = expand_fields(row.verified_fields or "")
    if unknown := [f for f in fields if f not in VERIFIABLE]:
        return [], f"unknown verified_fields: {', '.join(unknown)}"
    if "name" not in fields:
        return [], "verified_fields must include name"
    return fields, None


def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return [{k: (r.get(k) or "") for k in FIELDS} for r in csv.DictReader(f)]


def write(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n", restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
