"""Read-only per-candidate release readiness report alongside qa/release_audit.py.

Separates technical validity, source review, rights by asset and channel,
identifiers, accessibility, package readiness and external authorization.
A rehearsal or passing evidence check never issues publication approval.
Exit 2 = holds present, 0 = all listed evidence present (still unauthorized),
1 = technical/structural error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

from pilot_chain import chain

if not __debug__:
    raise RuntimeError("Assertions required")

EXPECTED_ASSETS: dict[str, tuple[str, list[str]]] = {
    "ussr_population": (
        "S01",
        [
            "chapter PDF",
            "rendered page images",
            "transcribed counts",
            "translated English labels",
            "derived changes",
        ],
    ),
    "wdi_life_expectancy": (
        "S29",
        ["API response", "country-year subset", "recovery results"],
    ),
}

BASE_ROLES = [
    ("scope_and_credits", "collection_editor"),
    ("domain", "domain_reviewer"),
    ("privacy", "privacy_reviewer"),
    ("rights", "rights_reviewer"),
    ("reproduction", "independent_reproducer"),
]

S01_EXTRA_ROLES = [
    ("blind_transcription", "independent_transcriber"),
    ("original_entry", "collection_editor"),
    ("reconciliation", "domain_reviewer"),
    ("translation", "bilingual_reviewer"),
]

REQUIRED_RIGHTS_FIELDS = (
    "modification",
    "commercial",
    "database_rights",
    "rights_holder",
    "expiry",
)
AMBIGUOUS_VALUES = {"", None, "unknown", "unresolved", "hold", "unconfirmed", "pending", "maybe", "conditional"}
PRIVATE_PATH_PATTERNS = (
    re.compile(r"svod-private", re.IGNORECASE),
    re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"/Users/[^/\s]+/"),
    re.compile(r"/home/[^/\s]+/"),
    re.compile(r"submission-[0-9a-f]{6,}", re.IGNORECASE),
    re.compile(r"captures/[A-Z0-9_-]+-[0-9a-f]{16,}", re.IGNORECASE),
)
FORBIDDEN_EXPORT_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_iso_date(val: object) -> date | None:
    if not isinstance(val, str) or not val.strip():
        return None
    try:
        return date.fromisoformat(val.strip())
    except ValueError:
        return None


def _check_expiry(val: object, as_of: date) -> tuple[bool, str]:
    if val in ("none", "perpetual", "no_expiry"):
        return True, "no expiry"
    parsed = _parse_iso_date(val)
    if parsed is None:
        return False, f"unconfirmed or invalid expiry ({val!r})"
    if parsed < as_of:
        return False, f"expired on {parsed.isoformat()}"
    return True, f"valid through {parsed.isoformat()}"


def _validate_decision(
    record: object,
    pin: str,
    private_root: Path,
    as_of: date,
) -> tuple[bool, str, str | None]:
    if not isinstance(record, dict):
        return False, "missing decision record", None
    if record.get("release_pin") != pin:
        return False, "release_pin mismatch", record.get("evidence")
    decision = record.get("decision")
    if decision != "approved":
        return False, f"non-approved or ambiguous decision ({decision!r})", record.get("evidence")
    for field in ("reviewer", "decision_date", "evidence", "reason"):
        val = record.get(field)
        if not isinstance(val, str) or not val.strip():
            return False, f"missing or blank {field}", record.get("evidence")
    dec_date = _parse_iso_date(record["decision_date"])
    if dec_date is None:
        return False, f"invalid decision_date ({record['decision_date']!r})", record["evidence"]
    if dec_date > as_of:
        return False, f"future decision_date ({dec_date.isoformat()})", record["evidence"]
    if "expires_on" in record and record["expires_on"] is not None:
        exp_ok, exp_msg = _check_expiry(record["expires_on"], as_of)
        if not exp_ok:
            return False, f"decision {exp_msg}", record["evidence"]
    ev_path = (private_root / record["evidence"]).resolve()
    if not ev_path.is_relative_to(private_root.resolve()):
        return False, "evidence path escapes private root", record["evidence"]
    if not ev_path.is_file():
        return False, f"evidence file missing ({record['evidence']})", record["evidence"]
    if _sha256(ev_path) != record.get("evidence_sha256"):
        return False, f"evidence digest mismatch ({record['evidence']})", record["evidence"]
    return True, f"approved by {record['reviewer']} on {dec_date.isoformat()}", record["evidence"]


def _scan_release_for_leaks(folder: Path) -> list[str]:
    issues: list[str] = []
    for f in sorted(folder.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(folder).as_posix()
        if f.suffix.lower() in FORBIDDEN_EXPORT_SUFFIXES:
            issues.append(f"forbidden binary/scan file in release: {rel}")
            continue
        if f.name in ("decisions.json", "rights.json"):
            issues.append(f"private ledger file in release: {rel}")
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append(f"non-UTF8 file in release: {rel}")
            continue
        for pat in PRIVATE_PATH_PATTERNS:
            if pat.search(text):
                issues.append(f"private path or capture reference ({pat.pattern}) in {rel}")
    return issues


def _verify_asset_inventory(
    dataset_id: str,
    relevant: list[dict],
    expected_assets: dict[str, tuple[str, list[str]]],
) -> list[str]:
    errors: list[str] = []
    if not relevant:
        return [f"no rights records match release pin for {dataset_id}"]
    ids = [r.get("asset_id") for r in relevant]
    if len(ids) != len(set(ids)):
        errors.append("duplicate asset_id in rights records")
    if dataset_id in expected_assets:
        prefix, assets = expected_assets[dataset_id]
        want = {f"{prefix}-{i}": asset for i, asset in enumerate(assets, 1)}
        got = {r.get("asset_id"): r.get("asset") for r in relevant}
        if got != want:
            missing = sorted(set(want) - set(got))
            extra = sorted(set(got) - set(want))
            changed = sorted(k for k in set(want) & set(got) if got[k] != want[k])
            parts = []
            if missing:
                parts.append(f"missing={missing}")
            if extra:
                parts.append(f"unexpected={extra}")
            if changed:
                parts.append(f"replaced={changed}")
            errors.append("asset inventory mismatch (" + "; ".join(parts) + ")")
    return errors


def evaluate_candidate(
    folder: Path,
    rights_records: list[dict],
    signatures: dict,
    private_root: Path,
    project_root: Path,
    *,
    expected_pin: str | None = None,
    expected_assets: dict[str, tuple[str, list[str]]] | None = None,
    require_independence: bool | None = None,
    as_of: date | None = None,
    run_s01_chain: bool = True,
) -> dict:
    """Return a structured read-only readiness report for one candidate directory."""
    as_of = as_of or date.today()
    asset_map = EXPECTED_ASSETS if expected_assets is None else expected_assets
    folder = folder.resolve()
    private_root = private_root.resolve()
    project_root = project_root.resolve()

    manifest_path = folder / "manifest.json"
    checksums_path = folder / "checksums.sha256"
    validation_path = folder / "validation.json"

    gaps: list[dict] = []
    tech_errors: list[str] = []

    def add_gap(dimension: str, item: str, reason: str, evidence_paths: list[str], next_role: str, status: str = "hold") -> None:
        gaps.append(
            {
                "dimension": dimension,
                "item": item,
                "status": status,
                "reason": reason,
                "evidence_paths": evidence_paths,
                "next_role": next_role,
            }
        )

    for req in (manifest_path, checksums_path, validation_path):
        if not req.is_file():
            tech_errors.append(f"missing required file: {req.name}")
    if tech_errors:
        return {
            "dataset_id": folder.name,
            "version": None,
            "release_pin": None,
            "technical_errors": tech_errors,
            "dimensions": {"technical_validity": "fail"},
            "gaps": gaps,
            "evidence_ready": False,
            "approval_issued": False,
            "notice": "Read-only rehearsal/audit. Never issues publication approval.",
        }

    manifest = _read_json(manifest_path)
    validation = _read_json(validation_path)
    pin = _sha256(checksums_path)
    dataset_id = manifest.get("dataset_id", folder.name)
    version = manifest.get("version")

    if expected_pin is not None and pin != expected_pin:
        tech_errors.append(f"pin mismatch: expected {expected_pin}, observed {pin}")
    if manifest.get("dataset_id") != folder.name or validation.get("dataset_id") != folder.name:
        tech_errors.append("dataset_id mismatch between folder, manifest and validation")
    if manifest.get("version") != validation.get("version"):
        tech_errors.append("version mismatch between manifest and validation")

    # Verify checksums cover every file exactly once with matching SHA-256
    checksum_lines = checksums_path.read_text(encoding="utf-8").splitlines()
    expected_files: dict[str, str] = {}
    for line in checksum_lines:
        if "  " not in line:
            tech_errors.append(f"malformed checksum line: {line!r}")
            continue
        h, rel = line.split("  ", 1)
        if rel in expected_files:
            tech_errors.append(f"duplicate checksum entry: {rel}")
        expected_files[rel] = h
    actual_files = {
        f.relative_to(folder).as_posix(): _sha256(f)
        for f in folder.rglob("*")
        if f.is_file() and f != checksums_path
    }
    if expected_files != actual_files:
        for rel in sorted(set(expected_files) | set(actual_files)):
            if rel not in actual_files:
                tech_errors.append(f"missing payload file listed in checksums: {rel}")
            elif rel not in expected_files:
                tech_errors.append(f"undeclared file not in checksums: {rel}")
            elif expected_files[rel] != actual_files[rel]:
                tech_errors.append(f"checksum mismatch (altered bytes): {rel}")

    # Private path / scan leak check
    for leak in _scan_release_for_leaks(folder):
        tech_errors.append(leak)

    # Validation check outcomes
    nonpassing_checks = [c for c in validation.get("checks", []) if c.get("outcome") != "pass"]
    failed_checks = [c for c in nonpassing_checks if c.get("outcome") == "fail"]
    if failed_checks:
        for c in failed_checks:
            tech_errors.append(f"validation check failed: {c.get('check_id')}")
    for c in nonpassing_checks:
        if c.get("outcome") != "fail":
            add_gap(
                "technical_validity",
                f"validation_check:{c.get('check_id')}",
                f"check outcome is {c.get('outcome')!r} (expected 'pass')",
                [f"{folder.name}/validation.json", f"{folder.name}/{c.get('evidence_locator', '')}"],
                "collection_editor" if c.get("layer") == "curation" else "domain_reviewer",
            )

    # Rights records & capture integrity
    relevant_assets = [r for r in rights_records if r.get("release_pin") == pin]
    inv_errors = _verify_asset_inventory(dataset_id, relevant_assets, asset_map)
    tech_errors.extend(inv_errors)

    editions = set(manifest.get("edition_ids", []))
    for asset in relevant_assets:
        if asset.get("edition") not in editions:
            tech_errors.append(f"asset {asset.get('asset_id')} edition {asset.get('edition')!r} not in manifest edition_ids")
        cap_rec = asset.get("capture_record")
        if cap_rec:
            receipt_path = (private_root / cap_rec).resolve()
            if not receipt_path.is_relative_to(private_root) or not receipt_path.is_file():
                tech_errors.append(f"missing capture receipt for {asset.get('asset_id')}: {cap_rec}")
            else:
                cap = _read_json(receipt_path)
                want_sha = validation.get("input_digests", {}).get("capture")
                if not (cap.get("sha256") == asset.get("capture_sha256") == want_sha):
                    tech_errors.append(f"capture digest mismatch for {asset.get('asset_id')}")
                cap_files = list(receipt_path.parent.glob("capture.*"))
                if not cap_files or _sha256(cap_files[0]) != cap.get("sha256"):
                    tech_errors.append(f"capture payload bytes mismatch for {asset.get('asset_id')}")

    # 2. Source review
    needs_indep = (dataset_id == "ussr_population") if require_independence is None else require_independence
    if validation.get("review_state") != "approved":
        add_gap(
            "source_review",
            "validation_review_state",
            f"validation.json review_state is {validation.get('review_state')!r}, expected 'approved'",
            [f"{folder.name}/validation.json"],
            "domain_reviewer",
        )

    decisions = signatures.get(pin, {}) if isinstance(signatures, dict) else {}
    roles_to_check = list(BASE_ROLES) + (list(S01_EXTRA_ROLES) if needs_indep else [])

    # Verify S01 pilot chain whenever blind_transcription is present for ussr_population
    if dataset_id == "ussr_population" and run_s01_chain:
        bt = decisions.get("blind_transcription")
        bt_ok, _, _ = _validate_decision(bt, pin, private_root, as_of)
        if bt_ok:
            try:
                chain(private_root, folder, bt)
            except Exception as exc:
                tech_errors.append(f"S01 pilot chain verification failed: {exc}")

    role_results: dict[str, dict] = {}
    for role_name, next_role in roles_to_check:
        ok, detail, ev = _validate_decision(decisions.get(role_name), pin, private_root, as_of)
        role_results[role_name] = {"status": "pass" if ok else "hold", "detail": detail, "evidence": ev}
        if not ok:
            dim = "rights_by_asset_and_channel" if role_name == "rights" else "source_review"
            add_gap(
                dim,
                f"role:{role_name}",
                detail,
                [ev] if ev else ["svod-private/decisions.json"],
                next_role,
            )

    if needs_indep:
        bt = decisions.get("blind_transcription") or {}
        oe = decisions.get("original_entry") or {}
        bt_ok = role_results.get("blind_transcription", {}).get("status") == "pass"
        oe_ok = role_results.get("original_entry", {}).get("status") == "pass"
        if not (bt_ok and oe_ok):
            add_gap(
                "source_review",
                "transcription_independence",
                "both blind_transcription and original_entry must be verified with distinct reviewers",
                ["svod-private/decisions.json", "svod-private/REVIEW.md"],
                "independent_transcriber",
            )
        elif bt.get("reviewer", "").strip().lower() == oe.get("reviewer", "").strip().lower():
            add_gap(
                "source_review",
                "transcription_independence",
                f"reviewer reused across original_entry and blind_transcription ({bt.get('reviewer')})",
                ["svod-private/decisions.json"],
                "independent_transcriber",
            )

    # 3. Rights by asset and distribution channel
    if manifest.get("license_id") in (None, "", "local-only"):
        add_gap(
            "rights_by_asset_and_channel",
            "manifest_license_id",
            f"manifest license_id is {manifest.get('license_id')!r}",
            [f"{folder.name}/manifest.json", f"{folder.name}/LICENSE.txt"],
            "rights_reviewer",
        )

    asset_channel_matrix: list[dict] = []
    for a in relevant_assets:
        aid = a.get("asset_id", "unknown")
        ev_paths = ["svod-private/rights.json"]
        if a.get("capture_record"):
            ev_paths.append(f"svod-private/{a['capture_record']}")
        field_issues: list[str] = []
        if not (isinstance(a.get("reviewer"), str) and a["reviewer"].strip()):
            field_issues.append("missing reviewer")
        dec_d = _parse_iso_date(a.get("decision_date"))
        if dec_d is None or dec_d > as_of:
            field_issues.append(f"missing/invalid decision_date ({a.get('decision_date')!r})")
        if a.get("redistribution") != "yes":
            field_issues.append(f"redistribution={a.get('redistribution')!r}")
        for k in REQUIRED_RIGHTS_FIELDS:
            val = a.get(k)
            if k == "expiry":
                exp_ok, exp_msg = _check_expiry(val, as_of)
                if not exp_ok:
                    field_issues.append(exp_msg)
            elif val in AMBIGUOUS_VALUES:
                field_issues.append(f"{k}={val!r}")

        channels: dict[str, str] = {}
        for ch in ("public_archive", "cran"):
            val = a.get(ch)
            if val == "yes" and not field_issues:
                channels[ch] = "pass"
            else:
                channels[ch] = "hold"
                reasons = ([] if val == "yes" else [f"{ch}={val!r}"]) + field_issues
                if ch == "public_archive":
                    add_gap(
                        "rights_by_asset_and_channel",
                        f"asset:{aid}:{ch}",
                        "; ".join(reasons),
                        ev_paths,
                        "rights_reviewer",
                    )
                else:
                    add_gap(
                        "rights_by_asset_and_channel",
                        f"asset:{aid}:{ch}",
                        "; ".join(reasons),
                        ev_paths,
                        "rights_reviewer",
                        status="cran_hold",
                    )
        asset_channel_matrix.append(
            {
                "asset_id": aid,
                "asset": a.get("asset"),
                "edition": a.get("edition"),
                "channels": channels,
                "issues": field_issues,
            }
        )

    # 4. Identifiers
    id_res_ok, id_res_detail, id_res_ev = _validate_decision(
        decisions.get("identifier_reservation"), pin, private_root, as_of
    )
    if not id_res_ok:
        add_gap(
            "identifiers",
            "role:identifier_reservation",
            id_res_detail,
            [id_res_ev] if id_res_ev else ["svod-private/decisions.json"],
            "owner",
        )
    if not manifest.get("persistent_id"):
        add_gap(
            "identifiers",
            "persistent_id",
            "manifest persistent_id is null (unassigned)",
            [f"{folder.name}/manifest.json"],
            "owner",
        )
    if not manifest.get("landing_url"):
        add_gap(
            "identifiers",
            "landing_url",
            "manifest landing_url is null",
            [f"{folder.name}/manifest.json"],
            "owner",
        )
    if not manifest.get("publication_utc"):
        add_gap(
            "identifiers",
            "publication_utc",
            "manifest publication_utc is null",
            [f"{folder.name}/manifest.json"],
            "owner",
        )

    # 5. Accessibility (distinguish automated checks from human certification)
    acc_ok, acc_detail, acc_ev = _validate_decision(
        decisions.get("accessibility"), pin, private_root, as_of
    )
    auto_logs = [
        p
        for p in (
            "records/axe.txt",
            "records/reading.txt",
            "records/site-check.txt",
            "records/workspace-access.txt",
            "records/workspace-contrast.txt",
        )
        if (project_root / p).is_file()
    ]
    if not acc_ok:
        add_gap(
            "accessibility",
            "human_accessibility_review",
            f"automated checks recorded ({len(auto_logs)} logs), but human screen-reader/WCAG review not recorded ({acc_detail})",
            auto_logs + ([acc_ev] if acc_ev else ["svod-private/decisions.json"]),
            "accessibility_reviewer",
        )

    # 6. External authorization
    own_ok, own_detail, own_ev = _validate_decision(
        decisions.get("owner"), pin, private_root, as_of
    )
    if not own_ok:
        add_gap(
            "external_authorization",
            "role:owner",
            own_detail,
            [own_ev] if own_ev else ["svod-private/decisions.json"],
            "owner",
        )

    # Dimension summary (public_archive channel determines archive eligibility; cran tracked separately)
    def dim_state(dim: str) -> str:
        if dim == "technical_validity" and tech_errors:
            return "fail"
        blocking = [g for g in gaps if g["dimension"] == dim and g["status"] == "hold"]
        return "hold" if blocking else "pass"

    dimensions = {
        "technical_validity": dim_state("technical_validity"),
        "source_review": dim_state("source_review"),
        "rights_public_archive": dim_state("rights_by_asset_and_channel"),
        "rights_cran": (
            "hold"
            if any(
                g["dimension"] == "rights_by_asset_and_channel" and g["status"] in ("hold", "cran_hold")
                for g in gaps
            )
            else "pass"
        ),
        "identifiers": dim_state("identifiers"),
        "accessibility": dim_state("accessibility"),
        "external_authorization": dim_state("external_authorization"),
    }

    evidence_ready = (not tech_errors) and all(
        dimensions[k] == "pass"
        for k in (
            "technical_validity",
            "source_review",
            "rights_public_archive",
            "identifiers",
            "accessibility",
            "external_authorization",
        )
    )

    return {
        "dataset_id": dataset_id,
        "version": version,
        "release_pin": pin,
        "release_dir": str(folder),
        "technical_errors": tech_errors,
        "dimensions": dimensions,
        "roles": role_results,
        "assets": asset_channel_matrix,
        "gaps": gaps,
        "evidence_ready": evidence_ready,
        "approval_issued": False,
        "notice": "Read-only rehearsal/audit. Never issues publication approval.",
    }


def evaluate_package(project_root: Path) -> dict:
    """Evaluate R package readiness independently of dataset candidates."""
    project_root = project_root.resolve()
    desc_path = project_root / "pkg/svod/DESCRIPTION"
    lic_path = project_root / "pkg/svod/LICENSE"
    ex_manifest_path = project_root / "pkg/svod/inst/extdata/example/manifest.json"
    workflow_path = project_root / ".github/workflows/client.yml"

    gaps: list[dict] = []
    tech_errors: list[str] = []

    for req in (desc_path, lic_path, ex_manifest_path):
        if not req.is_file():
            tech_errors.append(f"missing package file: {req.relative_to(project_root).as_posix()}")

    if not tech_errors:
        desc_text = desc_path.read_text(encoding="utf-8")
        lic_lines = lic_path.read_text(encoding="utf-8").splitlines()
        identity_ok = (
            "License: MIT + file LICENSE" in desc_text.splitlines()
            and 'person("Markuss", "Saule", role = c("aut", "cre")' in desc_text
            and 'email = "markusstomas@gmail.com"' in desc_text
            and lic_lines == ["YEAR: 2026", "COPYRIGHT HOLDER: Markuss Saule"]
        )
        if not identity_ok:
            gaps.append(
                {
                    "dimension": "package_readiness",
                    "item": "maintainer_and_software_license",
                    "status": "hold",
                    "reason": "DESCRIPTION or LICENSE does not match recorded owner decision",
                    "evidence_paths": ["pkg/svod/DESCRIPTION", "pkg/svod/LICENSE"],
                    "next_role": "owner",
                }
            )
        ex_manifest = _read_json(ex_manifest_path)
        if ex_manifest.get("license_id") in (None, "", "local-only"):
            gaps.append(
                {
                    "dimension": "package_readiness",
                    "item": "bundled_example_license",
                    "status": "hold",
                    "reason": f"bundled example license_id is {ex_manifest.get('license_id')!r}; MIT applies to software only",
                    "evidence_paths": [
                        "pkg/svod/inst/extdata/example/manifest.json",
                        "pkg/svod/inst/extdata/example/LICENSE.txt",
                    ],
                    "next_role": "owner",
                }
            )
        # Cross-platform evidence check
        gaps.append(
            {
                "dimension": "package_readiness",
                "item": "cross_platform_checks",
                "status": "hold",
                "reason": "Windows R 4.6.1 and R 4.2.0 passed locally (1 NOTE for CITATION.bib); Linux, macOS and R-devel unexecuted",
                "evidence_paths": [
                    "records/check012.txt",
                    "records/minimum012.txt",
                    "records/matrix.txt",
                    ".github/workflows/client.yml" if workflow_path.is_file() else "",
                ],
                "next_role": "maintainer",
            }
        )

    return {
        "component": "pkg/svod",
        "technical_errors": tech_errors,
        "status": "fail" if tech_errors else ("hold" if gaps else "pass"),
        "gaps": gaps,
        "approval_issued": False,
    }


def verify_subset_isolation(
    staging_root: Path,
    cleared_reports: list[dict],
    held_reports: list[dict],
    held_private_tokens: list[str] | None = None,
) -> list[str]:
    """Verify a staged subset contains only cleared candidates and leaks zero held sources or derivatives."""
    errors: list[str] = []
    staging_root = staging_root.resolve()
    cleared_ids = {r["dataset_id"] for r in cleared_reports}
    held_ids = {r["dataset_id"] for r in held_reports}

    for r in cleared_reports:
        if not r.get("evidence_ready"):
            errors.append(f"non-cleared candidate in cleared set: {r['dataset_id']}")

    # Collect tokens belonging exclusively to held candidates
    forbidden_tokens: set[str] = set(held_private_tokens or [])
    for h in held_reports:
        if h.get("dataset_id") and h["dataset_id"] not in cleared_ids:
            forbidden_tokens.add(h["dataset_id"])
        if h.get("release_pin"):
            forbidden_tokens.add(h["release_pin"])
        for a in h.get("assets", []):
            if a.get("asset_id"):
                forbidden_tokens.add(a["asset_id"])
            if a.get("edition"):
                forbidden_tokens.add(a["edition"])

    # Check staged top-level directories match cleared_ids only
    if staging_root.exists():
        staged_dirs = {p.name for p in staging_root.iterdir() if p.is_dir()}
        unexpected = staged_dirs - cleared_ids
        if unexpected:
            errors.append(f"unexpected/held directories in staged subset: {sorted(unexpected)}")
        for held_id in held_ids & staged_dirs:
            errors.append(f"held candidate present in staged subset: {held_id}")

        for f in sorted(staging_root.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(staging_root).as_posix()
            if f.suffix.lower() in FORBIDDEN_EXPORT_SUFFIXES:
                errors.append(f"forbidden scan/image in staged subset: {rel}")
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"non-UTF8 file in staged subset: {rel}")
                continue
            for pat in PRIVATE_PATH_PATTERNS:
                if pat.search(text):
                    errors.append(f"private path leak ({pat.pattern}) in staged file {rel}")
            for tok in forbidden_tokens:
                if tok and tok in text:
                    errors.append(f"held candidate token {tok!r} leaked into staged file {rel}")
    else:
        errors.append(f"staging_root does not exist: {staging_root}")

    return errors


def format_report(reports: list[dict], package_report: dict) -> str:
    lines: list[str] = []
    lines.append("# Svod per-candidate release readiness report (read-only)")
    lines.append("")
    lines.append("NOTICE: Rehearsal/audit only. This report never issues approvals or stages/publishes files.")
    lines.append("")
    for r in reports:
        verdict = "FAIL" if r["technical_errors"] else ("EVIDENCE_PRESENT_UNAUTHORIZED" if r["evidence_ready"] else "HOLD")
        lines.append(f"## Candidate: {r['dataset_id']} {r['version']} [{verdict}]")
        lines.append(f"- release_pin: `{r['release_pin']}`")
        lines.append(f"- approval_issued: `{r['approval_issued']}`")
        lines.append("- dimensions:")
        for k, v in r["dimensions"].items():
            lines.append(f"  - {k}: {v}")
        if r["technical_errors"]:
            lines.append("- technical_errors:")
            for e in r["technical_errors"]:
                lines.append(f"  - {e}")
        if r["assets"]:
            lines.append("- assets_by_channel:")
            for a in r["assets"]:
                ch = ", ".join(f"{k}={v}" for k, v in a["channels"].items())
                lines.append(f"  - {a['asset_id']} ({a['asset']} / {a['edition']}): {ch}")
        if r["gaps"]:
            lines.append(f"- missing_items ({len(r['gaps'])}):")
            for g in r["gaps"]:
                ev = ", ".join(p for p in g["evidence_paths"] if p)
                lines.append(
                    f"  - [{g['dimension']}] {g['item']} ({g['status']}) -> next_role={g['next_role']} | {g['reason']} | evidence: {ev}"
                )
        lines.append("")

    lines.append(f"## Package readiness: {package_report['component']} [{package_report['status'].upper()}]")
    lines.append(f"- approval_issued: `{package_report['approval_issued']}`")
    for e in package_report["technical_errors"]:
        lines.append(f"- technical_error: {e}")
    for g in package_report["gaps"]:
        ev = ", ".join(p for p in g["evidence_paths"] if p)
        lines.append(
            f"- [{g['dimension']}] {g['item']} ({g['status']}) -> next_role={g['next_role']} | {g['reason']} | evidence: {ev}"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only per-candidate release readiness report.")
    parser.add_argument("--private", default="../svod-private", help="Path to private sibling directory")
    parser.add_argument("--candidate", action="append", help="Specific candidate dataset_id(s) to inspect")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    args = parser.parse_args(argv)

    project_root = Path(".").resolve()
    private_root = Path(args.private).resolve()
    rights_records = _read_json(private_root / "rights.json")["records"]
    decisions_path = private_root / "decisions.json"
    signatures = _read_json(decisions_path) if decisions_path.is_file() else {}

    targets = args.candidate or ["ussr_population", "wdi_life_expectancy"]
    reports = [
        evaluate_candidate(
            private_root / "verified_a" / name,
            rights_records,
            signatures,
            private_root,
            project_root,
        )
        for name in targets
    ]
    pkg_report = evaluate_package(project_root)

    if args.as_json:
        print(json.dumps({"candidates": reports, "package": pkg_report}, indent=2, ensure_ascii=False))
    else:
        print(format_report(reports, pkg_report))

    if any(r["technical_errors"] for r in reports) or pkg_report["technical_errors"]:
        return 1
    if any(not r["evidence_ready"] for r in reports) or pkg_report["status"] != "pass":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
