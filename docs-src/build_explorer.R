# Deterministically export pkg/svod bundled datasets, catalog, 3,135 regional
# indicator definitions, and archival errata into docs/data.js for the offline-
# capable Svod Interactive Web Explorer (GitHub Pages).
suppressPackageStartupMessages(library(jsonlite))

dir.create("docs", showWarnings = FALSE, recursive = TRUE)

load_obj <- function(path) {
  e <- new.env(parent = emptyenv())
  load(path, envir = e)
  e[[ls(e, all.names = TRUE)[1L]]]
}

to_table <- function(df) {
  list(
    cols = names(df),
    rows = unname(lapply(seq_len(nrow(df)), function(i) unname(as.list(df[i, , drop = FALSE]))))
  )
}

sys <- new.env(parent = emptyenv())
load("pkg/svod/R/sysdata.rda", envir = sys)

cat_df <- sys$.svod_catalog[, c(
  "dataset_id", "library", "version", "domain", "title", "period",
  "rows", "reported", "missing", "license_bucket",
  "asset_csv_gz", "csv_gz_bytes", "csv_gz_sha256",
  "citation_text", "upstream_citation"
), drop = FALSE]

meas_df <- sys$.svod_measures
meas_compact <- unname(lapply(seq_len(nrow(meas_df)), function(i) {
  list(
    meas_df$dataset_id[i],
    meas_df$indicator[i],
    meas_df$measure_ru[i],
    meas_df$unit_ru[i],
    meas_df$section_ru[i],
    as.integer(meas_df$reported[i]),
    as.character(meas_df$last_reported[i])
  )
}))

payload <- list(
  meta = list(
    version = "0.3.0",
    release_tag = "data-v0.3.0",
    release_base = "https://github.com/msaule/svod/releases/download/data-v0.3.0",
    repo_url = "https://github.com/msaule/svod",
    total_datasets = nrow(cat_df),
    total_observations = sum(cat_df$rows, na.rm = TRUE),
    total_reported = sum(cat_df$reported, na.rm = TRUE),
    total_measures = nrow(meas_df),
    total_errata = nrow(sys$.svod_errata)
  ),
  ussr_century = to_table(load_obj("pkg/svod/data/ussr_century.rda")),
  ussr_republics = to_table(load_obj("pkg/svod/data/ussr_republics.rda")),
  post_soviet_transition = to_table(load_obj("pkg/svod/data/post_soviet_transition.rda")),
  russia_regions_core = to_table(load_obj("pkg/svod/data/russia_regions_core.rda")),
  russia_elections = to_table(load_obj("pkg/svod/data/russia_elections.rda")),
  svod_regions_dict = to_table(load_obj("pkg/svod/data/svod_regions_dict.rda")),
  catalog = cat_df,
  errata = sys$.svod_errata,
  measures = meas_compact
)

json_txt <- toJSON(payload, auto_unbox = TRUE, dataframe = "rows", na = "null", digits = 4)
out_path <- "docs/data.js"
con <- file(out_path, open = "wb", encoding = "UTF-8")
writeChar("window.SVOD_DATA = ", con, eos = NULL, useBytes = TRUE)
writeChar(enc2utf8(json_txt), con, eos = NULL, useBytes = TRUE)
writeChar(";\n", con, eos = NULL, useBytes = TRUE)
close(con)

sz_kb <- round(file.info(out_path)$size / 1024, 1)
cat(sprintf("Wrote %s (%.1f KiB) | %d datasets | %d measures | %d errata\n",
            out_path, sz_kb, nrow(cat_df), nrow(meas_df), nrow(sys$.svod_errata)))
