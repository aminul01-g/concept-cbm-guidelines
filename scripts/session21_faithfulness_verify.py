#!/usr/bin/env python3
"""Session 21 verifier: re-derive every reported endpoint from the committed artifacts.

Read-only by construction: opens files for reading only and never writes, so the audit trail
(``endpoints.json``, the CSVs, the results JSON) is checked rather than trusted. Exits non-zero
if any check fails.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments/session21_faithfulness"
REPORTS = ROOT / "reports"
ENDPOINTS = OUT / "endpoints.json"
RESULTS_JSON = REPORTS / "session21_faithfulness_results.json"

TOL = 1e-12
FIXTURE_FLOOR = 1e-3

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, passed: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(passed), detail))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    endpoints = json.loads(ENDPOINTS.read_text())
    gate = endpoints["gate"]
    p1 = endpoints["p1_mechanism_closure"]
    p2 = endpoints["p2_display_sufficiency"]
    s1 = endpoints["s1_rank_agreement"]
    s2 = endpoints["s2_necessity"]
    s3 = endpoints["s3_c4_arm"]

    # --- A. frozen inputs and artifact inventory -------------------------------------------
    import hashlib

    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    prereg_sha = sha(OUT / "preregistration.md")
    check("A1 preregistration hash is the frozen one",
          prereg_sha == "3cb26bbf716dcddcbc75e209e7a723bd08c6ad5e119396efceb318c01776de82",
          prereg_sha[:16])
    check("A2 endpoints record the same preregistration hash",
          endpoints["preregistration"]["sha256"] == prereg_sha)
    trace_sha = sha(ROOT / "reports/prospective_v2/explanation_traces.jsonl")
    check("A3 trace artifact hash unchanged",
          trace_sha == "b04c78f1a236d0754ee0f2671f556fca0d9aefa749c1e600ba3f847dba2f68d8",
          trace_sha[:16])
    valid_sha = sha(ROOT / "data/features/valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz")
    check("A4 valid feature cache hash unchanged",
          valid_sha == "7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916")
    check("A5 X1 checkpoint is byte-identical to C3",
          sha(ROOT / "experiments/prospective_v2/checkpoints/X1.npz")
          == sha(ROOT / "experiments/prospective_v2/checkpoints/C3.npz"))
    check("A6 results JSON in reports/ is byte-identical to endpoints.json",
          RESULTS_JSON.read_bytes() == ENDPOINTS.read_bytes())
    expected_rows = {
        "closure_pairs.csv": 640, "mask_pairs.csv": 240, "correction_pairs.csv": 80,
        "display_reconstruction.csv": 80, "rank_agreement.csv": 80,
        "necessity.csv": 8080, "c4_comparison.csv": 80,
    }
    for name, n in expected_rows.items():
        rows = read_csv(OUT / name)
        check(f"A7 {name} has {n} rows", len(rows) == n, f"{len(rows)}")

    # --- B. gate ---------------------------------------------------------------------------
    check("B1 gate passed", gate["passed"] is True)
    rep = gate["reproduction"]
    check("B2 all reproduction diffs within tolerance",
          max(rep["max_abs_confidence"], rep["max_abs_logit"], rep["max_abs_probability"],
              rep["max_abs_contribution"], rep["max_abs_corrected_probability"]) <= TOL)
    check("B3 levels/classes/correction all match exactly",
          rep["levels_exact"] and rep["class_matches"]
          and rep["correction_class_matches"] and rep["correction_count_matches"])
    ckpt_max = max(
        max(diffs.values()) for diffs in gate["checkpoint_diffs"].values()
    )
    check("B4 refit coefficients equal checkpoints exactly", ckpt_max == 0.0, f"{ckpt_max}")
    ident = gate["identity_controls"]
    check("B5 identity controls passed",
          ident["passed"] and ident["x1_sha_equals_c3"]
          and max(ident["x2_concept_heads_equal"], ident["x2_label_permuted_max_diff"],
                  ident["x2_label_intercept_max_diff"]) <= TOL)
    fixtures = gate["fixtures"]
    fixture_values = {k: v for k, v in fixtures.items() if k != "fixture_floor"}
    check("B6 all falsification fixtures exceed the floor",
          gate["fixtures_passed"] and all(v > FIXTURE_FLOOR for v in fixture_values.values()))
    check("B7 three hypothetical stubs are recorded",
          len(fixture_values) == 5, f"{sorted(fixture_values)}")

    # --- C. P1 mechanism closure -----------------------------------------------------------
    closure_rows = read_csv(OUT / "closure_pairs.csv")
    closure_csv_max = max(float(r["residual"]) for r in closure_rows)
    check("C1 closure table has every case x concept x valid level",
          p1["closure"]["n_pairs"] == 640 and len(closure_rows) == 640)
    check("C2 closure residual within tolerance",
          p1["closure"]["max_residual"] <= TOL and p1["closure"]["n_over_tolerance"] == 0)
    check("C3 closure CSV max equals the reported max",
          abs(closure_csv_max - p1["closure"]["max_residual"]) < 1e-15, f"{closure_csv_max:.3e}")
    mask_rows = read_csv(OUT / "mask_pairs.csv")
    check("C4 mask-to-neutral closure within tolerance (240 pairs)",
          p1["mask_to_neutral"]["n_pairs"] == 240
          and max(float(r["residual"]) for r in mask_rows) <= TOL)
    corr_rows = read_csv(OUT / "correction_pairs.csv")
    check("C5 correction counterfactual closes",
          p1["correction_counterfactual"]["n_pairs"] == 80
          and max(float(r["residual"]) for r in corr_rows) <= TOL
          and p1["verdict"]["correction_claims_close"])
    check("C6 within-pipeline identity residual within tolerance",
          p1["within_pipeline_identity_max_residual"] <= TOL)
    check("C7 stored claims close under intervention (verdict)",
          p1["verdict"]["stored_claims_close_under_intervention"] is True)

    # --- D. P2 display sufficiency ---------------------------------------------------------
    display_rows = read_csv(OUT / "display_reconstruction.csv")
    r1_flips = sum(int(r["flip_r1"]) for r in display_rows)
    r2_flips = sum(int(r["flip_r2"]) for r in display_rows)
    check("D1 R1 class flips match the CSV", p2["rule_r1"]["class_flips"] == r1_flips,
          f"{r1_flips}")
    check("D2 R2 class flips match the CSV", p2["rule_r2"]["class_flips"] == r2_flips,
          f"{r2_flips}")
    r1_mean_abs = float(np.mean(np.abs([float(r["delta_logit_r1"]) for r in display_rows])))
    check("D3 R1 mean |delta logit| recomputes from the CSV",
          abs(r1_mean_abs - p2["rule_r1"]["delta_logit_mean_abs"]) < 1e-9)
    check("D4 R1 bootstrap CI brackets the mean",
          p2["rule_r1"]["delta_logit_mean_abs_ci_low"]
          < p2["rule_r1"]["delta_logit_mean_abs"]
          < p2["rule_r1"]["delta_logit_mean_abs_ci_high"])
    for key in ("pigment_network", "dots_and_globules", "blue_whitish_veil"):
        column = f"display_loss_{['pigment_network', 'dots_and_globules', 'blue_whitish_veil'].index(key)}"
        recomputed = float(np.mean([float(r[column]) for r in display_rows]))
        check(f"D5 display loss for {key} recomputes",
              abs(recomputed - p2["display_loss_per_concept"][key]) < 1e-9)
    check("D6 displacement profile recorded and flagged unbalanced",
          p2["displacement_profile"]["arms_balanced"] is False)
    check("D7 P2 is explicitly threshold-free", "no_threshold" in p2)

    # --- E. S1 rank agreement (labelled presentational) ------------------------------------
    rank_rows = read_csv(OUT / "rank_agreement.csv")
    top1_mask = float(np.mean([int(r["top1_mask"]) for r in rank_rows]))
    tau_mask = float(np.mean([float(r["tau_mask"]) for r in rank_rows]))
    tau_display = float(np.mean([float(r["tau_display"]) for r in rank_rows]))
    check("E1 S1 top-1 agreement recomputes from the CSV",
          abs(top1_mask - s1["top1_agreement_displayed_vs_mask"]) < 1e-12)
    check("E2 S1 mean Kendall tau recomputes from the CSV",
          abs(tau_mask - s1["mean_kendall_tau_displayed_vs_mask"]) < 1e-12)
    check("E3 S1 displayed-vs-display-effect tau recomputes",
          abs(tau_display - s1["mean_kendall_tau_displayed_vs_display_effect"]) < 1e-12)
    check("E4 S1 is labelled presentational", s1["labeled_presentational"] is True)
    check("E5 S1 permutation null recorded (1000 draws)",
          s1["null_draws"] == 1000 and 0.0 <= s1["p_top1_permutation"] <= 1.0)

    # --- F. S2 necessity -------------------------------------------------------------------
    necessity_rows = read_csv(OUT / "necessity.csv")
    draws = {r["draw"] for r in necessity_rows if r["family"] == "cross_case_permutation"}
    per_case_flips = {}
    for row in necessity_rows:
        if row["family"] == "cross_case_permutation":
            per_case_flips.setdefault(row["case_id"], []).append(int(row["flipped"]))
    flip_rate = float(np.mean([np.mean(v) for v in per_case_flips.values()]))
    neutral_rows = [r for r in necessity_rows if r["family"] == "all_neutral"]
    neutral_flips = sum(int(r["flipped"]) for r in neutral_rows)
    check("F1 S2 has 100 permutation draws x 80 cases",
          len(draws) == 100 and len(per_case_flips) == 80)
    check("F2 S2 flip rate recomputes from the CSV",
          abs(flip_rate - s2["per_case_flip_rate_mean"]) < 1e-12)
    check("F3 all-neutral flip count recomputes from the CSV",
          neutral_flips == s2["all_neutral_flip_count"] == 12)
    check("F4 label head consumes exactly the concept tensor",
          s2["structural_no_leakage"]["label_head_input_width"] == 9
          and s2["structural_no_leakage"]["label_head_consumes_concept_tensor_only"] is True)
    neutral_mean = float(np.mean([float(r["delta_logit"]) for r in neutral_rows]))
    check("F5 all-neutral mean delta logit recomputes",
          abs(neutral_mean - s2["all_neutral_mean_delta_logit"]) < 1e-12)
    check("F6 permutation flip-rate CI brackets the mean",
          s2["per_case_flip_rate_ci_low"] < s2["per_case_flip_rate_mean"]
          < s2["per_case_flip_rate_ci_high"])

    # --- G. S3 unedited-bank twin ----------------------------------------------------------
    c4_rows = read_csv(OUT / "c4_comparison.csv")
    c4_residual = max(float(r["identity_residual"]) for r in c4_rows)
    check("G1 shared concept levels agree on every case",
          all(v == 1.0 for v in s3["shared_concept_level_agreement"].values()))
    check("G2 shared blocks are bit-identical between banks",
          s3["shared_concept_max_prob_diff"] == 0.0)
    check("G3 decomposition identity closes",
          s3["max_identity_residual"] <= TOL
          and abs(c4_residual - s3["max_identity_residual"]) < 1e-15)
    check("G4 class-flip count matches the CSV",
          s3["class_flips"] == sum(int(r["class_flip"]) for r in c4_rows),
          f"{s3['class_flips']}")
    decomposition_ok = all(
        abs(float(r["logit_divergence"])
            - (float(r["shared_head_divergence"]) + float(r["pruned_block_contribution"]))) < 1e-12
        for r in c4_rows)
    check("G5 divergence equals shared-head divergence plus pruned-block contribution",
          decomposition_ok)
    check("G6 scope note declares the excluded C4 correction counterfactual",
          "out of scope" in s3["scope_note"])

    # --- H. access discipline and bookkeeping ----------------------------------------------
    counters = endpoints["access_counters"]
    check("H1 zero test label reads", counters["test_label_reads"] == 0)
    check("H2 zero test concept-annotation reads", counters["test_concept_reads"] == 0)
    check("H3 exactly one test feature-matrix read", counters["test_feature_reads"] == 1)
    check("H4 zero split-manifest reads", counters["meta_or_split_manifest_reads"] == 0)
    check("H5 preregistered seeds and draw counts recorded",
          endpoints["seeds"] == {"bootstrap": 0, "permutation": 7, "bootstrap_resamples": 2000,
                                 "permutation_draws": 100, "null_draws": 1000})
    check("H6 hyperparameters are the committed ones",
          endpoints["hyperparams"]["C3"]["C_concept"] == 0.01
          and endpoints["hyperparams"]["C3"]["C_label"] == 0.1
          and endpoints["hyperparams"]["C4"]["n_concepts"] == 7)
    check("H7 four scope notes recorded", len(endpoints["scope_notes"]) == 4)

    failed = [c for c in CHECKS if not c[1]]
    for name, passed, detail in CHECKS:
        print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))
    print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
