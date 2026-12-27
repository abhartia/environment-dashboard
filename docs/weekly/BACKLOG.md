# Depth backlog

Ranked candidates for the weekly run's one layer of depth (`docs/dashboard.md`, AGENTS.md). Each says the question it
answers, the source and its licence class, the node it hangs off, and its status. Seeded on 2026-10-11 from the dead
ends in `web/src/lib/dash/*-tree.ts`, the research files in `docs/research/` and `data/v1/status.json`.

Status: `todo`, `blocked (<why>)`, `done <date>`, `owner` (needs the owner: a new chapter, a licence email, a download).

## Gaps the site already admits

| # | Question | Source (class) | Node | Status |
|---|---|---|---|---|
| G1 | How much international public money reaches adaptation (the fourth AGR indicator) | unep-agr-2025 online annexes PDF (noncommercial) | zero adaptation nodes | owner: download `AGR2025_Online_Annexes.pdf` by hand (runbook step 4) |
| G3 | Wildlife populations to 2022 (Living Planet Report 2026) | living-planet-index (share-alike; terms re-read 2026-10-11) | `/food` species nodes | owner: download the nine trend CSVs, then adopt and update the citation |
| G4 | Keep electric car shares fetchable | iea-gevo-2026 evs-historical (open) | `/energy?v=ev` and below | done 2026-10-18: the IEA moved the route to `api.iea.org/electric-vehicles` (same bytes) |
| G2 | Heat-related deaths after 2021 | lancet-countdown-2026 (noncommercial; terms re-read 2026-11-29, quote unchanged) | `/people?v=deaths` | done 2026-11-29: `heat.lancet-2026.deaths-global` (2006–2023) replaces the retired 2025 series (1990–2021, other method) |
| G7 | The rest of the Lancet Countdown 2026 report | lancet-countdown-2026 (noncommercial) | `/people` heatwaves, work lost, smoke, drought, rain, fossil-fuel deaths, country views | todo, one workbook per run, next run first: add each as an artifact of `lancet-countdown-2026` (the URL is on its data-explorer page, `/downloads/2026/<ind>/<sha-prefix>/…xlsx`; curl gets a Cloudflare challenge on lancetcountdown.org but not on data.lancetcountdown.org), a new `*.lancet-2026.*` id, retire the 2025 id, and re-point the node. 1.1.1 heatwave days done 2026-12-06 (2006–2025; wide layout, attributable counted cell by cell). 1.1.1 vulnerable populations done 2026-12-13 (1980–2025; key-finding decade averages are person-days over population). 1.1.3 labour done 2026-12-20 (1990–2025, 194 countries; the country sheet runs year by year; the explorer also links an outdoor-workers workbook, not registered). 3.2.1 air pollution deaths done 2026-12-27 (2001–2023, with 75 countries as `smoke-countries` and `smoke-in-<ISO>`). Next: 1.2.1 wildfire smoke (rates per million, 2003–2025, world row in LC_Yearly and 221 countries in Country_Yearly; about five times the 2025 level, for the reasons in the producer's method note, so say so beside it; it counts all vegetation fires, farm burning included), then 1.2.2 (SPEI-6 now from ERA5-Land, 1980–2025, baseline 1981–2020) and 1.2.3 (now a share of land, stored as fractions under a "%" heading, 1961–2025). Read each workbook's layout first: the 2026 files differ from 2025's (sheet names, a "Data Guidance" sheet, one column per year). Re-check each key finding as a publisher check |
| G8 | What share of heat deaths the producer attributes to climate change | lancet-countdown-2026 1.1.5 `Pct Climate Change` (noncommercial) | `/people?v=deaths-climate` | done 2026-12-13 (`heat.lancet-2026.deaths-climate-share`, 71.5 % in 2023, publisher check). Follow-up, todo: the 1.1.5 confidence-interval workbook as a range on the deaths view |
| G9 | Energy statistics from UNSD | unsd-energy (noncommercial until re-read) | wherever `unsd-energy` is drawn | owner: UNSD rebuilt unstats.un.org/unsd/energystats as a JavaScript app (2026-12-13); the quoted "copied freely … not for profit" clause is on neither the page nor its script, which links only un.org's general terms of use. Frozen on its last vintage; a person re-reads the terms and updates the quote, or records a licence change |
| G10 | Food loss (SDG 12.3.1a) after 2026-09-29 | faostat SDGB (open) | `/food` food loss | blocked (producer): datasets_E.json dates SDGB 2027-02-28 for a zip modified 2026-12-09; refused until FAO's catalogue gives a date that can be true. Re-check weekly |
| G6 | Electricity mix by country from Ember's file of 17 November 2026 | ember-yearly (open) | `/energy` country mixes | blocked (producer): 67 small-territory area-years whose shares do not add up to 100 (Ember's own Total share prints the same); by-country held at 3 November; the 1 December file fails the same way (Cook Islands 2021: 100.498 %); re-fetch weekly, never declare exceptions |
| G11 | Carbon dioxide and methane after October 2026 | noaa-gml-trends, noaa-gml-trends-ch4-n2o-sf6 (open) | home, `/air` | owner: the trend files' credit sentence now names INSTAAR (2026-12-20); a person re-reads and updates the quote |
| G12 | 2025 NDC status after 2026-12-13 | climate-watch-ndc (noncommercial) | `/action` NDC views | blocked (producer): the API codes JOR, LSO, VCT for 2025_compare_6 without a 2025_status (2026-12-20); re-fetch weekly |
| G13 | Ocean carbon dioxide and pH at Station ALOHA | hot-aloha (open) | `/oceans?v=pco2`, `ph` | done 2026-12-27: the host's certificate was renewed; values unchanged |
| G14 | Emissions by activity from Climate TRACE V5.14.0 (data to October 2026; 2025 land fluxes may now be estimated) | climate-trace (open; terms changed, re-read first) | `/zero` root and activities | todo: a re-adoption. Zenodo 25504601 has Apache Parquet files, not CSV; the other-fossil-fuel-operations zip is gone; the terms page now lists CEDS as an external source for glass, lime, textiles, food and wood, and no longer lists FLIGHT and LMOP for solid waste. Read CEDS's own licence, re-check the methane potentials, re-cut the fixtures |
| G15 | Heatwave days from the producer's own file | lancet-countdown-2026 1.1.1 (noncommercial) | `/people?v=heatwaves`, `countries`, `hw-<ISO>` | blocked (producer): the workbook answers 404 since 2026-12-27; values still match the page's chart data; re-check weekly |
| G16 | Electricity's share of energy, energy research budgets and EDGAR after December 2026 | eurostat (open), edgar-2026-ghg (open) | `/zero?v=electrify`, `/emissions` | blocked (producer): European Commission pages down until 2027-01-04 |
| G5 | Food and all-sector emissions to 2024 (FAOSTAT release of 2026-11-06) | faostat (open), faostat-all-sectors (noncommercial) | `/emissions`, `/food` | done 2026-11-15: PRIMAP-hist v2.8 verified (same class), bunkers a World-only seventh part, flag-L rows left out and named, Tuvalu 2000 methane sum declared; follow-up: add a publisher check when FAO publishes a brief for this release |

## Dead ends answerable from data already published

| # | Question | Source (class) | Node | Status |
|---|---|---|---|---|
| D1 | Where are electric cars the largest share of new cars, and how has each of those countries moved? | `ev.iea.sales-share` (open) | `/energy?v=ev` | done 2026-10-11 |
| D2 | What does each of the largest energy users run on? (bars → country by fuel) | `energy.eia.primary-by-fuel` (open) | `/energy?v=all-energy-countries` | done 2026-10-18 (`ae-<ISO>`) |
| D3 | Which animals the livestock methane comes from (cross-drill to food's methane by animal) | `food.faostat.livestock-ch4-by-animal` (open) | `/air?v=methane-livestock` | done 2026-10-25 (card into `food:animals`) |
| D4 | Each country with the least electricity access, over time (bars → country line vs world) | `access.wb-wdi.electricity` (open) | `/energy?v=access-countries` | done 2026-10-18 (`access-<ISO>`) |
| D5 | Primary forest loss and driver bars → the existing `tl-<iso>` country nodes | `forest.gfw.*` (open) | `/food?v=primary-loss-countries`, `driver-<id>` | done 2026-10-25 (tl- nodes for all three rankings, 50 countries) |
| D6 | A country's forest area over time below `tl-<iso>` | `forest.fao-fra-2025.area` (open) | `/food?v=tl-<iso>` | done 2026-11-15 (`fa-<ISO>`, 50 nodes) |
| D7 | Each country's electrification over time (bars → country line) | `electricity.eurostat.share-of-final-energy` (open) | `/zero?v=electrify-countries` | done 2026-11-08 (`electrify-<ISO>`) |
| D8 | Net zero emitters' bars → the existing `action:ndc-<iso>` nodes | `ndc.climate-watch.2025-ndc` (noncommercial) | `/zero?v=net-zero-emitters` | done 2026-11-22 (all 13 bars) |
| D9 | A country's net zero target below its NDC | `net-zero.nzt-2026.target-by-country` (noncommercial) | `/action?v=ndc-<iso>` | todo |
| D10 | Ocean pH beside surface carbon dioxide (sibling drill) | `ph.hot-aloha.surface-insitu` (open) | `/oceans?v=pco2` | todo |

## New sources (licence first)

| # | Question | Source (class per research) | Fits under | Status |
|---|---|---|---|---|
| N1 | Methane by source: fossil, farming, wetlands | Global Methane Budget, GCP-CH4 (open per research) | `/air?v=methane` | todo: read the producer's terms first |
| N2 | What people eat per person, by country | FAOSTAT Food Balances (FBS), artifact of `faostat` (CC BY 4.0) | `/food` diets | todo |
| N3 | EU countries' emissions by sector and gas | Eurostat env_air_gge (open, EU/EFTA/candidates only) | `/emissions` countries | todo: check EDGAR/IEA inputs as with env_ac_ghgfp |
| N4 | US states' CO2 by fuel and sector | EIA SEDS (public domain) | `/emissions` | todo |
| N5 | UK local authority emissions by sector | DESNZ local authority GHG 2005–2024 (OGL v3) | `/emissions` | todo |
| N6 | Burned area and fire carbon by country | State of Wildfires 2025-26 (open per research) | `/people?v=fires-europe` | todo |
| N7 | Where drought is worsening | SPEIbase v2.11 (open per research) | `/heat` or `/people` | todo |
| N8 | Official national inventories by IPCC category | Tidy GHG Inventories v2.1 (open per research) | `/emissions` | todo |
| N9 | A per-person denominator for energy | UN WPP 2024 or WDI population (open) | `/energy` | todo: needed before any "per person" energy view |

## Notes

- A page that answers 200 with an outage notice is recorded as a new snapshot when an artifact is an HTML page (Eurostat's
  candidate countries, 2026-12-27). The transform refused it, so nothing wrong was published, but the fetch should refuse
  it first: an optional "must contain" text per artifact would do it.

- The people chapter's root has 13 choice cards and the action chapter's 10, above the limit of 9: no new card may go on
  either.

- `envdash build` did not re-run `food-loss.faostat.sdg-12-3-1a` after a change to the shared helper
  `transforms/food/faostat_bulk.py`: a build key covers the transform's own module file, not the helpers it imports.
  Worth fixing (hash imported envdash modules into the key) so a fix in a helper can never leave a stale export; this
  run restored the last validated export from HEAD and rebuilt to apply it.

- Net Zero Tracker's end target for Germany is "Net negative" for 2050, so `/zero?v=net-zero-emitters` shows 2050
  while Germany's law also sets net zero for 2045. Check, against the tracker's own documentation, whether the
  transform should pick the net zero row where a country has both, before changing anything.

- `ghg.faostat.by-sector` and `ghg.faostat.ch4-share-by-sector` now carry a World-only `bunkers` part (international
  aviation and shipping). A country view never has it; any new World-level view of these indicators must keep it in
  the stack, since the World's total includes it.

- EIA's United States rows by fuel do not add up to its US total (EIA's US series count solar and geothermal
  differently, as the indicator's basis says), so a country-by-fuel view never says its bands add up to the total.

- The action chapter's root has 10 choice cards (6 static, 3 domains, 1 cross-drill), one more than the 9 the weekly
  task names as the limit. No new card may go there; replace one or go a level lower.
- Natural leaves (single-study or single-figure values) are not listed: most `/zero` leaves, `co2-800k-max`, `forcing`,
  `coral`, `human-year`.
