"""Lancet Countdown 2026 report, world values: heat-related deaths (indicator 1.1.5).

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

Values. Factual AN (deaths attributable to heat in the climate that happened) is published as in the Global sheet.
Left out: Factual AF (the share of all deaths) and Pct Climate Change (the share of heat deaths the producer
attributes to climate change), and the regional sheets. The guidance table also describes Counterfactual AF and AN
columns that no sheet holds, so the counterfactual deaths are not published either.
"""

from __future__ import annotations

import re
from pathlib import Path

import openpyxl

from envdash.models import Display, Observation, Scope, Unit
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
            "AF), the share attributed to climate change (Pct Climate Change) and the regional sheets are not "
            "published here.",
            "Not joined to the 2025 report's series, which ran 1990–2021 on an earlier method: the years both cover "
            "differ (2021: 558,304 in the 2025 workbook, 389,402 in this one).",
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
    ]
