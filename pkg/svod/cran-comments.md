## R CMD check results

0 errors | 0 warnings | 2 notes

* `New submission` — first CRAN submission of `svod`.
* `Found the following CITATION file in a non-standard place: inst/extdata/example/CITATION.bib` — this file is part of the six-row synthetic portable release directory (`inst/extdata/example/`) verified byte-for-byte by `svod_open()` against its bundled `checksums.sha256` manifest. Package-level citation metadata is properly provided in `inst/CITATION`.

## Test environments

* Local Windows 11 x64, R 4.6.1 (full `--as-cran` with PDF manual and live URL verification)
* GitHub Actions `ubuntu-latest` (R release, oldrel-1, devel)
* GitHub Actions `ubuntu-22.04` (R 4.2.3)
* GitHub Actions `macos-latest` (R release)
* GitHub Actions `windows-latest` (R release)

## Notes for CRAN reviewers

* Six curated datasets (`russia_regions_core`, `post_soviet_transition`, `ussr_republics`, `ussr_century`, `russia_elections`, and `svod_regions_dict`; ~187 KiB total compressed, `svod_0.3.0.tar.gz` ~239 KiB) ship offline inside `data/` so all examples, tests, and vignettes run without network access. Full upstream data provenance and licenses are documented in `inst/COPYRIGHTS`.
* Extended multi-megabyte tables (145 versioned datasets) are hosted separately on GitHub Releases (`data-v0.3.0`), retrieved only on explicit user call via `svod_get("<dataset_id>")`, verified against embedded SHA-256 digests before parsing, and cached in `tools::R_user_dir("svod", "cache")`.
* No examples or tests access the network during `R CMD check` (interactive-only network example in `svod_municipal_panel()` is guarded by `if (interactive())`, with zero `\dontrun{}` blocks).
