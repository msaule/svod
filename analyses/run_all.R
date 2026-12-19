# Executes all six reproducible sample analyses using the installed svod 0.3.0
# package and exports their verified computed outputs to docs/analyses-data.js.
suppressPackageStartupMessages(library(jsonlite))

archive <- normalizePath("svod_0.3.0.tar.gz", mustWork = TRUE)
local_mirror <- normalizePath("../svod-private/gh-release-staging/data-v0.3.0", mustWork = FALSE)

lib <- tempfile("svod-analyses-lib-")
cache <- tempfile("svod-analyses-cache-")
dir.create(lib, recursive = TRUE)
dir.create(cache, recursive = TRUE)
on.exit(unlink(c(lib, cache), recursive = TRUE), add = TRUE)

install.packages(archive, lib = lib, repos = NULL, type = "source", quiet = TRUE)
library(svod, lib.loc = lib)
if (dir.exists(local_mirror)) {
  options(svod.mirror = local_mirror, svod.cache_dir = cache)
} else {
  options(svod.cache_dir = cache)
}

run_in_env <- function(path) {
  e <- new.env(parent = globalenv())
  sys.source(path, envir = e)
  e
}

cat("=== Running Analysis 1 ===\n")
e1 <- run_in_env("analyses/01_matryoshka_and_revisions.R")
cat("=== Running Analysis 2 ===\n")
e2 <- run_in_env("analyses/02_soviet_to_municipal_demography.R")
cat("=== Running Analysis 3 ===\n")
e3 <- run_in_env("analyses/03_elections_and_deg.R")
cat("=== Running Analysis 4 ===\n")
e4 <- run_in_env("analyses/04_wwii_gender_scar.R")
cat("=== Running Analysis 5 ===\n")
e5 <- run_in_env("analyses/05_monetary_crises_fx.R")
cat("=== Running Analysis 6 ===\n")
e6 <- run_in_env("analyses/06_soviet_to_russia_trade.R")

read_src <- function(p) paste(readLines(p, encoding = "UTF-8", warn = FALSE), collapse = "\n")

payload <- list(
  generated_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  svod_version = as.character(packageVersion("svod")),
  a1 = list(
    double_count = e1$double_count_tbl,
    vintage_summary = as.list(e1$cmp$summary),
    top_revisions = e1$top_revs,
    inequality = e1$ineq_tbl,
    code = read_src("analyses/01_matryoshka_and_revisions.R")
  ),
  a2 = list(
    census_growth = e2$cens,
    life_shock = e2$le_shock,
    municipal = e2$mun_summary,
    code = read_src("analyses/02_soviet_to_municipal_demography.R")
  ),
  a3 = list(
    spread = e3$spread_tbl,
    deg_compare = e3$deg_compare,
    errata = svod_errata("rus_elections_regional"),
    code = read_src("analyses/03_elections_and_deg.R")
  ),
  a4 = list(
    ussr_sex = e4$ussr_sex[, c("year", "value_male", "value_female", "male_deficit_k", "men_per_100_women", "female_pct")],
    rep_scar = e4$rep_scar[, c("name_en", "territory", "men_per_100_women_1959", "men_per_100_women_1987", "male_deficit_k_1959", "female_pct_1959")],
    code = read_src("analyses/04_wwii_gender_scar.R")
  ),
  a5 = list(
    macro_monthly = e5$macro_ru,
    shocks = e5$shock_tbl,
    code = read_src("analyses/05_monetary_crises_fx.R")
  ),
  a6 = list(
    top_ussr_89 = e6$top_ussr_89,
    pivot_ts = e6$pivot_ts[, c("year", "category", "turnover_bn_usd", "share_pct")],
    top_rus_21 = e6$top_rus_21[, c("category", "turnover_bn_usd", "share_pct")],
    code = read_src("analyses/06_soviet_to_russia_trade.R")
  )
)

json_txt <- toJSON(payload, auto_unbox = TRUE, dataframe = "rows", na = "null", digits = 4)
out_path <- "docs/analyses-data.js"
con <- file(out_path, open = "wb", encoding = "UTF-8")
writeChar("window.SVOD_ANALYSES = ", con, eos = NULL, useBytes = TRUE)
writeChar(enc2utf8(json_txt), con, eos = NULL, useBytes = TRUE)
writeChar(";\n", con, eos = NULL, useBytes = TRUE)
close(con)

cat(sprintf("Wrote %s (%.1f KiB) with verified outputs from all 6 analyses.\n",
            out_path, file.info(out_path)$size / 1024))
