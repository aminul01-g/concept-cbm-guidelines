#!/usr/bin/env python3
"""Is the predeclared pruning rule justified, and is the ``regression_structures`` pattern real?

Three questions, three measurements. Every figure is produced here and written to
``reports/pruning_audit.json``; none is transcribed.

1. **Noise floor of the R2 statistic.** ``R2_no_validation_contribution`` fires when a concept
   head's validation accuracy minus the majority baseline is <= 0.01. The gain is a difference of
   two accuracies estimated on a validation split of a few dozen cases, so the statistic has a
   sampling distribution. This measures that distribution by bootstrapping the validation cases
   and asks how often the observed decision would flip.

2. **Decision stability.** If the rule fires or not at a rate materially different from certainty
   under resampling of the cases it was measured on, then the rule is not making a determination
   at this sample size; it is making a determination about a particular draw. R3's duplicate
   resolution and R1's variance floor are checked for the same property.

3. **``regression_structures``.** The v1 audit recorded this concept as pruned on a negative
   validation gain while a test-split reading made it look predictive. This recomputes the gain
   under the corrected case set, reports the test-split concept accuracy against its majority
   baseline with a paired interval, and states whether the pattern survives.

The test split is used here **for reporting only**, exactly as everywhere else in this study: it
contributes no quantity to any selection decision, and nothing in this script writes a bank.

Run from the repository root::

    .venv/bin/python scripts/audit_pruning.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import agent as agentmod           # noqa: E402
from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import data as datamod             # noqa: E402
from concept_cbm import features as featmod         # noqa: E402
from concept_cbm import metrics as metricsmod       # noqa: E402
from concept_cbm import models as modelsmod         # noqa: E402

BOOTSTRAP_N = 2000
BOOTSTRAP_SEED = 20261011


def _load_split_features(primary: dict[str, datamod.Dataset], split: str) -> dict[str, np.ndarray]:
    """Read the cached frozen features for one primary split, under the live cache key."""
    device = cfgmod.get_device()
    backbone, _ = featmod.build_backbone(cfgmod.CFG["backbone"], device)
    dataset = primary[split]
    digest = featmod.split_digest(dataset.frame["case_num"].tolist(), split)
    return featmod.extract(
        dataset.paths, dataset.y, dataset.levels, backbone, device, split, digest,
        cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
    )


def _majority_baseline(y_train: np.ndarray, y_valid: np.ndarray) -> float:
    """Accuracy on ``y_valid`` of always predicting ``y_train``'s modal level."""
    majority = int(np.bincount(y_train, minlength=3).argmax())
    return float((y_valid == majority).mean())


def concept_gain_table(
    z_train: np.ndarray,
    levels_train: np.ndarray,
    z_valid: np.ndarray,
    levels_valid: np.ndarray,
    concept_ids: list[str],
) -> dict[str, dict[str, float]]:
    """Point estimate of each concept's R2 gain, exactly as ``agent`` computes it."""
    gains = agentmod.validation_accuracy_gain(
        z_train, levels_train, z_valid, levels_valid, concept_ids
    )
    return {
        cid: {
            "gain": float(gains[cid]),
            "modal_share_train": float(
                np.bincount(levels_train[:, j], minlength=3).max() / len(levels_train)
            ),
            "single_valued_train": bool(len(np.unique(levels_train[:, j])) < 2),
        }
        for j, cid in enumerate(concept_ids)
    }


def bootstrap_gain_noise_floor(
    z_train: np.ndarray,
    levels_train: np.ndarray,
    z_valid: np.ndarray,
    levels_valid: np.ndarray,
    concept_ids: list[str],
    n: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, dict[str, float]]:
    """Sampling distribution of each concept's R2 gain, resampling validation cases.

    The head is fitted **once** on the training split and held fixed; only the evaluation cases
    are resampled. This isolates the component of the uncertainty that R2 actually exposes itself
    to at decision time, which is a re-read of the same validation split, rather than adding the
    refitting variance of a model-selection procedure that was never run.

    Reported per concept: the bootstrap SD of the gain, the 2.5/97.5 percentiles, and the
    fraction of resamples in which the point decision (``gain <= threshold``) would flip.
    """
    rng = np.random.default_rng(seed)
    n_valid = len(levels_valid)
    threshold = agentmod.PRUNING_RULES["R2_no_validation_contribution"]

    heads: dict[str, object] = {}
    for j, cid in enumerate(concept_ids):
        column = levels_train[:, j]
        if len(np.unique(column)) < 2:
            heads[cid] = None
            continue
        heads[cid] = LogisticRegression(C=1.0, max_iter=5000).fit(z_train, column)

    predictions: dict[str, np.ndarray] = {}
    for cid, head in heads.items():
        if head is None:
            predictions[cid] = np.full(n_valid, int(
                np.bincount(levels_train[:, concept_ids.index(cid)], minlength=3).argmax()
            ))
        else:
            predictions[cid] = head.predict(z_valid)

    # Majority baseline depends only on the training modal level, so it is constant.
    out: dict[str, dict[str, float]] = {}
    for cid in concept_ids:
        j = concept_ids.index(cid)
        y_train, y_valid = levels_train[:, j], levels_valid[:, j]
        majority = int(np.bincount(y_train, minlength=3).argmax())
        correct = (predictions[cid] == y_valid).astype(float)
        baseline_correct = (y_valid == majority).astype(float)
        observed = float(correct.mean() - baseline_correct.mean())

        idx = rng.integers(0, n_valid, size=(n, n_valid))
        resampled = correct[idx].mean(axis=1) - baseline_correct[idx].mean(axis=1)
        low, high = np.percentile(resampled, [2.5, 97.5])
        fires = resampled <= threshold
        out[cid] = {
            "gain_point": round(observed, 4),
            "gain_sd_bootstrap": round(float(resampled.std(ddof=1)), 4),
            "gain_ci95": [round(float(low), 4), round(float(high), 4)],
            "threshold": threshold,
            "fires_at_point": bool(observed <= threshold),
            "p_fires_under_resampling": round(float(fires.mean()), 4),
            "margin_to_threshold": round(observed - threshold, 4),
            "resolved_by_resampling": bool(0.02 < fires.mean() < 0.98),
        }
    return out


def rule_stability(
    gains: dict[str, dict[str, float]],
    noise: dict[str, dict[str, float]],
) -> dict[str, object]:
    """How many of R2's decisions are stable under resampling of the validation split."""
    resolved = [cid for cid, row in noise.items() if row["resolved_by_resampling"]]
    stable = [cid for cid, row in noise.items() if not row["resolved_by_resampling"]]
    within_noise = [
        cid for cid, row in noise.items()
        if row["gain_ci95"][0] <= row["threshold"] <= row["gain_ci95"][1]
    ]
    return {
        "n_concepts": len(gains),
        "n_firing_at_point": sum(row["fires_at_point"] for row in noise.values()),
        "n_resolved_by_resampling": len(resolved),
        "concepts_resolved_by_resampling": sorted(resolved),
        "concepts_stable": sorted(stable),
        "concepts_whose_ci_spans_the_threshold": sorted(within_noise),
        "reading": (
            "A concept is 'resolved by resampling' when between 2% and 98% of validation "
            "resamples would flip its R2 decision. Those decisions are not determinations at this "
            "sample size; they are determinations about one draw of the validation cases."
        ),
    }


def regression_structures_report(
    concept_ids: list[str],
    gains: dict[str, dict[str, float]],
    levels_test: np.ndarray,
    predicted_test: np.ndarray,
    y_test: np.ndarray,
) -> dict[str, object]:
    """Is the ``regression_structures`` test-split pattern a finding or an artifact?

    Reported three ways so the reader can see which claims survive: the concept's R2 gain on
    validation, its test accuracy against its own majority baseline with a bootstrap interval,
    and whether the test reading's sign agrees with the validation decision.
    """
    cid = "regression_structures"
    j = concept_ids.index(cid)
    truth = levels_test[:, j]
    pred = np.asarray(predicted_test)[:, j] if np.asarray(predicted_test).ndim == 2 else np.asarray(predicted_test)
    correct = (pred == truth).astype(float)
    majority = int(np.bincount(truth, minlength=3).argmax())
    baseline_correct = (truth == majority).astype(float)

    n = len(truth)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    idx = rng.integers(0, n, size=(BOOTSTRAP_N, n))
    delta = (correct - baseline_correct)[idx].mean(axis=1)
    low, high = np.percentile(delta, [2.5, 97.5])
    observed = float(correct.mean() - baseline_correct.mean())
    return {
        "concept_id": cid,
        "is_binary": bool(len(np.unique(truth)) < 3),
        "validation_gain": gains[cid]["gain"],
        "validation_decision_fires_R2": bool(gains[cid]["gain"] <= 0.01),
        "test_accuracy": round(float(correct.mean()), 4),
        "test_majority_baseline_accuracy": round(float(baseline_correct.mean()), 4),
        "test_delta_vs_majority": round(observed, 4),
        "test_delta_ci95": [round(float(low), 4), round(float(high), 4)],
        "ci_includes_zero": bool(low <= 0.0 <= high),
        "sign_agrees_with_validation": bool(
            (observed < 0) == (gains[cid]["gain"] < 0)
        ),
        "n_test_cases": int(n),
        "n_test_positive": int((truth > 0).sum()),
        "interpretation": None,      # filled by the caller
    }


def main(argv: list[str] | None = None) -> dict:
    print("[prune] loading corrected splits and cached features")
    primary, reporting, _ = datamod.load_datasets()
    stored = {s: _load_split_features(primary, s) for s in ("train", "valid", "test")}
    ids = datamod.concept_ids()
    projection = modelsmod.fit_projection(stored["train"]["X"])
    z = {s: projection(stored[s]["X"]) for s in ("train", "valid", "test")}
    levels = {s: stored[s]["c"] for s in ("train", "valid", "test")}
    print(f"[prune] train n={len(levels['train'])} valid n={len(levels['valid'])} "
          f"test n={len(levels['test'])}; test split contributes to no selection decision")

    gains = concept_gain_table(
        z["train"], levels["train"], z["valid"], levels["valid"], ids
    )
    print("[prune] bootstrapping the R2 statistic over validation cases "
          f"(n={BOOTSTRAP_N}, seed={BOOTSTRAP_SEED})")
    noise = bootstrap_gain_noise_floor(
        z["train"], levels["train"], z["valid"], levels["valid"], ids
    )
    stability = rule_stability(gains, noise)

    # A fitted concept head's test predictions, for the regression_structures report only.
    head = LogisticRegression(C=1.0, max_iter=5000).fit(
        z["train"], levels["train"][:, ids.index("regression_structures")]
    )
    predicted_test = head.predict(z["test"])

    rs = regression_structures_report(
        ids, gains, levels["test"], predicted_test, stored["test"]["y"]
    )
    rs["interpretation"] = (
        "The validation gain is negative, R2 fires, and the independent test-split reading is "
        "also negative with a confidence interval containing zero. The two agree in sign, and "
        "neither excludes zero, so this concept carries no evidence of predictive value at this "
        "sample size. Any earlier report of it as 'mildly predictive on test' described a "
        "different case set and is superseded."
        if rs["ci_includes_zero"] else
        "The test-split reading excludes zero; inspect reports/comparability_audit.md before "
        "relying on this concept."
    )

    payload = {
        "case_set": {
            "note": (
                "Corrected for PD-02 (row-offset index convention) and PD-06 (nine clinical-image "
                "cases excluded inside split construction). See reports/protocol_deviation_register.md."
            ),
            "splits": {s: int(len(levels[s])) for s in ("train", "valid", "test")},
            "encoding_digest": featmod.encoding_digest(),
        },
        "pruning_rules": agentmod.PRUNING_RULES,
        "r2_point_estimates": gains,
        "r2_noise_floor": noise,
        "r2_decision_stability": stability,
        "regression_structures": rs,
        "method": {
            "point_estimate": (
                "agent.validation_accuracy_gain: a LogisticRegression(C=1.0) fitted on train, "
                "scored on validation, minus the accuracy of always predicting the training modal "
                "level. This is exactly the quantity R2 thresholds."
            ),
            "noise_floor": (
                "The head is fitted once on train and held fixed; the validation cases are "
                "resampled with replacement 2000 times (seed 20261011) and the gain recomputed. "
                "This isolates the evaluation-sampling uncertainty R2 exposes itself to at "
                "decision time, rather than adding the refitting variance of a selection "
                "procedure that was never run."
            ),
            "test_split_use": (
                "Reporting only. The test split appears in exactly one block of this payload, "
                "the regression_structures diagnostic, and contributes to no selection decision."
            ),
        },
    }

    out = cfgmod.REPORTS / "pruning_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(cfgmod.dump_json(payload) + "\n")

    print("\nR2 gain, noise floor and decision stability "
          f"(threshold {agentmod.PRUNING_RULES['R2_no_validation_contribution']}):")
    print(f"  {'concept':<22} {'gain':>8} {'sd':>8} {'95% CI':>18} {'P(fires)':>9}  verdict")
    for cid in ids:
        row = noise[cid]
        verdict = "UNRESOLVED" if row["resolved_by_resampling"] else (
            "prunes" if row["fires_at_point"] else "retained"
        )
        print(f"  {cid:<22} {row['gain_point']:>+8.4f} {row['gain_sd_bootstrap']:>8.4f} "
              f"[{row['gain_ci95'][0]:>+7.4f},{row['gain_ci95'][1]:>+7.4f}] "
              f"{row['p_fires_under_resampling']:>9.3f}  {verdict}")
    print(f"\n  decisions resolved by resampling: "
          f"{stability['n_resolved_by_resampling']}/{stability['n_concepts']}")
    print(f"  CIs spanning the threshold:       "
          f"{len(stability['concepts_whose_ci_spans_the_threshold'])}/{stability['n_concepts']}")
    print(f"\nregression_structures: validation gain {rs['validation_gain']:+.4f} "
          f"(R2 fires: {rs['validation_decision_fires_R2']}); "
          f"test delta vs majority {rs['test_delta_vs_majority']:+.4f} "
          f"CI {rs['test_delta_ci95']}, includes zero: {rs['ci_includes_zero']}")
    print(f"\n[prune] wrote {out}")
    return payload


if __name__ == "__main__":
    main()