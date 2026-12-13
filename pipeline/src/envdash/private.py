"""Exports we may show but not redistribute (no-derivatives, display-only) live in data-private/, which is not in git.

`envdash private push` copies them to the private R2 bucket after a build; `envdash private pull` fetches the ones
the catalogue lists before a web build anywhere else (CI, a fresh checkout). Every pulled file must hash to the
export_sha256 the public catalogue records, so the site can only ever show the bytes the pipeline published.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from envdash import canonical, events
from envdash.archive import PRIVATE_BUCKET
from envdash.models import Catalog, EventFeed
from envdash.paths import Paths

PREFIX = "exports/v1/indicators"
EVENTS_KEY = "exports/v1/events/studies.json"


class PrivateExportError(RuntimeError):
    pass


@dataclass(frozen=True)
class PrivateFile:
    name: str
    """What the file is, in messages: an indicator id, or events/studies.json."""
    local: Path
    key: str
    sha256: str
    """The sha256 the public files record for it (catalogue export_sha256, or the feed's private_sha256)."""


def _key(indicator_id: str) -> str:
    return f"{PREFIX}/{indicator_id}.json"


def private_entries(paths: Paths) -> list:
    catalog_path = paths.data / "v1" / "catalog.json"
    if not catalog_path.exists():
        raise PrivateExportError("data/v1/catalog.json is missing; run envdash build first")
    catalog = Catalog.model_validate_json(catalog_path.read_bytes())
    return [e for e in catalog.indicators if not e.downloadable]


def private_files(paths: Paths) -> list[PrivateFile]:
    """Every private file the public files point to: the catalogue's private exports, then the events feed's
    display-only part when the feed exists."""
    out = [
        PrivateFile(e.id, paths.private_indicators / f"{e.id}.json", _key(e.id), e.export_sha256)
        for e in private_entries(paths)
    ]
    feed = events.feed_path(paths)
    if feed.exists():
        sha = EventFeed.model_validate_json(feed.read_bytes()).private_sha256
        out.append(PrivateFile("events/studies.json", events.private_path(paths), EVENTS_KEY, sha))
    return out


def push(paths: Paths, client) -> list[str]:  # pragma: no cover - needs R2
    """Upload every private file; each must exist locally and match the hash the public files record."""
    pushed: list[str] = []
    for f in private_files(paths):
        if not f.local.exists():
            raise PrivateExportError(f"{f.name}: listed in the public files but {paths.rel(f.local)} is missing")
        data = f.local.read_bytes()
        if canonical.sha256_bytes(data) != f.sha256:
            raise PrivateExportError(f"{f.name}: {paths.rel(f.local)} does not match the public files' sha256")
        client.put_object(
            Bucket=PRIVATE_BUCKET,
            Key=f.key,
            Body=data,
            ContentType="application/json",
            Metadata={"sha256": f.sha256},
        )
        pushed.append(f.name)
    return pushed


def pull(paths: Paths, client) -> list[str]:  # pragma: no cover - needs R2
    """Download every private file and check it against the hash the public files record."""
    pulled: list[str] = []
    for f in private_files(paths):
        if f.local.exists() and canonical.sha256_file(f.local) == f.sha256:
            pulled.append(f.name)
            continue
        try:
            body = client.get_object(Bucket=PRIVATE_BUCKET, Key=f.key)["Body"].read()
        except client.exceptions.NoSuchKey:
            raise PrivateExportError(f"{f.name}: not in {PRIVATE_BUCKET}/{f.key} (run envdash private push)") from None
        if canonical.sha256_bytes(body) != f.sha256:
            raise PrivateExportError(f"{f.name}: the archived file does not match the sha256 the public files record")
        f.local.parent.mkdir(parents=True, exist_ok=True)
        f.local.write_bytes(body)
        pulled.append(f.name)
    return pulled
