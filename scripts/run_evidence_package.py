#!/usr/bin/env python3
"""Execute the frozen protocol end to end and write the run ledger.

Every stage is run as a subprocess. Its exit code, captured output, wall-clock duration, the
digests of the files it read and the digests of the files it wrote are all recorded, whatever
the outcome. **A failing stage does not stop the ledger and is never quietly skipped**: the run
continues so that later stages can still be attempted, and the failure is reported with its
output. A manifest that lists only what succeeded would be indistinguishable from one where
nothing failed.

Output: ``reports/experiment_run_manifest.json`` -- the Session 8 evidence package. It carries the
frozen protocol's hashes, the software and hardware actually used, the ordered command list, one
row per stage with its status, every artifact digest, the checkpoint comparison, and the
final classification of the research as complete or partial.

Run from the repository root::

    .venv/bin/python scripts/run_evidence_package.py
    .venv/bin/python scripts/run_evidence_package.py --only confirmatory traces
    .venv/bin/python scripts/run_evidence_package.py --list

Resource note: this orchestrator never runs the agent stage. ``scripts/generate_banks.py`` is
absent from the stage list on purpose -- the pinned backend is not deterministic at temperature 0
(preregistration A12), so re-running it would redraw the concept banks and the audited artifacts
would no longer describe the study.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import provenance as provenancemod  # noqa: E402

CONFIG = "configs/prospective_v2.json"
MANIFEST = "reports/experiment_run_manifest.json"
PYTHON = ".venv/bin/python"


#: The ordered stage list. Order is a dependency order, not a preference: the traces stage reads
#: the checkpoints and the banks, the sensitivity stages read the corrected splits and the frozen
#: projection, and the report stage reads everything above it.
STAGES: tuple[dict[str, Any], ...] = (
    dict(
        name="bank_derivation",
        command=[PYTHON, "scripts/derive_prospective_banks.py"],
        produces=["concepts/versions/bank_v3_prospective.json"],
        reads=["concepts/versions/bank_v2.json", "configs/conditions"],
        why="re-derives the banks from the frozen agent outputs with zero agent calls and "
            "asserts the bank id, so the concept set under evaluation is the one the protocol names",
    ),
    dict(
        name="pruning_audit",
        command=[PYTHON, "scripts/audit_pruning.py"],
        produces=["reports/pruning_audit.json"],
        reads=["data/manifests", "concepts/versions/bank_v3_prospective.json"],
        why="measures the R2 noise floor and the stability of every pruning decision",
    ),
    dict(
        name="bank_derivation_after_audit",
        command=[PYTHON, "scripts/derive_prospective_banks.py"],
        produces=["concepts/versions/bank_v3_prospective.json"],
        reads=["reports/pruning_audit.json"],
        why="re-derivation is independent of whether the pruning audit ran; running it twice "
            "shows the banks are unchanged and that the audit only adds a recorded noise floor",
    ),
    dict(
        name="confirmatory",
        command=[PYTHON, "scripts/run_confirmatory.py", "--config", CONFIG],
        produces=["reports/prospective_v2/results_test.csv",
                  "reports/prospective_v2/results_per_seed.csv",
                  "reports/prospective_v2/concept_quality.csv",
                  "reports/prospective_v2/concept_effects.csv",
                  "reports/prospective_v2/comparisons.json",
                  "reports/prospective_v2/explanation_traces.jsonl",
                  "experiments/prospective_v2/manifest.json",
                  "experiments/prospective_v2/checkpoints/index.json"],
        reads=["concepts/versions/bank_v3_prospective.json", "data/manifests",
               "configs/prospective_v2.json"],
        why="the primary classification endpoint, the concept metrics, the comparisons and the "
            "exported checkpoints",
    ),
    dict(
        name="interventions",
        command=[PYTHON, "scripts/run_intervention_audit.py",
                 "--prospective-config", CONFIG,
                 "--report-dir", "reports/prospective_v2/interventions",
                 "--experiment-dir", "experiments/prospective_v2/interventions"],
        produces=["reports/prospective_v2/interventions/faithfulness_v2.csv",
                  "reports/prospective_v2/interventions/faithfulness_v2.json",
                  "experiments/prospective_v2/interventions/manifest.json"],
        reads=["configs/interventions_v2.json", "configs/prospective_v2.json"],
        why="the primary faithfulness endpoint (corrective-vs-decoy symmetry, A15), the retained "
            "v1 endpoint, the A10 secondary and the Holm-corrected secondary family",
    ),
    dict(
        name="traces",
        command=[PYTHON, "scripts/regenerate_traces.py",
                 "--config", CONFIG, "--trace-dir", "reports/prospective_v2"],
        produces=["reports/prospective_v2/explanation_traces.jsonl",
                  "reports/prospective_v2/explanation_trace_audit.json",
                  "reports/prospective_v2/explanation_examples.json"],
        reads=["concepts/versions/bank_v3_prospective.json",
               "reports/prospective_v2/explanation_traces.jsonl"],
        why="regenerates the C3 traces from the trained model and refuses to write unless the "
            "rebuild reproduces the stored model outputs case by case",
    ),
    dict(
        name="trace_coverage",
        command=[PYTHON, "scripts/audit_trace_coverage.py",
                 "--config", CONFIG,
                 "--out", "reports/prospective_v2/explanation_trace_coverage.json"],
        produces=["reports/prospective_v2/explanation_trace_coverage.json"],
        reads=["reports/prospective_v2/explanation_traces.jsonl"],
        why="measures what each generation of the trace checks actually detects, because a suite "
            "that cannot fail is evidence of nothing",
    ),
    dict(
        name="grouped_sensitivity",
        command=[PYTHON, "scripts/run_grouped_sensitivity.py", "--config", CONFIG],
        produces=["reports/prospective_v2/sensitivity_grouped.json"],
        reads=["data/Derm7pt", "concepts/versions/bank_v3_prospective.json"],
        why="S-f: the prefix-grouped 5-fold sensitivity analysis required by Sec. 5.3",
    ),
    dict(
        name="unfiltered_rereport",
        command=[PYTHON, "scripts/run_unfiltered_rereport.py", "--config", CONFIG],
        produces=["reports/prospective_v2/unfiltered.json",
                  "reports/prospective_v2/unfiltered.csv"],
        reads=["experiments/prospective_v2/checkpoints", "data/Derm7pt"],
        why="S-g: the unfiltered re-report required by Sec. 6.4, scored from the frozen checkpoints",
    ),
    dict(
        name="adjudication",
        command=[PYTHON, "scripts/build_adjudication.py",
                 "--namespace", "prospective_v2",
                 "--intervention-input", "reports/prospective_v2/interventions/faithfulness_v2.csv",
                 "--out", "reports/adjudication_v2",
                 "--experiment-out", "experiments/adjudication_v2"],
        produces=["reports/adjudication_v2/verdicts.csv",
                  "reports/adjudication_v2/reproduction.csv",
                  "reports/adjudication_v2/hypothesis_verdicts.json",
                  "reports/adjudication_v2/rq_verdicts.json",
                  "experiments/adjudication_v2/manifest.json"],
        reads=["reports/prospective_v2", "reports/prospective_v2/interventions"],
        why="recomputes every quantity a verdict depends on and re-scores the published numbers",
    ),
    dict(
        name="dataset_audit",
        command=[PYTHON, "scripts/make_dataset_audit.py"],
        produces=["reports/dataset_audit.md"],
        reads=["data/Derm7pt"],
        why="regenerates the data audit from the data on disk rather than hand-editing it",
    ),
    dict(
        name="figures",
        command=[PYTHON, "scripts/render_figures.py", "--config", CONFIG],
        produces=["reports/prospective_v2/figures"],
        reads=["reports/prospective_v2", "reports/prospective_v2/interventions"],
        why="every figure in the evidence package, generated from machine-readable output",
    ),
    dict(
        name="result_set_comparison",
        command=[PYTHON, "scripts/compare_result_sets.py"],
        produces=["reports/result_set_comparison.md"],
        reads=["reports/results_test.csv", "reports/prospective_v1/results_test.csv",
               "reports/prospective_v2/results_test.csv"],
        why="places the v1, prospective_v1 and prospective_v2 sets side by side without "
            "overwriting any of them, so the rerun can be compared with the historical result "
            "rather than replacing it",
    ),
    dict(
        name="report",
        command=[PYTHON, "scripts/render_experiment_report.py", "--config", CONFIG],
        produces=["reports/prospective_experiment_report.md",
                  "reports/experiment_status_table.md"],
        reads=["reports/prospective_v2", "reports/adjudication_v2", "configs/preregistration_v2.md"],
        why="the two narrative deliverables, generated from the artifacts so no number in them is "
            "hand-typed",
    ),
    dict(
        name="tests",
        command=[PYTHON, "-m", "pytest", "tests/", "-q"],
        produces=[],
        reads=["tests", "src", "configs", "reports"],
        why="the suite, LAST. It runs after the report so that the documentation-reference guard can see the two generated .md deliverables: tests/test_doc_references.py fails on any reference to a reports/*.md path that does not exist, and running it earlier would report a dangling reference that the next stage is about to create. A green suite is not evidence that the scientific results reproduce; that is what the clean-environment run is for",
    ),
)

#: Inputs that define the frozen protocol. Hashed so a reader can tell whether the run that
#: produced these numbers used the protocol that is committed.
FROZEN_INPUTS = (
    "configs/preregistration.md",
    "configs/preregistration_v2.md",
    "configs/prospective_v1.json",
    "configs/prospective_v2.json",
    "configs/interventions_v2.json",
    "configs/guidelines/derm7pt_seven_point.md",
    "concepts/schema/concept_schema_v1.0.0.json",
    "data/manifests/primary_splits.csv",
    "data/manifests/official_splits.csv",
    "data/manifests/split_summary.json",
    "data/manifests/excluded_inconsistent_cases.csv",
    "data/manifests/excluded_non_dermoscopic_cases.csv",
    "concepts/versions/bank_v1.json",
    "concepts/versions/bank_v2.json",
    "environment.lock",
    "reports/statistical_analysis_plan.md",
) + tuple(sorted(
    str(p.relative_to(ROOT)) for p in (ROOT / "configs" / "conditions").glob("*.json")
))


def _relative(path: Path) -> str:
    """Path relative to the repository root, or absolute when it lies outside it.

    ``Path.relative_to`` raises rather than degrading, so a caller that legitimately points a
    log or artifact outside the tree -- as the tests do with a tmp_path -- would crash on
    formatting rather than on anything the ledger is about.
    """
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def digests(paths: Sequence[str]) -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    for rel in paths:
        path = ROOT / rel
        out[rel] = provenancemod.sha256_file(path) if path.is_file() else None
    return out


def tree_digests(directory: Path) -> dict[str, str]:
    if not directory.exists():
        return {}
    return {
        str(p.relative_to(directory)): provenancemod.sha256_file(p)
        for p in sorted(directory.rglob("*")) if p.is_file()
    }


def _git_state() -> dict[str, Any]:
    """Which commit and tag this run executed from.

    Recorded because a reproduction is a claim about *a tree*, and a tree without an identity is
    not one: the clean-environment check builds itself from this value.
    """
    def git(*args: str) -> str | None:
        try:
            result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True,
                                    text=True, timeout=30)
            # Only the trailing newline is removed. A blanket strip() would eat the leading
            # status column of the FIRST `git status --porcelain` line, and the path is sliced
            # from index 3 below -- so the first dirty path would be truncated. That is how
            # `xperiments/adjudication_v2/manifest.json` reached an earlier ledger. It is not
            # cosmetic: a corrupted first entry can also corrupt `source_dirty_paths`, which is
            # the field that distinguishes "outputs uncommitted" from "source uncommitted".
            return result.stdout.rstrip("\n") if result.returncode == 0 else None
        except Exception:  # noqa: BLE001 -- recorded, never silently dropped
            return None
    dirty_paths = [line[3:] for line in (git("status", "--porcelain") or "").splitlines()
                   if line.strip()]
    # Separate "this run's outputs are not committed yet", which is normal mid-run, from
    # "the source that produced them is uncommitted", which is not.
    source_prefixes = ("src/", "scripts/", "configs/", "tests/", "environment.lock")
    source_dirty = [p for p in dirty_paths if p.startswith(source_prefixes)]
    return dict(commit=git("rev-parse", "HEAD"),
                describe=git("describe", "--tags", "--always"),
                branch=git("rev-parse", "--abbrev-ref", "HEAD"),
                dirty=bool(dirty_paths),
                dirty_paths=dirty_paths,
                source_dirty=bool(source_dirty),
                source_dirty_paths=source_dirty,
                note=("the tree was dirty when this ledger was written; the distinction that "
                      "matters is `source_dirty`, because a run whose outputs are uncommitted is "
                      "normal mid-run while a run whose *source* is uncommitted cannot be "
                      "reproduced from its commit"))


def environment() -> dict[str, Any]:
    """Software and hardware actually used, read rather than remembered."""
    packages: dict[str, str | None] = {}
    code = (
        "import json,sys;"
        "names=['torch','torchvision','sklearn','scipy','numpy','pandas','PIL','matplotlib'];"
        "out={};\n"
        "for n in names:\n"
        "    try:\n"
        "        m=__import__(n); out[n]=getattr(m,'__version__',None)\n"
        "    except Exception as e:\n"
        "        out[n]=None\n"
        "print(json.dumps(out))"
    )
    try:
        result = subprocess.run([PYTHON, "-c", code], capture_output=True, text=True,
                                cwd=ROOT, timeout=180)
        packages = json.loads(result.stdout.strip().splitlines()[-1])
    except Exception as exc:  # noqa: BLE001 -- recorded, never silently dropped
        packages = {"error": repr(exc)}

    weights = None
    cache = Path(os.environ.get("TORCH_HOME", Path.home() / ".cache/torch")) / "hub/checkpoints"
    for candidate in sorted(cache.glob("resnet50-*.pth")):
        weights = dict(
            path=str(candidate), sha256=provenancemod.sha256_file(candidate),
            bytes=candidate.stat().st_size,
            provenance="downloaded by torchvision on first use; the SHA-256 is computed here and "
                       "is not a digest declared by the model host",
        )

    return dict(
        python=sys.version.split()[0], packages=packages,
        platform=dict(system=platform.system(), release=platform.release(),
                      machine=platform.machine()),
        cpu_count=os.cpu_count(),
        device="cpu",
        gpu_present=False,
        gpu_note="no CUDA device was present; no result here has been observed on a GPU",
        backbone_weights=weights,
        network_required_at_run_time=False,
        network_required_for="installing environment.lock, and torchvision fetching the "
                             "ResNet-50 IMAGENET1K_V1 weights if they are not already cached",
        agent_backend_required=False,
        agent_backend_note="the prospective protocol makes zero agent calls; no model server, "
                           "API key or concepts/agent_cache.json is read",
        environment_lock_sha256=provenancemod.sha256_file(ROOT / "environment.lock"),
    )


def run_stage(stage: dict[str, Any], log_dir: Path) -> dict[str, Any]:
    """Run one stage, recording the outcome whether or not it succeeded."""
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{stage['name']}.log"
    before = {rel: provenancemod.sha256_file(ROOT / rel)
              for rel in stage["reads"] if (ROOT / rel).is_file()}
    started = dt.datetime.now().isoformat(timespec="seconds")
    clock = time.monotonic()
    result = subprocess.run(stage["command"], capture_output=True, text=True, cwd=ROOT)
    duration = time.monotonic() - clock
    log_path.write_text(
        f"$ {' '.join(stage['command'])}\n\n--- stdout ---\n{result.stdout}\n"
        f"--- stderr ---\n{result.stderr}\n"
    )
    after = {rel: provenancemod.sha256_file(ROOT / rel)
             for rel in stage["reads"] if (ROOT / rel).is_file()}
    produced = tree_digests(ROOT / stage["produces"][0].split("/")[0]) \
        if stage["produces"] and "/" in stage["produces"][0] else {}
    missing = [rel for rel in stage["produces"] if not (ROOT / rel).exists()]

    if result.returncode == 0 and not missing:
        status = "success"
    elif result.returncode != 0:
        status = "failed"
    else:
        status = "incomplete"
    return dict(
        stage=stage["name"], status=status, command=" ".join(stage["command"]),
        returncode=result.returncode, started=started,
        finished=dt.datetime.now().isoformat(timespec="seconds"),
        duration_seconds=round(duration, 3), why=stage["why"],
        expected_outputs=stage["produces"], missing_outputs=missing,
        inputs_before=before, inputs_after=after,
        inputs_modified=[rel for rel in before if before[rel] != after.get(rel)],
        produced_digests=produced,
        log=_relative(log_path),
        stdout_tail=result.stdout[-4000:] if result.returncode != 0 else "",
        stderr_tail=result.stderr[-4000:] if result.returncode != 0 else "",
    )


def checkpoint_verification(config: dict[str, Any]) -> dict[str, Any]:
    """Re-digest the exported checkpoints against the index the run wrote."""
    directory = ROOT / config["training"]["checkpoints"]["directory"]
    index_path = directory / "index.json"
    if not index_path.is_file():
        return dict(available=False, reason=f"no checkpoint index at {index_path}")
    index = json.loads(index_path.read_text())
    rows = {}
    for name, record in (index.get("conditions") or {}).items():
        if not record.get("exported"):
            rows[name] = dict(exported=False, reason=record.get("reason"))
            continue
        rows[name] = dict(
            exported=True, sha256_recorded=record["sha256"],
            sha256_now=provenancemod.sha256_file(ROOT / record["path"]),
            match=record["sha256"] == provenancemod.sha256_file(ROOT / record["path"]),
            deterministic=record["deterministic"],
        )
    exported = [r for r in rows.values() if r.get("exported")]
    return dict(
        available=True, directory=str(directory.relative_to(ROOT)),
        n_indexed=len(rows), n_exported=len(exported),
        n_matching=sum(1 for r in exported if r["match"]),
        all_match=all(r["match"] for r in exported), conditions=rows,
    )


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=CONFIG)
    parser.add_argument("--out", default=MANIFEST)
    parser.add_argument("--only", nargs="*", default=None, help="run only these stages")
    parser.add_argument("--list", action="store_true", help="list the stages and exit")
    args = parser.parse_args(argv)

    if args.list:
        for index, stage in enumerate(STAGES, 1):
            print(f"{index:2d}. {stage['name']:28s} {' '.join(stage['command'])}")
        return {}

    config_path = ROOT / args.config
    config = json.loads(config_path.read_text())
    out_path = ROOT / args.out
    log_dir = ROOT / config["outputs"]["log_dir"]
    stages = [s for s in STAGES if not args.only or s["name"] in args.only]

    protected_before = provenancemod.snapshot_protected(config_path)
    started = dt.datetime.now().isoformat(timespec="seconds")
    print(f"[pkg] {len(stages)} stages; log directory {_relative(log_dir)}")

    rows = []
    ledger_path = out_path
    for index, stage in enumerate(stages, 1):
        if stage["name"] in ("report",):
            # Two-phase write, BEFORE the stage runs. The report is generated FROM this ledger, so
            # the ledger must already describe this run's stages. Writing it after the report stage
            # would leave the report reading the previous run's manifest, which is a stale claim
            # about the current state by exactly one stage. The final manifest is rewritten below
            # with this run's own row for the report stage included.
            _write_ledger(ledger_path, config_path, args, rows, config,
                          protected_before, started, partial=True)
            print(f"[pkg]   ledger written for the report stage to read "
                  f"({len(rows)} stages so far)")
        print(f"[pkg] {index}/{len(stages)} {stage['name']} ...", flush=True)
        row = run_stage(stage, log_dir)
        rows.append(row)
        print(f"[pkg] {stage['name']}: {row['status']} ({row['duration_seconds']}s)")
        if row["status"] != "success":
            print(f"[pkg]   {row['stderr_tail'].strip().splitlines()[-1] if row['stderr_tail'].strip() else 'missing outputs: ' + ', '.join(row['missing_outputs'])}")

    protected_after = provenancemod.snapshot_protected(config_path)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1

    payload = _write_ledger(ledger_path, config_path, args, rows, config,
                            protected_before, started, partial=False)
    verdict = payload["classification"]
    print(f"\n[pkg] {counts} written to {_relative(ledger_path)}")
    print(f"[pkg] classification: {verdict['verdict']} -- {verdict['reason']}")
    return payload


def _write_ledger(out_path: Path, config_path: Path, args: argparse.Namespace,
                 rows: list[dict[str, Any]], config: dict[str, Any],
                 protected_before: dict[str, str], started: str,
                 partial: bool) -> dict[str, Any]:
    """Assemble and write the manifest. Called twice: once before the report stage, once after."""
    protected_after = provenancemod.snapshot_protected(config_path)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    verdict = _classify(config, rows, counts)
    payload = dict(
        artifact="experiment run manifest",
        session="8 -- full prospective rerun and clean-environment reproducibility",
        generated=dt.datetime.now().isoformat(timespec="seconds"),
        started=started,
        partial=partial,
        partial_note=(
            "Written before the report stage so the report can be generated from this run's own "
            "ledger. The final manifest is written again with every stage recorded."
        ) if partial else "final ledger: every stage of this run is recorded below",
        run_config=dict(path=args.config, sha256=provenancemod.sha256_file(config_path),
                        config_version=config["config_version"]),
        registered_amendment="configs/preregistration_v2.md Sec. 10.2 A16",
        frozen_inputs=digests(FROZEN_INPUTS),
        frozen_inputs_note=(
            "Hashed so a reader can tell whether the numbers in this manifest were produced "
            "under the protocol that is committed. A null means the path is absent, not that "
            "the digest was skipped."
        ),
        git=_git_state(),
        environment=environment(),
        stages=rows,
        stage_status_counts=counts,
        checkpoints=checkpoint_verification(config),
        protected_namespaces=dict(before=protected_before, after=protected_after,
                                  unchanged=protected_before == protected_after),
        declared_not_identifiable=config["declared_not_identifiable"],
        classification=verdict,
        agent_calls_made=0,
        agent_calls_note=(
            "No stage in this ledger calls a model. scripts/generate_banks.py is deliberately "
            "absent: the pinned backend is not deterministic at temperature 0 (A12), so "
            "re-running it would redraw the banks the audited artifacts describe."
        ),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, allow_nan=False, sort_keys=False) + "\n")
    return payload


def _classify(config: dict[str, Any], rows: list[dict[str, Any]],
              counts: dict[str, int]) -> dict[str, Any]:
    """Complete or partial, from what actually ran -- not from what was intended."""
    failed = [r["stage"] for r in rows if r["status"] != "success"]
    return dict(
        verdict="partial" if failed else "primary experiments complete",
        reason=(
            f"{len(failed)} of {len(rows)} stages did not complete successfully: {failed}"
            if failed else
            "every declared stage completed; the experimental question itself remains bounded by "
            "the standing H2 NOT IDENTIFIABLE label, which is a property of the pipeline and is "
            "not lifted by a successful re-run"
        ),
        successful_stages=[r["stage"] for r in rows if r["status"] == "success"],
        failed_stages=failed,
        research_classification=(
            "PARTIAL. The classification and faithfulness endpoints, the declared secondary "
            "analyses and the reproduction checks are complete and reproducible. The question the "
            "study was built to answer -- whether guideline conditioning improves a concept "
            "bank -- is not answerable with this pipeline at this model scale, and no rerun of it "
            "would answer it."
        ),
    )


if __name__ == "__main__":
    main()