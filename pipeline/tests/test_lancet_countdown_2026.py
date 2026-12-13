"""Lancet Countdown 2026 transforms (envdash/transforms/impacts/lancet_countdown_2026.py).

CC BY-NC-SA 4.0 (class noncommercial), so, as for the 2025 workbooks, no fixture is committed (AGENTS.md rule 9) and
the value tests read the real workbook from the snapshot cache (marked `snapshot`). The key finding is compared with
the same workbook's own Global sheet.
"""

from __future__ import annotations

import io

import openpyxl
import pytest

from envdash import geo, snapshots
from envdash.paths import Paths
from envdash.registry import load_registry
from envdash.transforms.impacts import lancet_countdown as lc25
from envdash.transforms.impacts import lancet_countdown_2026 as lc

pytestmark = pytest.mark.filterwarnings("ignore:DrawingML support is incomplete:UserWarning")


def _current_bytes(source_id: str, artifact_id: str) -> bytes:
    # Copied from tests/test_snapshot_golden.py.
    p = Paths.default()
    return snapshots.cache_path(p, snapshots.read_current(p)[f"{source_id}/{artifact_id}"]).read_bytes()


def _edited(raw: bytes, sheet: str, old, new, row_with=None) -> bytes:
    """The real workbook with the one cell of `sheet` holding `old` (in the row also holding `row_with`, if given) set
    to `new`."""
    wb = openpyxl.load_workbook(io.BytesIO(raw))
    rows = [r for r in wb[sheet].iter_rows() if row_with is None or any(c.value == row_with for c in r)]
    cells = [c for r in rows for c in r if c.value == old]
    assert len(cells) == 1, f"{len(cells)} cells of {sheet!r} hold {old!r}"
    cells[0].value = new
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


# --- no raw data needed -------------------------------------------------------------------------------------------


def test_transform_declares_its_registered_input_and_check():
    paths = Paths.default()
    t = {t.spec.id: t for t in lc.transforms(paths)}["heat.lancet-2026.deaths-global"]
    assert t.spec.id == "heat.lancet-2026.deaths-global"
    src = load_registry(paths).sources[lc.SOURCE]
    assert t.inputs == (lc.MORTALITY,) and lc.MORTALITY.artifact_id in {a.id for a in src.artifacts}
    assert src.citation.text.split() == lc.CITATION.split()
    assert src.obligations.notice and "Copernicus Climate Change Service information {year}" in src.obligations.notice
    (check,) = t.checks
    assert (check.period, check.stated, check.tolerance) == ("2023", "71E4", 5000.0)
    assert check.vintage == lc.VINTAGE and check.quote == lc.KEY_FINDING
    assert check.url == str(next(a.url for a in src.artifacts if a.id == lc.MORTALITY.artifact_id)) == lc.MORTALITY_URL
    assert "record-high 710,000" in lc.KEY_FINDING
    # Heat of any cause: the share the producer attributes to climate change is left out, so the wording says so.
    assert "heat of any cause" in t.spec.description


def test_the_2025_workbook_no_longer_publishes_deaths():
    # Vintages are never spliced: the 2025 report's 1.1.5 is retired, not joined to the 2026 series.
    ids = {t.spec.id for t in lc25.transforms(Paths.default())}
    assert "heat.lancet-2025.deaths-global" not in ids
    artifacts = {a.id for a in load_registry(Paths.default()).sources[lc25.SOURCE].artifacts}
    assert "heat-mortality-1-1-5" not in artifacts


# --- full real workbook (snapshot cache) --------------------------------------------------------------------------


@pytest.mark.snapshot
def test_deaths_and_the_key_finding():
    obs = lc.parse_mortality(_current_bytes(lc.SOURCE, lc.MORTALITY.artifact_id))
    by = {o.period: o.value for o in obs}
    assert len(obs) == 18 and obs[0].period == "2006" and obs[-1].period == "2023"
    assert by["2006"] == 331464 and by["2021"] == 389402 and by["2023"] == 708665
    # "a record-high 710,000 estimated deaths": 2023 is the highest year of the sheet and rounds to 710,000.
    assert max(by, key=by.__getitem__) == "2023" and round(by["2023"], -4) == 710000


@pytest.mark.snapshot
def test_a_different_report_year_is_refused():
    raw = _current_bytes(lc.SOURCE, lc.MORTALITY.artifact_id)
    report = "The 2026 report of the Lancet Countdown on health and climate change"
    with pytest.raises(lc25.LancetFormatError, match="2027 report"):
        lc.parse_mortality(_edited(raw, "DATA GUIDANCE", report, report.replace("2026", "2027")))


@pytest.mark.snapshot
def test_a_changed_unit_is_refused():
    raw = _current_bytes(lc.SOURCE, lc.MORTALITY.artifact_id)
    with pytest.raises(lc25.LancetFormatError, match="Factual AN units 'Persons'"):
        lc.parse_mortality(_edited(raw, "DATA GUIDANCE", "Deaths", "Persons", row_with="Factual AN"))


@pytest.mark.snapshot
def test_an_empty_cell_inside_the_sheet_is_refused_not_filled():
    raw = _current_bytes(lc.SOURCE, lc.MORTALITY.artifact_id)
    with pytest.raises(lc25.LancetFormatError, match="empty cell"):
        lc.parse_mortality(_edited(raw, "Global", 428726, None))


# --- 1.1.1 heatwave days ------------------------------------------------------------------------------------------


def test_heatwave_transforms_declare_their_registered_input_and_checks():
    paths = Paths.default()
    ts = {t.spec.id: t for t in lc.transforms(paths)}
    world, here = ts["heat.lancet-2026.heatwave-days-global"], ts["heat.lancet-2026.heatwave-days-countries"]
    src = load_registry(paths).sources[lc.SOURCE]
    url = str(next(a.url for a in src.artifacts if a.id == lc.HEATWAVE.artifact_id))
    assert world.inputs == here.inputs == (lc.HEATWAVE,) and url == lc.HEATWAVE_URL
    # "83% (11.3 of 13.5)": both numbers are checked against the world's 2025 values.
    stated = {(dict(c.dims)["scenario"], c.period, c.stated, c.tolerance) for c in world.checks}
    assert stated == {("attributable", "2025", "11.3", 0.05), ("observed", "2025", "13.5", 0.05)}
    assert all(c.quote == lc.HW_KEY_FINDING and c.url == url for c in world.checks)
    assert "1.1.1" in src.obligations.attribution and "Pershing" in src.obligations.attribution


def test_the_2025_workbook_no_longer_publishes_attributable_heatwave_days():
    ids = {t.spec.id for t in lc25.transforms(Paths.default())}
    assert not {"heat.lancet-2025.heatwave-days-global", "heat.lancet-2025.heatwave-days-countries"} & ids
    artifacts = {a.id for a in load_registry(Paths.default()).sources[lc25.SOURCE].artifacts}
    assert "heatwave-days-attributable-1-1-1" not in artifacts


@pytest.mark.snapshot
def test_heatwave_days_world_and_countries():
    world, countries, years = lc.parse_heatwave(_current_bytes(lc.SOURCE, lc.HEATWAVE.artifact_id))
    assert years == list(range(2006, 2026))
    by = {(o.dims["scenario"], o.period): o.value for o in world}
    assert len(world) == 3 * 20
    assert round(by[("attributable", "2025")], 1) == 11.3 and round(by[("observed", "2025")], 1) == 13.5
    # The producer's 83 %: 11.3 of 13.5 days.
    assert round(100 * by[("attributable", "2025")] / by[("observed", "2025")]) == 83
    places = {o.entity for o in countries}
    assert len(places) == 220 and len(countries) == 220 * 3 * 20
    assert "WLD" not in places and {"IND", "USA", "ABW"} <= places


@pytest.mark.snapshot
def test_heatwave_a_different_report_year_is_refused():
    raw = _current_bytes(lc.SOURCE, lc.HEATWAVE.artifact_id)
    report = "The 2026 global report of the Lancet Countdown on Health and Climate Change"
    with pytest.raises(lc25.LancetFormatError, match="2027 report"):
        lc.parse_heatwave(_edited(raw, "Data Guidance", report, report.replace("2026", "2027")))


@pytest.mark.snapshot
def test_heatwave_more_attributable_than_observed_days_is_refused():
    raw = _current_bytes(lc.SOURCE, lc.HEATWAVE.artifact_id)
    world, _c, _y = lc.parse_heatwave(raw)
    observed = next(o.value for o in world if o.period == "2025" and o.dims["scenario"] == "observed")
    attributable = next(o.value for o in world if o.period == "2025" and o.dims["scenario"] == "attributable")
    with pytest.raises(lc25.LancetFormatError, match="more attributable days"):
        lc.parse_heatwave(_edited(raw, "2026 Report Data_Global", attributable, observed + 1))


@pytest.mark.snapshot
def test_heatwave_an_empty_value_is_refused_not_filled():
    raw = _current_bytes(lc.SOURCE, lc.HEATWAVE.artifact_id)
    world, _c, _y = lc.parse_heatwave(raw)
    observed = next(o.value for o in world if o.period == "2024" and o.dims["scenario"] == "observed")
    with pytest.raises(lc25.LancetFormatError, match="not a number"):
        lc.parse_heatwave(_edited(raw, "2026 Report Data_Global", observed, None))


@pytest.mark.snapshot
def test_heatwave_an_unknown_country_code_is_refused_not_guessed():
    raw = _current_bytes(lc.SOURCE, lc.HEATWAVE.artifact_id)
    with pytest.raises(geo.UnknownEntity, match="XGB"):
        lc.parse_heatwave(_edited(raw, "2026 Report Data_Country", "GBR", "XGB"))


# --- 1.1.1 vulnerable populations, and the share of heat deaths attributed to climate change ----------------------


def test_vulnerable_and_share_transforms_declare_their_inputs_and_checks():
    paths = Paths.default()
    ts = {t.spec.id: t for t in lc.transforms(paths)}
    src = load_registry(paths).sources[lc.SOURCE]
    vul, share = ts["heat.lancet-2026.heatwave-days-vulnerable"], ts["heat.lancet-2026.deaths-climate-share"]
    assert vul.inputs == (lc.VULNERABLE,)
    assert str(next(a.url for a in src.artifacts if a.id == lc.VULNERABLE.artifact_id)) == lc.VULNERABLE_URL
    assert "not attributed" in vul.spec.description and "Tartarini" in src.obligations.attribution
    assert share.inputs == (lc.MORTALITY,)
    (check,) = share.checks
    assert (check.period, check.stated, check.tolerance) == ("2023", "71.5", 0.05) and "71.5% attributed" in check.quote
    # The 2025 report no longer publishes the vulnerable series; vintages are never spliced.
    assert "heat.lancet-2025.heatwave-days-vulnerable" not in {t.spec.id for t in lc25.transforms(paths)}
    artifacts = {a.id for a in load_registry(paths).sources[lc25.SOURCE].artifacts}
    assert "heatwave-exposure-vulnerable-1-1-1" not in artifacts


@pytest.mark.snapshot
def test_vulnerable_heatwave_days_and_the_key_finding():
    raw = _current_bytes(lc.SOURCE, lc.VULNERABLE.artifact_id)
    obs = lc.parse_vulnerable(raw)
    by = {(o.dims["group"], o.period): o.value for o in obs}
    assert len(obs) == 2 * 46 and {p for _, p in by} == {str(y) for y in range(1980, 2026)}
    assert round(by[("over-65", "2025")], 2) == 12.8 and round(by[("infants", "2025")], 2) == 8.69
    # 2024 is the highest year for both groups and 2025 the over-65s' second highest, as the key finding says.
    older = {p: v for (g, p), v in by.items() if g == "over-65"}
    assert sorted(older, key=older.__getitem__, reverse=True)[:2] == ["2024", "2025"]


@pytest.mark.snapshot
def test_vulnerable_key_finding_averages_are_checked(monkeypatch):
    raw = _current_bytes(lc.SOURCE, lc.VULNERABLE.artifact_id)
    # The over-65s' 2016-25 average rounds to 11.5 only as total person-days over total population (the plain mean of
    # the yearly values is 11.3), so a finding of 11.3 would fail.
    wrong = tuple(
        (g, a, b, "11.3" if (g, a) == ("over-65", 2016) else s) for g, a, b, s in lc.VULNERABLE_FINDING_AVERAGES
    )
    monkeypatch.setattr(lc, "VULNERABLE_FINDING_AVERAGES", wrong)
    with pytest.raises(lc25.LancetFormatError, match=r"11\.3 days for over-65 in 2016–2025"):
        lc.parse_vulnerable(raw)


@pytest.mark.snapshot
def test_vulnerable_per_person_must_be_total_over_population():
    raw = _current_bytes(lc.SOURCE, lc.VULNERABLE.artifact_id)
    obs = lc.parse_vulnerable(raw)
    v = next(o.value for o in obs if o.period == "2010" and o.dims["group"] == "infants")
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    cell = next(r[5] for r in wb[lc.VULNERABLE_SHEET].iter_rows(values_only=True) if r[:2] == ("under_1", 2010))
    assert float(cell) == v
    with pytest.raises(lc25.LancetFormatError, match="is not total days"):
        lc.parse_vulnerable(_edited(raw, lc.VULNERABLE_SHEET, cell, cell + 1, row_with=2010))


@pytest.mark.snapshot
def test_share_of_deaths_attributed_to_climate_change():
    obs = lc.parse_mortality_share(_current_bytes(lc.SOURCE, lc.MORTALITY.artifact_id))
    by = {o.period: o.value for o in obs}
    assert len(obs) == 18 and by["2006"] == 58.6 and by["2023"] == 71.5
