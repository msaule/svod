# Svod — Soviet and Russian Research Data Archive

[![Svod R package CI](https://github.com/msaule/svod/actions/workflows/client.yml/badge.svg)](https://github.com/msaule/svod/actions/workflows/client.yml)

**Svod** (`svod` v0.3.0) is an open-source R package and reproducible statistical archive spanning **1913–2025** across Goskomstat Soviet yearbooks, Rosstat regional and municipal registers, Russian precinct election records, BIS monetary indicators, and post-Soviet transition panels.

- **Interactive Web Explorer (EN / RU):** [msaule.dev/svod](https://msaule.dev/svod/)
- **Reproducible Sample Analyses (3 runnable R notebooks):** [msaule.dev/svod/analyses.html](https://msaule.dev/svod/analyses.html) (`analyses/`)
- **Versioned Data Releases (145 tables, 3.59M observations):** [GitHub Releases `data-v0.3.0`](https://github.com/msaule/svod/releases/tag/data-v0.3.0)

## Install in R

```r
remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)
```

## One-line, SHA-256 verified retrieval

Every extended dataset in `data-v0.3.0` is fetched on demand, verified against an embedded SHA-256 digest before parsing, typed via its `.meta.json` schema (preserving leading-zero OKTMO/OKATO codes), and cached locally in `tools::R_user_dir("svod", "cache")`:

```r
# Search all 145 datasets & 3,135 regional indicator definitions completely offline
svod_search("pensions")
svod_search("Y477110005")

# Fetch, verify, cache, and filter any release in one line
births <- svod_get("mun_births", years = 2018:2023)
elec   <- svod_get("rus_elections_regional", years = 2024)
pensions <- svod_get("su_pensions_1991")

# Inspect upstream attribution, sources, and typed codebook directly on the data frame
svod_cite(births)
svod_sources(births)
svod_codebook(births)
```

## Six curated datasets bundled offline inside `svod`

| Dataset | Period | Rows | Contents |
| :--- | :--- | ---: | :--- |
| `ussr_century` | 1913–1987 | 292 | 36 long-run Soviet macro indicators (*Narhoz za 70 let*), explicitly separating realized observations (`reported`) from 1987 `plan` targets |
| `ussr_republics` | 1979–1990 | 480 | 15 Soviet union republics + union totals across censuses and economic accounts |
| `post_soviet_transition` | 1990–2025 | 756 | 21 post-Soviet and comparator states combining World Bank WDI & Maddison Project Database 2023 |
| `russia_regions_core` | 2001–2024 | 2,040 | 85 Russian federal subjects across 9 core indicators, pre-deduplicated (combined Tyumen/Arkhangelsk parents removed) |
| `russia_elections` | 2000–2024 | 991 | All 11 national presidential and Duma elections (>1.045M precincts), strictly separating offline precincts from online remote voting |
| `svod_regions_dict` | 1922–2025 | 109 | Cyrillic/English/OKTMO/OKATO/ISO/Soviet geography crosswalk |

## Domain helpers for Soviet & Russian quantitative research

```r
# 1. russia_regions_core is already deduplicated; use svod_dedupe_regions() on raw Rosstat downloads
raw2023 <- svod_get("ru26_01", years = 2023, indicator = "Y477110005")
r2023   <- svod_dedupe_regions(raw2023)

# 2. Match English, Cyrillic, OKTMO, ISO, and Soviet names without silent guessing
svod_match_regions(c("Moscow", "01000000", "RSFSR", "11000000"),
                   to = "name_en", report = TRUE)

# 3. Compare statistical vintages across shared keys (exact, revised, missing, ambiguous)
svod_compare_vintages(v1, v2, by = c("oktmo", "year"), value_col = "value")

# 4. Assemble all 8 municipal demography tables + Pop(t+1) accounting balance
mp <- svod_municipal_panel(years = 2020:2024)

# 5. Inspect verified archival errata (1991 print misprints, OCR defects, RED truncation)
svod_errata("su_territories_1991")
svod_errata("rus_elections_regional")
```

## Archival integrity & licensing

- **Zero silent edits:** Primary print misprints (such as Goskomstat's 1991 boldface `8 → 6` typesetting error on pp. 67–73 of *Narhoz 1990*), Istmat HTML OCR artifacts, nested OKTMO collisions, and upstream GitHub CSV truncations (`ERR-ELEC-03` on RED `2004.csv` / `2021.csv`) are documented verbatim in `svod_errata()`.
- **Software license:** MIT (`pkg/svod/LICENSE`).
- **Data licenses:** Preserved per dataset in `catalog_v0.3.0.csv`, each table's `.meta.json`, and `svod_cite()`. Extended data assets are grouped into transparent license buckets (`open_cc_by`, `soviet_yearbooks_cc_by_sa`, `research_noncommercial_bis`, `source_terms_review`) on [GitHub Releases `data-v0.3.0`](https://github.com/msaule/svod/releases/tag/data-v0.3.0).

## Repository layout

- `pkg/svod/` — CRAN-ready R package (`R CMD check --as-cran` clean; `cran-comments.md` included).
- `docs/` — Offline-capable bilingual (EN / RU) Interactive Web Explorer deployed on GitHub Pages.
- `curation/` — Deterministic build scripts for bundled CRAN datasets, historical tables, election aggregates, and GitHub Release staging.
- `qa/` — Automated R, Python, and Playwright verification suites.
- `schemas/`, `fixtures/`, `decisions/`, `records/` — Schema specifications, governance decisions, and structured audit ledgers.
