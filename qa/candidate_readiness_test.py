"""Disposable negative and isolation tests for qa/candidate_readiness.py.

Never modifies real evidence or decisions on disk. Exercises invented records
and verifies that the real snapshot still reports its actual holds.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import tempfile
from datetime import date
from pathlib import Path

import candidate_readiness as cr

if not __debug__:
    raise RuntimeError("Assertions required")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _write_checksums(folder: Path) -> str:
    c = folder / "checksums.sha256"
    lines = [
        f"{_sha(f)}  {f.relative_to(folder).as_posix()}"
        for f in sorted(folder.rglob("*"))
        if f.is_file() and f != c
    ]
    c.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return _sha(c)


def _make_fictional_candidate(
    root: Path,
    dataset_id: str,
    edition: str,
    prefix: str,
    assets: list[str],
    *,
    cleared: bool,
    require_independence: bool = False,
) -> tuple[Path, str, list[dict], dict, str]:
    folder = root / "candidates" / dataset_id
    (folder / "data").mkdir(parents=True)
    (folder / "metadata").mkdir(parents=True)

    # Capture fixture
    cap_dir = root / "captures" / f"{prefix}-fixture"
    cap_dir.mkdir(parents=True)
    cap_file = cap_dir / "capture.csv"
    cap_file.write_text(f"id,val\n{dataset_id}_1,42\n", encoding="utf-8")
    cap_sha = _sha(cap_file)
    cap_rec_rel = f"captures/{prefix}-fixture/record.json"
    (root / cap_rec_rel).write_text(json.dumps({"sha256": cap_sha}), encoding="utf-8")

    # Release files
    (folder / "data/observations.csv").write_text(
        f"id,val\n{dataset_id}_1,42\n", encoding="utf-8"
    )
    (folder / "README.md").write_text(f"# {dataset_id}\nFictional dataset.\n", encoding="utf-8")
    (folder / "LICENSE.txt").write_text("CC-BY-4.0\n" if cleared else "Local only\n", encoding="utf-8")
    (folder / "metadata/sources.csv").write_text(
        f"edition_id,title\n{edition},Fictional source {edition}\n", encoding="utf-8"
    )

    manifest = {
        "dataset_id": dataset_id,
        "version": "0.1.0",
        "edition_ids": [edition],
        "license_id": "CC-BY-4.0" if cleared else "local-only",
        "persistent_id": "doi:10.0000/fictional.1" if cleared else None,
        "landing_url": "https://example.invalid/svod/fictional" if cleared else None,
        "publication_utc": "2026-12-18T00:00:00Z" if cleared else None,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    validation = {
        "dataset_id": dataset_id,
        "version": "0.1.0",
        "input_digests": {"capture": cap_sha},
        "checks": [
            {
                "check_id": "source_match",
                "layer": "curation",
                "expected": 1,
                "observed": 1,
                "outcome": "pass",
                "evidence_locator": "data/observations.csv",
            }
        ],
        "review_state": "approved" if cleared else "local_only",
    }
    (folder / "validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")

    pin = _write_checksums(folder)

    # Evidence file for decisions
    ev_dir = root / "evidence"
    ev_dir.mkdir(exist_ok=True)
    ev_rel = f"evidence/{dataset_id}_signoff.txt"
    ev_file = root / ev_rel
    ev_file.write_text(f"Fictional signoff for {dataset_id} {pin}\n", encoding="utf-8")
    ev_sha = _sha(ev_file)

    rights = []
    for i, label in enumerate(assets, 1):
        rights.append(
            {
                "asset_id": f"{prefix}-{i}",
                "asset": label,
                "edition": edition,
                "release_pin": pin,
                "capture_sha256": cap_sha,
                "capture_record": cap_rec_rel,
                "rights_holder": "Fictional Institute" if cleared else "unconfirmed",
                "expiry": "2030-12-31" if cleared else "unknown",
                "redistribution": "yes" if cleared else "unresolved",
                "modification": "yes" if cleared else "unresolved",
                "commercial": "yes" if cleared else "unresolved",
                "database_rights": "none" if cleared else "unresolved",
                "public_archive": "yes" if cleared else "hold",
                "cran": "yes" if cleared else "hold",
                "reviewer": "Fictional Rights Reviewer" if cleared else None,
                "decision_date": "2026-12-15" if cleared else None,
            }
        )

    role_names = [
        "scope_and_credits",
        "domain",
        "privacy",
        "rights",
        "reproduction",
        "identifier_reservation",
        "accessibility",
        "owner",
    ]
    if require_independence:
        role_names += ["blind_transcription", "original_entry", "reconciliation", "translation"]

    decisions: dict[str, dict] = {}
    if cleared:
        for role in role_names:
            reviewer = "Reviewer Beta" if role == "blind_transcription" else "Reviewer Alpha"
            decisions[role] = {
                "release_pin": pin,
                "decision": "approved",
                "reviewer": reviewer,
                "decision_date": "2026-12-15",
                "expires_on": "2027-12-31",
                "evidence": ev_rel,
                "evidence_sha256": ev_sha,
                "reason": f"Fictional test approval for {role}",
            }

    return folder, pin, rights, decisions, cap_sha


def run_tests() -> None:
    as_of = date(2026, 12, 18)

    # 1. Verify real snapshot still shows actual holds (read-only)
    project_root = Path(".").resolve()
    real_private = Path("../svod-private").resolve()
    real_rights = cr._read_json(real_private / "rights.json")["records"]
    real_sigs = cr._read_json(real_private / "decisions.json")
    for name in ("ussr_population", "wdi_life_expectancy"):
        rep = cr.evaluate_candidate(
            real_private / "verified_a" / name,
            real_rights,
            real_sigs,
            real_private,
            project_root,
            as_of=as_of,
        )
        assert not rep["technical_errors"], (name, rep["technical_errors"])
        assert rep["evidence_ready"] is False, name
        assert rep["approval_issued"] is False, name
        assert rep["dimensions"]["rights_public_archive"] == "hold", name
        assert rep["dimensions"]["identifiers"] == "hold", name
        assert rep["dimensions"]["external_authorization"] == "hold", name
        if name == "ussr_population":
            # Owner personal confirmation must remain recognized while independence stays held
            assert rep["roles"]["blind_transcription"]["status"] == "pass"
            assert any(g["item"] == "transcription_independence" for g in rep["gaps"])
    pkg_rep = cr.evaluate_package(project_root)
    assert pkg_rep["status"] == "hold"
    assert any(g["item"] == "bundled_example_license" for g in pkg_rep["gaps"])
    print("OK real snapshot holds preserved")

    # 2. Disposable fictional tests
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        expected_map = {
            "fic_cleared": ("F1", ["source table", "extracted csv"]),
            "fic_held": ("F2", ["restricted pdf", "extracted csv"]),
        }
        f_clr, pin_clr, r_clr, d_clr, _ = _make_fictional_candidate(
            root,
            "fic_cleared",
            "FIC-CLR-2026",
            "F1",
            ["source table", "extracted csv"],
            cleared=True,
            require_independence=True,
        )
        f_hld, pin_hld, r_hld, d_hld, cap_hld = _make_fictional_candidate(
            root,
            "fic_held",
            "FIC-HLD-2026",
            "F2",
            ["restricted pdf", "extracted csv"],
            cleared=False,
            require_independence=False,
        )
        all_rights = r_clr + r_hld
        all_sigs = {pin_clr: d_clr, pin_hld: d_hld}

        # 2a. Cleared fictional candidate beside a held one
        rep_clr = cr.evaluate_candidate(
            f_clr,
            all_rights,
            all_sigs,
            root,
            project_root,
            expected_pin=pin_clr,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        rep_hld = cr.evaluate_candidate(
            f_hld,
            all_rights,
            all_sigs,
            root,
            project_root,
            expected_pin=pin_hld,
            expected_assets=expected_map,
            require_independence=False,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert not rep_clr["technical_errors"], rep_clr["technical_errors"]
        assert rep_clr["evidence_ready"] is True, rep_clr["gaps"]
        assert rep_clr["approval_issued"] is False
        assert not rep_hld["technical_errors"], rep_hld["technical_errors"]
        assert rep_hld["evidence_ready"] is False
        assert rep_hld["dimensions"]["rights_public_archive"] == "hold"
        print("OK cleared fictional candidate beside held candidate (no approval issued)")

        # 2b. Subset isolation / non-leakage proof
        stage_ok = root / "stage_clean"
        shutil.copytree(f_clr, stage_ok / "fic_cleared")
        leaks = cr.verify_subset_isolation(stage_ok, [rep_clr], [rep_hld], [cap_hld])
        assert not leaks, leaks

        # Inject a derivative reference to held candidate into staged cleared subset -> must fail
        stage_bad = root / "stage_leaky"
        shutil.copytree(f_clr, stage_bad / "fic_cleared")
        (stage_bad / "fic_cleared/derivative_note.txt").write_text(
            f"Derived from FIC-HLD-2026 and {cap_hld}\n", encoding="utf-8"
        )
        leaks_bad = cr.verify_subset_isolation(stage_bad, [rep_clr], [rep_hld], [cap_hld])
        assert leaks_bad and any("FIC-HLD-2026" in e for e in leaks_bad), leaks_bad

        # Attempt to include held directory in staged subset -> must fail (A07 preservation)
        stage_a07 = root / "stage_a07"
        shutil.copytree(f_clr, stage_a07 / "fic_cleared")
        shutil.copytree(f_hld, stage_a07 / "fic_held")
        leaks_a07 = cr.verify_subset_isolation(stage_a07, [rep_clr], [rep_hld], [cap_hld])
        assert leaks_a07 and any("fic_held" in e for e in leaks_a07), leaks_a07
        print("OK cleared subset isolation & A07 non-leakage proved")

        # 2c. Remove an asset
        rep_rm = cr.evaluate_candidate(
            f_clr,
            r_clr[:-1],
            all_sigs,
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert any("asset inventory mismatch" in e for e in rep_rm["technical_errors"])
        assert rep_rm["evidence_ready"] is False
        print("OK rejected removed asset")

        # 2d. Replace an asset
        r_rep = copy.deepcopy(r_clr)
        r_rep[1]["asset"] = "different asset label"
        rep_swap = cr.evaluate_candidate(
            f_clr,
            r_rep,
            all_sigs,
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert any("replaced=" in e for e in rep_swap["technical_errors"])
        assert rep_swap["evidence_ready"] is False
        print("OK rejected replaced asset")

        # 2e. Substitute a pin
        rep_pin = cr.evaluate_candidate(
            f_clr,
            r_clr,
            all_sigs,
            root,
            project_root,
            expected_pin="0" * 64,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert any("pin mismatch" in e for e in rep_pin["technical_errors"])
        assert rep_pin["evidence_ready"] is False
        print("OK rejected substituted pin")

        # 2f. Expired decision and expired asset rights
        d_exp = copy.deepcopy(d_clr)
        d_exp["domain"]["expires_on"] = "2026-01-01"
        r_exp = copy.deepcopy(r_clr)
        r_exp[0]["expiry"] = "2026-06-01"
        rep_exp = cr.evaluate_candidate(
            f_clr,
            r_exp,
            {pin_clr: d_exp},
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert rep_exp["evidence_ready"] is False
        assert any("expired" in g["reason"] for g in rep_exp["gaps"] if g["item"] == "role:domain")
        assert any("expired" in g["reason"] for g in rep_exp["gaps"] if g["item"] == "asset:F1-1:public_archive")
        print("OK rejected expired decision and expired rights")

        # 2g. Ambiguous decision and ambiguous rights value
        d_amb = copy.deepcopy(d_clr)
        d_amb["privacy"]["decision"] = "conditional"
        r_amb = copy.deepcopy(r_clr)
        r_amb[0]["public_archive"] = "maybe"
        rep_amb = cr.evaluate_candidate(
            f_clr,
            r_amb,
            {pin_clr: d_amb},
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert rep_amb["evidence_ready"] is False
        assert any("ambiguous" in g["reason"] for g in rep_amb["gaps"] if g["item"] == "role:privacy")
        assert any("public_archive='maybe'" in g["reason"] for g in rep_amb["gaps"])
        print("OK rejected ambiguous decision and rights")

        # 2h. Omit a reviewer
        d_norev = copy.deepcopy(d_clr)
        d_norev["reproduction"]["reviewer"] = ""
        r_norev = copy.deepcopy(r_clr)
        r_norev[1]["reviewer"] = None
        rep_norev = cr.evaluate_candidate(
            f_clr,
            r_norev,
            {pin_clr: d_norev},
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert rep_norev["evidence_ready"] is False
        assert any("reviewer" in g["reason"] for g in rep_norev["gaps"] if g["item"] == "role:reproduction")
        assert any("missing reviewer" in g["reason"] for g in rep_norev["gaps"] if g["item"] == "asset:F1-2:public_archive")
        print("OK rejected omitted reviewer")

        # 2i. Reuse a reviewer where independence is required
        d_same = copy.deepcopy(d_clr)
        d_same["blind_transcription"]["reviewer"] = d_same["original_entry"]["reviewer"]
        rep_same = cr.evaluate_candidate(
            f_clr,
            r_clr,
            {pin_clr: d_same},
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert rep_same["evidence_ready"] is False
        assert any(
            g["item"] == "transcription_independence" and "reused" in g["reason"]
            for g in rep_same["gaps"]
        )
        print("OK rejected reused reviewer where independence required")

        # 2j. Change one byte in payload
        f_mut = root / "mut_byte" / "fic_cleared"
        shutil.copytree(f_clr, f_mut)
        obs = f_mut / "data/observations.csv"
        raw = bytearray(obs.read_bytes())
        raw[-2] = ord("3")  # change 42 -> 43
        obs.write_bytes(bytes(raw))
        rep_byte = cr.evaluate_candidate(
            f_mut,
            r_clr,
            all_sigs,
            root,
            project_root,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert any("checksum mismatch" in e for e in rep_byte["technical_errors"])
        assert rep_byte["evidence_ready"] is False
        print("OK rejected 1-byte payload mutation")

        # 2k. Inject a private path (even with recomputed checksums)
        f_leak = root / "mut_leak" / "fic_cleared"
        shutil.copytree(f_clr, f_leak)
        (f_leak / "README.md").write_text(
            "Source file from ../svod-private/captures/secret.pdf\n", encoding="utf-8"
        )
        new_pin = _write_checksums(f_leak)
        r_leak = copy.deepcopy(r_clr)
        for x in r_leak:
            x["release_pin"] = new_pin
        d_leak = copy.deepcopy(d_clr)
        for v in d_leak.values():
            v["release_pin"] = new_pin
        rep_leak = cr.evaluate_candidate(
            f_leak,
            r_leak,
            {new_pin: d_leak},
            root,
            project_root,
            expected_pin=new_pin,
            expected_assets=expected_map,
            require_independence=True,
            as_of=as_of,
            run_s01_chain=False,
        )
        assert any("private path" in e for e in rep_leak["technical_errors"])
        assert rep_leak["evidence_ready"] is False
        print("OK rejected injected private path")

    print("ALL candidate_readiness tests passed.")


if __name__ == "__main__":
    run_tests()
