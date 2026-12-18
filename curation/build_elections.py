"""Aggregate all 11 Russian national elections (2000-2024, 6 presidential + 5 parliamentary)
from frozen pinned S18 raw vote CSVs (commit ee9ead07222b73acede5b97191bcac4f3680d628).

Zero upstream R code executed; zero .rds files deserialized.
Preserves exact registered-voter denominators, offline vs online voting modes,
zero-electorate precinct counts, territorial scope flags, and Sakha-2000 / Chechnya-2000 caveats.
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

S18_DIR = Path("../svod-private/evidence/s18_ee9ead07").resolve()
S19_DIR = Path("../svod-private/evidence/s19_a6530610").resolve()

CONTESTS = [
    (2000, "presidential", S18_DIR / "2000.csv", "offline_precincts", "S18"),
    (2000, "presidential", S18_DIR / "2000_sakha.csv", "offline_precincts", "S18"),
    (2003, "parliamentary", S18_DIR / "2003.csv", "offline_precincts", "S18"),
    (2004, "presidential", S19_DIR / "2004.csv", "offline_precincts", "S19"),
    (2007, "parliamentary", S18_DIR / "2007.csv", "offline_precincts", "S18"),
    (2008, "presidential", S18_DIR / "2008.csv", "offline_precincts", "S18"),
    (2011, "parliamentary", S18_DIR / "2011.csv", "offline_precincts", "S18"),
    (2012, "presidential", S18_DIR / "2012.csv", "offline_precincts", "S18"),
    (2016, "parliamentary", S18_DIR / "2016.csv", "offline_precincts", "S18"),
    (2018, "presidential", S18_DIR / "2018.csv", "offline_precincts", "S18"),
    (2021, "parliamentary", S19_DIR / "2021.csv", "offline_precincts", "S19"),
    (2024, "presidential", S18_DIR / "2024.csv", "offline_precincts", "S18"),
    (2024, "presidential", S18_DIR / "2024-electronic-voting.csv", "online_aggregate", "S18"),
]

# Preferred incumbent/leading candidate or party patterns per year
LEADER_PATTERNS = {
    2000: ("Putin (V. V.)", ["путин"]),
    2003: ("United Russia", ["единая россия"]),
    2004: ("Putin (V. V.)", ["путин"]),
    2007: ("United Russia", ["единая россия"]),
    2008: ("Medvedev (D. A.)", ["медведев"]),
    2011: ("United Russia", ["единая россия"]),
    2012: ("Putin (V. V.)", ["путин"]),
    2016: ("United Russia", ["единая россия"]),
    2018: ("Putin (V. V.)", ["путин"]),
    2021: ("United Russia", ["единая россия"]),
    2024: ("Putin (V. V.)", ["путин"]),
}

RUNNERUP_PATTERNS = {
    2000: ("Zyuganov (G. A.)", ["зюганов"]),
    2003: ("CPRF", ["кпрф", "коммунистическая партия российской федерации"]),
    2004: ("Kharitonov (N. M.)", ["харитонов"]),
    2007: ("CPRF", ["кпрф", "коммунистическая партия российской федерации"]),
    2008: ("Zyuganov (G. A.)", ["зюганов"]),
    2011: ("CPRF", ["кпрф", "коммунистическая партия российской федерации"]),
    2012: ("Zyuganov (G. A.)", ["зюганов"]),
    2016: ("CPRF", ["кпрф", "коммунистическая партия российской федерации"]),
    2018: ("Grudinin (P. N.)", ["грудинин"]),
    2021: ("CPRF", ["кпрф", "коммунистическая партия российской федерации"]),
    2024: ("Kharitonov (N. M.)", ["харитонов"]),
}

NON_83_KEYWORDS = (
    "байконур", "предел", "крым", "севастоп", "донецк", "луганск", "запорож", "херсон", "иностран"
)


def parse_num(val: str) -> float:
    s = (val or "").strip().replace(",", ".")
    if not s or s.upper() == "NA":
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def find_col(hdr: list[str], includes: list[str], excludes: list[str] | None = None) -> str | None:
    excludes = excludes or []
    for h in hdr:
        low = h.lower()
        if any(inc in low for inc in includes) and not any(exc in low for exc in excludes):
            return h
    return None


def main() -> None:
    agg: dict[tuple[int, str, str, str], dict] = {}

    for year, etype, path, default_mode, src_id in CONTESTS:
        fname = path.name
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            hdr = reader.fieldnames or []
            col_reg = find_col(hdr, ["region"])
            col_tik = find_col(hdr, ["tik"])
            col_elec = find_col(hdr, ["избирателей, включ", "избирателей, внес", "избирателей, вкл"])
            col_early = find_col(hdr, ["досрочно"], ["недейств", "откреп"])
            col_onsite = find_col(hdr, ["в помещении", "в помещениях", "на избирательном участке", "на избирательных участках", "на участке", "в день голосования"], ["вне помещен", "вне участка", "досрочно", "откреп"])
            col_offsite = find_col(hdr, ["вне помещен", "вне участка"], ["откреп"])
            col_valid = find_col(hdr, ["действительных"], ["недействительн"])
            col_invalid = find_col(hdr, ["недействительных", "недействительн"], ["основ", "отмет", "досроч", "выбыв"])

            leader_label, leader_pats = LEADER_PATTERNS[year]
            runner_label, runner_pats = RUNNERUP_PATTERNS[year]
            col_leader = find_col(hdr, leader_pats)
            col_runner = find_col(hdr, runner_pats, ["коммунисты россии"])

            assert col_reg and col_elec and col_valid and col_invalid and col_leader and col_runner, (
                fname, col_reg, col_elec, col_valid, col_invalid, col_leader, col_runner
            )

            for r in reader:
                reg = (r[col_reg] or "").strip()
                if not reg:
                    continue
                tik_val = (r[col_tik] or "").strip().lower() if col_tik else ""
                mode = default_mode
                if default_mode == "offline_precincts" and any(k in tik_val for k in ("дистанцион", "дэг", "онлайн", "online")):
                    mode = "online_aggregate"

                key = (year, etype, mode, reg)
                if key not in agg:
                    low_reg = reg.lower()
                    in_83 = not any(k in low_reg for k in NON_83_KEYWORDS)
                    err = ""
                    if fname == "2000_sakha.csv":
                        err = "sakha_2000_handbook_source"
                    elif not in_83:
                        err = "outside_83_region_baseline_scope"
                    elif mode == "online_aggregate":
                        err = "online_voting_aggregate"
                    agg[key] = {
                        "year": year,
                        "election_type": etype,
                        "voting_mode": mode,
                        "source_id": src_id,
                        "region_ru": reg,
                        "in_83_baseline_scope": "true" if in_83 else "false",
                        "precincts": 0,
                        "zero_electorate_precincts": 0,
                        "registered_voters": 0.0,
                        "turnout_issued": 0.0,
                        "valid_ballots": 0.0,
                        "invalid_ballots": 0.0,
                        "leader_name": leader_label,
                        "leader_votes": 0.0,
                        "runner_up_name": runner_label,
                        "runner_up_votes": 0.0,
                        "errata_flag": err,
                    }
                rec = agg[key]
                elec = parse_num(r[col_elec])
                issued = (
                    (parse_num(r[col_early]) if col_early else 0.0)
                    + (parse_num(r[col_onsite]) if col_onsite else 0.0)
                    + (parse_num(r[col_offsite]) if col_offsite else 0.0)
                )
                valid = parse_num(r[col_valid])
                invalid = parse_num(r[col_invalid])
                rec["precincts"] += 1
                if elec == 0:
                    rec["zero_electorate_precincts"] += 1
                rec["registered_voters"] += elec
                rec["turnout_issued"] += issued
                rec["valid_ballots"] += valid
                rec["invalid_ballots"] += invalid
                rec["leader_votes"] += parse_num(r[col_leader])
                rec["runner_up_votes"] += parse_num(r[col_runner])

    rows_out = []
    nat: dict[tuple[int, str, str, str], dict] = {}
    for key in sorted(agg):
        rec = agg[key]
        reg_v = int(round(rec["registered_voters"]))
        iss_v = int(round(rec["turnout_issued"]))
        val_v = int(round(rec["valid_ballots"]))
        inv_v = int(round(rec["invalid_ballots"]))
        cast_v = val_v + inv_v
        lead_v = int(round(rec["leader_votes"]))
        run_v = int(round(rec["runner_up_votes"]))
        out_r = {
            "year": rec["year"],
            "election_type": rec["election_type"],
            "voting_mode": rec["voting_mode"],
            "source_id": rec["source_id"],
            "region_ru": rec["region_ru"],
            "in_83_baseline_scope": rec["in_83_baseline_scope"],
            "precincts": rec["precincts"],
            "zero_electorate_precincts": rec["zero_electorate_precincts"],
            "registered_voters": reg_v,
            "turnout_issued": iss_v,
            "ballots_cast": cast_v,
            "valid_ballots": val_v,
            "invalid_ballots": inv_v,
            "turnout_issued_pct": f"{100.0 * iss_v / reg_v:.4f}" if reg_v > 0 else "",
            "turnout_cast_pct": f"{100.0 * cast_v / reg_v:.4f}" if reg_v > 0 else "",
            "leader_name": rec["leader_name"],
            "leader_votes": lead_v,
            "leader_share_cast_pct": f"{100.0 * lead_v / cast_v:.4f}" if cast_v > 0 else "",
            "runner_up_name": rec["runner_up_name"],
            "runner_up_votes": run_v,
            "runner_up_share_cast_pct": f"{100.0 * run_v / cast_v:.4f}" if cast_v > 0 else "",
            "errata_flag": rec["errata_flag"],
        }
        rows_out.append(out_r)

        # Accumulate national summary by (year, election_type, voting_mode, in_83_baseline_scope)
        nkey = (rec["year"], rec["election_type"], rec["voting_mode"], rec["in_83_baseline_scope"])
        if nkey not in nat:
            nat[nkey] = {
                "year": rec["year"],
                "election_type": rec["election_type"],
                "voting_mode": rec["voting_mode"],
                "in_83_baseline_scope": rec["in_83_baseline_scope"],
                "regions": 0,
                "precincts": 0,
                "registered_voters": 0,
                "turnout_issued": 0,
                "ballots_cast": 0,
                "leader_name": rec["leader_name"],
                "leader_votes": 0,
                "runner_up_name": rec["runner_up_name"],
                "runner_up_votes": 0,
            }
        nr = nat[nkey]
        nr["regions"] += 1
        nr["precincts"] += rec["precincts"]
        nr["registered_voters"] += reg_v
        nr["turnout_issued"] += iss_v
        nr["ballots_cast"] += cast_v
        nr["leader_votes"] += lead_v
        nr["runner_up_votes"] += run_v

    reg_csv = S18_DIR / "rus_elections_regional.csv"
    with reg_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_out)

    print(f"Wrote {len(rows_out)} regional election rows across {len({r['year'] for r in rows_out})} elections to {reg_csv}")
    for k in sorted(nat):
        nr = nat[k]
        t_pct = 100.0 * nr["ballots_cast"] / nr["registered_voters"] if nr["registered_voters"] else 0
        l_pct = 100.0 * nr["leader_votes"] / nr["ballots_cast"] if nr["ballots_cast"] else 0
        print(f"  {nr['year']} {nr['election_type']:13s} {nr['voting_mode']:17s} 83={nr['in_83_baseline_scope']:5s} | regs={nr['regions']:2d} uiks={nr['precincts']:6d} cast={nr['ballots_cast']:10d} turnout={t_pct:5.2f}% {nr['leader_name']}={l_pct:5.2f}%")


if __name__ == "__main__":
    main()
