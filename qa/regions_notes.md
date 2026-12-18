# Russian regional statistics, 2001–2025

Private research candidate, v20260313 input. Open index.html for offline browsing. Use this as a separate vintage alongside the 90-table Svod library. The earlier 21 regional sections overlap this collection. Do not stack the releases or sum their record counts as unique facts. The older panel includes 2000, which this release does not cover.

## Scope and limitations

The publisher combined tabular material from 19 Rosstat publications. The 40 local tables group observations by publication family and split the general regional yearbook by source section. Coverage reflects the availability of matrix tables in source spreadsheets. A year printed in a publication title is an edition label. The year column gives the observation period.

The 1,969,010 rows contain 1,819,542 numeric entries and 149,468 flagged cells. Among reported observations, 489,805 are dated 2022–2025 and span 1,217 codes. Only 26 codes have 2025 data. Check years.csv for coverage. The provider describes 1,294 indicator codes. Codes can carry multiple units and breakdowns. Use data/measures.csv to select dataset_id and series together. For actual observations, retain edition, geography, year and obs_id. The row locator is the one-based position in the pinned Parquet file and is edition-specific.

One country label, eight district labels and 87 regional labels include parent, nested and residual territories. The inclusive Arkhangelsk and Tyumen region labels each occur with two code combinations. Inspect object codes as text and preserve leading zeros. Never sum across levels. Territorial labels follow source conventions and imply no political position.

The publisher reports keeping the earlier issue for exact duplicates and the latest nonmissing value for partial duplicates. Three observations nevertheless repeat when edition and administrative codes are dropped. Look for Y477070038 for the inclusive Arkhangelsk region in 2019–2021 across 2022 and 2024 issues. Check notes and boundaries before choosing a series.

## Dictionary

- Join series to metadata/series.csv. unit stores this dictionary key. Read unit_ru before analyzing a number. ND marks 217,164 unavailable unit entries. Never infer a universal unit. CD marks a structurally inapplicable breakdown or note. Absent note_id represents CD.
- Join edition to metadata/editions.csv for source_ru. Join note_id to metadata/notes.csv where present. Keep the original Russian metadata.
- -99999999 marks 46,407 absent or invalid entries. -77777777 marks 103,061 entries printed as dashes, ellipses or crosses. Both are missing in value, with source_flag and raw_value retained. Preserve ordinary negative values and zeros.
- Read the source citation for the specific edition from metadata/sources.csv. Consult the original publication for underlying definitions. The scan comparison and blind entry requirements for historical releases remain separate.

## R

With svod 0.1.2 installed, run source("LATEST.R") in this directory. find_measure("Y477070038") returns the matching series. region_series(id, series_id) decodes the labels, source edition and notes. START.R checks pinned catalogs. Use the built-in reader to verify each release. Numeric and text fields in the preview come from the same data files.

## Credit and use

Rosstat, processed by To Be Precise (2023), [Socio-economic indicators of Russian regions](https://doi.org/10.48612/tochno/regions_collection), version v20260313. The [provider page](https://tochno.st/datasets/regions_collection) identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Svod partitioned the data, introduced identifiers and dictionaries, supplied English titles, and encoded missing values. No provider endorsement is implied. See the provider guide, pages 4–5, for missing values and selection rules. Project review remains pending. Do not redistribute this draft.

Parquet SHA-256 e89ad68940cdbceec12bf1364f45429c4dcc9280b01fe86c32ed1a7d2960089c. No raw source archive accompanies this derivative.
