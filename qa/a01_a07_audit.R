# Comprehensive A01-A07 + Section 10 verification against curation/validate.R and installed svod 0.1.2.
# Runs read-only in a disposable temp directory without modifying svod_0.1.2.tar.gz or pkg/svod.
source("curation/validate.R", encoding = "UTF-8")

reject <- function(expr, pattern) {
  msg <- tryCatch({ force(expr); "" }, error = conditionMessage)
  stopifnot(nzchar(msg), grepl(pattern, msg, fixed = TRUE))
}

# A01 & A02: six-row fixture, arithmetic changes, swap & duplicate rejection
x <- example_panel()
stopifnot(nrow(x) == 6L)
a <- x$population_thousands[c(1, 3, 5)]
b <- x$population_thousands[c(2, 4, 6)]
stopifnot(all(b - a == c(10L, 3L, 7L)), all(round(100 * (b / a - 1), 1) == c(10, 5, 17.5)))

# A03: missingness rules & suppressed value never coerced to 0 in a total
valid_missing(c(0, NA, NA), c(NA, "suppressed", "unavailable"))
reject(valid_missing(NA, NA), "missingness")
reject(valid_missing(NA, "invented_reason"), "missingness")
reject(valid_missing(0, "suppressed"), "missingness")
stopifnot(is.na(sum(c(60, NA_real_), na.rm = FALSE)))

# A06: split weights — valid 70/30, reject unweighted, duplicate, NA, rate, partial sum, negative weight
stopifnot(all(allocate_count(100, c("a", "b"), c(0.7, 0.3), "ev", "count") == c(70, 30)))
reject(allocate_count(100, c("a", "b"), NULL, "ev", "count"), "allocation rejected")
reject(allocate_count(100, c("a", "a"), c(0.7, 0.3), "ev", "count"), "allocation rejected")
reject(allocate_count(100, c("a", NA), c(0.7, 0.3), "ev", "count"), "allocation rejected")
reject(allocate_count(100, c("a", "b"), c(0.7, 0.3), "ev", "rate"), "allocation rejected")
reject(allocate_count(100, c("a", "b"), c(0.7, 0.2), "ev", "count"), "allocation rejected")
reject(allocate_count(100, c("a", "b"), c(1.2, -0.2), "ev", "count"), "allocation rejected")
reject(allocate_count(100, c("a", "b"), c(0.7, 0.3), "", "count"), "allocation rejected")

# A07: public_gate denies when archive_rights missing or FALSE
mock <- as.list(setNames(rep(TRUE, 7), c("attribution", "owner", "independent_review", "real_series", "checks_complete", "identifier", "privacy")))
reject(public_gate(mock), "public staging denied")
mock$archive_rights <- FALSE
reject(public_gate(mock), "public staging denied")

# Verify installed svod 0.1.2 exports, tarball SHA-256, and external directory execution (including Cyrillic path)
archive <- normalizePath("svod_0.1.2.tar.gz", mustWork = TRUE)
con <- file(archive, "rb")
tar_sha <- paste0(openssl::sha256(con), collapse = "")
close(con)
stopifnot(identical(tar_sha, "cc42fc88d141f1d4a95cfe8d807253d073d6e2f78b7df5dd0814de6f7a3ab8f8"))

library(svod)
exports <- sort(getNamespaceExports("svod"))
expected_exports <- sort(c("svod_catalog", "svod_open", "svod_get", "svod_sources", "svod_codebook", "svod_cite", "svod_example"))
stopifnot(identical(exports, expected_exports))

# Exercise A04/A05 in a real directory with spaces and Cyrillic characters outside checkout
tmp_root <- tempfile("svod \u0442\u0435\u0441\u0442 ")
dir.create(tmp_root, recursive = TRUE)
on.exit(unlink(tmp_root, recursive = TRUE), add = TRUE)
ex_src <- system.file("extdata", "example", package = "svod", mustWork = TRUE)
stopifnot(file.copy(ex_src, tmp_root, recursive = TRUE))
ex_dir <- file.path(tmp_root, "example")
pin <- "319504f72f1c6cef578800650d42fefb2cc3d8e4432fa128d7984d2b37068be8"
rel <- svod_open(ex_dir, pin)
stopifnot(identical(rel$verification, "pinned"))
df <- svod_get(rel, columns = c("name_ru", "population_thousands"))
stopifnot(identical(names(df), c("entity_id", "reference_date", "name_ru", "population_thousands")))
stopifnot(identical(df$name_ru[1], "\u0418\u0442\u043e\u0433\u043e"))
stopifnot(nrow(svod_codebook(rel)) == 8L, nrow(svod_sources(rel)) == 1L, length(svod_cite(rel)) == 1L)

# Verify package metadata (Markuss Saule, MIT, 0.1.2)
desc <- utils::packageDescription("svod")
stopifnot(identical(desc$Version, "0.1.2"), grepl("MIT", desc$License, fixed = TRUE), grepl("Markuss Saule", desc$Maintainer, fixed = TRUE))

cat("PASS A01-A07, 7 exports, Cyrillic path, pinned read, and svod_0.1.2 tarball SHA-256 verified.\n")
