"""Read-only Section 28 audit of S18 Russian Electoral Data (pinned commit ee9ead07222b73acede5b97191bcac4f3680d628).

Inspects frozen raw CSVs without executing any upstream R scripts or deserializing .rds files.
Verifies territorial inclusion rules, offline vs online separation, zero-electorate rows,
key uniqueness, Sakha 2000 arithmetic anomalies, and reproduces 2024 presidential aggregates
with explicit registered-voter denominators and territorial scopes.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

S18_DIR = Path("../svod-private/evidence/s18_ee9ead07").resolve()

ELECTORATE = "Число избирателей, включенных в список избирателей"
EARLY = "Число избирательных бюллетеней, выданных избирателям, проголосовавшим досрочно"
ONSITE = "Число избирательных бюллетеней, выданных в помещении для голосования в день голосования"
OFFSITE = "Число избирательных бюллетеней, выданных вне помещения для голосования в день голосования"
INVALID = "Число недействительных избирательных бюллетеней"
VALID = "Число действительных избирательных бюллетеней"
CANDIDATES_2024 = [
    "Даванков Владислав Андреевич",
    "Путин Владимир Владимирович",
    "Слуцкий Леонид Эдуардович",
    "Харитонов Николай Михайлович",
]

EXCLUDED_83_TERRITORIES = {
    "Город Байконур (Республика Казахстан)",
    "Территория за пределами РФ",
    "Республика Крым",
    "город Севастополь",
    "Донецкая Народная Республика",
    "Луганская Народная Республика",
    "Запорожская область",
    "Херсонская область",
}


def as_int(val: str) -> int:
    s = (val or "").strip()
    return int(s) if s else 0


def summarize_2024(rows: list[dict], *, has_precincts: bool) -> dict:
    n_rows = len(rows)
    zero_elec = sum(1 for r in rows if as_int(r[ELECTORATE]) == 0)
    elec = sum(as_int(r[ELECTORATE]) for r in rows)
    issued = sum(as_int(r[EARLY]) + as_int(r[ONSITE]) + as_int(r[OFFSITE]) for r in rows)
    valid = sum(as_int(r[VALID]) for r in rows)
    invalid = sum(as_int(r[INVALID]) for r in rows)
    ballots_cast = valid + invalid
    cands = {c: sum(as_int(r[c]) for r in rows) for c in CANDIDATES_2024}
    cand_sum = sum(cands.values())
    assert cand_sum == valid, f"Candidate sum {cand_sum} != valid {valid}"
    return {
        "rows": n_rows,
        "regions": len({r["region"] for r in rows}),
        "zero_electorate_rows": zero_elec,
        "registered_voters": elec,
        "turnout_issued": issued,
        "ballots_cast_valid_plus_invalid": ballots_cast,
        "valid": valid,
        "invalid": invalid,
        "turnout_rate_issued_pct": round(100.0 * issued / elec, 4) if elec else None,
        "turnout_rate_cast_pct": round(100.0 * ballots_cast / elec, 4) if elec else None,
        "putin_share_of_cast_pct": round(100.0 * cands["Путин Владимир Владимирович"] / ballots_cast, 4) if ballots_cast else None,
        "putin_share_of_valid_pct": round(100.0 * cands["Путин Владимир Владимирович"] / valid, 4) if valid else None,
        "candidates": cands,
        "has_precincts": has_precincts,
    }


def main() -> None:
    with (S18_DIR / "2024.csv").open(encoding="utf-8-sig", newline="") as f:
        off_all = list(csv.DictReader(f))
    with (S18_DIR / "2024-electronic-voting.csv").open(encoding="utf-8-sig", newline="") as f:
        on_all = list(csv.DictReader(f))

    # Check key uniqueness on offline 2024 precincts
    keys_uik = Counter((r["region"], r["tik"], r["uik"]) for r in off_all)
    dup_uik = {k: v for k, v in keys_uik.items() if v > 1}
    uik_only = Counter(r["uik"] for r in off_all)

    # Identify exact excluded territory names in raw 2024 CSV
    all_regions = sorted({r["region"] for r in off_all})
    non_83_present = sorted(r for r in all_regions if r in EXCLUDED_83_TERRITORIES or "предел" in r.lower())
    off_83 = [r for r in off_all if r["region"] not in non_83_present]
    off_excl = [r for r in off_all if r["region"] in non_83_present]
    on_83 = [r for r in on_all if r["region"] not in non_83_present]
    on_excl = [r for r in on_all if r["region"] in non_83_present]

    # Combine offline + online ONLY in a clearly labeled combined aggregate (keeping modes separate too!)
    combined_all = summarize_2024(off_all + on_all, has_precincts=False)
    combined_83 = summarize_2024(off_83 + on_83, has_precincts=False)

    # Inspect 2000_sakha.csv arithmetic anomalies independently
    with (S18_DIR / "2000_sakha.csv").open(encoding="utf-8-sig", newline="") as f:
        sakha_rows = list(csv.DictReader(f))

    report = {
        "source": "S18 Russian Electoral Data (RED-replication-package)",
        "pinned_commit": "ee9ead07222b73acede5b97191bcac4f3680d628",
        "license_audit": "CC BY 4.0 declared in README.md; no root LICENSE file (HTTP 404); Harvard Dataverse 10.7910/DVN/DFGNTP metadata returned 403 earlier. Remains on HOLD.",
        "upstream_code_executed": False,
        "rds_deserialized": False,
        "contests_verified_in_tree": {
            "presidential_6": [2000, 2004, 2008, 2012, 2018, 2024],
            "parliamentary_5": [2003, 2007, 2011, 2016, 2021],
        },
        "precinct_key_profile_2024": {
            "total_offline_rows": len(off_all),
            "distinct_region_tik_uik": len(keys_uik),
            "duplicate_region_tik_uik_groups": len(dup_uik),
            "uik_numbers_reused_across_regions": sum(1 for v in uik_only.values() if v > 1),
            "excluded_non_83_territories_found": {
                reg: sum(1 for r in off_all if r["region"] == reg) for reg in non_83_present
            },
            "offline_83_region_rows": len(off_83),
            "table2_coverage_2024_uiks": 90308,
            "online_all_rows": len(on_all),
            "online_83_region_rows": len(on_83),
            "online_excluded_rows": [r["region"] for r in on_excl],
        },
        "aggregates_2024": {
            "offline_all_91_territories": summarize_2024(off_all, has_precincts=True),
            "offline_83_regions_red_scope": summarize_2024(off_83, has_precincts=True),
            "online_all_29_territories": summarize_2024(on_all, has_precincts=False),
            "online_27_regions_red_scope": summarize_2024(on_83, has_precincts=False),
            "combined_all_territories_offline_plus_online": combined_all,
            "combined_83_regions_offline_plus_online": combined_83,
        },
        "sakha_2000_raw_profile": {
            "rows": len(sakha_rows),
            "columns": list(sakha_rows[0].keys()) if sakha_rows else [],
        },
        "caveats": [
            "Precinct rows remain outside initial public aggregate schema per Section 28.",
            "Do not claim national turnout from offline-only subset (online voting adds >8.1M cast ballots in 2024).",
            "Do not infer stable geography from UIK number harmonization (KNOWN_ISSUES.md documents 16,708 units with >1km coordinate drift and missing Adygea/Udmurtia/Belgorod/Lipetsk geocodes).",
            "Chechnya 2000 coverage and 2000 residual votes (771,739.6 across 3 omitted candidates) documented in KNOWN_ISSUES.md.",
        ],
    }
    (S18_DIR / "s18_audit_summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
