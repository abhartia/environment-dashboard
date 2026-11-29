"""Lancet Countdown 2026 transforms (envdash/transforms/impacts/lancet_countdown_2026.py).

CC BY-NC-SA 4.0 (class noncommercial), so, as for the 2025 workbooks, no fixture is committed (AGENTS.md rule 9) and
the value tests read the real workbook from the snapshot cache (marked `snapshot`). The key finding is compared with
the same workbook's own Global sheet.
"""

from __future__ import annotations

import io

import openpyxl
import pytest

from envdash import snapshots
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
    (t,) = lc.transforms(paths)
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
