"""Lancet Countdown 2026 report: deaths from outdoor fine-particle air pollution by emitting sector and fuel, world, and
deaths per 100,000 people from burning coal, oil and gas, world and by country (indicator 3.2.1).

Input: the 3.2.1 workbook of source lancet-countdown-2026 (sheets DATA GUIDANCE, Global, Countries and HDI Level). The
Global and Countries sheets have two header rows, a row per year (and place) and sector, and four columns of deaths:
coal, liquids and gas, biomass and other sources. It replaces the 2025 report's workbook (2007–2022, no country sheet),
never spliced onto it: the years both cover are revised (2022: 2,733,310 deaths from fossil fuels here, 2,522,076
there), with new concentration-response functions and baseline mortality (WHO Global Health Estimates 2021).

What is calculated, inside this one file. Deaths from fossil fuels are the coal deaths plus the liquids-and-gas deaths
over all sectors, as the report's key finding counts them. The rate is those deaths over the sheet's own population.

Checks. A changed report year, indicator, key finding, citation, unit, header, sector or fuel stops the build. Every
cell read is a whole number of 0 or more. Every printed death rate equals deaths over population (to the rounding of the
two decimals the Global sheet prints). Both numbers of the key finding hold: fossil fuels 2.78 million deaths in 2023,
and 7.1 million from all human-caused sources (every sector but Natural).

Left out, each declared below and checked, so that a corrected workbook stops the build and is read again:

- Hong Kong. In each year the sheet gives China (2010–2023) its rows repeat China's deaths to the last digit, over Hong
  Kong's own population: more than 10,000 deaths per 100,000 people. That is an error in the producer's sheet, so no
  Hong Kong value is published for any year.
- Afghanistan in 2001, which has no rows for power plants and industry, so its total would be too low.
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
from envdash.transforms.impacts.lancet_countdown_2026 import (
    CITATION,
    HW_REPORT,
    PUBLISHED,
    REPORT_YEAR,
    SOURCE,
    VINTAGE,
)

AIR = Input(SOURCE, "air-pollution-deaths-3-2-1")
AIR_URL = (
    "https://data.lancetcountdown.org/downloads/2026/3.2.1/87918b5f0dbf/"
    "lancet-countdown-2026-3.2.1-sector-and-source.xlsx"
)
GUIDANCE = "DATA GUIDANCE"
INDICATOR = "3.2.1: Mortality from ambient air pollution by sector and fuel"
KEY_FINDING = (
    "In 2023, ambient PM2.5 from fossil fuel combustion caused 2.78 million deaths, while 7.1 million deaths were "
    "attributable to all anthropogenic PM2.5 air pollution."
)
FINDING_YEAR = 2023
FINDING_ANTHROPOGENIC = "7.1E6"
"""All human-caused PM2.5 deaths as the key finding prints them ("7.1 million"): checked, not published."""
UNITS = {"Population": "people", "Deaths": "deaths", "Mortality Rate": "deaths per 100,000 people"}
GLOBAL_SHEET = "Global"
COUNTRY_SHEET = "Countries"
_FUEL_HEADS = ("Coal", "Liquids and Gas", "Biomass", "Other")
_VALUE_HEADS = ("Population", "Deaths", None, None, None, "Mortality Rate", None, None, None, "PM2.5", None, None, None)
GLOBAL_HEADER = (("Year", "Sector", *_VALUE_HEADS), (None, None, None, *_FUEL_HEADS * 3))
COUNTRY_HEADER = (
    ("Country", "ISO3", "Year", "Sector", *_VALUE_HEADS),
    (None, None, None, None, None, *_FUEL_HEADS * 3),
)
# (dimension value, the sheets' Sector label)
SECTORS = (
    ("power-plants", "Power plants"),
    ("industry", "Industry"),
    ("transport", "Transport"),
    ("households", "Households"),
    ("waste", "Waste"),
    ("agriculture", "Agriculture"),
    ("other", "Other"),
    ("natural", "Natural"),
)
NATURAL = "natural"
# (dimension value, the sheets' fuel heading)
FUELS = (("coal", "Coal"), ("liquids-gas", "Liquids and Gas"), ("biomass", "Biomass"), ("other", "Other"))
FOSSIL_FUELS = ("coal", "liquids-gas")
FOSSIL_DIMS = (("total", "Coal, liquids and gas"), ("coal", "Coal"), ("liquids-gas", "Liquids and Gas"))
REPEATS = {"HKG": "CHN"}
"""A place whose rows repeat another's deaths (a producer error): not published, and checked to be so still."""
INCOMPLETE = {("AFG", 2001): ("industry", "power-plants")}
"""A place and year with no rows for some sectors: that year is not published for it."""

BASIS = (
    "Modelled premature deaths: emissions by sector and fuel in IIASA's GAINS model, atmospheric chemistry and "
    "dispersion at about 7–10 km (meteorology fixed at 2015), population from UN World Population Prospects 2024, "
    "exposure–response functions from a meta-analysis of cohort studies, and baseline deaths from WHO's Global Health "
    "Estimates 2021. Energy use comes from IEA World Energy Balances as a model input; no IEA values are published. "
    "The producer notes that the model and the shape of the exposure–response relationship are uncertain, and that the "
    "grid may miss strong local pollution."
)

Cells = dict[tuple[str, int], tuple[int, dict[str, dict[str, int]]]]
"""(place, year) -> (population, {sector: {fuel: deaths}})."""


def read_guidance(wb: openpyxl.Workbook) -> None:
    """Check the report year, indicator, key finding, citation and the units of the columns read."""
    if GUIDANCE not in wb.sheetnames:
        raise LancetFormatError(f"3.2.1: no {GUIDANCE!r} sheet in {wb.sheetnames}")
    rows = [_cells(r) for r in wb[GUIDANCE].iter_rows(values_only=True)]
    fields = {r[0].strip(): r[1] for r in rows if len(r) == 2 and isinstance(r[0], str)}
    m = HW_REPORT.fullmatch(str(fields.get("Report", "")).strip())
    if not m:
        raise LancetFormatError(f"3.2.1: {GUIDANCE} Report is {fields.get('Report')!r}")
    if int(m.group(1)) != REPORT_YEAR:
        raise LancetFormatError(
            f"3.2.1: workbook is from the {m.group(1)} report; {SOURCE} holds the {REPORT_YEAR} report. A new report "
            "is a new registry entry."
        )
    if str(fields.get("Indicator", "")).strip() != INDICATOR:
        raise LancetFormatError(f"3.2.1: workbook is {fields.get('Indicator')!r}, expected {INDICATOR!r}")
    finding = _after(rows, "1. Report Key Findings")
    citation = _after(rows, "3. Suggested Citation")
    if [str(c).strip() for c in finding] != [KEY_FINDING]:
        raise LancetFormatError(f"3.2.1: key finding changed to {finding!r}")
    if [str(c).strip() for c in citation] != [CITATION]:
        raise LancetFormatError(f"3.2.1: suggested citation changed to {citation!r}")
    units = {
        str(r[1]).strip(): str(r[2]).strip()
        for r in rows
        if len(r) == 4 and isinstance(r[0], str) and re.fullmatch(r"[A-Z](-[A-Z])?", r[0].strip())
    }
    for col, unit in UNITS.items():
        if units.get(col) != unit:
            raise LancetFormatError(f"3.2.1: guidance gives column {col!r} units {units.get(col)!r}, not {unit!r}")


def _whole(v: object, what: str) -> int:
    if not isinstance(v, int) or isinstance(v, bool) or v < 0:
        raise LancetFormatError(f"3.2.1: {what} is {v!r}, not a whole number of 0 or more")
    return v


def _rows(wb: openpyxl.Workbook, sheet: str, header: tuple) -> list[tuple]:
    if sheet not in wb.sheetnames:
        raise LancetFormatError(f"3.2.1: no sheet {sheet!r} in {wb.sheetnames}")
    rows = [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]
    if tuple(rows[:2]) != header:
        raise LancetFormatError(f"3.2.1: {sheet!r} header rows {rows[:2]} != expected {header}")
    return rows[2:]


def _read(rows: list[tuple], sheet: str, places: bool) -> Cells:
    """Every row of a sheet, by place and year. `places`: the sheet starts with Country and ISO3 columns."""
    sector_of = {label: s for s, label in SECTORS}
    start = 2 if places else 0
    out: Cells = {}
    for r in rows:
        place = r[1] if places else "WLD"
        year, label = r[start], r[start + 1]
        where = f"{sheet} {place} {year} {label}"
        if not isinstance(place, str) or not re.fullmatch(r"[A-Z]{3}", place):
            raise LancetFormatError(f"3.2.1: {sheet!r} row has ISO3 {place!r}")
        if _whole(year, f"{where} Year") < 1900:
            raise LancetFormatError(f"3.2.1: {where} is not a year")
        if label not in sector_of:
            raise LancetFormatError(f"3.2.1: {where} has Sector {label!r}, not one of {list(sector_of)}")
        population = _whole(r[start + 2], f"{where} population")
        if not population:
            raise LancetFormatError(f"3.2.1: {where} has a population of 0")
        deaths = {f: _whole(r[start + 3 + i], f"{where} {f} deaths") for i, (f, _) in enumerate(FUELS)}
        for i, (f, n) in enumerate(deaths.items()):
            rate = r[start + 7 + i]
            # The Global sheet prints its rates to two decimals; the Countries sheet does not round them.
            slack = 1e-6 if places else 0.0051
            if not isinstance(rate, int | float) or isinstance(rate, bool) or abs(n / population * 1e5 - rate) > slack:
                raise LancetFormatError(f"3.2.1: {where} {f} rate {rate!r} is not {n} deaths over {population} people")
        known, sectors = out.setdefault((place, year), (population, {}))
        if known != population:
            raise LancetFormatError(f"3.2.1: {where} has population {population}, other sectors {known}")
        if sector_of[label] in sectors:
            raise LancetFormatError(f"3.2.1: {where} appears twice")
        sectors[sector_of[label]] = deaths
    return out


def _years(cells: Cells, place: str) -> list[int]:
    years = sorted(y for p, y in cells if p == place)
    if not years or years != list(range(years[0], years[-1] + 1)):
        raise LancetFormatError(f"3.2.1: {place} years are not consecutive: {years}")
    return years


def _fossil(sectors: dict[str, dict[str, int]]) -> dict[str, int]:
    per = {f: sum(d[f] for d in sectors.values()) for f in FOSSIL_FUELS}
    return {"total": sum(per.values()), **per}


def read_world(wb: openpyxl.Workbook) -> tuple[list[int], Cells]:
    cells = _read(_rows(wb, GLOBAL_SHEET, GLOBAL_HEADER), GLOBAL_SHEET, places=False)
    years = _years(cells, "WLD")
    for y in years:
        missing = [s for s, _ in SECTORS if s not in cells[("WLD", y)][1]]
        if missing:
            raise LancetFormatError(f"3.2.1: {GLOBAL_SHEET} {y} has no row for {missing}")
    if years[-1] != FINDING_YEAR:
        raise LancetFormatError(f"3.2.1: {GLOBAL_SHEET} ends in {years[-1]}; the key finding is for {FINDING_YEAR}")
    human = sum(sum(d.values()) for s, d in cells[("WLD", FINDING_YEAR)][1].items() if s != NATURAL)
    stated = Decimal(FINDING_ANTHROPOGENIC)
    if Decimal(human).quantize(Decimal("1E5"), rounding=ROUND_HALF_UP) != stated:
        raise LancetFormatError(f"3.2.1: {human} deaths from human-caused sources, not the key finding's {stated}")
    return years, cells


def read_countries(wb: openpyxl.Workbook, last: int) -> Cells:
    """Every place and year to publish, after checking the declared omissions are still what the sheet holds."""
    cells = _read(_rows(wb, COUNTRY_SHEET, COUNTRY_HEADER), COUNTRY_SHEET, places=True)
    for place, other in REPEATS.items():
        both = [y for p, y in cells if p == place and (other, y) in cells]
        if not both or any(cells[(place, y)][1] != cells[(other, y)][1] for y in both):
            raise LancetFormatError(
                f"3.2.1: {place}'s rows no longer repeat {other}'s deaths; read the sheet again and decide on {place}"
            )
    kept = {k: v for k, v in cells.items() if k[0] not in REPEATS}
    # Any other place repeating another's deaths is the same error, not yet declared.
    seen: dict[str, str] = {}
    for (place, year), (_, sectors) in kept.items():
        key = f"{year} {sorted((s, sorted(d.items())) for s, d in sectors.items())}"
        if key in seen:
            raise LancetFormatError(f"3.2.1: {place}'s deaths in {year} repeat {seen[key]}'s")
        seen[key] = place
    gaps = {
        k: tuple(sorted(s for s, _ in SECTORS if s not in sectors))
        for k, (_, sectors) in kept.items()
        if len(sectors) != len(SECTORS)
    }
    if gaps != INCOMPLETE:
        raise LancetFormatError(f"3.2.1: places and years without every sector are {gaps}, expected {INCOMPLETE}")
    out = {k: v for k, v in kept.items() if k not in INCOMPLETE}
    for place in {p for p, _ in out}:
        if _years(out, place)[-1] != last:
            raise LancetFormatError(f"3.2.1: {place} does not run to {last}")
    return out


def parse_sector_fuel(raw: bytes) -> list[Observation]:
    wb = _open(raw)
    read_guidance(wb)
    years, cells = read_world(wb)
    return [
        Observation(
            entity="WLD",
            period=f"{y:04d}",
            value=float(cells[("WLD", y)][1][s][f]),
            dims={"sector": s, "fuel": f},
        )
        for s, _ in SECTORS
        for f, _ in FUELS
        for y in years
    ]


def parse_fossil(raw: bytes) -> list[Observation]:
    wb = _open(raw)
    read_guidance(wb)
    years, cells = read_world(wb)
    per = {y: _fossil(cells[("WLD", y)][1]) for y in years}
    return [
        Observation(entity="WLD", period=f"{y:04d}", value=float(per[y][f]), dims={"fuel": f})
        for f, _ in FOSSIL_DIMS
        for y in years
    ]


def parse_rates(raw: bytes) -> list[Observation]:
    """The world's and each country's deaths from fossil fuels per 100,000 people."""
    wb = _open(raw)
    read_guidance(wb)
    years, world = read_world(wb)
    countries = read_countries(wb, years[-1])
    places = {iso: geo.resolve(iso, "iso3") for iso in sorted({p for p, _ in countries})}
    if len(set(places.values())) != len(places):
        raise LancetFormatError(f"3.2.1: two ISO3 codes of {COUNTRY_SHEET!r} name the same entity")
    obs: list[Observation] = []
    for cells, entity in ((world, {"WLD": "WLD"}), (countries, places)):
        for iso, ent in entity.items():
            for f, _ in FOSSIL_DIMS:
                for y in _years(cells, iso):
                    population, sectors = cells[(iso, y)]
                    rate = Decimal(_fossil(sectors)[f]) * 100_000 / Decimal(population)
                    obs.append(Observation(entity=ent, period=f"{y:04d}", value=float(rate), dims={"fuel": f}))
    return obs


def _result(obs: list[Observation], steps: list[str], changes: str | None = None) -> Result:
    extra = {} if changes is None else {"changes": changes}
    return Result(
        observations=obs,
        vintage=VINTAGE,
        year=str(REPORT_YEAR),
        date_published=PUBLISHED,
        steps=steps,
        **extra,
    )


def _read_step(sheet: str, obs: list[Observation]) -> str:
    years = sorted({o.period for o in obs if o.period})
    return (
        f"Read the sheet {sheet!r} of the indicator 3.2.1 (mortality from ambient air pollution by sector and fuel) "
        f"workbook of the Lancet Countdown {REPORT_YEAR} report, {years[0]}–{years[-1]}: the deaths attributable to "
        "PM2.5 from coal, liquids and gas, biomass and other sources, for each of eight sectors (power plants, "
        "industry, transport, households, waste, agriculture, other and natural)."
    )


NOT_JOINED = (
    "Not joined to the 2025 report's series, which ran 2007–2022: the years both cover are revised (2022: 2,522,076 "
    "deaths from fossil fuels in the 2025 workbook, 2,733,310 in this one)."
)
ADDED = (
    "Added the coal deaths of every sector, and separately their liquids-and-gas deaths, for each year (whole deaths, "
    "exact), and added the two for deaths from fossil fuels, as the report's key finding does. Biomass and other "
    "sources are left out."
)


def _sector_fuel(files: dict[str, InputFile]) -> Result:
    obs = parse_sector_fuel(files[AIR.key].path.read_bytes())
    return _result(
        obs,
        [
            _read_step(GLOBAL_SHEET, obs),
            "Published every sector and fuel as in the workbook, zeros included (the guidance sheet says a 0 is a "
            "value). Checked that all sectors but Natural add up to the key finding's 7.1 million deaths in 2023. "
            "PM2.5 concentrations are not published.",
            NOT_JOINED,
        ],
    )


def _fossil_deaths(files: dict[str, InputFile]) -> Result:
    obs = parse_fossil(files[AIR.key].path.read_bytes())
    return _result(
        obs,
        [_read_step(GLOBAL_SHEET, obs), ADDED, NOT_JOINED],
        "deaths from coal and from liquids and gas added over the emitting sectors, and the two fuels added together.",
    )


def _rates(files: dict[str, InputFile]) -> Result:
    obs = parse_rates(files[AIR.key].path.read_bytes())
    n = len({o.entity for o in obs}) - 1
    return _result(
        obs,
        [
            _read_step(COUNTRY_SHEET, obs)
            + f" {n} countries and territories by ISO3 code, each mapped to the site's entity of that code, and the "
            f"world from the sheet {GLOBAL_SHEET!r}. Countries start in the first year the sheet gives them (China in "
            "2010).",
            ADDED,
            "Divided by the sheet's own population of that place and year and multiplied by 100,000. Checked that "
            "every death rate the producer prints equals its deaths over its population.",
            "Hong Kong is not published: in every year the sheet also gives China, its rows repeat China's deaths to "
            "the last digit over Hong Kong's own population, an error in the producer's sheet. Afghanistan's 2001 is "
            "not published: it has no rows for power plants and industry.",
        ],
        "deaths from coal and from liquids and gas added over the emitting sectors, and divided by population.",
    )


def _fuel_dimension() -> Dimension:
    return Dimension(id="fuel", label="Fuel", values=[DimensionValue(id=f, label=label) for f, label in FOSSIL_DIMS])


def transforms(paths: Paths) -> list[Transform]:
    here = Path(__file__)
    return [
        Transform(
            spec=Spec(
                id="air-pollution.lancet-2026.deaths-by-sector-fuel",
                title="Deaths from outdoor air pollution by sector and fuel, world",
                description="Deaths each year worldwide attributable to outdoor fine particles (PM2.5) from each "
                "emitting sector and fuel, and from natural sources, 2001–2023, as modelled by the Lancet Countdown's "
                "2026 report with IIASA's GAINS model (indicator 3.2.1). Deaths from burning coal, oil and gas are a "
                "harm of the burning itself, not of the warming.",
                kind="series",
                unit=Unit(code="deaths", label="deaths", short="deaths"),
                display=Display(decimals=0),
                dimensions=(
                    Dimension(
                        id="sector",
                        label="Emitting sector",
                        values=[DimensionValue(id=s, label=label) for s, label in SECTORS],
                    ),
                    Dimension(
                        id="fuel",
                        label="Fuel",
                        values=[DimensionValue(id=f, label=label) for f, label in FUELS],
                    ),
                ),
                scope=Scope(geography="World", basis=BASIS),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("sector", "power-plants"), ("fuel", "coal")),
            ),
            inputs=(AIR,),
            run=_sector_fuel,
            module_file=here,
            validation=Validation(min_rows=8 * 4 * 23, value_range=(0.0, 5_000_000.0)),
        ),
        Transform(
            spec=Spec(
                id="air-pollution.lancet-2026.fossil-deaths",
                title="Deaths from fossil-fuel air pollution, world",
                description="Deaths each year worldwide from breathing outdoor fine particles (PM2.5) from burning "
                "coal, oil and gas, 2001–2023: a harm of the burning itself, not of the warming. Calculated by "
                "adding the Lancet Countdown's deaths from coal and from liquids and gas over all emitting sectors "
                "(2026 report, indicator 3.2.1), modelled with IIASA's GAINS model.",
                kind="derived",
                unit=Unit(code="deaths", label="deaths", short="deaths"),
                display=Display(decimals=0),
                dimensions=(_fuel_dimension(),),
                scope=Scope(geography="World", basis=BASIS),
                geo_coverage="global-only",
                headline_entity="WLD",
                headline_dims=(("fuel", "total"),),
            ),
            inputs=(AIR,),
            run=_fossil_deaths,
            module_file=here,
            validation=Validation(min_rows=3 * 23, value_range=(0.0, 10_000_000.0)),
            checks=(
                PublisherCheck(
                    source_id=SOURCE,
                    vintage=VINTAGE,
                    entity="WLD",
                    period="2023",
                    # Printed "2.78 million": three significant digits, so the tolerance is ±5,000.
                    stated="2.78E6",
                    quote=KEY_FINDING,
                    url=AIR_URL,
                    dims=(("fuel", "total"),),
                ),
            ),
        ),
        Transform(
            spec=Spec(
                id="air-pollution.lancet-2026.fossil-death-rate",
                title="Deaths from fossil-fuel air pollution per 100,000 people, world and by country",
                description="Deaths each year from breathing outdoor fine particles (PM2.5) from burning coal, oil "
                "and gas, for every 100,000 people, 2001–2023, in the world and in each of 75 countries and "
                "territories: a harm of the burning itself, not of the warming. Calculated from the Lancet "
                "Countdown's modelled deaths and populations (2026 report, indicator 3.2.1). The producer gives no "
                "values for other countries.",
                kind="derived",
                unit=Unit(code="deaths-per-100k", label="deaths per 100,000 people", short="deaths per 100,000 people"),
                display=Display(decimals=1),
                dimensions=(_fuel_dimension(),),
                scope=Scope(
                    geography="World, and the countries and territories the producer models one by one",
                    basis=BASIS + " Not adjusted for how old each country's population is.",
                ),
                geo_coverage="mixed",
                headline_entity="WLD",
                headline_dims=(("fuel", "total"),),
            ),
            inputs=(AIR,),
            run=_rates,
            module_file=here,
            validation=Validation(min_rows=3 * (74 * 22 + 14), value_range=(0.0, 1000.0)),
        ),
    ]
