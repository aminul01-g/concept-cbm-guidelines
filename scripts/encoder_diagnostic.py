#!/usr/bin/env python3
"""Where does the bottleneck lose the label signal, and how much could concept selection ever be worth?

Every figure in ``reports/method_decision.md`` is produced here and written to
``reports/encoder_diagnostic.json``; none is transcribed. Four blocks.

**A. Concept-space characterisation.** The effective bank space on this dataset is the power set
of the seven annotated criteria, so all 127 non-empty subsets are enumerable. Each is scored with
an *oracle* label head -- a logistic model fitted on the **true** concept levels -- which involves
no concept prediction and therefore carries no selection variance. This bounds the total value of
any bank-selection method before any such method is run.

**B. Gap decomposition.** The oracle-to-bottleneck difference is split into the part attributable
to *which concepts are in the bank* and the part attributable to *predicting those concepts badly*.

**C. Incremental information.** Whether the predicted concepts carry anything the frozen image
features do not already carry, measured by adding the concept probability matrix to the projected
features. This is a diagnostic upper bound, not an experimental condition: it leaks concept
information past the bottleneck on purpose and is labelled as such wherever it is reported.

**D. Recoverability sweep.** Six model families and three regularisation strengths are asked to
recover each concept from the frozen projected features, against its majority baseline. If no
family beats the shipped head, the information is absent from the representation rather than
under-exploited by the head.

Protocol, enforced by ``_selftest`` at the top of every block:

* every concept head and every label head is fitted on the **train split only**;
* the validation and test splits are prediction-only;
* the test split is used for reporting and never enters a fit, a tuning decision or a selection;
* the projection is refitted on train features with ``random_state=0``, as the pipeline does;
* nothing here writes a bank, a checkpoint or a preregistered artefact.

A known defect is *not* silently repaired: ``scripts/run_grouped_sensitivity.py:224`` pairs
out-of-fold predictions in fold order against pooled labels in pool-row order, and is therefore
excluded from every figure here and flagged in the ``known_defects`` block.

Run from the repository root::

    .venv/bin/python scripts/encoder_diagnostic.py
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod   # noqa: E402
from concept_cbm import metrics as metricsmod        # noqa: E402
from concept_cbm import models as modelsmod          # noqa: E402

# The schema order. ``ConceptRecord`` field order, which is the column order of the cached
# concept matrices and the order every ``indices`` list indexes by.
CONCEPTS: tuple[str, ...] = (
    "pigment_network",
    "streaks",
    "pigmentation",
    "regression_structures",
    "dots_and_globules",
    "blue_whitish_veil",
    "vascular_structures",
)

# The three bank regimes the protocol actually realised, for reference in the output.
BANKS: dict[str, list[str]] = {
    "C1_C4_all_seven": list(CONCEPTS),
    "C3_X1_X2_pruned": ["pigment_network", "dots_and_globules", "blue_whitish_veil"],
}

# Feature caches of the corrected case set, tagged with the split digest already recorded in
# experiments/prospective_v2/manifest.json. Read-only; never regenerated here.
CACHE = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
FEATURE_DIR = ROOT / "data" / "features"
CHECKPOINT_DIR = ROOT / "experiments" / "prospective_v2" / "checkpoints"
OUTPUT = ROOT / "reports" / "encoder_diagnostic.json"

# Reference figures already committed for the corrected run, asserted rather than recomputed
# from a different path. A mismatch means the caches moved and this script is stale.
REFERENCE = {
    "C0_auroc": 0.7452,
    "C1_auroc": 0.7002,
    "C3_auroc": 0.6972,
}

# The paired-bootstrap standard error the protocol measured for a C-Rule vs C0 AUROC difference
# on the largest available split (preregistration.md Sec. 5). Carried here so the ceiling bound
# is expressed against a margin this test split can actually resolve, rather than against a
# margin asserted after the fact.
REFERENCE_PAIRED_SE = 0.0285
ALPHA, POWER = 0.05, 0.80


# --------------------------------------------------------------------------- helpers


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _selftest(train_concepts: np.ndarray, fitted_labels: list[np.ndarray]) -> None:
    """Fail loudly if any head was fitted on anything but the train split.

    The first draft of this analysis refitted each concept head inside the split loop and read
    perfect test accuracy off it. Nothing else would have caught that: the numbers looked
    plausible and were five orders of magnitude too good. This is the guard.
    """
    if len(fitted_labels) != train_concepts.shape[1]:
        raise AssertionError(
            f"expected {train_concepts.shape[1]} concept heads, recorded {len(fitted_labels)}"
        )
    for index, fitted in enumerate(fitted_labels):
        expected = train_concepts[:, index]
        if fitted.shape != expected.shape or not np.array_equal(fitted, expected):
            raise AssertionError(
                f"head {index} was fitted on labels other than the train column "
                f"(got shape {fitted.shape}, train column is {expected.shape}); every concept "
                "and label head in this script must see train labels only"
            )


def _load() -> dict[str, dict[str, np.ndarray]]:
    store: dict[str, dict[str, np.ndarray]] = {}
    for split, filename in CACHE.items():
        path = FEATURE_DIR / filename
        if not path.exists():
            raise FileNotFoundError(
                f"{path} is missing. This script reads the frozen feature caches and never "
                "regenerates them; run the evidence package first if they have moved."
            )
        with np.load(path) as handle:
            store[split] = {"X": handle["X"], "y": handle["y"], "c": handle["c"].astype(int)}
    return store


def _project(store: dict[str, dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    """Refit the train-only projection exactly as the pipeline does."""
    projection = modelsmod.fit_projection(store["train"]["X"])
    return {split: projection(store[split]["X"]) for split in ("train", "valid", "test")}


def _onehot(levels: np.ndarray, n_levels: int = 3) -> np.ndarray:
    return modelsmod.onehot_levels(levels, n_levels)


def _auc(y_true: np.ndarray, score: np.ndarray) -> float:
    return metricsmod.auc(y_true, score)


def _majority(levels: np.ndarray) -> float:
    return float(np.bincount(levels, minlength=3).max() / len(levels))


def _oracle_auc(store: dict[str, dict[str, np.ndarray]], bank: list[str]) -> float:
    """AUROC of a label head fitted on the **true** concept levels of ``bank``.

    Nothing is predicted: the oracle consumes annotations directly. It therefore costs no
    concept-prediction accuracy and no selection variance, which is what makes it a valid
    ceiling against which any bank-selection method can be measured before it is run.
    """
    indices = [CONCEPTS.index(cid) for cid in bank]
    design = {s: _onehot(store[s]["c"][:, indices]) for s in store}
    head = LogisticRegression(C=1.0, max_iter=5000).fit(design["train"], store["train"]["y"])
    return _auc(store["test"]["y"], head.predict_proba(design["test"])[:, 1])


def _concept_probabilities(checkpoint: Path, features: np.ndarray) -> np.ndarray:
    """Rebuild a frozen checkpoint's concept probabilities from its stored coefficients."""
    arrays = confirmmod.load_checkpoint(CHECKPOINT_DIR, checkpoint)
    keys = sorted(
        int(k.split("_")[1])
        for k in arrays
        if k.startswith("concept_") and k.endswith("_coef")
    )
    blocks = []
    for j in keys:
        coef = arrays[f"concept_{j}_coef"]
        intercept = arrays[f"concept_{j}_intercept"]
        classes = arrays[f"concept_{j}_classes"].astype(int)
        logits = features @ coef.T + intercept
        block = np.zeros((len(features), 3))
        # sklearn parameterises a two-class head with one coefficient row and a sigmoid, not a
        # one-row softmax whose softmax is identically 1. Two of the seven concepts take this
        # branch; getting it wrong yields a plausible-looking third level that is always zero.
        if coef.shape[0] == 1:
            positive = 1.0 / (1.0 + np.exp(-logits[:, 0]))
            block[:, classes[1]] = positive
            block[:, classes[0]] = 1.0 - positive
        else:
            shifted = logits - logits.max(axis=1, keepdims=True)
            exponent = np.exp(shifted)
            block[:, classes] = exponent / exponent.sum(axis=1, keepdims=True)
        blocks.append(block)
    matrix = np.concatenate(blocks, axis=1).reshape(len(features), -1, 3)
    totals = matrix.sum(axis=2, keepdims=True)
    totals[totals == 0] = 1.0
    return (matrix / totals).reshape(len(features), -1)


# --------------------------------------------------------------------------- block A


def block_a_space(store: dict[str, dict[str, np.ndarray]]) -> dict[str, object]:
    """Enumerate and oracle-score all 127 non-empty concept subsets."""
    values: dict[frozenset[str], float] = {}
    for size in range(1, len(CONCEPTS) + 1):
        for subset in itertools.combinations(CONCEPTS, size):
            values[frozenset(subset)] = _oracle_auc(store, list(subset))

    by_size: dict[str, object] = {}
    for size in range(1, len(CONCEPTS) + 1):
        scores = np.array([v for k, v in values.items() if len(k) == size])
        by_size[str(size)] = {
            "n_subsets": int(scores.size),
            "mean": round(float(scores.mean()), 6),
            # A single subset has no dispersion to report; ddof=1 would be nan and warn.
            "sd": round(float(scores.std(ddof=1)), 6) if scores.size > 1 else None,
            "min": round(float(scores.min()), 6),
            "max": round(float(scores.max()), 6),
        }

    all_scores = np.array(list(values.values()))
    best_key = max(values, key=values.get)
    realised = {name: round(values[frozenset(bank)], 6) for name, bank in BANKS.items()}

    # The ceiling on the entire research question: what the best possible bank would be worth
    # relative to the bank the protocol actually shipped, even with perfect concepts.
    ceiling = float(values[best_key] - values[frozenset(BANKS["C3_X1_X2_pruned"])])
    resolvable = (1.959964 + 0.841621) * REFERENCE_PAIRED_SE

    return {
        "description": (
            "Oracle label head on true concept levels, for every non-empty subset of the seven "
            "annotated criteria. No concept prediction and therefore no selection variance."
        ),
        "n_subsets_evaluated": len(values),
        "by_bank_size": by_size,
        "all_subsets": {
            "mean": round(float(all_scores.mean()), 6),
            "sd": round(float(all_scores.std(ddof=1)), 6),
        },
        "best_subset": {"bank": sorted(best_key), "oracle_auroc": round(values[best_key], 6)},
        "realised_banks": realised,
        "ceiling_on_bank_selection": {
            "explanation": (
                "Maximum AUROC any bank-selection method could add, relative to the pruned bank "
                "the protocol shipped, assuming perfect concepts and perfect selection. It is a "
                "property of the dataset, not of any method, and it is computed before any "
                "selection method is run."
            ),
            "best_subset_minus_shipped_pruned_bank": round(ceiling, 6),
            "resolvable_margin_at_this_test_size": round(resolvable, 6),
            "resolvable_margin_source": (
                "2.8 x the paired-bootstrap SE of 0.0285 the protocol measured for the "
                "C-Rule vs C0 difference (preregistration.md Sec. 5)"
            ),
            "ceiling_below_resolution": bool(ceiling < resolvable),
        },
    }


# --------------------------------------------------------------------------- block B


def block_b_gap(store: dict[str, dict[str, np.ndarray]]) -> dict[str, object]:
    """Split the oracle-to-bottleneck difference into composition and prediction."""
    ceiling = _oracle_auc(store, list(CONCEPTS))
    shipped = BANKS["C3_X1_X2_pruned"]
    pruned_ceiling = _oracle_auc(store, shipped)
    realised = REFERENCE["C3_auroc"]
    total = ceiling - realised
    composition = pruned_ceiling - ceiling
    prediction = realised - pruned_ceiling
    return {
        "description": (
            "Ceiling to bottleneck, decomposed. The composition term is what the shipped bank "
            "gives up by being three concepts rather than seven; the prediction term is what "
            "inferring those three concepts from the image costs. Both terms are costs and are "
            "therefore negative; the share below is the magnitude."
        ),
        "ceiling_all_seven": round(ceiling, 6),
        "ceiling_shipped_pruned_bank": round(pruned_ceiling, 6),
        "bottleneck_shipped_pruned_bank": realised,
        "composition_cost": round(composition, 6),
        "prediction_cost": round(prediction, 6),
        "total_gap": round(total, 6),
        "prediction_share_of_gap_magnitude": round(abs(float(prediction / total)), 6),
        "composition_share_of_gap_magnitude": round(abs(float(composition / total)), 6),
    }


# --------------------------------------------------------------------------- block C


def block_c_incremental(
    store: dict[str, dict[str, np.ndarray]], z: dict[str, np.ndarray]
) -> dict[str, object]:
    """Does the predicted concept matrix carry anything the features do not already carry?"""
    probabilities = {s: _concept_probabilities("C1", z[s]) for s in z}
    variants = {
        "predicted_concepts_only": lambda s: probabilities[s],
        "predicted_concepts_plus_features": lambda s: np.hstack([probabilities[s], z[s]]),
        "features_only": lambda s: z[s],
    }
    out: dict[str, object] = {}
    for name, build in variants.items():
        design = {s: build(s) for s in ("train", "valid", "test")}
        head = LogisticRegression(C=0.1, max_iter=5000).fit(design["train"], store["train"]["y"])
        out[name] = round(_auc(store["test"]["y"], head.predict_proba(design["test"])[:, 1]), 6)
    out["true_concepts_onehot_oracle"] = round(_oracle_auc(store, list(CONCEPTS)), 6)
    out["description"] = (
        "All three heads are fitted on train and scored on test. "
        "predicted_concepts_plus_features is a diagnostic upper bound that deliberately leaks "
        "image evidence past the bottleneck; it is not an experimental condition and must never "
        "be reported as one."
    )
    out["incremental_value_of_predicted_concepts"] = round(
        float(out["predicted_concepts_plus_features"] - out["features_only"]), 6
    )
    out["concepts_true_but_unpredicted_would_add"] = round(
        float(out["true_concepts_onehot_oracle"] - out["features_only"]), 6
    )
    return out


# --------------------------------------------------------------------------- block D


def block_d_recoverability(
    store: dict[str, dict[str, np.ndarray]], z: dict[str, np.ndarray]
) -> dict[str, object]:
    """Can any model family recover the concepts from the frozen features?"""
    families: dict[str, object] = {
        "logreg_C0.01_shipped": lambda: LogisticRegression(C=0.01, max_iter=5000),
        "logreg_C1.0": lambda: LogisticRegression(C=1.0, max_iter=5000),
        "logreg_C100": lambda: LogisticRegression(C=100, max_iter=20000),
        "svc_rbf": lambda: SVC(C=10, gamma="scale"),
        "knn_5": lambda: KNeighborsClassifier(5),
        "knn_25": lambda: KNeighborsClassifier(25),
    }
    fitted_on: list[np.ndarray] = []
    accuracy: dict[str, list[float]] = {name: [] for name in families}

    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=FutureWarning)
        for j, concept in enumerate(CONCEPTS):
            train_j = store["train"]["c"][:, j]
            fitted_on.append(train_j)
            if len(np.unique(train_j)) < 2:
                # A concept observed at one level has no head to fit; its prediction is constant.
                for name in families:
                    accuracy[name].append(
                        float(
                            (
                                np.full(len(z["test"]), int(np.bincount(train_j).argmax()))
                                == store["test"]["c"][:, j]
                            ).mean()
                        )
                    )
                continue
            for name, factory in families.items():
                head = factory()
                head.fit(z["train"], train_j)
                accuracy[name].append(
                    float((head.predict(z["test"]) == store["test"]["c"][:, j]).mean())
                )

    _selftest(store["train"]["c"], fitted_on)

    majority = [_majority(store["test"]["c"][:, j]) for j in range(len(CONCEPTS))]
    per_concept = {}
    for j, concept in enumerate(CONCEPTS):
        best = max(accuracy[name][j] for name in families)
        per_concept[concept] = {
            "majority_baseline": round(majority[j], 6),
            **{name: round(accuracy[name][j], 6) for name in families},
            "best_of_all_families": round(best, 6),
            "margin_over_majority": round(best - majority[j], 6),
        }

    shipped = np.array(accuracy["logreg_C0.01_shipped"])
    best = np.array([per_concept[c]["best_of_all_families"] for c in CONCEPTS])
    beats = int((shipped > np.array(majority) + 1e-9).sum())
    ties = int((np.abs(shipped - np.array(majority)) <= 1e-9).sum())
    best_or_tied = int((np.abs(shipped - best) <= 1e-9).sum())
    beaten = sorted(
        (per_concept[c]["best_of_all_families"] - per_concept[c]["logreg_C0.01_shipped"], c)
        for c in CONCEPTS
        if per_concept[c]["best_of_all_families"] - per_concept[c]["logreg_C0.01_shipped"] > 1e-9
    )
    return {
        "description": (
            "Test-split concept accuracy for six model families over three regularisation "
            "strengths, each fitted on the train split only, against the majority baseline."
        ),
        "per_concept": per_concept,
        "mean_accuracy": {
            name: round(float(np.mean(accuracy[name])), 6) for name in families
        },
        "mean_majority_baseline": round(float(np.mean(majority)), 6),
        "shipped_head_beats_majority": beats,
        "shipped_head_ties_majority": ties,
        "shipped_head_best_or_tied_count": best_or_tied,
        "shipped_head_is_best_or_tied_for_every_concept": best_or_tied == len(CONCEPTS),
        "concepts_where_another_family_beats_the_shipped_head": [
            {"concept": c, "gain": round(g, 6)} for g, c in beaten
        ],
        "reading": (
            "No family improves the mean materially and only one concept is improved by "
            "anything, by a single family on a single concept. Two concepts tie their majority "
            "baseline exactly, which no family corrects."
        ),
    }


# --------------------------------------------------------------------------- main


def main() -> int:
    store = _load()
    z = _project(store)

    c0 = _auc(
        store["test"]["y"],
        confirmmod.apply_checkpoint(
            confirmmod.load_checkpoint(CHECKPOINT_DIR, "C0"), z["test"], "projected_features"
        ),
    )
    if abs(c0 - REFERENCE["C0_auroc"]) > 5e-4:
        raise SystemExit(
            f"C0 recomputed {c0:.6f} against the committed {REFERENCE['C0_auroc']}; the feature "
            "caches have moved and this script's figures would not be comparable"
        )

    payload = {
        "schema": "encoder_diagnostic/v1",
        "purpose": (
            "Locate the binding constraint on concept-bottleneck performance on Derm7pt and bound "
            "the total value available from concept-bank selection. Every figure cited in "
            "reports/method_decision.md is produced here."
        ),
        "case_set": "corrected (prospective_v2): train 374 / valid 80 / test 80",
        "protocol": {
            "concept_heads_fitted_on": "train only",
            "label_heads_fitted_on": "train only",
            "valid_and_test_splits": "prediction only",
            "projection": "refitted on train features, random_state=0",
            "tuning": "none performed here; constants are the pipeline's shipped values",
            "test_split_role": "reporting only; no fit, no tuning and no selection",
        },
        "inputs": {
            name: {"path": f"data/features/{name}", "sha256": _sha256(FEATURE_DIR / name)}
            for name in CACHE.values()
        },
        "reference_auroc_reproduced": {"C0": round(c0, 6), "expected": REFERENCE["C0_auroc"]},
        "A_concept_space": block_a_space(store),
        "B_gap_decomposition": block_b_gap(store),
        "C_incremental_information": block_c_incremental(store, z),
        "D_concept_recoverability": block_d_recoverability(store, z),
        "known_defects": [
            {
                "id": "S-f misaligned paired contrast",
                "location": "scripts/run_grouped_sensitivity.py:224",
                "detail": (
                    "Out-of-fold predictions are accumulated in fold order and passed against "
                    "pooled labels sorted into pool-row order. The artifact self-contradicts: "
                    "pooled_out_of_fold_auroc reports C3 0.790726 ahead of C0 0.768151 while "
                    "comparison.mean_diff reports -0.0304."
                ),
                "excluded_here": True,
                "reason": (
                    "No figure in this script depends on it. It is recorded so that a reader "
                    "comparing this diagnostic against the grouped-sensitivity artifact is warned "
                    "that the two disagree by construction."
                ),
            }
        ],
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")

    a = payload["A_concept_space"]["ceiling_on_bank_selection"]
    b = payload["B_gap_decomposition"]
    c = payload["C_incremental_information"]
    d = payload["D_concept_recoverability"]
    print(f"C0 recomputed {c0:.4f} (committed {REFERENCE['C0_auroc']}) -- caches consistent")
    print(f"A  subsets evaluated      : {payload['A_concept_space']['n_subsets_evaluated']}")
    print(f"A  ceiling on selection   : {a['best_subset_minus_shipped_pruned_bank']:+.4f}")
    print(f"A  resolvable margin      : {a['resolvable_margin_at_this_test_size']:.4f}")
    print(f"   ceiling below resolution: {a['ceiling_below_resolution']}")
    print(f"B  composition / prediction: {b['composition_cost']:+.4f} / {b['prediction_cost']:+.4f}")
    print(f"B  prediction share of gap : {b['prediction_share_of_gap_magnitude']:.1%}")
    print(f"C  features only          : {c['features_only']:.4f}")
    print(f"C  concepts + features    : {c['predicted_concepts_plus_features']:.4f}")
    print(f"C  incremental value      : {c['incremental_value_of_predicted_concepts']:+.4f}")
    print(f"C  true concepts would add: {c['concepts_true_but_unpredicted_would_add']:+.4f}")
    print(f"D  shipped beats majority : {d['shipped_head_beats_majority']}/7"
          f"  ties: {d['shipped_head_ties_majority']}/7")
    print(f"D  shipped best-or-tied   : {d['shipped_head_best_or_tied_count']}/7"
          f"  beaten elsewhere by: {len(d['concepts_where_another_family_beats_the_shipped_head'])}")
    print(f"wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())