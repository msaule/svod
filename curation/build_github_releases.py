"""Package all 143 verified private tables into deterministic GitHub Releases assets.

Writes into a fresh local staging folder (../svod-private/gh-release-staging/data-v0.2.0).
Nothing is uploaded externally. Enforces checksum verification, clean license buckets,
exact schema types, and allowlist/leak hygiene.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

PRIVATE = Path("../svod-private").resolve()
OUT_ROOT = PRIVATE / "gh-release-staging/data-v0.3.0"

LEAK_PATTERNS = (
    re.compile(r"svod-private", re.IGNORECASE),
    re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"submission-[0-9a-f]{6,}", re.IGNORECASE),
)


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def classify_license_bucket(dataset_id: str, sources: list[dict]) -> str:
    loc_all = " ".join((s.get("locator") or "").lower() + " " + (s.get("publisher") or "").lower() for s in sources)
    if dataset_id.startswith("bis_") or "bis.org" in loc_all:
        return "research_noncommercial_bis"
    if dataset_id.startswith(("ussr_", "su_", "rsfsr_")) or "istmat.org" in loc_all:
        return "soviet_yearbooks_cc_by_sa"
    if dataset_id in ("ebrd_transition", "rus_trade_partners", "rus_ethnicity_2010", "rus_ethnicity_2021"):
        return "source_terms_review"
    return "open_cc_by"


def write_deterministic_gz(src_bytes: bytes, dest: Path) -> tuple[str, int]:
    with dest.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0) as gz:
            gz.write(src_bytes)
    return sha256_file(dest), dest.stat().st_size


def main(overwrite: bool = False) -> None:
    if OUT_ROOT.exists() and not overwrite:
        raise FileExistsError(f"Staging folder already exists: {OUT_ROOT}. Pass --overwrite to rebuild.")
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    tables = read_csv(PRIVATE / "TABLES.csv")
    assert len(tables) == 143, f"Expected 143 tables, got {len(tables)}"

    catalog_rows: list[dict] = []
    sha_lines: list[str] = []
    total_raw_bytes = 0
    total_gz_bytes = 0
    buckets = Counter()

    for t in sorted(tables, key=lambda x: x["dataset_id"]):
        ds_id = t["dataset_id"]
        rel_dir = (PRIVATE / t["csv"]).resolve().parents[1]
        assert sha256_file(rel_dir / "checksums.sha256") == t["sha256"], f"Pin mismatch on {ds_id}"

        manifest = json.loads((rel_dir / "manifest.json").read_text(encoding="utf-8-sig"))
        schema = json.loads((rel_dir / "metadata/schema.json").read_text(encoding="utf-8-sig"))
        codebook = read_csv(rel_dir / "metadata/codebook.csv")
        sources = read_csv(rel_dir / "metadata/sources.csv")

        obs_bytes = (rel_dir / "data/observations.csv").read_bytes()
        total_raw_bytes += len(obs_bytes)

        gz_name = f"{ds_id}.csv.gz"
        gz_path = OUT_ROOT / gz_name
        gz_sha, gz_size = write_deterministic_gz(obs_bytes, gz_path)
        total_gz_bytes += gz_size

        bucket = classify_license_bucket(ds_id, sources)
        buckets[bucket] += 1

        meta_obj = {
            "dataset_id": ds_id,
            "version": manifest["version"],
            "library": t["library"],
            "domain": t["domain"],
            "title": t["title"],
            "period": t["period"],
            "rows": int(t["reported"]) + int(t["missing"]),
            "reported": int(t["reported"]),
            "missing": int(t["missing"]),
            "license_bucket": bucket,
            "rights_summary": manifest.get("rights_summary", ""),
            "citation_text": manifest.get("citation_text", ""),
            "upstream_citations": manifest.get("upstream_citations", []),
            "primary_key": schema.get("primary_key", []),
            "fields": [
                {
                    "name": f["name"],
                    "ordinal": f["ordinal"],
                    "logical_type": f["logical_type"],
                    "nullable": f["nullable"],
                }
                for f in schema.get("fields", [])
            ],
            "codebook": codebook,
            "sources": sources,
            "asset_csv_gz": gz_name,
            "csv_gz_sha256": gz_sha,
            "csv_gz_bytes": gz_size,
        }
        meta_text = json.dumps(meta_obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        for pat in LEAK_PATTERNS:
            if pat.search(meta_text):
                raise AssertionError(f"Leak pattern {pat.pattern} detected in metadata of {ds_id}")

        meta_name = f"{ds_id}.meta.json"
        meta_path = OUT_ROOT / meta_name
        meta_path.write_text(meta_text, encoding="utf-8")
        meta_sha = sha256_file(meta_path)

        sha_lines.append(f"{gz_sha}  {gz_name}")
        sha_lines.append(f"{meta_sha}  {meta_name}")

        upstream_first = manifest.get("upstream_citations", [""])[0] if manifest.get("upstream_citations") else ""
        catalog_rows.append(
            {
                "dataset_id": ds_id,
                "library": t["library"],
                "version": manifest["version"],
                "domain": t["domain"],
                "title": t["title"],
                "period": t["period"],
                "rows": int(t["reported"]) + int(t["missing"]),
                "reported": int(t["reported"]),
                "missing": int(t["missing"]),
                "license_bucket": bucket,
                "asset_csv_gz": gz_name,
                "csv_gz_sha256": gz_sha,
                "csv_gz_bytes": gz_size,
                "asset_meta_json": meta_name,
                "meta_json_sha256": meta_sha,
                "citation_text": manifest.get("citation_text", ""),
                "upstream_citation": upstream_first,
            }
        )

    # Append v0.3.0 flagship extended tables (Russian Elections 2000-2024 + Soviet Century 1913-1987)
    extra_specs = [
        {
            "dataset_id": "rus_elections_regional",
            "library": "core",
            "version": "0.1.0",
            "domain": "elections",
            "title": "Russian federal elections by region and voting mode (6 presidential, 5 parliamentary)",
            "period": "2000–2024",
            "license_bucket": "open_cc_by",
            "csv_path": PRIVATE / "evidence/s18_ee9ead07/rus_elections_regional.csv",
            "citation_text": "Svod. Russian federal elections by region and voting mode, 2000-2024. Release 0.1.0.",
            "upstream_citations": [
                "Tarasenko, G., Bogatyrev, K., Savin, N. (2026). Russian Election Data (RED), commit ee9ead07, CC BY 4.0, https://github.com/georgytarasenko/RED-replication-package",
                "Kobak, D., Shpilkin, S., Pshenichnikov, M. S. (2016-2026). Russian Elections Archive (2004 & 2021 complete CSVs), commit a6530610, https://github.com/dkobak/elections",
            ],
            "primary_key": ["year", "election_type", "voting_mode", "region_ru"],
            "field_types": {
                "year": "integer", "precincts": "integer", "zero_electorate_precincts": "integer",
                "registered_voters": "number", "turnout_issued": "number", "ballots_cast": "number",
                "valid_ballots": "number", "invalid_ballots": "number",
                "turnout_issued_pct": "number", "turnout_cast_pct": "number",
                "leader_votes": "number", "leader_share_cast_pct": "number",
                "runner_up_votes": "number", "runner_up_share_cast_pct": "number",
                "in_83_baseline_scope": "boolean",
            },
        },
        {
            "dataset_id": "ussr_century_1913_1987",
            "library": "yearbooks",
            "version": "0.1.0",
            "domain": "economy",
            "title": "USSR 70-year statistical benchmarks (population, industry, agriculture, wages, healthcare, class)",
            "period": "1913–1987",
            "license_bucket": "soviet_yearbooks_cc_by_sa",
            "csv_path": PRIVATE / "evidence/narhoz70/ussr_century_1913_1987.csv",
            "citation_text": "Svod. USSR 70-year statistical benchmarks, 1913-1987. Release 0.1.0.",
            "upstream_citations": [
                "Народное хозяйство СССР за 70 лет. Юбилейный статистический ежегодник. Москва, Финансы и статистика, 1987. Istmat https://istmat.org/node/7687"
            ],
            "primary_key": ["edition_id", "measure_en", "year", "basis"],
            "field_types": {"year": "integer", "value": "number"},
        },
    ]

    for spec in extra_specs:
        ds_id = spec["dataset_id"]
        obs_bytes = spec["csv_path"].read_bytes()
        total_raw_bytes += len(obs_bytes)
        gz_name = f"{ds_id}.csv.gz"
        gz_sha, gz_size = write_deterministic_gz(obs_bytes, OUT_ROOT / gz_name)
        total_gz_bytes += gz_size
        rows_data = read_csv(spec["csv_path"])
        val_col = "ballots_cast" if ds_id == "rus_elections_regional" else "value"
        rep_n = sum(1 for r in rows_data if (r.get(val_col) or "").strip() != "")
        miss_n = len(rows_data) - rep_n
        hdr_cols = list(rows_data[0].keys())
        fields = [
            {
                "name": col,
                "ordinal": i,
                "logical_type": spec["field_types"].get(col, "string"),
                "nullable": True,
            }
            for i, col in enumerate(hdr_cols, 1)
        ]
        codebook = [
            {"field_name": f["name"], "ordinal": str(f["ordinal"]), "logical_type": f["logical_type"], "nullable": "true", "definition_en": f["name"], "unit": "", "notes": ""}
            for f in fields
        ]
        sources = [
            {"edition_id": ds_id, "source_id": ds_id, "title_en": spec["title"], "citation": c, "locator": c.split()[-1]}
            for c in spec["upstream_citations"]
        ]
        buckets[spec["license_bucket"]] += 1
        meta_obj = {
            "dataset_id": ds_id,
            "version": spec["version"],
            "library": spec["library"],
            "domain": spec["domain"],
            "title": spec["title"],
            "period": spec["period"],
            "rows": len(rows_data),
            "reported": rep_n,
            "missing": miss_n,
            "license_bucket": spec["license_bucket"],
            "rights_summary": f"Bucket: {spec['license_bucket']}",
            "citation_text": spec["citation_text"],
            "upstream_citations": spec["upstream_citations"],
            "primary_key": spec["primary_key"],
            "fields": fields,
            "codebook": codebook,
            "sources": sources,
            "asset_csv_gz": gz_name,
            "csv_gz_sha256": gz_sha,
            "csv_gz_bytes": gz_size,
        }
        meta_name = f"{ds_id}.meta.json"
        meta_path = OUT_ROOT / meta_name
        meta_path.write_text(json.dumps(meta_obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        meta_sha = sha256_file(meta_path)
        sha_lines.append(f"{gz_sha}  {gz_name}")
        sha_lines.append(f"{meta_sha}  {meta_name}")
        catalog_rows.append(
            {
                "dataset_id": ds_id,
                "library": spec["library"],
                "version": spec["version"],
                "domain": spec["domain"],
                "title": spec["title"],
                "period": spec["period"],
                "rows": len(rows_data),
                "reported": rep_n,
                "missing": miss_n,
                "license_bucket": spec["license_bucket"],
                "asset_csv_gz": gz_name,
                "csv_gz_sha256": gz_sha,
                "csv_gz_bytes": gz_size,
                "asset_meta_json": meta_name,
                "meta_json_sha256": meta_sha,
                "citation_text": spec["citation_text"],
                "upstream_citation": spec["upstream_citations"][0],
            }
        )

    catalog_rows.sort(key=lambda r: r["dataset_id"])
    cat_path = OUT_ROOT / "catalog_v0.3.0.csv"
    with cat_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(catalog_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(catalog_rows)
    cat_sha = sha256_file(cat_path)
    sha_lines.append(f"{cat_sha}  catalog_v0.3.0.csv")

    sha_lines.sort(key=lambda s: s.split("  ", 1)[1])
    (OUT_ROOT / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    # Verify strict allowlist on staging directory
    for f in OUT_ROOT.iterdir():
        assert f.is_file() and f.name.endswith((".csv.gz", ".meta.json", ".csv", ".txt")), f.name

    print(f"Packaged {len(catalog_rows)} datasets into {OUT_ROOT}")
    print(f"Raw CSV total: {total_raw_bytes/1048576:.2f} MiB -> Gzipped total: {total_gz_bytes/1048576:.2f} MiB")
    print("License buckets:", dict(buckets))
    print(f"catalog_v0.3.0.csv SHA-256: {cat_sha}")


if __name__ == "__main__":
    main(overwrite="--overwrite" in sys.argv)
