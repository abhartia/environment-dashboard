"""NOAA NCEI U.S. Billion-Dollar Weather and Climate Disasters, 1980–2024: how many disasters a year each caused at
least US$1 billion in damage in the United States, and what they cost, by type.

Input: the archived per-year time series (source noaa-billions, artifact time-series-us): two comment lines, a blank
line, a header, then one row per year for State "US". For each type (TYPES below, in the file's order) and for "All
Disasters" the file gives a count, a cost in billions of CPI-adjusted dollars, and the cost's 75%, 90% and 95%
bounds. The comment line "# Cost values are in billions of dollars" and the title's "(CPI-Adjusted)" are checked, as
is the header, column by column: a change stops the build.

Two indicators, values as printed:
- disasters.noaa-billions.us-count: count per year, by type and for all disasters;
- disasters.noaa-billions.us-cost: cost per year in billions of 2024 dollars, by type and for all disasters, with
  NOAA's 95% bounds.

Checks rather than assumptions. Years run 1980–2024 without gaps; counts are whole and never negative; each type's
count adds up to "All Disasters Count" in every year (NOAA files each event under exactly one type); and every cost
lies within its own 95% bounds, except the two cells in BOUNDS_CONTRADICT, which are published without a range. The
inflation base (2024 dollars) is NOAA's for this archive: costs are adjusted with the Consumer Price Index to the
last year of the series, so they are never mixed with another vintage's dollars.

What the count can and cannot say. It counts events whose damage passed a fixed, inflation-adjusted line, so it rises
with what is in harm's way (people, buildings, wealth) as well as with the weather, and NOAA does not separate the
two. It is the United States only. The series stopped with 2024.

Publisher check: none. The file is NOAA's own statement of these numbers; no separate NOAA text giving a value of this
archive was found.
"""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from pathlib import Path

from envdash.models import Dimension, DimensionValue, Display, Observation, Scope, Unit
from envdash.paths import Paths
from envdash.transform import Input, InputFile, Result, Spec, Transform, Validation

SOURCE = "noaa-billions"
SERIES = Input(SOURCE, "time-series-us")
FIRST_YEAR, LAST_YEAR = 1980, 2024
DOLLAR_YEAR = LAST_YEAR

# (the file's name, our id, label)
TYPES: tuple[tuple[str, str, str], ...] = (
    ("Drought", "drought", "Drought"),
    ("Flooding", "flooding", "Flooding"),
    ("Freeze", "freeze", "Freeze"),
    ("Severe Storm", "severe-storm", "Severe storm"),
    ("Tropical Cyclone", "tropical-cyclone", "Tropical cyclone"),
    ("Wildfire", "wildfire", "Wildfire"),
    ("Winter Storm", "winter-storm", "Winter storm"),
)
ALL = ("All Disasters", "all", "All billion-dollar disasters")
BOUNDS = ("Lower 75", "Upper 75", "Lower 90", "Upper 90", "Lower 95", "Upper 95")
HEADER = ["State", "Year"] + [f"{name} {part}" for name, _, _ in (*TYPES, ALL) for part in ("Count", "Cost", *BOUNDS)]
TITLE = "# Title: United States Billion-Dollar Disasters Cost (CPI-Adjusted)"
UNITS = "# Cost values are in billions of dollars"

COUNT = Unit(code="disasters", label="disasters costing US$1 billion or more", short="disasters")
COST = Unit(code="USD-bn-2024", label=f"billion US dollars ({DOLLAR_YEAR} dollars, CPI-adjusted)", short="bn $")


# Cells whose printed cost lies outside NOAA's own 95% bounds (read 2026-12-13): 1990 wildfire, cost 1.7, 75% bounds
# 1.4–2.4 but 95% bounds 2.2–2.6 (narrower than the 75% ones); 2000 severe storm, cost 1.3, 75% bounds 1.7–2.2 and 95%
# bounds 1.7–2.4. The cost is published as printed and the range is left out with this note; any other such cell
# stops the build.
BOUNDS_CONTRADICT = frozenset({("1990", "Wildfire"), ("2000", "Severe Storm")})
BOUNDS_NOTE = "NOAA's printed 95% range for this cost does not contain the cost itself, so no range is shown."


class BillionsFormatError(ValueError):
    pass


def read_rows(raw: bytes) -> list[dict[str, str]]:
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    if len(lines) < 4 or lines[0].strip() != TITLE or lines[1].strip() != UNITS or lines[2].strip():
        raise BillionsFormatError(f"1980-2024.csv: the first lines are not {TITLE!r}, {UNITS!r} and a blank line")
    reader = csv.DictReader(io.StringIO("\n".join(lines[3:])))
    if reader.fieldnames != HEADER:
        raise BillionsFormatError(f"1980-2024.csv: header {reader.fieldnames} != expected {HEADER}")
    rows = [r for r in reader if any((v or "").strip() for v in r.values())]
    years = [int(r["Year"]) for r in rows]
    if years != list(range(FIRST_YEAR, LAST_YEAR + 1)):
        raise BillionsFormatError(f"1980-2024.csv: years {years[:2]}…{years[-2:]} are not {FIRST_YEAR}–{LAST_YEAR}")
    if {r["State"] for r in rows} != {"US"}:
        raise BillionsFormatError("1980-2024.csv: rows for an area other than US")
    return rows


def _count(r: dict[str, str], name: str) -> int:
    v = Decimal(r[f"{name} Count"])
    if v != v.to_integral_value() or v < 0:
        raise BillionsFormatError(f"{r['Year']} {name}: count {v} is not a whole number of disasters")
    return int(v)


def count_observations(rows: list[dict[str, str]]) -> list[Observation]:
    obs: list[Observation] = []
    for r in rows:
        parts = {tid: _count(r, name) for name, tid, _ in TYPES}
        total = _count(r, ALL[0])
        if sum(parts.values()) != total:
            raise BillionsFormatError(f"{r['Year']}: the types add up to {sum(parts.values())}, not {total}")
        for tid, v in [(ALL[1], total), *parts.items()]:
            obs.append(Observation(entity="USA", period=r["Year"], value=float(v), dims={"type": tid}))
    return obs


def cost_observations(rows: list[dict[str, str]]) -> list[Observation]:
    obs: list[Observation] = []
    for r in rows:
        for name, tid, _ in (ALL, *TYPES):
            cost, lo, hi = (Decimal(r[f"{name} {k}"]) for k in ("Cost", "Lower 95", "Upper 95"))
            contradicts = not lo <= cost <= hi
            if contradicts != ((r["Year"], name) in BOUNDS_CONTRADICT):
                raise BillionsFormatError(
                    f"{r['Year']} {name}: cost {cost}, 95% bounds {lo}–{hi}; BOUNDS_CONTRADICT does not match the file"
                )
            none = _count(r, name) == 0
            if none and (cost, lo, hi) != (0, 0, 0):
                raise BillionsFormatError(f"{r['Year']} {name}: no disasters but a cost of {cost}")
            obs.append(
                Observation(
                    entity="USA",
                    period=r["Year"],
                    value=float(cost),
                    lower=None if none or contradicts else float(lo),
                    upper=None if none or contradicts else float(hi),
                    interval=None if none or contradicts else "95ci",
                    note=BOUNDS_NOTE if contradicts else None,
                    dims={"type": tid},
                )
            )
    return obs


def _steps(f: InputFile) -> list[str]:
    return [
        f"Read NOAA NCEI's archived time series of US billion-dollar disasters ({FIRST_YEAR}–{LAST_YEAR}, sha256 "
        f"{f.snapshot.sha256[:12]}…), checking its title (CPI-adjusted), its unit line (billions of dollars) and "
        "every column of its header.",
        "Checked that the years run without gaps, that counts are whole, that the seven types' counts add up to "
        "the all-disasters count in every year, and that every cost lies within its own 95% bounds except two cells "
        "where NOAA's printed range does not contain the cost (1990 wildfire, 2000 severe storm): those are published "
        "as printed without a range, with a note.",
    ]


def _run_count(files: dict[str, InputFile]) -> Result:
    f = files[SERIES.key]
    rows = read_rows(f.path.read_bytes())
    return Result(observations=count_observations(rows), vintage=f"{FIRST_YEAR}-{LAST_YEAR} archive", steps=_steps(f))


def _run_cost(files: dict[str, InputFile]) -> Result:
    f = files[SERIES.key]
    rows = read_rows(f.path.read_bytes())
    return Result(observations=cost_observations(rows), vintage=f"{FIRST_YEAR}-{LAST_YEAR} archive", steps=_steps(f))


TYPE_DIMENSION = Dimension(
    id="type",
    label="Type of disaster",
    values=[DimensionValue(id=ALL[1], label=ALL[2])] + [DimensionValue(id=tid, label=label) for _, tid, label in TYPES],
)
SCOPE_GEO = "United States"
CAVEAT = (
    "The count rises with what is in harm's way (people, buildings, wealth) as well as with the weather, and NOAA "
    "does not separate the two; it is the United States only, and NOAA stopped the series after 2024."
)


def transforms(paths: Paths) -> list[Transform]:
    here = Path(__file__)
    return [
        Transform(
            spec=Spec(
                id="disasters.noaa-billions.us-count",
                title="US weather and climate disasters costing US$1 billion or more, each year, 1980–2024 (NOAA)",
                description="How many weather and climate disasters in the United States each caused at least US$1 "
                f"billion in damage, adjusted for inflation to {DOLLAR_YEAR} dollars, each year from {FIRST_YEAR} to "
                f"{LAST_YEAR}, by type. {CAVEAT}",
                kind="series",
                unit=COUNT,
                display=Display(decimals=0),
                scope=Scope(
                    geography=SCOPE_GEO,
                    baseline=None,
                    basis=f"Events with damage of US$1 billion or more in {DOLLAR_YEAR} dollars (Consumer Price "
                    "Index adjustment), counted in the year NOAA assigns them, one type each.",
                ),
                geo_coverage="country",
                headline_entity="USA",
                dimensions=(TYPE_DIMENSION,),
                headline_dims=(("type", ALL[1]),),
            ),
            inputs=(SERIES,),
            run=_run_count,
            module_file=here,
            validation=Validation(min_rows=300, value_range=(0.0, 100.0)),
        ),
        Transform(
            spec=Spec(
                id="disasters.noaa-billions.us-cost",
                title="Cost of US billion-dollar weather and climate disasters, each year, 1980–2024 (NOAA)",
                description="What the US weather and climate disasters that each caused at least US$1 billion in "
                f"damage cost together, in billions of {DOLLAR_YEAR} dollars (adjusted for inflation), each year from "
                f"{FIRST_YEAR} to {LAST_YEAR}, by type, with NOAA's 95% range. {CAVEAT}",
                kind="series",
                unit=COST,
                display=Display(decimals=1),
                scope=Scope(
                    geography=SCOPE_GEO,
                    baseline=None,
                    basis=f"Damage in billions of {DOLLAR_YEAR} US dollars (Consumer Price Index adjustment) of the "
                    "events in the count; NOAA's 95% bounds.",
                ),
                geo_coverage="country",
                headline_entity="USA",
                dimensions=(TYPE_DIMENSION,),
                headline_dims=(("type", ALL[1]),),
            ),
            inputs=(SERIES,),
            run=_run_cost,
            module_file=here,
            validation=Validation(min_rows=300, value_range=(0.0, 2000.0)),
        ),
    ]
