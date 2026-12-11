"""Catalogue import pipeline, against a small SYNTHETIC dataset shaped like the Scento files.

Each test runs in a transaction that is rolled back, so the shared test database (and the catalogue tests' fixed
counts) are untouched."""
import csv
import hashlib
import json
from pathlib import Path

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.catalogue_import import manifest as M
from app.catalogue_import import normalise as N
from app.catalogue_import.adapters import ManualCsv, ScentoDataset
from app.catalogue_import.pipeline import Importer, ManifestRow
from app.catalogue_import.report import duplicates, render, uncited_published
from app.catalogue_import.sources import ChecksumMismatch, load_lock, materialise
from app.models import DataSource, FactSource, Perfume

PERFUME_COLS = ["id", "name", "house_id", "house", "year", "perfumers", "concentration", "family", "secondary_family",
                "character", "seasons", "times_of_day", "top_notes", "heart_notes", "base_notes", "notes",
                "description", "popularity_rank", "url"]
HOUSES = [
    {"id": "maison-exemplaire", "name": "Maison Exemplaire", "country": "France", "founded": "", "type": "designer",
     "portrait": "Fictional house (test fixture).", "perfume_count": "4", "url": "https://example.test/h/exemplaire"},
    {"id": "dar-fictif", "name": "Dar Fictif", "country": "United Arab Emirates", "founded": "", "type": "arabian",
     "portrait": "Fictional house (test fixture).", "perfume_count": "1", "url": "https://example.test/h/dar"},
]
MATERIALS = [
    {"id": "bergamot", "name": "Bergamot", "aliases": "", "material_family": "Citrus"},
    {"id": "rose", "name": "Rose", "aliases": "Rosa", "material_family": "Floral"},
    {"id": "orris", "name": "Orris", "aliases": "Iris Root", "material_family": "Powdery"},
    {"id": "sandalwood", "name": "Sandalwood", "aliases": "", "material_family": "Wood"},
    {"id": "oud", "name": "Oud", "aliases": "Agarwood", "material_family": "Oud"},
]


def perfume(pid, name, house="maison-exemplaire", conc="eau-de-parfum", top="Bergamot", heart="Rose",
            base="Sandalwood", rank="", year="", perfumers=""):
    notes = "; ".join(x for x in (top, heart, base) if x)
    return {"id": pid, "name": name, "house_id": house, "house": house, "year": year, "perfumers": perfumers,
            "concentration": conc, "family": "Petal Garden", "secondary_family": "", "character": "", "seasons": "",
            "times_of_day": "", "top_notes": top, "heart_notes": heart, "base_notes": base, "notes": notes,
            "description": f"Synthetic test perfume {name}.", "popularity_rank": rank,
            "url": f"https://example.test/p/{pid}"}


PERFUMES = [
    perfume("rose-noir", "Rose Noir", rank="3", year="2019", perfumers="Ada Fixture"),
    perfume("oud-imaginaire", "Oud Imaginaire", house="dar-fictif", top="Bergamot", heart="Rose", base="Oud", rank="5"),
    perfume("odd-conc", "Odd Concentration", conc="eau-fraiche", rank="7"),
    perfume("no-pyramid", "No Pyramid", top="", heart="", base="", rank="9"),
    perfume("orphan", "Orphan", house="unknown-house", rank="11"),
]


def write_dataset(directory: Path, perfumes=PERFUMES) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    for name, cols, rows in [("perfumes.csv", PERFUME_COLS, perfumes), ("houses.csv", list(HOUSES[0]), HOUSES),
                             ("materials.csv", ["id", "name", "aliases", "material_family", "origin", "smell", "url"],
                              [{**m, "origin": "natural", "smell": "", "url": ""} for m in MATERIALS])]:
        with (directory / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    files = {n: hashlib.sha256((directory / n).read_bytes()).hexdigest()
             for n in ("perfumes.csv", "houses.csv", "materials.csv")}
    lock = directory / "lock.json"
    lock.write_text(json.dumps({"scento": {
        "name": "Synthetic Scento-shaped fixture", "repository": "https://github.com/example/fixture",
        "commit": "f" * 40,
        "snapshot": "2026-10-29", "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
        "terms_url": "https://example.test/terms", "attribution": "Fixture — https://example.test",
        "terms_checked_at": "2026-11-29", "files": files}}))
    return lock


CHECKED = {"brand_page_url": "https://www.maison-exemplaire.example/parfums/rose-noir", "verified_by": "tester",
           "verified_on": "2026-11-01", "verified_fields": "name,concentration,notes"}


def rows(*specs, batch="1", status="approved", checked=True, **override) -> list[ManifestRow]:
    extra = {**(CHECKED if checked else {}), **override}
    return [ManifestRow(manifest_id=f"M{i:04d}", segment=seg, brand="", perfume="", concentration="", priority="1",
                        batch=batch, scento_id=sid, status=status, **extra) for i, (sid, seg) in enumerate(specs, 1)]


@pytest.fixture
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


@pytest.fixture
def importer(db, tmp_path):
    lock = write_dataset(tmp_path / "ds")
    src = load_lock("scento", lock)
    return Importer(db, src, ScentoDataset(materialise(src, tmp_path / "ds")).load(), code_version="test")


def count(db, table):
    return db.scalar(text(f"SELECT count(*) FROM {table}"))  # noqa: S608 (fixed table names)


# ── sources and normalisation ────────────────────────────────────────────────────────────────────────────────────

def test_pinned_files_are_checksum_verified(tmp_path):
    lock = write_dataset(tmp_path / "ds")
    src = load_lock("scento", lock)
    assert materialise(src, tmp_path / "ds") == tmp_path / "ds"
    (tmp_path / "ds" / "perfumes.csv").write_text("tampered")
    with pytest.raises(ChecksumMismatch):
        materialise(src, tmp_path / "ds")


@pytest.mark.parametrize(("raw", "ours"), [("eau-de-parfum", "edp"), ("eau-de-toilette", "edt"), ("extrait", "extrait"),
                                            ("eau-fraiche", None), ("elixir", "elixir"), ("", None)])
def test_concentrations_map_or_stay_unmapped(raw, ours):
    assert N.CONCENTRATIONS.get(raw) == ours


def test_year_accepts_only_plausible_years():
    assert N.year("2019") == 2019
    assert N.year("") is None
    assert N.year("19") is None


def test_every_scento_family_maps_to_one_of_ours_or_uses_the_secondary():
    ours = {"fresh", "floral", "amber", "woody", "gourmand", "chypre", "fougere", "leather"}
    assert len(N.FAMILIES) + len(N.USE_SECONDARY) == 14 and not set(N.FAMILIES) & N.USE_SECONDARY
    assert set(N.FAMILIES.values()) <= ours


def test_manual_records_must_cite_an_https_page(tmp_path):
    path = tmp_path / "manual.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[*PERFUME_COLS, "source_url"])
        w.writeheader()
        w.writerow({**perfume("m1", "Manual One"), "source_url": "http://insecure.test"})
    with pytest.raises(ValueError, match="source_url"):
        ManualCsv(path).load()


# ── manifest drafting rule ───────────────────────────────────────────────────────────────────────────────────────

def test_manifest_draft_follows_the_rule(tmp_path):
    extra = [perfume(f"ex-{i}", f"Extra {i}", rank=str(20 + i)) for i in range(5)]
    lock = write_dataset(tmp_path / "ds", PERFUMES + extra)
    cat = ScentoDataset(materialise(load_lock("scento", lock), tmp_path / "ds")).load()
    drafted = M.draft(cat, "1", {"designer": 3, "middle_eastern": 1}, {"designer": 2, "middle_eastern": 1}, set())
    designer = [r["scento_id"] for r in drafted if r["segment"] == "designer"]
    assert designer == ["rose-noir", "ex-0"]  # best first, house cap 2; odd conc/no notes/orphan out
    assert [r["scento_id"] for r in drafted if r["segment"] == "middle_eastern"] == ["oud-imaginaire"]
    assert {r["status"] for r in drafted} == {"proposed"}
    again = M.draft(cat, "2", {"designer": 3}, {"designer": 3}, {r["scento_id"] for r in drafted})
    assert "rose-noir" not in [r["scento_id"] for r in again]


# ── the pipeline ─────────────────────────────────────────────────────────────────────────────────────────────────

def test_dry_run_stages_but_never_touches_the_catalogue(db, importer):
    before = count(db, "perfumes")
    run, out = importer.run(rows(("rose-noir", "designer")), "1", "dry_run")
    assert run.mode == "dry_run" and [o.status for o in out] == ["new"]
    assert count(db, "perfumes") == before
    assert count(db, "staging_records") >= 1


def test_publish_creates_cited_records_and_is_idempotent(db, importer):
    spec = rows(("rose-noir", "designer"), ("oud-imaginaire", "middle_eastern"))
    _, out = importer.run(spec, "1", "publish")
    assert [o.status for o in out] == ["published", "published"]
    snapshot = {t: count(db, t) for t in ("perfumes", "brands", "notes", "fact_sources", "external_ids",
                                          "staging_records", "perfume_notes", "perfume_accords")}
    importer.run(spec, "1", "publish")
    assert {t: count(db, t) for t in snapshot} == snapshot  # second run: no change at all

    from app.models import Brand, Perfume, PerfumeAccord
    p = db.scalar(select(Perfume).where(Perfume.name == "Rose Noir"))
    assert p.release_year == 2019 and p.concentration == "edp" and not p.is_synthetic
    assert db.scalar(select(Brand.segment).where(Brand.id == p.brand_id)) == "designer"
    assert db.scalar(select(Brand.country).where(Brand.id == p.brand_id)) == "FR"
    assert {link.position.value: link.note.name for link in p.note_links} == {"top": "Bergamot", "heart": "Rose",
                                                                              "base": "Sandalwood"}
    assert {m for (m,) in db.execute(select(PerfumeAccord.method).where(PerfumeAccord.perfume_id == p.id))} == {
        "derived"}
    assert [x.perfumer.name for x in p.perfumer_links] == ["Ada Fixture"]
    assert uncited_published(db, "scento") == [] and duplicates(db) == 0


def test_notes_resolve_through_existing_aliases(db, importer):
    importer.run(rows(("oud-imaginaire", "middle_eastern")), "1", "publish")
    from app.models import Note, Perfume
    p = db.scalar(select(Perfume).where(Perfume.name == "Oud Imaginaire"))
    base = [link.note for link in p.note_links if link.position.value == "base"]
    # "Oud" matches the reference note; no second Oud note is created
    assert [n.slug for n in base] == ["oud"]
    assert db.scalar(select(func.count()).select_from(Note).where(Note.slug.like("oud%"))) == 1


@pytest.mark.parametrize(("sid", "reason"), [("odd-conc", "unmapped_concentration"),
                                             ("no-pyramid", "missing_pyramid"), ("orphan", "unknown_house")])
def test_problems_go_to_review_and_are_never_published(db, importer, sid, reason):
    from app.models import ExternalId, ReviewItem
    _, out = importer.run(rows((sid, "designer")), "1", "publish")
    assert out[0].status == "review" and reason in out[0].reasons
    assert db.scalar(select(ReviewItem.reason).where(ReviewItem.reason == reason)) == reason
    assert not db.scalar(select(ExternalId).where(ExternalId.external_id == sid))


def test_a_near_duplicate_from_another_source_is_sent_to_review_not_merged(db, importer):
    from app.models import Brand

    brand = Brand(name="Maison Exemplaire", slug="maison-exemplaire", is_synthetic=False)
    db.add(brand)
    db.flush()
    db.add(Perfume(name="Rose Noire", slug="maison-exemplaire-rose-noire", brand_id=brand.id, is_synthetic=False))
    db.flush()
    _, out = importer.run(rows(("rose-noir", "designer")), "1", "publish")
    assert out[0].status == "review" and out[0].reasons == ["ambiguous_match"]


def test_close_names_the_source_lists_separately_are_both_published(db, tmp_path):
    pair = [perfume("cni-man", "Club Intense Man", rank="1"), perfume("cni-woman", "Club Intense Woman", rank="2")]
    lock = write_dataset(tmp_path / "pair", pair)
    src = load_lock("scento", lock)
    imp = Importer(db, src, ScentoDataset(materialise(src, tmp_path / "pair")).load())
    assert db.scalar(text("SELECT similarity('Club Intense Man', 'club intense woman')")) >= 0.7
    _, out = imp.run(rows(("cni-man", "designer"), ("cni-woman", "designer")), "1", "publish")
    assert [o.status for o in out] == ["published", "published"]


def test_an_approved_review_item_lets_the_record_through(db, importer):
    from app.models import Perfume, ReviewItem
    importer.run(rows(("odd-conc", "designer")), "1", "publish")
    item = db.scalar(select(ReviewItem).where(ReviewItem.reason == "unmapped_concentration"))
    item.status, item.decided_by = "approved", "owner"
    _, out = importer.run(rows(("odd-conc", "designer")), "1", "publish")
    assert out[0].status == "published"
    assert db.scalar(select(Perfume.concentration).where(Perfume.name == "Elixir Test")) is None  # left unrecorded


def test_only_approved_rows_are_published(db, importer):
    _, out = importer.run(rows(("rose-noir", "designer"), status="proposed"), "1", "publish")
    assert out == []


def test_inspired_by_cannot_be_stored(db, importer):
    importer.run(rows(("rose-noir", "designer"), ("oud-imaginaire", "middle_eastern")), "1", "publish")
    with pytest.raises(IntegrityError):
        db.execute(text("INSERT INTO perfume_relations SELECT a.id, b.id, 'inspired_by' FROM perfumes a, perfumes b "
                        "WHERE a.name = 'Oud Imaginaire' AND b.name = 'Rose Noir'"))
        db.flush()


def test_perfume_detail_exposes_sources_and_licence(db, importer):
    from app.models import Perfume
    from app.services.catalogue import perfume_detail_dict
    importer.run(rows(("rose-noir", "designer")), "1", "publish")
    d = perfume_detail_dict(db.scalar(select(Perfume).where(Perfume.name == "Rose Noir")), db)
    fields = {s["field"] for s in d["sources"]}
    assert {"name", "brand", "notes.top", "notes.heart", "notes.base", "release_year", "perfumers"} <= fields
    assert {s["source_url"] for s in d["sources"]} == {"https://example.test/p/rose-noir", CHECKED["brand_page_url"]}
    assert {s["source"] for s in d["sources"]} == {"Synthetic Scento-shaped fixture", "The perfume house's own website"}
    assert d["data_source"].attribution_text == "Fixture — https://example.test"
    assert d["accords"] and {a["method"] for a in d["accords"]} == {"derived"}


def test_report_states_checks_and_attribution(db, importer):
    run, out = importer.run(rows(("rose-noir", "designer"), ("odd-conc", "designer")), "1", "publish")
    report = render(db, run, importer.src, out)
    assert "Attribution required: Fixture" in report
    assert "missing a citation for a required fact: **0**" in report
    assert "unmapped_concentration" in report


# ── checked against the house's own page before publishing (owner decision, 2026-11-30) ─────────────────────────
def test_an_unchecked_row_is_not_published(db, importer):
    _, out = importer.run(rows(("rose-noir", "designer"), checked=False), "1", "publish")
    assert out[0].status == "unverified" and "not yet checked" in out[0].unverified
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.name == "Rose Noir")) == 0


@pytest.mark.parametrize("override, why", [
    ({"brand_page_url": "http://www.maison-exemplaire.example/x"}, "https"),
    ({"brand_page_url": "https://www.scento.com/perfume/rose-noir"}, "not the house's own page"),
    ({"brand_page_url": "https://www.fragrantica.com/perfume/x"}, "not the house's own page"),
    ({"verified_by": ""}, "verified_by"),
    ({"verified_on": "yesterday"}, "YYYY-MM-DD"),
    ({"verified_on": "2999-01-01"}, "future"),
    ({"verified_fields": "concentration,notes"}, "must include name"),
    ({"verified_fields": "name,smell"}, "unknown"),
])
def test_an_invalid_check_blocks_publishing(db, importer, override, why):
    _, out = importer.run(rows(("rose-noir", "designer"), **override), "1", "publish")
    assert out[0].status == "unverified" and why in out[0].unverified


def test_a_checked_row_is_cited_to_the_house_page_with_who_and_when(db, importer):
    importer.run(rows(("rose-noir", "designer")), "1", "publish")
    p = db.scalar(select(Perfume).where(Perfume.name == "Rose Noir"))
    assert p.last_verified_at.date().isoformat() == "2026-11-01"
    hp = db.scalar(select(DataSource).where(DataSource.slug == "house_pages"))
    facts = db.scalars(select(FactSource).where(FactSource.data_source_id == hp.id,
                                                FactSource.entity_id == p.id)).all()
    assert {f.field for f in facts} == {"name", "concentration", "notes.top", "notes.heart", "notes.base"}
    assert all(f.verified_by == "tester" and f.verified_at and f.source_url == CHECKED["brand_page_url"]
               for f in facts)
    # the open-data citation stays alongside it
    assert db.scalar(select(func.count()).select_from(FactSource).where(
        FactSource.entity_id == p.id, FactSource.field == "name")) == 2


def test_only_the_facts_the_page_showed_are_marked_checked(db, importer):
    importer.run(rows(("rose-noir", "designer"), verified_fields="name"), "1", "publish")
    hp = db.scalar(select(DataSource).where(DataSource.slug == "house_pages"))
    assert db.scalars(select(FactSource.field).where(FactSource.data_source_id == hp.id)).all() == ["name"]


def test_dry_run_reports_what_is_left_to_check(db, importer):
    run, out = importer.run(rows(("rose-noir", "designer"), checked=False), "1", "dry_run")
    assert out[0].status == "new" and out[0].unverified and not out[0].reasons
    assert "Checked: **0** of 1" in render(db, run, importer.src, out)


def test_verify_command_records_the_check_in_the_manifest(tmp_path):
    from app.catalogue_import.__main__ import main

    path = tmp_path / "manifest.csv"
    M.write([{"manifest_id": "M0001", "segment": "designer", "brand": "Maison Exemplaire", "perfume": "Rose Noir",
              "batch": "1", "scento_id": "rose-noir", "status": "approved"}], path)
    assert main(["verify", "M0001", "--url", "https://www.scento.com/x", "--by", "me", "--manifest", str(path)]) == 2
    assert M.read(path)[0]["verified_by"] == ""
    assert main(["verify", "M0001", "--url", CHECKED["brand_page_url"], "--by", "me", "--on", "2026-11-02",
                 "--manifest", str(path)]) == 0
    row = M.read(path)[0]
    assert (row["verified_by"], row["verified_on"]) == ("me", "2026-11-02")
    assert row["verified_fields"] == "name,concentration,notes.top,notes.heart,notes.base,notes.unordered"


def test_amouage_counts_as_middle_eastern():
    from app.catalogue_import.adapters import Catalogue

    cat = Catalogue(perfumes={}, houses={"amouage": {"type": "niche"}}, materials={}, material_by_name={})
    assert M.segment_of(cat, "amouage") == "middle_eastern"


def test_the_owner_can_skip_the_check_and_records_stay_unverified(db, importer):
    run, out = importer.run(rows(("rose-noir", "designer"), checked=False), "1", "publish", require_check=False)
    assert out[0].status == "published" and run.counts["published_unchecked"] == 1
    p = db.scalar(select(Perfume).where(Perfume.name == "Rose Noir"))
    assert p.last_verified_at is None
    assert not db.scalar(select(DataSource).where(DataSource.slug == "house_pages"))
    assert not uncited_published(db, importer.src.key)  # still fully cited to the open dataset
    assert "Check skipped for this publish" in render(db, run, importer.src, out)


def test_skipping_still_refuses_unapproved_rows_and_keeps_valid_checks(db, importer):
    _, out = importer.run(rows(("rose-noir", "designer"), status="proposed", checked=False), "1", "publish",
                          require_check=False)
    assert out == []
    importer.run(rows(("rose-noir", "designer")), "1", "publish", require_check=False)
    p = db.scalar(select(Perfume).where(Perfume.name == "Rose Noir"))
    assert p.last_verified_at is not None


# ── full catalogue (2026-12-11) ───────────────────────────────────────────────────────────────────────────────
def _one(db, tmp_path, rec, **kw):
    lock = write_dataset(tmp_path / rec["id"], [rec])
    src = load_lock("scento", lock)
    imp = Importer(db, src, ScentoDataset(materialise(src, tmp_path / rec["id"])).load())
    run, out = imp.run(rows((rec["id"], "designer")), "1", "publish", require_check=False)
    return imp, run, out


def test_notes_without_a_pyramid_are_published_unordered_and_cited(db, tmp_path):
    from app.services.catalogue import perfume_detail_dict, pyramid_of

    rec = perfume("flat", "Flat Notes", top="", heart="", base="")
    rec["notes"] = "Bergamot; Rose; Sandalwood"
    imp, _, out = _one(db, tmp_path, rec)
    assert out[0].status == "published"
    p = db.scalar(select(Perfume).where(Perfume.name == "Flat Notes"))
    pyr = pyramid_of(p)
    assert [n.name for n in pyr["unordered"]] == ["Bergamot", "Rose", "Sandalwood"] and not pyr["top"]
    assert "notes.unordered" in {s["field"] for s in perfume_detail_dict(p, db)["sources"]}
    assert p.accord_links  # accords still derived from the listed notes
    assert not uncited_published(db, imp.src.key)


def test_elixir_is_a_concentration(db, tmp_path):
    _, _, out = _one(db, tmp_path, perfume("elx", "Some Elixir", conc="elixir"))
    assert out[0].status == "published"
    assert db.scalar(select(Perfume.concentration).where(Perfume.name == "Some Elixir")) == "elixir"


@pytest.mark.parametrize(("primary", "secondary", "ours"), [
    ("Orchard Fruit", "Wood & Root", "woody"), ("Orchard Fruit", "Sunlit Citrus", "fresh"),
    ("Skin Musk", "Petal Garden", "floral"), ("Orchard Fruit", "", None), ("White Bloom", "", "floral")])
def test_fruit_and_musk_families_use_the_secondary_family(primary, secondary, ours):
    assert N.family(primary, secondary) == ours


def test_a_fruity_perfume_without_secondary_family_is_published_unclassified(db, tmp_path):
    rec = perfume("fruit", "Fruit Only")
    rec["family"] = "Orchard Fruit"
    _, _, out = _one(db, tmp_path, rec)
    assert out[0].status == "published" and out[0].family is None


def test_list_counts_and_filters_by_the_perfume_concentration(db, tmp_path):
    from app.services.catalogue import count_perfumes, list_perfumes

    _one(db, tmp_path, perfume("elx", "Some Elixir", conc="elixir"))
    rows_, _ = list_perfumes(db, concentration="elixir", limit=50)
    assert [p.name for p in rows_] == ["Some Elixir"]
    assert count_perfumes(db, concentration="elixir") == 1
    assert count_perfumes(db, q="some elixir") == 1


def test_remove_samples_keeps_real_records(db, tmp_path):
    from app.seed.__main__ import remove_samples, seed

    seed(db)
    _one(db, tmp_path, perfume("real", "Real One"))
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.is_synthetic.is_(True))) > 0
    remove_samples(db)
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.is_synthetic.is_(True))) == 0
    assert db.scalar(select(func.count()).select_from(Perfume).where(Perfume.name == "Real One")) == 1
