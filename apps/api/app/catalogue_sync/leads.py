"""Leads: things a person should look at. Created once per source and fingerprint."""
from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Brand, BrandAlias, CatalogueLead


def fingerprint(value: str) -> str:
    return value if len(value) <= 200 else hashlib.sha256(value.encode()).hexdigest()


def add_lead(db: Session, source_key: str, kind: str, title: str, fp: str, *, url: str | None = None,
             brand_id: uuid.UUID | None = None, perfume_id: uuid.UUID | None = None,
             detail: dict | None = None) -> bool:
    fp = fingerprint(fp)
    if db.scalar(select(CatalogueLead.id).where(CatalogueLead.source_key == source_key,
                                                CatalogueLead.fingerprint == fp)):
        return False
    db.add(CatalogueLead(source_key=source_key, kind=kind, title=title[:500], url=(url or None) and url[:1000],
                         brand_id=brand_id, perfume_id=perfume_id, detail=detail or {}, fingerprint=fp))
    db.flush()
    return True


@dataclass
class BrandIndex:
    """Finds house names (and their aliases) in a headline, longest name first, on word boundaries."""

    patterns: list[tuple[re.Pattern, uuid.UUID, str]]

    @classmethod
    def build(cls, db: Session) -> BrandIndex:
        names: dict[str, tuple[uuid.UUID, str]] = {}
        for b in db.scalars(select(Brand).where(Brand.is_synthetic.is_(False))):
            names[b.name] = (b.id, b.slug)
        for a in db.scalars(select(BrandAlias)):
            brand = db.get(Brand, a.brand_id)
            if brand and not brand.is_synthetic:
                names.setdefault(a.alias, (brand.id, brand.slug))
        pats = [(re.compile(rf"(?<!\w){re.escape(n)}(?!\w)", re.I), bid, slug)
                for n, (bid, slug) in sorted(names.items(), key=lambda kv: -len(kv[0])) if len(n) >= 3]
        return cls(pats)

    def find(self, text: str) -> tuple[uuid.UUID, str] | None:
        for pat, bid, slug in self.patterns:
            if pat.search(text):
                return bid, slug
        return None
