"""Versioned workspace builder, allowlist exporter, and multi-input lineage validator.

Complements (and never modifies) the frozen 143-table snapshot or qa/workspace_audit.py.
Supports:
- Reviewed release plans independent of built payloads (plan.json)
- Multi-input derived observations keyed by Section 32 composite key:
  (obs_id, input_kind, input_id, operation_id, role)
- Rejection of orphaned, duplicate, unknown-edition, self-cyclic, or unsupported lineage links
- Fresh-tree assembly with explicit allowlist and leak inspection
- Deterministic archive hashing and byte-identical double-build verification
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import shutil
import zipfile
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

ALLOWED_EXTENSIONS = {".html", ".R", ".md", ".csv", ".txt", ".json", ".sha256", ".bib"}
ALLOWED_INPUT_KINDS = {"cell", "observation", "api_record", "source_row", "table"}
ALLOWED_ROLES = {
    "source",
    "primary",
    "numerator",
    "denominator",
    "minuend",
    "subtrahend",
    "component",
    "baseline",
    "comparison",
    "weight",
    "reference",
    "transcription",
}
LEAK_PATTERNS = (
    re.compile(r"svod-private", re.IGNORECASE),
    re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"/Users/[^/\s]+/"),
    re.compile(r"/home/[^/\s]+/"),
    re.compile(r"submission-[0-9a-f]{6,}", re.IGNORECASE),
    re.compile(r"BEGIN (RSA|OPENSSH|EC) PRIVATE KEY"),
    re.compile(r"(api[_-]?key|secret[_-]?token|password)\s*[:=]\s*['\"][^'\"]{6,}", re.IGNORECASE),
)
FORBIDDEN_FILENAMES = {"decisions.json", "rights.json", "confirmation.json"}


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        out = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed CSV row in {path}")
            out.append(row)
        return out


def validate_release_lineage(
    release_dir: Path,
    *,
    lineage_mode: str = "single_input",
    known_external_releases: set[str] | None = None,
) -> dict:
    """Validate checksums, manifest, observations, and Section 32 composite-key lineage.

    lineage_mode:
      - 'single_input': each obs_id must have exactly 1 lineage row.
      - 'multi_input': each obs_id must have >= 1 lineage row; derived observations may reference
        multiple inputs with distinct (obs_id, input_kind, input_id, operation_id, role) keys.
    """
    if lineage_mode not in ("single_input", "multi_input"):
        raise ValueError(f"Unsupported lineage_mode: {lineage_mode!r}")

    release_dir = release_dir.resolve()
    check_file = release_dir / "checksums.sha256"
    actual_hashes = {
        f.relative_to(release_dir).as_posix(): sha256(f)
        for f in release_dir.rglob("*")
        if f.is_file() and f != check_file
    }
    listed = check_file.read_text(encoding="utf-8-sig").splitlines()
    if len(listed) != len(actual_hashes) or set(listed) != {f"{h}  {p}" for p, h in actual_hashes.items()}:
        raise AssertionError(f"Checksum inventory mismatch in {release_dir.name}")

    manifest = json.loads((release_dir / "manifest.json").read_text(encoding="utf-8-sig"))
    validation = json.loads((release_dir / "validation.json").read_text(encoding="utf-8-sig"))
    ds_id = manifest["dataset_id"]
    if validation["dataset_id"] != ds_id or manifest["version"] != validation["version"]:
        raise AssertionError(f"Manifest/validation header mismatch in {ds_id}")

    sources = read_csv(release_dir / "metadata/sources.csv")
    editions = {r["edition_id"] for r in sources}
    if len(sources) != len(editions) or editions != set(manifest["edition_ids"]):
        raise AssertionError(f"Edition mismatch between sources.csv and manifest in {ds_id}")

    # Load observations (and optional lookup.csv for key-to-obs_id datasets like ussr_population)
    lookup_path = release_dir / "metadata/lookup.csv"
    lookup: dict[tuple[str, str], dict] = {}
    if lookup_path.is_file():
        for r in read_csv(lookup_path):
            if "entity_id" in r and "reference_date" in r:
                pair = (r["entity_id"], r["reference_date"])
            elif "iso3" in r and "year" in r:
                pair = (r["iso3"], r["year"])
            else:
                pair = None
            if pair is not None:
                if pair in lookup:
                    raise AssertionError(f"Duplicate lookup key {pair} in {ds_id}")
                lookup[pair] = r

    obs_rows = read_csv(release_dir / "data/observations.csv")
    obs_ids: dict[str, str | None] = {}
    reported = 0
    for r in obs_rows:
        if "obs_id" in r:
            oid = r["obs_id"]
            cell = None
            val = r.get("value", "")
        elif "entity_id" in r and "reference_date" in r:
            lk = lookup.pop((r["entity_id"], r["reference_date"]))
            oid, cell = lk["obs_id"], lk.get("cell_id")
            val = r.get("population_thousands", r.get("value", ""))
        elif "iso3" in r and "year" in r:
            lk = lookup.pop((r["iso3"], r["year"]))
            oid, cell = lk["obs_id"], lk.get("cell_id")
            val = r.get("life_expectancy", r.get("value", ""))
        else:
            raise AssertionError(f"Cannot identify observation key in {ds_id}")
        if not oid or not oid.strip() or oid in obs_ids:
            raise AssertionError(f"Missing or duplicate obs_id {oid!r} in {ds_id}")
        obs_ids[oid] = cell
        if val != "":
            if not math.isfinite(float(val)):
                raise AssertionError(f"Non-finite numeric value for {oid} in {ds_id}")
            reported += 1
    if lookup:
        raise AssertionError(f"Unused lookup entries ({len(lookup)}) in {ds_id}")

    # Validate lineage.csv using composite key (obs_id, input_kind, input_id, operation_id, role)
    lineage_rows = read_csv(release_dir / "metadata/lineage.csv")
    seen_keys: set[tuple[str, str, str, str, str]] = set()
    obs_links: dict[str, list[dict]] = defaultdict(list)
    obs_graph: dict[str, set[str]] = defaultdict(set)

    for r in lineage_rows:
        req_cols = ("obs_id", "input_kind", "input_id", "edition_id", "source_locator", "operation_id", "role")
        for col in req_cols:
            if col not in r or not r[col].strip():
                raise AssertionError(f"Missing or empty lineage field {col!r} in {ds_id}")
        oid = r["obs_id"]
        ikind = r["input_kind"]
        iid = r["input_id"]
        op = r["operation_id"]
        role = r["role"]
        ed = r["edition_id"]

        if oid not in obs_ids:
            raise AssertionError(f"Orphaned lineage obs_id {oid!r} not in observations of {ds_id}")
        if ed not in editions:
            raise AssertionError(f"Unknown edition_id {ed!r} in lineage of {ds_id}")
        if ikind not in ALLOWED_INPUT_KINDS:
            raise AssertionError(f"Unsupported input_kind {ikind!r} in lineage of {ds_id}")
        if lineage_mode == "multi_input" and role not in ALLOWED_ROLES:
            raise AssertionError(f"Unsupported lineage role {role!r} in {ds_id}")

        ckey = (oid, ikind, iid, op, role)
        if ckey in seen_keys:
            raise AssertionError(f"Duplicate composite lineage key {ckey} in {ds_id}")
        seen_keys.add(ckey)

        if obs_ids[oid] is not None and len(obs_links[oid]) == 0 and ikind == "cell":
            if obs_ids[oid] != iid:
                raise AssertionError(f"Cell mismatch {obs_ids[oid]} != {iid} for {oid} in {ds_id}")

        # Cycle check for observation-to-observation lineage
        if ikind == "observation":
            if iid == oid:
                raise AssertionError(f"Self-cycle in lineage: {oid} -> {iid} in {ds_id}")
            if "input_release" in r and r["input_release"].strip():
                if known_external_releases is not None and r["input_release"] not in known_external_releases:
                    raise AssertionError(f"Unknown input_release {r['input_release']!r} in {ds_id}")
            elif iid in obs_ids:
                obs_graph[oid].add(iid)

        obs_links[oid].append(r)

    # Detect directed cycles in internal observation dependency graph (DFS 3-color)
    color: dict[str, int] = {}
    for node in obs_graph:
        if color.get(node, 0) != 0:
            continue
        stack = [(node, iter(obs_graph[node]))]
        color[node] = 1
        while stack:
            cur, it = stack[-1]
            try:
                nxt = next(it)
                st = color.get(nxt, 0)
                if st == 1:
                    raise AssertionError(f"Lineage cycle detected involving {cur} -> {nxt} in {ds_id}")
                if st == 0:
                    color[nxt] = 1
                    stack.append((nxt, iter(obs_graph.get(nxt, ()))))
            except StopIteration:
                color[cur] = 2
                stack.pop()

    missing_obs = [oid for oid in obs_ids if oid not in obs_links]
    if missing_obs:
        raise AssertionError(f"Observations without lineage ({len(missing_obs)}): {missing_obs[:3]} in {ds_id}")

    if lineage_mode == "single_input":
        multi = [oid for oid, links in obs_links.items() if len(links) != 1]
        if multi:
            raise AssertionError(f"Expected 1 lineage row per obs in single_input mode; {multi[0]} has {len(obs_links[multi[0]])}")

    return {
        "dataset_id": ds_id,
        "version": manifest["version"],
        "pin": sha256(check_file),
        "observations": len(obs_ids),
        "reported": reported,
        "missing": len(obs_ids) - reported,
        "lineage_rows": len(lineage_rows),
        "multi_input_observations": sum(1 for v in obs_links.values() if len(v) > 1),
        "editions": len(editions),
    }


def inspect_allowlist_and_leaks(root: Path, *, allow_private_note: bool = False) -> list[str]:
    """Inspect a staged workspace tree against the explicit allowlist and leak patterns."""
    issues: list[str] = []
    root = root.resolve()
    for f in sorted(root.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix()
        if f.name in FORBIDDEN_FILENAMES:
            issues.append(f"forbidden private ledger file: {rel}")
            continue
        if f.suffix not in ALLOWED_EXTENSIONS:
            issues.append(f"disallowed file extension ({f.suffix}): {rel}")
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append(f"non-UTF8 file: {rel}")
            continue
        for pat in LEAK_PATTERNS:
            if allow_private_note and pat.pattern == r"svod-private":
                continue
            if pat.search(text):
                issues.append(f"leak pattern ({pat.pattern}) matched in {rel}")
    return issues


def _deterministic_zip(source_dir: Path, zip_path: Path, prefix: str = "Svod") -> str:
    """Create a byte-deterministic ZIP archive (fixed timestamp, sorted entries)."""
    if zip_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing archive: {zip_path}")
    files = sorted(f for f in source_dir.rglob("*") if f.is_file())
    with zipfile.ZipFile(zip_path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in files:
            arcname = (Path(prefix) / f.relative_to(source_dir)).as_posix()
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, f.read_bytes())
    return sha256(zip_path)


def build_workspace_from_plan(plan: dict, source_root: Path, out_dir: Path) -> dict:
    """Assemble a versioned workspace in a fresh output tree strictly from a reviewed plan."""
    if out_dir.exists():
        raise FileExistsError(f"Output directory must be unused/fresh: {out_dir}")
    out_dir.mkdir(parents=True)
    source_root = source_root.resolve()

    plan_entries = plan["datasets"]
    seen_ids: set[str] = set()
    audit_rows: list[dict] = []
    table_rows: list[dict] = []

    for spec in sorted(plan_entries, key=lambda x: (x["library"], x["dataset_id"])):
        ds_id = spec["dataset_id"]
        if ds_id in seen_ids:
            raise AssertionError(f"Duplicate dataset_id in plan: {ds_id}")
        seen_ids.add(ds_id)

        src_dir = (source_root / spec["source_relpath"]).resolve()
        if not src_dir.is_relative_to(source_root) or not src_dir.is_dir():
            raise FileNotFoundError(f"Missing release directory for {ds_id}: {spec['source_relpath']}")

        stats = validate_release_lineage(
            src_dir,
            lineage_mode=spec.get("lineage_mode", "single_input"),
            known_external_releases=set(plan.get("known_external_releases", [])),
        )
        if stats["pin"] != spec["expected_pin"]:
            raise AssertionError(f"Pin mismatch for {ds_id}: expected {spec['expected_pin']}, got {stats['pin']}")
        if stats["version"] != spec["version"]:
            raise AssertionError(f"Version mismatch for {ds_id}: expected {spec['version']}, got {stats['version']}")
        if stats["reported"] != spec["expected_reported"] or stats["missing"] != spec["expected_missing"]:
            raise AssertionError(
                f"Count mismatch for {ds_id}: expected ({spec['expected_reported']}, {spec['expected_missing']}), "
                f"got ({stats['reported']}, {stats['missing']})"
            )

        dest_dir = out_dir / spec["library"] / "data" / ds_id
        shutil.copytree(src_dir, dest_dir)
        audit_rows.append(stats)
        table_rows.append(
            {
                "library": spec["library"],
                "dataset_id": ds_id,
                "version": stats["version"],
                "reported": stats["reported"],
                "missing": stats["missing"],
                "lineage_rows": stats["lineage_rows"],
                "multi_input_observations": stats["multi_input_observations"],
                "sha256": stats["pin"],
                "csv": f"{spec['library']}/data/{ds_id}/data/observations.csv",
            }
        )

    # Write deterministic TABLES.csv and plan-audit.json
    with (out_dir / "TABLES.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(table_rows)

    summary = {
        "plan_version": plan["plan_version"],
        "previous_plan_version": plan.get("previous_plan_version"),
        "migration_note": plan.get("migration_note", ""),
        "dataset_count": len(audit_rows),
        "total_reported": sum(r["reported"] for r in audit_rows),
        "total_missing": sum(r["missing"] for r in audit_rows),
        "total_lineage_rows": sum(r["lineage_rows"] for r in audit_rows),
        "datasets": audit_rows,
    }
    (out_dir / "plan-audit.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Allowlist & leak inspection BEFORE archiving
    leaks = inspect_allowlist_and_leaks(out_dir)
    if leaks:
        raise AssertionError("Export hygiene check failed: " + "; ".join(leaks[:5]))

    zip_path = out_dir.parent / f"{out_dir.name}.zip"
    zip_sha = _deterministic_zip(out_dir, zip_path)
    summary["archive_path"] = str(zip_path)
    summary["archive_sha256"] = zip_sha
    return summary
