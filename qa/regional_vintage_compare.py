"""Modern regional vintage comparison (Priority 4):
Compare Gross Regional Product (Валовой региональный продукт, million RUB) across
overlapping To Be Precise processed Rosstat vintages:
- Vintage 1 (extended / rus_regions_08, indicator 08010000, 2000-2021)
- Vintage 2 (regions_next / ru26_01, indicator Y477110005, 2001-2023)

Computes matched, ambiguous, missing, excluded, and changed totals; preserves
leading-zero OKTMO/OKATO strings; explicitly tests nested territories, mergers,
and unmatched identifiers. Read-only with respect to release data.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

PRIVATE = Path("../svod-private").resolve()
V1_PATH = PRIVATE / "extended/data/rus_regions_08/data/observations.csv"
V2_PATH = PRIVATE / "regions_next/library/data/ru26_01/data/observations.csv"
OUT_DIR = PRIVATE / "evidence/regional_comparison_20261218"


def load_series(path: Path, indicator: str) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["indicator"] == indicator]


def dec(s: str) -> Decimal | None:
    s = (s or "").strip()
    return Decimal(s) if s else None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    v1 = load_series(V1_PATH, "08010000")
    v2 = load_series(V2_PATH, "Y477110005")

    # Verify leading zeros preserved (e.g., Altai Krai = '01000000', Bashkortostan = '80000000')
    v1_leading = sorted({r["oktmo"] for r in v1 if r["oktmo"].startswith("0") and r["oktmo"] != "00000000"})
    v2_leading = sorted({r["oktmo"] for r in v2 if r["oktmo"].startswith("0") and r["oktmo"] != "00000000"})
    assert "01000000" in v1_leading and "01000000" in v2_leading

    # Index by (oktmo, year) — detect ambiguous codes (like '00000000' shared across federal districts/country!)
    v1_by_oktmo: dict[tuple[str, str], list[dict]] = defaultdict(list)
    v2_by_oktmo: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in v1:
        v1_by_oktmo[(r["oktmo"], r["year"])].append(r)
    for r in v2:
        v2_by_oktmo[(r["oktmo"], r["year"])].append(r)

    overlap_years = sorted(
        {r["year"] for r in v1} & {r["year"] for r in v2}
    )
    v1_only_years = sorted({r["year"] for r in v1} - set(overlap_years))
    v2_only_years = sorted({r["year"] for r in v2} - set(overlap_years))

    # Classify every (oktmo, year) key in overlap_years
    stats = Counter()
    revisions: list[dict] = []
    unmatched_v1: dict[str, set[str]] = defaultdict(set)
    unmatched_v2: dict[str, set[str]] = defaultdict(set)
    ambiguous_keys: list[tuple[str, str, int, int]] = []
    sum_v1_matched = Decimal("0")
    sum_v2_matched = Decimal("0")
    sum_v1_changed = Decimal("0")
    sum_v2_changed = Decimal("0")

    all_keys = sorted(
        k for k in (set(v1_by_oktmo) | set(v2_by_oktmo)) if k[1] in overlap_years
    )
    for key in all_keys:
        a = v1_by_oktmo.get(key, [])
        b = v2_by_oktmo.get(key, [])
        if len(a) > 1 or len(b) > 1:
            stats["ambiguous_oktmo_year"] += 1
            ambiguous_keys.append((key[0], key[1], len(a), len(b)))
            continue
        if a and not b:
            stats["unmatched_v1_only"] += 1
            unmatched_v1[key[0]].add(a[0]["territory"])
            continue
        if b and not a:
            stats["unmatched_v2_only"] += 1
            unmatched_v2[key[0]].add(b[0]["territory"])
            continue
        ra, rb = a[0], b[0]
        va, vb = dec(ra["value"]), dec(rb["value"])
        if va is None and vb is None:
            stats["matched_both_missing"] += 1
        elif va is None or vb is None:
            stats["matched_one_missing"] += 1
            revisions.append(
                {
                    "oktmo": key[0],
                    "year": key[1],
                    "territory_v1": ra["territory"],
                    "territory_v2": rb["territory"],
                    "v1_value": ra["value"],
                    "v2_value": rb["value"],
                    "diff": "",
                    "pct_diff": "",
                    "status": "one_missing",
                }
            )
        else:
            sum_v1_matched += va
            sum_v2_matched += vb
            diff = vb - va
            if diff == 0:
                stats["matched_exact"] += 1
            else:
                stats["matched_revised"] += 1
                sum_v1_changed += va
                sum_v2_changed += vb
                pct = (diff / va * Decimal("100")) if va != 0 else Decimal("0")
                revisions.append(
                    {
                        "oktmo": key[0],
                        "year": key[1],
                        "territory_v1": ra["territory"],
                        "territory_v2": rb["territory"],
                        "v1_value": ra["value"],
                        "v2_value": rb["value"],
                        "diff": str(diff),
                        "pct_diff": f"{pct:.4f}",
                        "status": "revised",
                    }
                )

    # Test 1: Nested territories (Tyumen Oblast + KhMAO + YaNAO; Arkhangelsk Oblast + Nenets AO) in 2020
    def find_rows(rows: list[dict], year: str, substrings: list[str]) -> list[dict]:
        return [
            r
            for r in rows
            if r["year"] == year and any(sub.lower() in r["territory"].lower() for sub in substrings)
        ]

    nested_2020 = {
        "v1_tyumen_family": [
            (r["oktmo"], r["territory"], r["level"], r["value"])
            for r in find_rows(v1, "2020", ["Тюменская", "Ханты-Мансийский", "Ямало-Ненецкий"])
        ],
        "v2_tyumen_family": [
            (r["oktmo"], r["territory"], r["level"], r["value"])
            for r in find_rows(v2, "2020", ["Тюменская", "Ханты-Мансийский", "Ямало-Ненецкий"])
        ],
        "v1_arkhangelsk_family": [
            (r["oktmo"], r["territory"], r["level"], r["value"])
            for r in find_rows(v1, "2020", ["Архангельская", "Ненецкий"])
        ],
        "v2_arkhangelsk_family": [
            (r["oktmo"], r["territory"], r["level"], r["value"])
            for r in find_rows(v2, "2020", ["Архангельская", "Ненецкий"])
        ],
    }

    # Test 2: Historical mergers (Perm/Komi-Permyak 2005; Chita/Agin-Buryat -> Zabaykalsky 2008; Kamchatka/Koryak 2007)
    merger_terms = ["Перм", "Коми-Пермяцк", "Забайкальск", "Читинск", "Агинск", "Камчат", "Коряк"]
    mergers = {
        "v1_entities": sorted(
            {
                (r["oktmo"], r["territory"], min(x["year"] for x in v1 if x["territory"] == r["territory"] and x["value"]), max(x["year"] for x in v1 if x["territory"] == r["territory"] and x["value"]))
                for r in v1
                if any(t.lower() in r["territory"].lower() for t in merger_terms) and r["value"]
            }
        ),
        "v2_entities": sorted(
            {
                (r["oktmo"], r["territory"], min(x["year"] for x in v2 if x["territory"] == r["territory"] and x["value"]), max(x["year"] for x in v2 if x["territory"] == r["territory"] and x["value"]))
                for r in v2
                if any(t.lower() in r["territory"].lower() for t in merger_terms) and r["value"]
            }
        ),
    }

    # Test 3: Unmatched identifiers (present in only one vintage, or bogus/non-existent OKTMO probe)
    probe_missing = ("99999999", "2020")
    assert probe_missing not in v1_by_oktmo and probe_missing not in v2_by_oktmo

    # Write revisions CSV and summary JSON
    with (OUT_DIR / "grp_revisions_2001_2021.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["oktmo", "year", "territory_v1", "territory_v2", "v1_value", "v2_value", "diff", "pct_diff", "status"],
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(revisions)

    report = {
        "measure": "Валовой региональный продукт (Gross Regional Product, million RUB, current basic prices)",
        "v1": {"dataset": "rus_regions_08", "indicator": "08010000", "rows": len(v1), "years": [min(r["year"] for r in v1), max(r["year"] for r in v1)]},
        "v2": {"dataset": "ru26_01", "indicator": "Y477110005", "rows": len(v2), "years": [min(r["year"] for r in v2), max(r["year"] for r in v2)]},
        "overlap_years": [overlap_years[0], overlap_years[-1], len(overlap_years)],
        "excluded_non_overlap_years": {"v1_only": v1_only_years, "v2_only": v2_only_years},
        "leading_zero_oktmo_samples": {"v1_count": len(v1_leading), "v2_count": len(v2_leading), "sample": v1_leading[:6]},
        "join_counts_on_oktmo_year_overlap": dict(stats),
        "ambiguous_oktmo_codes": sorted({k[0] for k in ambiguous_keys}),
        "unmatched_v1_only_oktmo": {k: sorted(v) for k, v in sorted(unmatched_v1.items())},
        "unmatched_v2_only_oktmo": {k: sorted(v) for k, v in sorted(unmatched_v2.items())},
        "totals_on_matched_finite_pairs": {
            "v1_sum_million_rub": str(sum_v1_matched),
            "v2_sum_million_rub": str(sum_v2_matched),
            "net_revision_million_rub": str(sum_v2_matched - sum_v1_matched),
            "v1_changed_subset_sum": str(sum_v1_changed),
            "v2_changed_subset_sum": str(sum_v2_changed),
        },
        "nested_territories_2020": nested_2020,
        "mergers_observed": mergers,
        "official_rosstat_s41_s43_status": "TLS verification failed (self-signed certificate in chain) on 2026-12-18; To Be Precise vintages NOT relabeled as direct official Rosstat.",
    }
    (OUT_DIR / "grp_vintage_comparison.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
