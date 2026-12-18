# Svod private handoff · 15 December 2026

**M4 remains blocked.** No real series has a completed release review. Section 27 of the [architecture guide](../Svod-Architecture.md) allows a local software handoff in this case. Keep the data, translations, source captures and review materials private. The MIT decision covers software. No external deposit, public hosting, repository upload or CRAN submission has occurred.

## What works locally

The [source package](svod_0.1.2.tar.gz) and the [private workspace](../svod-private/HOWTO.md) are separate. The [index](../svod-private/index.html) opens offline. Its [audit](records/workspace-holds.csv) covers 143 tables with 3,167,929 reported and 422,737 missing positions. The 908 outstanding asset categories group source materials, metadata, translations and data across 227 dataset-edition pairs. These are review records, not 908 separate permission requests. Overlapping editions must be analyzed separately.

The [research packet](../svod-private/RESEARCH.md) and [replication results](records/replication.txt) document both initial candidates. [Independent reader results](records/independent-reader.txt) cover their exact source strings. Computational reproduction leaves independent human review open.

## Minimum path to one public candidate

Prioritize the World Bank fallback for the first release because the original Soviet extraction has an additional provenance gap. Either pilot can qualify separately under the guide. Keep the [combined diagnostic](records/pilot-chain-gate.txt) as a list of holds for both candidates and the software. It cannot authorize a release.

| Candidate | Evidence | Missing decision |
|---|---|---|
| S29 life expectancy 0.1.1 | 240 observations for eight countries over 1990–2019, 32 recovery comparisons. [Edition and credits](../svod-private/verified_a/wdi_life_expectancy/metadata/sources.csv) | A rights reviewer must assess the API response, extracted series and derived results separately, including provider exceptions, attribution and intended channels. Record a decision for each asset. No authenticated HMD file was obtained. |
| S01 population 0.1.1 | [48-row trace](../svod-private/evidence/pilot-trace.csv), [personal confirmation](../svod-private/submission-8744f3f9/confirmation.json) and all three republic sums | Retain the owner's reading. Document the earlier machine extraction if evidence exists. Otherwise arrange a fresh independent source entry with documented provenance and reconcile labels, notes and definitions. Review the chapter, rendered images, counts, translation and derived changes separately. |

For either path use the [private rights inventory](../svod-private/rights.json) and [decision protocol](decisions/002-review.md). Obtain named scope, credit, subject, statistical, privacy, reproduction, rights and owner decisions. Record the exact version each decision covers. Changes require fresh checks. Obtain explicit authorization before reserving an identifier externally. Once a series clears, build the documented real R subset with a deterministic selection rule and repeat verification against the new release. Keep withheld assets out of every export.

## Remaining software and access checks

The [Windows package check](records/check012.txt) reports one NOTE for the embedded release citation file. The [workflow check](records/matrix.txt) verified configuration only. Hosted execution, Linux, macOS and R-devel results remain unverified. The included example still carries a local restriction. Resolve its distribution terms before submission.

[Automated accessibility results](records/workspace-access.txt) and [rendered contrast samples](records/workspace-contrast.txt) cover the unified index and six yearbook pages at 320 and 1280 pixels. The latter measured enabled text and checked keyboard focus through search. Disabled controls, assistive technology usability and full human review remain outside that test.

## Recheck

From svod-project run `python -X utf8 qa/release_audit.py` and `python -X utf8 qa/workspace_audit.py` with the private tree in place. Exit 2 indicates a hold. Exceptions indicate a technical failure. See [operations](OPERATIONS.md) and the [milestone ledger](PROGRESS.md). M5 requires separate authority for each external action even after technical clearance.
