"""The extreme weather feed: data/v1/events/feed.json (open) and data-private/v1/events/studies.json (display-only).

Inputs, all from current snapshots:
- gdacs/events-{fl,tc,dr,wf}: GDACS's orange and red alerts since 2025-12-01, one GeoJSON feature per event.
- gdacs/emm-news: the news the Europe Media Monitor matched to each of those events (envdash/perfeature.py).
- world-weather-attribution/posts and /categories: WWA's studies since 2025-12-01 (display-only).
- pipeline/events/wwa.yaml: a person's decision for every WWA post: which GDACS events it studies, or the place of
  an event GDACS has no alert for, or why it is not a study of one event. The build stops on a post without one.
- iturbide-2020-ar6-regions/coordinates and ipcc-ar6-wg1-spm3/panel-*: the AR6 reference regions and the IPCC's
  assessment of observed change in each (open). A flood's or drought's point is placed in the land region whose
  polygon contains it (straight edges in longitude and latitude, as the region file defines them).
- ipcc-ar6-wg1-spm/spm-pdf and pipeline/events/ipcc.yaml: one IPCC statement per hazard, quoted verbatim and checked
  against the text of its page (display-only).

Nothing is estimated or filled: an event with no news has none; a point outside every assessed land region has no
regional assessment; a hazard GDACS does not cover appears only where a WWA study covers it.
"""

from __future__ import annotations

import csv
import html
import io
import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter, ValidationError

from envdash import canonical, geo, perfeature, snapshots, textmatch
from envdash.build import PUBLIC_FILES_BASE, lock_sha
from envdash.models import (
    EventFeed,
    EventFeedPrivate,
    EventNews,
    FeedEvent,
    FeedStatement,
    FeedStudy,
    Hazard,
    Origin,
    ProcessingStep,
    RegionalAssessment,
    Snapshot,
    Source,
)
from envdash.paths import Paths
from envdash.registry import Registry, render
from envdash.transforms.impacts import ipcc_ar6_spm3 as spm3

SINCE = date(2025, 12, 1)
GDACS = "gdacs"
WWA = "world-weather-attribution"
REGIONS = "iturbide-2020-ar6-regions"
SPM = "ipcc-ar6-wg1-spm"
LISTS = {"FL": "events-fl", "TC": "events-tc", "DR": "events-dr", "WF": "events-wf"}
NEWS = "emm-news"
PAGE_SIZE = 100
"""The pagesize the list URLs ask for: a list that fills it may have been cut, so the build stops."""
NEWS_SHOWN = 6

HAZARD_OF_TYPE: dict[str, Hazard] = {"FL": "flood", "TC": "tropical-cyclone", "DR": "drought", "WF": "wildfire"}
HAZARD_LABEL: dict[str, str] = {
    "flood": "Flood",
    "heavy-rain": "Heavy rain",
    "storm": "Storms",
    "tropical-cyclone": "Tropical cyclone",
    "drought": "Drought",
    "wildfire": "Fire weather",
    "heat": "Heatwave",
    "marine-heat": "Marine heatwave",
}
# Which Figure SPM.3 panel speaks to an event's hazard, for an event that has a point.
PANEL_OF_HAZARD: dict[str, str] = {"flood": "heavy-rain", "heavy-rain": "heavy-rain", "drought": "drought"}
# The hazards a study filed under each WWA category may declare (the check that a decision fits the study).
CATEGORY_HAZARDS: dict[str, frozenset[str]] = {
    "Heatwave": frozenset({"heat", "marine-heat"}),
    "Drought": frozenset({"drought"}),
    "Wildfire": frozenset({"wildfire"}),
    "Extreme rainfall": frozenset({"flood", "heavy-rain", "storm", "tropical-cyclone"}),
    "Storms": frozenset({"storm", "tropical-cyclone"}),
}
GDACS_REF = re.compile(r"^(FL|TC|DR|WF)-(\d+)$")
FOOTNOTE = re.compile(r"\^(\d+)")


class EventsError(ValueError):
    pass


# --- the person's decisions ----------------------------------------------------------------------------------------


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class StudyPlace(_Strict):
    hazard: Hazard
    countries: list[str]
    place: str = Field(min_length=3)


class PostDecision(_Strict):
    post: int
    gdacs: list[str] | None = None
    why: str | None = None
    study: StudyPlace | None = None
    skip: str | None = None

    def kind(self) -> str:
        set_ = [k for k in ("gdacs", "study", "skip") if getattr(self, k) is not None]
        if len(set_) != 1:
            raise EventsError(f"post {self.post}: give exactly one of gdacs, study or skip (got {set_ or 'none'})")
        if set_ == ["gdacs"] and not (self.gdacs and self.why):
            raise EventsError(f"post {self.post}: a gdacs match needs at least one event and a why")
        if set_ != ["gdacs"] and self.why is not None:
            raise EventsError(f"post {self.post}: why goes only with a gdacs match")
        return set_[0]


class Decisions(_Strict):
    posts: list[PostDecision]


class Statement(_Strict):
    paragraph: str
    page: int = Field(ge=1)
    quote: str = Field(min_length=20)


class Statements(_Strict):
    statements: dict[Hazard, Statement]


def events_dir(paths: Paths) -> Path:
    return paths.repo / "pipeline" / "events"


def feed_path(paths: Paths) -> Path:
    return paths.data / "v1" / "events" / "feed.json"


def private_path(paths: Paths) -> Path:
    return paths.private / "v1" / "events" / "studies.json"


def _load(path: Path, model: type[BaseModel]) -> Any:
    try:
        return model.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except ValidationError as e:
        raise EventsError(f"{path.name}: {e}") from None


# --- inputs ---------------------------------------------------------------------------------------------------------


@dataclass
class Inputs:
    paths: Paths
    registry: Registry
    used: dict[str, Snapshot] = field(default_factory=dict)
    """Registry key -> the snapshot read, in the order first read."""

    def read(self, source: str, artifact: str) -> bytes:
        key = snapshots.key(source, artifact)
        sha = snapshots.read_current(self.paths).get(key)
        if sha is None:
            raise EventsError(f"no snapshot of {key}; run envdash fetch -s {source}")
        data = snapshots.cache_path(self.paths, sha).read_bytes()
        if canonical.sha256_bytes(data) != sha:
            raise EventsError(f"cached bytes of {key} do not hash to {sha}")
        snap = snapshots.read_manifest(self.paths, sha)
        if snap is None:
            raise EventsError(f"no manifest for {key} ({sha[:12]})")
        self.used.setdefault(key, snap)
        return data

    def sha(self, source: str, artifact: str) -> str:
        return self.used[snapshots.key(source, artifact)].sha256

    def source(self, sid: str) -> Source:
        if sid not in self.registry.sources:
            why = self.registry.source_errors.get(sid, "missing")
            raise EventsError(f"source {sid} is not in the registry ({why})")
        return self.registry.sources[sid]

    def origin(self, key: str) -> Origin:
        snap = self.used[key]
        source_id, artifact_id = key.split("/", 1)
        src = self.source(source_id)
        return Origin(
            source_id=source_id,
            artifact_id=artifact_id,
            producer=src.publisher,
            title=src.title,
            version_producer=src.citation.version,
            citation_full=render(
                src.citation.text, version=src.citation.version, date_accessed=snap.date_accessed, year=None
            ),
            url_main=src.landing_url,
            url_download=snap.url,
            date_published=None,
            date_accessed=snap.date_accessed,
            licence=src.licence,
            sha256=snap.sha256,
            bytes=snap.bytes,
            etag=snap.etag,
            last_modified=snap.last_modified,
            wayback_url=snap.wayback.url if snap.wayback and snap.wayback.status == "captured" else None,
            r2_url=f"{PUBLIC_FILES_BASE}{snap.r2_key}" if snap.r2_bucket == "envdash-public" and snap.r2_key else None,
            doi=src.citation.DOI,
            acquisition=snap.acquisition,
        )


# --- AR6 regions ----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Region:
    code: str
    name: str
    land: bool
    rings: tuple[tuple[tuple[float, float], ...], ...]

    def contains(self, lon: float, lat: float) -> bool:
        return any(_in_ring(r, lon, lat) for r in self.rings)


def _in_ring(ring: tuple[tuple[float, float], ...], x: float, y: float) -> bool:
    """Even-odd ray casting with straight edges in longitude and latitude."""
    inside = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


NO_OUTLINE = {"PAC": "Pacific Small Islands"}
"""Regions Figure SPM.3 assesses that are not reference regions with an outline (the Pacific small islands sit in
the ocean regions NPO, EPO and SPO): no event's point is placed in them."""
SURFACES = {"Land": True, "Land-Ocean": True, "Ocean": False}
"""The region file's Surface column -> whether the region holds land (CAR, the Caribbean, is Land-Ocean)."""


def read_regions(raw: bytes) -> dict[str, Region]:
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"))))
    if not rows or rows[0][:4] != ["Continent / Ocean", "Surface", "Reference region name", "Acronym"]:
        raise EventsError(f"AR6 region file header {rows[0][:4] if rows else None} is not the expected one")
    parts: dict[str, list[tuple[tuple[float, float], ...]]] = {}
    meta: dict[str, tuple[str, bool]] = {}
    for r in rows[1:]:
        if not any(r):
            continue
        surface, name, acronym = r[1], r[2], r[3]
        if surface not in SURFACES:
            raise EventsError(f"AR6 region {acronym}: surface {surface!r} is not one of {sorted(SURFACES)}")
        code = acronym.rstrip("*")
        ring = []
        for v in r[4:]:
            if not v:
                continue
            lon, lat = v.split("|")
            ring.append((float(lon), float(lat)))
        if len(ring) < 3:
            raise EventsError(f"AR6 region {acronym} has {len(ring)} vertices")
        parts.setdefault(code, []).append(tuple(ring))
        if acronym == code:
            meta[code] = (name, SURFACES[surface])
    missing = sorted(set(parts) - set(meta))
    if missing:
        raise EventsError(f"AR6 regions {missing} have only a part beyond 180° and no row of their own")
    return {c: Region(c, meta[c][0], meta[c][1], tuple(parts[c])) for c in parts}


def region_of(regions: dict[str, Region], lon: float, lat: float) -> Region | None:
    found = [r for r in regions.values() if r.land and r.contains(lon, lat)]
    if len(found) > 1:
        raise EventsError(f"the point {lon}, {lat} is in {len(found)} land regions {[r.code for r in found]}")
    return found[0] if found else None


# --- GDACS ----------------------------------------------------------------------------------------------------------


def _clean(s: str) -> str:
    """GDACS titles carry doubled spaces, an empty name in a country list (", ,") and a trailing ", "; whitespace
    is collapsed and the empty names and the tail go. No word is changed."""
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r",(\s*,)+", ",", s)
    return re.sub(r"[\s,]+$", "", s).strip()


def gdacs_features(inp: Inputs) -> list[tuple[str, dict[str, Any]]]:
    out = []
    for etype, art in LISTS.items():
        doc = json.loads(inp.read(GDACS, art))
        feats = doc.get("features")
        if doc.get("type") != "FeatureCollection" or not isinstance(feats, list):
            raise EventsError(f"gdacs/{art} is not a GeoJSON FeatureCollection")
        if len(feats) >= PAGE_SIZE:
            raise EventsError(f"gdacs/{art} has {len(feats)} events, a full page of {PAGE_SIZE}: the list may be cut")
        for f in feats:
            p = f.get("properties") or {}
            if p.get("eventtype") != etype:
                raise EventsError(f"gdacs/{art} holds an event of type {p.get('eventtype')!r}")
            out.append((art, f))
    return out


def news_by_event(inp: Inputs) -> tuple[dict[str, list[dict[str, Any]]], int]:
    """GDACS key "<type>-<id>" -> the news items, and how many items were left out for a link that is not a URL."""
    out: dict[str, list[dict[str, Any]]] = {}
    bad = 0
    for r in perfeature.read_document(inp.read(GDACS, NEWS)):
        key = f"{r['key']['eventtype']}-{r['key']['eventid']}"
        if r["status"] == 404:
            out[key] = []
            continue
        items = json.loads(r["body"])
        if not isinstance(items, list):
            raise EventsError(f"news for {key} is not a list")
        seen: dict[str, dict[str, Any]] = {}
        for it in items:
            link = it.get("link") or ""
            if not re.match(r"^https?://", link):
                bad += 1
                continue
            seen.setdefault(link, it)
        out[key] = list(seen.values())
    return out, bad


_URL = TypeAdapter(HttpUrl)


def news_items(items: list[dict[str, Any]]) -> list[EventNews]:
    ranked = sorted(items, key=lambda it: (it.get("pubdate") or "", it["link"]), reverse=True)
    out = []
    for it in ranked[:NEWS_SHOWN]:
        out.append(
            EventNews(
                published=str(it["pubdate"]),
                outlet=str(it.get("source") or ""),
                title=_clean(html.unescape(str(it.get("title") or ""))),
                url=_URL.validate_python(it["link"]),
            )
        )
    return out


# --- WWA ------------------------------------------------------------------------------------------------------------


def wwa_posts(inp: Inputs) -> dict[int, dict[str, Any]]:
    posts = json.loads(inp.read(WWA, "posts"))
    cats = {c["id"]: c["name"] for c in json.loads(inp.read(WWA, "categories"))}
    if len(posts) >= PAGE_SIZE:
        raise EventsError(f"{WWA}/posts has {len(posts)} posts, a full page: the list may be cut")
    out = {}
    for p in posts:
        title = html.unescape(re.sub(r"<[^>]+>", "", p["title"]["rendered"])).strip()
        out[p["id"]] = {
            "title": re.sub(r"\s+", " ", title),
            "url": p["link"],
            "published": date.fromisoformat(p["date"][:10]),
            "categories": [cats.get(c, f"category {c}") for c in p["categories"]],
        }
    return out


# --- build ----------------------------------------------------------------------------------------------------------


@dataclass
class Built:
    feed: EventFeed
    private: EventFeedPrivate
    feed_bytes: bytes
    private_bytes: bytes


def build(paths: Paths, registry: Registry) -> Built:
    inp = Inputs(paths, registry)
    entities = geo.table()

    def country(code: str) -> str:
        try:
            return geo.entity(code, entities=entities).iso3
        except geo.UnknownEntity as e:
            raise EventsError(str(e)) from None

    regions = read_regions(inp.read(REGIONS, "coordinates"))
    panels = {p.dim: spm3.read_badc(inp.read(spm3.SOURCE, p.input.artifact_id), p.file) for p in spm3.PANELS}
    for dim, data in panels.items():
        unknown = sorted(set(data.rows) - set(regions) - set(NO_OUTLINE))
        if unknown:
            raise EventsError(f"SPM.3 panel {dim} names regions {unknown} the AR6 region file does not have")

    decisions: Decisions = _load(events_dir(paths) / "wwa.yaml", Decisions)
    statements: Statements = _load(events_dir(paths) / "ipcc.yaml", Statements)
    posts = wwa_posts(inp)
    news, bad_links = news_by_event(inp)
    feats = gdacs_features(inp)

    # Decisions: one per post, for posts the snapshot has.
    by_post: dict[int, PostDecision] = {}
    for d in decisions.posts:
        if d.post in by_post:
            raise EventsError(f"wwa.yaml decides post {d.post} twice")
        d.kind()
        by_post[d.post] = d
    undecided = sorted(set(posts) - set(by_post))
    if undecided:
        raise EventsError(
            "World Weather Attribution posts with no decision in pipeline/events/wwa.yaml: "
            + "; ".join(f"{p} ({posts[p]['title']}, {posts[p]['url']})" for p in undecided)
        )
    stale = sorted(set(by_post) - set(posts))
    if stale:
        raise EventsError(f"wwa.yaml decides posts the snapshot does not have: {stale}")

    gdacs_keys = {f"{f['properties']['eventtype']}-{f['properties']['eventid']}" for _, f in feats}
    studies_of: dict[str, list[int]] = {}
    for d in by_post.values():
        for ref in d.gdacs or []:
            if not GDACS_REF.match(ref):
                raise EventsError(f"post {d.post}: {ref!r} is not <FL|TC|DR|WF>-<eventid>")
            if ref not in gdacs_keys:
                raise EventsError(f"post {d.post} names GDACS event {ref}, which is not in the current lists")
            studies_of.setdefault(ref, []).append(d.post)
        allowed = frozenset().union(*(CATEGORY_HAZARDS.get(c, frozenset()) for c in posts[d.post]["categories"]))
        if d.study is not None and d.study.hazard not in allowed:
            raise EventsError(
                f"post {d.post}: hazard {d.study.hazard} does not fit its categories {posts[d.post]['categories']}"
            )

    hazards_shown: set[str] = set()
    events: list[FeedEvent] = []
    news_sha = inp.sha(GDACS, NEWS)
    regional_shas = [inp.sha(REGIONS, "coordinates")] + [inp.sha(spm3.SOURCE, p.input.artifact_id) for p in spm3.PANELS]
    for art, f in feats:
        p = f["properties"]
        key = f"{p['eventtype']}-{p['eventid']}"
        if key not in news:
            raise EventsError(f"gdacs/{NEWS} has no answer for event {key}: fetch gdacs again")
        hazard = HAZARD_OF_TYPE[p["eventtype"]]
        geom = f.get("geometry") or {}
        if geom.get("type") != "Point" or len(geom.get("coordinates") or []) != 2:
            raise EventsError(f"GDACS event {key} has no point")
        lon, lat = (float(c) for c in geom["coordinates"])
        regional = None
        origins = [inp.sha(GDACS, art), news_sha]
        if hazard in PANEL_OF_HAZARD:
            reg = region_of(regions, lon, lat)
            dim = PANEL_OF_HAZARD[hazard]
            if reg is not None and reg.code in panels[dim].rows:
                change, confidence = panels[dim].rows[reg.code]
                regional = RegionalAssessment(
                    region=reg.code,
                    region_name=reg.name,
                    extreme=dim,
                    change=change,
                    confidence=confidence,  # type: ignore[arg-type]
                )
                origins += regional_shas
        countries = sorted({country(c["iso3"]) for c in p.get("affectedcountries") or [] if c.get("iso3")})
        study_ids = sorted(studies_of.get(key, []))
        if study_ids:
            origins.append(inp.sha(WWA, "posts"))
        hazards_shown.add(hazard)
        events.append(
            FeedEvent(
                id=f"gdacs-{key}",
                kind="gdacs",
                hazard=hazard,
                name=_clean(p.get("eventname") or "") or None,
                title=_clean(p["name"]),
                start=date.fromisoformat(p["fromdate"][:10]),
                end=date.fromisoformat(p["todate"][:10]),
                published=None,
                alert=p["alertlevel"],
                countries=countries,
                place=None,
                point=[lon, lat],
                report_url=_URL.validate_python(p["url"]["report"]),
                regional=regional,
                news=news_items(news[key]),
                news_total=len(news[key]),
                study_ids=study_ids,
                origins=sorted(set(origins)),
            )
        )
    for d in sorted(by_post.values(), key=lambda d: d.post):
        if d.study is None:
            continue
        hazards_shown.add(d.study.hazard)
        events.append(
            FeedEvent(
                id=f"wwa-{d.post}",
                kind="study",
                hazard=d.study.hazard,
                name=None,
                title=f"{HAZARD_LABEL[d.study.hazard]}, {d.study.place}",
                start=None,
                end=None,
                published=posts[d.post]["published"],
                alert=None,
                countries=sorted({country(c) for c in d.study.countries}),
                place=d.study.place,
                point=None,
                report_url=None,
                regional=None,
                news=[],
                news_total=0,
                study_ids=[d.post],
                origins=[inp.sha(WWA, "posts")],
            )
        )
    events.sort(key=lambda e: (e.end or e.published or SINCE, e.id), reverse=True)

    # The IPCC statements (display-only), checked against their pages.
    missing = sorted(hazards_shown - set(statements.statements))
    if missing:
        raise EventsError(f"pipeline/events/ipcc.yaml has no statement for {missing}")
    pages = textmatch.pdf_pages_text(inp.read(SPM, "spm-pdf"))
    quoted: list[FeedStatement] = []
    for hz, st in sorted(statements.statements.items()):
        plain = re.sub(r"\s+", " ", st.quote).strip()
        if not 1 <= st.page <= len(pages) or not textmatch.contains(pages[st.page - 1], FOOTNOTE.sub(r"\1", plain)):
            raise EventsError(f"ipcc.yaml {hz}: the quote is not on page {st.page} of the SPM snapshot: {plain[:80]!r}")
        quoted.append(FeedStatement(hazard=hz, paragraph=st.paragraph, page_pdf=st.page, quote=plain))

    shown_posts = sorted({p for e in events for p in e.study_ids})
    private = EventFeedPrivate(
        origins=[inp.origin(snapshots.key(s, a)) for s, a in ((WWA, "posts"), (WWA, "categories"), (SPM, "spm-pdf"))],
        studies=[
            FeedStudy(post=p, title=posts[p]["title"], url=posts[p]["url"], published=posts[p]["published"])
            for p in shown_posts
        ],
        statements=quoted,
    )
    private_bytes = canonical.dump_bytes(private)

    public_keys = [k for k in inp.used if k.split("/", 1)[0] not in (WWA, SPM)]
    module = Path(__file__)
    lock = lock_sha(paths)
    steps = [
        ProcessingStep(
            script=paths.rel(module),
            transform_sha256=canonical.sha256_file(module),
            lock_sha256=lock,
            inputs=sorted(inp.sha(GDACS, a) for a in [*LISTS.values(), NEWS]),
            description=(
                "Read GDACS's orange and red alerts for floods, tropical cyclones, droughts and forest fires since "
                f"{SINCE.isoformat()}, one event per feature, with GDACS's own title, dates, countries, point and "
                "alert level (whitespace and a trailing comma tidied in titles). For each event, the news the Europe "
                "Media Monitor matched to it: duplicate links counted once, the "
                f"{NEWS_SHOWN} most recent kept, newest first, and how many there are in all"
                + (f"; {bad_links} items whose link is not a web address were left out" if bad_links else "")
                + "."
            ),
        ),
        ProcessingStep(
            script=paths.rel(module),
            transform_sha256=canonical.sha256_file(module),
            lock_sha256=lock,
            inputs=sorted(regional_shas),
            description=(
                "For floods and droughts, found the IPCC AR6 land reference region whose outline (the region file's "
                "vertices joined by straight lines in longitude and latitude) contains GDACS's point, and took the "
                "IPCC's assessment for that region from the Figure SPM.3 data: heavy precipitation for a flood, "
                "agricultural and ecological drought for a drought. A point outside every assessed land region has "
                "none. The assessment is of the region as a whole since the 1950s, not of the event."
            ),
        ),
        ProcessingStep(
            script=paths.rel(events_dir(paths) / "wwa.yaml"),
            transform_sha256=canonical.sha256_file(events_dir(paths) / "wwa.yaml"),
            lock_sha256=lock,
            inputs=[inp.sha(WWA, "posts"), inp.sha(WWA, "categories")],
            description=(
                "Joined World Weather Attribution's studies to the events they study, as a person recorded after "
                "reading each study (pipeline/events/wwa.yaml gives the reason for every match). A study of an event "
                "GDACS has no alert for (heatwaves are never covered) is an item of its own, placed in the countries "
                "the study names and dated by its publication. The studies' titles are display-only and are not in "
                "this file."
            ),
        ),
    ]
    feed = EventFeed(
        description=(
            "Extreme weather since 1 December 2025: GDACS's orange and red alerts for floods, tropical cyclones, "
            "droughts and forest fires, with the news matched to each, and events studied by World Weather "
            "Attribution. For floods and droughts, the IPCC's assessment of observed change in the region the event "
            "is in."
        ),
        since=SINCE,
        licence_class="open",
        attribution=[
            render(
                inp.source(s).obligations.attribution_modified or inp.source(s).obligations.attribution,
                version=inp.source(s).citation.version,
                date_accessed=inp.used[k].date_accessed,
                year=None,
            )
            for s, k in {k.split("/", 1)[0]: k for k in public_keys}.items()
        ],
        origins=[inp.origin(k) for k in public_keys],
        processing=steps,
        private_sha256=canonical.sha256_bytes(private_bytes),
        events=events,
    )
    return Built(feed, private, canonical.dump_bytes(feed), private_bytes)


@dataclass
class Outcome:
    state: str  # built | unchanged | failed | skipped
    reason: str | None = None
    events: int = 0


def write(paths: Paths, registry: Registry) -> Outcome:
    """Build and write both files; on failure the previous files stay."""
    if GDACS not in registry.sources and GDACS not in registry.source_errors:
        return Outcome("skipped", f"{GDACS} is not in this registry")
    try:
        b = build(paths, registry)
    except (EventsError, spm3.Spm3FormatError, perfeature.PerFeatureError, ValidationError) as e:
        return Outcome("failed", str(e))
    except Exception as e:  # isolation: a bug here never stops the indicators' export
        return Outcome("failed", f"{type(e).__name__}: {e}")
    fp, pp = feed_path(paths), private_path(paths)
    fp.parent.mkdir(parents=True, exist_ok=True)
    pp.parent.mkdir(parents=True, exist_ok=True)
    changed = canonical.write_if_changed(pp, b.private_bytes)
    changed |= canonical.write_if_changed(fp, b.feed_bytes)
    return Outcome("built" if changed else "unchanged", events=len(b.feed.events))
