"""Session 19: methodology and contribution audit (sidecar).

Session 19 ran no experiment. It audited 28 claims (aim, O1-O7, RQ1-RQ5, H1-H5, P1-P5, and the
five post-hoc declared findings) against the frozen artifacts and produced a traceability matrix,
an audit report, and a read-only verifier. These tests keep the audit honest:

1. the verifier re-derives every cited number from frozen artifacts and exits 0 (86/86 checks);
2. the verifier is read-only by construction: its source contains no write path;
3. the traceability matrix has 28 unique claim rows with the required fields, enum values, and
   verdict/effect figures identical to ``reports/adjudication_v2/verdicts.csv``;
4. every evidence path named in the matrix exists on disk;
5. the audit report pins the primary figures and cites only existing ``reports/`` files.
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "session19_audit_verify.py"
MATRIX = ROOT / "reports" / "session19_traceability_matrix.json"
AUDIT_DOC = ROOT / "reports" / "session19_methodology_contribution_audit.md"
LEDGER = ROOT / "reports" / "session19_hash_ledger.json"
VERDICTS_CSV = ROOT / "reports" / "adjudication_v2" / "verdicts.csv"

REQUIRED_ROW_FIELDS = [
    "id",
    "source",
    "provenance",
    "claim",
    "preregistration",
    "implementation",
    "evidence",
    "result",
    "verdict",
    "verdict_source",
    "evidence_level",
    "paper_usability",
    "notes",
]

ADJUDICATED_IDS = [f"H{i}" for i in range(1, 6)] + [f"RQ{i}" for i in range(1, 6)]


def _matrix() -> dict:
    return json.loads(MATRIX.read_text(encoding="utf-8"))


def test_verifier_reproduces_the_audit_evidence() -> None:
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


def test_matrix_has_28_unique_rows_with_required_fields() -> None:
    matrix = _matrix()
    assert matrix["schema"] == "session19_traceability_matrix/v1"
    ids = [row["id"] for row in matrix["claims"]]
    assert len(ids) == len(set(ids)) == 28, f"expected 28 unique rows, found {len(ids)}"
    for row in matrix["claims"]:
        missing = [field for field in REQUIRED_ROW_FIELDS if field not in row]
        assert not missing, f"row {row.get('id')} missing fields: {missing}"


def test_matrix_enums_and_counts_are_consistent() -> None:
    matrix = _matrix()
    provenance = matrix["enumerations"]["provenance"]
    usability = matrix["enumerations"]["paper_usability"]
    verdict_enum = matrix["enumerations"]["verdict"]
    counts: dict[str, int] = {}
    prov_counts: dict[str, int] = {}
    for row in matrix["claims"]:
        assert row["provenance"] in provenance, row["id"]
        assert row["paper_usability"] in usability, row["id"]
        assert row["verdict"] in verdict_enum, row["id"]
        assert row["evidence_level"] in {"V1", "V2", "V3"}, row["id"]
        counts[row["paper_usability"]] = counts.get(row["paper_usability"], 0) + 1
        prov_counts[row["provenance"]] = prov_counts.get(row["provenance"], 0) + 1
    declared = matrix["claim_counts"]
    assert prov_counts["proposal_faithful"] == 23
    assert prov_counts["post_hoc_declared"] == 5
    for key, value in counts.items():
        assert declared[f"paper_{key}"] == value, (key, value, declared)


def test_matrix_matches_the_frozen_adjudication() -> None:
    matrix = _matrix()
    by_id = {row["id"]: row for row in matrix["claims"]}
    with VERDICTS_CSV.open(encoding="utf-8") as handle:
        verdict_rows = {row["name"]: row for row in csv.DictReader(handle)}
    for claim_id in ADJUDICATED_IDS:
        frozen = verdict_rows[claim_id]
        row = by_id[claim_id]
        assert row["verdict"] == frozen["verdict"], (claim_id, row["verdict"], frozen["verdict"])
        if frozen["effect"]:
            assert frozen["effect"] in row["result"], (claim_id, frozen["effect"])
        if frozen["n"]:
            assert f"n = {int(float(frozen['n']))}" in row["result"], (claim_id, frozen["n"])


def test_matrix_evidence_paths_exist() -> None:
    matrix = _matrix()
    for row in matrix["claims"]:
        for entry in row["evidence"]:
            assert (ROOT / entry).exists(), f"row {row['id']} names a missing artifact: {entry}"


def test_hash_ledger_accounts_for_every_artifact() -> None:
    import hashlib

    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert ledger["schema"] == "session19_hash_ledger/v1"
    assert ledger["git_head"].startswith("21d444e5")
    paths = [entry["path"] for entry in ledger["artifacts"]]
    for expected in [
        "scripts/session19_audit_verify.py",
        "reports/session19_traceability_matrix.json",
        "reports/session19_methodology_contribution_audit.md",
        "tests/test_session19_audit.py",
    ]:
        assert expected in paths, f"ledger is missing {expected}"
    for entry in ledger["artifacts"]:
        digest = hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest()
        assert digest == entry["sha256"], f"ledger hash is stale for {entry['path']}"
    bookkeeping = [entry["path"] for entry in ledger["bookkeeping_files_not_self_hashed"]]
    assert "reports/session19_hash_ledger.json" in bookkeeping
    living = {entry["path"]: entry for entry in ledger["living_documents_as_found"]}
    assert "reports/final_research_verdict.md" in living
    assert "reports/experiment_status_table.md" in living
    for entry in ledger["living_documents_as_found"]:
        digest = hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest()
        assert digest == entry["sha256"], f"living document changed since as-found: {entry['path']}"


def test_audit_pins_the_primary_numbers() -> None:
    text = AUDIT_DOC.read_text(encoding="utf-8")
    for pinned in [
        "86/86 checks passed",
        "0.779167",
        "0.675000",
        "+0.104167",
        "+0.054167, +0.162500",
        "0.905416",
        "0.697178",
        "+0.008590",
        "+0.2816",
        "+0.1622, +0.4042",
        "0.7464",
        "0.6750",
        "3/7 vs 7/7",
        "0.079845",
        "0.033562",
        "not_testable_under_the_original_protocol",
        "not_identifiable",
        "inconclusive_due_to_insufficient_precision",
        "not_confirmed",
        "C1 = DermLIP",
        "2ed8c1d5",
    ]:
        assert pinned in text, f"audit is missing {pinned!r}"


def test_audit_citations_exist() -> None:
    text = AUDIT_DOC.read_text(encoding="utf-8")
    for referenced in re.findall(r"reports/[A-Za-z0-9_./-]+\.(?:json|csv|md|jsonl)", text):
        assert (ROOT / referenced).exists(), f"audit cites a missing file: {referenced}"
    for referenced in re.findall(r"scripts/[A-Za-z0-9_./-]+\.py", text):
        assert (ROOT / referenced).exists(), f"audit cites a missing script: {referenced}"
    assert MATRIX.is_file()
    assert VERIFIER.is_file()
