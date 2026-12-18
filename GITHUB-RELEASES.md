# Publishing Svod v0.2.0 to GitHub Releases & CRAN (Owner Checklist)

Nothing in this repository has been pushed, uploaded, or submitted externally. Run these steps only when you are ready to publish.

## 1. Local staging bundle already built

`curation/build_github_releases.py` packaged all **143 verified tables** (3,590,666 observations) into deterministic gzipped CSVs + typed metadata JSONs + `SHA256SUMS.txt` at:

- `../svod-private/gh-release-staging/data-v0.2.0/` (**47.23 MiB** total gzipped across 143 datasets; zero raw PDF scans, PNGs, or private paths).
- License buckets in `catalog_v0.2.0.csv`:
  - `open_cc_by`: **93 datasets** (To Be Precise CC BY 4.0, World Bank WDI CC BY 4.0, UN WPP CC BY 3.0 IGO, Maddison, UCDP, Eurostat, Poland BDL, Estonia)
  - `soviet_yearbooks_cc_by_sa`: **38 datasets** (transcribed Soviet statistics; raw scans excluded)
  - `research_noncommercial_bis`: **8 datasets** (BIS attribution, non-commercial/no resale)
  - `source_terms_review`: **4 datasets** (`ebrd_transition`, `rus_trade_partners`, `rus_ethnicity_2010`, `rus_ethnicity_2021` — inspect before deciding whether to include in the public release)

## 2. Test one-line `svod_get()` locally right now (no GitHub needed)

```r
install.packages("svod_0.2.0.tar.gz", repos = NULL, type = "source")
library(svod)

# Instant offline flagship datasets (no mirror needed)
head(russia_regions_core)
head(post_soviet_transition)
head(ussr_republics)

# Instant offline search across all 143 datasets + 3,135 regional indicators
svod_search("gross regional product")
svod_search("Y477110005")
svod_errata("su_territories_1991")

# Point one-line svod_get() at your local staging folder
options(svod.mirror = normalizePath("../svod-private/gh-release-staging/data-v0.2.0"))
df <- svod_get("mun_births", years = 2020:2023)
svod_cite(df)
```

## 3. When ready to publish `data-v0.2.0` on GitHub Releases

1. Create a public GitHub repo (default URL expected by `svod` is `https://github.com/markuss-saule/svod`; if you choose a different repo slug, update `default_mirror_url()` in `pkg/svod/R/fetch.R` and rebuild).
2. Decide whether to upload all 143 tables or start with the 93 `open_cc_by` + 38 `soviet_yearbooks_cc_by_sa` tables (keeping any unreviewed bucket out until ready).
3. Upload the chosen assets with the GitHub CLI:
   ```powershell
   gh release create data-v0.2.0 `
     ..\svod-private\gh-release-staging\data-v0.2.0\*.csv.gz `
     ..\svod-private\gh-release-staging\data-v0.2.0\*.meta.json `
     ..\svod-private\gh-release-staging\data-v0.2.0\catalog_v0.2.0.csv `
     ..\svod-private\gh-release-staging\data-v0.2.0\SHA256SUMS.txt `
     --title "Svod Data Release v0.2.0" `
     --notes "SHA-256 verified Soviet, Russian regional, municipal, and comparative tabular releases."
   ```
4. Test live remote download in a clean R session (`options(svod.mirror = NULL); svod_get("mun_births", years = 2023)`).
5. Optionally link the GitHub repo to **Zenodo** so every GitHub Release automatically receives a permanent academic DOI.

## 4. Before submitting `svod_0.2.0.tar.gz` to CRAN

- Confirm the `inst/extdata/example/CITATION.bib` NOTE explanation in `cran-comments.md` (documented in `decisions/003-cran-and-readiness.md`).
- Confirm bundled example license (`example_population` -> CC0 1.0) and verify cross-platform checks on Linux, macOS, and R-devel via `.github/workflows/client.yml` or R-hub / win-builder.
