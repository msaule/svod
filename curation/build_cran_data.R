# Reproducible builder for svod v0.2.0 bundled CRAN datasets (pkg/svod/data/*.rda)
# and internal package catalog/measures/errata (pkg/svod/R/sysdata.rda).
# Run from svod-project after curation/build_github_releases.py.

private_root <- normalizePath("../svod-private", mustWork = TRUE)
data_dir <- "pkg/svod/data"
dir.create(data_dir, recursive = TRUE, showWarnings = FALSE)

read_u8 <- function(path) {
  read.csv(path, colClasses = "character", na.strings = "", check.names = FALSE,
           encoding = "UTF-8", stringsAsFactors = FALSE)
}

# 1. russia_regions_core (To Be Precise CC BY 4.0 processed Rosstat v20260313)
reg_root <- file.path(private_root, "regions_next/library/data")
pick_reg <- function(ds, ind, colname) {
  x <- read_u8(file.path(reg_root, ds, "data/observations.csv"))
  x <- x[x$indicator == ind, c("oktmo", "okato", "territory", "level", "year", "value"), drop = FALSE]
  names(x)[names(x) == "territory"] <- "territory_ru"
  x$year <- as.integer(x$year)
  x[[colname]] <- suppressWarnings(as.numeric(x$value))
  x$value <- NULL
  # Deduplicate if multiple editions ever existed for same key (keep last non-NA)
  key <- paste(x$oktmo, x$territory_ru, x$year, sep = "\x1f")
  if (anyDuplicated(key)) {
    x <- x[!duplicated(key, fromLast = TRUE), , drop = FALSE]
  }
  x
}

reg_specs <- list(
  list("ru26_14", "Y477110461", "population_thousands"),
  list("ru26_01", "Y477110005", "grp_million_rub"),
  list("ru26_01", "Y477110006", "grp_per_capita_rub"),
  list("ru26_14", "Y477110256", "life_expectancy_total"),
  list("ru26_14", "Y477110257", "life_expectancy_female"),
  list("ru26_14", "Y477110258", "life_expectancy_male"),
  list("ru26_36", "Y477110378", "avg_monthly_wage_rub"),
  list("ru26_34", "Y477110418", "unemployment_pct"),
  list("ru26_36", "Y477110463", "poverty_pct")
)

reg_parts <- lapply(reg_specs, function(s) pick_reg(s[[1]], s[[2]], s[[3]]))
russia_regions_core <- Reduce(function(a, b) {
  merge(a, b, by = c("oktmo", "okato", "territory_ru", "level", "year"), all = TRUE)
}, reg_parts)

# Keep regional level rows (exclude country/federal district aggregates if any)
russia_regions_core <- russia_regions_core[
  tolower(russia_regions_core$level) %in% c("\u0440\u0435\u0433\u0438\u043e\u043d", "region"),
  , drop = FALSE
]

t_low <- tolower(russia_regions_core$territory_ru)
russia_regions_core$is_nested_parent <- grepl("\u0441 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d", t_low, fixed = FALSE)
russia_regions_core$is_nested_child <- grepl("\u0431\u0435\u0437 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d", t_low) |
  grepl("\u0445\u0430\u043d\u0442\u044b-\u043c\u0430\u043d\u0441\u0438\u0439\u0441\u043a|\u044f\u043c\u0430\u043b\u043e-\u043d\u0435\u043d\u0435\u0446\u043a|\u043d\u0435\u043d\u0435\u0446\u043a\u0438\u0439 \u0430\u0432\u0442\u043e\u043d\u043e\u043c", t_low)
russia_regions_core$nested_group <- ifelse(
  grepl("\u0442\u044e\u043c\u0435\u043d\u0441\u043a|\u0445\u0430\u043d\u0442\u044b-\u043c\u0430\u043d\u0441\u0438\u0439\u0441\u043a|\u044f\u043c\u0430\u043b\u043e-\u043d\u0435\u043d\u0435\u0446\u043a", t_low),
  "tyumen",
  ifelse(
    grepl("\u0430\u0440\u0445\u0430\u043d\u0433\u0435\u043b\u044c\u0441\u043a|\u043d\u0435\u043d\u0435\u0446\u043a\u0438\u0439 \u0430\u0432\u0442\u043e\u043d\u043e\u043c", t_low),
    "arkhangelsk",
    NA_character_
  )
)
russia_regions_core$merger_backcast <- russia_regions_core$oktmo %in% c("57000000", "30000000", "76000000", "04000000", "25000000") &
  russia_regions_core$year <= 2008L

col_order_reg <- c(
  "oktmo", "okato", "territory_ru", "year",
  "is_nested_parent", "is_nested_child", "nested_group", "merger_backcast",
  "population_thousands", "grp_million_rub", "grp_per_capita_rub",
  "life_expectancy_total", "life_expectancy_female", "life_expectancy_male",
  "avg_monthly_wage_rub", "unemployment_pct", "poverty_pct"
)
# Deduplicate base panel out of the box: drop combined Tyumen & Arkhangelsk
# parent rows so sums across russia_regions_core never double-count.
russia_regions_core <- russia_regions_core[
  !russia_regions_core$is_nested_parent,
  , drop = FALSE
]
russia_regions_core <- russia_regions_core[
  order(russia_regions_core$oktmo, russia_regions_core$territory_ru, russia_regions_core$year),
  col_order_reg, drop = FALSE
]
rownames(russia_regions_core) <- NULL
stopifnot(nrow(russia_regions_core) > 1500L, !any(russia_regions_core$is_nested_parent), any(russia_regions_core$is_nested_child))
save(russia_regions_core, file = file.path(data_dir, "russia_regions_core.rda"), compress = "xz", version = 3)

# 2. post_soviet_transition (World Bank WDI CC BY 4.0 + Maddison 2023 CC BY 4.0)
ext_root <- file.path(private_root, "extended/data")
wdi_dem <- read_u8(file.path(ext_root, "wdi_demography/data/observations.csv"))
wdi_eco <- read_u8(file.path(ext_root, "wdi_economy/data/observations.csv"))
mpd <- read_u8(file.path(ext_root, "mpd_east/data/observations.csv"))

pick_wdi <- function(df, ind, colname) {
  x <- df[df$indicator == ind, c("iso3", "country", "year", "value"), drop = FALSE]
  x$year <- as.integer(x$year)
  x[[colname]] <- suppressWarnings(as.numeric(x$value))
  x$value <- NULL
  x
}

wdi_parts <- list(
  pick_wdi(wdi_dem, "SP.POP.TOTL", "population"),
  pick_wdi(wdi_dem, "SP.DYN.LE00.IN", "life_expectancy"),
  pick_wdi(wdi_dem, "SP.DYN.TFRT.IN", "fertility_rate"),
  pick_wdi(wdi_dem, "SP.DYN.IMRT.IN", "infant_mortality"),
  pick_wdi(wdi_dem, "SP.URB.TOTL.IN.ZS", "urban_pct"),
  pick_wdi(wdi_eco, "NY.GDP.PCAP.KD", "gdp_per_capita_wdi_const"),
  pick_wdi(wdi_eco, "NY.GDP.MKTP.KD.ZG", "gdp_growth_pct"),
  pick_wdi(wdi_eco, "FP.CPI.TOTL.ZG", "inflation_cpi_pct")
)
post_soviet_transition <- Reduce(function(a, b) merge(a, b, by = c("iso3", "country", "year"), all = TRUE), wdi_parts)

mpd_gdp <- mpd[mpd$measure == "GDP per capita" & as.integer(mpd$year) >= 1990L, c("iso3", "year", "value"), drop = FALSE]
mpd_gdp$year <- as.integer(mpd_gdp$year)
mpd_gdp$gdp_per_capita_maddison <- suppressWarnings(as.numeric(mpd_gdp$value))
mpd_gdp$value <- NULL
post_soviet_transition <- merge(post_soviet_transition, mpd_gdp, by = c("iso3", "year"), all.x = TRUE)

grp_map <- c(
  EST = "Former USSR - Baltic", LVA = "Former USSR - Baltic", LTU = "Former USSR - Baltic",
  RUS = "Former USSR - Slavic/Western", UKR = "Former USSR - Slavic/Western",
  BLR = "Former USSR - Slavic/Western", MDA = "Former USSR - Slavic/Western",
  ARM = "Former USSR - Caucasus", AZE = "Former USSR - Caucasus", GEO = "Former USSR - Caucasus",
  KAZ = "Former USSR - Central Asia", KGZ = "Former USSR - Central Asia",
  TJK = "Former USSR - Central Asia", TKM = "Former USSR - Central Asia", UZB = "Former USSR - Central Asia",
  POL = "Central & Eastern Europe", CZE = "Central & Eastern Europe", SVK = "Central & Eastern Europe",
  HUN = "Central & Eastern Europe", ROU = "Central & Eastern Europe", BGR = "Central & Eastern Europe"
)
post_soviet_transition$region_group <- unname(grp_map[post_soviet_transition$iso3])
col_order_tr <- c(
  "iso3", "country", "region_group", "year",
  "population", "life_expectancy", "fertility_rate", "infant_mortality", "urban_pct",
  "gdp_per_capita_maddison", "gdp_per_capita_wdi_const", "gdp_growth_pct", "inflation_cpi_pct"
)
post_soviet_transition <- post_soviet_transition[
  order(post_soviet_transition$iso3, post_soviet_transition$year),
  col_order_tr, drop = FALSE
]
rownames(post_soviet_transition) <- NULL
stopifnot(nrow(post_soviet_transition) == 756L, length(unique(post_soviet_transition$iso3)) == 21L)
save(post_soviet_transition, file = file.path(data_dir, "post_soviet_transition.rda"), compress = "xz", version = 3)

# 3. ussr_republics (verified factual Soviet statistical counts across 15 republics + USSR)
pop <- read_u8(file.path(ext_root, "ussr_population/data/observations.csv"))
u_pop <- data.frame(
  dataset_id = "ussr_population",
  entity_level = pop$level,
  name_en = pop$name_en,
  name_ru = pop$name_ru,
  period = pop$reference_date,
  basis = pop$basis,
  measure = "Population (present)",
  unit = "thousand persons",
  value = as.numeric(pop$population_thousands),
  source_page = as.integer(pop$source_page),
  errata_flag = NA_character_,
  stringsAsFactors = FALSE
)

load_rep_table <- function(ds_id) {
  x <- read_u8(file.path(ext_root, ds_id, "data/observations.csv"))
  data.frame(
    dataset_id = ds_id,
    entity_level = x$level,
    name_en = x$label_en,
    name_ru = x$label_ru,
    period = x$year,
    basis = "annual",
    measure = x$measure,
    unit = x$unit,
    value = suppressWarnings(as.numeric(x$value)),
    source_page = suppressWarnings(as.integer(x$page)),
    errata_flag = NA_character_,
    stringsAsFactors = FALSE
  )
}

yb_root <- file.path(private_root, "yearbooks/library/data")
load_yb_rep <- function(ds_id) {
  x <- read_u8(file.path(yb_root, ds_id, "data/observations.csv"))
  data.frame(
    dataset_id = ds_id,
    entity_level = x$level,
    name_en = NA_character_,
    name_ru = x$territory,
    period = x$year,
    basis = "yearbook",
    measure = x$measure,
    unit = x$unit,
    value = suppressWarnings(as.numeric(x$value)),
    source_page = NA_integer_,
    errata_flag = ifelse(nzchar(x$source_flag), x$source_flag, NA_character_),
    stringsAsFactors = FALSE
  )
}

ussr_republics <- rbind(
  u_pop,
  load_rep_table("ussr_republic_grain"),
  load_rep_table("ussr_republic_yield"),
  load_rep_table("ussr_republic_output"),
  load_yb_rep("su_sex_1987"),
  load_yb_rep("su_pensions_1991")
)
rownames(ussr_republics) <- NULL
stopifnot(nrow(ussr_republics) == 480L)
save(ussr_republics, file = file.path(data_dir, "ussr_republics.rda"), compress = "xz", version = 3)

# 4. ussr_century (1913-1987 century-long Soviet benchmarks from Narhoz za 70 let)
cent_raw <- read_u8(file.path(private_root, "evidence/narhoz70/ussr_century_1913_1987.csv"))
ussr_century <- data.frame(
  edition_id = cent_raw$edition_id,
  domain = cent_raw$domain,
  measure_en = cent_raw$measure_en,
  measure_ru = cent_raw$measure_ru,
  unit = cent_raw$unit,
  year = as.integer(cent_raw$year),
  basis = cent_raw$basis,
  value = suppressWarnings(as.numeric(cent_raw$value)),
  raw_value = cent_raw$raw_value,
  missing_reason = ifelse(nzchar(cent_raw$missing_reason), cent_raw$missing_reason, NA_character_),
  border_scope = cent_raw$border_scope,
  source_locator = cent_raw$source_locator,
  stringsAsFactors = FALSE
)
rownames(ussr_century) <- NULL
stopifnot(nrow(ussr_century) == 292L)
save(ussr_century, file = file.path(data_dir, "ussr_century.rda"), compress = "xz", version = 3)

# 5. russia_elections (2000-2024 all 11 national elections by region and voting mode)
el_raw <- read_u8(file.path(private_root, "evidence/s18_ee9ead07/rus_elections_regional.csv"))
russia_elections <- data.frame(
  year = as.integer(el_raw$year),
  election_type = el_raw$election_type,
  voting_mode = el_raw$voting_mode,
  source_id = el_raw$source_id,
  region_ru = el_raw$region_ru,
  in_83_baseline_scope = el_raw$in_83_baseline_scope == "true",
  precincts = as.integer(el_raw$precincts),
  zero_electorate_precincts = as.integer(el_raw$zero_electorate_precincts),
  registered_voters = as.numeric(el_raw$registered_voters),
  turnout_issued = as.numeric(el_raw$turnout_issued),
  ballots_cast = as.numeric(el_raw$ballots_cast),
  valid_ballots = as.numeric(el_raw$valid_ballots),
  invalid_ballots = as.numeric(el_raw$invalid_ballots),
  turnout_issued_pct = suppressWarnings(as.numeric(el_raw$turnout_issued_pct)),
  turnout_cast_pct = suppressWarnings(as.numeric(el_raw$turnout_cast_pct)),
  leader_name = el_raw$leader_name,
  leader_votes = as.numeric(el_raw$leader_votes),
  leader_share_cast_pct = suppressWarnings(as.numeric(el_raw$leader_share_cast_pct)),
  runner_up_name = el_raw$runner_up_name,
  runner_up_votes = as.numeric(el_raw$runner_up_votes),
  runner_up_share_cast_pct = suppressWarnings(as.numeric(el_raw$runner_up_share_cast_pct)),
  errata_flag = ifelse(nzchar(el_raw$errata_flag), el_raw$errata_flag, NA_character_),
  stringsAsFactors = FALSE
)
rownames(russia_elections) <- NULL
stopifnot(nrow(russia_elections) == 991L, length(unique(russia_elections$year)) == 11L)
save(russia_elections, file = file.path(data_dir, "russia_elections.rda"), compress = "xz", version = 3)

# 6. svod_regions_dict (Soviet & Russian geography crosswalk)
gd_raw <- read_u8(file.path(private_root, "evidence/svod_regions_dict.csv"))
svod_regions_dict <- data.frame(
  entity_id = gd_raw$entity_id,
  entity_type = gd_raw$entity_type,
  oktmo = ifelse(is.na(gd_raw$oktmo), "", gd_raw$oktmo),
  okato = ifelse(is.na(gd_raw$okato), "", gd_raw$okato),
  iso_code = ifelse(is.na(gd_raw$iso_code), "", gd_raw$iso_code),
  name_ru = gd_raw$name_ru,
  name_en = gd_raw$name_en,
  federal_district = gd_raw$federal_district,
  is_nested_parent = gd_raw$is_nested_parent == "true",
  is_nested_child = gd_raw$is_nested_child == "true",
  nested_group = ifelse(is.na(gd_raw$nested_group), "", gd_raw$nested_group),
  merger_note = ifelse(is.na(gd_raw$merger_note), "", gd_raw$merger_note),
  aliases = ifelse(is.na(gd_raw$aliases), "", gd_raw$aliases),
  stringsAsFactors = FALSE
)
rownames(svod_regions_dict) <- NULL
stopifnot(nrow(svod_regions_dict) == 109L)
save(svod_regions_dict, file = file.path(data_dir, "svod_regions_dict.rda"), compress = "xz", version = 3)

# 7. Internal package sysdata: 145-table catalog, 3,135 regional measures, curated archival errata
cat_file <- file.path(private_root, "gh-release-staging/data-v0.3.0/catalog_v0.3.0.csv")
stopifnot(file.exists(cat_file))
.svod_catalog <- read_u8(cat_file)
.svod_catalog$rows <- as.integer(.svod_catalog$rows)
.svod_catalog$reported <- as.integer(.svod_catalog$reported)
.svod_catalog$missing <- as.integer(.svod_catalog$missing)
.svod_catalog$csv_gz_bytes <- as.numeric(.svod_catalog$csv_gz_bytes)
rownames(.svod_catalog) <- NULL
stopifnot(nrow(.svod_catalog) == 145L)

m_raw <- read_u8(file.path(reg_root, "measures.csv"))
.svod_measures <- data.frame(
  dataset_id = m_raw$dataset_id,
  indicator = m_raw$indicator,
  measure_ru = m_raw$measure_ru,
  unit_ru = m_raw$unit_ru,
  section_ru = m_raw$section_ru,
  reported = as.integer(m_raw$reported),
  last_reported = m_raw$last_reported,
  stringsAsFactors = FALSE
)
rownames(.svod_measures) <- NULL

# Precompute ASCII-folded offline search text per dataset for millisecond svod_search()
fold_ascii <- function(s) chartr("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", s)
by_ds <- split(
  paste(.svod_measures$indicator, .svod_measures$measure_ru, .svod_measures$section_ru),
  .svod_measures$dataset_id
)
extra_txt <- vapply(.svod_catalog$dataset_id, function(id) {
  if (id %in% names(by_ds)) paste(by_ds[[id]], collapse = " ") else ""
}, character(1L), USE.NAMES = FALSE)
.svod_search_text <- fold_ascii(paste(
  .svod_catalog$dataset_id, .svod_catalog$title, .svod_catalog$domain,
  .svod_catalog$library, .svod_catalog$period, .svod_catalog$license_bucket, extra_txt
))

.svod_errata <- data.frame(
  erratum_id = c(
    "ERR-1991-01", "ERR-1991-02", "ERR-1991-03", "ERR-1991-04",
    "ERR-1991-05", "ERR-1991-06", "ERR-1991-07", "ERR-1991-08",
    "ERR-REG-01", "ERR-REG-02", "ERR-ELEC-01", "ERR-ELEC-02", "ERR-ELEC-03"
  ),
  dataset_id = c(
    "su_territories_1991", "su_territories_1991", "su_territories_1991", "su_territories_1991",
    "su_territories_1991", "su_territories_1991", "su_territories_1991", "su_territories_1991",
    "ru26_01", "rus_regions_08", "rus_elections_regional", "rus_elections_regional", "rus_elections_regional"
  ),
  territory = c(
    "\u0421\u0421\u0421\u0420", "\u0420\u0421\u0424\u0421\u0420",
    "\u0421\u0430\u0440\u0430\u0442\u043e\u0432\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c",
    "\u041c\u0438\u043d\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c",
    "\u041b\u0430\u0442\u0432\u0438\u0439\u0441\u043a\u0430\u044f / \u0422\u0430\u0434\u0436\u0438\u043a\u0438\u0441\u0442\u0430\u043d / \u0410\u0440\u043c\u0435\u043d\u0438\u044f",
    "\u041f\u0440\u0438\u043c\u043e\u0440\u0441\u043a\u0438\u0439 \u043a\u0440\u0430\u0439",
    "\u0433. \u041a\u0438\u0435\u0432", "\u041b\u0438\u0442\u043e\u0432\u0441\u043a\u0430\u044f \u0420\u0435\u0441\u043f\u0443\u0431\u043b\u0438\u043a\u0430",
    "Tyumen & Arkhangelsk families", "Perm / Kamchatka / Zabaykalsky Krai",
    "Russia (2024 presidential)", "Sakha (Yakutia) & Chechnya (2000)", "Russia (2004 & 2021 raw CSVs)"
  ),
  kind = c(
    "original_print_misprint", "original_print_misprint", "original_print_misprint", "original_print_misprint",
    "original_print_misprint", "html_ocr_error", "html_ocr_error", "html_ocr_error",
    "nested_geography_oktmo_shift", "merger_backcast", "voting_mode_scope", "handbook_arithmetic_and_coverage",
    "upstream_file_truncation"
  ),
  printed_or_raw = c(
    "96381 (rural, p. 68)", "146543 (total) & 6,7 (density, p. 68)", "662 (rural, p. 70)", "625 (rural, p. 71)",
    "26,9% / 66,6% / 66,2% & 31,6% (p. 73)", "1\u042d,9 (Istmat HTML)", "l58,8 (Istmat HTML)", "25S5 (Istmat HTML)",
    "OKTMO 11000000/71000000 shared; 71600000 dropped", "Post-merger names backcast to 2000-2001",
    "Offline 83-region turnout 75.09% vs 76.79% incl. 27 online rows", "791 hand-digitized Sakha rows; Chechnya absent in 2000",
    "RED commit ee9ead07 raw_votes/2004.csv (4.66MB) & 2021.csv (12MiB) truncated mid-line"
  ),
  reconciled_or_note = c(
    "98381 (290077 - 191696; p. 67 prints 98,4M; bold 8->6 print error in 1991 yearbook)",
    "148543 (p. 67 prints 148543; 109799+38744; density 8,7; bold 8->6 print error)",
    "682 (2708 - 2026; 25.2% rural share matches 682)",
    "825 (1598 - 773; 51.6% rural share matches 825)",
    "28,9% / 68,6% / 68,2% & 31,8% (bold 8->6 print error in 1991 yearbook)",
    "13,9 on printed p. 68 scan (smudged digit)",
    "158,8 on printed p. 71 scan (brace touched digit 1)",
    "2565 on printed p. 73 scan (3728 - 1163)",
    "Use svod_dedupe_regions() to avoid double-counting nested oblasts and autonomous okrugs",
    "2005-2008 oblast/okrug mergers retroactively combined by provider",
    "Keep offline precincts and online regional aggregates separate; declare territorial scope",
    "Flag Sakha arithmetic anomalies before summing; do not infer missing 2000 Chechnya returns",
    "Svod sourced complete 2004 (31.3MB) and 2021 (33.6MB) CSVs from S19 (dkobak/elections @ a6530610) with explicit source_id='S19'"
  ),
  source_evidence = c(
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, pp. 67-68",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, pp. 67-68",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 70",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 71",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 73",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 68",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 71",
    "Narodnoe khozyaistvo SSSR v 1990 g., Moscow 1991, p. 73",
    "Svod regional vintage comparison (rus_regions_08 vs ru26_01, 2001-2021)",
    "Svod regional vintage comparison (rus_regions_08 vs ru26_01)",
    "S18 RED raw CSV audit (commit ee9ead07, 2024.csv + 2024-electronic-voting.csv)",
    "S18 RED KNOWN_ISSUES.md and 2000_sakha.csv audit",
    "Direct HEAD/tail byte audit of RED commit ee9ead07 vs Kobak commit a6530610 (2026-12-18)"
  ),
  stringsAsFactors = FALSE
)

save(.svod_catalog, .svod_measures, .svod_search_text, .svod_errata, file = "pkg/svod/R/sysdata.rda", compress = "xz", version = 3)

cat("Built bundled datasets:\n")
for (f in c("pkg/svod/data/russia_regions_core.rda", "pkg/svod/data/post_soviet_transition.rda",
            "pkg/svod/data/ussr_republics.rda", "pkg/svod/data/ussr_century.rda",
            "pkg/svod/data/russia_elections.rda", "pkg/svod/data/svod_regions_dict.rda",
            "pkg/svod/R/sysdata.rda")) {
  cat(sprintf("  %s : %.1f KiB\n", f, file.size(f) / 1024))
}
