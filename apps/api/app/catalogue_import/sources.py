"""Pinned external datasets: every import reads an exact commit and verifies each file's SHA-256."""
import hashlib
import json
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = REPO_ROOT / "data" / "catalogue"
LOCK_FILE = DATA_DIR / "sources.lock.json"
CACHE_DIR = Path(os.environ.get("TPD_CACHE_DIR", Path.home() / ".cache" / "perfume-dictionary"))


class ChecksumMismatch(RuntimeError):
    pass


@dataclass(frozen=True)
class PinnedSource:
    key: str
    name: str
    repository: str
    commit: str
    snapshot: str
    licence: str
    licence_url: str
    terms_url: str
    attribution: str
    terms_checked_at: str
    files: dict[str, str]

    @property
    def checksum(self) -> str:
        """One fingerprint for the whole pinned dataset (recorded on every import run)."""
        return hashlib.sha256("".join(f"{k}:{v};" for k, v in sorted(self.files.items())).encode()).hexdigest()

    def raw_url(self, filename: str) -> str:
        owner_repo = self.repository.removeprefix("https://github.com/")
        return f"https://raw.githubusercontent.com/{owner_repo}/{self.commit}/{filename}"


def load_lock(key: str, lock_file: Path = LOCK_FILE) -> PinnedSource:
    data = json.loads(lock_file.read_text())[key]
    return PinnedSource(key=key, **data)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def materialise(src: PinnedSource, local_dir: Path | None = None) -> Path:
    """Return a directory holding the pinned files, verified. Uses ``local_dir`` (e.g. a clone) when given, else
    downloads each file at the pinned commit into the cache. Any checksum mismatch is fatal."""
    target = local_dir or CACHE_DIR / src.key / src.commit
    target.mkdir(parents=True, exist_ok=True)
    for filename, expected in src.files.items():
        path = target / filename
        if not path.exists():
            if local_dir is not None:
                raise FileNotFoundError(path)
            with urllib.request.urlopen(src.raw_url(filename), timeout=60) as r:  # noqa: S310 (pinned https URL)
                path.write_bytes(r.read())
        actual = _sha256(path)
        if actual != expected:
            raise ChecksumMismatch(f"{src.key}/{filename}: expected {expected}, got {actual}")
    return target
