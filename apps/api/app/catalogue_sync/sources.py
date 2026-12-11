"""The four kinds of sync source. Each returns a SourceResult; none commits (the runner does)."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from html.parser import HTMLParser
from urllib.parse import quote, urljoin

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue_import import normalise as N
from app.catalogue_sync.http import Fetcher
from app.catalogue_sync.leads import BrandIndex, add_lead
from app.catalogue_sync.registry import Source
from app.core.text import slugify
from app.models import (
    Brand,
    DataSource,
    ExternalId,
    FactSource,
    Perfume,
    PerfumePerfumer,
    Perfumer,
    SourceState,
)


@dataclass
class SourceResult:
    key: str
    kind: str
    status: str = "ok"
    checked: int = 0
    facts: int = 0
    leads: int = 0
    notes: list[str] = field(default_factory=list)


def _now() -> datetime:
    return datetime.now(UTC)


def _state(db: Session, key: str) -> SourceState:
    st = db.get(SourceState, key)
    if st is None:
        st = SourceState(source_key=key, seen=[])
        db.add(st)
    return st


# ── dataset snapshot (Scento on GitHub): new data → lead; bringing it in stays a reviewed import ──────────────────
def git_head(repository: str) -> str:
    """Latest commit of a public git repository (no API rate limit, no token)."""
    if not repository.startswith("https://"):
        raise ValueError("repository must be an https URL")
    cmd = ["git", "ls-remote", repository, "HEAD"]  # fixed command; https URL from the lock file
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)  # noqa: S603
    return out.stdout.split()[0]


def run_snapshot(db: Session, src: Source, fetch: Fetcher, lock: dict,
                 head_of: Callable[[str], str] = git_head) -> SourceResult:
    res = SourceResult(src.key, src.kind)
    pinned = lock[src.lock_key]
    repo = pinned["repository"].removeprefix("https://github.com/")
    head = head_of(pinned["repository"])
    res.checked = 1
    if head == pinned["commit"]:
        res.notes.append(f"up to date at {head[:7]}")
        return res
    changed = []
    for name, digest in pinned["files"].items():
        f = fetch.get(f"https://raw.githubusercontent.com/{repo}/{head}/{name}", interval=src.min_interval_seconds)
        if f.status != 200 or hashlib.sha256(f.body).hexdigest() != digest:
            changed.append(name)
    if not changed:
        res.notes.append(f"new commit {head[:7]}, data files unchanged")
        return res
    title = f"{pinned['name']}: new data at {head[:7]} ({', '.join(changed)})"
    detail = {"pinned": pinned["commit"], "head": head, "changed": changed,
              "compare": f"https://github.com/{repo}/compare/{pinned['commit']}...{head}"}
    res.leads += add_lead(db, src.key, "new_snapshot", title, head, url=detail["compare"], detail=detail)
    res.notes.append(title)
    return res


# ── Wikidata (CC0): launch years and perfumers for perfumes we have; recent unknown perfumes → leads ─────────────
SPARQL = """SELECT ?item ?itemLabel ?brandName ?date ?inception ?creator ?creatorLabel WHERE {
  VALUES ?brandName { %s }
  ?brand rdfs:label ?brandName .
  ?item wdt:P1716|wdt:P176 ?brand .
  OPTIONAL { ?item wdt:P577 ?date . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P170 ?creator . ?creator wdt:P31 wd:Q5 . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}"""
WIKIDATA_ENDPOINT = "https://query.wikidata.org/sparql"


def _year(value: str | None) -> int | None:
    m = re.match(r"^\+?(\d{4})-", value or "")
    y = int(m.group(1)) if m else None
    return y if y and 1700 <= y <= _now().year + 1 else None


def wikidata_items(bindings: list[dict]) -> dict[str, dict]:
    """Group SPARQL rows by item: earliest dated year (publication date, else inception), human creators."""
    items: dict[str, dict] = {}
    for b in bindings:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        it = items.setdefault(qid, {"qid": qid, "label": b.get("itemLabel", {}).get("value", qid),
                                    "brand": b["brandName"]["value"], "published": None, "inception": None,
                                    "creators": {}})
        for key, col in (("published", "date"), ("inception", "inception")):
            y = _year(b.get(col, {}).get("value"))
            if y and (it[key] is None or y < it[key]):
                it[key] = y
        if "creator" in b:
            cq = b["creator"]["value"].rsplit("/", 1)[-1]
            it["creators"][cq] = b.get("creatorLabel", {}).get("value", cq)
    for it in items.values():
        it["year"] = it["published"] or it["inception"]
    return items


def wikidata_source(db: Session, src: Source) -> DataSource:
    ds = db.scalar(select(DataSource).where(DataSource.slug == "wikidata"))
    if ds is None:
        ds = DataSource(slug="wikidata", name="Wikidata", access_method="api", licence=src.licence or "CC0 1.0",
                        licence_url="https://creativecommons.org/publicdomain/zero/1.0/", terms_url=src.terms_url,
                        attribution_text="Wikidata (CC0)", redistribution_allowed=True, is_synthetic=False)
        db.add(ds)
        db.flush()
    if src.terms_checked_at:
        ds.terms_checked_at = datetime.combine(src.terms_checked_at, datetime.min.time(), tzinfo=UTC)
    return ds


def _cite(db: Session, ds: DataSource, entity_type: str, entity_id, fld: str, url: str) -> None:
    if not db.scalar(select(FactSource.id).where(FactSource.entity_type == entity_type,
                                                 FactSource.entity_id == entity_id, FactSource.field == fld,
                                                 FactSource.data_source_id == ds.id)):
        db.add(FactSource(entity_type=entity_type, entity_id=entity_id, field=fld, data_source_id=ds.id,
                          source_url=url, retrieved_at=_now()))


def _ext(db: Session, entity_type: str, entity_id, qid: str) -> None:
    if not db.scalar(select(ExternalId.id).where(ExternalId.provider == "wikidata",
                                                 ExternalId.entity_type == entity_type,
                                                 ExternalId.external_id == qid)):
        db.add(ExternalId(entity_type=entity_type, entity_id=entity_id, provider="wikidata", external_id=qid,
                          url=f"https://www.wikidata.org/wiki/{qid}"))


def apply_wikidata(db: Session, src: Source, items: dict[str, dict], res: SourceResult) -> None:
    ds = wikidata_source(db, src)
    brands = {b.name.lower(): b for b in db.scalars(select(Brand).where(Brand.is_synthetic.is_(False)))}
    since = _now().year - src.new_perfume_since_years
    for it in items.values():
        brand = brands.get(it["brand"].lower())
        if brand is None:
            continue
        url = f"https://www.wikidata.org/wiki/{it['qid']}"
        key = N.name_key(it["label"])
        matches = [p for p in db.scalars(select(Perfume).where(Perfume.brand_id == brand.id,
                                                               Perfume.is_synthetic.is_(False)))
                   if N.name_key(p.name) == key]
        res.checked += 1
        if len(matches) > 1:
            continue  # several concentrations share the name; Wikidata doesn't say which one it means
        if not matches:
            if it["year"] and it["year"] >= since:
                res.leads += add_lead(db, src.key, "new_perfume", f"{brand.name} {it['label']} ({it['year']})",
                                      it["qid"], url=url, brand_id=brand.id,
                                      detail={"qid": it["qid"], "year": it["year"]})
            continue
        p = matches[0]
        _ext(db, "perfume", p.id, it["qid"])
        if "release_year" in src.writes and it["year"]:
            if p.release_year is None:
                p.release_year = it["year"]
                _cite(db, ds, "perfume", p.id, "release_year", url)
                res.facts += 1
            elif p.release_year != it["year"]:
                res.leads += add_lead(
                    db, src.key, "conflict", f"{brand.name} {p.name}: launch year {p.release_year} here, "
                    f"{it['year']} on Wikidata", f"{it['qid']}:release_year", url=url, brand_id=brand.id,
                    perfume_id=p.id, detail={"field": "release_year", "ours": p.release_year,
                                             "theirs": it["year"]})
        if "perfumers" in src.writes and it["creators"] and not p.perfumer_links:
            for cq, name in it["creators"].items():
                pf = db.scalar(select(Perfumer).join(ExternalId, (ExternalId.entity_id == Perfumer.id)
                                                     & (ExternalId.provider == "wikidata")
                                                     & (ExternalId.external_id == cq)))
                pf = pf or db.scalar(select(Perfumer).where(Perfumer.slug == slugify(name)))
                if pf is None:
                    pf = Perfumer(name=name, slug=slugify(name), data_source_id=ds.id, is_synthetic=False)
                    db.add(pf)
                    db.flush()
                _ext(db, "perfumer", pf.id, cq)
                db.add(PerfumePerfumer(perfume_id=p.id, perfumer_id=pf.id))
            _cite(db, ds, "perfume", p.id, "perfumers", url)
            res.facts += 1
        db.flush()


def run_wikidata(db: Session, src: Source, fetch: Fetcher, chunk: int = 40) -> SourceResult:
    res = SourceResult(src.key, src.kind)
    names = sorted({b for (b,) in db.execute(select(Brand.name).where(Brand.is_synthetic.is_(False)))})
    items: dict[str, dict] = {}
    for i in range(0, len(names), chunk):
        values = " ".join(json.dumps(n) + "@en" for n in names[i:i + chunk])
        url = f"{src.url or WIKIDATA_ENDPOINT}?format=json&query={quote(SPARQL % values)}"
        r = fetch.get(url, accept="application/sparql-results+json", interval=src.min_interval_seconds)
        if r.status != 200:
            res.status = f"query service answered {r.status}"
            res.notes.append(f"stopped after {i} of {len(names)} houses")
            break
        items.update(wikidata_items(json.loads(r.body)["results"]["bindings"]))
    apply_wikidata(db, src, items, res)
    res.notes.append(f"{len(items)} Wikidata items for {len(names)} houses")
    return res


# ── press-release feeds (RSS / Atom): launch announcements → leads ─────────────────────────────────────────────────
DEFAULT_KEYWORDS = ["launch", "new fragrance", "new perfume", "new scent", "eau de parfum", "eau de toilette",
                    "parfum", "fragrance", "cologne", "elixir"]
ATOM = "{http://www.w3.org/2005/Atom}"


def parse_feed(body: bytes) -> list[dict]:
    root = ET.fromstring(body)  # noqa: S314 - expat in Python 3.12+ limits entity expansion
    out = []
    for item in root.iter("item"):  # RSS 2.0
        link = (item.findtext("link") or "").strip()
        out.append({"title": (item.findtext("title") or "").strip(), "link": link,
                    "id": (item.findtext("guid") or link).strip(), "published": item.findtext("pubDate")})
    for entry in root.iter(f"{ATOM}entry"):
        link_el = entry.find(f"{ATOM}link[@rel='alternate']")
        if link_el is None:
            link_el = entry.find(f"{ATOM}link")
        link = link_el.get("href", "") if link_el is not None else ""
        out.append({"title": (entry.findtext(f"{ATOM}title") or "").strip(), "link": link,
                    "id": (entry.findtext(f"{ATOM}id") or link).strip(),
                    "published": entry.findtext(f"{ATOM}published") or entry.findtext(f"{ATOM}updated")})
    return [i for i in out if i["title"] and i["link"]]


def run_feed(db: Session, src: Source, fetch: Fetcher, brands: BrandIndex) -> SourceResult:
    res = SourceResult(src.key, src.kind)
    st = _state(db, src.key)
    r = fetch.get(src.url, check_robots=True, etag=st.etag, last_modified=st.last_modified,
                  interval=src.min_interval_seconds)
    st.last_checked_at = _now()
    if r.status == 304:
        st.last_status = "not modified"
        res.notes.append("no change since last check")
        return res
    if r.status != 200:
        st.last_status = res.status = f"feed answered {r.status}"
        return res
    st.etag, st.last_modified = r.headers.get("etag"), r.headers.get("last-modified")
    words = [k.lower() for k in (src.keywords or DEFAULT_KEYWORDS)]
    house = db.scalar(select(Brand).where(Brand.slug == src.brand)) if src.brand else None
    for it in parse_feed(r.body):
        res.checked += 1
        if not any(w in it["title"].lower() for w in words):
            continue
        found = (house.id, house.slug) if house else brands.find(it["title"])
        if not found:
            continue
        res.leads += add_lead(db, src.key, "launch_news", it["title"], it["id"], url=it["link"], brand_id=found[0],
                              detail={"published": it["published"], "house": found[1]})
    st.last_status = f"ok: {res.checked} items"
    return res


# ── a house's own launches page (only where its terms allow): new product links → leads ──────────────────────────
class _Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._text = dict(attrs).get("href"), []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.links.append((self._href, " ".join(" ".join(self._text).split())))
            self._href = None


def product_links(html: str, base: str, pattern: str) -> dict[str, str]:
    p = _Links()
    p.feed(html)
    rx = re.compile(pattern)
    out: dict[str, str] = {}
    for href, text in p.links:
        url = urljoin(base, href).split("#")[0]
        if rx.search(url) and text and url not in out:
            out[url] = text[:200]
    return out


def run_page_watch(db: Session, src: Source, fetch: Fetcher) -> SourceResult:
    res = SourceResult(src.key, src.kind)
    st = _state(db, src.key)
    r = fetch.get(src.url, check_robots=True, etag=st.etag, last_modified=st.last_modified,
                  interval=src.min_interval_seconds)
    st.last_checked_at = _now()
    if r.status == 304:
        st.last_status = "not modified"
        res.notes.append("no change since last check")
        return res
    if r.status != 200:
        st.last_status = res.status = f"page answered {r.status}"
        return res
    st.etag, st.last_modified = r.headers.get("etag"), r.headers.get("last-modified")
    links = product_links(r.text(), r.url or src.url, src.link_pattern)
    res.checked = len(links)
    first_check = not st.seen
    seen = set(st.seen)
    house = db.scalar(select(Brand).where(Brand.slug == src.brand)) if src.brand else None
    known = {N.name_key(n) for (n,) in db.execute(select(Perfume.name).where(Perfume.brand_id == house.id))} \
        if house else set()
    for url, text in links.items():
        if url in seen or first_check:
            continue
        if N.name_key(text) in known:
            continue
        res.leads += add_lead(db, src.key, "new_perfume", f"{house.name if house else src.name}: {text}", url,
                              url=url, brand_id=house.id if house else None)
    st.seen = sorted(seen | set(links))[-5000:]
    st.last_status = f"ok: {len(links)} product links"
    if first_check:
        res.notes.append(f"first check: recorded {len(links)} existing product links as the baseline")
    return res
