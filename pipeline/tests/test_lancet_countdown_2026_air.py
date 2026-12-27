"""Lancet Countdown 2026, indicator 3.2.1 (envdash/transforms/impacts/lancet_countdown_2026_air.py).

CC BY-NC-SA 4.0 (class noncommercial), so no fixture is committed (AGENTS.md rule 9): the value tests read the real
workbook from the snapshot cache (marked `snapshot`), and the refusal tests change one cell of it in memory.
"""

from __future__ import annotations

import io

import openpyxl
import pytest

from envdash import geo, snapshots
from envdash.paths import Paths
from envdash.registry import load_registry
from envdash.transforms.impacts import lancet_countdown as lc25
from envdash.transforms.impacts import lancet_countdown_2026_air as air

pytestmark = pytest.mark.filterwarnings("ignore:DrawingML support is incomplete:UserWarning")

WORLD = "air-pollution.lancet-2026.fossil-deaths"
SECTORS = "air-pollution.lancet-2026.deaths-by-sector-fuel"
RATE = "air-pollution.lancet-2026.fossil-death-rate"


@pytest.fixture(scope="module")
def raw() -> bytes:
    p = Paths.default()
    return snapshots.cache_path(p, snapshots.read_current(p)[f"{air.SOURCE}/{air.AIR.artifact_id}"]).read_bytes()


def _with_cells(raw: bytes, sheet: str, starts: tuple, changes: dict[int, object]) -> bytes:
    """The real workbook with cells of one row of `sheet` changed: the row whose first cells are `starts`."""
    wb = openpyxl.load_workbook(io.BytesIO(raw))
    rows = [r for r in wb[sheet].iter_rows() if tuple(c.value for c in r[: len(starts)]) == starts]
    assert len(rows) == 1, f"{len(rows)} rows of {sheet!r} start with {starts!r}"
    for col, new in changes.items():
        rows[0][col].value = new
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def test_transforms_declare_their_registered_input_and_check():
    paths = Paths.default()
    ts = {t.spec.id: t for t in air.transforms(paths)}
    assert set(ts) == {WORLD, SECTORS, RATE}
    src = load_registry(paths).sources[air.SOURCE]
    url = {a.id: str(a.url) for a in src.artifacts}
    assert all(t.inputs == (air.AIR,) for t in ts.values()) and url[air.AIR.artifact_id] == air.AIR_URL
    (check,) = ts[WORLD].checks
    assert (check.period, check.stated, check.tolerance, dict(check.dims)) == ("2023", "2.78E6", 5e3, {"fuel": "total"})
    assert "2.78 million deaths" in check.quote and "7.1 million" in check.quote
    # Deaths are copied; the fossil-fuel sums and rates are calculated, and say so.
    assert {i for i, t in ts.items() if t.spec.kind == "derived"} == {WORLD, RATE}
    for t in ts.values():
        assert "a harm of the burning itself, not of the warming" in " ".join(t.spec.description.split())
        assert "modelled" in t.spec.description
    assert "G. Kiesewetter" in src.obligations.attribution and "lelieveld-2023" in src.twins


def test_the_2025_workbook_no_longer_publishes_air_pollution_deaths():
    paths = Paths.default()
    assert not [t.spec.id for t in lc25.transforms(paths) if t.spec.id.startswith("air-pollution")]
    artifacts = {a.id for a in load_registry(paths).sources[lc25.SOURCE].artifacts}
    assert "air-pollution-deaths-3-2-1" not in artifacts


@pytest.mark.snapshot
def test_world_deaths_and_the_key_finding(raw):
    cells = {(o.dims["sector"], o.dims["fuel"], o.period): o.value for o in air.parse_sector_fuel(raw)}
    years = [str(y) for y in range(2001, 2024)]
    assert len(cells) == 8 * 4 * 23 and {p for *_, p in cells} == set(years)
    assert cells[("power-plants", "coal", "2001")] == 765717 and cells[("natural", "other", "2023")] == 2047449
    fossil = {(o.dims["fuel"], o.period): o.value for o in air.parse_fossil(raw)}
    assert len(fossil) == 3 * 23
    for y in years:
        for fuel in air.FOSSIL_FUELS:
            assert fossil[(fuel, y)] == sum(cells[(s, fuel, y)] for s, _ in air.SECTORS)
        assert fossil[("total", y)] == fossil[("coal", y)] + fossil[("liquids-gas", y)]
    assert (fossil[("total", "2022")], fossil[("total", "2023")]) == (2733310, 2780402)
    # "7.1 million deaths were attributable to all anthropogenic PM2.5": every sector but Natural.
    assert sum(v for (s, _, y), v in cells.items() if y == "2023" and s != "natural") == 7100826


@pytest.mark.snapshot
def test_rates_by_country_leave_out_the_producers_errors(raw):
    by = {(o.entity, o.dims["fuel"], o.period): o.value for o in air.parse_rates(raw)}
    places = {e for e, *_ in by}
    assert len(places) == 76 and "WLD" in places and "HKG" not in places
    assert by[("WLD", "total", "2023")] == pytest.approx(2780402 / 8060786011 * 1e5, rel=1e-12)
    assert by[("IND", "total", "2023")] == pytest.approx(58.92926330693006, rel=1e-12)
    assert ("AFG", "total", "2001") not in by and ("AFG", "total", "2002") in by
    assert ("CHN", "total", "2009") not in by and ("CHN", "total", "2010") in by
    # The rate left out: more deaths a year than one in ten people.
    assert max(by.values()) < 1000


@pytest.mark.snapshot
def test_a_corrected_hong_kong_is_refused_until_it_is_read_again(raw):
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    row = next(r for r in wb["Countries"].iter_rows(values_only=True) if r[1:4] == ("HKG", 2023, "Transport"))
    population = row[4]
    edited = _with_cells(raw, "Countries", row[:4], {6: 100, 10: 100 / population * 1e5})
    with pytest.raises(lc25.LancetFormatError, match="HKG's rows no longer repeat CHN's deaths"):
        air.parse_rates(edited)


@pytest.mark.snapshot
def test_a_rate_that_is_not_deaths_over_population_is_refused(raw):
    with pytest.raises(lc25.LancetFormatError, match="Global WLD 2010 Transport liquids-gas rate"):
        air.parse_fossil(_with_cells(raw, "Global", (2010, "Transport"), {4: 5}))


@pytest.mark.snapshot
def test_a_changed_sector_or_country_code_is_refused(raw):
    with pytest.raises(lc25.LancetFormatError, match="Power stations"):
        air.parse_sector_fuel(_with_cells(raw, "Global", (2022, "Power plants"), {1: "Power stations"}))
    wb = openpyxl.load_workbook(io.BytesIO(raw))
    for r in wb["Countries"].iter_rows(min_row=3):
        if r[1].value == "GBR":
            r[1].value = "XGB"
    out = io.BytesIO()
    wb.save(out)
    with pytest.raises(geo.UnknownEntity, match="XGB"):
        air.parse_rates(out.getvalue())


@pytest.mark.snapshot
def test_a_missing_sector_is_refused_not_filled(raw):
    wb = openpyxl.load_workbook(io.BytesIO(raw))
    ws = wb["Countries"]
    i = next(r[0].row for r in ws.iter_rows(min_row=3) if [c.value for c in r[1:4]] == ["VNM", 2023, "Transport"])
    ws.delete_rows(i)
    out = io.BytesIO()
    wb.save(out)
    with pytest.raises(lc25.LancetFormatError, match="without every sector"):
        air.parse_rates(out.getvalue())
