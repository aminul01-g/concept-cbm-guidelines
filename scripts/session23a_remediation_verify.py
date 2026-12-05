#!/usr/bin/env python3
"""Read-only verifier for the Session 23A audit-finding remediation.

Every check re-derives its claim from files already in the tree. The one heavy check
(``r2_shared_concept_identity``) reloads the frozen feature caches, refits the train-only
projection, and re-applies the pinned C1/C3 checkpoints so the paired concept-accuracy
estimand is recomputed end to end; nothing is written outside a temporary directory.

Exit code 0: every check passed. Exit code 1: at least one check failed (details on stdout).

Run from the repository root::

    .venv/bin/python scripts/session23a_remediation_verify.py
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FINDINGS: list[dict[str, object]] = []


def _record(name: str, passed: bool, detail: str) -> None:
    FINDINGS.append({"check": name, "passed": bool(passed), "detail": detail})


#: Registered in-place edits to living documents. A pin whose file changed is still a failure unless
#: the new digest is listed here with the digest it replaced and the record that authorises it. This
#: keeps the check's purpose (detect *silent* drift) while allowing deliberate, registered revisions.
AUTHORISED_REVISIONS = {
    "README.md": [
        {
            "from": "a97a2dcf66ecf606d72bea3eb585b9dcab22ee189da41864fccb30c1dd97d05a",
            "to": "81241f38afcd0e41990569764a2a44285f031f2a80f866e2fafa7c64ecf272ac",
            "reason": ("revision 2.0: headline table, short answer, repository map, quick-start "
                       "targets and citation updated to the powered re-evaluation"),
            "registered_in": "reports/session24_corrections.json",
        },
        {
            "from": "81241f38afcd0e41990569764a2a44285f031f2a80f866e2fafa7c64ecf272ac",
            "to": "eb532486c6bcfbca7ea2fde1b0de30b15dd638538e6a2a044b020d82d9cafc64",
            "reason": ("revision 2.1: encoding bound, corrected inconsistency figure, findings table, "
                       "correction count and session-27 report added; registered as S27-C6"),
            "registered_in": "reports/session24_corrections.json",
        },
        {
            "from": "eb532486c6bcfbca7ea2fde1b0de30b15dd638538e6a2a044b020d82d9cafc64",
            "to": "c7f36360362952ed3b9371cf1963585a0088cf18ff4bfe1e9137e89f114fa5dc",
            "reason": ("revision 2.2: architecture-control rows, external-cohort rows, correction "
                       "count and session-28/29 report directories added; registered as S29-C4"),
            "registered_in": "reports/session24_corrections.json",
        },
    ],
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(rel: str):
    return json.loads((ROOT / rel).read_text())


def _import_script(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ENTRY_HASHES = {
    "reports/final_research_verdict.md":
        "35049392653df54dedf1ebcb111f58da8da060d9a14ef2a61a8d94ded3d33c55",
    "reports/experiment_status_table.md":
        "fcea126f103ccb18e66db02a98a7bb548e123a57261e6cdb83b422978fcc3b78",
    "environment.lock":
        "1017473f771127cd99624a0a5a8283a69beb1634f0efce98ede17595aa315f21",
    "README.md":
        "a97a2dcf66ecf606d72bea3eb585b9dcab22ee189da41864fccb30c1dd97d05a",
    "reports/session20_gate_assessment.json":
        "90c940f02ec167bbe320b267dd6e0c82da07083fc2460d5e1be3093148c4f5a3",
    "reports/session21_faithfulness_results.json":
        "604848682b8b0cdedfd97acd5a15a0eecfa563626db5b80b019480cffa9b1b7c",
}

FROZEN_ARTIFACT_HASHES = {
    "reports/adjudication_v2/h2_analysis.json":
        "ca857d1fb9ebaf10a50e9901359cc1eff808c0402ad750aec7918ddb354c470c",
    "reports/prospective_v2/sensitivity_grouped.json":
        "206896665a9eedfa537d06199f0323cdc64c696b15e1826298e57fc495bb1cd4",
    "reports/prospective_v2/comparisons.json":
        "58bbdbb08084032afc3db648dcc3ff9c6f69f6e45e028995fa6d799a35842361",
}

DELIVERABLES = [
    "reports/session23a_issue_remediation.md",
    "reports/session23a_claim_corrections.json",
    "reports/session23a_execution_report.md",
    "reports/session23a_hash_ledger.json",
    "reports/session23a_sensitivity_grouped_aligned.json",
    "scripts/session23a_remediation_verify.py",
    "tests/test_session23a_remediation.py",
    "summary23a.md",
]


def _registered_successor(rel: str, current: str) -> dict | None:
    for record in AUTHORISED_REVISIONS.get(rel, []):
        if record["to"] == current:
            return record
    return None


def check_entry_hashes_unchanged() -> None:
    bad, revised = [], []
    for rel, want in ENTRY_HASHES.items():
        current = _sha256(ROOT / rel)
        if current == want:
            continue
        record = _registered_successor(rel, current)
        if record is None:
            bad.append(rel)
        else:
            revised.append({"file": rel, "from": record["from"], "to": current,
                            "registered_in": record["registered_in"]})
    _record(
        "entry_hashes_unchanged",
        not bad,
        "all 6 pinned entry-state files byte-identical (no in-place edits to living docs)"
        if not bad and not revised
        else (f"changed since session-23A entry state: {bad}" if bad
              else f"registered revisions applied: {revised}"),
    )


def check_deliverables_present() -> None:
    missing = [rel for rel in DELIVERABLES if not (ROOT / rel).exists()]
    _record(
        "deliverables_present",
        not missing,
        "all session-23A deliverables present" if not missing else f"missing: {missing}",
    )


def check_r1_finding_derived() -> None:
    builder = _import_script("session23a_build_adjudication", "scripts/build_adjudication.py")
    rows = [
        {"bank": "C2_unpruned", "criteria_covered": 2, "coverage": 0.2857, "mean_abs_redundancy": 0.0334},
        {"bank": "C3", "criteria_covered": 3, "coverage": 0.4286, "mean_abs_redundancy": 0.1338},
        {"bank": "C1", "criteria_covered": 7, "coverage": 1.0, "mean_abs_redundancy": 0.1095},
    ]
    text = builder.b3_finding(rows)
    actual_ok = (
        "above the full seven-concept bank's 0.1095" in text
        and "Both are below" not in text
        and "rises from 0.0334 to 0.1338" in text
    )
    below_rows = [dict(rows[0]), dict(rows[1], mean_abs_redundancy=0.0500), dict(rows[2])]
    below_text = builder.b3_finding(below_rows)
    below_ok = "Both are below the full seven-concept bank's 0.1095" in below_text
    _record(
        "r1_finding_derived",
        actual_ok and below_ok,
        "derived clause reads 'above the full seven-concept bank's 0.1095' for the recorded "
        "values and the below-case branch still renders 'Both are below'; fixed clause from "
        "the frozen artifact is not re-emitted"
        if actual_ok and below_ok
        else f"derived={actual_ok} below-branch={below_ok}",
    )


def check_r1_frozen_defect_recorded() -> None:
    rel = "reports/adjudication_v2/h2_analysis.json"
    payload = _load_json(rel)["B3_coverage_redundancy"]
    b3 = [e for e in payload["rows"] if e.get("bank") in ("C2_unpruned", "C3", "C1")]
    values = {e["bank"]: e["mean_abs_redundancy"] for e in b3}
    values_ok = values == {"C2_unpruned": 0.0334, "C3": 0.1338, "C1": 0.1095}
    defect_recorded = "Both are below the full seven-concept bank's 0.1095" in payload["finding"]
    hash_ok = _sha256(ROOT / rel) == FROZEN_ARTIFACT_HASHES[rel]
    _record(
        "r1_frozen_defect_recorded",
        values_ok and defect_recorded and hash_ok,
        "frozen v2 artifact hash unchanged; recorded values (0.0334/0.1338/0.1095) intact; "
        "false clause preserved verbatim as historical record"
        if values_ok and defect_recorded and hash_ok
        else f"values_ok={values_ok} defect_recorded={defect_recorded} hash_ok={hash_ok}",
    )


def check_r2_shared_concept_identity() -> None:
    import numpy as np

    sys.path.insert(0, str(ROOT / "src"))
    from concept_cbm import confirmatory as confirmmod
    from concept_cbm import experiments as expmod
    from concept_cbm import metrics as metricsmod
    from concept_cbm import models as modelsmod
    from concept_cbm.schema import concept_ids

    feature_dir = ROOT / "data" / "features"
    checkpoint_dir = ROOT / "experiments" / "prospective_v2" / "checkpoints"
    cache = {
        "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
        "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
    }

    def _load(split: str) -> tuple[np.ndarray, np.ndarray]:
        with np.load(feature_dir / cache[split]) as handle:
            return handle["X"], handle["c"].astype(int)

    def _concept_probabilities(arrays: dict, z: np.ndarray) -> np.ndarray:
        keys = sorted(int(k.split("_")[1]) for k in arrays
                      if k.startswith("concept_") and k.endswith("_coef"))
        blocks = []
        for j in keys:
            coef = arrays[f"concept_{j}_coef"]
            intercept = arrays[f"concept_{j}_intercept"]
            classes = arrays[f"concept_{j}_classes"].astype(int)
            logits = z @ coef.T + intercept
            block = np.zeros((len(z), 3))
            if coef.shape[0] == 1:
                positive = 1.0 / (1.0 + np.exp(-logits[:, 0]))
                block[:, classes[1]], block[:, classes[0]] = positive, 1.0 - positive
            else:
                shifted = logits - logits.max(axis=1, keepdims=True)
                exponent = np.exp(shifted)
                block[:, classes] = exponent / exponent.sum(axis=1, keepdims=True)
            blocks.append(block)
        return np.concatenate(blocks, axis=1)

    x_train, _ = _load("train")
    x_test, c_test = _load("test")
    projection = modelsmod.fit_projection(x_train)
    z_test = projection(x_test)

    index = json.loads((checkpoint_dir / "index.json").read_text())["conditions"]
    banks = {name: index[name]["bank"] for name in ("C1", "C3")}
    predictions = {}
    for name in ("C1", "C3"):
        arrays = confirmmod.load_checkpoint(checkpoint_dir, name)
        predictions[name] = expmod.argmax_levels(_concept_probabilities(arrays, z_test))

    shared = [cid for cid in banks["C3"] if cid in banks["C1"]]
    i1 = [banks["C1"].index(cid) for cid in shared]
    i3 = [banks["C3"].index(cid) for cid in shared]
    bit_identical = np.array_equal(predictions["C1"][:, i1], predictions["C3"][:, i3])

    ids = concept_ids()
    truth = c_test[:, [ids.index(cid) for cid in shared]]
    paired = metricsmod.paired_concept_accuracy(
        predictions["C1"][:, i1], predictions["C3"][:, i3], truth, n=2000, seed=0,
    ).as_dict()
    paired_zero = (
        paired["mean_diff"] == 0.0 and paired["se"] == 0.0
        and paired["ci_low"] == 0.0 and paired["ci_high"] == 0.0
        and paired["p_value"] == 1.0
    )

    def _concept_accuracy(pred: np.ndarray, bank: list[str]) -> dict[str, float]:
        return {cid: round(float((pred[:, j] == c_test[:, ids.index(cid)]).mean()), 4)
                for j, cid in enumerate(bank)}

    acc_c1 = _concept_accuracy(predictions["C1"], banks["C1"])
    acc_c3 = _concept_accuracy(predictions["C3"], banks["C3"])
    csv_rows = list(csv.DictReader(open(ROOT / "reports/prospective_v2/concept_quality.csv")))
    csv_acc = {}
    for row in csv_rows:
        if row["condition"] in ("C1", "C3"):
            csv_acc.setdefault(row["condition"], []).append(round(float(row["accuracy"]), 4))
    csv_ok = (sorted(csv_acc["C1"], reverse=True) == sorted(acc_c1.values(), reverse=True)
              and sorted(csv_acc["C3"], reverse=True) == sorted(acc_c3.values(), reverse=True))

    extra = [cid for cid in banks["C1"] if cid not in shared]
    macro_c1 = float(np.mean(list(acc_c1.values())))
    macro_c3 = float(np.mean(list(acc_c3.values())))
    extra_mean = float(np.mean([acc_c1[cid] for cid in extra]))
    composition_ok = (
        round(macro_c1, 4) == 0.7464 and round(macro_c3, 4) == 0.6750
        and round(extra_mean, 4) == 0.8000
        and round((4 / 7) * (extra_mean - macro_c3), 4) == 0.0714
    )
    _record(
        "r2_shared_concept_identity",
        bit_identical and paired_zero and csv_ok and composition_ok,
        f"shared heads refit from frozen caches reproduce per-concept accuracies "
        f"(C1 macro {macro_c1:.4f}, C3 macro {macro_c3:.4f}, extra-4 mean {extra_mean:.4f}); "
        f"per-case shared predictions bit-identical on all {len(predictions['C1'])} test cases; "
        f"paired_concept_accuracy {paired['mean_diff']} [{paired['ci_low']}, {paired['ci_high']}] "
        f"p={paired['p_value']}; composition identity = 0.0714"
        if bit_identical and paired_zero and csv_ok and composition_ok
        else f"bit_identical={bit_identical} paired_zero={paired_zero} csv_ok={csv_ok} "
             f"composition_ok={composition_ok}",
    )


def check_r3_coverage_identity() -> None:
    coverage = _load_json("reports/prospective_v2/comparisons.json")["coverage_by_bank"]
    bad = []
    for bank, entry in coverage.items():
        derived = round(entry["bank_size"] / entry["criteria_total"], 4)
        if abs(entry["coverage"] - derived) > 1e-9:
            bad.append(bank)
        if entry["criteria_covered"] != entry["bank_size"]:
            bad.append(bank)
    _record(
        "r3_coverage_identity",
        not bad,
        f"coverage == bank_size/7 for all {len(coverage)} banks (C3 0.4286, C1 1.0)"
        if not bad
        else f"banks violating coverage identity: {sorted(set(bad))}",
    )


def check_r4_regeneration_preserves_correction() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="session23a_r4_"))
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "render_experiment_report.py"),
         "--report", str(tmp / "report.md"),
         "--status", str(tmp / "status.md"),
         "--ledger-md", str(tmp / "manifest.md")],
        capture_output=True, text=True, cwd=ROOT, check=False,
    )
    if proc.returncode != 0:
        _record("r4_regeneration_preserves_correction", False,
                f"renderer exited {proc.returncode}: {proc.stderr[-300:]}")
        return
    committed = (ROOT / "reports/experiment_status_table.md").read_text().splitlines()
    rendered = (tmp / "status.md").read_text().splitlines()

    def _section(lines: list[str], start: str, stop: str) -> list[str]:
        i = next(idx for idx, line in enumerate(lines) if line.startswith(start))
        j = next(idx for idx, line in enumerate(lines) if idx > i and line.startswith(stop))
        return lines[i:j]

    committed_objectives = _section(committed, "## 1. Objectives", "## 2.")
    rendered_objectives = _section(rendered, "## 1. Objectives", "## 2.")
    committed_narrative = next(line for line in committed
                               if line.startswith("| Narrative rendering"))
    rendered_narrative = next(line for line in rendered
                              if line.startswith("| Narrative rendering"))
    ok = committed_objectives == rendered_objectives and committed_narrative == rendered_narrative
    _record(
        "r4_regeneration_preserves_correction",
        ok,
        "a fresh render reproduces the committed objectives block and narrative row "
        "byte-for-byte (corrections live in the generator, not only in the committed table)"
        if ok
        else f"objectives_block_equal={committed_objectives == rendered_objectives} "
             f"narrative_row_equal={committed_narrative == rendered_narrative}",
    )


def check_r5_counts_recorded() -> None:
    corrections = _load_json("reports/session23a_claim_corrections.json")
    entry = next(i for i in corrections["issues"] if i["id"] == "R5")
    counts = entry.get("verified_test_count")
    observed = entry.get("suite_counts_observed", [])
    ok = isinstance(counts, int) and counts >= 788 and 568 in observed and 786 in observed
    _record(
        "r5_counts_recorded",
        ok,
        f"R5 records measured suite count {counts}; historical counts {observed} preserved as "
        "do-not-edit"
        if ok
        else f"verified_test_count={counts!r} suite_counts_observed={observed!r}",
    )


def check_r6_sf_alignment() -> None:
    source = (ROOT / "scripts/run_grouped_sensitivity.py").read_text()
    source_ok = ('np.asarray(oof["C3"])[order]' in source
                 and 'np.asarray(oof["C0"])[order]' in source)
    frozen = _load_json("reports/prospective_v2/sensitivity_grouped.json")
    sidecar = _load_json("reports/session23a_sensitivity_grouped_aligned.json")
    hash_ok = _sha256(ROOT / "reports/prospective_v2/sensitivity_grouped.json") \
        == FROZEN_ARTIFACT_HASHES["reports/prospective_v2/sensitivity_grouped.json"]
    frozen_ok = (frozen["comparison"]["mean_diff"] == -0.0304
                 and frozen["comparison"]["ci_low"] == -0.065
                 and frozen["comparison"]["ci_high"] == 0.0043)
    aligned = sidecar["comparison"]
    sidecar_ok = (aligned["mean_diff"] == 0.0228
                  and aligned["ci_low"] == -0.0081 and aligned["ci_high"] == 0.0546)
    folds_ok = (frozen["folds"] == sidecar["folds"]
                and frozen["pooled_out_of_fold_auroc"] == sidecar["pooled_out_of_fold_auroc"])
    _record(
        "r6_sf_alignment",
        source_ok and hash_ok and frozen_ok and sidecar_ok and folds_ok,
        "instrument passes pool-ordered arrays to confmod_paired; frozen -0.0304 artifact "
        "byte-identical and preserved, aligned sidecar +0.0228 [-0.0081, +0.0546], folds and "
        "pooled identical across both"
        if source_ok and hash_ok and frozen_ok and sidecar_ok and folds_ok
        else f"source_ok={source_ok} hash_ok={hash_ok} frozen_ok={frozen_ok} "
             f"sidecar_ok={sidecar_ok} folds_ok={folds_ok}",
    )


def check_r7a_se_fields_are_per_case_sd() -> None:
    rows = list(csv.DictReader(open(ROOT / "reports/prospective_v2/interventions/faithfulness_v2.csv")))
    by_condition = {row["condition"]: row for row in rows}
    checks = []
    for condition in ("C3", "C1", "C4", "X1"):
        row = by_condition[condition]
        n_eligible = round(float(row["v2_eligibility"]) * 80)
        half_width = (float(row["v2_ci_high"]) - float(row["v2_ci_low"])) / 2
        implied = 1.96 * float(row["v2_se"]) / math.sqrt(n_eligible)
        checks.append(abs(implied - half_width) < 0.01)
    _record(
        "r7a_se_fields_are_per_case_sd",
        all(checks),
        "v2_se divided by sqrt(n_eligible) reproduces each normal-CI half width "
        "(C3: 0.449/sqrt(55) = 0.0605 -> 0.1187 vs half width 0.1210), confirming the field "
        "is a per-case SD, not the SE of the mean"
        if all(checks)
        else f"conditions failing the SD interpretation: {checks}",
    )


def check_r7c_intervention_default() -> None:
    source = (ROOT / "scripts/run_intervention_audit.py").read_text()
    ok = 'PROSPECTIVE_CONFIG = "configs/prospective_v2.json"' in source \
        and '"--prospective-config", default=PROSPECTIVE_CONFIG' in source
    _record(
        "r7c_intervention_default",
        ok,
        "bare run_intervention_audit.py invocations default to configs/prospective_v2.json; "
        "the orchestrator already passes the config explicitly",
    )


def check_r7c_orchestrator_explicit() -> None:
    source = (ROOT / "scripts/run_evidence_package.py").read_text()
    ok = '"--prospective-config"' in source and '"configs/prospective_v2.json"' in source
    _record(
        "r7c_orchestrator_explicit",
        ok,
        "orchestrator still passes --prospective-config explicitly, so the changed default "
        "cannot alter orchestrated reruns",
    )


def check_corrections_schema() -> None:
    corrections = _load_json("reports/session23a_claim_corrections.json")
    issues = corrections.get("issues", [])
    ids = [i.get("id") for i in issues]
    required_keys = {"id", "title", "severity", "status", "affected_claims", "verification",
                     "unresolved_dependencies"}
    keys_ok = all(required_keys <= set(i) for i in issues)
    ok = sorted(ids) == [f"R{k}" for k in range(1, 8)] and keys_ok
    _record(
        "corrections_schema",
        ok,
        "claim-corrections companion carries one entry per R1-R7 with full schema"
        if ok
        else f"ids={ids} keys_ok={keys_ok}",
    )


CHECKS = [
    check_entry_hashes_unchanged,
    check_deliverables_present,
    check_r1_finding_derived,
    check_r1_frozen_defect_recorded,
    check_r2_shared_concept_identity,
    check_r3_coverage_identity,
    check_r4_regeneration_preserves_correction,
    check_r5_counts_recorded,
    check_r6_sf_alignment,
    check_r7a_se_fields_are_per_case_sd,
    check_r7c_intervention_default,
    check_r7c_orchestrator_explicit,
    check_corrections_schema,
]


def main() -> int:
    for check in CHECKS:
        try:
            check()
        except Exception as exc:  # noqa: BLE001 - a verifier must report, not crash
            _record(check.__name__, False, f"raised {type(exc).__name__}: {exc}")
    failed = [f for f in FINDINGS if not f["passed"]]
    print(json.dumps({"checks": FINDINGS, "passed": len(FINDINGS) - len(failed),
                      "failed": len(failed)}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
