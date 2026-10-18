"""Session 18: final-verdict and experiment-status consolidation (sidecar documents).

Session 18 ran no experiment. It consolidates Sessions 1-17 into two new sidecar documents
without editing the living ``reports/final_research_verdict.md`` and
``reports/experiment_status_table.md`` (both are staged under the finalization workstream).
These tests keep the consolidation honest:

1. the verifier script re-derives every cited primary and secondary number from the frozen
   Session 17 artifacts -- ledger hashes, input digests, anchors, per-case accuracies, AUROCs,
   log-losses, the decision cell, the p-value floor, and the environment lock -- and exits 0;
2. the verifier is read-only by construction: its source contains no write path;
3. the consolidated verdict pins the exact primary numbers, the C1/C2 notation resolution,
   and the decision cell;
4. the status table accounts for every session label S1-S17 and marks rows whose session
   number is not self-declared in any artifact;
5. both sidecar documents cite machine-readable sources that exist.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "session18_consolidation_verify.py"
VERDICT_DOC = ROOT / "reports" / "session18_final_research_verdict_consolidation.md"
STATUS_DOC = ROOT / "reports" / "session18_experiment_status_consolidation.md"
EXECUTION_DOC = ROOT / "reports" / "session18_execution_report.md"
LEDGER = ROOT / "reports" / "session18_consolidation_hash_ledger.json"
S17_RESULTS = ROOT / "reports" / "session17_e3_results.json"


def test_verifier_reproduces_the_consolidated_evidence() -> None:
    result = subprocess.run(
        [sys.executable, str(VERIFIER)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=600,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "all passed" in result.stdout, result.stdout
    assert not re.search(r"^\[FAIL\]", result.stdout, re.M), result.stdout


def test_verifier_is_read_only_by_construction() -> None:
    source = VERIFIER.read_text(encoding="utf-8")
    forbidden = [
        "write_text(",
        "write_bytes(",
        "open(\"w",
        "open('w",
        "savez(",
        "to_csv(",
        "mkdir(",
        "unlink(",
        "rename(",
        "shutil",
    ]
    found = [pattern for pattern in forbidden if pattern in source]
    assert not found, f"verifier contains write operations: {found}"


def test_consolidated_verdict_pins_the_primary_result() -> None:
    text = VERDICT_DOC.read_text(encoding="utf-8")
    for pinned in [
        "0.779167",
        "0.675000",
        "+0.104167",
        "[+0.054167, +0.162500]",
        "supported",
        "C1 = DermLIP",
        "C2 = fresh ResNet-50",
        "1e-12",
    ]:
        assert pinned in text, f"consolidated verdict is missing {pinned!r}"


def test_consolidated_verdict_pins_the_secondary_results() -> None:
    text = VERDICT_DOC.read_text(encoding="utf-8")
    for pinned in [
        "0.905416",
        "0.697178",
        "-0.346430",
        "-0.345104",
        "+0.062447",
        "+0.008590",
        "+0.2816",
    ]:
        assert pinned in text, f"consolidated verdict is missing {pinned!r}"


def test_status_table_covers_every_session() -> None:
    text = STATUS_DOC.read_text(encoding="utf-8")
    missing = [f"S{n}" for n in range(1, 18) if not re.search(rf"\bS{n}\b", text)]
    assert not missing, f"status table is missing rows: {missing}"
    flagged = any(
        phrase in text for phrase in ("not self-declared", "no self-declared", "not self-labeled")
    )
    assert flagged, "status table must flag the session labels that no artifact self-declares"


def test_consolidation_sources_exist() -> None:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert ledger["schema"] == "session18_consolidation_hash_ledger/v1"
    for entry in ledger["artifacts"]:
        assert (ROOT / entry["path"]).is_file(), f"ledger names a missing artifact: {entry['path']}"
    assert EXECUTION_DOC.is_file()
    for referenced in re.findall(r"reports/[A-Za-z0-9_./-]+\.(?:json|csv)", VERDICT_DOC.read_text(encoding="utf-8")):
        assert (ROOT / referenced).exists(), f"verdict cites a missing file: {referenced}"
    for referenced in re.findall(r"reports/[A-Za-z0-9_./-]+\.(?:json|csv)", STATUS_DOC.read_text(encoding="utf-8")):
        assert (ROOT / referenced).exists(), f"status table cites a missing file: {referenced}"
    primary = json.loads(S17_RESULTS.read_text(encoding="utf-8"))["primary"]
    assert primary["decision"]["result"] == "supported"
    assert primary["bootstrap"]["ci_low"] > 0 and primary["observed_diff"] >= 0.05
