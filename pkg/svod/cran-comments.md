## Resubmission

This is a resubmission addressing the CRAN incoming pretest feedback for `svod 0.3.0`:

* Renamed `inst/extdata/example/CITATION.bib` to `inst/extdata/example/reference.bib` (updating the fixture's `manifest.json` and `checksums.sha256` accordingly) to eliminate the non-standard CITATION file NOTE while keeping the bundled `svod_open()` verification fixture intact. Package-level citation metadata remains in `inst/CITATION`.
* Single-quoted technical acronyms (`'SHA-256'`, `'OKTMO'`) and replaced `deduplication` with `double-count removal` in `DESCRIPTION`.

## R CMD check results

0 errors | 0 warnings | 1 note

* `New submission` — first CRAN submission of `svod`.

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
