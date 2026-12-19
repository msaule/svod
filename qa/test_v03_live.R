# Live end-to-end verification of svod 0.3.0 from built source tarball against the
# local GitHub Releases staging mirror (no external network required).
archive <- normalizePath("svod_0.3.0.tar.gz", mustWork = TRUE)
mirror <- normalizePath("../svod-private/gh-release-staging/data-v0.3.0", mustWork = TRUE)

lib <- tempfile("svod-lib-030-")
cache <- tempfile("svod-cache-030-")
dir.create(lib, recursive = TRUE)
dir.create(cache, recursive = TRUE)
on.exit(unlink(c(lib, cache), recursive = TRUE), add = TRUE)

install.packages(archive, lib = lib, repos = NULL, type = "source", quiet = TRUE)
library(svod, lib.loc = lib)

# 1. Verify all 6 bundled offline flagship datasets & offline catalog
stopifnot(
  identical(as.character(packageVersion("svod")), "0.3.0"),
  nrow(russia_regions_core) == 2040L,
  !any(russia_regions_core$is_nested_parent),
  nrow(post_soviet_transition) == 756L,
  nrow(ussr_republics) == 480L,
  nrow(ussr_century) == 292L,
  nrow(russia_elections) == 991L,
  nrow(svod_regions_dict) == 109L,
  nrow(svod_catalog()) == 146L,
  identical(svod_search("Y477110005")$dataset_id, "ru26_01"),
  "rus_elections_regional" %in% svod_search("elections")$dataset_id,
  "ussr_century_1913_1987" %in% svod_search("1913")$dataset_id
)

# 2. Verify domain helpers offline: region matching, dedupe, vintage comparison
matched <- svod_match_regions(c("Moscow", "01000000", "RSFSR", "11000000"), to = "name_en", report = TRUE)
stopifnot(
  identical(matched$matched[1:3], c("Moscow", "Altai Krai", "RSFSR")),
  is.na(matched$matched[4]),
  unname(matched$summary["ambiguous"]) == 1L
)

# 3. One-line svod_get() across collections via local data-v0.3.0 staging mirror
options(svod.mirror = mirror, svod.cache_dir = cache)

pensions <- svod_get("su_pensions_1991", quiet = TRUE)
stopifnot(nrow(pensions) == 80L, length(svod_cite(pensions)) >= 2L,
          nrow(svod_sources(pensions)) == 1L, nrow(svod_codebook(pensions)) == ncol(pensions))

elec <- svod_get("rus_elections_regional", years = 2024, quiet = TRUE)
stopifnot(nrow(elec) > 80L, all(elec$year == 2024L), any(elec$voting_mode == "online_aggregate"))

century <- svod_get("ussr_century_1913_1987", quiet = TRUE)
stopifnot(nrow(century) == 292L, sum(century$basis == "plan") == 22L)

bis <- svod_get("bis_policy", years = 2022:2025, area = "RU", quiet = TRUE)
stopifnot(nrow(bis) == 48L, all(bis$area == "RU"), all(bis$year %in% 2022:2025))

grp_v2 <- svod_get("ru26_01", years = 2019:2020, indicator = "Y477110005", quiet = TRUE)
grp_v1 <- svod_get("rus_regions_08", years = 2019:2020, indicator = "08010000", quiet = TRUE)
stopifnot(nrow(grp_v2) > 150L, nrow(grp_v1) > 150L)
v1_reg <- subset(grp_v1, tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d")
v2_reg <- subset(grp_v2, tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d")
cmp <- svod_compare_vintages(v1_reg, v2_reg, by = c("oktmo", "year"), value_col = "value")
stopifnot(unname(cmp$summary["exact"]) + unname(cmp$summary["revised"]) > 100L)

# 4. Municipal panel assembly helper (one-line 8-table join + accounting balance)
mp <- svod_municipal_panel(years = 2022:2024, quiet = TRUE)
stopifnot(nrow(mp) > 5000L, all(c("population_jan1", "births", "deaths", "net_migration", "balance_gap") %in% names(mp)))

# 5. Offline cache hit test (unreachable mirror -> cached dataset still loads & SHA-verifies!)
options(svod.mirror = "http://127.0.0.1:1")
pensions_cached <- svod_get("su_pensions_1991", quiet = TRUE)
stopifnot(identical(pensions_cached, pensions))

# 6. Archival errata & backward-compatible svod_open()
stopifnot(nrow(svod_errata()) >= 13L, nrow(svod_errata("rus_elections_regional")) == 3L)
ex_rel <- svod_open(system.file("extdata", "example", package = "svod", lib.loc = lib))
stopifnot(nrow(svod_get(ex_rel)) == 6L, nrow(svod_example()) == 6L)

cat("PASS svod 0.3.0 live end-to-end verification (6 datasets, geography crosswalk, vintage compare, municipal panel, one-line fetch, offline cache hit, errata, svod_open).\n")
