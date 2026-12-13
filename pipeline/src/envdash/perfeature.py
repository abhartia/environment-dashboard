"""Artifacts fetched once per feature of other artifacts (models.PerFeature).

Some producers serve a list of records and one more file per record: GDACS lists its events in one response and
serves the news it matched to each event at its own URL. Such an artifact's snapshot is one JSON document written
here, canonical so the same answers always give the same sha256:

    {"template": "<url template>",
     "responses": [{"key": {...}, "url": "...", "status": 200, "content_type": "...", "sha256": "<of the body>",
                    "body": "<the body, verbatim>"}, ...]}

`key` holds the feature properties the template names. Responses are sorted by URL. Each body is kept whole and
its own sha256 recorded, so the bytes the producer served for any one record can be checked on their own. A 404 is
the producer's answer that the record has nothing at its URL (GDACS: no news matched to the event); it is recorded
with its status and an empty body, because the error body GDACS sends carries a new trace id on every request and
would make an unchanged answer look new. Any other failure fails the artifact (and so its source's fetch): a
half-fetched set is never recorded.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable
from typing import Any

from envdash import canonical
from envdash.models import PerFeature

FIELD = re.compile(r"\{([a-z_]+)\}")


class PerFeatureError(ValueError):
    pass


def features(collection: bytes) -> list[dict[str, Any]]:
    doc = json.loads(collection)
    if not isinstance(doc, dict) or doc.get("type") != "FeatureCollection" or not isinstance(doc.get("features"), list):
        raise PerFeatureError("the list artifact is not a GeoJSON FeatureCollection")
    return [f.get("properties") or {} for f in doc["features"]]


def requests(spec: PerFeature, collections: list[bytes]) -> list[tuple[dict[str, str], str]]:
    """(key, url) for every distinct URL the template builds from the features, sorted by URL."""
    names = FIELD.findall(spec.url)
    if not names:
        raise PerFeatureError(f"url template {spec.url!r} names no feature property")
    out: dict[str, dict[str, str]] = {}
    for coll in collections:
        for props in features(coll):
            missing = [n for n in names if props.get(n) in (None, "")]
            if missing:
                raise PerFeatureError(f"a feature has no {', '.join(missing)} for {spec.url!r}")
            key = {n: str(props[n]) for n in names}
            out[FIELD.sub(lambda m, k=key: k[m.group(1)], spec.url)] = key
    return [(out[u], u) for u in sorted(out)]


def build_document(
    spec: PerFeature,
    collections: list[bytes],
    get: Callable[[str], tuple[int, bytes, str | None]],
    *,
    sleep: Callable[[float], None] = time.sleep,
) -> bytes:
    """Fetch every URL (get returns status, body, content type) and write the snapshot document."""
    responses = []
    for i, (key, url) in enumerate(requests(spec, collections)):
        if i:
            sleep(spec.pause_seconds)
        status, body, ctype = get(url)
        if status == 404:
            body, ctype = b"", None
        elif status != 200:
            raise PerFeatureError(f"HTTP {status} from {url}")
        try:
            text = body.decode("utf-8")
        except UnicodeDecodeError:
            raise PerFeatureError(f"{url} did not answer in UTF-8") from None
        responses.append(
            {
                "key": key,
                "url": url,
                "status": status,
                "content_type": ctype,
                "sha256": canonical.sha256_bytes(body),
                "body": text,
            }
        )
    return canonical.dump_bytes({"template": spec.url, "responses": responses})


def read_document(data: bytes) -> list[dict[str, Any]]:
    """The responses of a snapshot, each body checked against its recorded sha256."""
    doc = json.loads(data)
    out = []
    for r in doc["responses"]:
        if canonical.sha256_bytes(r["body"].encode("utf-8")) != r["sha256"]:
            raise PerFeatureError(f"the body recorded for {r['url']} does not hash to its sha256")
        out.append(r)
    return out
