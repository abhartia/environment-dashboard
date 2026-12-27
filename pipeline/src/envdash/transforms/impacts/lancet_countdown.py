"""Lancet Countdown 2025 report, world values: deaths from wildfire smoke (1.2.1), the share of land in extreme drought
(1.2.2) and extreme precipitation events over land (1.2.3).

Heat-related deaths (1.1.5) were read from this report until 2026-11-29. They now come from the 2026 report
(lancet_countdown_2026.py, heat.lancet-2026.deaths-global). Its method changed: it covers 2006–2023 where the 2025
report covered 1990–2021, and the two give different values for the years both cover. Because the vintages are never
spliced, the 2025 indicator was retired rather than kept beside the 2026 one. Attributable heatwave days (1.1.1) were
read from this report until 2026-12-06, for 2020–2024; the 2026 report gives 2006–2025 on another definition (3 or more
days, another counterfactual), so they too moved to lancet_countdown_2026.py and the 2025 ones were retired. The
heatwave days of infants and adults over 65 (1.1.1, vulnerable populations, 1980–2024) followed on 2026-12-13 (2026:
1980–2025, heatwaves of 3 or more days). Potential work hours lost to heat (1.1.3, world by sector and per worker by
country, 1990–2024) followed on 2026-12-20 (2026: 1990–2025, 194 countries, values from 2020 revised), and deaths from
outdoor air pollution (3.2.1, 2007–2022) on 2026-12-27 (lancet_countdown_2026_air.py: 2001–2023, with countries).

Inputs: the indicator workbooks of source lancet-countdown-2025. Each has a DATA GUIDANCE sheet (report, indicator,
the report's key finding, column units, licence and suggested citation) and one sheet per geography; the Global sheet
is read (1.2.3 has two global sheets; only its event counts are read).

Vintage. The guidance sheet names the report ("The 2025 report of the Lancet Countdown on health and climate
change"). The vintage is "<year> report". A report year other than REPORT_YEAR stops the build: each report is its
own registry entry (indicator methods change between reports, so vintages are never spliced). The suggested
citation printed in the workbook must equal the registry's citation text, and the report's publication date is
read from it ("published online Oct 29").

Units. Each value column's unit is read from the guidance sheet's column table and must be what this module assumes:
Mortality (1.2.1) deaths; the drought shares "%"; the 1.2.3 event count "Count". A changed unit, column header or
sheet layout stops the build until a person re-reads the workbook.

Values. Deaths, drought shares and event counts are published as in the Global sheets; no missing value is filled.
Identities of the files are checked rather than assumed: the land share with at least one month of
extreme drought is never below the share with three months, nor that below six.

Left out, with the reason. 1.2.2's 12-month drought share reads NA in 15 of its 74 years, so it is not published.
1.2.3's land-share sheet is not published: its rolling windows are
irregular (nine or ten years, the latest "2015-2023" where the key finding says 2015–24) and its "%" columns hold
fractions.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import openpyxl

from envdash.models import Dimension, DimensionValue, Display, Observation, Scope, Unit
from envdash.paths import Paths
from envdash.transform import Input, InputFile, PublisherCheck, Result, Spec, Transform, Validation

SOURCE = "lancet-countdown-2025"
REPORT_YEAR = 2025
VINTAGE = f"{REPORT_YEAR} report"
SMOKE = Input(SOURCE, "wildfire-smoke-deaths-1-2-1")
DROUGHT = Input(SOURCE, "drought-land-share-1-2-2")
RAIN = Input(SOURCE, "extreme-precipitation-1-2-3")

REPORT = re.compile(r"The (\d{4}) report of the Lancet Countdown on health and climate change")
CITATION = (
    "Romanello M, Walawender M, Hsu S-C, et al. The 2025 report of the Lancet Countdown on health and climate "
    "change. Lancet 2025; published online Oct 29. https://doi.org/10.1016/S0140-6736(25)01919-1."
)
PUBLISHED_ONLINE = re.compile(r"Lancet (\d{4}); published online ([A-Z][a-z]{2} \d{1,2})\.")


class LancetFormatError(ValueError):
    pass


# --- reading the workbooks ----------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Guidance:
    report_year: int
    indicator: str
    key_finding: str
    citation: str
    published: date
    units: dict[str, str]
    """Column header (as printed in the guidance table, stripped) -> its Units cell."""


def _cells(row: tuple) -> list:
    return [c for c in row if c is not None and not (isinstance(c, str) and not c.strip())]


def _after(rows: list[list], heading: str) -> list:
    for i, r in enumerate(rows):
        if r and isinstance(r[0], str) and r[0].strip() == heading:
            for nxt in rows[i + 1 :]:
                if nxt:
                    return nxt
    raise LancetFormatError(f"DATA GUIDANCE has no {heading!r} section")


def read_guidance(wb: openpyxl.Workbook) -> Guidance:
    if "DATA GUIDANCE" not in wb.sheetnames:
        raise LancetFormatError(f"no DATA GUIDANCE sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb["DATA GUIDANCE"].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"DATA GUIDANCE Report is {fields.get('Report')!r}; expected {REPORT.pattern!r}")
    key_finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if len(key_finding) != 1 or len(citation) != 1:
        raise LancetFormatError("DATA GUIDANCE key finding and suggested citation should each be one cell")
    cite = str(citation[0]).strip()
    pm = PUBLISHED_ONLINE.search(cite)
    if not pm:
        raise LancetFormatError(f"cannot read the publication date from the suggested citation {cite!r}")
    published = datetime.strptime(f"{pm.group(2)} {pm.group(1)}", "%b %d %Y").date()
    units: dict[str, str] = {}
    for r in rows:
        # A column letter, or a range of them ("H-K", "L - O" in the 3.2.1 guidance).
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z](\s*-\s*[A-Z])?", r[0].strip()):
            units[str(r[1]).strip()] = str(r[2]).strip()
    return Guidance(
        report_year=int(m.group(1)),
        indicator=str(fields.get("Indicator", "")).strip(),
        key_finding=str(key_finding[0]).strip(),
        citation=cite,
        published=published,
        units=units,
    )


def _open(raw: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)


def _check_guidance(g: Guidance, indicator: str, units: dict[str, str], name: str) -> None:
    if g.report_year != REPORT_YEAR:
        raise LancetFormatError(
            f"{name}: workbook is from the {g.report_year} report; {SOURCE} holds the {REPORT_YEAR} report. A new "
            "report is a new registry entry."
        )
    if g.citation != CITATION:
        raise LancetFormatError(f"{name}: suggested citation changed to {g.citation!r}")
    if g.indicator != indicator:
        raise LancetFormatError(f"{name}: workbook is {g.indicator!r}, expected {indicator!r}")
    for col, unit in units.items():
        if g.units.get(col) != unit:
            raise LancetFormatError(f"{name}: guidance gives column {col!r} units {g.units.get(col)!r}, not {unit!r}")


def read_table(wb: openpyxl.Workbook, sheet: str, columns: tuple[str, ...], name: str) -> list[tuple]:
    if sheet not in wb.sheetnames:
        raise LancetFormatError(f"{name}: no sheet {sheet!r} in {wb.sheetnames}")
    rows = list(wb[sheet].iter_rows(values_only=True))
    if not rows or tuple(rows[0]) != columns:
        raise LancetFormatError(f"{name}: {sheet!r} columns {rows[0] if rows else None} != expected {columns}")
    out = []
    for r in rows[1:]:
        if any(c is None for c in r):
            raise LancetFormatError(f"{name}: {sheet!r} row {r} has an empty cell")
        if not isinstance(r[0], int) or isinstance(r[0], bool):
            raise LancetFormatError(f"{name}: {sheet!r} Year {r[0]!r} is not a whole number")
        if any(not isinstance(c, int | float) or isinstance(c, bool) for c in r[1:]):
            raise LancetFormatError(f"{name}: {sheet!r} row {r} has a non-numeric value")
        out.append(tuple(r))
    years = [r[0] for r in out]
    if years != sorted(set(years)):
        raise LancetFormatError(f"{name}: {sheet!r} years are not unique and increasing")
    return out


def dec(x: int | float) -> Decimal:
    """The number as stored in the workbook (shortest repr of the double), as an exact decimal."""
    return Decimal(repr(x)) if isinstance(x, float) else Decimal(x)


# --- 1.2.1 deaths from wildfire smoke -----------------------------------------------------------------------------

SMOKE_SHEET = "2025 Report Data_Global"
SMOKE_COLUMNS = ("Year", "Mortality")
SMOKE_URL = (
    "https://lancetcountdown.org/wp-content/uploads/2025/10/"
    "Indicator-1.2.1_Mortality_Data-Download_2025-Lancet-Countdown-Report-1.xlsx"
)
SMOKE_KEY_FINDING = (
    "Deaths from wildfire-derived PM2.5 air pollution reached a record-high 154,000 in 2024, up by 36% from the "
    "2003-2012 average."
)


def parse_smoke(raw: bytes) -> tuple[list[Observation], Guidance]:
    wb = _open(raw)
    g = read_guidance(wb)
    _check_guidance(g, "Indicator 1.2.1: Fire smoke", {"Mortality": "Deaths"}, "1.2.1")
    rows = read_table(wb, SMOKE_SHEET, SMOKE_COLUMNS, "1.2.1")
    return [Observation(entity="WLD", period=f"{year:04d}", value=float(v)) for year, v in rows], g


def _smoke(files: dict[str, InputFile]) -> Result:
    obs, g = parse_smoke(files[SMOKE.key].path.read_bytes())
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(g.report_year),
        date_published=g.published.isoformat(),
        steps=[
            f"Read the Mortality column (deaths due to fire-originated PM2.5) of the sheet {SMOKE_SHEET!r} of the "
            f"indicator 1.2.1 (fire smoke, mortality) workbook of the Lancet Countdown {g.report_year} report, one "
            f"value a year {obs[0].period}–{obs[-1].period}. Values are published as in the workbook (modelled "
            "deaths, not whole numbers).",
        ],
    )


# --- 1.2.2 share of land in extreme drought -----------------------------------------------------------------------

DROUGHT_SHEET = "2025 Report Data_Global"
DROUGHT_COLUMNS = ("Year", "Months", "Percent_in_drought")
# (dimension value = the sheet's Months key, label, column header of the same share in the guidance table)
DURATIONS = (
    ("1m", "At least 1 month", "perc_area_1m"),
    ("3m", "At least 3 months", "perc_area_3m"),
    ("6m", "At least 6 months", "perc_area_6m"),
)
LEFT_OUT_DURATION = "12m"
"""In the Global sheet but NA in 15 of its 74 years (and in no column of the guidance table): not published."""
DROUGHT_URL = (
    "https://lancetcountdown.org/wp-content/uploads/2025/10/"
    "Indicator-1.2.2_Data-Download_2025-Lancet-Countdown-Report.xlsx"
)
DROUGHT_KEY_FINDING = (
    "The percentage of the global land area affected by at least one month of extreme drought reached a "
    "record-breaking 60.7% in 2024, 299% above the 1951-1960 average"
)


def parse_drought(raw: bytes) -> tuple[list[Observation], Guidance]:
    wb = _open(raw)
    g = read_guidance(wb)
    _check_guidance(g, "1.2.2: drought", {guide: "%" for *_, guide in DURATIONS}, "1.2.2")
    if DROUGHT_SHEET not in wb.sheetnames:
        raise LancetFormatError(f"1.2.2: no sheet {DROUGHT_SHEET!r} in {wb.sheetnames}")
    rows = list(wb[DROUGHT_SHEET].iter_rows(values_only=True))
    if not rows or tuple(rows[0]) != DROUGHT_COLUMNS:
        raise LancetFormatError(f"1.2.2: {DROUGHT_SHEET!r} columns {rows[0] if rows else None} != {DROUGHT_COLUMNS}")
    keys = [k for k, *_ in DURATIONS]
    months_of: dict[int, list[str]] = {}
    shares: dict[int, dict[str, Decimal]] = {}
    for year, months, value in rows[1:]:
        if not isinstance(year, int) or isinstance(year, bool):
            raise LancetFormatError(f"1.2.2: Year {year!r} is not a whole number")
        months_of.setdefault(year, []).append(months)
        if months == LEFT_OUT_DURATION:
            continue
        if months not in keys:
            raise LancetFormatError(f"1.2.2: {year} has Months {months!r}, not one of {[*keys, LEFT_OUT_DURATION]}")
        if not isinstance(value, int | float) or isinstance(value, bool):
            raise LancetFormatError(f"1.2.2: {year} {months} is {value!r}, not a number")
        shares.setdefault(year, {})[months] = dec(value)
    years = list(months_of)
    if years != sorted(years):
        raise LancetFormatError("1.2.2: years are not increasing")
    for year in years:
        if sorted(months_of[year]) != sorted([*keys, LEFT_OUT_DURATION]):
            raise LancetFormatError(f"1.2.2: {year} has Months {months_of[year]}, not each of 1m, 3m, 6m, 12m once")
        s = shares[year]
        if not s["1m"] >= s["3m"] >= s["6m"]:
            raise LancetFormatError(f"1.2.2: {year} shares do not fall with duration: {s}")
    obs = [
        Observation(entity="WLD", period=f"{year:04d}", value=float(shares[year][k]), dims={"months": k})
        for k in keys
        for year in years
    ]
    return obs, g


def _drought(files: dict[str, InputFile]) -> Result:
    obs, g = parse_drought(files[DROUGHT.key].path.read_bytes())
    years = sorted({o.period for o in obs})
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(g.report_year),
        date_published=g.published.isoformat(),
        steps=[
            f"Read the sheet {DROUGHT_SHEET!r} of the indicator 1.2.2 (drought) workbook of the Lancet Countdown "
            f"{g.report_year} report, {years[0]}–{years[-1]}: the percent of the world's land area with at least 1, "
            "3 and 6 months of extreme drought in each year (Percent_in_drought by Months), published as in the "
            "workbook.",
            "Checked that every year has each duration once and that the share falls (or stays level) as the "
            "duration lengthens. The 12-month share is not published: it reads NA in 15 of the 74 years.",
        ],
    )


# --- 1.2.3 extreme precipitation events ---------------------------------------------------------------------------

RAIN_SHEET = "2025 Report Data_Event_Global"
RAIN_COLUMNS = ("Year", "Avg count extreme events")
RAIN_PERIODS = ((1961, 1990), (1995, 2024))
"""The baseline and recent 30-year periods the guidance sheet says the event counts cover; 1991–1994 have no row."""
RAIN_URL = (
    "https://lancetcountdown.org/wp-content/uploads/2025/10/"
    "Indicator-1.2.3_Data-Download_2025-Lancet-Countdown-Report-1.xlsx"
)
RAIN_QUOTE = "in 2024 the average annual number of >99th-percentile events per 79 km² reached a record high of five"
"""The second half of the workbook's key finding; the first half is about the land-share sheet, not published."""


def parse_rain(raw: bytes) -> tuple[list[Observation], Guidance]:
    wb = _open(raw)
    g = read_guidance(wb)
    _check_guidance(g, "1.2.3 Extreme Precipitation", {"Avg count extreme events": "Count"}, "1.2.3")
    rows = read_table(wb, RAIN_SHEET, RAIN_COLUMNS, "1.2.3")
    expected = [y for first, last in RAIN_PERIODS for y in range(first, last + 1)]
    if [r[0] for r in rows] != expected:
        raise LancetFormatError(f"1.2.3: {RAIN_SHEET!r} years are not exactly {RAIN_PERIODS}")
    return [Observation(entity="WLD", period=f"{year:04d}", value=float(v)) for year, v in rows], g


def _rain(files: dict[str, InputFile]) -> Result:
    obs, g = parse_rain(files[RAIN.key].path.read_bytes())
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(g.report_year),
        date_published=g.published.isoformat(),
        steps=[
            f"Read the column 'Avg count extreme events' of the sheet {RAIN_SHEET!r} of the indicator 1.2.3 "
            f"(extreme precipitation) workbook of the Lancet Countdown {g.report_year} report: the land-area-weighted "
            "average count of daily precipitation events above the 1961–1990 99th percentile, for each year of "
            "1961–1990 and 1995–2024, published as in the workbook.",
            "The workbook has no values for 1991–1994, and none are published. The sheet of land shares with more or "
            "fewer events is not published (irregular nine- or ten-year windows, values stored as fractions under a "
            "'%' heading).",
        ],
    )


# --- transforms ---------------------------------------------------------------------------------------------------


def transforms(paths: Paths) -> list[Transform]:
    here = Path(__file__)
    return [
        Transform(
            spec=Spec(
                id="smoke.lancet-2025.wildfire-deaths",
                title="Deaths from wildfire smoke, world",
                description="Deaths each year worldwide from breathing fine particles (PM2.5) in the smoke of "
                "fires, 2003–2024, as modelled by the Lancet Countdown (indicator 1.2.1). It counts all fire "
                "smoke: the share caused by climate change is not attributed.",
                kind="series",
                unit=Unit(code="deaths", label="deaths", short="deaths"),
                display=Display(decimals=0),
                scope=Scope(
                    geography="World",
                    basis="Modelled, not counted: daily fire PM2.5 from the SILAM chemistry transport model driven "
                    "by MODIS fire radiative power (a fire hidden by cloud, or too small, is missed), and deaths from "
                    "the FUSION exposure–response model as the difference between results with and without fires "
                    "(code by A. Pozzer), with Global Burden of Disease baseline mortality and GPWv4 population.",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
            ),
            inputs=(SMOKE,),
            run=_smoke,
            module_file=here,
            validation=Validation(min_rows=22, value_range=(1.0, 1_000_000.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2024",
                    # Printed "154,000": written in deaths with its three significant digits, so the tolerance is
                    # half the last printed digit (±500), as for any stated value.
                    stated="154E3",
                    quote=SMOKE_KEY_FINDING,
                    url=SMOKE_URL,
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="drought.lancet-2025.land-share",
                title="Share of land in extreme drought, world",
                description="Percent of the world's land with at least one, three or six months of extreme "
                "meteorological drought in each year, 1951–2024, estimated by the Lancet Countdown (indicator "
                "1.2.2) from a drought index (SPEI-6, against 1986–2005). The index weighs precipitation against "
                "the evaporative demand of the air, so warmer air itself pushes it towards drought. It is not "
                "drought caused by climate change, and it does not measure water or crop shortages or the people "
                "affected.",
                kind="series",
                unit=Unit(code="percent", label="percent of land area", short="%"),
                display=Display(decimals=1),
                dimensions=(
                    Dimension(
                        id="months",
                        label="Months of extreme drought in the year",
                        values=[DimensionValue(id=k, label=label) for k, label, _ in DURATIONS],
                    ),
                ),
                scope=Scope(
                    geography="World land",
                    basis="Extreme meteorological drought by the 6-month Standardised Precipitation-"
                    "Evapotranspiration Index (SPEI, CSIC; the workbook does not name the version), an estimated "
                    "index from gridded station data, compared with its 1986–2005 baseline. Meteorological drought "
                    "only: the producer notes that it does not capture hydrological or agricultural drought, nor "
                    "the population living in, or depending on, drought-affected areas. The 12-month share is not "
                    "published (NA in 15 of 74 years).",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("months", "1m"),),
            ),
            inputs=(DROUGHT,),
            run=_drought,
            module_file=here,
            validation=Validation(min_rows=3 * 74, value_range=(0.0, 100.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2024",
                    stated="60.7",
                    quote=DROUGHT_KEY_FINDING,
                    url=DROUGHT_URL,
                    dims=(("months", "1m"),),
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="rain.lancet-2025.extreme-events",
                title="Days of extreme rainfall per year over land, world",
                description="Average number of days a year on which daily precipitation at a place on land "
                "exceeded its local 1961–1990 99th percentile, for each year of 1961–1990 and 1995–2024, from the "
                "Lancet Countdown (indicator 1.2.3) using the ERA5-Land reanalysis. It counts days of heavy "
                "rainfall, not floods, and is not attributed to climate change. The workbook has no values for "
                "1991–1994.",
                kind="series",
                unit=Unit(
                    code="days",
                    label="days per year above the local 1961–1990 99th percentile of daily precipitation, average "
                    "over land",
                    short="days",
                ),
                display=Display(decimals=2),
                scope=Scope(
                    geography="World land",
                    basis="Daily precipitation from the ERA5-Land reanalysis (grid cells of about 79 square "
                    "kilometres), which does not directly assimilate rain-gauge data. An event is a day above the "
                    "cell's 1961–1990 99th percentile; counts are averaged over land, weighted by area. The producer "
                    "publishes only the baseline years 1961–1990 and the 30 recent years 1995–2024.",
                ),
                geo_coverage="global-only",
                headline_entity="WLD",
            ),
            inputs=(RAIN,),
            run=_rain,
            module_file=here,
            validation=Validation(min_rows=60, value_range=(0.0, 366.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2024",
                    stated="5",  # printed as the word "five"
                    quote=RAIN_QUOTE,
                    url=RAIN_URL,
                ),
            ),
        ),
    ]
