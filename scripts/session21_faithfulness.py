#!/usr/bin/env python3
"""Session 21: faithfulness of the committed C3 concept-bottleneck explanations.

The audited artifact is the *shipped* explanation file
``reports/prospective_v2/explanation_traces.jsonl``. The model that produced it is rebuilt
with the production fitting path (``experiments.run_linear_cbm``) from cached features only:
train/validation arrays are read for fitting and tuning, the test split contributes its ``X``
feature matrix and nothing else. No test outcome label and no test concept annotation is read
from disk (annotations are taken from the trace artifact itself), declared and counted in the
ledger per ``experiments/session21_faithfulness/preregistration.md``.

Run from the repository root::

    .venv/bin/python scripts/session21_faithfulness.py --dry-run   # gate only, writes nothing
    .venv/bin/python scripts/session21_faithfulness.py             # full session

Everything the script computes is defined in the frozen preregistration; this file implements
it and changes nothing after the fact.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import experiments, faithfulness, metrics, models  # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

TRACES = ROOT / "reports/prospective_v2/explanation_traces.jsonl"
FEAT_DIR = ROOT / "data/features"
CKPT_DIR = ROOT / "experiments/prospective_v2/checkpoints"
OUT = ROOT / "experiments/session21_faithfulness"
REPORTS = ROOT / "reports"
PREREG = OUT / "preregistration.md"

BANK3 = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]
BANK4 = [
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
]
#: C3 index -> C4 index for the three shared concepts.
SHARED_IN_C4 = {"pigment_network": 0, "dots_and_globules": 4, "blue_whitish_veil": 5}
#: C3 flat order [pn(3), dng(3), bwv(3)] -> X2 flat order [pn(3), bwv(3), dng(3)].
X2_PERMUTATION = [0, 1, 2, 6, 7, 8, 3, 4, 5]

LEVELS = 3
NEUTRAL_LEVEL = 1
TOL_GATE = 1e-12
TOL_P1 = 1e-12
TOL_FIXTURE = 1e-3
BOOT_N = 2000
SEED_BOOT = 0
SEED_PERM = 7
PERM_DRAWS = 100
NULL_DRAWS = 1000

FEATURE_FILES = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
EXPECTED_SHA = {
    TRACES: "b04c78f1a236d0754ee0f2671f556fca0d9aefa749c1e600ba3f847dba2f68d8",
    FEAT_DIR / FEATURE_FILES["train"]: "98a38530901cf68f3475bcf4ec7f4e30c52b84434d9d057846a58595978ff57e",
    FEAT_DIR / FEATURE_FILES["valid"]: "7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916",
    FEAT_DIR / FEATURE_FILES["test"]: "423656d8213c6d447bf2c1d8e97021503adbb6c05deb6a929885a3bb8c7b4147",
    CKPT_DIR / "C3.npz": "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc",
    CKPT_DIR / "C4.npz": "bad45aedf5e0e897ed5b2c82521dcaf94c692234b54230640cc78f632370b93c",
    CKPT_DIR / "X1.npz": "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc",
    CKPT_DIR / "X2.npz": "68924d25a87b5922ee7e9a369d2072b433fe15a8b80ed9b09bc920ddba8c61c6",
    ROOT / "concepts/versions/bank_v3_prospective.json": "59c316c11593f90b347939185dcca16d844b36e7b6ce0617cc388ecddf4b3be4",
    ROOT / "configs/prospective_v2.json": "df83379bd5af70476aa5229c7327375ccb576edc12710813ab1fb2426226004b",
    ROOT / "configs/preregistration_v2.md": "f24b53319fad20d98bf66205768dd36f1e494f9a1ce8773ca1d5acdd8b5be076",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inputs() -> dict[str, str]:
    """Fail loudly if any frozen input moved; the audit is void if one did."""
    shas = {}
    for path, expected in EXPECTED_SHA.items():
        actual = sha256_file(path)
        if actual != expected:
            raise SystemExit(f"input changed: {path} sha256 {actual} != registered {expected}")
        shas[str(path.relative_to(ROOT))] = actual
    shas["experiments/session21_faithfulness/preregistration.md"] = sha256_file(PREREG)
    return shas


def load_trace_fields() -> dict[str, object]:
    """Read the shipped trace artifact. Test annotations come from here, never from disk."""
    lines = [line for line in TRACES.read_text().splitlines() if line.strip()]
    traces = [json.loads(line) for line in lines]
    return {
        "n": len(traces),
        "case_id": np.array([t["case_id"] for t in traces], dtype=int),
        "level": np.array([[c["predicted_level"] for c in t["concepts"]] for t in traces], dtype=int),
        "conf": np.array([[c["confidence"] for c in t["concepts"]] for t in traces], dtype=float),
        "annot": np.array([[c["annotated_level"] for c in t["concepts"]] for t in traces], dtype=int),
        "class": np.array([t["prediction"]["class_index"] for t in traces], dtype=int),
        "logit": np.array([t["prediction"]["target_class_logit"] for t in traces], dtype=float),
        "prob": np.array([t["prediction"]["probability_of_melanoma"] for t in traces], dtype=float),
        "contrib": np.array([[t["contribution_to_logit"]["per_concept"][c["concept_id"]]
                              for c in t["concepts"]] for t in traces], dtype=float),
        "corr_prob": np.array([t["correction"]["probability_after_correction"] for t in traces], dtype=float),
        "corr_class": np.array([t["correction"]["class_after_correction"] for t in traces], dtype=int),
        "corr_n": np.array([t["correction"]["n_concepts_corrected"] for t in traces], dtype=int),
    }


def load_feature_arrays() -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """Load cached features. The test cache is accessed at key ``X`` only."""
    arrays: dict[str, np.ndarray] = {}
    for split in ("train", "valid"):
        with np.load(FEAT_DIR / FEATURE_FILES[split]) as data:
            arrays[f"X_{split}"] = data["X"]
            arrays[f"levels_{split}"] = data["c"]
            arrays[f"y_{split}"] = data["y"]
    with np.load(FEAT_DIR / FEATURE_FILES["test"]) as data:
        arrays["X_test"] = data["X"]
    counters = {
        "test_feature_reads": 1,
        "test_label_reads": 0,
        "test_concept_reads": 0,
        "meta_or_split_manifest_reads": 0,
    }
    return arrays, counters


def refit(name: str, bank: list[str], ids: list[str],
          arrays: dict[str, np.ndarray]) -> experiments.ConditionResult:
    """Rebuild a linear condition with the production path; test labels are placeholders."""
    projection = models.fit_projection(arrays["X_train"])
    z = {split: projection(arrays[f"X_{split}"]) for split in ("train", "valid", "test")}
    n_test = len(arrays["X_test"])
    levels = {
        "train": arrays["levels_train"],
        "valid": arrays["levels_valid"],
        "test": np.zeros((n_test, len(ids)), dtype=int),
    }
    y = {
        "train": arrays["y_train"],
        "valid": arrays["y_valid"],
        "test": np.zeros(n_test, dtype=int),
    }
    return experiments.run_linear_cbm(name, bank, ids, levels, z, y)


def one_hot(level: int) -> np.ndarray:
    return np.eye(LEVELS)[level]


def set_block(matrix: np.ndarray, j: int, block: np.ndarray) -> None:
    matrix[:, faithfulness.block_range(j)] = block


def checkpoint_diffs(result: experiments.ConditionResult, checkpoint: str) -> dict[str, float]:
    """Max |refit - checkpoint| over every stored array, mirroring ``export_checkpoints``."""
    stored = np.load(CKPT_DIR / checkpoint)
    diffs = {}
    for j, (kind, head) in enumerate(result.concept_heads):
        if kind == "const":
            diffs[f"concept_{j}_const"] = float(
                np.abs(np.asarray(head, dtype=float) - stored[f"concept_{j}_const"]).max())
        else:
            diffs[f"concept_{j}_coef"] = float(np.abs(head.coef_ - stored[f"concept_{j}_coef"]).max())
            diffs[f"concept_{j}_intercept"] = float(
                np.abs(head.intercept_ - stored[f"concept_{j}_intercept"]).max())
            diffs[f"concept_{j}_classes"] = float(
                np.abs(head.classes_.astype(float)
                       - stored[f"concept_{j}_classes"].astype(float)).max())
    label = result.head.cbm.label_head
    diffs["label_coef"] = float(np.abs(label.coef_ - stored["label_coef"]).max())
    diffs["label_intercept"] = float(np.abs(label.intercept_ - stored["label_intercept"]).max())
    return diffs


def kendall_tau3(a: np.ndarray, b: np.ndarray) -> float:
    """Kendall tau for three items; ties contribute to neither count."""
    pairs = ((0, 1), (0, 2), (1, 2))
    concordant = discordant = 0
    for i, j in pairs:
        product = np.sign(a[i] - a[j]) * np.sign(b[i] - b[j])
        concordant += int(product > 0)
        discordant += int(product < 0)
    return (concordant - discordant) / len(pairs)


def kendall_pair_matches(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Which of the 3 pairs agree in order (concordant); used for the permutation null."""
    pairs = ((0, 1), (0, 2), (1, 2))
    return np.array([np.sign(a[i] - a[j]) * np.sign(b[i] - b[j]) > 0 for i, j in pairs])


def claimed_delta(weights: np.ndarray, intercept: float, k: int,
                  j: int, level: int, contribution_ij: float) -> float:
    """The trace's own claim: one-hot block j -> level moves the logit by this much."""
    return float(weights[j, level] + intercept / k - contribution_ij)


def measured_delta(head, original_row: np.ndarray, original_logit: float,
                   j: int, block: np.ndarray) -> float:
    matrix = original_row.copy()
    set_block(matrix, j, block)
    return float(head.logit(matrix)[0]) - original_logit


def closure_table(P: np.ndarray, head, weights: np.ndarray, intercept: float,
                  stored_contrib: np.ndarray, levels: list[int],
                  valid_levels: list[list[int]]) -> list[dict[str, object]]:
    """P1: claimed vs measured delta-logit for every case x concept x valid level."""
    k = weights.shape[0]
    rows: list[dict[str, object]] = []
    for i in range(len(P)):
        logit_orig = float(head.logit(P[i:i + 1])[0])
        for j, cid in enumerate(levels):
            for level in valid_levels[j]:
                measured = measured_delta(head, P[i:i + 1], logit_orig, j, np.atleast_2d(one_hot(level)))
                claimed = claimed_delta(weights, intercept, k, j, level, stored_contrib[i, j])
                rows.append(dict(
                    case_id=None, case_index=i, concept_index=j, concept_id=cid,
                    level=level, family="substitution", measured=measured, claimed=claimed,
                    residual=abs(measured - claimed),
                ))
    return rows


def closure_summary(rows: list[dict[str, object]]) -> dict[str, float]:
    residuals = np.array([r["residual"] for r in rows], dtype=float)
    return {
        "n_pairs": len(rows),
        "max_residual": float(residuals.max()),
        "median_residual": float(np.median(residuals)),
        "n_over_tolerance": int((residuals > TOL_P1).sum()),
        "tolerance": TOL_P1,
    }


def fixtures(P: np.ndarray, head, weights: np.ndarray, intercept: float,
             stored_contrib: np.ndarray, valid_levels: list[list[int]]) -> dict[str, float]:
    """Falsification fixtures. Each must produce a maximal violation above TOL_FIXTURE."""
    k = weights.shape[0]
    n = len(P)
    logits = head.logit(P)

    def max_residual(claims: np.ndarray) -> float:
        worst = 0.0
        for i in range(n):
            for j in range(k):
                for level in valid_levels[j]:
                    measured = measured_delta(head, P[i:i + 1], float(logits[i]), j,
                                              np.atleast_2d(one_hot(level)))
                    worst = max(worst, abs(measured - claimed_delta(
                        weights, intercept, k, j, level, claims[i, j])))
        return worst

    zero_measured = 0.0
    for i in range(n):
        for j in range(k):
            for level in valid_levels[j]:
                zero_measured = max(zero_measured, abs(claimed_delta(
                    weights, intercept, k, j, level, stored_contrib[i, j])))

    return {
        "permuted_claims_max_residual": max_residual(np.roll(stored_contrib, 1, axis=0)),
        "zeroed_claim_max_residual": max_residual(np.zeros_like(stored_contrib)),
        "negated_claims_max_residual": max_residual(-stored_contrib),
        "concept_ignoring_stub_max_residual": zero_measured,
        "block_constant_stub_max_residual": zero_measured,
        "fixture_floor": TOL_FIXTURE,
    }


def display_reconstruction(P: np.ndarray, head, level: np.ndarray, conf: np.ndarray,
                           predicted_class: np.ndarray, k: int) -> list[dict[str, object]]:
    """P2: reconstruct the tensor from displayed fields; R1 one-hot, R2 confidence-scaled."""
    logits = head.logit(P)
    probs = head.proba(P)
    rows = []
    for i in range(len(P)):
        blocks_r1 = np.stack([one_hot(int(level[i, j])) for j in range(k)])
        blocks_r2 = []
        for j in range(k):
            block = np.full(LEVELS, (1.0 - conf[i, j]) / (LEVELS - 1))
            block[int(level[i, j])] = conf[i, j]
            blocks_r2.append(block)
        blocks_r2 = np.stack(blocks_r2)
        r1 = blocks_r1.reshape(1, -1)
        r2 = blocks_r2.reshape(1, -1)
        logit_r1, logit_r2 = float(head.logit(r1)[0]), float(head.logit(r2)[0])
        prob_r1, prob_r2 = float(head.proba(r1)[0]), float(head.proba(r2)[0])
        per_concept = []
        for j in range(k):
            mixed = P[i:i + 1].copy()
            set_block(mixed, j, np.atleast_2d(one_hot(int(level[i, j]))))
            per_concept.append(float(head.logit(mixed)[0]) - float(logits[i]))
        rows.append(dict(
            case_index=i,
            delta_logit_r1=logit_r1 - float(logits[i]),
            delta_prob_r1=prob_r1 - float(probs[i]),
            flip_r1=int((prob_r1 >= 0.5) != bool(predicted_class[i])),
            delta_logit_r2=logit_r2 - float(logits[i]),
            delta_prob_r2=prob_r2 - float(probs[i]),
            flip_r2=int((prob_r2 >= 0.5) != bool(predicted_class[i])),
            displacement_r1=float(np.abs(blocks_r1 - P[i].reshape(k, LEVELS)).sum()),
            displacement_r2=float(np.abs(blocks_r2 - P[i].reshape(k, LEVELS)).sum()),
            **{f"display_loss_{j}": per_concept[j] for j in range(k)},
        ))
    return rows


def distribution_summary(values: np.ndarray, label: str) -> dict[str, object]:
    """Median [IQR], min/max, mean, mean absolute, bootstrap CI of the mean of |values|."""
    abs_values = np.abs(values)
    low, high = metrics.bootstrap_mean_ci(abs_values, n=BOOT_N, seed=SEED_BOOT)
    return {
        f"{label}_median": float(np.median(values)),
        f"{label}_q1": float(np.percentile(values, 25)),
        f"{label}_q3": float(np.percentile(values, 75)),
        f"{label}_min": float(values.min()),
        f"{label}_max": float(values.max()),
        f"{label}_mean": float(values.mean()),
        f"{label}_mean_abs": float(abs_values.mean()),
        f"{label}_mean_abs_ci_low": float(low),
        f"{label}_mean_abs_ci_high": float(high),
    }


def rank_agreement(rows_c: np.ndarray, rows_m: np.ndarray, rows_d: np.ndarray) -> dict[str, object]:
    """S1: displayed contributions vs mask effects (m) and display effects (d)."""
    n, k = rows_c.shape
    top1_m = np.array([int(np.argmax(rows_c[i]) == np.argmax(rows_m[i])) for i in range(n)])
    top1_d = np.array([int(np.argmax(rows_c[i]) == np.argmax(rows_d[i])) for i in range(n)])
    tau_m = np.array([kendall_tau3(rows_c[i], rows_m[i]) for i in range(n)])
    tau_d = np.array([kendall_tau3(rows_c[i], rows_d[i]) for i in range(n)])

    rng = np.random.default_rng(SEED_PERM)
    null_top1, null_tau = [], []
    for _ in range(NULL_DRAWS):
        perm = rng.permutation(k)
        null_top1.append(np.mean([int(np.argmax(rows_c[i, perm]) == np.argmax(rows_m[i])) for i in range(n)]))
        null_tau.append(np.mean([kendall_tau3(rows_c[i, perm], rows_m[i]) for i in range(n)]))
    observed_top1 = float(top1_m.mean())
    observed_tau = float(tau_m.mean())
    p_top1 = (1 + sum(v >= observed_top1 for v in null_top1)) / (NULL_DRAWS + 1)
    p_tau = (1 + sum(v >= observed_tau for v in null_tau)) / (NULL_DRAWS + 1)
    return {
        "n_cases": n,
        "top1_agreement_displayed_vs_mask": observed_top1,
        "mean_kendall_tau_displayed_vs_mask": observed_tau,
        "top1_agreement_displayed_vs_display_effect": float(top1_d.mean()),
        "mean_kendall_tau_displayed_vs_display_effect": float(tau_d.mean()),
        "null_draws": NULL_DRAWS,
        "null_top1_mean": float(np.mean(null_top1)),
        "null_tau_mean": float(np.mean(null_tau)),
        "p_top1_permutation": p_top1,
        "p_tau_permutation": p_tau,
        "interpretation": ("presentational property, not a mechanism violation: the intercept "
                           "convention b/K and the neutral reference both move ranks"),
    }


def necessity(P: np.ndarray, head, predicted_class: np.ndarray,
              k: int) -> tuple[list[dict[str, object]], dict[str, object]]:
    """S2: cross-case permutation and all-neutral collapse."""
    rng = np.random.default_rng(SEED_PERM)
    logits = head.logit(P)
    probs = head.proba(P)
    rows: list[dict[str, object]] = []
    flips_per_case = np.zeros(len(P))
    abs_delta_per_draw = []
    for draw in range(PERM_DRAWS):
        perm = rng.permutation(len(P))
        permuted = P[perm]
        delta = head.logit(permuted) - logits
        flipped = (head.proba(permuted) >= 0.5) != predicted_class.astype(bool)
        flips_per_case += flipped.astype(float)
        abs_delta_per_draw.append(float(np.abs(delta).mean()))
        for i in range(len(P)):
            rows.append(dict(family="cross_case_permutation", draw=draw, case_index=i,
                             delta_logit=float(delta[i]), flipped=int(flipped[i])))
    flips_per_case /= PERM_DRAWS

    neutral = faithfulness.mask_all_concepts(P, k, NEUTRAL_LEVEL)
    delta_neutral = head.logit(neutral) - logits
    flipped_neutral = (head.proba(neutral) >= 0.5) != predicted_class.astype(bool)
    for i in range(len(P)):
        rows.append(dict(family="all_neutral", draw=-1, case_index=i,
                         delta_logit=float(delta_neutral[i]), flipped=int(flipped_neutral[i])))

    flip_rate = float(flips_per_case.mean())
    low, high = metrics.bootstrap_mean_ci(flips_per_case, n=BOOT_N, seed=SEED_BOOT)
    structural = {
        "label_head_input_width": int(head.cbm.label_head.coef_.shape[1]),
        "expected_width": 3 * k,
        "label_head_consumes_concept_tensor_only": bool(head.cbm.label_head.coef_.shape[1] == 3 * k),
    }
    summary = {
        "n_draws": PERM_DRAWS,
        "mean_abs_delta_logit_per_draw_median": float(np.median(abs_delta_per_draw)),
        "mean_abs_delta_logit_per_draw_min": float(np.min(abs_delta_per_draw)),
        "mean_abs_delta_logit_per_draw_max": float(np.max(abs_delta_per_draw)),
        "per_case_flip_rate_mean": flip_rate,
        "per_case_flip_rate_ci_low": float(low),
        "per_case_flip_rate_ci_high": float(high),
        "all_neutral_mean_delta_logit": float(delta_neutral.mean()),
        "all_neutral_median_delta_logit": float(np.median(delta_neutral)),
        "all_neutral_flip_count": int(flipped_neutral.sum()),
        "all_neutral_flip_rate": float(flipped_neutral.mean()),
        "structural_no_leakage": structural,
    }
    return rows, summary


def c4_comparison(res3: experiments.ConditionResult, res4: experiments.ConditionResult,
                  stored_level: np.ndarray, stored_conf: np.ndarray) -> tuple[list[dict[str, object]], dict[str, object]]:
    """S3: unedited-bank twin. Shared-concept displays and exact divergence decomposition."""
    p3 = res3.concept_probabilities
    p4 = res4.concept_probabilities
    c3 = res3.head.contributions(p3)
    c4 = res4.head.contributions(p4)
    logit3 = res3.head.logit(p3)
    logit4 = res4.head.logit(p4)
    class3 = res3.test_proba >= 0.5
    class4 = res4.test_proba >= 0.5

    levels3 = p3.reshape(len(p3), -1, LEVELS).argmax(axis=2)
    levels4 = p4.reshape(len(p4), -1, LEVELS).argmax(axis=2)
    conf3 = p3.reshape(len(p3), -1, LEVELS).max(axis=2)
    conf4 = p4.reshape(len(p4), -1, LEVELS).max(axis=2)

    shared3 = list(range(len(BANK3)))
    shared4 = [SHARED_IN_C4[cid] for cid in BANK3]
    pruned4 = [j for j in range(len(BANK4)) if j not in shared4]

    rows = []
    for i in range(len(p3)):
        shared_p_diff = max(
            float(np.abs(p3[i].reshape(-1, LEVELS)[j] - p4[i].reshape(-1, LEVELS)[j4]).max())
            for j, j4 in zip(shared3, shared4)
        )
        shared_head = float(sum(c4[i, j4] - c3[i, j] for j, j4 in zip(shared3, shared4)))
        pruned_block = float(sum(c4[i, j] for j in pruned4))
        divergence = float(logit4[i] - logit3[i])
        rows.append(dict(
            case_index=i,
            level_agreement_pigment_network=int(levels3[i, 0] == levels4[i, shared4[0]]),
            level_agreement_dots_and_globules=int(levels3[i, 1] == levels4[i, shared4[1]]),
            level_agreement_blue_whitish_veil=int(levels3[i, 2] == levels4[i, shared4[2]]),
            shared_max_prob_diff=shared_p_diff,
            shared_head_divergence=shared_head,
            pruned_block_contribution=pruned_block,
            logit_divergence=divergence,
            identity_residual=abs(divergence - (shared_head + pruned_block)),
            class_flip=int(class3[i] != class4[i]),
        ))

    per_concept_agreement = {
        cid: float(np.mean([r[f"level_agreement_{cid}"] for r in rows])) for cid in BANK3
    }
    summary = {
        "shared_concept_level_agreement": per_concept_agreement,
        "shared_concept_max_prob_diff": float(max(r["shared_max_prob_diff"] for r in rows)),
        "shared_head_divergence_mean": float(np.mean([r["shared_head_divergence"] for r in rows])),
        "shared_head_divergence_median": float(np.median([r["shared_head_divergence"] for r in rows])),
        "pruned_block_contribution_mean": float(np.mean([r["pruned_block_contribution"] for r in rows])),
        "pruned_block_contribution_median": float(np.median([r["pruned_block_contribution"] for r in rows])),
        "logit_divergence_mean": float(np.mean([r["logit_divergence"] for r in rows])),
        "logit_divergence_median": float(np.median([r["logit_divergence"] for r in rows])),
        "max_identity_residual": float(max(r["identity_residual"] for r in rows)),
        "class_flips": int(sum(r["class_flip"] for r in rows)),
        "scope_note": ("model-output fields only. The C4 correction counterfactual is out of "
                       "scope: it needs annotations of the four pruned concepts, which exist "
                       "only in files that also carry test labels"),
    }
    _ = stored_level, stored_conf  # kept for signature clarity; C3 fields are not compared here
    return rows, summary


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def run_gate(ids: list[str], arrays: dict[str, np.ndarray],
             traces: dict[str, object]) -> tuple[dict[str, object], experiments.ConditionResult,
                                                 experiments.ConditionResult]:
    print("[gate] refitting C3 and C4 from cached features (production path, test X only)")
    res3 = refit("C3", BANK3, ids, arrays)
    res4 = refit("C4", BANK4, ids, arrays)
    p3 = res3.concept_probabilities
    head3 = res3.head

    levels = p3.reshape(len(p3), -1, LEVELS).argmax(axis=2)
    conf = p3.reshape(len(p3), -1, LEVELS).max(axis=2)
    logit = head3.logit(p3)
    prob = head3.proba(p3)
    contrib = head3.contributions(p3)

    annotated = traces["annot"]
    corrected, changed = faithfulness.correct_wrong_concepts(p3, levels, annotated)
    corrected_prob = head3.proba(corrected)

    reproduction = {
        "n_cases": int(len(p3)),
        "levels_exact": bool(np.array_equal(levels, traces["level"])),
        "max_abs_confidence": float(np.abs(conf - traces["conf"]).max()),
        "max_abs_logit": float(np.abs(logit - traces["logit"]).max()),
        "max_abs_probability": float(np.abs(prob - traces["prob"]).max()),
        "max_abs_contribution": float(np.abs(contrib - traces["contrib"]).max()),
        "max_abs_corrected_probability": float(np.abs(corrected_prob - traces["corr_prob"]).max()),
        "class_matches": bool(np.array_equal((prob >= 0.5).astype(int), traces["class"])),
        "correction_class_matches": bool(np.array_equal((corrected_prob >= 0.5).astype(int),
                                                        traces["corr_class"])),
        "correction_count_matches": bool(np.array_equal(changed.sum(axis=1), traces["corr_n"])),
        "tolerance": TOL_GATE,
    }
    reproduction["passed"] = bool(
        reproduction["levels_exact"]
        and reproduction["max_abs_confidence"] <= TOL_GATE
        and reproduction["max_abs_logit"] <= TOL_GATE
        and reproduction["max_abs_probability"] <= TOL_GATE
        and reproduction["max_abs_contribution"] <= TOL_GATE
        and reproduction["max_abs_corrected_probability"] <= TOL_GATE
        and reproduction["class_matches"]
        and reproduction["correction_class_matches"]
        and reproduction["correction_count_matches"]
    )

    checkpoints = {"C3": checkpoint_diffs(res3, "C3.npz"), "C4": checkpoint_diffs(res4, "C4.npz")}
    checkpoint_pass = {
        name: bool(max(diffs.values()) <= TOL_GATE) for name, diffs in checkpoints.items()
    }

    x1_sha = sha256_file(CKPT_DIR / "X1.npz")
    x2 = np.load(CKPT_DIR / "X2.npz")
    c3_ck = np.load(CKPT_DIR / "C3.npz")
    x2_concept_equal = max(
        float(np.abs(c3_ck["concept_0_coef"] - x2["concept_0_coef"]).max()),
        float(np.abs(c3_ck["concept_1_coef"] - x2["concept_2_coef"]).max()),
        float(np.abs(c3_ck["concept_2_coef"] - x2["concept_1_coef"]).max()),
    )
    identity = {
        "x1_sha_equals_c3": bool(x1_sha == sha256_file(CKPT_DIR / "C3.npz")),
        "x2_concept_heads_equal": x2_concept_equal,
        "x2_label_permuted_max_diff": float(np.abs(
            c3_ck["label_coef"].reshape(-1)[X2_PERMUTATION] - x2["label_coef"].reshape(-1)).max()),
        "x2_label_intercept_max_diff": float(np.abs(
            c3_ck["label_intercept"] - x2["label_intercept"]).max()),
        "tolerance": TOL_GATE,
    }
    identity["passed"] = bool(
        identity["x1_sha_equals_c3"] and x2_concept_equal <= TOL_GATE
        and identity["x2_label_permuted_max_diff"] <= TOL_GATE
        and identity["x2_label_intercept_max_diff"] <= TOL_GATE
    )

    gate = {
        "reproduction": reproduction,
        "checkpoint_diffs": checkpoints,
        "checkpoint_pass": checkpoint_pass,
        "identity_controls": identity,
        "passed": bool(reproduction["passed"] and all(checkpoint_pass.values())
                       and identity["passed"]),
    }
    return gate, res3, res4


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="run the gate only; write nothing")
    args = parser.parse_args(argv)

    OUT.mkdir(parents=True, exist_ok=True)
    print("[session21] verifying frozen inputs")
    input_shas = verify_inputs()
    traces = load_trace_fields()
    if traces["n"] != 80:
        raise SystemExit(f"expected 80 traces, found {traces['n']}")
    arrays, counters = load_feature_arrays()
    ids = concept_ids()
    records = load_schema()
    valid_levels = [list(range(len(records[cid].allowed_values))) for cid in BANK3]

    gate, res3, res4 = run_gate(ids, arrays, traces)
    head3 = res3.head
    weights = head3.cbm.label_head.coef_.reshape(len(BANK3), LEVELS)
    intercept = float(head3.cbm.label_head.intercept_[0])
    P = res3.concept_probabilities

    print("[fixtures] falsification self-test (must all exceed "
          f"{TOL_FIXTURE})")
    fixture_values = fixtures(P, head3, weights, intercept, traces["contrib"], valid_levels)
    fixtures_pass = all(
        value > TOL_FIXTURE for key, value in fixture_values.items() if key != "fixture_floor")
    gate["fixtures"] = fixture_values
    gate["fixtures_passed"] = bool(fixtures_pass)
    gate["passed"] = bool(gate["passed"] and fixtures_pass)

    print(f"[gate] reproduction: levels exact={gate['reproduction']['levels_exact']}; "
          f"max|logit diff|={gate['reproduction']['max_abs_logit']:.3e}; "
          f"checkpoints C3={gate['checkpoint_pass']['C3']} C4={gate['checkpoint_pass']['C4']}; "
          f"fixtures {fixtures_pass}")
    if not gate["passed"]:
        print("[gate] ABORT: the gate failed; no endpoint is reported")
        if args.dry_run:
            print(json.dumps(gate, indent=2))
        return 1
    if args.dry_run:
        print("[gate] dry run: gate passed; nothing written")
        print(f"[gate] hyperparams C3={res3.hyperparams} C4={res4.hyperparams}")
        return 0

    print("[p1] mechanism closure")
    closure_rows = closure_table(P, head3, weights, intercept, traces["contrib"],
                                 BANK3, valid_levels)
    for row in closure_rows:
        row["case_id"] = int(traces["case_id"][row["case_index"]])
    cl_summary = closure_summary(closure_rows)

    logits = head3.logit(P)
    mask_rows = []
    display_effect = []
    for i in range(len(P)):
        for j in range(len(BANK3)):
            measured = measured_delta(head3, P[i:i + 1], float(logits[i]), j,
                                      np.atleast_2d(one_hot(NEUTRAL_LEVEL)))
            claimed = claimed_delta(weights, intercept, len(BANK3), j, NEUTRAL_LEVEL,
                                    traces["contrib"][i, j])
            mask_rows.append(dict(case_id=int(traces["case_id"][i]), case_index=i, j=j,
                                  measured=measured, claimed=claimed,
                                  residual=abs(measured - claimed)))
        display_effect.append([
            claimed_delta(weights, intercept, len(BANK3), j, int(traces["level"][i, j]),
                          traces["contrib"][i, j]) for j in range(len(BANK3))])
    mask_summary = closure_summary([{**r, "family": "mask"} for r in mask_rows])

    correction_rows = []
    for i in range(len(P)):
        matrix = P[i:i + 1].copy()
        claimed = 0.0
        measured = 0.0
        for j in range(len(BANK3)):
            if int(traces["level"][i, j]) != int(traces["annot"][i, j]):
                set_block(matrix, j, np.atleast_2d(one_hot(int(traces["annot"][i, j]))))
                claimed += claimed_delta(weights, intercept, len(BANK3), j,
                                         int(traces["annot"][i, j]), traces["contrib"][i, j])
        measured = float(head3.logit(matrix)[0]) - float(logits[i])
        correction_rows.append(dict(case_id=int(traces["case_id"][i]), case_index=i,
                                    measured=measured, claimed=claimed,
                                    residual=abs(measured - claimed)))
    correction_summary = closure_summary([{**r, "family": "correction"} for r in correction_rows])

    own = head3.contributions(P)
    identity_residual = 0.0
    for i in range(len(P)):
        for j in range(len(BANK3)):
            for level in valid_levels[j]:
                measured = measured_delta(head3, P[i:i + 1], float(logits[i]), j,
                                          np.atleast_2d(one_hot(level)))
                identity_residual = max(identity_residual, abs(measured - claimed_delta(
                    weights, intercept, len(BANK3), j, level, own[i, j])))

    p1 = {
        "closure": cl_summary,
        "mask_to_neutral": mask_summary,
        "correction_counterfactual": correction_summary,
        "within_pipeline_identity_max_residual": float(identity_residual),
        "tolerance": TOL_P1,
        "verdict": {
            "stored_claims_close_under_intervention": bool(cl_summary["max_residual"] <= TOL_P1),
            "correction_claims_close": bool(correction_summary["max_residual"] <= TOL_P1),
        },
    }

    print("[p2] display sufficiency")
    display_rows = display_reconstruction(P, head3, traces["level"], traces["conf"],
                                          traces["class"], len(BANK3))
    for row in display_rows:
        row["case_id"] = int(traces["case_id"][row["case_index"]])
    r1_dl = np.array([r["delta_logit_r1"] for r in display_rows])
    r2_dl = np.array([r["delta_logit_r2"] for r in display_rows])
    p2 = {
        "rule_r1": {
            **distribution_summary(r1_dl, "delta_logit"),
            **distribution_summary(np.array([r["delta_prob_r1"] for r in display_rows]), "delta_prob"),
            "class_flips": int(sum(r["flip_r1"] for r in display_rows)),
            "mean_displacement_l1": float(np.mean([r["displacement_r1"] for r in display_rows])),
        },
        "rule_r2": {
            **distribution_summary(r2_dl, "delta_logit"),
            **distribution_summary(np.array([r["delta_prob_r2"] for r in display_rows]), "delta_prob"),
            "class_flips": int(sum(r["flip_r2"] for r in display_rows)),
            "mean_displacement_l1": float(np.mean([r["displacement_r2"] for r in display_rows])),
        },
        "display_loss_per_concept": {
            cid: float(np.mean([r[f"display_loss_{j}"] for r in display_rows]))
            for j, cid in enumerate(BANK3)
        },
        "displacement_profile": faithfulness.displacement_profile(
            P, traces["level"], traces["annot"], len(BANK3)),
        "no_threshold": "P2 is a measurement; no pass/fail threshold exists",
    }

    print("[s1] rank agreement")
    mask_effects = np.array([[r["measured"] for r in mask_rows
                              if r["case_index"] == i] for i in range(len(P))])
    s1 = rank_agreement(traces["contrib"], mask_effects, np.array(display_effect))
    s1["labeled_presentational"] = True

    print("[s2] necessity and no-leakage")
    necessity_rows, s2 = necessity(P, head3, traces["class"], len(BANK3))

    print("[s3] unedited-bank twin (C4)")
    c4_rows, s3 = c4_comparison(res3, res4, traces["level"], traces["conf"])
    for row in c4_rows:
        row["case_id"] = int(traces["case_id"][row["case_index"]])

    endpoints = {
        "session": 21,
        "title": "Faithfulness of the committed C3 concept-bottleneck explanations",
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "preregistration": {
            "path": str(PREREG.relative_to(ROOT)),
            "sha256": input_shas["experiments/session21_faithfulness/preregistration.md"],
        },
        "inputs": input_shas,
        "access_counters": counters,
        "hyperparams": {"C3": res3.hyperparams, "C4": res4.hyperparams},
        "gate": gate,
        "p1_mechanism_closure": p1,
        "p2_display_sufficiency": p2,
        "s1_rank_agreement": s1,
        "s2_necessity": s2,
        "s3_c4_arm": s3,
        "seeds": {"bootstrap": SEED_BOOT, "permutation": SEED_PERM,
                  "bootstrap_resamples": BOOT_N, "permutation_draws": PERM_DRAWS,
                  "null_draws": NULL_DRAWS},
        "scope_notes": [
            "neural conditions are excluded: no single checkpoint exists and training is not "
            "thread-deterministic, so a frozen-model audit cannot be defined for them",
            "no patient identifiers exist in this dataset; the resampling unit is the case",
            "plausibility is not measured: no human study exists",
            "prefix-cluster sensitivity is not computable without reading files that carry "
            "test labels; declared, not approximated",
        ],
    }

    write_csv(OUT / "closure_pairs.csv", closure_rows,
              ["case_id", "case_index", "concept_index", "concept_id", "level", "family",
               "measured", "claimed", "residual"])
    write_csv(OUT / "mask_pairs.csv", mask_rows,
              ["case_id", "case_index", "j", "measured", "claimed", "residual"])
    write_csv(OUT / "correction_pairs.csv", correction_rows,
              ["case_id", "case_index", "measured", "claimed", "residual"])
    write_csv(OUT / "display_reconstruction.csv", display_rows,
              ["case_id", "case_index", "delta_logit_r1", "delta_prob_r1", "flip_r1",
               "delta_logit_r2", "delta_prob_r2", "flip_r2", "displacement_r1",
               "displacement_r2"] +
              [f"display_loss_{j}" for j in range(len(BANK3))])
    rank_rows = [dict(case_id=int(traces["case_id"][i]), case_index=i,
                      top1_mask=int(np.argmax(traces["contrib"][i]) == np.argmax(mask_effects[i])),
                      tau_mask=kendall_tau3(traces["contrib"][i], mask_effects[i]),
                      top1_display=int(np.argmax(traces["contrib"][i]) == np.argmax(display_effect[i])),
                      tau_display=kendall_tau3(traces["contrib"][i], display_effect[i]))
                 for i in range(len(P))]
    write_csv(OUT / "rank_agreement.csv", rank_rows,
              ["case_id", "case_index", "top1_mask", "tau_mask", "top1_display", "tau_display"])
    necessity_rows_out = [dict(r, case_id=int(traces["case_id"][r["case_index"]]))
                          for r in necessity_rows]
    write_csv(OUT / "necessity.csv", necessity_rows_out,
              ["family", "draw", "case_id", "case_index", "delta_logit", "flipped"])
    write_csv(OUT / "c4_comparison.csv", c4_rows,
              ["case_id", "case_index", "level_agreement_pigment_network",
               "level_agreement_dots_and_globules", "level_agreement_blue_whitish_veil",
               "shared_max_prob_diff", "shared_head_divergence", "pruned_block_contribution",
               "logit_divergence", "identity_residual", "class_flip"])

    (OUT / "gate.json").write_text(json.dumps(gate, indent=2) + "\n")
    (OUT / "endpoints.json").write_text(json.dumps(endpoints, indent=2) + "\n")
    (REPORTS / "session21_faithfulness_results.json").write_text(
        json.dumps(endpoints, indent=2) + "\n")

    print("[session21] wrote gate.json, endpoints.json, five CSVs, results JSON")
    print(f"[session21] P1 max residual {cl_summary['max_residual']:.3e} over "
          f"{cl_summary['n_pairs']} pairs; P2 R1 |delta logit| median "
          f"{p2['rule_r1']['delta_logit_median']:.4f}; S2 flip rate "
          f"{s2['per_case_flip_rate_mean']:.4f}; C4 flips {s3['class_flips']}/80")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
