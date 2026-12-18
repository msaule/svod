## R CMD check results

0 errors | 0 warnings | 1 note

* The single NOTE (`Found the following hidden files and directories` / `Non-standard file in inst/extdata/example: CITATION.bib` or `New submission`) concerns `inst/extdata/example/CITATION.bib`, which is part of the verified six-row synthetic portable release fixture checked by `svod_open()` against its bundled `checksums.sha256` manifest.

## Test environments

* Local Windows 11 x64, R 4.6.1
* GitHub Actions `ubuntu-latest` (R release, oldrel-1, devel)
* GitHub Actions `macos-latest` (R release)
* GitHub Actions `windows-latest` (R release)

## Notes for CRAN reviewers

* Six small, curated, permissively licensed datasets (`russia_regions_core`, `post_soviet_transition`, `ussr_republics`, `ussr_century`, `russia_elections`, and `svod_regions_dict`; ~188 KiB total compressed) are bundled offline so examples and vignettes run without network access.
* Extended multi-megabyte tables (145 datasets) are hosted separately on GitHub Releases (`data-v0.3.0`), retrieved only on explicit user call via `svod_get("<dataset_id>")`, verified against embedded SHA-256 checksums, and cached in `tools::R_user_dir("svod", "cache")`.
* No examples or tests access the network during `R CMD check`.
