"""Build unified cross-collection inventory, 48-source register crosswalk, and 13-domain coverage report.

Read-only with respect to all release payloads and captures. Writes:
- ../svod-private/evidence/unified-source-inventory.csv (private detailed inventory)
- records/source-register-crosswalk.csv (sanitized register vs actual builds crosswalk)
- records/domain-coverage.csv (actual coverage across domains, sources, years, units)
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

PROJECT = Path(".").resolve()
PRIVATE = Path("../svod-private").resolve()

LIBRARIES = {
    "core": "extended",
    "regional": "regions_next/library",
    "municipal": "municipal/library",
    "yearbooks": "yearbooks/library",
}

RIGHTS_FILES = {
    "core": "extended/rights_review.csv",
    "regional": "regions_next/library/rights_review.csv",
    "municipal": "municipal/rights.csv",
    "yearbooks": "yearbooks/library/rights_review.csv",
}


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def map_register_id(source_id: str, edition_id: str, locator: str, publisher: str) -> str:
    """Map an edition/source record to S01-S48 or an explicit EXTRA-* provider code."""
    sid = (source_id or "").strip().upper()
    ed = (edition_id or "").strip().upper()
    loc = (locator or "").lower()
    pub = (publisher or "").lower()

    if sid.startswith("S") and sid[1:].isdigit() and 1 <= int(sid[1:]) <= 48:
        return f"S{int(sid[1:]):02d}"
    if "sssr_1989_naselenie" in loc or ed == "S01-1990":
        return "S01"
    if "sssr_1989_zanyatost" in loc:
        return "S02"
    if "istmat.org/node/20389" in loc or "/uploads/20389/" in loc or "S46" in ed:
        return "S46"
    if "istmat.org/node/15967" in loc or "/uploads/15967/" in loc or "S47" in ed:
        return "S47"
    if "istmat.org/node/17071" in loc or "/uploads/17071/" in loc or "S48" in ed:
        return "S48"
    if "statdata.ru" in loc:
        return "EXTRA-STATDATA"
    if "istmat.org" in loc or "исторические материалы" in pub or ed.startswith("IST"):
        return "S03"
    if "worldbank.org" in loc or "world bank" in pub or "wdi" in ed.lower():
        return "S29"
    if "population.un.org" in loc or "wpp" in ed.lower():
        return "S30"
    if "comtrade" in loc or "comtrade" in pub:
        return "S32"
    if "ebrd" in loc or "ebrd" in pub:
        return "S27"
    if "maddison" in loc or "rug.nl" in loc or "mpd" in ed.lower():
        return "S28"
    if "ucdp" in loc or "ucdp" in pub:
        return "S35"
    if "eurostat" in loc or "ec.europa.eu" in loc or "eurostat" in pub:
        return "S36"
    if "bdl.stat.gov.pl" in loc or "poland" in pub or "gus" in pub:
        return "S37"
    if "unstats.un.org" in loc or "m49" in ed.lower():
        return "S45"
    if "bis.org" in loc or "bank for international settlements" in pub or ed.startswith("BIS"):
        return "EXTRA-BIS"
    if "tochno" in loc or "to be precise" in pub or "если быть точным" in pub:
        return "EXTRA-TOCHNO"
    if "stat.ee" in loc or "estonia" in pub:
        return "EXTRA-ESTSTAT"
    if "demoscope" in loc:
        return "S04"
    return "EXTRA-OTHER"


def load_input_receipts() -> dict[str, list[dict]]:
    """Index known input file receipts from evidence/input-files.csv plus newer library inputs."""
    by_ds: dict[str, list[dict]] = defaultdict(list)
    inv_file = PRIVATE / "evidence/input-files.csv"
    if inv_file.is_file():
        for r in read_csv(inv_file):
            p = (PRIVATE.parent / r["file"]).resolve()
            size = p.stat().st_size if p.is_file() else ""
            by_ds[r["dataset_id"]].append(
                {
                    "input": r["input"],
                    "file": r["file"],
                    "sha256": r["sha256"],
                    "bytes": size,
                    "retrieved_utc": r["retrieved_utc"],
                    "url": r["url"],
                }
            )

    # Scan BIS, regions_next, municipal, and yearbook input receipts
    extra_dirs = [
        ("bis", PRIVATE / "modern/inputs"),
        ("regions_next", PRIVATE / "regions_next/inputs"),
        ("yearbooks", PRIVATE / "panel/inputs"),
    ]
    for tag, folder in extra_dirs:
        if not folder.is_dir():
            continue
        for rec in sorted(folder.glob("*.receipt")) + sorted(folder.glob("*.json")):
            try:
                data = json.loads(rec.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            if not isinstance(data, dict) or "sha256" not in data:
                continue
            by_ds[f"__pool_{tag}"].append(
                {
                    "input": rec.stem,
                    "file": rec.relative_to(PRIVATE.parent).as_posix(),
                    "sha256": data.get("sha256", ""),
                    "bytes": data.get("bytes", ""),
                    "retrieved_utc": data.get("retrieved_utc", ""),
                    "url": data.get("final_url") or data.get("url", ""),
                }
            )
    return by_ds


def build_inventory() -> None:
    register_rows = read_csv(PROJECT / "records/source-register.csv")
    register_by_id = {r["source"]: r for r in register_rows}
    receipts = load_input_receipts()

    # Load terms evidence
    terms_rows = read_csv(PRIVATE / "evidence/terms.csv") if (PRIVATE / "evidence/terms.csv").is_file() else []
    terms_map = {r["group"]: r["terms_file"] for r in terms_rows}
    s29_terms_file = PRIVATE / "evidence/s29_terms_20261218/receipts.json"
    if s29_terms_file.is_file():
        terms_map["S29"] = "svod-private/evidence/s29_terms_20261218/wb_public_licenses.html"

    # Load rights review statuses per library
    rights_status: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for lib, rel in RIGHTS_FILES.items():
        for r in read_csv(PRIVATE / rel):
            ds = r.get("dataset_id") or r["asset_id"].split("/")[0]
            ed = r.get("edition_id") or r["edition"]
            rights_status[(lib, ds, ed)].add(r["public_archive"])

    tables = read_csv(PRIVATE / "TABLES.csv")
    assert len(tables) == 143, f"Expected 143 tables in TABLES.csv, got {len(tables)}"

    # Also inspect the standalone S29 pilot (kept explicitly separate from the 143 workspace count)
    entries: list[tuple[str, str, Path, dict]] = []
    for t in tables:
        d = (PRIVATE / t["csv"]).resolve().parents[1]
        entries.append((t["library"], t["dataset_id"], d, t))

    s29_dir = PRIVATE / "verified_a/wdi_life_expectancy"
    s29_pin = sha256(s29_dir / "checksums.sha256")
    entries.append(
        (
            "standalone_pilot",
            "wdi_life_expectancy",
            s29_dir,
            {
                "library": "standalone_pilot",
                "dataset_id": "wdi_life_expectancy",
                "title": "Life expectancy at birth in eight countries (standalone pilot)",
                "version": "0.1.1",
                "period": "1990–2019",
                "domain": "demography",
                "reported": "240",
                "missing": "0",
                "sha256": s29_pin,
            },
        )
    )

    unified_rows: list[dict] = []
    reg_datasets: dict[str, set[str]] = defaultdict(set)
    reg_editions: dict[str, set[str]] = defaultdict(set)
    reg_libraries: dict[str, set[str]] = defaultdict(set)
    domain_stats: dict[tuple[str, str], dict] = {}

    for lib, ds_id, folder, meta in entries:
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
        validation = json.loads((folder / "validation.json").read_text(encoding="utf-8-sig"))
        sources = read_csv(folder / "metadata/sources.csv")
        obs_path = folder / "data/observations.csv"
        primary_bytes = obs_path.stat().st_size
        codebook = read_csv(folder / "metadata/codebook.csv")
        units = sorted({c["unit"].strip() for c in codebook if c.get("unit", "").strip()})

        # Domain coverage aggregation (exclude standalone_pilot from 143-table totals; track separately)
        scope_bucket = "standalone_pilot" if lib == "standalone_pilot" else (
            "soviet" if ds_id.startswith(("ussr_", "su_", "rsfsr_")) else (
                "russian_regional_or_municipal" if ds_id.startswith(("rus_", "ru26_", "mun_")) else "comparative_or_international"
            )
        )
        dkey = (meta["domain"], scope_bucket)
        if dkey not in domain_stats:
            domain_stats[dkey] = {
                "domain": meta["domain"],
                "scope_bucket": scope_bucket,
                "tables": 0,
                "reported": 0,
                "missing": 0,
                "libraries": set(),
                "periods": set(),
                "sample_datasets": [],
                "units": set(),
            }
        st = domain_stats[dkey]
        st["tables"] += 1
        st["reported"] += int(meta["reported"])
        st["missing"] += int(meta["missing"])
        st["libraries"].add(lib)
        st["periods"].add(meta["period"])
        if len(st["sample_datasets"]) < 5:
            st["sample_datasets"].append(ds_id)
        st["units"].update(units)

        ds_receipts = receipts.get(ds_id, [])
        first_rec = next((r for r in ds_receipts if r["retrieved_utc"]), ds_receipts[0] if ds_receipts else None)
        if not first_rec:
            if lib == "regional":
                pool = receipts.get("__pool_regions_next", [])
                first_rec = next((r for r in pool if "parquet" in r["url"].lower() or "20260313" in r["file"]), pool[0] if pool else None)
            elif lib == "municipal":
                pool = receipts.get("__pool_regions_next", [])
                first_rec = next((r for r in pool if "mun" in r["file"].lower() or "20261126" in r["url"].lower()), None)
            elif ds_id.startswith("bis_"):
                pool = receipts.get("__pool_bis", [])
                first_rec = pool[0] if pool else None
            elif lib == "yearbooks":
                pool = receipts.get("__pool_yearbooks", [])
                first_rec = next((r for r in pool if "node9300" in r["file"] or "node443" in r["file"]), None)

        for src in sources:
            ed_id = src["edition_id"]
            reg_id = map_register_id(src.get("source_id", ""), ed_id, src.get("locator", ""), src.get("publisher", ""))
            if lib != "standalone_pilot":
                reg_datasets[reg_id].add(ds_id)
            else:
                reg_datasets[reg_id].add(f"{ds_id} [standalone]")
            reg_editions[reg_id].add(ed_id)
            reg_libraries[reg_id].add(lib)

            t_ev = ""
            if reg_id == "S30":
                t_ev = terms_map.get("WPP", "")
            elif reg_id == "EXTRA-TOCHNO":
                t_ev = terms_map.get("TOCHNO", "")
            elif reg_id == "S29" and lib == "standalone_pilot":
                t_ev = terms_map.get("S29", "")

            r_states = sorted(rights_status.get((lib, ds_id, ed_id), {"hold"}))
            unified_rows.append(
                {
                    "library": lib,
                    "dataset_id": ds_id,
                    "version": manifest["version"],
                    "domain": meta["domain"],
                    "edition_id": ed_id,
                    "source_id": src.get("source_id", ""),
                    "register_id": reg_id,
                    "publisher": src.get("publisher", ""),
                    "period": meta["period"],
                    "reported": meta["reported"],
                    "missing": meta["missing"],
                    "primary_bytes": primary_bytes,
                    "release_pin": meta["sha256"],
                    "input_digest": first_rec["sha256"] if first_rec else validation.get("input_digests", {}).get("capture", ""),
                    "input_bytes": first_rec["bytes"] if first_rec else "",
                    "retrieved_utc": first_rec["retrieved_utc"] if first_rec else src.get("accessed_date", ""),
                    "locator": src.get("locator", ""),
                    "review_state": validation.get("review_state", ""),
                    "rights_archive_status": ";".join(r_states),
                    "license_id": manifest.get("license_id", ""),
                    "terms_evidence": t_ev,
                }
            )

    write_csv(
        PRIVATE / "evidence/unified-source-inventory.csv",
        unified_rows,
        list(unified_rows[0].keys()),
    )

    # Build S01-S48 + EXTRA crosswalk explicitly noting conflicts with the 14 Dec register
    crosswalk_rows: list[dict] = []
    known_conflicts = {
        "S04": "Register (14 Dec) logged DNS ConnectionError; subsequent web-reader check reached S04 for census crosscheck (outside 143-table ZIP).",
        "S05": "Register (14 Dec) logged DNS ConnectionError; subsequent web-reader check reached S05 for RSFSR census crosscheck (outside 143-table ZIP).",
        "S13": "Register logged direct Rosstat TLS failure; indirect processed Rosstat series entered via EXTRA-TOCHNO (not relabeled as direct Rosstat).",
        "S15": "Register logged Rosstat TLS failure; 2010/2021 ethnicity tables used secondary extracts (noted separately).",
        "S29": "Register logged HTTP 403 on web indicator page; World Bank v2 API succeeded for both standalone pilot (rev 2026-11-11) and 10 WDI tables; API metadata + public-licenses page captured 2026-12-18.",
        "S41": "Register logged Rosstat TLS failure; designated open data passport not directly verified; processed Rosstat panels remain under EXTRA-TOCHNO.",
        "S44": "Register logged DNS ConnectionError; subsequently reached via web reader for census index check.",
    }

    for r in register_rows:
        sid = r["source"]
        ds_list = sorted(reg_datasets.get(sid, set()))
        ed_list = sorted(reg_editions.get(sid, set()))
        libs = sorted(reg_libraries.get(sid, set()))
        ingested = "yes" if ds_list else "no"
        conflict = known_conflicts.get(sid, "")
        if r["stage"] == "data" and not ds_list:
            conflict = (conflict + " " if conflict else "") + "Register stage='data' but no dataset currently mapped in 143-table snapshot."
        excl = "" if ds_list else f"not ingested ({r['route']}; register stage={r['stage']}; {r['evidence_or_next']})"
        crosswalk_rows.append(
            {
                "register_id": sid,
                "name": r["name"],
                "guide_route": r["route"],
                "register_checked_utc": r["checked_utc"],
                "register_http_status": r["status"],
                "register_stage": r["stage"],
                "ingested_in_snapshot": ingested,
                "dataset_count": len(ds_list),
                "libraries": ";".join(libs),
                "editions": ";".join(ed_list[:10]) + ("..." if len(ed_list) > 10 else ""),
                "datasets": ";".join(ds_list[:8]) + ("..." if len(ds_list) > 8 else ""),
                "public_clearance": "HOLD (all local-only)",
                "register_vs_build_conflict": conflict,
                "exclusion_reason": excl,
            }
        )

    extra_names = {
        "EXTRA-BIS": ("Bank for International Settlements (BIS) bulk releases", "Added 15 Dec outside S01-S48 register"),
        "EXTRA-TOCHNO": ("To Be Precise (Если быть точным) processed Rosstat regional & municipal panels", "Added 14-15 Dec outside S01-S48 register; secondary processed Rosstat"),
        "EXTRA-ESTSTAT": ("Statistics Estonia (stat.ee) ethnicity series", "Added 13 Dec outside S01-S48 register"),
        "EXTRA-STATDATA": ("Statdata.ru secondary 2021 Russian ethnicity extract", "Added 13 Dec as secondary fallback when direct Rosstat S15 failed TLS"),
        "EXTRA-OTHER": ("Other / secondary reference extracts", "Check individual metadata/sources.csv"),
    }
    for eid in sorted(k for k in reg_datasets if k.startswith("EXTRA-")):
        ds_list = sorted(reg_datasets[eid])
        ed_list = sorted(reg_editions[eid])
        libs = sorted(reg_libraries[eid])
        nm, note = extra_names.get(eid, (eid, "Outside S01-S48 register"))
        crosswalk_rows.append(
            {
                "register_id": eid,
                "name": nm,
                "guide_route": "Extra (not in S01-S48)",
                "register_checked_utc": "",
                "register_http_status": "",
                "register_stage": "not_in_register",
                "ingested_in_snapshot": "yes",
                "dataset_count": len(ds_list),
                "libraries": ";".join(libs),
                "editions": ";".join(ed_list[:10]) + ("..." if len(ed_list) > 10 else ""),
                "datasets": ";".join(ds_list[:8]) + ("..." if len(ds_list) > 8 else ""),
                "public_clearance": "HOLD (all local-only)",
                "register_vs_build_conflict": note,
                "exclusion_reason": "",
            }
        )

    write_csv(
        PROJECT / "records/source-register-crosswalk.csv",
        crosswalk_rows,
        list(crosswalk_rows[0].keys()),
    )

    domain_rows = []
    for (_, _), st in sorted(domain_stats.items()):
        domain_rows.append(
            {
                "domain": st["domain"],
                "scope_bucket": st["scope_bucket"],
                "tables": st["tables"],
                "reported": st["reported"],
                "missing": st["missing"],
                "libraries": ";".join(sorted(st["libraries"])),
                "sample_datasets": ";".join(st["sample_datasets"]),
                "units_observed": ";".join(sorted(st["units"])[:6]),
            }
        )
    write_csv(
        PROJECT / "records/domain-coverage.csv",
        domain_rows,
        list(domain_rows[0].keys()),
    )

    ws_rows = [r for r in unified_rows if r["library"] != "standalone_pilot"]
    print(f"Unified inventory rows: {len(unified_rows)} ({len(ws_rows)} workspace dataset-edition pairs + {len(unified_rows)-len(ws_rows)} standalone pilot)")
    print(f"Crosswalk rows: {len(crosswalk_rows)} (48 S01-S48 + {len(crosswalk_rows)-48} EXTRA providers)")
    print("Register IDs with ingested datasets:", Counter({r['register_id']: r['dataset_count'] for r in crosswalk_rows if r['dataset_count'] > 0}))
    print("Domain coverage rows:", len(domain_rows))


if __name__ == "__main__":
    build_inventory()
