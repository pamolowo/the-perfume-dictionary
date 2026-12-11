"""The list of sync sources and the rules a source must meet before it may run."""
from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from app.catalogue_import.sources import DATA_DIR

REGISTRY = DATA_DIR / "sources.toml"
KINDS = {"dataset_snapshot", "wikidata", "feed", "page_watch"}
WRITABLE = {"release_year", "perfumers"}  # facts a source may write; only open-licence kinds may write at all


@dataclass
class Source:
    key: str
    name: str
    kind: str
    enabled: bool = False
    url: str = ""
    licence: str = ""
    terms_url: str = ""
    terms_checked_at: date | None = None
    permission: str = ""
    lock_key: str = ""
    brand: str = ""  # house slug when a feed or page is about one house
    link_pattern: str = ""
    keywords: list[str] = field(default_factory=list)
    writes: list[str] = field(default_factory=list)
    new_perfume_since_years: int = 2
    min_interval_seconds: float = 5.0

    def problems(self, today: date | None = None, lock: dict | None = None) -> list[str]:
        """Why this source may not run (empty when it may). Disabled sources are only checked for shape."""
        out = []
        if self.kind not in KINDS:
            out.append(f"unknown kind {self.kind!r}")
        if self.url and not self.url.startswith("https://"):
            out.append("url must be https")
        if bad := set(self.writes) - WRITABLE:
            out.append(f"cannot write {', '.join(sorted(bad))}")
        if self.writes and self.kind != "wikidata":
            out.append("only open-licence fact sources (wikidata) may write facts; this kind only creates leads")
        if not self.enabled:
            return out
        if not self.terms_url.startswith("https://"):
            out.append("terms_url (https) is required before enabling")
        if self.terms_checked_at is None:
            out.append("terms_checked_at is required before enabling")
        elif self.terms_checked_at > (today or date.today()):
            out.append("terms_checked_at is in the future")
        if self.kind == "wikidata" and not self.licence.upper().startswith("CC0"):
            out.append("a fact source must be CC0-licensed")
        if self.kind == "dataset_snapshot" and self.lock_key not in (lock or {}):
            out.append(f"lock_key {self.lock_key!r} is not in sources.lock.json")
        if self.kind in ("feed", "page_watch") and not self.url:
            out.append("url is required")
        if self.kind == "page_watch":
            if not self.permission.strip():
                out.append("permission: say where the site's terms allow automated checks of this page")
            try:
                re.compile(self.link_pattern or "")
            except re.error as e:
                out.append(f"link_pattern is not a valid regular expression: {e}")
            if not self.link_pattern:
                out.append("link_pattern is required (which links on the page are products)")
        return out


def load(path: Path = REGISTRY) -> list[Source]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    sources = [Source(**entry) for entry in data.get("source", [])]
    keys = [s.key for s in sources]
    if dupes := {k for k in keys if keys.count(k) > 1}:
        raise ValueError(f"duplicate source keys: {', '.join(sorted(dupes))}")
    return sources


def lock_data(lock_file: Path | None = None) -> dict:
    return json.loads((lock_file or DATA_DIR / "sources.lock.json").read_text(encoding="utf-8"))
