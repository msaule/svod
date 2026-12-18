# Svod private research workspace

Open index.html after extracting the archive. TABLES.csv lists each version, its pin, and relative links to data and sources. Research data, metadata and translations are for private review. Do not redistribute. The reader software has a separate MIT license.

## Getting started in R

Install svod 0.1.2 using the separate package source archive with its dependencies available. Set the working directory to the extracted Svod folder. Then run

```r
source("WORKSPACE.R", encoding = "UTF-8")
w <- svod_workspace
w$search("policy")
w$search("Y477070038")
w$get("bis_policy", 2022:2025, list(area = "RU"))
w$get("mun_population", 2024, list(oktmo = "01512000"))
w$cite("su_pensions_1991")
w$sources("su_pensions_1991")
```

The R helper searches table metadata and the newer regional dictionary. The browser also indexes terms from the individual collection pages. Use exact identifier strings and retain leading zeros. For an original source cell, use svod::svod_get(w$open("su_pensions_1991"), "lineage") and join obs_id to the observation. Check the cited source edition and the series-specific limitations.

## Selecting a collection

- Core contains 90 tables. These include the earlier regional panel covering 2000–2021, the 1989 Soviet census pilot and modern monetary statistics. Use extended/EXAMPLES.R and extended/MONETARY.R.
- Regional contains 40 tables from the newer provider release covering 2001–2025. Only 26 codes have 2025 data. The panel overlaps the earlier regional data. Do not stack both vintages. See regions_next/library/LATEST.R.
- Municipal contains eight measures for the same 33,896 geography-year positions. See municipal/library/PANEL.R to reconstruct a wide panel. Only population stocks are reported in 2024.
- Yearbooks adds five tables from Soviet statistical volumes. Some aggregates repeat across publications. Examine yearbooks/library/data/issues.csv for raw values excluded from analysis.

Run each library's standalone R example in its own folder. The workspace helper uses pinned local paths. Keep the directory structure intact. Missing observations, reconstruction choices, provider territories and statistical breaks are described in each collection's REVIEW.md. Never infer a common territorial basis or number of independent observations from the table inventory.
