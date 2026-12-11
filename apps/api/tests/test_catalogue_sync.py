"""Catalogue sync (ADR 0010): source rules, polite fetching, and what each source may and may not change.
No network: every response is recorded here."""
import hashlib
import json
from datetime import date
from urllib.parse import parse_qs, urlparse

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalogue_sync import registry
from app.catalogue_sync.http import BlockedByRobots, Fetcher, RateLimited, Response
from app.catalogue_sync.leads import BrandIndex
from app.catalogue_sync.registry import Source
from app.catalogue_sync.runner import render, run
from app.catalogue_sync.sources import (
    parse_feed,
    product_links,
    run_feed,
    run_page_watch,
    run_snapshot,
    run_wikidata,
    wikidata_items,
)
from app.models import Brand, CatalogueLead, DataSource, ExternalId, FactSource, Perfume, Perfumer


@pytest.fixture()
def db(migrated):
    from app.db import engine

    with engine.connect() as conn:
        trans = conn.begin()
        session = Session(bind=conn, join_transaction_mode="create_savepoint")
        try:
            yield session
        finally:
            session.close()
            trans.rollback()


class FakeWeb:
    """Recorded responses by URL prefix; remembers every request."""

    def __init__(self, routes: dict[str, Response | tuple]):
        self.routes = routes
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, url: str, headers: dict) -> Response:
        self.calls.append((url, headers))
        for prefix in sorted(self.routes, key=len, reverse=True):
            if url.startswith(prefix):
                r = self.routes[prefix]
                return r if isinstance(r, Response) else Response(r[0], r[1] if len(r) > 1 else {},
                                                                  r[2] if len(r) > 2 else b"", url)
        return Response(404, {}, b"", url)


def ok(body: str | bytes, **headers) -> Response:
    return Response(200, headers, body.encode() if isinstance(body, str) else body, "")


def fetcher(web: FakeWeb) -> Fetcher:
    return Fetcher(transport=web, min_interval=0, sleep=lambda s: None)


def house(db, name="Maison Exemplaire", slug="maison-exemplaire") -> Brand:
    b = Brand(name=name, slug=slug, is_synthetic=False)
    db.add(b)
    db.flush()
    return b


def perfume(db, brand, name, year=None) -> Perfume:
    p = Perfume(name=name, slug=f"{brand.slug}-{name.lower().replace(' ', '-')}", brand_id=brand.id,
                release_year=year, is_synthetic=False)
    db.add(p)
    db.flush()
    return p


def leads(db, kind=None):
    q = select(CatalogueLead)
    return db.scalars(q.where(CatalogueLead.kind == kind) if kind else q).all()


# ── registry rules ────────────────────────────────────────────────────────────────────────────────────────────
def test_the_projects_registry_loads_and_its_enabled_sources_may_run():
    sources = registry.load()
    lock = registry.lock_data()
    enabled = [s for s in sources if s.enabled]
    assert {s.key for s in enabled} == {"scento", "wikidata"}
    assert all(s.problems(lock=lock) == [] for s in enabled)
    assert all(not s.writes for s in sources if s.kind != "wikidata")


@pytest.mark.parametrize(("source", "why"), [
    (Source("a", "A", "feed", enabled=True, url="https://x.example/f"), "terms_url"),
    (Source("a", "A", "feed", enabled=True, url="https://x.example/f", terms_url="https://x.example/t"),
     "terms_checked_at"),
    (Source("a", "A", "feed", enabled=True, url="https://x.example/f", terms_url="https://x.example/t",
            terms_checked_at=date(2999, 1, 1)), "future"),
    (Source("a", "A", "feed", url="http://x.example/f"), "https"),
    (Source("a", "A", "feed", writes=["release_year"]), "only open-licence"),
    (Source("a", "A", "wikidata", writes=["description"]), "cannot write description"),
    (Source("a", "A", "wikidata", enabled=True, licence="CC BY-SA", terms_url="https://x.example/t",
            terms_checked_at=date(2026, 1, 1)), "CC0"),
    (Source("a", "A", "page_watch", enabled=True, url="https://x.example/p", terms_url="https://x.example/t",
            terms_checked_at=date(2026, 1, 1), link_pattern="/p/"), "permission"),
    (Source("a", "A", "page_watch", enabled=True, url="https://x.example/p", terms_url="https://x.example/t",
            terms_checked_at=date(2026, 1, 1), permission="terms §4"), "link_pattern is required"),
    (Source("a", "A", "dataset_snapshot", enabled=True, terms_url="https://x.example/t",
            terms_checked_at=date(2026, 1, 1), lock_key="nope"), "lock_key"),
    (Source("a", "A", "scraper"), "unknown kind"),
])
def test_a_source_must_meet_the_rules_before_it_runs(source, why):
    assert any(why in p for p in source.problems(lock={"scento": {}}))


def test_duplicate_keys_are_refused(tmp_path):
    f = tmp_path / "s.toml"
    f.write_text('[[source]]\nkey="a"\nname="A"\nkind="feed"\n[[source]]\nkey="a"\nname="B"\nkind="feed"\n')
    with pytest.raises(ValueError, match="duplicate"):
        registry.load(f)


# ── polite fetching ──────────────────────────────────────────────────────────────────────────────────────────
def test_fetcher_identifies_itself_and_only_uses_https():
    web = FakeWeb({"https://x.example/": ok("hi")})
    f = fetcher(web)
    f.get("https://x.example/a")
    assert web.calls[0][1]["User-Agent"].startswith("PerfumeDictionaryBot/")
    assert "+https://" in web.calls[0][1]["User-Agent"]
    with pytest.raises(ValueError, match="https"):
        f.get("http://x.example/a")


def test_fetcher_respects_robots_txt():
    web = FakeWeb({"https://x.example/robots.txt": ok("User-agent: *\nDisallow: /private/\n"),
                   "https://x.example/": ok("page")})
    f = fetcher(web)
    assert f.get("https://x.example/public", check_robots=True).status == 200
    with pytest.raises(BlockedByRobots):
        f.get("https://x.example/private/x", check_robots=True)
    assert sum(1 for u, _ in web.calls if u.endswith("robots.txt")) == 1  # read once per site


def test_no_robots_txt_allows_but_forbidden_robots_txt_blocks():
    assert fetcher(FakeWeb({"https://x.example/": ok("p")})).allowed("https://x.example/a")  # robots 404
    assert not fetcher(FakeWeb({"https://y.example/robots.txt": (403,)})).allowed("https://y.example/a")


def test_fetcher_waits_between_requests_to_the_same_site_and_stops_on_429():
    waits, t = [], [100.0]
    f = Fetcher(transport=FakeWeb({"https://x.example/": ok("p"), "https://x.example/slow": (429,)}),
                min_interval=5, sleep=waits.append, clock=lambda: t[0])
    f.get("https://x.example/a")
    t[0] += 2
    f.get("https://x.example/b")
    assert waits == [3.0]
    with pytest.raises(RateLimited):
        f.get("https://x.example/slow")


def test_fetcher_sends_conditional_headers():
    web = FakeWeb({"https://x.example/": (304,)})
    fetcher(web).get("https://x.example/a", etag='"v1"', last_modified="Mon, 01 Dec 2026 00:00:00 GMT")
    h = web.calls[0][1]
    assert h["If-None-Match"] == '"v1"' and h["If-Modified-Since"].startswith("Mon")


# ── dataset snapshot ────────────────────────────────────────────────────────────────────────────────────────
LOCK = {"scento": {"name": "Scento Perfume Database", "repository": "https://github.com/Scento-com/perfume-dataset",
                   "commit": "a" * 40, "files": {"perfumes.csv": hashlib.sha256(b"old").hexdigest()}}}
SNAP = Source("scento", "Scento", "dataset_snapshot", enabled=True, lock_key="scento", min_interval_seconds=0)


def test_snapshot_up_to_date_creates_nothing(db):
    res = run_snapshot(db, SNAP, fetcher(FakeWeb({})), LOCK, head_of=lambda repo: "a" * 40)
    assert res.leads == 0 and "up to date" in res.notes[0]


def test_new_snapshot_with_changed_data_creates_one_lead(db):
    web = FakeWeb({"https://raw.githubusercontent.com/": ok("new")})
    for _ in range(2):
        run_snapshot(db, SNAP, fetcher(web), LOCK, head_of=lambda repo: "b" * 40)
    (lead,) = leads(db, "new_snapshot")
    assert lead.detail["changed"] == ["perfumes.csv"] and "compare" in lead.url
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.is_synthetic.is_(False))) == 0


def test_new_commit_without_data_changes_is_not_a_lead(db):
    web = FakeWeb({"https://raw.githubusercontent.com/": ok("old")})
    res = run_snapshot(db, SNAP, fetcher(web), LOCK, head_of=lambda repo: "c" * 40)
    assert res.leads == 0 and "unchanged" in res.notes[0]


# ── Wikidata ───────────────────────────────────────────────────────────────────────────────────────────────
WD = Source("wikidata", "Wikidata", "wikidata", enabled=True, licence="CC0 1.0",
            terms_url="https://www.wikidata.org/wiki/Wikidata:Licensing", terms_checked_at=date(2026, 12, 11),
            writes=["release_year", "perfumers"], url="https://query.wikidata.org/sparql", min_interval_seconds=0)


def row(qid, label, brand, date_=None, inception=None, creator=None):
    b = {"item": {"value": f"http://www.wikidata.org/entity/{qid}"}, "itemLabel": {"value": label},
         "brandName": {"value": brand}}
    if date_:
        b["date"] = {"value": f"{date_}-01-01T00:00:00Z"}
    if inception:
        b["inception"] = {"value": f"{inception}-01-01T00:00:00Z"}
    if creator:
        b["creator"] = {"value": f"http://www.wikidata.org/entity/{creator[0]}"}
        b["creatorLabel"] = {"value": creator[1]}
    return b


def sparql(*rows_) -> Response:
    return ok(json.dumps({"head": {"vars": []}, "results": {"bindings": list(rows_)}}))


def test_wikidata_items_take_the_earliest_year_and_human_creators():
    items = wikidata_items([row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019, creator=("Q9", "A. Nose")),
                            row("Q1", "Rose Noir", "Maison Exemplaire", date_=2018, creator=("Q8", "B. Nose")),
                            row("Q2", "Old One", "Maison Exemplaire", inception=1921),
                            row("Q3", "Odd", "Maison Exemplaire", date_="0001")])
    assert items["Q1"]["year"] == 2018 and items["Q1"]["creators"] == {"Q9": "A. Nose", "Q8": "B. Nose"}
    assert items["Q2"]["year"] == 1921 and items["Q3"]["year"] is None


def test_wikidata_fills_a_missing_launch_year_with_a_citation(db):
    b = house(db)
    p = perfume(db, b, "Rose Noir")
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019))})
    res = run_wikidata(db, WD, fetcher(web))
    assert res.facts == 1 and p.release_year == 2019
    cite = db.scalar(select(FactSource).where(FactSource.entity_id == p.id, FactSource.field == "release_year"))
    assert cite.source_url == "https://www.wikidata.org/wiki/Q1"
    assert db.scalar(select(DataSource.licence).where(DataSource.id == cite.data_source_id)) == "CC0 1.0"
    assert db.scalar(select(ExternalId.external_id).where(ExternalId.entity_id == p.id,
                                                          ExternalId.provider == "wikidata")) == "Q1"
    query = parse_qs(urlparse(web.calls[0][0]).query)["query"][0]
    assert '"Maison Exemplaire"@en' in query


def test_wikidata_never_overwrites_a_year_it_disagrees_with(db):
    b = house(db)
    p = perfume(db, b, "Rose Noir", year=2017)
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019))})
    run_wikidata(db, WD, fetcher(web))
    assert p.release_year == 2017
    (lead,) = leads(db, "conflict")
    assert lead.detail == {"field": "release_year", "ours": 2017, "theirs": 2019} and lead.perfume_id == p.id


def test_wikidata_skips_names_shared_by_several_concentrations(db):
    b = house(db)
    db.add(Perfume(name="Sauvage", slug="maison-exemplaire-sauvage-edt", brand_id=b.id, concentration="edt",
                   is_synthetic=False))
    db.add(Perfume(name="Sauvage", slug="maison-exemplaire-sauvage-edp", brand_id=b.id, concentration="edp",
                   is_synthetic=False))
    db.flush()
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q1", "Sauvage", "Maison Exemplaire", date_=2015))})
    res = run_wikidata(db, WD, fetcher(web))
    assert res.facts == 0 and not leads(db)


def test_recent_wikidata_perfumes_we_dont_have_become_leads_old_ones_dont(db):
    house(db)
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q5", "Brand New", "Maison Exemplaire", date_=2026),
                                                         row("Q6", "Classic", "Maison Exemplaire", date_=1990))})
    run_wikidata(db, WD, fetcher(web))
    assert [lead.title for lead in leads(db, "new_perfume")] == ["Maison Exemplaire Brand New (2026)"]


def test_wikidata_adds_perfumers_only_where_we_have_none(db):
    b = house(db)
    p = perfume(db, b, "Rose Noir", year=2019)
    web = FakeWeb({"https://query.wikidata.org/": sparql(
        row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019, creator=("Q9", "Ada Nose")))})
    run_wikidata(db, WD, fetcher(web))
    db.refresh(p)
    assert [lnk.perfumer.name for lnk in p.perfumer_links] == ["Ada Nose"]
    assert db.scalar(select(FactSource.id).where(FactSource.entity_id == p.id, FactSource.field == "perfumers"))
    run_wikidata(db, WD, fetcher(web))  # idempotent
    assert db.scalar(select(func.count()).select_from(Perfumer).where(Perfumer.name == "Ada Nose")) == 1


def test_wikidata_writes_only_the_facts_the_registry_allows(db):
    b = house(db)
    p = perfume(db, b, "Rose Noir")
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019))})
    src = Source(**{**WD.__dict__, "writes": []})
    run_wikidata(db, src, fetcher(web))
    assert p.release_year is None


# ── press-release feeds ─────────────────────────────────────────────────────────────────────────────────────
RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Beauty news</title>
<item><title>Maison Exemplaire launches Rose Noir Elixir</title><link>https://news.example/1</link>
<guid>n1</guid><pubDate>Mon, 07 Dec 2026 09:00:00 GMT</pubDate></item>
<item><title>Maison Exemplaire opens a new store</title><link>https://news.example/2</link></item>
<item><title>Unknown House unveils a new fragrance</title><link>https://news.example/3</link></item>
</channel></rss>"""
ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Newsroom</title>
<entry><title>New fragrance: Ambre Lumiere</title><link rel="alternate" href="https://house.example/a"/>
<id>tag:house.example,2026:a</id><published>2026-12-01T00:00:00Z</published></entry></feed>"""
FEED = Source("news", "News", "feed", enabled=True, url="https://news.example/feed.xml",
              terms_url="https://news.example/terms", terms_checked_at=date(2026, 12, 1), min_interval_seconds=0)


def test_parse_rss_and_atom():
    assert [i["title"] for i in parse_feed(RSS)][0] == "Maison Exemplaire launches Rose Noir Elixir"
    (a,) = parse_feed(ATOM)
    assert a["link"] == "https://house.example/a" and a["id"].startswith("tag:")


def test_feed_launch_headlines_about_our_houses_become_leads_once(db):
    house(db)
    web = FakeWeb({"https://news.example/feed.xml": ok(RSS, etag='"v1"')})
    for _ in range(2):
        run_feed(db, FEED, fetcher(web), BrandIndex.build(db))
    (lead,) = leads(db, "launch_news")
    assert lead.title == "Maison Exemplaire launches Rose Noir Elixir" and lead.url == "https://news.example/1"
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.is_synthetic.is_(False))) == 0
    assert web.calls[-1][1].get("If-None-Match") == '"v1"'


def test_a_house_feed_attributes_every_launch_to_that_house(db):
    house(db)
    src = Source(**{**FEED.__dict__, "url": "https://house.example/feed", "brand": "maison-exemplaire"})
    run_feed(db, src, fetcher(FakeWeb({"https://house.example/feed": ok(ATOM)})), BrandIndex.build(db))
    (lead,) = leads(db, "launch_news")
    assert lead.title == "New fragrance: Ambre Lumiere" and lead.detail["house"] == "maison-exemplaire"


def test_feed_not_modified_creates_nothing(db):
    house(db)
    res = run_feed(db, FEED, fetcher(FakeWeb({"https://news.example/feed.xml": (304,)})), BrandIndex.build(db))
    assert res.leads == 0 and "no change" in res.notes[0]


def test_brand_index_prefers_the_longest_name():
    from uuid import uuid4

    a, b = uuid4(), uuid4()
    import re

    idx = BrandIndex([(re.compile(r"(?<!\w)Maison Exemplaire(?!\w)", re.I), a, "me"),
                      (re.compile(r"(?<!\w)Maison(?!\w)", re.I), b, "m")])
    assert idx.find("maison exemplaire launches") == (a, "me") and idx.find("nothing here") is None


# ── a house's launches page ──────────────────────────────────────────────────────────────────────────────────
PAGE1 = """<html><body><a href="/fragrance/rose-noir">Rose Noir</a> <a href="/about">About</a>
<a href="https://house.example/fragrance/ambre#top">Ambre <b>Lumiere</b></a></body></html>"""
PAGE2 = PAGE1.replace("</body>", '<a href="/fragrance/iris-nuit">Iris Nuit</a></body>')
WATCH = Source("house", "House launches", "page_watch", enabled=True, url="https://house.example/new",
               brand="maison-exemplaire", link_pattern=r"/fragrance/[^/]+$", terms_url="https://house.example/t",
               terms_checked_at=date(2026, 12, 1), permission="terms allow it", min_interval_seconds=0)


def test_product_links_are_absolute_and_text_only():
    assert product_links(PAGE1, "https://house.example/new", WATCH.link_pattern) == {
        "https://house.example/fragrance/rose-noir": "Rose Noir",
        "https://house.example/fragrance/ambre": "Ambre Lumiere"}


def test_page_watch_records_a_baseline_then_reports_only_new_products(db):
    b = house(db)
    perfume(db, b, "Ambre Lumiere")
    res1 = run_page_watch(db, WATCH, fetcher(FakeWeb({"https://house.example/new": ok(PAGE1)})))
    assert res1.leads == 0 and "baseline" in res1.notes[0]
    run_page_watch(db, WATCH, fetcher(FakeWeb({"https://house.example/new": ok(PAGE2)})))
    (lead,) = leads(db, "new_perfume")
    assert lead.title == "Maison Exemplaire: Iris Nuit" and lead.brand_id == b.id


def test_page_watch_does_not_fetch_what_robots_txt_disallows(db):
    house(db)
    web = FakeWeb({"https://house.example/robots.txt": ok("User-agent: *\nDisallow: /new\n"),
                   "https://house.example/new": ok(PAGE1)})
    with pytest.raises(BlockedByRobots):
        run_page_watch(db, WATCH, fetcher(web))
    assert [u for u, _ in web.calls] == ["https://house.example/robots.txt"]


# ── runner ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_runner_skips_disabled_and_invalid_sources_and_survives_failures(db):
    house(db)
    db.commit()  # the runner rolls back a failed source; keep the setup
    broken = Source(**{**FEED.__dict__, "key": "broken", "url": "https://broken.example/feed"})
    invalid = Source("nope", "No terms", "feed", enabled=True, url="https://x.example/f")
    off = Source("off", "Off", "feed")
    web = FakeWeb({"https://news.example/feed.xml": ok(RSS), "https://broken.example/feed": ok("<not xml")})
    rep = run(db, [broken, FEED, invalid, off], fetcher(web), {}, dry_run=False)
    status = {r.key: r.status for r in rep.results}
    assert status["broken"].startswith("error") and status["news"] == "ok"
    assert dict(rep.skipped) == {"nope": "terms_url (https) is required before enabling; terms_checked_at is "
                                         "required before enabling", "off": "disabled"}
    assert rep.open_leads == 1
    text = render(rep)
    assert "| news | feed | ok |" in text and "skipped: disabled" in text


def test_dry_run_saves_nothing(db):
    b = house(db)
    p = perfume(db, b, "Rose Noir")
    web = FakeWeb({"https://query.wikidata.org/": sparql(row("Q1", "Rose Noir", "Maison Exemplaire", date_=2019))})
    rep = run(db, [WD], fetcher(web), {}, dry_run=True)
    assert rep.results[0].facts == 1
    db.expire_all()
    assert db.get(Perfume, p.id) is None or db.get(Perfume, p.id).release_year is None
