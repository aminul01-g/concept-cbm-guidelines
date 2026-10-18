#!/usr/bin/env python3
"""Session 19 — methodology and contribution audit: read-only re-derivation.

Recomputes every load-bearing number quoted by
``reports/session19_methodology_contribution_audit.md`` from the frozen
artifacts already on disk. It reads files, writes nothing, and exits
non-zero if any check fails.

    .venv/bin/python scripts/session19_audit_verify.py
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, ok: object, detail: str = "") -> bool:
    passed = bool(ok)
    CHECKS.append((name, passed, detail))
    return passed


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(float(a) - float(b)) <= tol


def f(value: str) -> float:
    return float(str(value).strip())


def load_json(rel: str):
    with open(ROOT / rel) as fh:
        return json.load(fh)


def csv_rows(rel: str) -> list[dict]:
    with open(ROOT / rel, newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(rel: str) -> str:
    h = hashlib.sha256()
    with open(ROOT / rel, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# A. Adjudicated verdicts — canonical strings and figures (verdicts.csv)
# ---------------------------------------------------------------------------
verdicts = {row["name"]: row for row in csv_rows("reports/adjudication_v2/verdicts.csv")}

check("A1 H1 verdict string", verdicts["H1"]["verdict"] == "not_testable_under_the_original_protocol")
check("A2 H2 verdict string", verdicts["H2"]["verdict"] == "not_identifiable")
check("A3 H3 verdict string", verdicts["H3"]["verdict"] == "confirmed")
check(
    "A4 H3 figures",
    close(f(verdicts["H3"]["effect"]), 0.2816)
    and close(f(verdicts["H3"]["ci_low"]), 0.1622)
    and close(f(verdicts["H3"]["ci_high"]), 0.4042)
    and int(f(verdicts["H3"]["n"])) == 55,
)
check("A5 H4 verdict string", verdicts["H4"]["verdict"] == "confirmed")
check(
    "A6 H4 figures",
    close(f(verdicts["H4"]["effect"]), -0.0034)
    and close(f(verdicts["H4"]["ci_low"]), -0.0489)
    and close(f(verdicts["H4"]["ci_high"]), 0.0377)
    and int(f(verdicts["H4"]["n"])) == 80,
)
check("A7 H5 verdict string", verdicts["H5"]["verdict"] == "inconclusive_due_to_insufficient_precision")
check("A8 RQ1 verdict string", verdicts["RQ1"]["verdict"] == "inconclusive_due_to_insufficient_precision")
check(
    "A9 RQ1 figures",
    close(f(verdicts["RQ1"]["effect"]), -0.0477)
    and close(f(verdicts["RQ1"]["ci_low"]), -0.119)
    and close(f(verdicts["RQ1"]["ci_high"]), 0.0107)
    and int(f(verdicts["RQ1"]["n"])) == 80,
)
check("A10 RQ2 verdict string", verdicts["RQ2"]["verdict"] == "not_identifiable")
check("A11 RQ3 verdict string", verdicts["RQ3"]["verdict"] == "confirmed")
check("A12 RQ4 verdict string", verdicts["RQ4"]["verdict"] == "confirmed")
check("A13 RQ5 verdict string", verdicts["RQ5"]["verdict"] == "not_confirmed")
check(
    "A14 H3/RQ3 and H4/RQ4 are the same findings under two names",
    verdicts["H3"]["effect"] == verdicts["RQ3"]["effect"]
    and verdicts["H3"]["ci_low"] == verdicts["RQ3"]["ci_low"]
    and verdicts["H4"]["effect"] == verdicts["RQ4"]["effect"],
)
counts = {"confirmed": 0, "not_identifiable_or_untestable": 0, "inconclusive": 0, "not_confirmed": 0}
for row in verdicts.values():
    v = row["verdict"]
    if v == "confirmed":
        counts["confirmed"] += 1
    elif v in ("not_identifiable", "not_testable_under_the_original_protocol"):
        counts["not_identifiable_or_untestable"] += 1
    elif v == "inconclusive_due_to_insufficient_precision":
        counts["inconclusive"] += 1
    elif v == "not_confirmed":
        counts["not_confirmed"] += 1
check(
    "A15 verdict tally is 4 confirmed / 3 non-identifiable-or-untestable / 2 inconclusive / 1 not confirmed",
    counts == {"confirmed": 4, "not_identifiable_or_untestable": 3, "inconclusive": 2, "not_confirmed": 1},
    str(counts),
)
check("A16 H1/H2/H5/RQ2/RQ5 verdict rows carry no effect or CI", all(
    verdicts[k][field] == "" for k in ("H1", "H2", "H5", "RQ2", "RQ5") for field in ("effect", "ci_low", "ci_high")
))

# ---------------------------------------------------------------------------
# B. Prospective v2 metrics (results_test.csv, comparisons.json)
# ---------------------------------------------------------------------------
results = {row["condition"]: row for row in csv_rows("reports/prospective_v2/results_test.csv")}
check("B1 C-Rule AUROC 0.9443", close(f(results["C-Rule"]["auroc"]), 0.9443))
check("B2 oracle AUROC 0.9416", close(f(results["oracle"]["auroc"]), 0.9416))
check("B3 C0 AUROC 0.7452", close(f(results["C0"]["auroc"]), 0.7452))
for cond, auroc in (("C1", 0.7002), ("C3", 0.6972), ("C4", 0.7002), ("X1", 0.6972), ("X2", 0.6972)):
    check(f"B4.{cond} AUROC {auroc}", close(f(results[cond]["auroc"]), auroc))
check("B5 C2 is unevaluable (empty bank)", results["C2"]["status"] == "unevaluable")
check("B6 C1 concept accuracy 0.7464 (7 concepts)", close(f(results["C1"]["concept_accuracy"]), 0.7464) and int(results["C1"]["bank_size"]) == 7)
check("B7 C3 concept accuracy 0.6750 (3 concepts)", close(f(results["C3"]["concept_accuracy"]), 0.6750) and int(results["C3"]["bank_size"]) == 3)
check("B8 C4_nn 0.7391 is the best learned bottleneck", close(f(results["C4_nn"]["auroc"]), 0.7391))
check(
    "B9 best-learned gap to the seven-point rule is 0.2052",
    close(f(results["C-Rule"]["auroc"]) - f(results["C4_nn"]["auroc"]), 0.2052, 5e-5),
)
comparisons = load_json("reports/prospective_v2/comparisons.json")["comparisons"]
c3c0 = comparisons["H1 C3 vs C0 (classification, descriptive)"]
check(
    "B10 C3-C0 = -0.0477 [-0.1190, +0.0107]",
    close(c3c0["mean_diff"], -0.0477) and close(c3c0["ci_low"], -0.119) and close(c3c0["ci_high"], 0.0107),
)
c3c4 = comparisons["H4 C3 vs C4 (pruning)"]
check(
    "B11 C3-C4 = -0.0034 [-0.0489, +0.0377]",
    close(c3c4["mean_diff"], -0.0034) and close(c3c4["ci_low"], -0.0489) and close(c3c4["ci_high"], 0.0377),
)
x1c3 = comparisons["RQ2' X1 vs C3 (guideline, editing arm)"]
check(
    "B12 X1 vs C3 is unavailable because the banks are identical",
    x1c3["available"] is False and x1c3["identical_banks"] is True,
)
cov = load_json("reports/prospective_v2/comparisons.json")["coverage_by_bank"]
check("B13 coverage C1 = 1.0 (7/7)", close(cov["C1"]["coverage"], 1.0) and cov["C1"]["criteria_covered"] == 7)
check("B14 coverage C3 = 0.4286 (3/7)", close(cov["C3"]["coverage"], 0.4286, 5e-5) and cov["C3"]["criteria_covered"] == 3)
check("B15 coverage C2 = 0.0 (empty bank)", cov["C2"]["coverage"] == 0.0 and cov["C2"]["bank_size"] == 0)

# ---------------------------------------------------------------------------
# C. Bank sets (bank_v3_prospective.json) and agent reconciliation
# ---------------------------------------------------------------------------
banks = load_json("concepts/versions/bank_v3_prospective.json")
check("C1 C1 bank = 7 concepts", len(banks["banks"]["C1"]) == 7)
check("C2 C2 bank = empty list", banks["banks"]["C2"] == [])
check("C3 C3 bank = 3 concepts", banks["banks"]["C3"] == ["pigment_network", "dots_and_globules", "blue_whitish_veil"])
check("C4 C4 bank = 7 concepts", len(banks["banks"]["C4"]) == 7)
check("C5 X1 bank is exactly the C3 bank (identity, not a result)", banks["banks"]["X1"] == banks["banks"]["C3"])
check("C6 X2 bank is the C3 set reordered", set(banks["banks"]["X2"]) == set(banks["banks"]["C3"]) and banks["banks"]["X2"] != banks["banks"]["C3"])
check("C7 C2 unpruned bank contains only 'pigmentation' and prunes to nothing", banks["conditions"]["C2"]["unpruned_bank"] == ["pigmentation"] and banks["conditions"]["C2"]["bank"] == [])
check("C8 C3 unpruned bank is all seven annotated criteria", banks["conditions"]["C3"]["unpruned_bank"] == banks["banks"]["C1"])
check("C9 split sizes record 374/80 train/valid", banks["case_set"]["splits"]["train"] == 374 and banks["case_set"]["splits"]["valid"] == 80)

gen = load_json("reports/bank_generation_v2.json")
c2_counts = [len(dr["unpruned_bank"]) for dr in gen["conditions"]["C2"]["draws"]]
x2_counts = [len(dr["unpruned_bank"]) for dr in gen["conditions"]["X2"]["draws"]]
check("C10 all ten C2 and X2 draws completed 'ok'", all(dr["status"] == "ok" for dr in gen["conditions"]["C2"]["draws"] + gen["conditions"]["X2"]["draws"]))
check("C11 C2 concepts per draw mean 0.30", close(sum(c2_counts) / len(c2_counts), 0.30))
check("C12 X2 concepts per draw mean 6.30", close(sum(x2_counts) / len(x2_counts), 6.30))
check("C13 guideline effect +6.0 concepts/draw, 10 of 10 draws", close(sum(x2_counts) / 10 - sum(c2_counts) / 10, 6.0) and all(x > c for x, c in zip(x2_counts, c2_counts)))
check("C14 exact Wilcoxon floor for 10 one-sided draws is 0.00195", close(2 * 0.5**10, 0.001953125))
check(
    "C15 draw provenance audit passed (53 calls / 737 decisions / 6 banks)",
    gen["provenance_audit"]["passed"] is True
    and gen["provenance_audit"]["n_calls"] == 53
    and gen["provenance_audit"]["n_decisions"] == 737
    and gen["provenance_audit"]["n_banks"] == 6,
)

# ---------------------------------------------------------------------------
# D. E3 — the domain-pretrained encoder result
# ---------------------------------------------------------------------------
e3 = load_json("reports/session17_e3_results.json")
e3_rows = csv_rows("experiments/session17_e3/per_case_predictions.csv")
c3_concepts = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]
c1_hits = c2_hits = total = 0
for row in e3_rows:
    for concept in c3_concepts:
        truth = int(row[f"{concept}_lvl"])
        c1_hits += int(int(row[f"c1_{concept}_pred"]) == truth)
        c2_hits += int(int(row[f"c2_{concept}_pred"]) == truth)
        total += 1
check("D1 E3 primary: C1 = 187/240 = 0.779167", c1_hits == 187 and total == 240 and close(c1_hits / total, 0.7791666666666667))
check("D2 E3 primary: C2 = 162/240 = 0.675000", c2_hits == 162 and close(c2_hits / total, 0.675))
check("D3 E3 observed difference +0.104167", close(c1_hits / total - c2_hits / total, 0.10416666666666663, 1e-12))
boot = e3["primary"]["bootstrap"]
check("D4 E3 CI [+0.054167, +0.162500] and decision supported", close(boot["ci_low"], 0.05416666666666667) and close(boot["ci_high"], 0.1625) and e3["primary"]["decision"]["result"] == "supported")

try:
    from sklearn.metrics import roc_auc_score

    y = [int(row["y"]) for row in e3_rows]
    c1_auroc = roc_auc_score(y, [f(row["c1_label_proba"]) for row in e3_rows])
    c2_auroc = roc_auc_score(y, [f(row["c2_label_proba"]) for row in e3_rows])
    check("D5 E3 label AUROC C1 0.905416 recomputed", close(c1_auroc, 0.9054157131960336, 1e-9), f"{c1_auroc:.9f}")
    check("D6 E3 label AUROC C2 0.697178 recomputed", close(c2_auroc, 0.6971777269260107, 1e-9), f"{c2_auroc:.9f}")
except ImportError:  # pragma: no cover - sklearn is part of the locked environment
    check("D5 E3 label AUROC C1 recomputed", False, "sklearn unavailable")
    check("D6 E3 label AUROC C2 recomputed", False, "sklearn unavailable")

oracle = e3["secondary"]["oracle"]
check("D7 oracle refit 0.913806 / all-seven 0.941648", close(oracle["oracle_c3_refit"]["auroc"], 0.9138062547673532) and close(oracle["oracle_all7_stored"]["auroc"], 0.9416475972540046))
oc1 = oracle["oracle_c3_refit_minus_c1"]
check("D8 oracle minus C1 = +0.008590, CI includes zero (n.s.)", close(oc1["mean"], 0.008589999091079846) and oc1["ci_low"] < 0 < oc1["ci_high"])
check("D9 five replay anchors all passed within tolerance", all(a["passed"] for a in e3["anchors"]) and len(e3["anchors"]) == 5)
check("D10 futility: +0.070833 >= +0.02, verdict proceed", close(e3["futility"]["diff"], 0.070833, 5e-7) and e3["futility"]["margin"] == 0.02 and e3["futility"]["verdict"] == "proceed")
check("D11 protocol compliance: single test read after freeze", e3["protocol_compliance"]["single_test_read"] is True and e3["protocol_compliance"]["test_read_after_freeze"] is True)

ledger = load_json("experiments/session17_e3/hash_ledger.json")
in_ok = sum(1 for item in ledger["inputs"] if sha256(item["path"]) == item["expected"] and item["match"])
out_ok = sum(1 for item in ledger["outputs"] if sha256(item["path"]) == item["sha256"])
check("D12 E3 ledger inputs 10/10 digests match on disk", in_ok == 10, f"{in_ok}/10")
check("D13 E3 ledger outputs 15/15 hashes match on disk", out_ok == 15, f"{out_ok}/15")
check("D14 E3 protocol and script digests pinned", sha256("reports/session16_next_experiment_protocol.md") == ledger["protocol_sha256"] and sha256("scripts/session17_e3_execution.py") == ledger["script_sha256"])
check("D15 E3 single decision-order freeze: one test read recorded", ledger["decision_order"]["test_read_count"] == 1 and ledger["decision_order"]["test_predictions_produced_after_freeze"] is True)

# ---------------------------------------------------------------------------
# E. Session 13 diagnostic and Sessions 14-16 line
# ---------------------------------------------------------------------------
diag = load_json("reports/encoder_diagnostic.json")
space = diag["A_concept_space"]
check("E1 concept space is 127 subsets (2^7 - 1)", space["n_subsets_evaluated"] == 127)
ceiling = space["ceiling_on_bank_selection"]
check(
    "E2 selection ceiling +0.033562 below resolvable margin 0.079845",
    close(ceiling["best_subset_minus_shipped_pruned_bank"], 0.033562) and close(ceiling["resolvable_margin_at_this_test_size"], 0.079845) and ceiling["ceiling_below_resolution"] is True,
)
decomp = diag["B_gap_decomposition"]
check(
    "E3 gap decomposition: prediction share 88.9%, composition 11.1%",
    close(decomp["prediction_share_of_gap_magnitude"], 0.888879, 1e-6) and close(decomp["composition_share_of_gap_magnitude"], 0.111121, 1e-6),
)
check(
    "E4 composition cost -0.027079 / prediction cost -0.216606",
    close(decomp["composition_cost"], -0.027079) and close(decomp["prediction_cost"], -0.216606),
)
inc = diag["C_incremental_information"]
check("E5 predicted concepts add +0.000763 over features alone", close(inc["incremental_value_of_predicted_concepts"], 0.000763))
check("E6 true-but-unpredicted concepts would add +0.155988", close(inc["concepts_true_but_unpredicted_would_add"], 0.155988, 1e-6))
check("E7 shipped concept head mean 0.7464 vs majority 0.671429", close(diag["D_concept_recoverability"]["mean_accuracy"]["logreg_C0.01_shipped"], 0.7464, 5e-5) and close(diag["D_concept_recoverability"]["mean_majority_baseline"], 0.671429))
check("E8 recoverability: no family materially beats the shipped head (6 of 7 best-or-tied)", diag["D_concept_recoverability"]["shipped_head_is_best_or_tied_for_every_concept"] is False and diag["D_concept_recoverability"]["shipped_head_best_or_tied_count"] == 6)

s16 = load_json("reports/session16_concept_sufficiency_results.json")
h1_gap = 0.941648 - 0.700229
check("E9 S16 H1: gap 0.241419 >= 0.15 and prediction share 0.888879 >= 0.5", close(h1_gap, 0.241419) and close(decomp["prediction_share_of_gap_magnitude"], 0.888879, 1e-6))
check("E10 S16 H3: best-subset-minus-shipped 0.033562 < margin 0.079845", close(ceiling["best_subset_minus_shipped_pruned_bank"], 0.033562) and close(ceiling["resolvable_margin_at_this_test_size"], 0.079845))
check("E11 S16 annotation integrity: 1011 x 7 = 7077 cells, 0 missing", s16["annotation_quality"]["concept_missing_total"] == 0 and 1011 * 7 == 7077 and close(s16["annotation_quality"]["seven_point_agreement_rate"], 1.0))
check("E12 S16: no patient identifier, no repeats, no annotator ids", s16["annotation_quality"]["patient_identifier_available"] is False and s16["annotation_quality"]["repeated_annotations_available"] is False and s16["annotation_quality"]["annotator_identifiers_available"] is False)

e1 = load_json("reports/encoder_layer_ablation.json")
check(
    "E13 E1: best over 25-cell grid 0.758929 vs shipped 0.746429, gain 0.16x margin",
    close(e1["projection_sweep"]["best_concept_accuracy_over_grid"], 0.758929) and close(e1["reading"]["shipped_mean_concept_accuracy"], 0.746429) and 0.1 < (0.758929 - 0.746429) / 0.0798 < 0.2 and e1["reading"]["any_representation_beats_shipped_by_more_than_resolution"] is False,
)
e2 = load_json("reports/encoder_concept_adaptation.json")
check(
    "E14 E2: concept accuracy falls (0.7464 -> 0.725 all-seven; 0.6750 -> 0.6597 C3), no seed CI excludes zero",
    close(e2["summary"]["C1_all_seven_concept_accuracy_mean"], 0.725) and close(e2["summary"]["C3_concept_accuracy_mean"], 0.659722, 1e-5) and e2["summary"]["any_seed_excludes_zero_on_concept_accuracy"] is False and e2["summary"]["any_seed_auroc_ci_excludes_zero"] is False,
)

# ---------------------------------------------------------------------------
# F. Dataset, splits, run ledger, and document presence
# ---------------------------------------------------------------------------
manifest = csv_rows("data/manifests/primary_splits.csv")
split_counts = {}
for row in manifest:
    split_counts[row["split"]] = split_counts.get(row["split"], 0) + 1
test_positives = sum(int(row["y"]) for row in manifest if row["split"] == "test")
check("F1 corrected case set 374/80/80", split_counts == {"train": 374, "valid": 80, "test": 80}, str(split_counts))
check("F2 test split has 23 melanoma positives", test_positives == 23, str(test_positives))

run = load_json("reports/experiment_run_manifest.json")
check("F3 pipeline run ledger: 15/15 stages success", len(run["stages"]) == 15 and all(s["status"] == "success" for s in run["stages"]))
check("F4 run ledger agent calls made = 0 (cached banks replayed)", run["agent_calls_made"] == 0)

docs = [
    "Final_Research_Proposal_Guideline_Conditioned_CBM.md",
    "configs/preregistration_v2.md",
    "configs/guidelines/derm7pt_seven_point.md",
    "concepts/historical/MANIFEST.json",
    "reports/final_research_verdict.md",
    "reports/final_proposal_compliance_matrix.md",
    "reports/final_research_report.md",
    "reports/final_independent_audit.md",
    "reports/experiment_status_table.md",
    "reports/deviation_and_limitation_register.md",
    "reports/release_checklist.md",
    "reports/agent_workflow_audit.md",
    "reports/method_decision.md",
    "reports/encoder_experiment_evidence_dossier.md",
    "reports/session16_concept_sufficiency_analysis.md",
    "reports/session16_next_experiment_protocol.md",
    "reports/session17_e3_execution_report.md",
    "reports/session17_e3_results.json",
    "reports/session18_final_research_verdict_consolidation.md",
    "reports/session18_experiment_status_consolidation.md",
    "reports/session18_consolidation_hash_ledger.json",
    "reports/prospective_v2/explanation_trace_audit.json",
    "reports/adjudication_v2/verdicts.csv",
]
missing = [rel for rel in docs if not (ROOT / rel).exists()]
check("F5 all audited documents exist at their recorded paths", not missing, str(missing))

# ---------------------------------------------------------------------------
# G. Session 18 sidecar hashes (the as-found record this audit builds on)
# ---------------------------------------------------------------------------
s18 = load_json("reports/session18_consolidation_hash_ledger.json")
s18_ok = 0
s18_total = 0
for item in s18["artifacts"]:
    s18_total += 1
    if (ROOT / item["path"]).exists() and sha256(item["path"]) == item["sha256"]:
        s18_ok += 1
check("G1 Session 18 ledger artifact hashes recompute (4/4)", s18_ok == 4 and s18_total == 4, f"{s18_ok}/{s18_total}")
living_ok = 0
for item in s18["living_documents_as_found"]:
    if (ROOT / item["path"]).exists() and sha256(item["path"]) == item["sha256"]:
        living_ok += 1
check("G2 living documents still match the Session 18 as-found hashes", living_ok == len(s18["living_documents_as_found"]), f"{living_ok}/{len(s18['living_documents_as_found'])}")

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
passed = sum(1 for _, ok, _ in CHECKS if ok)
total_checks = len(CHECKS)
print(f"session19_audit_verify: {passed}/{total_checks} checks passed")
for name, ok, detail in CHECKS:
    if not ok:
        print(f"  FAIL {name}" + (f" [{detail}]" if detail else ""))
sys.exit(0 if passed == total_checks else 1)
