"""NOAA NCEI US billion-dollar disasters (envdash/transforms/impacts/noaa_billions.py), on the whole archived file
(tests/fixtures/noaa-billions, 11,235 bytes)."""

from __future__ import annotations

import pytest

from envdash.paths import Paths
from envdash.transforms.impacts import noaa_billions as nb

from support import fixture


def raw() -> bytes:
    return fixture(nb.SOURCE, nb.SERIES.artifact_id)[0].read_bytes()


def rows():
    return nb.read_rows(raw())


def test_rows_cover_1980_2024_for_the_us():
    rs = rows()
    assert [r["Year"] for r in rs] == [str(y) for y in range(1980, 2025)]


def test_counts_add_up_and_read_as_printed():
    obs = nb.count_observations(rows())
    by = {(o.period, o.dims["type"]): o.value for o in obs}
    # The file's 1980 row has "All Disasters Count" 3; its 2024 row 27.
    assert by[("1980", "all")] == 3 and by[("2024", "all")] == 27
    for year in {o.period for o in obs}:
        assert sum(v for (y, t), v in by.items() if y == year and t != "all") == by[(year, "all")]


def test_a_type_count_that_does_not_add_up_stops_the_build():
    text = raw().decode()
    head, body = text.split("\nUS,1980,", 1)
    first, rest = body.split("\n", 1)
    cells = first.split(",")
    cells[0] = str(int(cells[0]) + 1)  # Drought Count, 1980
    broken = f"{head}\nUS,1980,{','.join(cells)}\n{rest}".encode()
    with pytest.raises(nb.BillionsFormatError, match="1980: the types add up"):
        nb.count_observations(nb.read_rows(broken))


def test_cost_keeps_95_bounds_except_the_two_cells_noaa_prints_outside_them():
    obs = nb.cost_observations(rows())
    by = {(o.period, o.dims["type"]): o for o in obs}
    k = by[("2024", "all")]
    assert k.value == 182.7 and k.interval == "95ci" and k.lower is not None and k.lower <= k.value <= k.upper
    for year, name in nb.BOUNDS_CONTRADICT:
        tid = next(t for n, t, _ in nb.TYPES if n == name)
        o = by[(year, tid)]
        assert o.lower is None and o.upper is None and o.note == nb.BOUNDS_NOTE
    assert sum(1 for o in obs if o.note) == len(nb.BOUNDS_CONTRADICT)


def test_header_and_unit_line_are_checked():
    with pytest.raises(nb.BillionsFormatError, match="first lines"):
        nb.read_rows(raw().replace(b"billions of dollars", b"millions of dollars"))
    with pytest.raises(nb.BillionsFormatError, match="header"):
        nb.read_rows(raw().replace(b"Drought Count", b"Droughts Count", 1))


def test_specs_say_what_the_count_cannot():
    ts = {t.spec.id: t for t in nb.transforms(Paths.default())}
    assert set(ts) == {"disasters.noaa-billions.us-count", "disasters.noaa-billions.us-cost"}
    for t in ts.values():
        assert "harm's way" in t.spec.description and "after 2024" in t.spec.description
