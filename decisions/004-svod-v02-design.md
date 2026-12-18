# 004 Svod v0.2.0 Redesign: CRAN-First Research Package + One-Line GitHub Releases Fetch

- **Date:** 18 December 2026
- **Owner direction:** Markuss Saule requested rethinking Svod from a 6-row compliance-first reader into a high-impact CRAN R package with built-in flagship Soviet/Russian/transition datasets, one-line `svod_get("dataset_id")` backed by GitHub Releases (tested locally first; no external upload or CRAN submission without separate authorization), and built-in domain helpers.
- **Preserved artifacts:** `svod_0.1.2.tar.gz`, M0 prototype files, `svod-private/` raw captures, and existing QA regression scripts remain preserved untouched.

## 1. Core user experience (R)

```r
library(svod)

# Instant offline flagship datasets (bundled in CRAN package, < 500 KB compressed)
russia_regions_core
post_soviet_transition
ussr_republics

# Instant offline search across all 143 datasets + 3,135 regional indicators
svod_search("gross regional product")
svod_search("Y477110005")

# One-line verified fetch & cache for any of the 143 full datasets (3.59M rows)
df <- svod_get("mun_births")
df <- svod_get("ru26_01", years = 2018:2025, indicator = "Y477110005")
df <- svod_get("bis_policy", years = 2022:2025, area = "RU")

# Built-in domain superpowers & instant citation
svod_dedupe_regions(df, nested = "exclude_parents")
svod_errata("su_territories_1991")
svod_cite(df)
svod_sources("mun_births")
svod_codebook("mun_births")
```

## 2. Backward compatibility & migration from 0.1.2

- All 7 v0.1.2 exports remain supported (`svod_catalog`, `svod_open`, `svod_get`, `svod_sources`, `svod_codebook`, `svod_cite`, `svod_example`).
- `svod_get(x, ...)` dispatches cleanly on `x`:
  - If `inherits(x, "svod_release")`: preserves exact v0.1.2 local verified directory behavior (key-first columns, SHA-256 re-verification on every read).
  - If `is.character(x)` (a dataset ID like `"mun_births"`): resolves `x` in the bundled catalog, loads from `cache_dir` (`tools::R_user_dir("svod", "cache")`) or fetches `<base_url>/<asset_name>` (configurable via `options(svod.mirror = ...)` or `SVOD_MIRROR` env var for local mirror or GitHub Releases), verifies exact SHA-256 digest automatically, caches locally, applies optional `years` and `...` column filters, and attaches `attr(df, "svod_meta")`.
- `svod_cite(x)`, `svod_sources(x)`, and `svod_codebook(x)` accept a `svod_release`, a returned `data.frame` with `svod_meta`, or a `dataset_id` string.
- Added exports: `svod_search()`, `svod_dedupe_regions()`, `svod_errata()`, `svod_cache_dir()`, `svod_cache_clear()`, plus bundled datasets `russia_regions_core`, `post_soviet_transition`, `ussr_republics`.

## 3. GitHub Releases asset contract (`data-v0.2.0`)

`curation/build_github_releases.py` packages all 143 verified tables into a fresh local staging directory (`../svod-private/gh-release-staging/data-v0.2.0/`):
- One deterministic gzipped UTF-8 CSV per dataset (`<dataset_id>.csv.gz`, mtime=0 for byte determinism) plus one compact JSON metadata bundle (`<dataset_id>.meta.json` containing manifest summary, codebook, and sources) OR a single `svod_metadata_v0.2.0.json.gz` index so `svod_sources()` and `svod_codebook()` work cleanly.
- Clean license buckets recorded per dataset in `catalog_v0.2.0.csv` and `SHA256SUMS.txt`:
  - `open_cc_by` (93 tables: To Be Precise CC BY 4.0, WDI CC BY 4.0, UN WPP CC BY 3.0 IGO, Maddison, UCDP, Eurostat, Poland BDL, Estonia)
  - `soviet_yearbooks_cc_by_sa` (38 tables: transcribed Soviet statistics, zero raw PDF scans/PNGs)
  - `research_noncommercial` (12 tables: BIS non-commercial terms + EBRD/Comtrade/census review bucket)
- Strict allowlist: ZERO PDF scans, PNGs, raw captures, private paths, or personal confirmation files enter the staging folder.
- Default remote base URL points to a configurable GitHub Releases endpoint (`https://github.com/markuss-saule/svod/releases/download/data-v0.2.0` — overridable via `options(svod.mirror = ...)` or `SVOD_MIRROR`; never accessed during `R CMD check`, tests, or examples).

## 4. CRAN compliance & licensing checklist

- Software license: `MIT + file LICENSE` (`Markuss Saule`, 2026).
- Bundled example & flagship datasets:
  - Synthetic 6-row `inst/extdata/example` stays separate from real datasets (for `svod_open()` contract tests).
  - Bundled `.rda` data files compressed with `xz` (`LazyData: true`), total < 500 KiB.
  - Every upstream source and attribution (To Be Precise / Rosstat CC BY 4.0, World Bank WDI CC BY 4.0, Maddison Project Database 2023 CC BY 4.0, Goskomstat USSR / Istmat) explicitly credited in `man/*.Rd` and `inst/CITATION`.
  - All examples and tests run 100% offline; `svod_get()` fails gracefully with typed `svod_network_error` if offline and uncached; cache uses `tools::R_user_dir("svod", "cache")` with cleanup helper.
- **Authorization boundary:** No GitHub repo creation, release upload, or CRAN submission happens until Markuss explicitly authorizes that step.
