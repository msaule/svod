# Working with the portable tables

Start with the fictional example file in the local catalog. Save example_population.csv in a clean working directory. Compare its SHA-256 against the catalog. For an extracted release use data/observations.csv instead. Preserve the original CSV bytes for future verification.

## Python

Use the standard library. Run in a clean directory containing the CSV.

```python
import csv
from datetime import date
with open("example_population.csv", encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream, strict=True))
keys = [(r["entity_id"], date.fromisoformat(r["reference_date"])) for r in rows]
assert len(rows) == len(set(keys)) == 6
for year, total in ((2000, 100), (2010, 110)):
    subset = [r for r in rows if date.fromisoformat(r["reference_date"]).year == year]
    amounts = {r["entity_id"]: int(r["population_thousands"]) for r in subset}
    assert amounts["T00"] == total == amounts["T01"] + amounts["T02"]
```

## Stata

Use an empty session with no unsaved dataset. This example is an import recipe pending a Stata runtime check.

```stata
import delimited using "example_population.csv", varnames(1) encoding("utf-8") stringcols(_all)
generate day = daily(reference_date, "YMD")
format day %td
assert !missing(day)
isid entity_id day
destring population_thousands, generate(persons_k)
bysort day: egen sum_k = total(cond(level == "republic", persons_k, 0))
assert sum_k == persons_k if level == "union"
assert _N == 6
```

## Spreadsheet software

Import through the text or CSV dialog. Set UTF-8, a comma separator, double-quoted text and a decimal point. Disable automatic inference and formula evaluation. Keep both name columns, identifiers, level and basis as text. Import reference_date as text or explicitly year-month-day, population_thousands and source_page as whole numbers. Verify the six distinct pairs of ID and date. Sort by ID then date. In a pivot table, use year as the row field and sum the population field for republics only. Expect 100 thousand and 110 thousand. Adding the total again would double each result.

## Interpreting other releases

Use the schema corresponding to the resource. An empty field represents null. Literal NA can be text. Preserve identifier zeros. Retain full-precision decimal values for replication and round only for display. Reference dates and country-year estimates are different grains. Record release pins and all original provider credits when analyzing approved extracts. None of these examples grants redistribution permission.
