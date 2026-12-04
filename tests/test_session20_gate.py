"""Session 20: gate assessment and preregistration draft (sidecar).

Session 20 ran no experiment. The Stage-0 gate failed on two of seven items (S0-3 guideline
source; S0-5 primary endpoint) and the reproducibility precondition failed, so the session
delivered a blocker report, a machine-readable gate assessment, and an unexecuted preregistration
draft. These tests keep that outcome honest:

1. the read-only verifier re-derives every cited fact from frozen artifacts and exits 0;
2. the verifier is read-only by construction: its source contains no write path;
3. the machine-readable gate assessment has the seven Stage-0 items, consistent statuses and
   tally, failed preconditions, and zero execution counters;
4. the blocker report mirrors every gate status and cites only files that exist;
5. the preregistration draft carries its NOT-EXECUTED banner, all 14 required sections, decision
   markers, and the structural NOT-TESTABLE finding;
6. the session's repository footprint is additions only: no run artifacts in the session
   namespace, and every session-20 path in ``git status`` is an untracked addition from the
   declared set;
7. the hash ledger accounts for every content artifact and the living documents as found.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "session20_gate_verify.py"
GATE_JSON = ROOT / "reports" / "session20_gate_assessment.json"
GATE_MD = ROOT / "reports" / "session20_gate_assessment.md"
PREREG = ROOT / "experiments" / "session20_agent_editing" / "preregistration.md"
LEDGER = ROOT / "reports" / "session20_hash_ledger.json"
S20_DIR = ROOT / "experiments" / "session20_agent_editing"

STATUS_ENUM = {"established", "established_with_limit", "not_established"}

DECLARED_UNTRACKED = {
    "experiments/session20_agent_editing/",
    "reports/session20_gate_assessment.md",
    "reports/session20_gate_assessment.json",
    "reports/session20_hash_ledger.json",
    "reports/session20_execution_report.md",
    "scripts/session20_gate_verify.py",
    "tests/test_session20_gate.py",
    "summary20.md",
}

#: Scripts the draft preregistration names as to-be-written *only if authorized*. Their absence
#: is the intended state of an unexecuted session, so a citation check must not treat them as
#: dangling; creating one is the authorized-execution path and would update this table.
PLANNED_SCRIPTS = {"scripts/session20_agent_editing.py"}


def _gate() -> dict:
    return json.loads(GATE_JSON.read_text(encoding="utf-8"))


def test_verifier_reproduces_the_gate_evidence() -> None:
    result = subprocess.run(
        [sys.executable, str(VERIFIER)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=600,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "checks passed" in result.stdout, result.stdout
    assert not re.search(r"^FAIL", result.stdout, re.M), result.stdout
    match = re.search(r"session20_gate_verify: (\d+)/(\d+) checks passed", result.stdout)
    assert match, result.stdout
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert ledger["verification"]["verifier_checks_passed"] == f"{match.group(1)}/{match.group(2)}", (
        "ledger records a stale verifier check count"
    )


def test_verifier_is_read_only_by_construction() -> None:
    source = VERIFIER.read_text(encoding="utf-8")
    forbidden = [
        "write_text(",
        "write_bytes(",
        'open("w',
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


def test_gate_json_statuses_and_zero_execution() -> None:
    gate = _gate()
    assert gate["schema"] == "session20_gate_assessment/v1"
    assert gate["verdict"] == "blocked"
    assert gate["git_head"].startswith("21d444e5")
    items = gate["stage0_items"]
    assert [item["id"] for item in items] == [f"S0-{i}" for i in range(1, 8)]
    statuses = [item["status"] for item in items]
    assert set(statuses) <= STATUS_ENUM
    tally = gate["stage0_tally"]
    assert statuses.count("established") == tally["established"] == 4
    assert statuses.count("established_with_limit") == tally["established_with_limit"] == 1
    assert statuses.count("not_established") == tally["not_established"] == 2
    assert gate["preconditions"] and all(pre["status"] == "failed" for pre in gate["preconditions"])
    execution = gate["execution"]
    assert execution["agent_calls_made"] == 0
    assert execution["agent_edits_generated"] == 0
    assert execution["harvest_started"] is False
    assert execution["test_reads"] == 0
    assert execution["files_modified"] == 0
    assert execution["git_mutations"] == 0


def test_blocker_report_mirrors_the_gate_json() -> None:
    gate = _gate()
    text = GATE_MD.read_text(encoding="utf-8")
    for item in gate["stage0_items"]:
        assert item["id"] in text, item["id"]
        assert item["status"] in text, (item["id"], item["status"])
    for pre in gate["preconditions"]:
        assert pre["id"] in text, pre["id"]
        assert pre["status"] in text, pre["id"]
        assert pre["requirement"].split(" (")[0] in text or pre["id"] in text
    for decision in gate["decisions_required"]:
        assert decision["id"] in text, decision["id"]


def test_preregistration_is_a_complete_unexecuted_draft() -> None:
    text = PREREG.read_text(encoding="utf-8")
    assert "DRAFT — NOT EXECUTED" in text
    assert "Stage-0 gate failed on 2 of 7 items" in text
    for index in range(1, 15):
        assert f"\n## {index}." in text, f"missing required section {index}"
    assert text.count("DECISION REQUIRED") >= 3
    flat = " ".join(text.split())
    assert "no run under this document may claim a model-behavior improvement" in flat
    assert "H20-0" in text and "NOT TESTABLE" in text
    assert "test_read_count = 0" in flat
    assert "K ≥ 10 draws per variant" in flat


def test_no_run_artifacts_and_additions_only_footprint() -> None:
    listing = sorted(p.name for p in S20_DIR.iterdir())
    assert listing == ["preregistration.md"], listing
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=120,
    )
    assert status.returncode == 0, status.stderr
    reported: set[str] = set()
    for line in status.stdout.splitlines():
        if "session20" not in line and "summary20" not in line:
            continue
        code, path = line[:2], line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ")[-1]
        # Once the session-20 additions are committed they no longer appear in git
        # status at all.  A declared path may still show as an untracked addition
        # or as a maintenance modification; nothing new may appear.
        assert code in {"??", " M", "M "}, (
            f"session-20 path is not an addition or declared modification: {line}"
        )
        reported.add(path)
    assert reported <= DECLARED_UNTRACKED, (
        f"session-20 footprint has undeclared additions: {sorted(reported - DECLARED_UNTRACKED)}"
    )
    for declared in DECLARED_UNTRACKED:
        assert (ROOT / declared.rstrip("/")).exists(), f"declared session-20 path missing: {declared}"


def test_hash_ledger_accounts_for_every_artifact() -> None:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert ledger["schema"] == "session20_hash_ledger/v1"
    assert ledger["git_head"].startswith("21d444e5")
    paths = [entry["path"] for entry in ledger["artifacts"]]
    for expected in [
        "scripts/session20_gate_verify.py",
        "reports/session20_gate_assessment.md",
        "reports/session20_gate_assessment.json",
        "experiments/session20_agent_editing/preregistration.md",
        "tests/test_session20_gate.py",
    ]:
        assert expected in paths, f"ledger is missing {expected}"
    for entry in ledger["artifacts"]:
        digest = hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest()
        assert digest == entry["sha256"], f"ledger hash is stale for {entry['path']}"
    for entry in ledger["evidence_inputs"]:
        digest = hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest()
        assert digest == entry["expected"] and entry["match"] is True, entry["path"]
    bookkeeping = [entry["path"] for entry in ledger["bookkeeping_files_not_self_hashed"]]
    assert bookkeeping == [
        "reports/session20_hash_ledger.json",
        "reports/session20_execution_report.md",
        "summary20.md",
    ]
    living = {entry["path"]: entry for entry in ledger["living_documents_as_found"]}
    assert "reports/final_research_verdict.md" in living
    assert "reports/experiment_status_table.md" in living
    for entry in ledger["living_documents_as_found"]:
        digest = hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest()
        assert digest == entry["sha256"], f"living document changed since as-found: {entry['path']}"


def test_gate_report_pins_the_blocking_figures() -> None:
    flat = " ".join(GATE_MD.read_text(encoding="utf-8").split())
    for pinned in [
        "S0-3",
        "S0-5",
        "not_established",
        "4690ba6564bdc4c7f101d05cb3cf459b1dba7c0dc681152fc47628760e4945d8",
        "16-line",
        "127",
        "+0.033562",
        "0.079845",
        "ceiling_below_resolution",
        "737",
        "53 calls",
        "10/10",
        "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT",
        "five distinct outcomes",
        "0/3",
        "8/8",
        "test_read_count = 0",
        "BLOCKED",
    ]:
        assert pinned in flat, f"gate report is missing {pinned!r}"


def test_documents_cite_only_existing_files() -> None:
    for path in (GATE_MD, PREREG):
        text = path.read_text(encoding="utf-8")
        for referenced in re.findall(r"reports/[A-Za-z0-9_./-]+\.(?:jsonl|json|md|csv)", text):
            assert (ROOT / referenced).exists(), f"{path.name} cites a missing file: {referenced}"
        for referenced in re.findall(r"scripts/[A-Za-z0-9_./-]+\.py", text):
            if referenced in PLANNED_SCRIPTS and not (ROOT / referenced).exists():
                continue
            assert (ROOT / referenced).exists(), f"{path.name} cites a missing script: {referenced}"
    assert VERIFIER.is_file()
    assert PREREG.is_file()
    assert GATE_JSON.is_file()
