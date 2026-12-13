"""The extreme weather feed (envdash/events.py), its per-feature fetch (envdash/perfeature.py) and content key.

The AR6 region file and the Figure SPM.3 panels are real fixtures (open, re-hostable). GDACS's news carries
third-party headlines and WWA states no licence, so neither may be a committed fixture: the tests that read them run
against the local snapshots (marker snapshot), as the weekly routine does.
"""

from __future__ import annotations

import json

import pytest

from envdash import canonical, contentkey, events, perfeature
from envdash.models import Artifact, PerFeature
from envdash.paths import Paths
from envdash.registry import load_registry
from envdash.transforms.impacts import ipcc_ar6_spm3 as spm3

from support import fixture


def _regions() -> dict[str, events.Region]:
    path, _ = fixture("iturbide-2020-ar6-regions", "coordinates")
    return events.read_regions(path.read_bytes())


def test_the_region_file_has_every_land_region_figure_spm3_assesses():
    regions = _regions()
    land = {c for c, r in regions.items() if r.land}
    path, _ = fixture("ipcc-ar6-wg1-spm3", "panel-b-heavy-precipitation")
    assessed = set(spm3.read_badc(path.read_bytes(), "SPM3_panel_b.csv").rows)
    # The two uninhabited Antarctic regions are not assessed; the Pacific small islands have no outline.
    assert assessed - land == set(events.NO_OUTLINE)
    assert land - assessed == {"EAN", "WAN"}


def test_parts_beyond_180_degrees_join_their_region():
    regions = _regions()
    assert len(regions["RAR"].rings) == 2 and regions["RAR"].land
    assert len(regions["NPO"].rings) == 2 and not regions["NPO"].land


@pytest.mark.parametrize(
    ("lon", "lat", "code"),
    [
        (78.6099, 11.3324, "SAS"),  # GDACS's point for the Tamil Nadu flood alert, August 2026
        (34.7383, -20.1562, "ESAF"),  # GDACS's point for the Mozambique flood alert, December 2025
        (14.388, 47.451, "WCE"),  # GDACS's point for the Europe-2026 drought
        (-60.785, -34.19, "SES"),  # GDACS's point for the Argentina-Uruguay drought
    ],
)
def test_a_point_lies_in_one_land_region(lon, lat, code):
    reg = events.region_of(_regions(), lon, lat)
    assert reg is not None and reg.code == code


def test_a_point_at_sea_has_no_land_region():
    # GDACS's last point for Tropical Cyclone GEZANI-26, south of Madagascar.
    assert events.region_of(_regions(), 41.6, -35.63) is None


def test_titles_are_tidied_but_never_reworded():
    assert events._clean("Drought in Aruba, Brazil, Colombia, , French Guiana, Venezuela, ") == (
        "Drought in Aruba, Brazil, Colombia, French Guiana, Venezuela"
    )
    assert events._clean("Drought in Bosnia  and  Herzegovina") == "Drought in Bosnia and Herzegovina"


def test_a_decision_takes_exactly_one_kind():
    with pytest.raises(events.EventsError):
        events.PostDecision(post=1).kind()
    with pytest.raises(events.EventsError):
        events.PostDecision(post=1, skip="x", study=events.StudyPlace(hazard="heat", countries=[], place="Here")).kind()
    with pytest.raises(events.EventsError):
        events.PostDecision(post=1, gdacs=["TC-1"]).kind()  # a match needs its reason
    assert events.PostDecision(post=1, gdacs=["TC-1"], why="same storm").kind() == "gdacs"


def test_a_per_feature_artifact_must_read_earlier_artifacts():
    spec = PerFeature(from_artifacts=["list"], url="https://example.org/n?id={eventid}")
    with pytest.raises(ValueError):
        Artifact(id="n", url="https://example.org/n", format="json", description="x", per_feature=spec)
    with pytest.raises(ValueError):
        Artifact(id="n", url=None, format="csv", description="x", per_feature=spec)
    with pytest.raises(ValueError):
        Artifact(
            id="n", url="https://example.org/n.zip", format="zip", description="x", content_key="per-feature-records"
        )


# --- against the local snapshots ---------------------------------------------------------------------------------


def _current(source: str, artifact: str) -> bytes:
    from envdash import snapshots

    paths = Paths.default()
    sha = snapshots.read_current(paths)[snapshots.key(source, artifact)]
    return snapshots.cache_path(paths, sha).read_bytes()


@pytest.mark.snapshot
def test_the_news_document_keeps_every_body_verbatim():
    responses = perfeature.read_document(_current("gdacs", "emm-news"))
    assert responses and all(r["status"] in (200, 404) for r in responses)
    assert all(r["body"] == "" for r in responses if r["status"] == 404)
    # One request for each event in the four lists, and no other.
    lists = [_current("gdacs", a) for a in events.LISTS.values()]
    src = load_registry(Paths.default()).sources["gdacs"]
    spec = next(a for a in src.artifacts if a.id == "emm-news").per_feature
    assert [u for _, u in perfeature.requests(spec, lists)] == [r["url"] for r in responses]


@pytest.mark.snapshot
def test_the_news_fingerprint_ignores_the_order_of_items():
    data = _current("gdacs", "emm-news")
    doc = json.loads(data)
    r = next(r for r in doc["responses"] if r["status"] == 200 and len(json.loads(r["body"])) > 1)
    items = json.loads(r["body"])
    r["body"] = json.dumps(list(reversed(items)))
    r["sha256"] = canonical.sha256_bytes(r["body"].encode("utf-8"))
    swapped = canonical.dump_bytes(doc)
    assert canonical.sha256_bytes(swapped) != canonical.sha256_bytes(data)
    assert contentkey.per_feature_records_sha256(swapped) == contentkey.per_feature_records_sha256(data)
    r["body"] = json.dumps(items[1:])
    assert contentkey.per_feature_records_sha256(canonical.dump_bytes(doc)) != contentkey.per_feature_records_sha256(
        data
    )


@pytest.mark.snapshot
def test_the_feed_builds_and_keeps_display_only_text_private():
    paths = Paths.default()
    built = events.build(paths, load_registry(paths))
    feed = built.feed
    assert feed.private_sha256 == canonical.sha256_bytes(built.private_bytes)
    public = built.feed_bytes.decode("utf-8")
    for s in built.private.studies:
        assert s.title not in public, f"WWA's title for post {s.post} is in the public feed"
        assert str(s.url) not in public
    for st in built.private.statements:
        assert st.quote[:60] not in public
    ids = [e.id for e in feed.events]
    assert len(ids) == len(set(ids))
    for e in feed.events:
        assert (e.kind == "study") == (e.point is None) == (e.alert is None)
        assert len(e.news) <= min(events.NEWS_SHOWN, e.news_total)
        assert e.regional is None or e.hazard in events.PANEL_OF_HAZARD
    # Every hazard shown has its IPCC statement.
    assert {e.hazard for e in feed.events} <= {s.hazard for s in built.private.statements}
