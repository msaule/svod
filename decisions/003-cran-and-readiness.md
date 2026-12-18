# 003 Per-candidate readiness, CRAN packaging NOTE, and expansion architecture

Date: 18 December 2026. No external publication, deposit, hosting or CRAN submission is authorized by this record.

## 1. Per-candidate readiness audit

`qa/candidate_readiness.py` complements `qa/release_audit.py` by separating every candidate into independent dimensions: `technical_validity`, `source_review`, `rights_public_archive`, `rights_cran`, `identifiers`, `accessibility`, `package_readiness` and `external_authorization`. Every missing requirement reports its evidence paths and next responsible role. Passing evidence checks never confer publication authority (`approval_issued: false`). `qa/candidate_readiness_test.py` proves isolation between a cleared fictional candidate and a held one, rejects 1-byte mutations, pin substitutions, removed/replaced assets, expired or ambiguous decisions, omitted or reused reviewers, private-path leaks and A07 derivative leakage without touching genuine decisions.

## 2. CRAN NOTE for `inst/extdata/example/CITATION.bib`

Local `R CMD check --as-cran` on `svod_0.1.2.tar.gz` (Windows R 4.6.1, incoming checks disabled) reports one NOTE:

> `Found the following CITATION file in a non-standard place: inst/extdata/example/CITATION.bib`

**Decision:** Preserve `inst/extdata/example/CITATION.bib` unchanged. Section 11 of `Svod-Architecture.md` requires `CITATION.bib` inside every self-contained portable dataset release directory, and `pkg/svod/inst/extdata/example/` is verified byte-for-byte against the canonical synthetic release build (`curation/archive.py`, `qa/clean.py`). Software citation for the R package itself is provided in standard `pkg/svod/inst/CITATION`. When M5 CRAN submission is eventually authorized, explain this distinction in `cran-comments.md` rather than breaking the portable release contract.

## 3. Open package gates before M5 CRAN submission

1. **Bundled example license:** `pkg/svod/inst/extdata/example/manifest.json` still carries `license_id: "local-only"`. MIT covers software only. Owner must record an explicit distribution license (e.g. CC0 1.0 or CC BY 4.0) for the invented six-row example before public staging.
2. **Cross-platform checks:** Windows R 4.6.1 and Windows R 4.2.0 passed locally. Linux (release, oldrel-1, devel, 4.2.3) and macOS (release) defined in `.github/workflows/client.yml` have structure verification only (`qa/test_matrix.py`); hosted execution remains unrun pending authorization.
3. **First real cleared series (Section 27):** Neither `ussr_population` nor `wdi_life_expectancy` has completed human review and rights clearance. Keep both private.

## 4. Reproducible expansion and multi-input lineage

`qa/workspace_plan.py` provides a reviewed-plan builder and generalized lineage validator supporting Section 32's composite key `(obs_id, input_kind, input_id, operation_id, role)` for multi-input derived observations, rejecting orphaned, duplicate, unknown-edition, unsupported, or cyclic links, and enforcing explicit export allowlists and deterministic fresh-tree builds while leaving the frozen 143-table snapshot and `qa/workspace_audit.py` unchanged.
