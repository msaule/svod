# Live remote HTTPS end-to-end verification of svod 0.3.0 against public GitHub
# Releases (https://github.com/msaule/svod/releases/download/data-v0.3.0).
archive <- normalizePath("svod_0.3.0.tar.gz", mustWork = TRUE)
lib <- tempfile("svod-https-lib-")
cache <- tempfile("svod-https-cache-")
dir.create(lib, recursive = TRUE)
dir.create(cache, recursive = TRUE)
on.exit(unlink(c(lib, cache), recursive = TRUE), add = TRUE)

install.packages(archive, lib = lib, repos = NULL, type = "source", quiet = TRUE)
library(svod, lib.loc = lib)

options(svod.mirror = NULL, svod.cache_dir = cache)
Sys.unsetenv("SVOD_MIRROR")

cat("Testing live HTTPS default GitHub Releases endpoint...\n")
p <- svod_get("su_pensions_1991", quiet = TRUE)
b <- svod_get("mun_births", years = 2023, quiet = TRUE)
e <- svod_get("rus_elections_regional", years = 2024, quiet = TRUE)
c1 <- svod_get("ussr_century_1913_1987", quiet = TRUE)
bis <- svod_get("bis_policy", years = 2024, area = "RU", quiet = TRUE)

stopifnot(
  nrow(p) == 80L,
  nrow(b) > 2000L,
  nrow(e) > 80L,
  nrow(c1) == 292L,
  nrow(bis) == 12L,
  length(svod_cite(p)) >= 2L,
  nrow(svod_sources(e)) >= 1L,
  nrow(svod_codebook(c1)) == ncol(c1)
)

# Confirm offline cache hit when mirror is unreachable
options(svod.mirror = "http://127.0.0.1:1")
p2 <- svod_get("su_pensions_1991", quiet = TRUE)
stopifnot(identical(p, p2))

cat("PASS LIVE HTTPS svod_get() from GitHub Releases data-v0.3.0 + SHA-256 + offline cache hit!\n")
