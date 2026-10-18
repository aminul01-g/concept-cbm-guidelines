"""Session 22 audit verifier tests.

Runs ``scripts/session22_audit_verify.py`` as a subprocess and asserts that every read-only
check passes. The verifier re-derives its claims from files in the tree; these tests make the
session's audit state machine-checkable.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "session22_audit_verify.py"

EXPECTED_CHECKS = {
    "entry_hashes",
    "environment_lock_pins",
    "recorded_endpoints_H1_H4",
    "verdicts_H2_H3_H4",
    "e3_freeze_ordering",
    "checkpoint_identities",
    "redundancy_defect_condition",
    "sf_selfcontradiction",
    "s20_gate_blocked",
    "s21_counters",
    "provenance_git_heads",
    "agent_log_counts",
    "frozen_inputs_23",
    "prospective_run_agent_calls",
    "session22_additions_present",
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
