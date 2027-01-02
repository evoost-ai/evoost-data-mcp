# eVoost Data MCP server

[eVoost Data](https://data.evoost.ai) is the open data portal of eVoost AI: official housing statistics and the indicators computed from them, with the source on every number. Its MCP server lets an AI assistant list the datasets, look up a place, query the rows and quote each figure with where it comes from. The server is remote, read-only and free, with no key and no sign-up. Coverage is declared by the live catalogue: use `list_countries` before assuming a country or geographic level is covered.

```
https://data.evoost.ai/mcp
```

This repository is the guide to that server: what it offers and how to connect each client. It does not contain the server's code.

- [What every answer carries](#what-every-answer-carries)
- [Datasets](#datasets), [tools](#tools) and [findings](#findings)
- [How to connect](#how-to-connect)
- [What you can ask](#what-you-can-ask)
- [Try it without an assistant](#try-it-without-an-assistant)
- [Technical details](#technical-details)
- [Licence and citation](#licence-and-citation), [privacy](#privacy) and [where to report an error](#where-to-report-an-error)
- [What it is not](#what-it-is-not)
- [En español](#en-español)

## What every answer carries

A number does not come alone. With the figures of a dataset or of a territory the server sends:

- its **unit** (`unit`, on each column of a dataset and on each figure of a territory);
- its **period**: the period of the dataset, the year, quarter or month of each row and, when a year is not complete, how much of it there is (`quarters`, or `coverage` on the figures of a territory);
- its **territory**, as an id of the form `country:scheme:code` (`ES:ine:47186` is the municipality of Valladolid in the code list of Spain's statistics institute) and a name;
- its **source**: the body that publishes it (`name`), the table or file it was read from (`origin`) and the link to it (`url`);
- **when it was taken** from the source (`retrieved`, or `as_of` on the figures of a territory), when the source last updated it (`source_updated`) and how it was compared with the original (`checked`);
- its **licence** (`license`, `license_url`) and the attribution its publisher asks for (`attribution`).

This is a real answer of the `query` tool: the latest two years of appraised home value in Valladolid. Nothing is cut except the Spanish half of each bilingual text.

<!-- BEGIN GENERATED: example -->
The request:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "query", "arguments": {"dataset": "es-appraised-value-municipalities", "where": [{"column": "territory", "op": "eq", "value": "ES:ine:47186"}], "columns": ["territory", "name", "year", "value_eur_m2", "quarters"], "order_by": "year", "order": "desc", "limit": 2}}}
```

The answer starts with one line of text, «2 of 22 rows from es-appraised-value-municipalities (Ministerio de Vivienda y Agenda Urbana (MIVAU)).», and then carries this:

```json
{
  "dataset": {
    "id": "es-appraised-value-municipalities",
    "title": {"en": "Appraised home value by municipality, 2005–2026"},
    "version": "1.0.1",
    "source": {
      "id": "es_mivau",
      "name": "Ministerio de Vivienda y Agenda Urbana (MIVAU)",
      "origin": {"en": "Appraised value of free-market homes by municipality (quarterly file 35103500.XLS)"},
      "url": "https://www.mivau.gob.es/el-ministerio/observatorios-y-estadisticas/estadisticas/valor-tasado-vivienda",
      "license": {"en": "Reuse authorised citing the source (MIVAU legal notice)"},
      "license_url": "https://www.mivau.gob.es/ministerio/aviso-legal",
      "attribution": {"en": "Data source: Ministerio de Vivienda y Agenda Urbana (Spain)"}
    },
    "period": {"en": "2005–2026 (2026: Q1–Q2)"},
    "retrieved": "2026-12-21",
    "last_checked": "2026-12-21",
    "source_updated": "2026-09-17",
    "checked": {"en": "On 2026-12-21, all 24,861 quarterly appraisals in the shared catalogue exactly match the ministry's workbook. They produce 6,395 annual means using decimal half-up rounding to one decimal. Adds 172 rows for 23 municipalities without changing any of the previous 6,223 rows. Cells marked n.r and the Q2 2013 artefact 15 are not representative values. An index without a 2007 baseline stays blank."},
    "verification": {
      "status": "recorded",
      "last_checked": "2026-12-21",
      "source_last_updated": "2026-09-17",
      "source_terms_checked": "2026-12-16",
      "next_expected_update": null,
      "freshness": "unknown",
      "comparison_limit": null
    },
    "revision": {
      "id": "fde82b4aeff3e91448a4a2e7db2ddfb5c484613c7e5a3fef660829294c79d417",
      "data_sha256": "97c9b881a760d65665ef3a5393f7801dd4598f13142d04d7c03393fab39d3da1"
    }
  },
  "columns": [
    {
      "name": "territory",
      "type": "territory",
      "label": {"en": "Territory"}
    },
    {
      "name": "name",
      "type": "text",
      "label": {"en": "Municipality"}
    },
    {
      "name": "year",
      "type": "year",
      "label": {"en": "Year"}
    },
    {
      "name": "value_eur_m2",
      "type": "number",
      "unit": "EUR/m²",
      "label": {"en": "Appraised value"}
    },
    {
      "name": "quarters",
      "type": "integer",
      "label": {"en": "Quarters with data"}
    }
  ],
  "total": 22,
  "offset": 0,
  "returned": 2,
  "rows": [
    {
      "territory": "ES:ine:47186",
      "name": "Valladolid",
      "year": 2026,
      "value_eur_m2": 1896.2,
      "quarters": 2
    },
    {
      "territory": "ES:ine:47186",
      "name": "Valladolid",
      "year": 2025,
      "value_eur_m2": 1694.6,
      "quarters": 4
    }
  ]
}
```
<!-- END GENERATED: example -->

`get_territory` and `compare_territories` return the same things figure by figure: each one has its `value`, `unit`, `period`, `territory`, `source` (with `name`, `url` and `license`) and `as_of`. A finding carries each of its figures with its unit, the datasets they come from and what the finding does not say.

## Datasets

<!-- BEGIN GENERATED: datasets -->
57 datasets, read from [`https://data.evoost.ai/api/v1/datasets`](https://data.evoost.ai/api/v1/datasets).

| Dataset | Title | Source | Period | Grain | Countries |
|---|---|---|---|---|---|
| [`es-protected-housing-qualifications`](https://data.evoost.ai/en/datasets/es-protected-housing-qualifications) | Protected housing: provisional and definitive approvals | Ministerio de Vivienda y Agenda Urbana (MIVAU) | Q1 2008 – Q2 2026; 2026 ends in June | Territory and quarter | Spain |
| [`international-house-price-indices`](https://data.evoost.ai/en/datasets/international-house-price-indices) | Residential property prices: BIS nominal and real indices | Bank for International Settlements (BIS) | Q1 2010 – Q2 2026 | Country and quarter | Spain, Portugal, Romania |
| [`international-housing-cost-overburden`](https://data.evoost.ai/en/datasets/international-housing-cost-overburden) | Housing cost overburden in Spain, Portugal and Romania | Eurostat | 2007–2025, common window | One country and survey year | Spain, Portugal, Romania |
| [`international-overcrowding`](https://data.evoost.ai/en/datasets/international-overcrowding) | Housing overcrowding in Spain, Portugal and Romania | Eurostat | 2007–2025, common window | One country and survey year | Spain, Portugal, Romania |
| [`pt-house-price-index-quarterly`](https://data.evoost.ai/en/datasets/pt-house-price-index-quarterly) | Portugal house price index, quarterly | Eurostat | Q1 2008 – Q2 2026 | Portugal and a quarter | Portugal |
| [`pt-dwelling-permits-monthly`](https://data.evoost.ai/en/datasets/pt-dwelling-permits-monthly) | Portugal dwelling permits index, monthly | Eurostat | January 1995 – October 2026 | Portugal and a month | Portugal |
| [`pt-municipal-home-sales`](https://data.evoost.ai/en/datasets/pt-municipal-home-sales) | Home sales and sale prices by municipality in Portugal | Instituto Nacional de Estatística (Portugal) | Q4 2019 – Q2 2026 | Territory and ending quarter of the rolling window | Portugal |
| [`pt-municipal-new-rents`](https://data.evoost.ai/en/datasets/pt-municipal-new-rents) | Rents on new leases by municipality in Portugal | Instituto Nacional de Estatística (Portugal) | Q1 2020 – Q2 2026 | Territory and ending quarter of the rolling window | Portugal |
| [`pt-municipal-housing-construction`](https://data.evoost.ai/en/datasets/pt-municipal-housing-construction) | Dwellings permitted and completed by municipality in Portugal | Instituto Nacional de Estatística (Portugal) | 2011–2025 | Territory and calendar year | Portugal |
| [`pt-municipal-resident-population`](https://data.evoost.ai/en/datasets/pt-municipal-resident-population) | Resident population by municipality in Portugal | Instituto Nacional de Estatística (Portugal) | 2021–2025 | Territory and reference year | Portugal |
| [`pt-municipal-census-households`](https://data.evoost.ai/en/datasets/pt-municipal-census-households) | Households in the 2021 census by municipality in Portugal | Instituto Nacional de Estatística (Portugal) | 2021 Census | Territory in the 2021 Census | Portugal |
| [`es-quorum-affordability-index`](https://data.evoost.ai/en/datasets/es-quorum-affordability-index) | Quórum housing affordability index, 306 municipalities | eVoost AI | 2026 (inputs dated 2024 to 2026) | a municipality | Spain |
| [`es-appraised-value-municipalities`](https://data.evoost.ai/en/datasets/es-appraised-value-municipalities) | Appraised home value by municipality, 2005–2026 | Ministerio de Vivienda y Agenda Urbana (MIVAU) | 2005–2026 (2026: Q1–Q2) | a municipality and a year | Spain |
| [`es-residential-construction-cost`](https://data.evoost.ai/en/datasets/es-residential-construction-cost) | Construction cost of residential buildings, Spain, 2005–2026 | Eurostat | 2005–2026 (2026: Q1–Q3) | a country and a year | Spain |
| [`es-home-sales-new-existing`](https://data.evoost.ai/en/datasets/es-home-sales-new-existing) | Sales of new and existing homes, Spain, 2007–2026 | Instituto Nacional de Estadística (INE) | 2007–2026 (2026: January to October) | a country and a year | Spain |
| [`es-fixed-mortgage-rate`](https://data.evoost.ai/en/datasets/es-fixed-mortgage-rate) | Average fixed rate on home mortgages, Spain, 2009–2026 | Instituto Nacional de Estadística (INE) | January 2009 – October 2026 | a country and a month | Spain |
| [`es-house-price-index`](https://data.evoost.ai/en/datasets/es-house-price-index) | House price index, new and existing homes, Spain, 2007–2025 | Instituto Nacional de Estadística (INE) | 2007–2025 | a country and a year | Spain |
| [`es-house-price-index-quarterly`](https://data.evoost.ai/en/datasets/es-house-price-index-quarterly) | House price index by quarter and region, Spain, 2007–2026 | Instituto Nacional de Estadística (INE) | first quarter of 2007 to third quarter of 2026 | a territory and a quarter | Spain |
| [`es-rent-price-index`](https://data.evoost.ai/en/datasets/es-rent-price-index) | Rent price index by municipality, province and region, Spain, 2011–2024 | Instituto Nacional de Estadística (INE) | 2011–2024 | a territory and a year | Spain |
| [`es-home-sales-monthly`](https://data.evoost.ai/en/datasets/es-home-sales-monthly) | Home sales by month, province and region, Spain, 2007–2026 | Instituto Nacional de Estadística (INE) | January 2007 to October 2026 | a territory and a month | Spain |
| [`es-home-mortgages-monthly`](https://data.evoost.ai/en/datasets/es-home-mortgages-monthly) | Mortgages on homes by month, province and region, Spain, 2003–2026 | Instituto Nacional de Estadística (INE) | January 2003 to October 2026 | a territory and a month | Spain |
| [`es-tourist-dwellings`](https://data.evoost.ai/en/datasets/es-tourist-dwellings) | Tourist dwellings by municipality, province and region, Spain, 2020–2026 | Instituto Nacional de Estadística (INE) | 13 counts, August 2020 to May 2026: February and August until August 2024; May and November since November 2024 | a territory and a count (a month) | Spain |
| [`es-tourist-apartments-municipalities`](https://data.evoost.ai/en/datasets/es-tourist-apartments-municipalities) | Tourist apartments · occupancy, stay and activity by tourist point | Instituto Nacional de Estadística (INE) | January 2023–October 2026 | a municipal tourist point and a month | Spain |
| [`es-hotel-tourism-municipalities`](https://data.evoost.ai/en/datasets/es-hotel-tourism-municipalities) | Hotel overnight stays and travelers by tourist point | Instituto Nacional de Estadística (INE) | January 2025–November 2026 | a municipal tourist point and a month | Spain |
| [`es-domestic-tourism-municipalities`](https://data.evoost.ai/en/datasets/es-domestic-tourism-municipalities) | Interprovincial domestic tourism by destination municipality | Instituto Nacional de Estadística (INE) | January 2025–October 2026; months omitted by INE remain missing | a destination municipality and a month | Spain |
| [`es-domestic-tourism-origins`](https://data.evoost.ai/en/datasets/es-domestic-tourism-origins) | Which municipalities domestic tourists come from | Instituto Nacional de Estadística (INE) | October 2026, latest published sheet; not an annual total | an origin municipality, a destination municipality and a month | Spain |
| [`es-inbound-tourism-municipalities`](https://data.evoost.ai/en/datasets/es-inbound-tourism-municipalities) | Inbound tourism by municipality · 2025 historical series | Instituto Nacional de Estadística (INE) | January–December 2025; discontinued experimental series | a destination municipality and a month | Spain |
| [`es-inbound-tourism-origins`](https://data.evoost.ai/en/datasets/es-inbound-tourism-origins) | Which countries tourists came from · December 2025 | Instituto Nacional de Estadística (INE) | December 2025; neither a full-year profile nor continued with FRONTUR | an origin category, a destination municipality and a month | Spain |
| [`pt-municipal-census-dwellings`](https://data.evoost.ai/en/datasets/pt-municipal-census-dwellings) | Dwellings and occupancy in Portugal, 2021 census | Instituto Nacional de Estatística (Portugal) | 2021 census | a municipality or the country in the 2021 census | Portugal |
| [`es-catalonia-resident-workers`](https://data.evoost.ai/en/datasets/es-catalonia-resident-workers) | Affiliated people by residence, Catalonia, 2021–2026 | Institut d'Estadística de Catalunya (Idescat) | January 2021 – November 2026 | a municipality and a month | Spain |
| [`es-catalonia-workplace-affiliations`](https://data.evoost.ai/en/datasets/es-catalonia-workplace-affiliations) | Affiliations by contribution-account location, Catalonia, 2026 | Institut d'Estadística de Catalunya (Idescat) | March – September 2026, quarter-end observations | a municipality and an observation month | Spain |
| [`es-catalonia-disposable-income`](https://data.evoost.ai/en/datasets/es-catalonia-disposable-income) | Gross disposable income per inhabitant, Catalonia, 2010–2023 | Institut d'Estadística de Catalunya (Idescat) | 2010–2023; 2023 provisional | a municipality and a year | Spain |
| [`es-municipal-household-income`](https://data.evoost.ai/en/datasets/es-municipal-household-income) | Net household income by municipality, Spain, 2015–2024 | Instituto Nacional de Estadística (INE) | 2015–2024; final observations | a municipality and a year | Spain |
| [`es-households-territorial`](https://data.evoost.ai/en/datasets/es-households-territorial) | Households by size, region and province, 2021–2026 | Instituto Nacional de Estadística (INE) | 1 January 2021 – 1 October 2026 | a territory and a date | Spain |
| [`es-households-by-size`](https://data.evoost.ai/en/datasets/es-households-by-size) | Households by size, Spain, 2021–2026 | Instituto Nacional de Estadística (INE) | 1 January 2021 – 1 October 2026 | a country and a quarter | Spain |
| [`es-household-projection-by-size`](https://data.evoost.ai/en/datasets/es-household-projection-by-size) | Household projection by size, Spain, 2026–2041 | Instituto Nacional de Estadística (INE) | 2026–2041 | a country and a year | Spain |
| [`es-household-tenure-by-age`](https://data.evoost.ai/en/datasets/es-household-tenure-by-age) | Households that own or rent their home, by age, Spain, 2004–2025 | Instituto Nacional de Estadística (INE) | 2004–2025 | a country and a year | Spain |
| [`es-urban-land-price`](https://data.evoost.ai/en/datasets/es-urban-land-price) | Price of urban land, Spain, 2004–2026 | Ministerio de Vivienda y Agenda Urbana (MIVAU) | 2004–2026 (2026: Q1–Q3) | a territory (country, region or province) and a year | Spain |
| [`es-home-permits-and-completions-monthly`](https://data.evoost.ai/en/datasets/es-home-permits-and-completions-monthly) | Homes with a permit for new construction and homes completed by month, province and region, Spain, 1991–2026 | Ministerio de Transportes y Movilidad Sostenible | November 1991 to September 2026 | a territory (country, region or province) and a month | Spain |
| [`es-declared-flat-rent-municipalities`](https://data.evoost.ai/en/datasets/es-declared-flat-rent-municipalities) | Declared flat rents by municipality, 2011–2024 | Ministerio de Vivienda y Agenda Urbana (MIVAU) | 2011–2024; Navarra from 2021, Gipuzkoa from 2022 and Álava and Bizkaia in 2024 only | a municipality and a year | Spain |
| [`es-catalonia-signed-rent-municipalities`](https://data.evoost.ai/en/datasets/es-catalonia-signed-rent-municipalities) | Signed rent in Catalonia by municipality, 2005–2026 | Generalitat de Catalunya. Departament de Territori, Habitatge i Transició Ecològica | 2005–2026 for Catalonia and its provinces; 2007–2026 for municipalities (2026: January–June) | a territory (Catalonia, province or municipality) and a year | Spain |
| [`es-catalonia-housing-starts-municipalities`](https://data.evoost.ai/en/datasets/es-catalonia-housing-starts-municipalities) | Homes started and completed in Catalonia by municipality, 1990–2025 | Generalitat de Catalunya. Departament de Territori, Habitatge i Transició Ecològica | 1990–2025 | a territory (Catalonia, province or municipality) and a year | Spain |
| [`es-balearic-islands-planned-homes-municipalities`](https://data.evoost.ai/en/datasets/es-balearic-islands-planned-homes-municipalities) | Homes planned in development land, by municipality: Balearic Islands | Ministerio de Vivienda y Agenda Urbana (MIVAU) | Release of 26 November 2026. Each municipality's information reaches the day in its row: between December 2017 and December 2025 | a territory (province or municipality) | Spain |
| [`es-municipal-population`](https://data.evoost.ai/en/datasets/es-municipal-population) | Official population by Spanish municipality, 1998–2026 | Instituto Nacional de Estadística (INE) | 1 January 1998 – 1 January 2026 | A municipality at 1 January | Spain |
| [`es-municipal-home-transactions`](https://data.evoost.ai/en/datasets/es-municipal-home-transactions) | Home transactions by municipality, 2004–2026 | Ministerio de Vivienda y Agenda Urbana (MIVAU) | 2004 Q1 – 2026 Q3; latest quarter provisional, not a complete year | A municipality in a quarter | Spain |
| [`es-lived-density-municipalities`](https://data.evoost.ai/en/datasets/es-lived-density-municipalities) | Lived density by municipality, Spain, Census 2021 | Eurostat | Census 2021 (1 January 2021) | A municipality in the 2021 census | Spain |
| [`es-planned-homes-municipalities`](https://data.evoost.ai/en/datasets/es-planned-homes-municipalities) | Homes planned in development land by municipality, Spain | Ministerio de Vivienda y Agenda Urbana (MIVAU) | Release of 26 November 2026; each row retains its own information date | A municipality in an SIU release | Spain |
| [`es-balearic-islands-population-municipalities`](https://data.evoost.ai/en/datasets/es-balearic-islands-population-municipalities) | Official population by municipality, Balearic Islands, 2021–2026 | Instituto Nacional de Estadística (INE) | 1 January 2021 – 1 January 2026 | a territory (province or municipality) and a year | Spain |
| [`es-balearic-protected-housing-stock`](https://data.evoost.ai/en/datasets/es-balearic-protected-housing-stock) | Homes with active official housing protection in the Balearic Islands | Observatori de l'Habitatge de les Illes Balears (OHIB). Govern de les Illes Balears | 1980–2025, published historical series | One autonomous community and year | Spain |
| [`es-balearic-islands-strategic-residential-projects`](https://data.evoost.ai/en/datasets/es-balearic-islands-strategic-residential-projects) | Strategic residential projects: homes each one provides for, Balearic Islands | Observatori de l'Habitatge de les Illes Balears (OHIB). Govern de les Illes Balears | Data updated by the observatory in 2026, read on 3 December 2026 | a project | Spain |
| [`es-grid-plan-2030-residential-bays`](https://data.evoost.ai/en/datasets/es-grid-plan-2030-residential-bays) | Transmission grid bays reserved for housing, Spain's 2030 electricity plan | Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO) | Expected to enter service between 2026 and 2030; those the plan gives as already in service (PES) carry no year | a substation, a voltage, a purpose and an expected year | Spain |
| [`ae-abu-dhabi-residential-completions`](https://data.evoost.ai/en/datasets/ae-abu-dhabi-residential-completions) | Residential units completed in the Emirate of Abu Dhabi, by quarter, 2022–2026 | Statistics Centre - Abu Dhabi (SCAD) | Q1 2022 to Q2 2026 | the emirate and a quarter | United Arab Emirates |
| [`ae-abu-dhabi-population`](https://data.evoost.ai/en/datasets/ae-abu-dhabi-population) | Population of the Emirate of Abu Dhabi, 1960–2025 | Statistics Centre - Abu Dhabi (SCAD) | 1960–2025 (the regions, from 2006) | the emirate and a year | United Arab Emirates |
| [`ae-abu-dhabi-population-projection`](https://data.evoost.ai/en/datasets/ae-abu-dhabi-population-projection) | Population projection for the Emirate of Abu Dhabi, 2024–2040 | Statistics Centre - Abu Dhabi (SCAD) | 2024, 2025, 2030, 2035 and 2040 | the emirate and a year | United Arab Emirates |
| [`ae-abu-dhabi-land-and-buildings`](https://data.evoost.ai/en/datasets/ae-abu-dhabi-land-and-buildings) | Plots of land, buildings and units in the Emirate of Abu Dhabi, by quarter, 2026 | Statistics Centre - Abu Dhabi (SCAD) | Q1 and Q2 2026 | the emirate and a quarter | United Arab Emirates |
| [`ro-homes-completed-by-county`](https://data.evoost.ai/en/datasets/ro-homes-completed-by-county) | Homes completed in Romania, by county, 1990–2025 | Institutul Național de Statistică (INS) | 1990–2025 (the counties, from 1994) | a territory (the country, a county or the Municipality of Bucharest) and a year | Romania |
| [`ro-resident-population-by-county`](https://data.evoost.ai/en/datasets/ro-resident-population-by-county) | Resident population of Romania, by county, 2003–2026 | Institutul Național de Statistică (INS) | 2003–2026 (the counties, from 2012) | a territory (the country, a county or the Municipality of Bucharest) and a year | Romania |
<!-- END GENERATED: datasets -->

Each id links to the page of the dataset, with its columns, its source, what was checked and the file to download.

## Tools

<!-- BEGIN GENERATED: tools -->
29 tools, read from `tools/list`. The descriptions are the server's own. Every one is annotated as read-only (`readOnlyHint: true`).

| Tool | What it does |
|---|---|
| `screen_markets` | Interactive market discovery with a complete text fallback. Screens all Spanish provinces using endorsed new-build units, completions and registered new-home sales. Defaults to rising endorsements and falling new-home sales. Filters exact changes before stable sorting and pagination, excludes incompatible/missing geography explicitly, and compares up to three eligible provinces. Returns complete twelve-month windows, history, alternative explanations, source editions, immutable method, fixed/live report and export links. Reuse the returned editions and cutoff on follow-up queries. A signal is not commercial demand, absorption, risk or an investment recommendation. |
| `list_regulations` | Same reviewed index as /regulations and GET /api/v1/regulations. Returns bilingual summaries, exact record IDs, jurisdiction, territorial exclusions, official sources, review dates and links. Only reviewed legislation is included; statistical country coverage does not imply regulatory coverage. Not a complete legal register, a list of open calls or legal advice. |
| `get_regulation` | Same record as /regulations/{id} and GET /api/v1/regulations/{id}. Returns the bilingual reading, national and territorial scope, article-level official sources, publication/effective/consolidation/review dates, programme-specific conditions and immutable reading links. Distinguish the national framework from regional agreements and procedures. The effective date is not an open-call date. Not legal advice, planning compliance, available funding or a property's/person's eligibility. Review dates are independent of statistical editions. |
| `get_flex_living_context` | Same report as /flex-living and GET /api/v1/flex-living. One Spanish tourist point: observed tourist-apartment occupancy calendar, mean stay, guest nights, capacity, original provisional flags and separately dated municipal housing context. Omit territory for a labelled Madrid example. The places field lists supported tourist points, not necessarily current observations. lastObservedOccupancyPeriod is the last non-null local occupancy month in the selected edition, or null; it never fills a missing selected month. Optional period selects an exact published month; editions pins all sources. INE warns against direct year comparisons: no annual growth, pooled seasonal forecast, flex occupancy, achieved flex rent or monthly-lease share is inferred. Returns explicit unmeasured operating indicators, method, immutable evidence and CSV links. Separate dated regulatoryContext explains RD 326/2026 (BOE): programme scope, permanent protection, minimum rental term and regional procedures, never grant eligibility. CSV is occupancy history, not the legal context. |
| `get_housing_trends` | Same housing-first report as /trends and GET /api/v1/trends. Compare up to three Spanish municipalities: appraised values, rents, population, construction and other covered public indicators. Select a dataset for its municipal map and history; the signal board retains each source's own latest date. Default focus period is the latest with complete observations, with the latest source date also returned; exact-year change is withheld for partial, missing or incompatible coverage or a nonpositive baseline. Optional editions pins the complete dataset-to-SHA256 mapping. Omit territories for a labelled Madrid/Barcelona/Gijon example. Tourism is secondary context, not buyer demand. No opportunity score, forecast, absorption or provincial substitution. Includes source notes and immutable evidence/CSV links. |
| `get_municipal_outlook_2027` | One to three Spanish municipalities, with optional complete pinned source editions. Same outlook as the page and REST: exact-year historical changes with missing/partial comparisons withheld, evidence-linked local hypotheses and continuity/reversal/commercial-divergence scenarios. National household context is an explicitly separate, frozen official INE projection for 2026 to 2027, never allocated locally. No municipal forecast, probabilities, opportunity score, latent-demand estimate, absorption or second-home inference. Returns raw observations, source dates, qualifiers, method and fixed links. |
| `get_municipal_market` | One to three distinct municipalities in the same country; use find_territory for IDs. All available verified observed municipal series, every measure at its source edition's latest period, explicit missing cells and partial periods, history links, source qualifiers, editions and CSV. Never substitutes provinces or older figures. Optional editions pins the complete dataset-to-SHA256 selection returned by an earlier call. For conditional 2027 scenarios in Spain use get_municipal_outlook_2027. Not commercial absorption, days to sell, buyer intent or a forecast; source dates and definitions differ. |
| `get_provincial_outlook_2027` | Archived evidence for compatibility, not the current web outlook: use get_municipal_outlook_2027 for that. Fixed edition prepared 21 December 2026, not a forecast or full-year close. Three contrasts across 48 provinces and four exclusions retain their fixed inputs. Optional province lists its municipalities with public data; municipality adds separate current municipal_context without distributing provincial counts. Includes evidence editions and CSV; page links now open the unified municipal outlook. No absorption, days-to-sell or second-home inference. |
| `get_housing_cycle` | BIS nominal or CPI-deflated real national housing indices, currently ES/PT/RO. Returns chart-ready percent change from an exact common starting quarter, original indices and flags, common end date, latest period by country, calculation, limitations, immutable evidence and CSV/page links. Default: all reviewed countries, real mode, full common period. Index levels are NOT absolute prices, affordability or investment returns. No local breakdown, interpolation or forecast. |
| `list_atlas` | Available maps, datasets, measures, periods and explicit household share measures. Includes Spain's provinces and province-scoped IGN municipal maps. Each dataset declares compatible map IDs; municipal maps have explicit registry parents. Select a local dataset, never substitute a provincial observation. Use get_atlas. |
| `get_atlas` | Same computation as the atlas: source value, household-category share, or percent change from an exact positive baseline. Returns every mapped territory including missing reasons, source values, qualifiers, fixed all-period colour domain, provenance and fixed/live embed links. Partial and incompatible geography are never mapped as comparable values. Use list_atlas first. |
| `get_household_profile` | Household-size counts, shares and percentage-point changes at the latest source date versus the exact year-earlier date, with source qualifiers and edition. No bedroom requirements or buyer preferences. Unsupported territory returns an explicit tool error, never a parent proxy. |
| `list_series` | Without arguments, lists public datasets with one dated row per territory. Pass dataset to get exact measures, periods, territorial IDs and provenance; optionally revision for a retained edition. Projections have kind=projection, including their baseline years. Use get_series for chart/table-ready values, never invent a territorial breakdown. |
| `get_series` | The exact data behind the visual explorer: one measure, 1–3 distinct territories of the same country and level, optional exact from/to periods and retained revision. The Eurostat EU-SILC overburden and overcrowding series also accept multiple national totals. Returns nulls and missing reasons, partial coverage, original qualifiers, source, licence and edition-pinned chart/CSV/JSON links. Do not compare changes across series breaks. No interpolation, aggregation, forecast or claim that selected markets are equivalent. A projection remains labelled, including its baseline. Use list_series first. |
| `list_countries` | Countries covered by eVoost Data, with their currency, territorial levels, official code lists (schemes) and how many datasets and territories each has. Call it first to learn what coverage exists. |
| `list_datasets` | The public datasets, optionally for one country or topic (affordability, prices, costs, sales, financing, households, land, supply, population, employment, income). Returns id, title, description, period, source and licence. Use describe_dataset for the columns. |
| `describe_dataset` | Everything about one dataset: columns with types and units, source and origin table, licence, period, coverage, when it was retrieved, how it was checked against the source, download links and how to cite it. |
| `query` | Rows of a dataset filtered on its declared columns (no SQL). Operators: eq, ne, gt, gte, lt, lte, in, contains. Returns at most 1000 rows per call with the total, plus the source, licence and check of the dataset. Example: dataset es-appraised-value-municipalities, where [{column: "territory", op: "eq", value: "ES:ine:28079"}, {column: "year", op: "gte", value: 2020}]. |
| `find_territory` | Looks up territories (municipalities, provinces, regions, countries) by name, ignoring accents and case, and returns their ids. Always call it before get_territory or compare_territories when you only have a name. |
| `get_territory` | The latest figure of every measure in every dataset that covers a territory. Each figure carries its unit, period, source, licence and the date it was retrieved, and `coverage` when its period is not complete (a year with quarters: 2 is half a year), so a figure can be quoted with them. A territory can be a municipality, a province, a region or a country. |
| `get_housing_activity` | Cross-dataset provincial analysis: permits, completions and registered new-home sales over common twelve-month windows. Includes a bilingual reading, joint-direction persistence, explicitly unproven hypotheses, household composition with matching construction periods and endpoint flags, and changes between retained dataset editions (new periods, revisions, removals and missing baselines). review.url opens the printable committee brief; review.saved_url preserves current public editions. Pass review.baseline on a later call to compare current evidence against those editions, not to reconstruct an old interpretation or a visit history. REST supports format=csv or format=markdown with lang=es\|en. All include evidence, versioned methods and review conditions, identical to the web and REST API. Household sizes do not establish buyer preferences or a recommended dwelling mix. Never present hypotheses as established causes, reservations, absorption, available stock or a forecast. Cádiz and Málaga have incompatible geography and no joint interpretation. Choose up to two comparison provinces; they are not automatically equivalent markets. |
| `get_households_and_completions` | Official household stocks and gross completion counts for an identical supported Spanish region or province. Complete calendar years only, endpoint status, annual history, exact source editions, interpretation limits and review conditions. Not a housing deficit, suppressed demand, purchasing power or a forecast. Municipalities are not supported; never substitute a parent territory without saying so. |
| `compare_territories` | The latest value of one measure for distinct territories in the same country and at the same geographic level, from one dataset and with an identical period and coverage. Rejects missing figures and incompatible comparisons instead of silently ranking them. Source qualifiers remain attached. |
| `get_definition` | The definitions and thresholds behind the indicators of a country (who the person is, which flat, which mortgage, the effort limits), each with the official source that sets it. A threshold applies only in its own country. |
| `cite` | Text, APA and BibTeX citations in Spanish and English with an explicit access date and exact edition, the publisher's required attribution, licence, original source and recorded verification dates. A missing check date is null, never retrieval; a recorded check is not live monitoring. Call it when quoting a figure. |
| `get_dataset_quality` | Numeric validity, nulls, zeros, units and observed ranges in the served edition. Not publisher certification or an invented statistical outlier score. |
| `get_dataset_history` | Retained evidence editions and related correction notices. Retrieval is not the publisher's revision publication date; this is not the publisher's complete changelog. |
| `get_status` | Served catalogue gaps, recorded pending source updates and anonymous read-only usage limits. Not live source or uptime monitoring; no SLA. |
| `list_findings` | Findings published by eVoost Data, newest first: one sentence each, in Spanish and English, with the day it was published (`published`) and the last day it changed (`updated`), every figure behind it, the datasets it uses and what it does not say. The figures are recomputed from the datasets on every call. |
<!-- END GENERATED: tools -->

The server's own instructions to a model are short: start with `list_countries` and `list_datasets`, use `find_territory` to turn a place name into an id before `get_territory` or `compare_territories`, quote every figure with its unit, period and source, and call `cite` for the citation line.

## Findings

<!-- BEGIN GENERATED: findings -->
24 findings published. Each one, with its chart, how to read it and what it does not say, is at [data.evoost.ai/en/findings](https://data.evoost.ai/en/findings); the same list comes from the `list_findings` tool and from [`https://data.evoost.ai/api/v1/findings`](https://data.evoost.ai/api/v1/findings).
<!-- END GENERATED: findings -->

## How to connect

### Portable plugin and research skill

The root [`plugin.json`](plugin.json) and [`mcp.json`](mcp.json) form an
[Agent Plugins 1.1.0](https://agent-plugins.org/specification) package for clients
that implement that format. It configures the real remote, anonymous MCP
connection and includes the [evidence-aware research skill](skills/evoost-data/SKILL.md).
It requests no credentials, local executable, hook or write permission.
This is not an assertion of approval in any app directory.

For a skill-aware coding agent, install the official repository's skill:

```sh
npx skills add evoost-ai/evoost-data-mcp --skill evoost-data
```

Review the files before approving an installation. Availability in this repository
does not prove that a third-party directory has indexed it.

Dedicated documentation: [API](https://data.evoost.ai/en/developers/api),
[MCP](https://data.evoost.ai/en/developers/mcp),
[MCP Apps](https://data.evoost.ai/en/developers/mcp-apps),
[quickstart](https://data.evoost.ai/en/developers/quickstart),
and [capabilities](https://data.evoost.ai/api/v1/capabilities).
The [official SDK and CLI repository](https://github.com/evoost-ai/evoost-data-sdk)
tracks npm publication separately; no package is claimed published before it is.

Every client needs the same three facts: the address is `https://data.evoost.ai/mcp`, the transport is Streamable HTTP and there is nothing to sign in to. What changes is where each one keeps them. The steps below were checked against each client's own documentation on 6 December 2026; the link under each one goes to the page they come from. The Claude Code, Gemini CLI and Codex commands were also run, and the first two reported the server as connected. Ready files are in [`examples/`](examples/).

### Claude (web and desktop)

Claude adds a remote server as a custom connector. It belongs to your account, so one connector serves the web and the desktop app.

1. Open [Customize > Connectors](https://claude.ai/customize/connectors).
2. Click "+ Add", then "Add custom connector".
3. Enter `https://data.evoost.ai/mcp` and click "Continue".
4. Check the name Claude filled in.
5. Under "Sign-in method", choose "No sign-in".
6. Click "Add".

To use it in a conversation, open the "+" button of the chat box, then "Connectors". On Team and Enterprise plans an Owner adds the connector first, in Organization settings > Connectors ("Add", then "Custom", then "Web"), and each member connects from Customize > Connectors.

Documentation: [Get started with custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

### ChatGPT

On the web, ChatGPT uses a remote server through a plugin:

1. Open [ChatGPT Plugins](https://chatgpt.com/plugins).
2. Select the plus button, then "Add custom MCP server".
3. Enter a name and a description.
4. Under "Connection", enter `https://data.evoost.ai/mcp`.
5. The server needs no authentication. Review the warning and select "I understand and want to continue".
6. Select "Create as a plugin" and review the tools it found.

Then install the plugin, start a new conversation, type `@` and select it. OpenAI's page notes that account and workspace policies apply to adding custom servers.

In the ChatGPT desktop app: open Settings, select "MCP servers", then "Add server"; enter a name, choose "Streamable HTTP" and give the address; save and select "Restart". The desktop app shares this configuration with Codex (below).

Documentation: [Connect and test your plugin](https://developers.openai.com/plugins/deploy/connect-chatgpt) and [Model Context Protocol](https://developers.openai.com/codex/mcp).

### Claude Code

```sh
claude mcp add --transport http evoost-data https://data.evoost.ai/mcp
```

That adds it for you in the current project. Add `--scope user` to have it in every project, or `--scope project` to write it to a `.mcp.json` at the root of the project that the team can commit ([`examples/claude-code/.mcp.json`](examples/claude-code/.mcp.json)):

```json
{
  "mcpServers": {
    "evoost-data": {
      "type": "http",
      "url": "https://data.evoost.ai/mcp"
    }
  }
}
```

`claude mcp list` shows whether it connected; inside Claude Code, `/mcp`.

Documentation: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp).

### Cursor

[![Add eVoost Data to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=evoost-data&config=eyJ1cmwiOiJodHRwczovL2RhdGEuZXZvb3N0LmFpL21jcCJ9)

The button opens Cursor's install link, which asks before installing. GitHub does not let a page link to `cursor://`, so the button goes through cursor.com; this is the link itself:

```
cursor://anysphere.cursor-deeplink/mcp/install?name=evoost-data&config=eyJ1cmwiOiJodHRwczovL2RhdGEuZXZvb3N0LmFpL21jcCJ9
```

By hand, put this in `~/.cursor/mcp.json` to have it in every project, or in `.cursor/mcp.json` inside one project ([`examples/cursor/mcp.json`](examples/cursor/mcp.json)):

```json
{
  "mcpServers": {
    "evoost-data": {
      "url": "https://data.evoost.ai/mcp"
    }
  }
}
```

Documentation: [Model context protocol (MCP)](https://cursor.com/docs/context/mcp) and [MCP install links](https://cursor.com/docs/context/mcp/install-links). Both addresses now lead to docs.grok.com, where the application is called Grok Build; the files and the link scheme keep the Cursor name.

### VS Code (GitHub Copilot)

[![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_server-0098FF?style=flat-square)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522evoostData%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fdata.evoost.ai%252Fmcp%2522%257D)
[![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_server-24bfa5?style=flat-square)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522evoostData%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fdata.evoost.ai%252Fmcp%2522%257D)

The buttons open VS Code's install link, which shows the server's details so that you can review the configuration before installing. VS Code documents that link as an integration with the editor. For a configuration that Copilot reads on its own, it documents these two ways.

In the editor: run "Chat: Open Customizations" from the Command Palette, select "MCP Servers", then "Add Server" in the "User" group; choose "HTTP (HTTP or Server-Sent Events)", enter `https://data.evoost.ai/mcp`, give it the id `evoostData` and select "Global", then "Copilot Global".

By hand, in `~/.copilot/mcp-config.json` to have it in every workspace, or in a `.mcp.json` at the root of a workspace to share it ([`examples/vscode/mcp-config.json`](examples/vscode/mcp-config.json)):

```json
{
  "mcpServers": {
    "evoostData": {
      "type": "http",
      "url": "https://data.evoost.ai/mcp",
      "tools": ["*"]
    }
  }
}
```

VS Code's documentation says that `.vscode/mcp.json`, with a top-level `servers` object, is the format of its older Local harness, which is deprecated: use the files above for a new configuration.

Documentation: [Add and use MCP servers in VS Code](https://code.visualstudio.com/docs/agent-customization/mcp-servers), [MCP configuration reference](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) and [installation URLs](https://code.visualstudio.com/api/extension-guides/ai/mcp#create-an-mcp-installation-or-lookup-url).

### Gemini CLI

```sh
gemini mcp add --transport http evoost-data https://data.evoost.ai/mcp
```

That writes to `.gemini/settings.json` in the current project; with `-s user` it writes to `~/.gemini/settings.json`. By hand, in either file ([`examples/gemini-cli/settings.json`](examples/gemini-cli/settings.json)):

```json
{
  "mcpServers": {
    "evoost-data": {
      "httpUrl": "https://data.evoost.ai/mcp"
    }
  }
}
```

The command writes the address as `"url"` with `"type": "http"`; the documentation gives `httpUrl` for the same thing, and Gemini CLI 0.72.0 connected with both. `gemini mcp list` shows whether it connected; inside Gemini CLI, `/mcp`.

Documentation: [MCP servers with Gemini CLI](https://geminicli.com/docs/tools/mcp-server/).

### Codex

```sh
codex mcp add evoost-data --url https://data.evoost.ai/mcp
```

Or by hand in `~/.codex/config.toml` ([`examples/codex/config.toml`](examples/codex/config.toml)):

```toml
[mcp_servers.evoost-data]
url = "https://data.evoost.ai/mcp"
```

`codex mcp list` shows the configured servers; in the terminal interface, `/mcp`. The Codex extension for editors and the ChatGPT desktop app read the same file.

Documentation: [Model Context Protocol](https://developers.openai.com/codex/mcp).

### Windsurf

Windsurf has been called Devin Desktop since June 2026, and its documentation has moved to docs.devin.ai. Its servers are kept in a file: `~/.config/devin/mcp_config.json` to have this one in every project, or `.devin/mcp_config.json` inside one project ([`examples/windsurf/mcp_config.json`](examples/windsurf/mcp_config.json)):

```json
{
  "mcpServers": {
    "evoost-data": {
      "url": "https://data.evoost.ai/mcp"
    }
  }
}
```

With the Devin CLI, which reads the same files:

```sh
devin mcp add evoost-data https://data.evoost.ai/mcp
```

That saves it for you in the current project (`.devin/mcp_config.local.json`); `-s user` and `-s project` write to the two files above.

The "Customize" page of the application, under "MCPs", lists the servers it has loaded.

Documentation: [Devin Local customizations](https://docs.devin.ai/desktop/devin-local/customizations) and [MCP configuration](https://docs.devin.ai/cli/extensibility/mcp/configuration).

### Any other client

Give it the address and, if it asks, the transport (Streamable HTTP; some clients call it `http`) and no authentication. This is the configuration the portal itself publishes on its [developers page](https://data.evoost.ai/en/developers) ([`examples/other/mcp.json`](examples/other/mcp.json)):

```json
{
  "mcpServers": {
    "evoost-data": {
      "type": "http",
      "url": "https://data.evoost.ai/mcp"
    }
  }
}
```

A client that only starts local servers over stdio cannot use this address directly.

## What you can ask

Each of these was put to the server with real tool calls on 6 December 2026, and the server answered it. The second column is the path that gave the answer.

| Question | How the server answers it |
|---|---|
| How many years of median income does an 80 m² flat cost in Málaga? | `find_territory`, then `get_territory`: `years_of_income` in `es-quorum-affordability-index` |
| How many square metres does one income pay for in Madrid, and in Barcelona? | `list_findings`: the figures of the finding `square-metres-on-one-income` |
| Are homes in Valladolid appraised above or below their 2007 value? | `find_territory`, then `query` on `es-appraised-value-municipalities` (`value_eur_m2` and `index_2007`) |
| How many homes were completed in Abu Dhabi in the latest quarter? | `find_territory`, then `get_territory` with `ae-abu-dhabi-residential-completions` |
| What population does Abu Dhabi project for 2040? | `query` on `ae-abu-dhabi-population-projection` |
| What share of the households aged 30 to 44 own their home in Spain, year by year? | `query` on `es-household-tenure-by-age` (`owned_30_44_pct`) |
| How has the price of urban land in the Balearic Islands moved since 2007? | `find_territory`, then `query` on `es-urban-land-price` |
| How many homes were completed in Cluj county, year by year? | `find_territory`, then `query` on `ro-homes-completed-by-county` |
| How much has the cost of building homes in Spain risen since 2007? | `query` on `es-residential-construction-cost` (`index_2007`) |
| How do I cite the dataset behind that figure? | `cite` |

Two readings to keep in mind, in the portal's own words: an appraised value is not a sale price, and income is net income per consumption unit, not a salary. The age groups of the tenure dataset are those of the household's reference person: it counts households already formed, not people.

## Try it without an assistant

The server speaks JSON-RPC over HTTP `POST`, so `curl` is enough. List the tools:

```sh
curl -s https://data.evoost.ai/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Turn a name into a territory id:

```sh
curl -s https://data.evoost.ai/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"find_territory","arguments":{"query":"Valladolid","country":"ES"}}}'
```

[`examples/try.sh`](examples/try.sh) runs these and a few more calls in a row. The same data is also a REST API, described in an [OpenAPI document](https://data.evoost.ai/openapi.json):

```sh
curl -s "https://data.evoost.ai/api/v1/territories?q=Madrid"
```

## Technical details

<!-- BEGIN GENERATED: server -->
| | |
|---|---|
| Address | `https://data.evoost.ai/mcp` |
| Transport | Streamable HTTP (`streamable-http` in the server card) |
| Server | `evoost-data` (eVoost Data), version 1.0.0 |
| Protocol versions | `2025-11-25`, `2025-06-18`, `2025-03-26` |
| Capabilities | `tools`, `resources` |
| Resources | [eVoost Data: discover markets](ui://evoost-data/market-screening-v1.html), [eVoost Data llms.txt](https://data.evoost.ai/llms.txt) |
<!-- END GENERATED: server -->

- **No authentication.** No key, no account, no OAuth; the first call works without credentials.
- **Read-only.** There are no write tools.
- **`POST` only.** A `GET` to the address answers 405. The calls in this guide were answered as `application/json`, with no session to keep, and `tools/list` and `tools/call` worked without a previous `initialize`.
- **Two forms of each result.** A tool result has a text block (one summary line, then the JSON) and the same JSON as `structuredContent`.
- **Errors say what to fix.** A call the server cannot serve comes back as a result with `isError: true` and a sentence such as «Unknown dataset nope. Use list_datasets.». An unknown tool is a JSON-RPC error. In the REST API, errors follow the problem format of RFC 9457.
- **No prompts.** The server offers tools and the resource listed above.

Limits of the open plan:

<!-- BEGIN GENERATED: limits -->
- 120 requests every 60 seconds per client (`rate_limit` at [`https://data.evoost.ai/api/v1`](https://data.evoost.ai/api/v1)).
- At most 1000 rows per `query` call (the maximum of `limit` in its input schema); the answer carries `total`, and `offset` pages through the rest.
<!-- END GENERATED: limits -->

Origin, non-cacheable answers may include instance-local `RateLimit` headers.
Shared CDN responses do not expose a cached counter as a live quota; the limit
is best effort per client and origin instance, not an account-wide allowance.
Beyond an enforced limit the answer is 429 with `Retry-After`. The portal's [pricing page](https://data.evoost.ai/en/pricing) adds that the open plan has no bulk delivery and no service commitment, and that anything beyond it is agreed with eVoost.

More for developers and agents: the [developers page](https://data.evoost.ai/en/developers), the [guide for agents](https://data.evoost.ai/agents.md), [`llms.txt`](https://data.evoost.ai/llms.txt), the [server card](https://data.evoost.ai/.well-known/mcp/server-card.json) and the REST API at `https://data.evoost.ai/api/v1`.

This repository also carries a [`server.json`](server.json) for the official MCP registry. The entry is pending: the server is not published there yet.

## Licence and citation

eVoost's own texts and derived data are published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): they can be used, commercially too, by citing the source. This guide is under the same licence ([`LICENSE`](LICENSE)).

Each source keeps its own conditions. They are stated on every dataset and come with its figures in `license`; `query`, `describe_dataset` and `cite` add the link to them in `license_url`. The source data and the thresholds belong to the bodies named there; the calculations on top of them are eVoost's own. None of those bodies takes part in the portal, sponsors it or endorses it.

To cite, quote the figure with its unit, its period and its source. The `cite` tool returns the citation line of a dataset in Spanish and English, with the attribution its publisher requires, its licence and the link to the original. The page of each dataset carries the citation ready.

## Privacy

The portal's [privacy page](https://data.evoost.ai/en/privacy) says, as read on 6 December 2026:

- The site has no accounts, no cookies, no analytics and no advertising, and loads nothing from third parties.
- With each request, its servers receive the IP address and the identifier of the browser or program making it. They are used to deliver the answer, to keep the service secure and to limit abusive use of the API: requests are counted per IP address, in memory, for one minute. They are not used to identify anyone or to build profiles, and they are not combined with any other data.
- The site is served from Google Cloud, in the European Union (Belgium), behind Google's content delivery network. Access logs are kept for 30 days.
- The data it publishes is aggregate statistics from official sources. It contains no personal data and does not allow any person to be identified.

The one piece of personal data the site keeps is the email address of whoever asks to receive its findings by email; the same page explains how it is handled.

## Where to report an error

If a figure does not add up, write to [hello@evoost.ai](mailto:hello@evoost.ai) with the page and the figure. The portal checks it against the original source and, if it was wrong, the correction appears on its [corrections page](https://data.evoost.ai/en/corrections) with its date. That page covers the MCP server too.

If the error is in this guide (a configuration that no longer works, a step that has changed), open an issue in this repository.

## What it is not

- It is not a gateway to every table of every statistics office. It is a small catalogue of datasets, each one compared with its original before it is published. The [datasets](#datasets) table is the whole of it.
- It is not listings, asking prices or the value of one specific home. It is aggregate statistics, not a valuation.
- It has nothing about a person.
- It does not cover countries other than those `list_countries` returns.
- It does not make a model right. A model can still misread an answer: pick the wrong territory, compare a half year with a full one, or treat an appraised value as a sale price. That is why each value carries its link. When the figure matters, follow it.

## About this repository

The tables of datasets and tools, the count of findings, the example answer, the limits and the server details are not typed by hand. [`scripts/update_readme.py`](scripts/update_readme.py) reads them from the live server and API and rewrites what sits between the `GENERATED` markers; a [workflow](.github/workflows/update.yml) runs it every day and commits only when something changed. If the server does not answer, or answers something the script does not expect, it stops without writing.

```sh
python3 scripts/update_readme.py
```

The [integration workflow](.github/workflows/integration.yml) runs
`python3 -m unittest discover -s scripts -p 'test_*.py'` on pull requests and
pushes. It connects using the packaged configuration without credentials and
checks the skill's actual tools against the live, read-only server.

## En español

[eVoost Data](https://data.evoost.ai/es) es el portal de datos abiertos de eVoost AI: estadística oficial de vivienda y los indicadores calculados con ella, con la fuente en cada cifra. Su servidor MCP permite que un asistente de IA liste los conjuntos de datos, busque un territorio, consulte las filas y cite cada cifra con su unidad, su periodo, su fuente y su licencia. Es remoto, de solo lectura y gratis, sin clave y sin registro. Hoy cubre España, el emirato de Abu Dabi y Rumanía.

```
https://data.evoost.ai/mcp
```

Este repositorio es la guía del servidor, no su código. Las tablas de [conjuntos de datos](#datasets) y de [herramientas](#tools) de arriba se generan cada día a partir del servidor.
Incluye un plugin portátil y una [skill de investigación](skills/evoost-data/SKILL.md)
con reglas para resolver territorios, conservar ediciones y citar cifras sin
inventar datos. Las instrucciones de cada cliente siguen siendo válidas; publicar
estos ficheros no significa haber sido aprobado en su directorio de apps. Las tablas de [conjuntos de datos](#datasets) y de [herramientas](#tools) de arriba se generan cada día a partir del servidor.

Cómo conectarlo. En todos los casos hacen falta los mismos tres datos: la dirección, el transporte Streamable HTTP y ningún inicio de sesión.

- **Claude (web y escritorio):** en [Customize > Connectors](https://claude.ai/customize/connectors), «+ Add», «Add custom connector», pegar la dirección y elegir «No sign-in».
- **ChatGPT:** en [ChatGPT Plugins](https://chatgpt.com/plugins), el botón «+», «Add custom MCP server», pegar la dirección y «Create as a plugin». En la aplicación de escritorio: Settings, «MCP servers», «Add server», «Streamable HTTP».
- **Claude Code:** `claude mcp add --transport http evoost-data https://data.evoost.ai/mcp`
- **Cursor:** el botón de [su apartado](#cursor), o el fichero `~/.cursor/mcp.json`.
- **VS Code (GitHub Copilot):** los botones de [su apartado](#vs-code-github-copilot), o el fichero `~/.copilot/mcp-config.json`.
- **Gemini CLI:** `gemini mcp add --transport http evoost-data https://data.evoost.ai/mcp`
- **Codex:** `codex mcp add evoost-data --url https://data.evoost.ai/mcp`
- **Windsurf (ahora Devin Desktop):** el fichero `~/.config/devin/mcp_config.json`.
- **Cualquier otro cliente:** la dirección, transporte Streamable HTTP y sin autenticación.

Los ficheros listos para copiar están en [`examples/`](examples/), y los pasos de cada cliente, con el enlace a su documentación, en [How to connect](#how-to-connect).

Los textos y los datos derivados de eVoost se publican con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es); cada fuente conserva sus condiciones, que vienen en cada respuesta. Para avisar de un error en una cifra: [hello@evoost.ai](mailto:hello@evoost.ai). En el portal: [desarrolladores](https://data.evoost.ai/es/developers), [método](https://data.evoost.ai/es/method) y [privacidad](https://data.evoost.ai/es/privacy).
