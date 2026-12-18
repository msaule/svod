# Municipal demography | 2000–2024

Private working edition. Open index.html for search or run source("PANEL.R") with svod 0.1.2 installed from this folder. The municipal object has one row per geography and year. All eight files have the same 33,896 rows. The 271,168 cells across them are measures on the same grid. There are 246,439 numeric cells and 24,729 blanks.

## What can be compared

- Preserve oktmo as an eight-character string. Use oktmo with year as the joint key for this release. Names recur across regions. The source has 2,264 municipalities across 78 regions, plus Moscow and St Petersburg each treated as one city. The flag not_zato is 0 for a closed administrative territory and 1 otherwise.
- The provider consolidated some municipalities across historical boundary changes and standardized names. These are analytical areas. Do not join to another year's administrative register without a crosswalk. Summing these units does not give a national estimate.
- Coverage before 2010 is sparse. See data/coverage.csv for available rows versus reported values. In 2000 only 23 death counts are present. In 2024 only 2,140 January population counts are available. For migration trend analysis the provider recommends starting in 2011 because of a methodological change.
- Rates are crude per person-year. Multiply by 1,000 only when reporting per thousand. Use total events divided by matching total average population for a pooled crude rate. Never average local rates without accounting for denominators. Net migration can be negative.
- Municipal population estimates reflect demographic reconstruction and editorial corrections. Across 30,149 available transitions, next January population equals start population plus births minus deaths plus net migration. This identity is a construction check. It cannot independently establish census accuracy. Migration undercount, registration location and differences in age structure limit interpretation.

## Attribution

Rosstat, processed by To Be Precise (2024), [Demographic indicators of Russian municipalities](https://doi.org/10.48612/tochno/mun_demography). Input v20261126. See the [provider page](https://tochno.st/datasets/mun_demography) and the methodological guide dated 27 November 2026, pages 5–10, for definitions, geographic combinations and exclusions. The provider lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Svod separated measures, preserved blank cells, added English labels and indexed sources by CSV record. No provider endorsement is implied. The project has not cleared these files for distribution.

Source archive SHA-256 ecace4be15981a85df3354919e473d71d630db94097eccc3b488036095737238. Cite the release identifier and version from data/catalog.csv alongside the upstream reference.
