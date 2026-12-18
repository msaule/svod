# Live end-to-end verification of svod 0.2.0 from built source tarball against the
# local GitHub Releases staging mirror (no external network required).
archive <- normalizePath("svod_0.2.0.tar.gz", mustWork = TRUE)
mirror <- normalizePath("../svod-private/gh-release-staging/data-v0.2.0", mustWork = TRUE)

lib <- tempfile("svod-lib-020-")
cache <- tempfile("svod-cache-020-")
dir.create(lib, recursive = TRUE)
dir.create(cache, recursive = TRUE)
on.exit(unlink(c(lib, cache), recursive = TRUE), add = TRUE)

install.packages(archive, lib = lib, repos = NULL, type = "source", quiet = TRUE)
library(svod, lib.loc = lib)

# 1. Verify bundled offline flagship datasets
stopifnot(
  identical(as.character(packageVersion("svod")), "0.2.0"),
  nrow(russia_regions_core) > 1500L,
  nrow(post_soviet_transition) == 756L,
  nrow(ussr_republics) == 480L,
  nrow(svod_catalog()) == 144L,
  identical(svod_search("Y477110005")$dataset_id, "ru26_01")
)

# 2. One-line svod_get() across all 4 collections via local mirror
options(svod.mirror = mirror, svod.cache_dir = cache)

pensions <- svod_get("su_pensions_1991", quiet = TRUE)
stopifnot(nrow(pensions) == 80L, length(svod_cite(pensions)) == 2L,
          nrow(svod_sources(pensions)) == 1L, nrow(svod_codebook(pensions)) == ncol(pensions))

births <- svod_get("mun_births", years = 2020:2023, quiet = TRUE)
stopifnot(nrow(births) > 8000L, all(births$year %in% 2020:2023))

bis <- svod_get("bis_policy", years = 2022:2025, area = "RU", quiet = TRUE)
stopifnot(nrow(bis) == 48L, all(bis$area == "RU"), all(bis$year %in% 2022:2025))

grp <- svod_get("ru26_01", years = 2020:2023, indicator = "Y477110005", quiet = TRUE)
stopifnot(nrow(grp) > 300L, "01000000" %in% grp$oktmo)
grp_clean <- svod_dedupe_regions(subset(grp, year == 2020 & tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d"))
stopifnot(!any(grp_clean$is_nested_parent))

# 3. Offline cache hit test (set unreachable mirror -> cached dataset still loads & SHA-verifies!)
options(svod.mirror = "http://127.0.0.1:1")
pensions_cached <- svod_get("su_pensions_1991", quiet = TRUE)
stopifnot(identical(pensions_cached, pensions))

# 4. Archival errata & backward-compatible svod_open()
stopifnot(nrow(svod_errata("su_territories_1991")) == 8L)
ex_rel <- svod_open(system.file("extdata", "example", package = "svod", lib.loc = lib))
stopifnot(nrow(svod_get(ex_rel)) == 6L, nrow(svod_example()) == 6L)

cat("PASS svod 0.2.0 live end-to-end verification (bundled datasets, one-line fetch, filters, dedupe, offline cache hit, errata, svod_open).\n")
