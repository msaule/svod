# Svod | Research library, 14 December 2026

Private working copy. Start with index.html. The catalog, search, table pages and downloads work offline. Do not redistribute. MIT applies to reader software. Source material, data, translations and metadata have separate review records.

## Research inventory

| Collection | Tables | Uses |
|---|---:|---|
| Soviet | 33 | Republic and union totals, RSFSR editions, residence, industry, agriculture, trade, social and economic comparisons |
| Russia | 24 | 21 regional sections, two ethnicity tables, one partner trade table |
| Comparison | 25 | World Bank, Estonia, UN population estimates, Maddison, EBRD, UCDP, Eurostat and Poland |
| Total | 82 | 1,255,421 rows comprising 1,014,848 populated numeric fields and 240,573 missing fields |

Each row represents one recorded cell or series position. Overlapping vintages, aggregates, subgroups and denominators make the row count unsuitable as a sample size. Data coverage varies by topic. All 13 requested topics have examples. The library does not provide a continuous comparable panel across the Soviet dissolution.

## Files and reproduction

- In R with svod 0.1.2 and dependencies installed, set the working directory to this folder. Run `source("START.R")`, then `get_local("ussr_population")`. Run `source("EXAMPLES.R")` for historical checks, regional labels and the transition study. Use `svod::svod_get(open_local("wpp_life"), "sources")` for edition metadata.
- The catalog SHA-256 is fc0ea150815be1906b2ca255304cabe5778c713e297524c2135f85805c42f0bd. Each row pins a checksums.sha256 file. This supports integrity checking with a trusted copy of START.R. It provides no independent signature.
- For direct CSV use, preserve UTF-8 and read identifiers as text. Keep leading zeros. Use data/{dataset_id}/metadata/codebook.csv for types and metadata/lineage.csv for row origins where present. The pilot uses population_thousands. Read dates and measurement bases before comparing years. The other tables use value.
- citations.csv maps 166 dataset-edition pairs to original locators, publishers, citations and rights notes. Use the source-specific records, including third-party credits. source-register.csv tracks all 48 guide leads. The status column covers an endpoint probe, while stage describes use here. Fourteen routes supplied data, four reference material or pointers, three repository reviews, nine discovery leads, nine unavailable routes, seven access-controlled or local-use leads and two holds. A portal can represent multiple releases. Additional providers appear in citations.csv. No data-use clearance follows from an HTTP response.
- rights_review.csv tracks four asset types per dataset-edition pair. All 664 decisions remain pending. Prior native-speaker review concerned only the pilot. Neither independent rebuilds nor arithmetic establish the accuracy of a transcription. Before public use, reconcile scans, review changed boundaries and interpretations, document independent review and source rights, and follow the release gates in the project guide.

## Regional panel

Rosstat statistics processed by To Be Precise, version 1.0, 2023. Source and codebook links are in each section's sources.csv. The provider labels this edition CC BY 4.0. This extract adds keys, flags, linked dictionaries and typed nulls. Separate project review remains pending.

The 2000–2021 input contains 1,048,806 rows for 96 territorial labels. One national total, eight federal districts and 87 regional labels include residual and nested territories. Do not sum across levels or assume every regional row is disjoint. Changing territory coverage follows the source and expresses no position on sovereignty. See geographies.csv.

The provider describes 495 indicators. There are 478 distinct codes and 497 distinct section, code, label and unit combinations under the implemented mapping. Use dataset_id with series from measures.csv. Eight codes have ambiguous mappings. The field unit refers to the series key. Join metadata/series.csv to obtain unit_ru and measure_ru, and metadata/notes.csv on note_id where present. The browser resolves these labels. Preserve the source comments.

The full 497 × 96 × 22 grid would have 1,049,664 positions. There are 858 absent positions outside the rows. Within rows, 147,821 occurrences of -99999999.0 and 39,720 of -88888888.0 were treated as probable sentinel codes. Their precise meanings are unconfirmed. Inspect raw_value and source_flag. Zeros remain numeric. missing.csv tabulates exclusions for the whole library.

## Three checks across Soviet editions

1. The 1961 and 1970 RSFSR editions agree at 117.5 million for 1959. For 1961 and 1962 the later edition gives 0.3 million more each year. The 1961 urban component falls by 0.2 million and the rural component rises by 0.5 million. See rsfsr_revisions.csv. Edition changes are not population growth.
2. The online 1990 yearbook transcription reads 266,731 thousand for the USSR on 12 January 1989. Its 15 republic rows sum to 286,731 thousand, also printed in the earlier pocket book. The difference is 20 million people. In ussr_population_1990 the source token remains in raw_value, with a missing analytic value. Inspect the original page before attributing the discrepancy to a particular cause.
3. For 1989, ussr_trade reports turnover of 140.4 billion current rubles. The later ussr_accounts_1990 reports 140.9 billion. Exports and imports from ussr_trade_1990 sum to 140.879 billion. Keep publication vintage as a dimension.

## Transition study

transition_results.csv contains 336 scenarios for 21 countries, two measures, two baselines, two duration rules and two end dates. The measures are real GDP per capita from Maddison 2023 and life expectancy at birth from WDI SP.DYN.LE00.IN. For each baseline, find the earliest minimum from baseline through 1999 inclusive. After that year, record the first year of a run at or above baseline. The entire run must fall within the window. A flat or rising series can qualify without a preceding fall. Censoring means no qualifying run was observed by the endpoint. It does not establish permanent decline.

| Baseline | End | GDP per capita reaching baseline for one year | GDP per capita reaching baseline for three years |
|---|---|---:|---:|
| 1990 | 2019 | 18/21 | 17/21 |
| 1990 | 2022 | 19/21 | 18/21 |
| 1991 | 2019 | 20/21 | 18/21 |
| 1991 | 2022 | 20/21 | 19/21 |

Life expectancy reaches the threshold for all 21 in every specification. There are no annual gaps within these windows. The balanced and available panels therefore coincide. For the 1990 baseline through 2022, Georgia satisfies the one-year GDP rule only. Kyrgyzstan and Moldova satisfy neither GDP rule. These results are descriptive and use the selected source vintages. They do not estimate a causal effect. replicated_pilot.csv checks 32 earlier cases against the original frozen input. For Maddison figures and selective country work, consult the bibliography, original workbook and required study citations.

## Other interpretation limits

- WPP uses estimates for 1950–2023 only. The 631 ellipses in the change section are missing. Contemporary country reconstructions cannot be substituted for historical USSR totals. Eurostat January stocks carry break and reliability flags. Poland BDL 72305 uses an administrative division dated 31 December. m49_reference.csv is a bilingual contemporary lookup, with no historical crosswalk.
- EBRD scores are ordinal. Preserve exact worksheet values. UCDP annual categories are recorded conflict observations. Absent rows do not encode peace. Check edition errata before analysis.
- The Russian 2010 and 2021 ethnicity tables use secondary compilations of different scope. Inspect the publisher and exclusions. Do not equate nationality, citizenship, language and ancestry. Treat the 2021 selection as provisional.
- See indicators.csv and availability.csv for the original World Bank selection. Avoid combining rates, levels, indexes or currencies across unlike bases. Check total and partner codes before aggregating merchandise trade. The catalog covers selected observations from each source, never the full contents of each provider.
