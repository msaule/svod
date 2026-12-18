"""Disposable tests for qa/workspace_plan.py: multi-input lineage, negative controls,
allowlist hygiene, and byte-identical fresh-tree workspace rebuilds.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import workspace_plan as wp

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


def _create_release(
    root: Path,
    relpath: str,
    dataset_id: str,
    obs_csv: str,
    lineage_csv: str,
    editions: list[str],
) -> tuple[Path, str]:
    folder = root / relpath
    (folder / "data").mkdir(parents=True)
    (folder / "metadata").mkdir(parents=True)
    (folder / "data/observations.csv").write_text(obs_csv, encoding="utf-8")
    (folder / "metadata/lineage.csv").write_text(lineage_csv, encoding="utf-8")
    src_lines = ["edition_id,locator,citation"] + [
        f"{ed},https://example.invalid/{ed},Fictional citation {ed}" for ed in editions
    ]
    (folder / "metadata/sources.csv").write_text("\n".join(src_lines) + "\n", encoding="utf-8")
    (folder / "manifest.json").write_text(
        json.dumps({"dataset_id": dataset_id, "version": "0.1.0", "edition_ids": editions}, indent=2) + "\n",
        encoding="utf-8",
    )
    (folder / "validation.json").write_text(
        json.dumps({"dataset_id": dataset_id, "version": "0.1.0", "review_state": "pending", "checks": []}, indent=2) + "\n",
        encoding="utf-8",
    )
    pin = _write_checksums(folder)
    return folder, pin


def _expect_fail(label: str, fn) -> None:
    try:
        fn()
    except (AssertionError, ValueError, FileExistsError) as exc:
        print(f"OK rejected {label}: {exc}")
    else:
        raise RuntimeError(f"Expected failure for {label}")


def run_tests() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        src = base / "sources"

        # 1. Single-input primary release
        f1, pin1 = _create_release(
            src,
            "raw/pop_base",
            "pop_base",
            "obs_id,value\nP1,100\nP2,50\nP3,\n",
            (
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "P1,cell,p1/r1/c1,ED1,p1,transcribe,source\n"
                "P2,cell,p1/r2/c1,ED1,p1,transcribe,source\n"
                "P3,cell,p1/r3/c1,ED1,p1,transcribe,source\n"
            ),
            ["ED1"],
        )

        # 2. Multi-input derived release (ratio combining numerator + denominator inputs)
        f2, pin2 = _create_release(
            src,
            "derived/pop_share",
            "pop_share",
            "obs_id,value\nS1,0.5\n",
            (
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,P2,ED1,pop_base#P2,ratio_v1,numerator\n"
                "S1,observation,P1,ED1,pop_base#P1,ratio_v1,denominator\n"
            ),
            ["ED1"],
        )

        # Verify multi-input validator accepts genuine 2-input derived observation
        st2 = wp.validate_release_lineage(f2, lineage_mode="multi_input")
        assert st2["observations"] == 1 and st2["lineage_rows"] == 2 and st2["multi_input_observations"] == 1
        # Verify single_input mode rejects a 2-input observation
        _expect_fail(
            "multi-input under single_input mode",
            lambda: wp.validate_release_lineage(f2, lineage_mode="single_input"),
        )

        # 3. Double fresh-tree build from a reviewed plan -> byte-identical archives!
        plan = {
            "plan_version": "2026.12.18-test",
            "previous_plan_version": "2026.12.15-143",
            "migration_note": "Added derived ratio table using multi-input composite lineage.",
            "datasets": [
                {
                    "library": "core",
                    "dataset_id": "pop_base",
                    "version": "0.1.0",
                    "source_relpath": "raw/pop_base",
                    "expected_pin": pin1,
                    "expected_reported": 2,
                    "expected_missing": 1,
                    "lineage_mode": "single_input",
                },
                {
                    "library": "derived",
                    "dataset_id": "pop_share",
                    "version": "0.1.0",
                    "source_relpath": "derived/pop_share",
                    "expected_pin": pin2,
                    "expected_reported": 1,
                    "expected_missing": 0,
                    "lineage_mode": "multi_input",
                },
            ],
        }
        out_a = base / "build_a"
        out_b = base / "build_b"
        res_a = wp.build_workspace_from_plan(plan, src, out_a)
        res_b = wp.build_workspace_from_plan(plan, src, out_b)
        assert res_a["archive_sha256"] == res_b["archive_sha256"]
        assert res_a["total_reported"] == 3 and res_a["total_missing"] == 1 and res_a["total_lineage_rows"] == 5
        print("OK byte-identical double build:", res_a["archive_sha256"][:16])

        # Refuses overwriting existing output dir
        _expect_fail("overwrite existing output tree", lambda: wp.build_workspace_from_plan(plan, src, out_a))

        # 4. Negative lineage controls (all with valid recomputed checksums)
        neg_cases = [
            (
                "orphaned obs_id",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,P2,ED1,loc,op,numerator\n"
                "ORPHAN,observation,P1,ED1,loc,op,denominator\n",
            ),
            (
                "duplicate composite key",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,P2,ED1,loc,op,numerator\n"
                "S1,observation,P2,ED1,loc,op,numerator\n",
            ),
            (
                "unsupported input_kind",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,magic_guess,P2,ED1,loc,op,numerator\n",
            ),
            (
                "unsupported role",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,P2,ED1,loc,op,invented_role\n",
            ),
            (
                "unknown edition_id",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,P2,ED_UNKNOWN,loc,op,numerator\n",
            ),
            (
                "self-cycle",
                "obs_id,value\nS1,0.5\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "S1,observation,S1,ED1,loc,op,numerator\n",
            ),
            (
                "two-node cycle",
                "obs_id,value\nA,1\nB,2\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "A,observation,B,ED1,loc,op,component\n"
                "B,observation,A,ED1,loc,op,component\n",
            ),
            (
                "missing obs link",
                "obs_id,value\nA,1\nB,2\n",
                "obs_id,input_kind,input_id,edition_id,source_locator,operation_id,role\n"
                "A,cell,c1,ED1,loc,op,source\n",
            ),
        ]
        for idx, (label, ocsv, lcsv) in enumerate(neg_cases):
            nf, _ = _create_release(src, f"neg/n{idx}", f"neg_{idx}", ocsv, lcsv, ["ED1"])
            _expect_fail(label, lambda nf=nf: wp.validate_release_lineage(nf, lineage_mode="multi_input"))

        # 5. Negative plan controls: wrong pin, wrong count, disallowed file (.pdf), private path leak
        bad_pin_plan = copy.deepcopy(plan)
        bad_pin_plan["datasets"][0]["expected_pin"] = "0" * 64
        _expect_fail("wrong plan pin", lambda: wp.build_workspace_from_plan(bad_pin_plan, src, base / "bad_pin"))

        bad_cnt_plan = copy.deepcopy(plan)
        bad_cnt_plan["datasets"][0]["expected_reported"] = 99
        _expect_fail("wrong plan count", lambda: wp.build_workspace_from_plan(bad_cnt_plan, src, base / "bad_cnt"))

        # Inject a scan PDF into a release -> allowlist rejects it
        f_pdf = src / "bad_pdf/pop_pdf"
        shutil.copytree(f1, f_pdf)
        (f_pdf / "scan.pdf").write_bytes(b"%PDF-1.4 fake scan")
        pdf_pin = _write_checksums(f_pdf)
        pdf_plan = copy.deepcopy(plan)
        pdf_plan["datasets"] = [
            {
                "library": "core",
                "dataset_id": "pop_base",
                "version": "0.1.0",
                "source_relpath": "bad_pdf/pop_pdf",
                "expected_pin": pdf_pin,
                "expected_reported": 2,
                "expected_missing": 1,
                "lineage_mode": "single_input",
            }
        ]
        _expect_fail("disallowed .pdf scan in export", lambda: wp.build_workspace_from_plan(pdf_plan, src, base / "bad_pdf_out"))

        # Inject a private path string into README.md -> leak detector rejects it
        f_leak = src / "bad_leak/pop_leak"
        shutil.copytree(f1, f_leak)
        (f_leak / "README.md").write_text("Captured in C:\\Users\\alice\\svod-private\\raw.pdf\n", encoding="utf-8")
        leak_pin = _write_checksums(f_leak)
        leak_plan = copy.deepcopy(pdf_plan)
        leak_plan["datasets"][0]["source_relpath"] = "bad_leak/pop_leak"
        leak_plan["datasets"][0]["expected_pin"] = leak_pin
        _expect_fail("leaked private path in export", lambda: wp.build_workspace_from_plan(leak_plan, src, base / "bad_leak_out"))

    # 6. Smoke-check real ussr_population and wdi_life_expectancy with validate_release_lineage
    real_private = Path("../svod-private").resolve()
    s1 = wp.validate_release_lineage(real_private / "verified_a/ussr_population", lineage_mode="single_input")
    s2 = wp.validate_release_lineage(real_private / "verified_a/wdi_life_expectancy", lineage_mode="single_input")
    assert s1["observations"] == 48 and s1["reported"] == 48
    assert s2["observations"] == 240 and s2["reported"] == 240
    print("OK real pilot releases verified via generalized lineage validator")
    print("ALL workspace_plan tests passed.")


if __name__ == "__main__":
    run_tests()
