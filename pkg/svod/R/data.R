#' Russian Regional Core Panel (2001-2024)
#'
#' Annual panel of 85 non-overlapping Russian federal subjects covering nine
#' flagship demographic and economic measures (population, Gross Regional
#' Product, GRP per capita, total/female/male life expectancy at birth, average
#' monthly nominal wage, unemployment rate, and poverty rate). Already
#' deduplicated out of the box (combined Tyumen and Arkhangelsk parent rows
#' removed so national sums never double-count); use [svod_dedupe_regions()]
#' when working with raw Rosstat tables from [svod_get()].
#'
#' @format A data frame with 17 columns:
#' \describe{
#'   \item{oktmo, okato}{Character classification codes preserving leading zeros.}
#'   \item{territory_ru}{Original Russian federal subject name.}
#'   \item{year}{Integer calendar year (2001-2024).}
#'   \item{is_nested_parent, is_nested_child, nested_group}{Flags separating
#'     combined oblasts (with autonomous okrugs) from constituent parts; see
#'     [svod_dedupe_regions()].}
#'   \item{merger_backcast}{Logical flag for 2005-2008 merged regions retroactively
#'     combined by the provider.}
#'   \item{population_thousands}{End-of-year population estimate, thousand persons.}
#'   \item{grp_million_rub, grp_per_capita_rub}{Gross Regional Product in current
#'     basic prices (million RUB and RUB per capita).}
#'   \item{life_expectancy_total, life_expectancy_female, life_expectancy_male}{Period
#'     life expectancy at birth in years.}
#'   \item{avg_monthly_wage_rub}{Average monthly nominal accrued wage in RUB.}
#'   \item{unemployment_pct, poverty_pct}{Unemployment rate and share of population
#'     below the poverty line in percent.}
#' }
#' @source Rosstat, processed by To Be Precise (`v20260313`, CC BY 4.0,
#'   \url{https://creativecommons.org/licenses/by/4.0/}). Svod selected nine
#'   core indicators, pivoted to wide format, and added nested-territory flags.
#' @examples
#' head(russia_regions_core)
#' r2023 <- subset(russia_regions_core, year == 2023)
#' sum(r2023$grp_million_rub, na.rm = TRUE)
"russia_regions_core"

#' Post-Soviet and Eastern European Transition Panel (1990-2025)
#'
#' Annual comparative panel covering 15 former Soviet republics and 6 Central
#' and Eastern European states across demographic and macroeconomic indicators
#' from 1990 to 2025.
#'
#' @format A data frame with 756 rows and 13 columns:
#' \describe{
#'   \item{iso3, country, region_group}{ISO 3166-1 alpha-3 code, country name,
#'     and analytical subregion.}
#'   \item{year}{Integer calendar year (1990-2025).}
#'   \item{population, life_expectancy, fertility_rate, infant_mortality, urban_pct}{Demographic
#'     indicators from World Bank World Development Indicators.}
#'   \item{gdp_per_capita_maddison}{Real GDP per capita in 2011 USD (Maddison Project Database 2023).}
#'   \item{gdp_per_capita_wdi_const, gdp_growth_pct, inflation_cpi_pct}{Constant-price GDP per capita,
#'     annual GDP growth, and CPI inflation from World Bank WDI.}
#' }
#' @source World Bank World Development Indicators (CC BY 4.0; UN WPP, national
#'   statistical offices, Eurostat) and Bolt & van Zanden, Maddison Project
#'   Database 2023 (CC BY 4.0). Do not splice retrospective national estimates
#'   directly onto historical Soviet republic counts.
#' @examples
#' rus <- subset(post_soviet_transition, iso3 == "RUS")
#' cols <- c("year", "life_expectancy", "gdp_per_capita_maddison")
#' rus[rus$year %in% c(1990, 1994, 2000, 2019), cols]
"post_soviet_transition"

#' Soviet Union Republic Benchmarks (1979-1991)
#'
#' Verified factual statistical benchmarks for the USSR and its 15 union
#' republics compiled from official Goskomstat USSR statistical yearbooks,
#' preserving original Russian labels, measurement basis, and printed page
#' references.
#'
#' @format A data frame with 480 rows and 11 columns:
#' \describe{
#'   \item{dataset_id}{Source table identifier within Svod.}
#'   \item{entity_level}{`"union"` or `"republic"`. Exclude `"union"` before
#'     summing republic rows.}
#'   \item{name_en, name_ru}{Editorial English and original Russian territory labels.}
#'   \item{period, basis}{Reference date or year and statistical basis (`census`,
#'     `start_of_year`, `annual`, `yearbook`).}
#'   \item{measure, unit, value}{Indicator label, unit of measurement, and numeric value.}
#'   \item{source_page, errata_flag}{Printed page number and optional source review flag.}
#' }
#' @source Goskomstat USSR: *SSSR v tsifrakh v 1989 godu* (Moscow, Finansy i
#'   statistika, 1990), *Narodnoe khozyaistvo SSSR v 1988 g.* (1989), and
#'   *Narodnoe khozyaistvo SSSR v 1990 g.* (1991), consulted via Istmat.
#' @examples
#' pop89 <- subset(ussr_republics, dataset_id == "ussr_population" & period == "1989-01-12")
#' sum(pop89$value[pop89$entity_level == "republic"])
"ussr_republics"

#' Soviet Union 70-Year Statistical Benchmarks (1913-1987)
#'
#' Century-long Soviet benchmark series covering 36 demographic, industrial,
#' agricultural, transport, wage, healthcare, and social class measures from
#' *Narodnoe khozyaistvo SSSR za 70 let* (Moscow, 1987). Official 1987 plan
#' targets are strictly tagged `basis = "plan"` and never silently spliced
#' into reported actuals (`basis = "reported"`).
#'
#' @format A data frame with 292 rows and 12 columns:
#' \describe{
#'   \item{edition_id, source_locator}{Edition code and Istmat reference URL.}
#'   \item{domain, measure_en, measure_ru, unit}{Domain, English and Russian labels, and unit.}
#'   \item{year, basis}{Calendar year (1913-1987) and `"reported"` vs `"plan"`.}
#'   \item{value, raw_value, missing_reason}{Numeric value, original printed token, and missingness reason.}
#'   \item{border_scope}{Explicit note distinguishing pre-1940 and post-1940 USSR territorial borders.}
#' }
#' @source Goskomstat USSR, *Narodnoe khozyaistvo SSSR za 70 let* (Moscow,
#'   Finansy i statistika, 1987), via Istmat (`node/7687`).
#' @examples
#' steel <- subset(ussr_century, measure_en == "Crude steel output" & basis == "reported")
#' steel[, c("year", "value", "unit")]
"ussr_century"

#' Russian Federal Elections by Region and Voting Mode (2000-2024)
#'
#' Regional aggregates across all 11 Russian national elections (6 presidential:
#' 2000, 2004, 2008, 2012, 2018, 2024; 5 parliamentary: 2003, 2007, 2011, 2016,
#' 2021) aggregated directly from over 1.04 million raw precinct rows, keeping
#' offline precincts and online voting aggregates strictly separate.
#'
#' @format A data frame with 991 rows and 22 columns:
#' \describe{
#'   \item{year, election_type, voting_mode, source_id}{Contest year, type,
#'     `"offline_precincts"` vs `"online_aggregate"`, and provenance (`"S18"` or `"S19"`).}
#'   \item{region_ru, in_83_baseline_scope}{Russian region label and whether
#'     included in the 83-region baseline territorial scope.}
#'   \item{precincts, zero_electorate_precincts}{Precinct count and count of
#'     zero-electorate rows.}
#'   \item{registered_voters, turnout_issued, ballots_cast, valid_ballots, invalid_ballots}{Exact
#'     vote counts.}
#'   \item{turnout_issued_pct, turnout_cast_pct}{Issued and cast turnout rates (\%).}
#'   \item{leader_name, leader_votes, leader_share_cast_pct}{Leading candidate/party
#'     counts and share of cast ballots (\%).}
#'   \item{runner_up_name, runner_up_votes, runner_up_share_cast_pct}{Runner-up
#'     counts and share of cast ballots (\%).}
#'   \item{errata_flag}{Flags Sakha 2000 handbook source, online rows, or
#'     non-83-region territories.}
#' }
#' @source Tarasenko, Bogatyrev & Savin (2026), *Russian Election Data (RED)*
#'   (CC BY 4.0, commit `ee9ead07`), supplemented for complete untruncated 2004
#'   and 2021 raw CSVs by Kobak, Shpilkin & Pshenichnikov (`dkobak/elections`,
#'   commit `a6530610`); see [svod_errata()].
#' @examples
#' e24 <- subset(russia_elections, year == 2024 & in_83_baseline_scope)
#' aggregate(ballots_cast ~ voting_mode, data = e24, sum)
"russia_elections"

#' Soviet and Russian Geography Crosswalk Dictionary
#'
#' Authoritative 109-row crosswalk mapping Russian federal subjects, nested
#' Tyumen/Arkhangelsk families, 2005-2008 pre-merger autonomous okrugs, and
#' Soviet union republics across OKTMO, OKATO, ISO 3166-2/ISO3, Russian/English
#' names, Federal Districts, and Cyrillic/English aliases. Backs
#' [svod_match_regions()].
#'
#' @format A data frame with 109 rows and 13 columns.
#' @source Compiled by Svod from Rosstat OKTMO/OKATO tables, UN M49, and
#'   Goskomstat USSR statistical editions.
#' @examples
#' head(svod_regions_dict[, c("entity_id", "oktmo", "name_en", "federal_district")])
"svod_regions_dict"
