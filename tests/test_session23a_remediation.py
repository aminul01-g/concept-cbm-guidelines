"""Session 23A remediation verifier tests.

Runs ``scripts/session23a_remediation_verify.py`` as a subprocess and asserts that every
read-only check passes. The verifier re-derives its claims from files in the tree (including
the frozen feature caches and checkpoints for the R2 paired concept-accuracy identity);
these tests make the session's remediation state machine-checkable.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "session23a_remediation_verify.py"

EXPECTED_CHECKS = {
    "entry_hashes_unchanged",
    "deliverables_present",
    "r1_finding_derived",
    "r1_frozen_defect_recorded",
    "r2_shared_concept_identity",
    "r3_coverage_identity",
    "r4_regeneration_preserves_correction",
    "r5_counts_recorded",
    "r6_sf_alignment",
    "r7a_se_fields_are_per_case_sd",
    "r7c_intervention_default",
    "r7c_orchestrator_explicit",
    "corrections_schema",
}


def _run_verifier() -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(VERIFIER)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def test_verifier_passes() -> None:
    code, payload = _run_verifier()
    failed = [f for f in payload["checks"] if not f["passed"]]
    assert code == 0, f"verifier exit {code}; failed checks: {failed}"
    assert payload["failed"] == 0


def test_expected_checks_present() -> None:
    _, payload = _run_verifier()
    names = {f["check"] for f in payload["checks"]}
    assert names == EXPECTED_CHECKS
