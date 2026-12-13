"""IGCC 2025 transforms (envdash/transforms/climate/igcc_2025.py), on byte-exact slices of the IGCC-2025a files."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from envdash import snapshots
from envdash.models import Observation
from envdash.paths import Paths
from envdash.transform import InputFile, run_checks
from envdash.transforms.climate import igcc_2025 as igcc
from envdash.transforms.literature import verify_quote

FIXTURES = Path(__file__).parent / "fixtures"
RELEASE = igcc.RELEASES["IGCC-2025a"]


def fixture(source_id: str, artifact_id: str) -> tuple[Path, dict]:
    """The fixture file cut from (source, artifact) and its provenance sidecar (copied from tests/support.py)."""
    for side in sorted(FIXTURES.glob(f"{source_id}/*.provenance.json")):
        meta = json.loads(side.read_text(encoding="utf-8"))
        if meta["artifact_id"] == artifact_id:
            return side.with_name(side.name.removesuffix(".provenance.json")), meta
    raise LookupError(f"no fixture for {source_id}/{artifact_id}")


def raw(artifact_id: str) -> bytes:
    return fixture(igcc.SOURCE, artifact_id)[0].read_bytes()


def methods() -> list[tuple[bytes, str]]:
    return [(raw(i.artifact_id), i.artifact_id) for i in igcc.METHODS]


def transform(indicator_id: str):
    return next(t for t in igcc.transforms(Paths.default()) if t.spec.id == indicator_id)


# --- human-induced warming -----------------------------------------------------------------------------------------


def test_assessment_rule_reproduces_the_producers_rows():
    assessed = igcc.assess(methods())
    producer = igcc.producer_assessment(raw(igcc.HEADLINES.artifact_id))
    # The annual-mean rows of Assessment-Update-2025_GMST_headlines.csv (the "SR15 definition" rows are left out).
    assert producer == {
        "2017": (Decimal("0.9"), Decimal("1.14"), Decimal("1.4")),
        "2025": (Decimal("1.1"), Decimal("1.38"), Decimal("1.7")),
    }
    igcc.check_against_producer(assessed, producer)
    by = {a.period: a for a in assessed}
    assert (by["2025"].best, by["2025"].lower, by["2025"].upper) == (Decimal("1.38"), Decimal("1.1"), Decimal("1.7"))


def test_rule_on_early_and_recent_years():
    by = {a.period: a for a in igcc.assess(methods())}
    # The fixture keeps 1850-1852 and 2016-2025 of each method file.
    assert sorted(by) == ["1850", "1851", "1852", *[str(y) for y in range(2016, 2026)]]
    for a in by.values():
        assert a.lower <= a.best <= a.upper
        assert a.lower == a.lower.quantize(Decimal("0.1")) and a.upper == a.upper.quantize(Decimal("0.1"))
        assert a.best == a.best.quantize(Decimal("0.01"))
    assert (by["2024"].best, by["2024"].lower, by["2024"].upper) == (Decimal("1.36"), Decimal("1.1"), Decimal("1.8"))


def test_rule_with_two_methods_does_not_match_the_producer():
    # Leaving out one of the three methods changes the 2025 best estimate, which the producer check catches.
    two = methods()[:2]
    with pytest.raises(igcc.IgccFormatError, match="IGCC published"):
        igcc.check_against_producer(igcc.assess(two), igcc.producer_assessment(raw(igcc.HEADLINES.artifact_id)))


def test_method_files_must_cover_the_same_years():
    ms = methods()
    walsh = b"".join(ln for ln in ms[0][0].splitlines(keepends=True) if not ln.startswith(b"2020.5,"))
    with pytest.raises(igcc.IgccFormatError, match="covers years"):
        igcc.assess([(walsh, ms[0][1]), *ms[1:]])


def test_warming_publisher_check_quotes_the_file_row_and_passes():
    t = transform("warming.igcc-2025.human-induced")
    (check,) = t.checks
    assert check.quote.encode() + b"\n" in raw(igcc.HEADLINES.artifact_id)
    obs = [Observation(entity="WLD", period=a.period, value=float(a.best)) for a in igcc.assess(methods())]
    (outcome,) = run_checks(t, {igcc.SOURCE: "IGCC-2025a"}, obs)
    assert outcome.status == "pass"


# --- effective radiative forcing -----------------------------------------------------------------------------------


def _erf():
    obs, _ = igcc.erf_by_agent(*(raw(i.artifact_id) for i in (igcc.ERF_BEST, igcc.ERF_P05, igcc.ERF_P95)))
    return obs


def test_erf_by_agent_values_and_range():
    obs = _erf()
    assert len(obs) == 6 * len(igcc.AGENTS)
    by = {(o.period, o.dims["agent"]): o for o in obs}
    anthro = by[("2025", "anthropogenic")]
    assert (anthro.value, anthro.lower, anthro.upper, anthro.interval) == (
        3.103548614,
        2.346036019,
        3.834738326,
        "90ci",
    )
    assert by[("2025", "aerosol")].value == -0.961805093
    assert by[("2025", "co2")].value == 2.370924636
    assert by[("1750", "co2")].value == 0.0 and by[("1750", "volcanic")].value == 0.234943996
    assert {o.dims["agent"] for o in obs} == {d.id for d in igcc.AGENT_DIM.values}


def test_erf_publisher_checks_pass_on_the_real_values():
    t = transform("forcing.igcc-2025.erf-by-agent")
    outcomes = run_checks(t, {igcc.SOURCE: "IGCC-2025a"}, _erf())
    assert len(outcomes) == 10
    assert all(o.status == "pass" for o in outcomes), [o.detail for o in outcomes if o.status != "pass"]


def test_erf_column_meanings_are_checked_by_their_sums():
    # Same header, but the real "aerosol" and "anthro" values swapped in every row: a release whose columns meant
    # something else under the same names would look like this, and the header check alone would not see it.
    lines = raw(igcc.ERF_BEST.artifact_id).splitlines(keepends=True)
    cols = lines[0].decode().rstrip("\n").split(",")
    a, b = cols.index("aerosol"), cols.index("anthro")
    out = [lines[0]]
    for ln in lines[1:]:
        cells = ln.decode().rstrip("\n").split(",")
        cells[a], cells[b] = cells[b], cells[a]
        out.append((",".join(cells) + "\n").encode())
    with pytest.raises(igcc.IgccFormatError, match="is not the sum"):
        igcc.erf_by_agent(b"".join(out), raw(igcc.ERF_P05.artifact_id), raw(igcc.ERF_P95.artifact_id))


def test_erf_minor_columns_are_sums_of_published_columns():
    assert {t for t, _ in igcc.SUMS} >= set(igcc.UNPUBLISHED)
    # Swap the real "minor" and "nonco2wmghg" cells: the sum checks must notice.
    lines = raw(igcc.ERF_BEST.artifact_id).splitlines(keepends=True)
    cols = lines[0].decode().rstrip("\n").split(",")
    a, b = cols.index("minor"), cols.index("nonco2wmghg")
    out = [lines[0]]
    for ln in lines[1:]:
        cells = ln.decode().rstrip("\n").split(",")
        cells[a], cells[b] = cells[b], cells[a]
        out.append((",".join(cells) + "\n").encode())
    with pytest.raises(igcc.IgccFormatError, match="is not the sum"):
        igcc.erf_by_agent(b"".join(out), raw(igcc.ERF_P05.artifact_id), raw(igcc.ERF_P95.artifact_id))


def test_erf_human_caused_columns_start_at_zero_and_natural_do_not():
    files = [raw(i.artifact_id) for i in (igcc.ERF_BEST, igcc.ERF_P05, igcc.ERF_P95)]
    _, natural = igcc.erf_by_agent(*files)
    # ERF_best_aggregates.csv row 1750.5: solar 0.02159121, volcanic 0.234943996.
    assert natural == {"solar": Decimal("0.02159121"), "volcanic": Decimal("0.234943996")}
    t = transform("forcing.igcc-2025.erf-by-agent")
    assert "1750 for every human-caused agent" in (t.spec.scope.baseline or "")
    assert "since 1750" not in t.spec.title
    # The real 1750 row with its CO2 cell set to a non-zero value: no longer "the change since 1750".
    lines = files[0].splitlines(keepends=True)
    cols = lines[0].decode().rstrip("\n").split(",")
    cells = lines[1].decode().rstrip("\n").split(",")
    assert cells[0] == "1750.5"
    cells[cols.index("CO2")] = cells[cols.index("solar")]
    cells[cols.index("wmghg")] = cells[cols.index("solar")]
    cells[cols.index("anthro")] = cells[cols.index("solar")]
    lines[1] = (",".join(cells) + "\n").encode()
    with pytest.raises(igcc.IgccFormatError, match="not zero in 1750"):
        igcc.first_year_natural([(igcc.read_rows(b"".join(lines), "ERF_best_aggregates.csv", ())[1], "x")])


# --- remaining carbon budget ---------------------------------------------------------------------------------------


def test_budget_file_value_and_cross_check():
    path, meta = fixture(igcc.SOURCE, igcc.RCB.artifact_id)
    v = igcc.budget_from_file(path.read_bytes(), meta["url"])
    assert v == Decimal("134.22273736520202")
    igcc.cross_check_budget(v, Decimal(130))
    with pytest.raises(igcc.IgccFormatError, match="not describe the same estimate"):
        igcc.cross_check_budget(v, Decimal(140))


def test_budget_file_must_carry_table_8_assumptions():
    path, meta = fixture(igcc.SOURCE, igcc.RCB.artifact_id)
    with pytest.raises(igcc.IgccFormatError, match="Table 8 assumptions"):
        igcc.budget_from_file(path.read_bytes(), meta["url"].replace("hdT_1.24", "hdT_1.26"))


def test_budget_is_labelled_from_the_start_of_2026():
    t = transform("budget.igcc-2025.remaining-1p5")
    assert t.spec.kind == "published-value"
    assert (t.spec.scope.lulucf, t.spec.scope.bunkers) == ("included", "included")
    assert "from the start of 2026" in t.spec.title and "from the start of 2026" in t.spec.description
    (o,) = igcc.BUDGET.observations
    assert (o.period, o.value) == ("2026-01-01", 130.0)
    assert igcc.BUDGET.value_text in igcc.BUDGET.quote


# --- headline: human-induced warming in 2025 -----------------------------------------------------------------------


def test_headline_value_and_range_read_from_the_quote():
    assert igcc.HEADLINE_VALUE_TEXT in igcc.HEADLINE_QUOTE
    assert igcc.read_value_and_range(igcc.HEADLINE_VALUE_TEXT) == (Decimal("1.37"), Decimal("1.1"), Decimal("1.7"))
    with pytest.raises(igcc.IgccFormatError, match="is not"):
        igcc.read_value_and_range("1.37 °C")


def test_headline_matches_the_releases_sr15_row():
    # Assessment-Update-2025_GMST_headlines.csv: "2025.5,2025,2026,1.1,1.37,1.7,...,SR15 definition".
    assert igcc.sr15_row(raw(igcc.HEADLINES.artifact_id), "2025") == (Decimal("1.1"), Decimal("1.37"), Decimal("1.7"))
    assert igcc.sr15_row(raw(igcc.HEADLINES.artifact_id), "2017") == (Decimal("0.9"), Decimal("1.12"), Decimal("1.3"))
    with pytest.raises(igcc.IgccFormatError, match="0 'SR15 definition' rows"):
        igcc.sr15_row(raw(igcc.HEADLINES.artifact_id), "2024")


def test_headline_spec_and_annual_mean_series_are_labelled():
    head = transform("warming.igcc-2025.human-induced-2025")
    assert head.spec.kind == "published-value" and head.spec.scope.baseline == "1850–1900"
    assert "trend-based" in head.spec.description and "SR1.5" in head.spec.scope.basis  # type: ignore[operator]
    (check,) = head.checks
    assert (check.stated, check.quote, check.url) == ("1.37", igcc.HEADLINE_QUOTE, igcc.PAPER_URL)
    series = transform("warming.igcc-2025.human-induced")
    assert "annual-mean definition" in series.spec.title and "annual-mean definition" in series.spec.description


def test_paper_origin_has_its_own_date_and_doi():
    meta = igcc._origin_meta()
    assert set(meta) == {igcc.PAPER.key}
    assert (meta[igcc.PAPER.key].date_published, meta[igcc.PAPER.key].doi) == (
        "2026-06-11",
        "10.5194/essd-18-3889-2026",
    )
    assert RELEASE.published.isoformat() == "2026-07-22"


# --- hottest day of the year over land (TXx) -----------------------------------------------------------------------


def test_txx_series_is_the_era5_column_as_printed():
    series = igcc.txx_series(raw(igcc.TXX.artifact_id))
    assert list(series) == [str(y) for y in range(1950, 2026)]
    assert all(v is not None for v in series.values())
    # txx_timeseries.csv rows "1950.5,1950,1951,-0.89,,", "2024.5,2024,2025,1.84,,", "2025.5,2025,2026,1.3,,"; the
    # 2018 row's Berkeley (0.83) and HadEX3 (1.29) cells are not read.
    assert (series["1950"], series["2024"], series["2025"]) == (Decimal("-0.89"), Decimal("1.84"), Decimal("1.3"))
    assert series["2018"] == Decimal("1.19")


def test_txx_empty_era5_cell_stays_missing_and_columns_are_checked():
    lines = raw(igcc.TXX.artifact_id).splitlines(keepends=True)
    blank = [ln.replace(b"1.84,,", b",,") if ln.startswith(b"2024.5,") else ln for ln in lines]
    assert igcc.txx_series(b"".join(blank))["2024"] is None
    swapped = [lines[0].replace(b"ERA5,Berkeley", b"Berkeley,ERA5"), *lines[1:]]
    with pytest.raises(igcc.IgccFormatError, match="columns"):
        igcc.txx_series(b"".join(swapped))


def test_txx_base_period_is_1961_1990():
    series = igcc.txx_series(raw(igcc.TXX.artifact_id))
    mean = igcc.txx_base_mean(series)
    assert abs(mean) < Decimal("0.005")
    # The same values with IGCC's 0.51 °C offset added (relative to 1850-1900) would fail the base check.
    rebased = {y: None if v is None else v + Decimal("0.51") for y, v in series.items()}
    with pytest.raises(igcc.IgccFormatError, match="not zero"):
        igcc.txx_base_mean(rebased)


def test_txx_paper_statements_tie_to_the_file():
    series = igcc.txx_series(raw(igcc.TXX.artifact_id))
    assert igcc.txx_paper_check(series, igcc.TXX_OFFSET_QUOTE, igcc.TXX_YEAR_QUOTE) == (Decimal("0.51"), "2025")
    with pytest.raises(igcc.IgccFormatError, match=r"the paper gives 1\.82"):
        igcc.txx_paper_check(series, igcc.TXX_OFFSET_QUOTE, igcc.TXX_YEAR_QUOTE.replace("1.81", "1.82"))
    with pytest.raises(igcc.IgccFormatError, match=r"a decrease of 0\.55"):
        igcc.txx_paper_check(series, igcc.TXX_OFFSET_QUOTE, igcc.TXX_YEAR_QUOTE.replace("0.54", "0.55"))


def test_txx_publisher_check_passes_and_spec_is_intensity_not_frequency():
    t = transform("extremes.igcc-2025.txx-land")
    series = igcc.txx_series(raw(igcc.TXX.artifact_id))
    obs = [Observation(entity="WLD", period=p, value=float(v)) for p, v in series.items() if v is not None]
    (outcome,) = run_checks(t, {igcc.SOURCE: "IGCC-2025a"}, obs)
    assert outcome.status == "pass"
    s = t.spec
    # The home page reads "<span> mean ..." as "above <span>" (web/src/lib/dash/story.ts).
    assert s.kind == "series" and s.scope.baseline == "1961–1990 mean of this series, as published by IGCC"
    assert "excluding Antarctica" in s.scope.geography
    assert "not how often extremes happen" in s.description and "without attributing it" in s.description
    assert "Berkeley Earth and HadEX3 versions are not included" in s.description
    assert {i.artifact_id for i in t.inputs} == {igcc.ZIP.artifact_id, igcc.PAPER.artifact_id, "txx-timeseries"}


# --- marine heatwave days ------------------------------------------------------------------------------------------


def test_mhw_series_is_the_era5_column_as_printed():
    series = igcc.mhw_series(raw(igcc.MHW.artifact_id))
    assert list(series) == [str(y) for y in range(1940, 2026)]
    assert all(v is not None for v in series.values())
    # MHW_days_per_year_combined.csv rows "1940.5,1940,1941,,,,21.16,21.16" and
    # "2025.5,2025,2026,60.37,59.48,64.27,75.5,64.9": only the ERA5 cell is read.
    assert (series["1940"], series["2024"], series["2025"]) == (Decimal("21.16"), Decimal("87.88"), Decimal("75.5"))


def test_mhw_columns_are_checked():
    lines = raw(igcc.MHW.artifact_id).splitlines(keepends=True)
    swapped = [lines[0].replace(b"CRW,ERA5", b"ERA5,CRW"), *lines[1:]]
    with pytest.raises(igcc.IgccFormatError, match="columns"):
        igcc.mhw_series(b"".join(swapped))


def test_mhw_decade_means_tie_to_table_10():
    series = igcc.mhw_series(raw(igcc.MHW.artifact_id))
    checked = igcc.mhw_table_check(series, igcc.MHW_TABLE_QUOTE)
    assert checked[0] == ("2000–2009", "33") and checked[-1] == ("2016–2025", "65")
    with pytest.raises(igcc.IgccFormatError, match=r"Table 10 gives 66 ERA5 days for 2016–2025"):
        igcc.mhw_table_check(series, igcc.MHW_TABLE_QUOTE.replace("2016–2025 54 56 65", "2016–2025 54 56 66"))


def test_mhw_spec_names_the_area_and_inputs():
    t = transform("extremes.igcc-2025.marine-heatwave-days")
    assert t.spec.kind == "series" and t.spec.geo_coverage == "global-only"
    assert {i.artifact_id for i in t.inputs} == {igcc.ZIP.artifact_id, igcc.PAPER.artifact_id, "mhw-days"}


# --- release -------------------------------------------------------------------------------------------------------


def test_zip_member_and_release():
    _, meta = fixture(igcc.SOURCE, igcc.ERF_BEST.artifact_id)
    assert (
        igcc.zip_member(meta["url"], RELEASE)
        == "ClimateIndicator-data-0f2765d/data/base/effective_radiative_forcing/ERF_best_aggregates.csv"
    )
    with pytest.raises(igcc.IgccFormatError, match="not the release commit"):
        igcc.zip_member(meta["url"].replace(RELEASE.commit, "f" * 40), RELEASE)
    zip_url = next(str(a.url) for a in _registry_artifacts() if a.id == igcc.ZIP.artifact_id)
    assert igcc.release_of(zip_url) == ("IGCC-2025a", RELEASE)
    with pytest.raises(igcc.IgccFormatError, match="not in RELEASES"):
        igcc.release_of(zip_url.replace("IGCC-2025a", "IGCC-2026a"))


def _registry_artifacts():
    from envdash.registry import load_registry

    return load_registry(Paths.default()).sources[igcc.SOURCE].artifacts


def test_every_input_is_a_registered_artifact():
    ids = {a.id for a in _registry_artifacts()}
    for t in igcc.transforms(Paths.default()):
        assert {i.artifact_id for i in t.inputs} <= ids, t.spec.id


def test_copernicus_notice_names_txx_and_takes_the_release_year():
    from envdash.registry import load_registry, render

    notice = load_registry(Paths.default()).sources[igcc.SOURCE].obligations.notice or ""
    text = render(notice, version="IGCC-2025a", date_accessed=None, year=str(RELEASE.published.year))
    assert "(TXx) and marine heatwave days are computed from ERA5" in text
    assert "contain modified Copernicus Climate Change Service information 2026;" in text
    assert "neither the European Commission nor ECMWF is responsible" in text


# --- full files (local snapshot cache) -----------------------------------------------------------------------------


def _current_files() -> dict[str, InputFile]:
    paths = Paths.default()
    current = snapshots.read_current(paths)
    out: dict[str, InputFile] = {}
    for a in _registry_artifacts():
        k = snapshots.key(igcc.SOURCE, a.id)
        snap = snapshots.read_manifest(paths, current[k])
        assert snap is not None
        out[k] = InputFile(snapshots.cache_path(paths, snap.sha256), snap)
    return out


@pytest.mark.snapshot
def test_quotes_are_in_the_paper():
    pdf = _current_files()[igcc.PAPER.key].path.read_bytes()
    verify_quote(pdf, igcc.BUDGET.pdf_page, igcc.BUDGET.quote)
    verify_quote(pdf, igcc.RCB_PAGE, igcc.RCB_CAPTION)
    for c in igcc.ERF_CHECKS:
        verify_quote(pdf, 11, c.quote)
    verify_quote(pdf, igcc.HEADLINE_PAGE, igcc.HEADLINE_QUOTE)
    verify_quote(pdf, igcc.PRIORITY_PAGE, igcc.PRIORITY_QUOTE)
    for q in (igcc.TXX_METHOD_QUOTE, igcc.TXX_OFFSET_QUOTE, igcc.TXX_YEAR_QUOTE):
        verify_quote(pdf, igcc.TXX_PAGE, q)
    with pytest.raises(Exception, match="quote not found"):
        verify_quote(pdf, igcc.HEADLINE_PAGE, igcc.HEADLINE_QUOTE.replace("1.37", "1.38"))


@pytest.mark.snapshot
def test_full_transforms_on_the_snapshots():
    files = _current_files()
    for t in igcc.transforms(Paths.default()):
        result = t.run({i.key: files[i.key] for i in t.inputs})
        assert result.vintage == "IGCC-2025a" and result.year == "2026"
        if t.spec.id == "warming.igcc-2025.human-induced":
            assert len(result.observations) == 176
        if t.spec.id == "forcing.igcc-2025.erf-by-agent":
            assert len(result.observations) == 276 * len(igcc.AGENTS)
        if t.spec.id in ("warming.igcc-2025.human-induced-2025", "budget.igcc-2025.remaining-1p5"):
            assert result.date_published == "2026-07-22"
            assert result.origin_meta[igcc.PAPER.key].doi == "10.5194/essd-18-3889-2026"
        if t.spec.id == "warming.igcc-2025.human-induced-2025":
            (o,) = result.observations
            assert (o.period, o.value, o.lower, o.upper, o.interval) == ("2025", 1.37, 1.1, 1.7, "likely")
        if t.spec.id == "extremes.igcc-2025.txx-land":
            assert len(result.observations) == 76 and result.origin_meta[igcc.PAPER.key].date_published == "2026-06-11"


@pytest.mark.snapshot
def test_txx_publisher_check_quotes_the_cds_row_of_the_same_release():
    import zipfile

    (check,) = transform("extremes.igcc-2025.txx-land").checks
    member = check.url.split("/0f2765dc2e96c98aebceb78fb12cd28fcfb9ac6f/")[1]
    with zipfile.ZipFile(_current_files()[igcc.ZIP.key].path) as zf:
        cds = zf.read(f"ClimateIndicator-data-0f2765d/{member}")
    assert check.quote.encode() + b"\n" in cds
