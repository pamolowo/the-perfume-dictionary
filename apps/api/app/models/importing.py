"""Catalogue import: provider identity, per-fact citations, staging and human review.

Providers are read by an offline command (``python -m app.catalogue_import``); the API never calls them. Nothing in
staging is visible on the site until it is published into the catalogue tables."""
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base, Timestamps, UUIDPk

ENTITY_TYPES = "('brand','perfume','perfumer','note','accord')"


class ExternalId(UUIDPk, Timestamps, Base):
    """A provider's identifier for one of our records. Never reused for a different record."""

    __tablename__ = "external_ids"
    entity_type: Mapped[str] = mapped_column(String(20))
    entity_id: Mapped[uuid.UUID] = mapped_column(index=True)
    provider: Mapped[str] = mapped_column(String(50))  # e.g. scento, wikidata
    external_id: Mapped[str] = mapped_column(String(200))
    url: Mapped[str | None] = mapped_column(String(500))
    __table_args__ = (
        UniqueConstraint("provider", "entity_type", "external_id", name="uq_external_ids_provider_entity_external"),
        CheckConstraint(f"entity_type IN {ENTITY_TYPES}", name="entity_type_known"),
    )


class FactSource(UUIDPk, Timestamps, Base):
    """One citation for one fact: which source says that this record's ``field`` has its current value."""

    __tablename__ = "fact_sources"
    entity_type: Mapped[str] = mapped_column(String(20))
    entity_id: Mapped[uuid.UUID] = mapped_column(index=True)
    field: Mapped[str] = mapped_column(String(50))  # name, brand, concentration, release_year, perfumers, notes.top …
    data_source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("data_sources.id", ondelete="RESTRICT"), index=True)
    source_url: Mapped[str | None] = mapped_column(String(500))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verified_by: Mapped[str | None] = mapped_column(String(100))
    note: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        UniqueConstraint("entity_type", "entity_id", "field", "data_source_id", name="uq_fact_sources_fact_source"),
        CheckConstraint(f"entity_type IN {ENTITY_TYPES}", name="entity_type_known"),
    )


class BrandAlias(UUIDPk, Timestamps, Base):
    __tablename__ = "brand_aliases"
    brand_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("brands.id", ondelete="CASCADE"), index=True)
    alias: Mapped[str] = mapped_column(String(200))
    alias_slug: Mapped[str] = mapped_column(String(200), unique=True)


class PerfumeRelation(Base):
    """Factual relations only. 'inspired by', 'dupe of' or 'alternative to' cannot be stored (ADR 0006)."""

    __tablename__ = "perfume_relations"
    perfume_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("perfumes.id", ondelete="CASCADE"), primary_key=True)
    related_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("perfumes.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    kind: Mapped[str] = mapped_column(String(20), primary_key=True)
    __table_args__ = (
        CheckConstraint("kind IN ('flanker_of','concentration_of','reformulation_of')", name="kind_factual"),
        CheckConstraint("perfume_id <> related_id", name="not_self"),
    )


class ImportRun(UUIDPk, Base):
    __tablename__ = "import_runs"
    provider: Mapped[str] = mapped_column(String(50))
    dataset_version: Mapped[str] = mapped_column(String(100))  # e.g. git commit of the dataset
    dataset_checksum: Mapped[str] = mapped_column(String(100))
    manifest_batch: Mapped[str | None] = mapped_column(String(20))
    code_version: Mapped[str] = mapped_column(String(100))
    mode: Mapped[str] = mapped_column(String(10))  # dry_run | publish
    status: Mapped[str] = mapped_column(String(12), default="running")
    counts: Mapped[dict] = mapped_column(JSONB, default=dict)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        CheckConstraint("mode IN ('dry_run','publish')", name="mode_known"),
        CheckConstraint("status IN ('running','succeeded','failed')", name="status_known"),
    )


class StagingRecord(UUIDPk, Timestamps, Base):
    """A provider record exactly as received, plus our normalised reading of it and the match decision."""

    __tablename__ = "staging_records"
    import_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("import_runs.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(50))
    external_id: Mapped[str] = mapped_column(String(200))
    entity_type: Mapped[str] = mapped_column(String(20))
    payload: Mapped[dict] = mapped_column(JSONB)
    payload_hash: Mapped[str] = mapped_column(String(64))
    normalised: Mapped[dict | None] = mapped_column(JSONB)
    match_status: Mapped[str] = mapped_column(String(12), default="pending")
    matched_entity_id: Mapped[uuid.UUID | None] = mapped_column()
    confidence: Mapped[float | None] = mapped_column(Float)
    __table_args__ = (
        UniqueConstraint("provider", "external_id", "payload_hash", name="uq_staging_records_provider_external_hash"),
        CheckConstraint(
            "match_status IN ('pending','new','matched','ambiguous','review','published','rejected')",
            name="match_status_known",
        ),
    )


class ReviewItem(UUIDPk, Timestamps, Base):
    """Why a staged record needs a person: never resolved automatically."""

    __tablename__ = "review_items"
    staging_record_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("staging_records.id", ondelete="CASCADE"), index=True
    )
    reason: Mapped[str] = mapped_column(String(40))
    details: Mapped[dict] = mapped_column(JSONB, default=dict)
    status: Mapped[str] = mapped_column(String(10), default="open", server_default="open")
    decided_by: Mapped[str | None] = mapped_column(String(100))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    __table_args__ = (
        UniqueConstraint("staging_record_id", "reason", name="uq_review_items_record_reason"),
        CheckConstraint(
            "reason IN ('unknown_note','unmapped_concentration','ambiguous_match','missing_source',"
            "'conflicting_value','missing_pyramid','unknown_house')",
            name="reason_known",
        ),
        CheckConstraint("status IN ('open','approved','rejected')", name="status_known"),
    )


# ── catalogue sync (ADR 0010): sources that keep the dictionary current ────────────────────────────────────────
LEAD_KINDS = "('new_snapshot','new_perfume','launch_news','conflict')"


class CatalogueLead(UUIDPk, Timestamps, Base):
    """Something a source suggests a person should look at: a new dataset snapshot, a launch announcement, a new
    product on a house's page, or a value that disagrees with ours. Leads never change the catalogue by themselves."""

    __tablename__ = "catalogue_leads"
    source_key: Mapped[str] = mapped_column(String(60), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(500))
    url: Mapped[str | None] = mapped_column(String(1000))
    brand_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("brands.id", ondelete="SET NULL"), index=True)
    perfume_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("perfumes.id", ondelete="SET NULL"), index=True)
    detail: Mapped[dict] = mapped_column(JSONB, default=dict)
    fingerprint: Mapped[str] = mapped_column(String(200))  # the same lead from the same source is created once
    status: Mapped[str] = mapped_column(String(10), default="open", server_default="open")
    decided_by: Mapped[str | None] = mapped_column(String(100))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        UniqueConstraint("source_key", "fingerprint", name="uq_catalogue_leads_source_fingerprint"),
        CheckConstraint(f"kind IN {LEAD_KINDS}", name="kind_known"),
        CheckConstraint("status IN ('open','done','dismissed')", name="status_known"),
    )


class SourceState(Timestamps, Base):
    """What we last saw from a watched source, so each check fetches politely (ETag / Last-Modified) and reports only
    what is new. Stores links and identifiers, never page text."""

    __tablename__ = "source_states"
    source_key: Mapped[str] = mapped_column(String(60), primary_key=True)
    etag: Mapped[str | None] = mapped_column(String(200))
    last_modified: Mapped[str | None] = mapped_column(String(100))
    seen: Mapped[list] = mapped_column(JSONB, default=list)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_status: Mapped[str | None] = mapped_column(String(300))
