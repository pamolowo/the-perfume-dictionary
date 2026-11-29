"""Provider adapters. Each yields raw records exactly as the provider publishes them; normalisation happens later."""
import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class RawRecord:
    provider: str
    external_id: str
    payload: dict
    url: str | None = None


@dataclass
class Catalogue:
    """Everything an adapter publishes, keyed by the provider's own ids."""
    perfumes: dict[str, RawRecord] = field(default_factory=dict)
    houses: dict[str, dict] = field(default_factory=dict)
    materials: dict[str, dict] = field(default_factory=dict)   # material id → row
    material_by_name: dict[str, str] = field(default_factory=dict)  # lower-cased name or alias → material id


class Adapter(Protocol):
    provider: str

    def load(self) -> Catalogue: ...


def _read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class ScentoDataset:
    """The CC BY 4.0 Scento dataset, from a verified pinned directory (see sources.materialise)."""

    provider = "scento"

    def __init__(self, directory: Path):
        self.directory = directory

    def load(self) -> Catalogue:
        cat = Catalogue()
        for row in _read(self.directory / "houses.csv"):
            cat.houses[row["id"]] = row
        for row in _read(self.directory / "materials.csv"):
            cat.materials[row["id"]] = row
            for name in [row["name"], *row["aliases"].split(";")]:
                if name.strip():
                    cat.material_by_name.setdefault(name.strip().lower(), row["id"])
        for row in _read(self.directory / "perfumes.csv"):
            cat.perfumes[row["id"]] = RawRecord("scento", row["id"], row, row.get("url") or None)
        return cat


class ManualCsv:
    """Hand-researched records (e.g. houses no open dataset covers). Same columns as the Scento perfumes file plus a
    mandatory ``source_url`` — the brand's own page the facts were read from."""

    provider = "manual"

    def __init__(self, path: Path, houses: dict[str, dict] | None = None):
        self.path = path
        self.houses = houses or {}

    def load(self) -> Catalogue:
        cat = Catalogue(houses=dict(self.houses))
        if not self.path.exists():
            return cat
        for row in _read(self.path):
            if not row.get("source_url", "").startswith("https://"):
                raise ValueError(f"manual record {row.get('id')!r} has no https source_url")
            cat.perfumes[row["id"]] = RawRecord("manual", row["id"], row, row["source_url"])
        return cat
