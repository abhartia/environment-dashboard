"""Lancet Countdown 2026 report: heat-related deaths, world (indicator 1.1.5), heatwave days per person observed,
expected without climate change and attributable to it, world and by country (indicator 1.1.1), and potential work
hours lost to heat, world by sector and per worker by country (indicator 1.1.3).

Input: the 1.1.5 workbook of source lancet-countdown-2026. Like the 2025 workbooks it has a DATA GUIDANCE sheet
(report, indicator, the report's key finding, column units, licence and suggested citation) and one sheet per
geography; only the Global sheet is read. Its guidance sheet is read with the 2025 module's reader, so the same
layout checks apply, with two differences recorded here:

- The suggested citation says "published online October 2026", without a day, so the publication date is the month
  ("2026-10").
- The Global sheet ends with blank rows (every cell empty). They are dropped; a row with only some cells empty still
  stops the build.

Vintage. A report year other than REPORT_YEAR stops the build: each report is its own registry entry, and a 2026
indicator gets its own id, never spliced onto the 2025 one (lancet-countdown-2025's 1.1.5 ran 1990–2021 on another
method; its 2021 value was 558,304 where this one's is 389,402).

Units. The guidance column table must give Factual AN in deaths. A changed unit, header or layout stops the build.

Values. Factual AN (deaths attributable to heat in the climate that happened) is published as in the Global sheet, and
so, as its own indicator, is Pct Climate Change (the share of those deaths the producer attributes to climate change).
Left out: Factual AF (the share of all deaths) and the regional sheets. The guidance table also describes
Counterfactual AF and AN columns that no sheet holds, so the counterfactual deaths are not published either.

Indicator 1.1.1 (attributable heatwave days) and the 1.1.1 vulnerable-populations workbook (heatwave days of infants
and adults over 65) have their own layouts and checks, described where they are read below. They replace the 2025
report's 1.1.1 series, which are retired rather than spliced.
"""

from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl

from envdash import geo
from envdash.models import Dimension, DimensionValue, Display, Observation, Scope, Unit
from envdash.paths import Paths
from envdash.transform import Input, InputFile, PublisherCheck, Result, Spec, Transform, Validation
from envdash.transforms.impacts.lancet_countdown import LancetFormatError, _after, _cells, _open

SOURCE = "lancet-countdown-2026"
REPORT_YEAR = 2026
VINTAGE = f"{REPORT_YEAR} report"
MORTALITY = Input(SOURCE, "heat-mortality-1-1-5")
MORTALITY_URL = (
    "https://data.lancetcountdown.org/downloads/2026/1.1.5/6e5c7c0853fc/"
    "lancet-countdown-2026-1.1.5-heat-related-mortality.xlsx"
)
INDICATOR = "Indicator 1.1.5: Heat Related Mortality"
REPORT = re.compile(r"The (\d{4}) report of the Lancet Countdown on health and climate change")
CITATION = (
    "Romanello M, Walawender M, Israelsson J et al. The 2026 report of the Lancet Countdown on health and climate "
    "change: A decade of escalating health harms and a decisive moment for all. The Lancet 2026; published online "
    "October 2026. https://doi.org/10.1016/S0140-6736(26)01779-4"
)
PUBLISHED = "2026-10"
KEY_FINDING = (
    "In 2023, heat was associated with a record-high 710,000 estimated deaths globally, with 71.5% attributed to "
    "climate change"
)
SHEET = "Global"
COLUMNS = ("Year", "Factual AF", "Factual AN", "Pct Climate Change")


def read_guidance(wb: openpyxl.Workbook) -> tuple[int, dict[str, str]]:
    """The report year and the column units, after checking the indicator, citation and key finding."""
    if "DATA GUIDANCE" not in wb.sheetnames:
        raise LancetFormatError(f"1.1.5: no DATA GUIDANCE sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb["DATA GUIDANCE"].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"1.1.5: DATA GUIDANCE Report is {fields.get('Report')!r}")
    year = int(m.group(1))
    if year != REPORT_YEAR:
        raise LancetFormatError(
            f"1.1.5: workbook is from the {year} report; {SOURCE} holds the {REPORT_YEAR} report. A new report is a "
            "new registry entry."
        )
    if str(fields.get("Indicator", "")).strip() != INDICATOR:
        raise LancetFormatError(f"1.1.5: workbook is {fields.get('Indicator')!r}, expected {INDICATOR!r}")
    finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if [str(c).strip() for c in finding] != [KEY_FINDING]:
        raise LancetFormatError(f"1.1.5: key finding changed to {finding!r}")
    if [str(c).strip() for c in citation] != [CITATION]:
        raise LancetFormatError(f"1.1.5: suggested citation changed to {citation!r}")
    units: dict[str, str] = {}
    for r in rows:
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z]", r[0].strip()):
            units[str(r[1]).strip()] = str(r[2]).strip()
    return year, units


def parse_mortality(raw: bytes) -> list[Observation]:
    wb = _open(raw)
    _year, units = read_guidance(wb)
    if units.get("Factual AN") != "Deaths":
        raise LancetFormatError(f"1.1.5: guidance gives Factual AN units {units.get('Factual AN')!r}, not 'Deaths'")
    if SHEET not in wb.sheetnames:
        raise LancetFormatError(f"1.1.5: no sheet {SHEET!r} in {wb.sheetnames}")
    rows = list(wb[SHEET].iter_rows(values_only=True))
    if not rows or tuple(rows[0]) != COLUMNS:
        raise LancetFormatError(f"1.1.5: {SHEET!r} columns {rows[0] if rows else None} != expected {COLUMNS}")
    body = list(rows[1:])
    while body and all(c is None for c in body[-1]):
        body.pop()
    obs: list[Observation] = []
    for r in body:
        if any(c is None for c in r):
            raise LancetFormatError(f"1.1.5: {SHEET!r} row {r} has an empty cell")
        year, an = r[0], r[2]
        if not isinstance(year, int) or isinstance(year, bool):
            raise LancetFormatError(f"1.1.5: {SHEET!r} Year {year!r} is not a whole number")
        if not isinstance(an, int) or isinstance(an, bool):
            raise LancetFormatError(f"1.1.5: Factual AN for {year} is {an!r}, not a whole number of deaths")
        obs.append(Observation(entity="WLD", period=f"{year:04d}", value=float(an)))
    periods = [o.period for o in obs]
    if periods != sorted(set(periods)):
        raise LancetFormatError(f"1.1.5: {SHEET!r} years are not unique and increasing")
    return obs


def _mortality(files: dict[str, InputFile]) -> Result:
    obs = parse_mortality(files[MORTALITY.key].path.read_bytes())
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"Read the Factual AN column (number of deaths attributable to heat) of the sheet {SHEET!r} of the "
            f"indicator 1.1.5 workbook of the Lancet Countdown {REPORT_YEAR} report, one value a year "
            f"{obs[0].period}–{obs[-1].period}. Values are published as in the workbook.",
            "The workbook's guidance sheet gives the unit of Factual AN as deaths. The share of all deaths (Factual "
            "AF) and the regional sheets are not published; the share attributed to climate change (Pct Climate "
            "Change) is published as its own indicator, heat.lancet-2026.deaths-climate-share.",
            "Not joined to the 2025 report's series, which ran 1990–2021 on an earlier method: the years both cover "
            "differ (2021: 558,304 in the 2025 workbook, 389,402 in this one).",
        ],
    )


# --- 1.1.1 heatwave days attributable to climate change (world and by country) -------------------------------------
#
# A wider layout than the 2025 workbook: one row per place and one column per scenario and year ("modern_2006" …
# "attributable_2025"), under a guidance sheet named "Data Guidance" whose Report line reads "The 2026 global report
# of the Lancet Countdown on Health and Climate Change". The method changed too: a heatwave is now 3 or more days
# (2025: 2 or more), the counterfactual comes from "a multi-method approach" (2025: 24 paired CMIP6 simulations), and
# attributable days are counted cell by cell, so the guidance says they are "not strictly the difference between
# modern and counterfactual" at country or world level. The 2025 identity check (observed = counterfactual +
# attributable) is therefore not made; what is checked instead is what the definition implies: no value is negative,
# and attributable days never exceed observed days.

HEATWAVE = Input(SOURCE, "heatwave-days-1-1-1")
HEATWAVE_URL = (
    "https://data.lancetcountdown.org/downloads/2026/1.1.1/28d3ac88b829/lancet-countdown-2026-1.1.1-heatwave-days.xlsx"
)
HW_GUIDANCE = "Data Guidance"
HW_REPORT = re.compile(r"The (\d{4}) global report of the Lancet Countdown on Health and Climate Change")
HW_INDICATOR = "Indicator 1.1.1: Exposure of Vulnerable Populations to Heatwaves -- attributable heatwave days"
# Verbatim from the workbook, which ends the sentence without a full stop.
HW_KEY_FINDING = (
    "Globally, 83% (11.3 of 13.5) of the heatwave days to which people were exposed on average in 2025 would not have "
    "been expected to occur without climate change. It defines as a period of 3 or more days where both the minimum "
    "and maximum temperatures are above the 95th percentile of 1986–2005"
)
HW_GLOBAL_SHEET = "2026 Report Data_Global"
HW_COUNTRY_SHEET = "2026 Report Data_Country"
HW_COUNTRY_KEYS = ("Country", "ISO3", "LC Grouping", "WHO Region", "HDI Group 2025", "population")
HW_SCENARIOS = (
    ("observed", "Observed", "modern"),
    ("counterfactual", "Expected without human-caused climate change", "counterfactual"),
    ("attributable", "Attributable to climate change", "attributable"),
)
HW_UNITS = {"modern_YYYY": "days", "counterfactual_YYYY": "days", "attributable_YYYY": "days"}
HW_BASIS = (
    "A heatwave is a period of 3 or more days when both the minimum and the maximum temperature are above the local "
    "1986–2005 95th percentile. Observed days from ERA5; days expected without human-caused warming from "
    "counterfactual daily temperatures estimated by several methods. Attributable days are those that occur in the "
    "observed climate but not in the counterfactual one, counted cell by cell before averaging over people "
    "(WorldPop), so they are not exactly observed minus expected days."
)


def read_hw_guidance(wb: openpyxl.Workbook) -> dict[str, str]:
    """The column units, after checking the report year, indicator, key finding and citation."""
    if HW_GUIDANCE not in wb.sheetnames:
        raise LancetFormatError(f"1.1.1: no {HW_GUIDANCE!r} sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb[HW_GUIDANCE].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = HW_REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"1.1.1: {HW_GUIDANCE} Report is {fields.get('Report')!r}")
    if int(m.group(1)) != REPORT_YEAR:
        raise LancetFormatError(
            f"1.1.1: workbook is from the {m.group(1)} report; {SOURCE} holds the {REPORT_YEAR} report. A new report "
            "is a new registry entry."
        )
    if str(fields.get("Indicator", "")).strip() != HW_INDICATOR:
        raise LancetFormatError(f"1.1.1: workbook is {fields.get('Indicator')!r}, expected {HW_INDICATOR!r}")
    finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if [str(c).strip() for c in finding] != [HW_KEY_FINDING]:
        raise LancetFormatError(f"1.1.1: key finding changed to {finding!r}")
    if [str(c).strip() for c in citation] != [CITATION]:
        raise LancetFormatError(f"1.1.1: suggested citation changed to {citation!r}")
    units: dict[str, str] = {}
    for r in rows:
        # A column letter or a range of them ("G-Z", "AA-AT"); rows without a unit have three cells.
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z]{1,2}(-[A-Z]{1,2})?", r[0].strip()):
            units[str(r[1]).strip()] = str(r[2]).strip()
    for col, unit in HW_UNITS.items():
        if units.get(col) != unit:
            raise LancetFormatError(f"1.1.1: guidance gives column {col!r} units {units.get(col)!r}, not {unit!r}")
    return units


def _hw_years(header: tuple, start: int) -> list[int]:
    """The years of the yearly columns from `start` on, after checking every scenario has the same consecutive years
    in the order modern, counterfactual, attributable. Ten-year average columns ("modern_2006_2015") are skipped."""
    cols = [str(c) for c in header[start:]]
    yearly = {prefix: [] for *_, prefix in HW_SCENARIOS}
    order: list[str] = []
    for c in cols:
        m = re.fullmatch(r"(modern|counterfactual|attributable)_(\d{4})(_\d{4})?", c)
        if not m:
            raise LancetFormatError(f"1.1.1: unexpected column {c!r}")
        if not order or order[-1] != m.group(1):
            order.append(m.group(1))
        if not m.group(3):
            yearly[m.group(1)].append(int(m.group(2)))
    if order != [prefix for *_, prefix in HW_SCENARIOS]:
        raise LancetFormatError(f"1.1.1: scenario columns are in the order {order}")
    years = yearly["modern"]
    if not years or years != list(range(years[0], years[-1] + 1)) or any(v != years for v in yearly.values()):
        raise LancetFormatError(f"1.1.1: yearly columns differ or are not consecutive: {yearly}")
    return years


def _hw_values(header: tuple, row: tuple, entity: str, years: list[int]) -> list[Observation]:
    """One place's observed, counterfactual and attributable days for each year, checked: every cell a number, none
    negative, and attributable days never more than observed days."""
    cell = dict(zip(header, row, strict=True))
    out: list[Observation] = []
    for year in years:
        got: dict[str, float] = {}
        for scenario, _label, prefix in HW_SCENARIOS:
            v = cell[f"{prefix}_{year}"]
            if not isinstance(v, int | float) or isinstance(v, bool):
                raise LancetFormatError(f"1.1.1: {entity} {prefix}_{year} is {v!r}, not a number")
            if v < 0:
                raise LancetFormatError(f"1.1.1: {entity} {prefix}_{year} is negative ({v})")
            got[scenario] = float(v)
        if got["attributable"] > got["observed"]:
            raise LancetFormatError(
                f"1.1.1: {entity} {year} has more attributable days ({got['attributable']}) than observed days "
                f"({got['observed']})"
            )
        out.extend(
            Observation(entity=entity, period=f"{year:04d}", value=v, dims={"scenario": s}) for s, v in got.items()
        )
    return out


def _body(wb: openpyxl.Workbook, sheet: str) -> tuple[tuple, list[tuple]]:
    if sheet not in wb.sheetnames:
        raise LancetFormatError(f"1.1.1: no sheet {sheet!r} in {wb.sheetnames}")
    rows = list(wb[sheet].iter_rows(values_only=True))
    if not rows:
        raise LancetFormatError(f"1.1.1: sheet {sheet!r} is empty")
    body = list(rows[1:])
    while body and all(c is None for c in body[-1]):
        body.pop()
    return tuple(rows[0]), body


def parse_heatwave(raw: bytes) -> tuple[list[Observation], list[Observation], list[int]]:
    """(the world's observations, each country's observations, the years). Every country has every year."""
    wb = _open(raw)
    read_hw_guidance(wb)
    header, body = _body(wb, HW_GLOBAL_SHEET)
    if header[:2] != (None, "population"):
        raise LancetFormatError(f"1.1.1: {HW_GLOBAL_SHEET!r} starts with columns {header[:2]}")
    years = _hw_years(header, 2)
    if len(body) != 1 or body[0][0] != "global":
        raise LancetFormatError(f"1.1.1: {HW_GLOBAL_SHEET!r} should hold one row named 'global', not {len(body)}")
    world = _hw_values(header, body[0], "WLD", years)

    header, body = _body(wb, HW_COUNTRY_SHEET)
    if header[: len(HW_COUNTRY_KEYS)] != HW_COUNTRY_KEYS:
        raise LancetFormatError(f"1.1.1: {HW_COUNTRY_SHEET!r} starts with columns {header[: len(HW_COUNTRY_KEYS)]}")
    if _hw_years(header, len(HW_COUNTRY_KEYS)) != years:
        raise LancetFormatError(f"1.1.1: {HW_COUNTRY_SHEET!r} years differ from {HW_GLOBAL_SHEET!r}")
    countries: list[Observation] = []
    seen: dict[str, str] = {}
    for r in body:
        iso = r[1]
        if not isinstance(iso, str) or iso in seen:
            raise LancetFormatError(f"1.1.1: {HW_COUNTRY_SHEET!r} row has ISO3 {iso!r} (missing or repeated)")
        seen[iso] = geo.resolve(iso, "iso3")
        countries.extend(_hw_values(header, r, seen[iso], years))
    if len(set(seen.values())) != len(seen):
        raise LancetFormatError(f"1.1.1: two ISO3 codes of {HW_COUNTRY_SHEET!r} name the same entity")
    return world, countries, years


def _ordered(obs: list[Observation]) -> list[Observation]:
    return [o for s, *_ in HW_SCENARIOS for o in obs if o.dims["scenario"] == s]


def _hw_steps(years: list[int]) -> list[str]:
    return [
        f"Read the yearly modern (observed), counterfactual (expected without human-caused climate change) and "
        f"attributable columns, {years[0]}–{years[-1]}, of the indicator 1.1.1 heatwave-days workbook of the Lancet "
        f"Countdown {REPORT_YEAR} report. Values are published as in the workbook; the ten-year averages and the "
        "population column are not published.",
        "Checked that no value is negative and that attributable days never exceed observed days. Attributable days "
        "are counted by the producer cell by cell, so they are not exactly observed minus expected days and are not "
        "checked against that difference.",
        "Not joined to the 2025 report's series, which ran 2020–2024 with heatwaves of 2 or more days and another "
        "counterfactual.",
    ]


def _heatwave_world(files: dict[str, InputFile]) -> Result:
    world, _countries, years = parse_heatwave(files[HEATWAVE.key].path.read_bytes())
    return Result(
        observations=_ordered(world),
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[f"The sheet {HW_GLOBAL_SHEET!r} (the world).", *_hw_steps(years)],
    )


def _heatwave_countries(files: dict[str, InputFile]) -> Result:
    world, countries, years = parse_heatwave(files[HEATWAVE.key].path.read_bytes())
    n = len({o.entity for o in countries})
    return Result(
        observations=_ordered(world + countries),
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"The sheets {HW_GLOBAL_SHEET!r} (the world) and {HW_COUNTRY_SHEET!r} ({n} countries and territories by "
            "ISO3 code, each mapped to the site's entity of that code in pipeline/geo/entities.csv). The producer's "
            "names, groupings, regions and HDI groups are not published.",
            *_hw_steps(years),
        ],
    )


# --- 1.1.1 heatwave days of infants and adults over 65 (world) ------------------------------------------------------
#
# The vulnerable-populations workbook ("1.1.1.2 exposure of vulnerable populations to heatwaves", F. Tartarini and
# O. Jay) has the same "Data Guidance" sheet as the attributable-days workbook, and a Global sheet in long form: one
# row per age band and year, 1980–2025, with population, total heatwave person-days, total heatwave counts and the two
# per-person values. The method changed from the 2025 workbook (heatwaves of 2 or more days, 1980–2024): a heatwave is
# now 3 or more days, so the two vintages are never joined. The country sheet names places only by name (no ISO3
# code) and leaves some rows short (Aruba 1980 has three cells), so it is not read; nor are the regional sheets.
#
# Checks. Each per-person value must equal total person-days over population (the guidance's own definition, to
# 1 part in 10,000, as the stored values are single-precision). The key finding's four decade averages are rebuilt
# from the same sheet, as total person-days over total population across the ten years, and must round to the
# printed values; and 2025 must be the over-65s' second-highest year, as it says. The averages are a check only:
# they are not published.

VULNERABLE = Input(SOURCE, "heatwave-vulnerable-1-1-1")
VULNERABLE_URL = (
    "https://data.lancetcountdown.org/downloads/2026/1.1.1/52081113e976/"
    "lancet-countdown-2026-1.1.1-vulnerable-populations.xlsx"
)
VULNERABLE_INDICATOR = "1.1.1.2 exposure of vulnerable populations to heatwaves"
VULNERABLE_KEY_FINDING = (
    "Average annual heatwave exposure for infants rose from 5.1 days in 2006–15 to 8.8 days in 2016–25. Similarly, "
    "older adults experienced exposure rising from 7.2 to 11.5 days per person over the same periods, with 2025 "
    "reaching the 2nd highest level on record."
)
VULNERABLE_SHEET = "2026 Report Data_Global"
VULNERABLE_COLUMNS = (
    "age_band",
    "year",
    "population",
    "heatwave_days_total",
    "heatwave_counts_total",
    "heatwave_days_per_person",
    "heatwave_counts_per_person",
)
VULNERABLE_UNITS = {"population": "Number", "heatwave_days_total": "Number", "heatwave_days_per_person": "Number"}
# (dimension value, label, the sheet's age_band)
GROUPS = (("over-65", "Adults over 65", "over_65"), ("infants", "Infants under 1 year old", "under_1"))
# The key finding's decade averages: (group, first year, last year, as printed).
VULNERABLE_FINDING_AVERAGES = (
    ("infants", 2006, 2015, "5.1"),
    ("infants", 2016, 2025, "8.8"),
    ("over-65", 2006, 2015, "7.2"),
    ("over-65", 2016, 2025, "11.5"),
)


def read_vulnerable_guidance(wb: openpyxl.Workbook) -> None:
    """Check the report year, indicator, key finding, citation and the units of the columns read."""
    if HW_GUIDANCE not in wb.sheetnames:
        raise LancetFormatError(f"1.1.1 vulnerable: no {HW_GUIDANCE!r} sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb[HW_GUIDANCE].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = HW_REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"1.1.1 vulnerable: {HW_GUIDANCE} Report is {fields.get('Report')!r}")
    if int(m.group(1)) != REPORT_YEAR:
        raise LancetFormatError(
            f"1.1.1 vulnerable: workbook is from the {m.group(1)} report; {SOURCE} holds the {REPORT_YEAR} report. "
            "A new report is a new registry entry."
        )
    if str(fields.get("Indicator", "")).strip() != VULNERABLE_INDICATOR:
        raise LancetFormatError(
            f"1.1.1 vulnerable: workbook is {fields.get('Indicator')!r}, expected {VULNERABLE_INDICATOR!r}"
        )
    finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if [str(c).strip() for c in finding] != [VULNERABLE_KEY_FINDING]:
        raise LancetFormatError(f"1.1.1 vulnerable: key finding changed to {finding!r}")
    if [str(c).strip() for c in citation] != [CITATION]:
        raise LancetFormatError(f"1.1.1 vulnerable: suggested citation changed to {citation!r}")
    units: dict[str, str] = {}
    for r in rows:
        # Column letter, header, unit, description; the letter column is followed by an empty cell, dropped by
        # _cells, so a described column has four cells.
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z]", r[0].strip()):
            units[str(r[1]).strip()] = str(r[2]).strip()
    for col, unit in VULNERABLE_UNITS.items():
        if units.get(col) != unit:
            raise LancetFormatError(
                f"1.1.1 vulnerable: guidance gives column {col!r} units {units.get(col)!r}, not {unit!r}"
            )


def _vulnerable_rows(wb: openpyxl.Workbook) -> dict[str, dict[int, tuple]]:
    """{group: {year: row}} from the Global sheet, after checking its header, its age bands and its years."""
    if VULNERABLE_SHEET not in wb.sheetnames:
        raise LancetFormatError(f"1.1.1 vulnerable: no sheet {VULNERABLE_SHEET!r} in {wb.sheetnames}")
    rows = list(wb[VULNERABLE_SHEET].iter_rows(values_only=True))
    if not rows or tuple(rows[0]) != VULNERABLE_COLUMNS:
        raise LancetFormatError(
            f"1.1.1 vulnerable: {VULNERABLE_SHEET!r} columns {rows[0] if rows else None} != {VULNERABLE_COLUMNS}"
        )
    band = {b: g for g, _, b in GROUPS}
    out: dict[str, dict[int, tuple]] = {g: {} for g, *_ in GROUPS}
    for r in rows[1:]:
        if all(c is None for c in r):
            continue
        if any(c is None for c in r):
            raise LancetFormatError(f"1.1.1 vulnerable: {VULNERABLE_SHEET!r} row {r} has an empty cell")
        if r[0] not in band:
            raise LancetFormatError(f"1.1.1 vulnerable: unknown age band {r[0]!r}")
        year = r[1]
        if not isinstance(year, int) or isinstance(year, bool) or year in out[band[r[0]]]:
            raise LancetFormatError(f"1.1.1 vulnerable: {r[0]} year {year!r} is not a whole number or is repeated")
        for col, v in zip(VULNERABLE_COLUMNS[2:], r[2:], strict=True):
            if not isinstance(v, int | float) or isinstance(v, bool) or v < 0:
                raise LancetFormatError(f"1.1.1 vulnerable: {r[0]} {year} {col} is {v!r}, not a number of 0 or more")
        out[band[r[0]]][year] = r
    years = sorted(out[GROUPS[0][0]])
    if not years or years != list(range(years[0], years[-1] + 1)) or any(sorted(v) != years for v in out.values()):
        raise LancetFormatError("1.1.1 vulnerable: the age bands' years differ or are not consecutive")
    return out


def _check_vulnerable(by: dict[str, dict[int, tuple]]) -> None:
    i = {c: k for k, c in enumerate(VULNERABLE_COLUMNS)}
    for group, years in by.items():
        for year, r in years.items():
            pop, total, per = r[i["population"]], r[i["heatwave_days_total"]], r[i["heatwave_days_per_person"]]
            if pop <= 0 or abs(total / pop - per) > 1e-4 * max(1.0, per):
                raise LancetFormatError(
                    f"1.1.1 vulnerable: {group} {year} days per person {per} is not total days {total} over "
                    f"population {pop}"
                )
    for group, first, last, stated in VULNERABLE_FINDING_AVERAGES:
        rows = [by[group][y] for y in range(first, last + 1)]
        mean = Decimal(repr(sum(r[i["heatwave_days_total"]] for r in rows))) / Decimal(
            repr(sum(r[i["population"]] for r in rows))
        )
        if mean.quantize(Decimal(stated), rounding=ROUND_HALF_UP) != Decimal(stated):
            raise LancetFormatError(
                f"1.1.1 vulnerable: the key finding's {stated} days for {group} in {first}–{last} does not match "
                f"the sheet ({mean:.3f})"
            )
    older = by["over-65"]
    second = sorted(older, key=lambda y: older[y][i["heatwave_days_per_person"]], reverse=True)[1]
    if second != 2025:
        raise LancetFormatError(f"1.1.1 vulnerable: the over-65s' second-highest year is {second}, not 2025")


def parse_vulnerable(raw: bytes) -> list[Observation]:
    wb = _open(raw)
    read_vulnerable_guidance(wb)
    by = _vulnerable_rows(wb)
    _check_vulnerable(by)
    per = VULNERABLE_COLUMNS.index("heatwave_days_per_person")
    return [
        Observation(entity="WLD", period=f"{year:04d}", value=float(r[per]), dims={"group": group})
        for group, *_ in GROUPS
        for year, r in sorted(by[group].items())
    ]


def _vulnerable(files: dict[str, InputFile]) -> Result:
    obs = parse_vulnerable(files[VULNERABLE.key].path.read_bytes())
    years = sorted({o.period for o in obs})
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"Read the sheet {VULNERABLE_SHEET!r} of the indicator 1.1.1 vulnerable-populations workbook of the "
            f"Lancet Countdown {REPORT_YEAR} report, {years[0]}–{years[-1]}: heatwave_days_per_person for the age "
            "bands over_65 (adults over 65) and under_1 (infants under one year old), published as in the workbook.",
            "Checked that each per-person value is the total heatwave person-days over the population, as the "
            "guidance defines it, and that the key finding's four ten-year averages (total person-days over total "
            "population across the ten years) round to the printed values. Those averages, the totals, the "
            "population, the heatwave counts and the country and regional sheets are not published.",
            "Not joined to the 2025 report's series, which ran 1980–2024 with heatwaves of 2 or more days.",
        ],
    )


def parse_mortality_share(raw: bytes) -> list[Observation]:
    """Pct Climate Change of the Global sheet, one value a year, checked like Factual AN: every cell a number between
    0 and 100. The guidance gives it in % as 100 * (Factual AN - Counterfactual AN) / Factual AN."""
    wb = _open(raw)
    _year, units = read_guidance(wb)
    if units.get("Pct Climate Change") != "%":
        raise LancetFormatError(
            f"1.1.5: guidance gives Pct Climate Change units {units.get('Pct Climate Change')!r}, not '%'"
        )
    deaths = {o.period for o in parse_mortality(raw)}
    rows = list(wb[SHEET].iter_rows(values_only=True))
    obs: list[Observation] = []
    for r in rows[1:]:
        if all(c is None for c in r):
            continue
        year, pct = r[0], r[3]
        if not isinstance(pct, int | float) or isinstance(pct, bool) or not 0 <= pct <= 100:
            raise LancetFormatError(f"1.1.5: Pct Climate Change for {year} is {pct!r}, not a percent")
        obs.append(Observation(entity="WLD", period=f"{year:04d}", value=float(pct)))
    if {o.period for o in obs} != deaths:
        raise LancetFormatError("1.1.5: Pct Climate Change and Factual AN cover different years")
    return obs


def _mortality_share(files: dict[str, InputFile]) -> Result:
    obs = parse_mortality_share(files[MORTALITY.key].path.read_bytes())
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"Read the Pct Climate Change column of the sheet {SHEET!r} of the indicator 1.1.5 workbook of the Lancet "
            f"Countdown {REPORT_YEAR} report, one value a year {obs[0].period}–{obs[-1].period}, published as in the "
            "workbook.",
            "The guidance sheet defines it as 100 × (Factual AN − Counterfactual AN) / Factual AN, in %: the share of "
            "heat-related deaths the producer attributes to climate change, by its model of deaths in the climate "
            "that happened against one without human-caused warming. The counterfactual deaths are not in any sheet, "
            "so they are not published.",
        ],
    )


# --- 1.1.3 potential work hours lost (world by sector; per worker, world and by country) ---------------------------
#
# The 2026 workbook keeps the 2025 columns but renames some ("Empl Popn" and "EmplPopn" for "EmplPop15+" and
# "EmplPop 15+", "TotalSunAgConWHLpp" in the Global sheet), reorders the country sheet's keys (HDI level, WHO region,
# LC group, Year), names its guidance sheet "Data Guidance", and covers 1990–2025 and 194 countries (2025: 1990–2024
# and 219). Its guidance gives no unit for the employment total, so instead of a unit the employment total is checked
# to be the sum of the four sectors' employment, to within the rounding of five whole numbers (2.5 people). Every
# value cell must be a number: the file is pinned by its URL, and it holds no blank or "#DIV/0!" cell, so any such
# cell stops the build until a person reads it. The rows run year by year, not country by country; each country must
# have every year of the Global sheet once. The years from 2020 differ from the 2025 workbook's (2024: 650.7 billion
# hours here, 639.9 there), so the two are never spliced.

WORK = Input(SOURCE, "work-hours-lost-1-1-3")
WORK_URL = (
    "https://data.lancetcountdown.org/downloads/2026/1.1.3/1f88e382720d/"
    "lancet-countdown-2026-1.1.3-working-hours-lost.xlsx"
)
WORK_REPORT = re.compile(r"The (\d{4}) global report of the Lancet Countdown on health and climate change")
WORK_INDICATOR = "Indicator 1.1.3: Change in Labour Capacity"
# Verbatim from the workbook, which ends the sentence without a full stop.
WORK_KEY_FINDING = (
    "In 2025, heat exposure led to the loss of 573 billion potential work hours, the second highest level on record, "
    "and a 35% increase from the 2006-15 annual average"
)
WORK_GLOBAL_SHEET = "2026 Report Data_Global"
WORK_GLOBAL_COLUMNS = (
    "Year",
    "WHL200Serv",
    "WHL300Manuf",
    "WHL400sunAgr",
    "WHL400sunConstr",
    "TotalSunAgCon",
    "Empl Popn",
    "TotalSunAgConWHLpp",
)
WORK_COUNTRY_SHEET = "2026 Report Data_Country"
WORK_COUNTRY_KEYS = ("Country", "ISO3", "HDI Level (2025)", "WHO Region", "LC Group", "Year")
WORK_EMPLOYED = ("EmplServ", " EmplManuf", " EmplAgr", " EmplConstr")
WORK_COUNTRY_COLUMNS = (
    *WORK_COUNTRY_KEYS,
    "TotPopn",
    "Pop 15+",
    *WORK_EMPLOYED,
    "EmplPopn",
    "WHLpp200",
    "WHLpp300",
    "WHLpp400shade",
    "WHLpp400sun",
    "WHL200Serv",
    "WHL300Manuf",
    "WHL400sunAgr",
    "WHL400sunConstr",
    "TotalsunAgCon",
    "TotalSunWHLpp",
)
# (dimension value, label, Global-sheet column, country-sheet column); the guidance table spells the total
# "TotalsunAgCon", as the country sheet does.
WORK_SECTORS = (
    ("total", "All four sectors", "TotalSunAgCon", "TotalsunAgCon"),
    ("services", "Services (indoors or in shade)", "WHL200Serv", "WHL200Serv"),
    ("manufacturing", "Manufacturing (indoors or in shade)", "WHL300Manuf", "WHL300Manuf"),
    ("agriculture", "Agriculture (in the sun)", "WHL400sunAgr", "WHL400sunAgr"),
    ("construction", "Construction (in the sun)", "WHL400sunConstr", "WHL400sunConstr"),
)
WORK_UNITS = {
    **{country: "Hours in 1000s" for *_, country in WORK_SECTORS},
    "TotalSunWHLpp": "Hours",
    **{c.strip(): "Persons" for c in WORK_EMPLOYED},
}
WORK_FINDING_YEAR = 2025
WORK_FINDING_BASE = (2006, 2015)
WORK_FINDING_RISE = "35"
THOUSANDS_PER_BILLION = Decimal(1_000_000)
EMPLOYED_ROUNDING = Decimal("2.5")
"""Five whole numbers of people (four sectors and their total), each rounded by at most half a person."""
WORK_BASIS = (
    "Potential hours lost: wet bulb globe temperature (temperature, humidity and solar radiation) from hourly ERA5 "
    "linked to the metabolic rate of typical work (services 200 W and manufacturing 300 W in shade, agriculture and "
    "construction 400 W in the sun), applied to the people over 15 employed in each sector (ILO modelled estimates). "
    "Each country's split between sectors is applied evenly to every grid cell, so differences within a country are "
    "not captured."
)


def _dec(x: int | float) -> Decimal:
    return Decimal(repr(x)) if isinstance(x, float) else Decimal(x)


def read_work_guidance(wb: openpyxl.Workbook) -> None:
    """Check the report year, indicator, key finding, citation and the units of the columns read."""
    if HW_GUIDANCE not in wb.sheetnames:
        raise LancetFormatError(f"1.1.3: no {HW_GUIDANCE!r} sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb[HW_GUIDANCE].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = WORK_REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"1.1.3: {HW_GUIDANCE} Report is {fields.get('Report')!r}")
    if int(m.group(1)) != REPORT_YEAR:
        raise LancetFormatError(
            f"1.1.3: workbook is from the {m.group(1)} report; {SOURCE} holds the {REPORT_YEAR} report. A new report "
            "is a new registry entry."
        )
    if str(fields.get("Indicator", "")).strip() != WORK_INDICATOR:
        raise LancetFormatError(f"1.1.3: workbook is {fields.get('Indicator')!r}, expected {WORK_INDICATOR!r}")
    finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if [str(c).strip() for c in finding] != [WORK_KEY_FINDING]:
        raise LancetFormatError(f"1.1.3: key finding changed to {finding!r}")
    if [str(c).strip() for c in citation] != [CITATION]:
        raise LancetFormatError(f"1.1.3: suggested citation changed to {citation!r}")
    units: dict[str, str] = {}
    for r in rows:
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z]", r[0].strip()):
            units[str(r[1]).strip()] = str(r[2]).strip()
    for col, unit in WORK_UNITS.items():
        if units.get(col) != unit:
            raise LancetFormatError(f"1.1.3: guidance gives column {col!r} units {units.get(col)!r}, not {unit!r}")


def _work_sheet(wb: openpyxl.Workbook, sheet: str, columns: tuple[str, ...]) -> list[tuple]:
    """The rows of `sheet` under `columns` (extra header cells must be empty, and so must the same cells of every
    row), trailing blank rows dropped; every other cell of `columns` must be a number, except the text keys."""
    if sheet not in wb.sheetnames:
        raise LancetFormatError(f"1.1.3: no sheet {sheet!r} in {wb.sheetnames}")
    rows = list(wb[sheet].iter_rows(values_only=True))
    n = len(columns)
    if not rows or tuple(rows[0][:n]) != columns or any(c is not None for c in rows[0][n:]):
        raise LancetFormatError(f"1.1.3: {sheet!r} columns {rows[0] if rows else None} != expected {columns}")
    body = list(rows[1:])
    while body and all(c is None for c in body[-1]):
        body.pop()
    out = []
    for r in body:
        if any(c is not None for c in r[n:]):
            raise LancetFormatError(f"1.1.3: {sheet!r} row {r} has a value outside the named columns")
        out.append(tuple(r[:n]))
    return out


def _numbers(r: tuple, start: int, sheet: str) -> list[Decimal]:
    vals = []
    for c in r[start:]:
        if not isinstance(c, int | float) or isinstance(c, bool) or c < 0:
            raise LancetFormatError(f"1.1.3: {sheet!r} row {r} has {c!r}, not a number of 0 or more")
        vals.append(_dec(c))
    return vals


def _same(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) <= abs(b) * Decimal("1e-9")


def _check_work_row(where: str, hours: dict[str, Decimal], employed: Decimal, per: Decimal) -> None:
    """The total is the sum of the four sectors, and the value per worker is the total over the people employed."""
    parts = sum((v for k, v in hours.items() if k != "total"), Decimal())
    if not _same(parts, hours["total"]):
        raise LancetFormatError(f"1.1.3: {where} total {hours['total']} thousand hours is not the sum {parts}")
    if employed <= 0:
        raise LancetFormatError(f"1.1.3: {where} has {employed} people employed")
    if not _same(hours["total"] * 1000 / employed, per):
        raise LancetFormatError(
            f"1.1.3: {where} hours per worker {per} != {hours['total']} thousand / {employed} employed"
        )


def _work_world(wb: openpyxl.Workbook) -> dict[int, tuple[dict[str, Decimal], Decimal]]:
    """{year: ({sector: thousand hours}, hours per worker)} from the Global sheet, checked."""
    out: dict[int, tuple[dict[str, Decimal], Decimal]] = {}
    i = {c: k - 1 for k, c in enumerate(WORK_GLOBAL_COLUMNS)}
    for r in _work_sheet(wb, WORK_GLOBAL_SHEET, WORK_GLOBAL_COLUMNS):
        year = r[0]
        if not isinstance(year, int) or isinstance(year, bool) or (out and year != max(out) + 1):
            raise LancetFormatError(f"1.1.3: {WORK_GLOBAL_SHEET!r} Year {year!r} is not the next whole year")
        v = _numbers(r, 1, WORK_GLOBAL_SHEET)
        hours = {s: v[i[col]] for s, _, col, _ in WORK_SECTORS}
        per = v[i["TotalSunAgConWHLpp"]]
        _check_work_row(f"WLD {year}", hours, v[i["Empl Popn"]], per)
        out[year] = (hours, per)
    if not out:
        raise LancetFormatError(f"1.1.3: {WORK_GLOBAL_SHEET!r} has no rows")
    return out


def _check_work_finding(world: dict[int, tuple[dict[str, Decimal], Decimal]]) -> None:
    """The key finding's ranking and rise hold in the Global sheet (its 573 billion is a publisher check)."""
    total = {y: h["total"] for y, (h, _) in world.items()}
    second = sorted(total, key=lambda y: total[y], reverse=True)[1]
    if second != WORK_FINDING_YEAR:
        raise LancetFormatError(f"1.1.3: the second-highest year is {second}, not {WORK_FINDING_YEAR}")
    first, last = WORK_FINDING_BASE
    base = sum(total[y] for y in range(first, last + 1)) / (last - first + 1)
    rise = ((total[WORK_FINDING_YEAR] / base - 1) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    if rise != Decimal(WORK_FINDING_RISE):
        raise LancetFormatError(f"1.1.3: {WORK_FINDING_YEAR} is {rise}% above the {first}–{last} average, not 35%")


def parse_work(raw: bytes) -> tuple[dict[int, tuple[dict[str, Decimal], Decimal]], list[Observation]]:
    """(the world's checked rows by year, each country's hours lost per worker). Every country has every year of
    the Global sheet."""
    wb = _open(raw)
    read_work_guidance(wb)
    world = _work_world(wb)
    _check_work_finding(world)
    n = len(WORK_COUNTRY_KEYS)
    i = {c: k - n for k, c in enumerate(WORK_COUNTRY_COLUMNS)}
    seen: dict[str, str] = {}
    years: dict[str, set[int]] = {}
    obs: list[Observation] = []
    for r in _work_sheet(wb, WORK_COUNTRY_SHEET, WORK_COUNTRY_COLUMNS):
        iso, year = r[1], r[5]
        if not isinstance(iso, str) or not isinstance(year, int) or isinstance(year, bool):
            raise LancetFormatError(f"1.1.3: {WORK_COUNTRY_SHEET!r} row {r} has no ISO3 code or whole-number Year")
        if iso not in seen:
            seen[iso] = geo.resolve(iso, "iso3")
            years[iso] = set()
        if year in years[iso]:
            raise LancetFormatError(f"1.1.3: {WORK_COUNTRY_SHEET!r} has two rows for {iso} {year}")
        years[iso].add(year)
        v = _numbers(r, n, WORK_COUNTRY_SHEET)
        employed, parts = v[i["EmplPopn"]], sum((v[i[c]] for c in WORK_EMPLOYED), Decimal())
        # Each of the five counts is a whole number of people, so the sum may differ by their rounding (2.5 at most).
        if abs(parts - employed) > EMPLOYED_ROUNDING:
            raise LancetFormatError(f"1.1.3: {iso} {year} EmplPopn {employed} is not the sum of the sectors {parts}")
        per = v[i["TotalSunWHLpp"]]
        _check_work_row(f"{iso} {year}", {s: v[i[col]] for s, *_, col in WORK_SECTORS}, employed, per)
        obs.append(Observation(entity=seen[iso], period=f"{year:04d}", value=float(per)))
    if len(set(seen.values())) != len(seen):
        raise LancetFormatError(f"1.1.3: two ISO3 codes of {WORK_COUNTRY_SHEET!r} name the same entity")
    for iso, ys in years.items():
        if ys != set(world):
            raise LancetFormatError(
                f"1.1.3: {iso} has {len(ys)} years, not the Global sheet's {min(world)}–{max(world)}"
            )
    obs.sort(key=lambda o: (o.entity, o.period))
    return world, obs


def _work_hours(files: dict[str, InputFile]) -> Result:
    world, _ = parse_work(files[WORK.key].path.read_bytes())
    obs = [
        Observation(entity="WLD", period=f"{y:04d}", value=float(h[s] / THOUSANDS_PER_BILLION), dims={"sector": s})
        for s, *_ in WORK_SECTORS
        for y, (h, _per) in sorted(world.items())
    ]
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"Read the sheet {WORK_GLOBAL_SHEET!r} of the indicator 1.1.3 workbook of the Lancet Countdown "
            f"{REPORT_YEAR} report, {min(world)}–{max(world)}: potential work hours lost in services (WHL200Serv), "
            "manufacturing (WHL300Manuf), agriculture (WHL400sunAgr), construction (WHL400sunConstr) and in total "
            "(TotalSunAgCon), in thousands of hours as the guidance sheet states.",
            "Checked that the total equals the sum of the four sectors and that hours per worker equal the total over "
            "the people employed, in every year (to one part in a billion), and that the key finding's ranking (2025 "
            "the second-highest year) and rise (35% above the 2006–15 average) hold in the sheet.",
            "Divided every value by one million to give billions of hours (exact decimal arithmetic on the values as "
            "stored in the workbook).",
            "Not joined to the 2025 report's series (1990–2024), whose values from 2020 differ (2024: 639.9 billion "
            "hours there, 650.7 here).",
        ],
        changes="work hours lost converted from thousands of hours to billions of hours.",
    )


def _work_per_worker(files: dict[str, InputFile]) -> Result:
    world, countries = parse_work(files[WORK.key].path.read_bytes())
    obs = [Observation(entity="WLD", period=f"{y:04d}", value=float(per)) for y, (_h, per) in sorted(world.items())]
    n = len({o.entity for o in countries})
    return Result(
        observations=obs + countries,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=[
            f"Read mean potential work hours lost per worker (in hours, as the guidance sheet states) from the sheets "
            f"{WORK_GLOBAL_SHEET!r} (TotalSunAgConWHLpp, the world) and {WORK_COUNTRY_SHEET!r} (TotalSunWHLpp, {n} "
            f"countries and territories by ISO3 code) of the indicator 1.1.3 workbook of the Lancet Countdown "
            f"{REPORT_YEAR} report, {min(world)}–{max(world)}, published as in the workbook.",
            "Mapped each ISO3 code to the site's entity of that code (pipeline/geo/entities.csv); every code is in it.",
            "Checked in every row that the people employed (EmplPopn) are the sum of the four sectors' employment, "
            "that total hours lost are the sum of the four sectors, and that the value per worker is the total over "
            "the people employed; every country has every year.",
            "Not joined to the 2025 report's series (219 countries, 1990–2024).",
        ],
    )


def transforms(paths: Paths) -> list[Transform]:
    here = Path(__file__)
    return [
        Transform(
            spec=Spec(
                id="heat.lancet-2026.deaths-global",
                title="Heat-related deaths, world",
                description="Deaths attributable to heat each year worldwide, 2006–2023, as estimated by the Lancet "
                "Countdown's 2026 report (indicator 1.1.5). The numbers are modelled from temperature–mortality "
                "relationships, not counted, and count heat of any cause.",
                kind="series",
                unit=Unit(code="deaths", label="deaths", short="deaths"),
                display=Display(decimals=0),
                scope=Scope(
                    geography="World",
                    basis="Modelled from the association between temperature and mortality, with the exposure-"
                    "response function held constant over time (the workbook says this may overestimate deaths in "
                    "later years, since it does not capture acclimation or adaptation) and annual average mortality "
                    "rates. Inputs include ERA5 temperatures, UN population data, the World Mortality Dataset and the "
                    "Global Burden of Disease Study 2021.",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
            ),
            inputs=(MORTALITY,),
            run=_mortality,
            module_file=here,
            validation=Validation(min_rows=18, value_range=(1.0, 5_000_000.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2023",
                    # Printed "710,000": two significant digits, so the tolerance is ±5,000.
                    stated="71E4",
                    quote=KEY_FINDING,
                    url=MORTALITY_URL,
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.heatwave-days-global",
                title="Heatwave days per person, observed and attributable to climate change, world",
                description="Heatwave days that people were exposed to on average each year worldwide, 2006–2025: as "
                "observed, as expected in a modelled climate without human-caused warming, and those attributable to "
                "climate change, from the Lancet Countdown's 2026 report (indicator 1.1.1).",
                kind="series",
                unit=Unit(code="days", label="days per person", short="days"),
                display=Display(decimals=1),
                dimensions=(
                    Dimension(
                        id="scenario",
                        label="Scenario",
                        values=[DimensionValue(id=s, label=label) for s, label, _ in HW_SCENARIOS],
                    ),
                ),
                scope=Scope(geography="World", basis=HW_BASIS),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("scenario", "attributable"),),
            ),
            inputs=(HEATWAVE,),
            run=_heatwave_world,
            module_file=here,
            validation=Validation(min_rows=3 * 20, value_range=(0.0, 366.0)),
            checks=tuple(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2025",
                    # "83% (11.3 of 13.5)": the days attributable and the days observed in 2025.
                    stated=stated,
                    quote=HW_KEY_FINDING,
                    url=HEATWAVE_URL,
                    dims=(("scenario", scenario),),
                )
                for scenario, stated in (("attributable", "11.3"), ("observed", "13.5"))
            ),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.heatwave-days-countries",
                title="Heatwave days per person, observed and attributable to climate change, world and by country",
                description="Heatwave days that people were exposed to on average each year, 2006–2025, in the world "
                "and in each of 220 countries and territories: as observed, as expected in a modelled climate without "
                "human-caused warming, and those attributable to climate change, from the Lancet Countdown's 2026 "
                "report (indicator 1.1.1). Estimates for smaller areas are more uncertain, as the producer notes.",
                kind="series",
                unit=Unit(code="days", label="days per person", short="days"),
                display=Display(decimals=1),
                dimensions=(
                    Dimension(
                        id="scenario",
                        label="Scenario",
                        values=[DimensionValue(id=s, label=label) for s, label, _ in HW_SCENARIOS],
                    ),
                ),
                scope=Scope(
                    geography="World, and countries and territories as the producer draws them (UN territories)",
                    basis=HW_BASIS + " Each country's value is its people's average.",
                ),
                geo_coverage="mixed",
                headline_entity="WLD",
                headline_dims=(("scenario", "attributable"),),
            ),
            inputs=(HEATWAVE,),
            run=_heatwave_countries,
            module_file=here,
            validation=Validation(min_rows=3 * 20 * 200, value_range=(0.0, 366.0)),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.heatwave-days-vulnerable",
                title="Heatwave days per person for adults over 65 and infants, world",
                description="Heatwave days that adults over 65 and infants under one year old were exposed to on "
                "average each year worldwide, 1980–2025, from the Lancet Countdown's 2026 report (indicator 1.1.1, "
                "vulnerable populations). These are heatwaves of any cause as observed in ERA5-Land; the days are "
                "not attributed to climate change.",
                kind="series",
                unit=Unit(code="days", label="days per person", short="days"),
                display=Display(decimals=1),
                dimensions=(
                    Dimension(
                        id="group",
                        label="Group",
                        values=[DimensionValue(id=g, label=label) for g, label, _ in GROUPS],
                    ),
                ),
                scope=Scope(
                    geography="World",
                    basis="A heatwave is at least three consecutive days when both the minimum and the maximum "
                    "temperature exceed the local 1986–2005 95th percentile. Each value is the group's heatwave "
                    "person-days over its population, from ERA5-Land temperatures and gridded demographic data (the "
                    "Lancet Countdown's hybrid data for 1980–2000, WorldPop age structure from 2000). The change of "
                    "demographic source may make values before and after 2000 less comparable.",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("group", "over-65"),),
            ),
            inputs=(VULNERABLE,),
            run=_vulnerable,
            module_file=here,
            validation=Validation(min_rows=2 * 46, value_range=(0.0, 366.0)),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.deaths-climate-share",
                title="Share of heat-related deaths attributed to climate change, world",
                description="The percent of heat-related deaths each year worldwide, 2006–2023, that the Lancet "
                "Countdown's 2026 report (indicator 1.1.5) attributes to human-caused climate change: its modelled "
                "deaths in the climate that happened, less those it models for a climate without the warming, over "
                "the first.",
                kind="series",
                unit=Unit(code="percent", label="percent", short="%"),
                display=Display(decimals=1),
                scope=Scope(
                    geography="World",
                    basis="Modelled, as for the deaths themselves (temperature–mortality relationships held constant "
                    "over time), for the observed climate and a counterfactual one without human-caused warming. "
                    "The producer's own attribution.",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
            ),
            inputs=(MORTALITY,),
            run=_mortality_share,
            module_file=here,
            validation=Validation(min_rows=18, value_range=(0.0, 100.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2023",
                    stated="71.5",
                    quote=KEY_FINDING,
                    url=MORTALITY_URL,
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.labour-hours-global",
                title="Potential work hours lost to heat, world",
                description="Working hours that heat stress could have cost each year worldwide, 1990–2025, in "
                "services, manufacturing, agriculture and construction, as estimated by the Lancet Countdown's 2026 "
                "report (indicator 1.1.3). Heat of any cause: the hours are not attributed to climate change.",
                kind="series",
                unit=Unit(code="bn-hours", label="billion hours", short="bn hours"),
                display=Display(decimals=1),
                dimensions=(
                    Dimension(
                        id="sector",
                        label="Sector",
                        values=[DimensionValue(id=s, label=label) for s, label, *_ in WORK_SECTORS],
                    ),
                ),
                scope=Scope(geography="World", basis=WORK_BASIS),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("sector", "total"),),
            ),
            inputs=(WORK,),
            run=_work_hours,
            module_file=here,
            validation=Validation(min_rows=5 * 36, value_range=(0.0, 5000.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2025",
                    stated="573",
                    quote=WORK_KEY_FINDING,
                    url=WORK_URL,
                    dims=(("sector", "total"),),
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="heat.lancet-2026.labour-hours-per-worker",
                title="Potential work hours lost to heat per worker, world and by country",
                description="Working hours that heat stress could have cost each worker on average each year, "
                "1990–2025, in the world and in each of 194 countries and territories, across services, "
                "manufacturing, agriculture and construction, as estimated by the Lancet Countdown's 2026 report "
                "(indicator 1.1.3). Heat of any cause: the hours are not attributed to climate change.",
                kind="series",
                unit=Unit(code="hours", label="hours per worker", short="hours"),
                display=Display(decimals=1),
                scope=Scope(
                    geography="World, and countries and territories as the producer draws them (UN territories)",
                    basis=WORK_BASIS + " Divided by the people employed in the four sectors.",
                ),
                geo_coverage="mixed",
                headline_entity="WLD",
            ),
            inputs=(WORK,),
            run=_work_per_worker,
            module_file=here,
            validation=Validation(min_rows=36 * 190, value_range=(0.0, 3000.0)),
        ),
    ]
