"""Documentation-reference integrity (recovery gate).

The three reports ``reproducibility.md``, ``proposal_compliance_audit.md`` and
``remediation_plan.md`` were deleted by commit ``1b260fd`` and recovered byte-exact from
``e5dc2e1``. ``IMPLEMENTATION_PLAN.md`` was deleted by commit ``3b6c87c`` and left deleted on
purpose. This module makes both facts enforceable instead of convention:

1. every ``reports/<name>.md`` reference in the tracked tree resolves to a file that exists;
2. every reference to the deleted ``IMPLEMENTATION_PLAN.md`` is either explicitly marked with
   the deleting commit, or declared here as a historical record that must not be rewritten;
3. the three recovered reports still hash to the values recorded in
   ``reports/artifact_recovery_log.md`` -- a recovered original must never drift from history.

See ``reports/artifact_recovery_log.md`` for the full provenance.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest

#: Commit that deleted ``IMPLEMENTATION_PLAN.md``. Any live reference must name it.
PLAN_DELETED_IN = "3b6c87c"

#: SHA-256 of each recovered report, recorded in ``reports/artifact_recovery_log.md``.
RECOVERED_HASHES = {
    "reports/reproducibility.md": "6b999587a519241144b49ef2a5be4521cb1c4b13bfb71d78b6b3cb9b9e0251b2",
    "reports/proposal_compliance_audit.md": "36e58a71b949051278124a6753596fa28d663fe1b20f3e65e222f217258d7eab",
    "reports/remediation_plan.md": "f0f32eb813fe519a86fa9a34addd4cf5fde08e43cdedbbed241f32b41ea2be0f",
}

#: Files whose references to ``IMPLEMENTATION_PLAN.md`` describe the past and are therefore
#: exempt from the deletion marker. Each row is justified in ``artifact_recovery_log.md`` Sec. 2.2.
HISTORICAL_RECORDS = {
    "configs/preregistration.md": "Sec. 13 A7 -- the amendment recording when the plan was written",
    "reports/proposal_compliance_audit.md": "finding F8.1 is about the plan's absence; Sec. 15 closes it",
    "reports/remediation_plan.md": "Phase 0.3 is the task that created the plan",
    "reports/reproducibility.md": "Sec. 11 disclaimer citing the plan's Sec. 3.6",
    "reports/artifact_recovery_log.md": "the provenance record itself",
    "reports/research_recovery_baseline.md": "prior-session snapshot of the pre-recovery state",
    "tests/test_doc_references.py": "this module",
}

#: Files scanned for documentation references. Restricted to prose and metadata; notebooks are
#: included because their markdown cells cite the reports too.
SCAN_SUFFIXES = (".md", ".py", ".lock", ".txt", ".ipynb")
SCAN_ROOTS = ("README.md", "src", "configs", "reports", "scripts", "tests", "environment.lock")

#: ``reports/<name>.md`` references, e.g. ``reports/reproducibility.md``.
REPORT_REF = re.compile(r"reports/[A-Za-z0-9_]+\.md")

#: A reference that must name the deleting commit, or live next to an explicit marker.
PLAN_REF = re.compile(r"IMPLEMENTATION_PLAN")


def _candidate_files(root: Path) -> list[Path]:
    """Every scannable file under the tracked documentation surface."""
    found: list[Path] = []
    for entry in SCAN_ROOTS:
        path = root / entry
        if path.is_file() and path.suffix in SCAN_SUFFIXES:
            found.append(path)
        elif path.is_dir():
            found.extend(
                p for p in path.rglob("*")
                if p.is_file() and p.suffix in SCAN_SUFFIXES and "__pycache__" not in p.parts
            )
    return sorted(set(found))


@pytest.fixture(scope="module")
def root(project_root: Path) -> Path:
    return project_root


def test_recovered_reports_match_recorded_hashes(root: Path) -> None:
    """A recovered original must stay byte-identical to the blob it came from."""
    drifted = []
    for rel, expected in RECOVERED_HASHES.items():
        path = root / rel
        assert path.is_file(), f"{rel} is missing; recover with `git show e5dc2e1:{rel} > {rel}`"
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            drifted.append(f"{rel}: {actual} != {expected}")
    assert not drifted, (
        "Recovered reports diverged from history. A recovered original is a historical "
        "record and must not be edited; the values recorded in reports/artifact_recovery_log.md "
        f"are authoritative.\n" + "\n".join(drifted)
    )


def test_report_references_resolve(root: Path) -> None:
    """Every ``reports/<name>.md`` cited anywhere must exist on disk."""
    dangling: list[str] = []
    for path in _candidate_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in sorted(set(REPORT_REF.findall(text))):
            if not (root / match).exists():
                dangling.append(f"{path.relative_to(root)} -> {match}")
    assert not dangling, (
        "Broken references to reports/*.md:\n  " + "\n  ".join(dangling)
        + "\nRecover with: git show e5dc2e1:<path> > <path>"
    )


def test_plan_references_are_marked_or_historical(root: Path) -> None:
    """A reference to the deleted plan must name the deleting commit, or be exempt."""
    unmarked: list[str] = []
    for path in _candidate_files(root):
        rel = str(path.relative_to(root))
        if not PLAN_REF.search(path.read_text(encoding="utf-8", errors="replace")):
            continue
        if rel in HISTORICAL_RECORDS:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if PLAN_DELETED_IN not in text:
            unmarked.append(rel)
    assert not unmarked, (
        f"References to the deleted IMPLEMENTATION_PLAN.md without the {PLAN_DELETED_IN} "
        "marker:\n  " + "\n  ".join(unmarked)
        + "\nEither mark the reference as deleted or add a justified row to "
        "HISTORICAL_RECORDS and to reports/artifact_recovery_log.md Sec. 2.2."
    )


def test_plan_is_absent(root: Path) -> None:
    """The plan is documented as deleted; this asserts the log agrees with the tree."""
    assert not (root / "IMPLEMENTATION_PLAN.md").exists(), (
        "IMPLEMENTATION_PLAN.md is present. It is documented as deleted in "
        "reports/artifact_recovery_log.md Sec. 2; restoring it requires updating that section "
        "and this test together."
    )
    log = root / "reports" / "artifact_recovery_log.md"
    assert log.is_file(), "reports/artifact_recovery_log.md is missing"
    assert PLAN_DELETED_IN in log.read_text(encoding="utf-8"), (
        "The recovery log must record the commit that deleted IMPLEMENTATION_PLAN.md."
    )