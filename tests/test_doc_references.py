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

Session 10 added two more, after an independent audit found live defects sitting in this module's
own blind spots (PD-50, PD-52, PD-54):

4. every reference to a report's **machine-readable** file (``.json``/``.jsonl``/``.csv``)
   resolves, or is declared in :data:`UNRESOLVED_BY_DESIGN` with a reason -- an absence that is
   itself a finding, such as the never-produced localization and manual-audit artifacts;
5. every verdict's ``analysis`` pointer resolves to a real file **and** a real heading, not just
   a real path.

Both new checks were mutation-tested: reintroducing a dead anchor or a dangling ``.json``
reference makes them fail.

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
#:
#: ``reports/reproducibility.md`` is absent on purpose. Session 8 was authorised to re-open it as
#: a live document so it could carry the final clean-environment record; sections 1-11 are
#: preserved byte-for-byte as Part A and are guarded separately by
#: :func:`test_reproducibility_part_a_is_unchanged`. The other two remain pinned: a recovered
#: original must never drift from history.
RECOVERED_HASHES = {
    "reports/proposal_compliance_audit.md": "36e58a71b949051278124a6753596fa28d663fe1b20f3e65e222f217258d7eab",
    "reports/remediation_plan.md": "f0f32eb813fe519a86fa9a34addd4cf5fde08e43cdedbbed241f32b41ea2be0f",
}

#: The byte range of ``reports/reproducibility.md`` that is still the recovered original. Part A
#: ends where Part B begins; the boundary is located by the Part B marker rather than by a line
#: number written here, so appending to Part B cannot silently invalidate this guard.
REPRODUCIBILITY_PART_A = "reports/reproducibility.md"
REPRODUCIBILITY_PART_A_SHA256 = "6b999587a519241144b49ef2a5be4521cb1c4b13bfb71d78b6b3cb9b9e0251b2"
REPRODUCIBILITY_PART_B_MARKER = "<!-- part-b: session-8 -->"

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

#: ``reports/<name>.md`` references, e.g. ``reports/reproducibility.md``. The optional nested
#: path segment matters: Session 6 emitted pointers of the form ``reports/adjudication/<name>.md``
#: while the documents lived one level up, and this guard could not see them because the filename
#: was required to follow ``reports/`` immediately. The pointers are fixed in
#: ``scripts/build_adjudication.py``; the regex below is what would have caught them.
#: (This comment spells the path without its literal form on purpose: the guard scans this file.)
REPORT_REF = re.compile(r"reports/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.md")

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


def test_reproducibility_part_a_is_unchanged(root: Path) -> None:
    """Part A of the re-opened reproducibility report is still the recovered original.

    ``reports/reproducibility.md`` left ``RECOVERED_HASHES`` in Session 8 so that it could carry
    the final clean-environment record. What must not happen is an edit *inside* the recovered
    text. Everything up to the Part B marker is hashed and must still equal the Session 1 blob.

    Trailing whitespace is stripped before hashing because the recovered blob ends without a
    newline and appending Part B necessarily inserts a separator. Without the strip, adding a
    blank line would fail this test while changing nothing a reader could see.
    """
    path = root / REPRODUCIBILITY_PART_A
    assert path.is_file(), f"{REPRODUCIBILITY_PART_A} is missing"
    raw = path.read_bytes()
    marker = REPRODUCIBILITY_PART_B_MARKER.encode()
    part_a = (raw if marker not in raw else raw[: raw.index(marker)]).rstrip()
    actual = hashlib.sha256(part_a).hexdigest()
    assert actual == REPRODUCIBILITY_PART_A_SHA256, (
        f"Part A of {REPRODUCIBILITY_PART_A} was edited: {actual} != {REPRODUCIBILITY_PART_A_SHA256}. "
        f"Recover the original with `git show e5dc2e1:{REPRODUCIBILITY_PART_A}` and re-append "
        "Part B. The authorisation recorded in reports/artifact_recovery_log.md Sec. 9 covers "
        "appending, not rewriting."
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


# --------------------------------------------------------------------------- machine-readable surface
#
# Session 10 added the two checks below. Both close blind spots that let live defects through
# while all 568 tests passed; see ``reports/deviation_and_limitation_register.md`` PD-50, PD-52
# and PD-54, and ``reports/final_independent_audit.md`` D4 and D14.
#
# 1. ``test_report_references_resolve`` matched only ``.md`` targets and tested only the path
#    portion. It could therefore not see a reference to a ``.json``/``.csv`` bundle, and could
#    never see a dead ``#fragment``. Five live documents named the superseded, dangling bundle
#    as their machine-readable source and every one of the ten verdict ``analysis`` anchors was
#    dead, while this module reported a clean tree.
# 2. ``.jsonl`` MUST precede ``.json`` in the alternation, or ``explanation_traces.jsonl``
#    truncates to ``explanation_traces.json`` and every JSONL reference looks broken.

#: Machine-readable report references. Ordered so that the longer extension wins.
MACHINE_REF = re.compile(r"reports/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:jsonl|json|csv)")

#: A ``reports/<name>.md#fragment`` pointer, as emitted by ``scripts/build_adjudication.py``.
ANCHOR_REF = re.compile(r"(reports/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.md)#([A-Za-z0-9_-]+)")

#: References that must not resolve, each with the reason it is correct that they do not.
#: A reference enters this table only when its absence is the intended state; anything else is a
#: defect and belongs in the register, not here.
UNRESOLVED_BY_DESIGN: dict[str, str] = {
    "reports/experiment_run_manifest_clean.json": (
        "reproducibility.md documents `--out reports/experiment_run_manifest_clean.json` as a "
        "command example. The file exists only if that flag is used; the committed ledger is "
        "reports/experiment_run_manifest.json."
    ),
    "reports/explanation_traces.json": (
        "artifact_recovery_log.md quotes an earlier scan's complaint verbatim as the historical "
        "record of a false positive. The real artifacts are the .jsonl files; this exact string "
        "must keep appearing as the quoted complaint."
    ),
    "reports/localization_results.json": (
        "render_experiment_report.py lists it in absent_paths: localization is UNINAVAILABLE and "
        "the renderer asserts the file does not exist. Its absence is the finding."
    ),
    "reports/manual_trace_audit.json": (
        "render_experiment_report.py lists it in absent_paths: human_review.status is "
        "not_performed for every condition. Its absence is the finding."
    ),
}

#: Packages whose declaration files export the pieces this module re-implements.
_ADJUDICATION_BUNDLE = "reports/adjudication_v2"


def _anchors_of(path: Path) -> set[str]:
    """Every anchor a GitHub-flavoured markdown renderer would accept in ``path``.

    Covers both explicit ``<a id="..."></a>`` targets and the slugs GitHub derives from
    headings. The explicit form is what the ``analysis=`` pointers in
    ``scripts/build_adjudication.py`` are written against.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    found = set(re.findall(r'<a\s+id="([^"]+)"\s*></a>', text))
    for match in re.finditer(r"^#{1,6}\s+(.*)$", text, re.MULTILINE):
        slug = re.sub(r"[^\w\s-]", "", match.group(1).strip().lower())
        found.add(re.sub(r"\s+", "-", slug).strip("-"))
    return found


def test_machine_readable_references_resolve(root: Path) -> None:
    """Every reference to a report's machine-readable file must exist, or be declared absent."""
    dangling: list[str] = []
    for path in _candidate_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in sorted(set(MACHINE_REF.findall(text))):
            if match in UNRESOLVED_BY_DESIGN or (root / match).exists():
                continue
            dangling.append(f"{path.relative_to(root)} -> {match}")
    assert not dangling, (
        "References to machine-readable report files that do not exist:\n  "
        + "\n  ".join(dangling)
        + "\nEither fix the reference, or — if the absence is the finding — add a justified row "
        "to UNRESOLVED_BY_DESIGN in tests/test_doc_references.py and record it in "
        "reports/deviation_and_limitation_register.md."
    )


def test_analysis_pointers_resolve(root: Path) -> None:
    """Every verdict's ``analysis`` pointer must name a file *and* a heading that exists.

    PD-31 repointed these pointers; PD-41 found the fix incomplete. Both defects survived
    because no test ever resolved one. A pointer that names a real file and a real heading is
    the only form in which "every verdict names an identifiable analysis" is checkable.
    """
    bundle = root / _ADJUDICATION_BUNDLE
    assert bundle.is_dir(), f"{_ADJUDICATION_BUNDLE} is missing"
    pointer_files = sorted(bundle.glob("*.json")) + sorted(bundle.glob("*.csv"))
    assert pointer_files, f"{_ADJUDICATION_BUNDLE} contains no verdict files to check"

    dangling: list[str] = []
    checked = 0
    for source in pointer_files:
        text = source.read_text(encoding="utf-8", errors="replace")
        for target, fragment in sorted(set(ANCHOR_REF.findall(text))):
            checked += 1
            target_path = root / target
            if not target_path.is_file():
                dangling.append(f"{source.relative_to(root)} -> {target} (FILE MISSING)")
            elif fragment not in _anchors_of(target_path):
                dangling.append(
                    f"{source.relative_to(root)} -> {target}#{fragment} (ANCHOR MISSING). "
                    f"Add an explicit '<a id=\"{fragment}\"></a>' above the heading, or correct "
                    f"the pointer in scripts/build_adjudication.py."
                )
    assert not dangling, (
        f"Verdict analysis pointers that do not resolve ({checked} checked):\n  "
        + "\n  ".join(dangling)
    )
    assert checked >= 10, (
        f"only {checked} analysis pointers found in {_ADJUDICATION_BUNDLE}; the bundle is "
        "supposed to carry ten (H1-H5, RQ1-RQ5). If that changed on purpose, update this "
        "assertion together with reports/deviation_and_limitation_register.md."
    )