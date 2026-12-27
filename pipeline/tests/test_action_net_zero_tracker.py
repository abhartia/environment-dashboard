"""Net Zero Tracker, Net Zero Stocktake 2026 dataset (envdash/transforms/action/net_zero_tracker.py).

The Tracker's data are CC BY-NC 4.0 (the stricter of its two statements), so no fixture is committed (fixtures are cut
only from open-class sources whose raw files may be re-hosted); the tests that read the file use the full snapshot
from the local cache and are marked `snapshot`.
"""

from __future__ import annotations

import pytest

from envdash import snapshots
from envdash.paths import Paths
from envdash.transform import InputFile, run_checks, validate
from envdash.transforms.action import net_zero_tracker as nzt


def test_eu_is_published_as_eu27():
    assert nzt.entity("EUU") == "EU27"
    assert nzt.entity("USA") == "USA"


def test_a_file_other_than_the_deposit_is_refused():
    with pytest.raises(nzt.NetZeroTrackerFormatError, match="md5"):
        nzt.read_rows(b"Country,Entity_type\r\n")


def _current() -> InputFile:
    p = Paths.default()
    sha = snapshots.read_current(p)[nzt.XLSX.key]
    return InputFile(snapshots.cache_path(p, sha), snapshots.read_manifest(p, sha))


def _rows() -> list[dict[str, object]]:
    return nzt.read_rows(_current().path.read_bytes())


@pytest.mark.snapshot
def test_counts_are_the_trackers():
    _, t = nzt.transforms(Paths.default())
    assert t.spec.id == nzt.COUNTS
    result = t.run({nzt.XLSX.key: _current()})
    validate(t, result.observations)
    by = {o.dims["status"]: o.value for o in result.observations}
    # 2026 Stocktake data.xlsx, Entity_type Country: 198 rows, 137 with a target name in the Tracker's scope.
    assert by == {
        "any-net-zero-target": 137,
        "achieved-self-declared": 4,
        "in-law": 36,
        "in-policy-document": 64,
        "declaration-pledge": 14,
        "proposed-in-discussion": 19,
        "other-end-target": 56,
        "no-target": 5,
    }
    assert all(o.entity == "WLD" and o.period == "2026-11-02" for o in result.observations)
    (check,) = run_checks(t, {nzt.SOURCE: nzt.VINTAGE}, result.observations)
    assert check.status == "pass"


@pytest.mark.snapshot
def test_each_country_has_its_target_year_and_status():
    t, _ = nzt.transforms(Paths.default())
    result = t.run({nzt.XLSX.key: _current()})
    validate(t, result.observations)
    assert len(result.observations) == 198
    by = {o.entity: o for o in result.observations}
    assert by["EU27"].value == 2050 and by["EU27"].dims["status"] == "in-law"
    assert by["IND"].value == 2070 and by["IND"].dims["status"] == "in-policy-document"
    assert by["CHN"].value == 2060 and by["CHN"].dims["status"] == "in-policy-document"
    assert "Carbon neutral(ity)" in (by["CHN"].note or "")
    usa = by["USA"]
    assert usa.value is None and usa.dims["status"] == "no-target"
    afg = by["AFG"]
    assert afg.value is None and afg.dims["status"] == "other-end-target"
    assert "Reduction v. BAU" in (afg.missing_reason or "")
    # The file gives Ireland's last status update as 2050, its target year: the note leaves it out.
    assert by["IRL"].value == 2050 and "last updated" not in (by["IRL"].note or "")


@pytest.mark.snapshot
def test_a_status_update_after_the_deposit_stops_the_build():
    row = dict(next(r for r in _rows() if r["Country"] == "CHN"))
    row["Date_of_last_status_update"] = 2060
    with pytest.raises(nzt.NetZeroTrackerFormatError, match="after the deposit"):
        nzt.target(row)


@pytest.mark.snapshot
def test_an_unknown_status_or_target_label_stops_the_build():
    row = dict(next(r for r in _rows() if r["Country"] == "CHN"))
    row["Status_of_end_target"] = "Under review"
    with pytest.raises(nzt.NetZeroTrackerFormatError, match="Under review"):
        nzt.target(row)
    row = dict(next(r for r in _rows() if r["Country"] == "AFG"))
    row["End_target"] = "Sector target"
    with pytest.raises(nzt.NetZeroTrackerFormatError, match="Sector target"):
        nzt.target(row)
