# Additional Soviet yearbook tables

Private transcription review. Open index.html, or run source("START.R") from this directory with svod 0.1.2 installed. Each row maps to a physical cell in a frozen HTML transcription. Row and column numbering starts at one and includes headings. Use edition_id and source_locator together. No OCR discrepancies have been silently corrected.

## Tables and denominators

- [1987 anniversary volume](https://istmat.org/node/9300), tables 9 and 10. Male and female population by republic and union at five benchmarks. The 80 sums match the residence table in the same volume. This is an internal check, with no independent human verification.
- Tables 14–16 in that volume cover elected deputies in different councils. Supreme Soviet rows refer to 1985 and local council rows to 1987. Do not interpret the two bodies as a time series. Keep autonomous republics separate from their parent republics.
- [1990 edition](https://istmat.org/node/443), table 7. January 1991 pension recipients by selected categories. Total recipients include other categories. The final column uses a population denominator of one thousand.
- The 1987 table 24 and 1990 table 3 describe territories on 1 January 1987 and 1 January 1991 respectively. Regional, city and republic rows overlap. Source labels, names and boundaries can change. A row number identifies a position within one table. It provides no cross-edition matching key. Refer to source footnotes indicated by brackets before geographic analysis.

## Reading flags

Of 3,051 cells, 2,904 have analytic values. data/issues.csv documents 42 blank cells, 34 dashes, 25 entries spanning two territories, five malformed tokens, 21 conflicting population counts and 20 shares requiring review. Shared area and density cells appear only on the first row they cover. Their raw values remain accessible. The source HTML may differ from the original printed books. No source permissions or reviewer sign-offs are inferred.

One practical example is the 1 January 1991 union row. The transcription reports a total of 290,077 thousand but its urban and rural entries sum to 288,077 thousand. The analytical count fields for this row are missing until the printed table is checked. The discrepancy could have several causes. It is not evidence of a real population change.

Population sums are flagged when they disagree by more than 1.5 thousand, allowing for independent rounding to thousands. This check cannot catch every transcription error. Urban shares are screened against totals using a rounding allowance. Automated checks do not establish agreement for every density, percentage or source note. Inspect the original edition for publication-quality use.
