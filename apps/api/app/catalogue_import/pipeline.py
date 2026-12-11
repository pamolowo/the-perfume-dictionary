"""Manifest-driven import: stage → normalise → match → review → (publish).

Rules (docs/plans and ADR 0008):
- Idempotent: the same provider record with the same content is staged once; re-running changes nothing.
- Nothing is resolved by guesswork: unknown houses, unmapped concentrations, missing pyramids and near-duplicate
  names open review items; a record with an open review item is never published.
- Every published fact gets a ``fact_sources`` row naming the source and the URL.
"""
import csv
import hashlib
import json
import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalogue_import import normalise as N
from app.catalogue_import.adapters import Catalogue, RawRecord
from app.catalogue_import.manifest import verification
from app.catalogue_import.sources import PinnedSource
from app.core.text import slugify
from app.models import (
    Accord,
    Brand,
    BrandAlias,
    DataSource,
    ExternalId,
    FactSource,
    FragranceFamily,
    ImportRun,
    Note,
    NoteAlias,
    NotePosition,
    Perfume,
    PerfumeAccord,
    PerfumeNote,
    PerfumePerfumer,
    Perfumer,
    ReviewItem,
    StagingRecord,
)
from app.seed import fixtures as fx
from app.seed.__main__ import accord_profile, load_reference

# Trigram similarity at or above which a non-identical name in the same house goes to review (never merged).
# Measured: a one-letter typo ("Rose Noir"/"Rose Noire") scores 0.75; flankers score lower (Sauvage/Sauvage Elixir
# 0.53, Libre/Libre Intense 0.43), so 0.7 catches typos without flooding review with flankers.
SIMILAR_NAME = 0.7
POSITIONS = ("top", "heart", "base")
ALL_POSITIONS = (*POSITIONS, "unordered")


@dataclass
class ManifestRow:
    manifest_id: str
    segment: str
    brand: str
    perfume: str
    concentration: str
    priority: str
    batch: str
    scento_id: str
    status: str
    notes: str = ""
    brand_page_url: str = ""
    verified_fields: str = ""
    verified_by: str = ""
    verified_on: str = ""
    verification_note: str = ""

    @classmethod
    def read(cls, path: Path) -> list["ManifestRow"]:
        with path.open(newline="", encoding="utf-8") as f:
            return [cls(**{k: r.get(k, "") or "" for k in cls.__dataclass_fields__}) for r in csv.DictReader(f)]


@dataclass
class Outcome:
    manifest_id: str
    name: str
    house: str
    segment: str
    status: str  # new | matched | review | unverified | published | missing
    reasons: list[str] = field(default_factory=list)
    family: str | None = None
    unverified: str | None = None  # why the row may not be published yet (house-page check), if it may not


def _hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _now() -> datetime:
    return datetime.now(UTC)


class Importer:
    def __init__(self, db: Session, src: PinnedSource, catalogue: Catalogue, code_version: str = "dev"):
        self.db, self.src, self.cat, self.code_version = db, src, catalogue, code_version
        self.snapshot = datetime.combine(date.fromisoformat(src.snapshot), datetime.min.time(), tzinfo=UTC)
        self._note_cache: dict[str, Note] = {}

    # ── reference data the catalogue needs even where the synthetic seed never runs ─────────────────────────────
    def ensure_reference(self) -> DataSource:
        for name, slug, desc in fx.FAMILIES:
            if not self.db.scalar(select(FragranceFamily).where(FragranceFamily.slug == slug)):
                self.db.add(FragranceFamily(name=name, slug=slug, description=desc))
        for a in load_reference()["accords"]:
            if not self.db.scalar(select(Accord).where(Accord.slug == a["slug"])):
                self.db.add(Accord(name=a["name"], slug=a["slug"], description=a["description"]))
        ds = self.db.scalar(select(DataSource).where(DataSource.slug == self.src.key))
        if ds is None:
            ds = DataSource(slug=self.src.key, name=self.src.name, access_method="open_dataset",
                            licence=f"{self.src.licence}. Attribution: {self.src.attribution}",
                            redistribution_allowed=True, is_synthetic=False)
            self.db.add(ds)
        ds.licence_url, ds.terms_url = self.src.licence_url, self.src.terms_url
        ds.attribution_text = self.src.attribution
        ds.terms_checked_at = datetime.combine(date.fromisoformat(self.src.terms_checked_at), datetime.min.time(),
                                               tzinfo=UTC)
        self.db.flush()
        return ds

    def house_pages_source(self) -> DataSource:
        """Citations for facts a person confirmed on the perfume house's own website."""
        ds = self.db.scalar(select(DataSource).where(DataSource.slug == "house_pages"))
        if ds is None:
            ds = DataSource(slug="house_pages", name="The perfume house's own website", access_method="manual",
                            licence="Facts checked by a person against the page linked; no text, images or prices "
                                    "copied from it.",
                            redistribution_allowed=True, is_synthetic=False)
            self.db.add(ds)
            self.db.flush()
        return ds

    # ── stage + normalise + match ───────────────────────────────────────────────────────────────────────────────
    def stage(self, run: ImportRun, rec: RawRecord, entity_type: str = "perfume") -> StagingRecord:
        h = _hash(rec.payload)
        existing = self.db.scalar(select(StagingRecord).where(
            StagingRecord.provider == rec.provider, StagingRecord.external_id == rec.external_id,
            StagingRecord.payload_hash == h))
        if existing:
            return existing
        sr = StagingRecord(import_run_id=run.id, provider=rec.provider, external_id=rec.external_id,
                           entity_type=entity_type, payload=rec.payload, payload_hash=h, match_status="pending")
        self.db.add(sr)
        self.db.flush()
        return sr

    def normalise(self, rec: RawRecord, row: ManifestRow) -> tuple[dict, list[tuple[str, dict]]]:
        p, problems = rec.payload, []
        house = self.cat.houses.get(p.get("house_id", ""))
        if not house:
            problems.append(("unknown_house", {"house_id": p.get("house_id")}))
        raw_conc = (p.get("concentration") or "").strip()
        conc = N.CONCENTRATIONS.get(raw_conc) if raw_conc else None
        if raw_conc and conc is None:
            problems.append(("unmapped_concentration", {"value": raw_conc}))
        pyramid = {pos: N.split_list(p.get(f"{pos}_notes", "")) for pos in POSITIONS}
        # The source lists some perfumes' notes without splitting them into top/heart/base: keep them, unordered.
        pyramid["unordered"] = [] if any(pyramid.values()) else N.split_list(p.get("notes", ""))
        if not any(pyramid.values()):
            problems.append(("missing_pyramid", {}))
        unknown = [n for pos in ALL_POSITIONS for n in pyramid[pos] if n.lower() not in self.cat.material_by_name]
        if unknown:
            problems.append(("unknown_note", {"notes": unknown}))
        segment = row.segment or (N.SEGMENTS.get(house["type"]) if house else None)
        norm = {
            "name": p["name"].strip(), "house_id": p.get("house_id"), "house": house["name"] if house else None,
            "country": N.COUNTRIES.get(house.get("country", "")) if house else None,
            "segment": segment, "concentration": conc,
            "family": N.family(p.get("family", ""), p.get("secondary_family", "")),
            "provider_family": p.get("family"), "year": N.year(p.get("year", "")),
            "perfumers": N.split_list(p.get("perfumers", "")), "pyramid": pyramid,
            "description": (p.get("description") or "").strip() or None, "url": rec.url,
        }
        if p.get("family") and p["family"] not in N.FAMILIES and p["family"] not in N.USE_SECONDARY:
            problems.append(("conflicting_value", {"field": "family", "value": p.get("family")}))
        return norm, problems

    def match(self, rec: RawRecord, norm: dict) -> tuple[str, uuid.UUID | None, float | None, dict | None]:
        ext = self.db.scalar(select(ExternalId).where(
            ExternalId.provider == rec.provider, ExternalId.entity_type == "perfume",
            ExternalId.external_id == rec.external_id))
        if ext:
            return "matched", ext.entity_id, 1.0, None
        brand = self._find_brand(norm)
        if brand is None:
            return "new", None, None, None
        key = N.name_key(norm["name"])
        # Perfumes this provider already identifies as different records are not near-duplicates of this one
        # (Club de Nuit Intense Man / Woman): the near-duplicate check is for the same perfume from two sources.
        same_provider = select(ExternalId.entity_id).where(ExternalId.provider == rec.provider,
                                                           ExternalId.entity_type == "perfume")
        for p in self.db.scalars(select(Perfume).where(Perfume.brand_id == brand.id)):
            if N.name_key(p.name) == key and (p.concentration or None) == norm["concentration"]:
                return "matched", p.id, 1.0, None
        folded = N.name_key(norm["name"]).replace("-", " ")
        sim = func.similarity(func.f_unaccent(Perfume.name), folded)
        best = self.db.execute(
            select(Perfume.id, Perfume.name, sim.label("s")).where(Perfume.brand_id == brand.id,
                                                                   Perfume.id.not_in(same_provider))
            .order_by(sim.desc()).limit(1)
        ).first()
        if best and best.s >= SIMILAR_NAME:
            return "ambiguous", None, float(best.s), {"candidate_id": str(best.id), "candidate": best.name}
        return "new", None, None, None

    def _find_brand(self, norm: dict) -> Brand | None:
        if not norm["house"]:
            return None
        ext = self.db.scalar(select(ExternalId).where(ExternalId.provider == self.src.key,
                                                      ExternalId.entity_type == "brand",
                                                      ExternalId.external_id == norm["house_id"]))
        if ext:
            return self.db.get(Brand, ext.entity_id)
        slug = slugify(norm["house"])
        brand = self.db.scalar(select(Brand).where(Brand.slug == slug))
        if brand:
            return brand
        alias = self.db.scalar(select(BrandAlias).where(BrandAlias.alias_slug == slug))
        return self.db.get(Brand, alias.brand_id) if alias else None

    # ── publish ─────────────────────────────────────────────────────────────────────────────────────────────────
    def _cite(self, ds: DataSource, entity_type: str, entity_id: uuid.UUID, fld: str, url: str | None):
        exists = self.db.scalar(select(FactSource).where(
            FactSource.entity_type == entity_type, FactSource.entity_id == entity_id, FactSource.field == fld,
            FactSource.data_source_id == ds.id))
        if not exists:
            self.db.add(FactSource(entity_type=entity_type, entity_id=entity_id, field=fld, data_source_id=ds.id,
                                   source_url=url, retrieved_at=self.snapshot))

    def _ext(self, entity_type: str, entity_id: uuid.UUID, external_id: str, url: str | None):
        if not self.db.scalar(select(ExternalId).where(
                ExternalId.provider == self.src.key, ExternalId.entity_type == entity_type,
                ExternalId.external_id == external_id)):
            self.db.add(ExternalId(entity_type=entity_type, entity_id=entity_id, provider=self.src.key,
                                   external_id=external_id, url=url))

    def _brand(self, ds: DataSource, norm: dict) -> Brand:
        brand = self._find_brand(norm)
        house = self.cat.houses[norm["house_id"]]
        if brand is None:
            brand = Brand(name=norm["house"], slug=slugify(norm["house"]), data_source_id=ds.id, is_synthetic=False)
            self.db.add(brand)
            self.db.flush()
        brand.country = brand.country or norm["country"]
        brand.segment = norm["segment"] or brand.segment
        self._ext("brand", brand.id, norm["house_id"], house.get("url"))
        self._cite(ds, "brand", brand.id, "name", house.get("url"))
        if norm["country"]:
            self._cite(ds, "brand", brand.id, "country", house.get("url"))
        return brand

    def _note(self, ds: DataSource, name: str) -> Note:
        mid = self.cat.material_by_name[name.lower()]
        if mid in self._note_cache:
            return self._note_cache[mid]
        m = self.cat.materials[mid]
        candidates = [m["name"], *N.split_list(m["aliases"].replace(";", "; "))]
        note = None
        for c in candidates:
            note = self._existing_note(slugify(c))
            if note:
                break
        if note is None:
            fam = N.MATERIAL_FAMILIES.get(m["material_family"], ("other", {}))[0]
            note = Note(name=m["name"], slug=slugify(m["name"]), family=fam, description=m.get("smell") or None)
            self.db.add(note)
            self.db.flush()
            self._cite(ds, "note", note.id, "name", m.get("url"))
            existing = {a.alias_slug for a in note.aliases}
            for alias in N.split_list(m["aliases"]):
                s = slugify(alias)
                taken = self.db.scalar(select(NoteAlias).where(NoteAlias.alias_slug == s)) or self.db.scalar(
                    select(Note).where(Note.slug == s))
                if s and s not in existing and not taken:
                    self.db.add(NoteAlias(note_id=note.id, alias=alias, alias_slug=s))
                    existing.add(s)
        self._ext("note", note.id, mid, m.get("url"))
        self._note_cache[mid] = note
        return note

    def _existing_note(self, slug: str) -> Note | None:
        note = self.db.scalar(select(Note).where(Note.slug == slug))
        if note:
            return note
        alias = self.db.scalar(select(NoteAlias).where(NoteAlias.alias_slug == slug))
        return self.db.get(Note, alias.note_id) if alias else None

    def _accords_for(self, norm: dict) -> dict[str, int]:
        ref = {n["slug"]: n["accords"] for n in load_reference()["notes"]}
        weights: dict[str, dict[str, float]] = {}
        for pos in ALL_POSITIONS:
            for n in norm["pyramid"][pos]:
                m = self.cat.materials[self.cat.material_by_name[n.lower()]]
                weights[n] = ref.get(slugify(m["name"])) or N.MATERIAL_FAMILIES.get(m["material_family"], ("", {}))[1]
        return accord_profile(norm["pyramid"], weights)

    def publish(self, ds: DataSource, rec: RawRecord, norm: dict, matched_id: uuid.UUID | None) -> Perfume:
        brand = self._brand(ds, norm)
        perfume = self.db.get(Perfume, matched_id) if matched_id else None
        if perfume is None:
            base = f"{brand.slug}-{slugify(norm['name'])}"
            slug = base if not self.db.scalar(select(Perfume).where(Perfume.slug == base)) else (
                f"{base}-{norm['concentration']}")
            perfume = Perfume(brand_id=brand.id, name=norm["name"], slug=slug, data_source_id=ds.id,
                              is_synthetic=False)
            self.db.add(perfume)
        perfume.concentration = norm["concentration"]
        perfume.release_year = norm["year"] or perfume.release_year
        perfume.description = norm["description"]
        fam = self.db.scalar(select(FragranceFamily).where(FragranceFamily.slug == norm["family"])) if norm[
            "family"] else None
        perfume.family_id = fam.id if fam else None
        self.db.flush()
        # pyramid + derived accords are replaced wholesale from the source (it is the citation for them)
        for link in list(perfume.note_links):
            self.db.delete(link)
        for link in list(perfume.accord_links):
            self.db.delete(link)
        self.db.flush()
        for pos in ALL_POSITIONS:
            seen = set()
            for i, n in enumerate(norm["pyramid"][pos]):
                note = self._note(ds, n)
                if note.id in seen:
                    continue
                seen.add(note.id)
                self.db.add(PerfumeNote(perfume_id=perfume.id, note_id=note.id, position=NotePosition(pos),
                                        sort_order=i))
        accords = {a.slug.replace("-", "_"): a for a in self.db.scalars(select(Accord))}
        for key, strength in self._accords_for(norm).items():
            if key in accords:
                self.db.add(PerfumeAccord(perfume_id=perfume.id, accord_id=accords[key].id, strength=strength,
                                          method="derived"))
        for name in norm["perfumers"]:
            pf = self.db.scalar(select(Perfumer).where(Perfumer.slug == slugify(name)))
            if pf is None:
                pf = Perfumer(name=name, slug=slugify(name), data_source_id=ds.id, is_synthetic=False)
                self.db.add(pf)
                self.db.flush()
            if not self.db.get(PerfumePerfumer, (perfume.id, pf.id)):
                self.db.add(PerfumePerfumer(perfume_id=perfume.id, perfumer_id=pf.id))
        self._ext("perfume", perfume.id, rec.external_id, rec.url)
        for fld, present in [("name", True), ("brand", True), ("concentration", norm["concentration"]),
                             ("release_year", norm["year"]), ("perfumers", norm["perfumers"]),
                             ("notes.top", norm["pyramid"]["top"]), ("notes.heart", norm["pyramid"]["heart"]),
                             ("notes.base", norm["pyramid"]["base"]),
                             ("notes.unordered", norm["pyramid"]["unordered"]), ("family", norm["family"]),
                             ("description", norm["description"])]:
            if present:
                self._cite(ds, "perfume", perfume.id, fld, rec.url)
        self.db.flush()
        return perfume

    def verify(self, perfume: Perfume, norm: dict, row: ManifestRow, fields: list[str]) -> None:
        """Record that a person confirmed these facts on the house's page (citation + who + when)."""
        hp = self.house_pages_source()
        when = datetime.combine(date.fromisoformat(row.verified_on.strip()), datetime.min.time(), tzinfo=UTC)
        present = {"name": True, "brand": True, "concentration": norm["concentration"], "release_year": norm["year"],
                   "perfumers": norm["perfumers"], **{f"notes.{p}": norm["pyramid"][p] for p in ALL_POSITIONS}}
        for fld in fields:
            if not present.get(fld):
                continue
            entity_type, entity_id, f = ("brand", perfume.brand_id, "name") if fld == "brand" else (
                "perfume", perfume.id, fld)
            fs = self.db.scalar(select(FactSource).where(
                FactSource.entity_type == entity_type, FactSource.entity_id == entity_id, FactSource.field == f,
                FactSource.data_source_id == hp.id))
            if fs is None:
                fs = FactSource(entity_type=entity_type, entity_id=entity_id, field=f, data_source_id=hp.id)
                self.db.add(fs)
            fs.source_url, fs.retrieved_at, fs.verified_at = row.brand_page_url.strip(), when, when
            fs.verified_by, fs.note = row.verified_by.strip(), (row.verification_note or None)
        perfume.last_verified_at = when
        self.db.flush()

    # ── one run ─────────────────────────────────────────────────────────────────────────────────────────────────
    def run(self, rows: list[ManifestRow], batch: str, mode: str,
            require_check: bool = True) -> tuple[ImportRun, list[Outcome]]:
        """``require_check=False`` publishes approved rows not yet checked against the house page (owner decision
        2026-11-30: check deferred). They stay unverified on the site; checked rows still get verified citations."""
        ds = self.ensure_reference()
        run = ImportRun(provider=self.src.key, dataset_version=self.src.commit, dataset_checksum=self.src.checksum,
                        manifest_batch=batch, code_version=self.code_version, mode=mode, status="running", counts={})
        self.db.add(run)
        self.db.flush()
        wanted = {"proposed", "approved"} if mode == "dry_run" else {"approved"}
        outcomes: list[Outcome] = []
        for row in rows:
            if row.batch != batch or row.status not in wanted:
                continue
            rec = self.cat.perfumes.get(row.scento_id)
            if rec is None:
                outcomes.append(Outcome(row.manifest_id, row.perfume, row.brand, row.segment, "missing",
                                        ["not in pinned dataset"]))
                continue
            sr = self.stage(run, rec)
            norm, problems = self.normalise(rec, row)
            status, matched_id, conf, cand = self.match(rec, norm)
            if status == "ambiguous":
                problems.append(("ambiguous_match", cand or {}))
            sr.normalised, sr.confidence, sr.matched_entity_id = norm, conf, matched_id
            for reason, details in problems:
                if not self.db.scalar(select(ReviewItem).where(ReviewItem.staging_record_id == sr.id,
                                                               ReviewItem.reason == reason)):
                    self.db.add(ReviewItem(staging_record_id=sr.id, reason=reason, details=details))
            self.db.flush()
            open_items = self.db.scalars(select(ReviewItem.reason).where(
                ReviewItem.staging_record_id == sr.id, ReviewItem.status == "open")).all()
            if open_items:
                sr.match_status = "review"
                outcomes.append(Outcome(row.manifest_id, norm["name"], norm["house"] or "?", norm["segment"] or "?",
                                        "review", list(open_items), norm["family"]))
                continue
            fields, why_not = verification(row)
            if mode == "publish" and why_not and require_check:
                sr.match_status = status
                outcomes.append(Outcome(row.manifest_id, norm["name"], norm["house"], norm["segment"], "unverified",
                                        family=norm["family"], unverified=why_not))
                continue
            if mode == "publish":
                perfume = self.publish(ds, rec, norm, matched_id)
                if not why_not:
                    self.verify(perfume, norm, row, fields)
                sr.match_status, sr.matched_entity_id = "published", perfume.id
                outcomes.append(Outcome(row.manifest_id, norm["name"], norm["house"], norm["segment"], "published",
                                        family=norm["family"], unverified=why_not))
            else:
                sr.match_status = status
                outcomes.append(Outcome(row.manifest_id, norm["name"], norm["house"], norm["segment"], status,
                                        family=norm["family"], unverified=why_not))
        counts: dict[str, int] = {}
        for o in outcomes:
            counts[o.status] = counts.get(o.status, 0) + 1
        if mode == "publish" and not require_check:
            counts["published_unchecked"] = sum(1 for o in outcomes if o.status == "published" and o.unverified)
        run.counts, run.status, run.finished_at = counts, "succeeded", _now()
        self.db.flush()
        return run, outcomes
