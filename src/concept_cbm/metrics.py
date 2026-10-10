"""Evaluation metrics and statistical analysis (final proposal Sec. 7, 7.1).

Every metric required by Sec. 7 is here. Two caveats from Sec. 7 travel with the code:
coverage measures vocabulary coverage and not clinical validity, and correlation between
concepts does not establish semantic equivalence.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

import numpy as np
from scipy import stats as scipy_stats
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)

ArrayLike = np.ndarray


# --------------------------------------------------------------------------- AUROC


def auc(y_true: ArrayLike, score: ArrayLike) -> float:
    """AUROC that tolerates non-probability scores.

    AUROC depends only on ranking, so the monotone seven-point score is a valid input even
    though it is not a probability. sklearn warns about that; the warning is silenced here
    rather than avoided by distorting the score.
    """
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*do not sum to one.*")
        return float(roc_auc_score(y_true, score))


def _safe(metric: Callable[[ArrayLike, ArrayLike], float], y: ArrayLike, s: ArrayLike) -> float:
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*do not sum to one.*")
            return float(metric(y, s))
    except ValueError:
        return float("nan")


def bootstrap_ci(
    y_true: ArrayLike,
    score: ArrayLike,
    metric: Callable[[ArrayLike, ArrayLike], float] = roc_auc_score,
    n: int = 2000,
    seed: int = 0,
) -> tuple[float, float]:
    """95% percentile bootstrap CI over test cases (Sec. 7.1).

    Resampling unit is the case, which on Derm7pt is one lesion per ``case_num``; that
    equivalence is recorded in ``reports/dataset_audit.md``.
    """
    rng = np.random.default_rng(seed)
    values: list[float] = []
    n_obs = len(y_true)
    for _ in range(n):
        idx = rng.integers(0, n_obs, n_obs)
        if len(np.unique(np.asarray(y_true)[idx])) < 2:
            continue
        value = _safe(metric, np.asarray(y_true)[idx], np.asarray(score)[idx])
        if not np.isnan(value):
            values.append(value)
    if not values:
        return float("nan"), float("nan")
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


@dataclass
class PairedDifference:
    """Paired bootstrap of ``metric(A) - metric(B)`` on identical cases (Sec. 7.1)."""

    mean: float
    std_error: float
    ci_low: float
    ci_high: float
    n_resamples: int

    def as_dict(self) -> dict[str, float]:
        return dict(
            mean_diff=round(self.mean, 4),
            se=round(self.std_error, 4),
            ci_low=round(self.ci_low, 4),
            ci_high=round(self.ci_high, 4),
            n_resamples=self.n_resamples,
        )


def seedwise_wilcoxon(
    conditions: Mapping[str, Any],
    comparisons: Sequence[tuple[str, str, str]],
) -> dict[str, dict[str, float]]:
    """Wilcoxon signed-rank across seeds for every paired condition pair (Sec. 7.1).

    ``comparisons`` is a sequence of ``(label, condition_a, condition_b)``. Pairs that lack
    per-seed AUROC results -- because at least one condition is deterministic -- are skipped
    and recorded as such rather than reported with a null value that looks like a result.

    With five seeds the smallest attainable two-sided p-value is 0.0625, so **no result here
    can reach alpha = 0.05**. That is stated rather than hidden: Sec. 6.9 mandates five
    seeds, and the honest conclusion is that seed-level testing is underpowered at that
    count and serves as a consistency check, not a significance test.
    """
    out: dict[str, dict[str, float]] = {}
    for label, a, b in comparisons:
        first, second = conditions.get(a), conditions.get(b)
        if first is None or second is None:
            out[label] = dict(available=False, reason=f"condition {a} or {b} is absent")
            continue
        sample_a, sample_b = first.seed_auroc, second.seed_auroc
        if not sample_a or not sample_b or len(sample_a) != len(sample_b):
            out[label] = dict(
                available=False,
                reason=(
                    "both conditions must report the same number of seeds; "
                    f"got {len(sample_a or [])} and {len(sample_b or [])}"
                ),
            )
            continue
        statistic, p_value = wilcoxon_paired(sample_a, sample_b)
        out[label] = dict(
            available=True,
            condition_a=a,
            condition_b=b,
            n_seeds=len(sample_a),
            statistic=statistic,
            p_raw=p_value,
            auroc_a=[round(float(v), 4) for v in sample_a],
            auroc_b=[round(float(v), 4) for v in sample_b],
            note=(
                "Five seeds give a minimum attainable two-sided p of 0.0625, so this cannot "
                "reach alpha = 0.05. It is a consistency check, not a significance test."
            ),
        )
    return out


def paired_difference(
    y_true: ArrayLike,
    score_a: ArrayLike,
    score_b: ArrayLike,
    metric: Callable[[ArrayLike, ArrayLike], float] = roc_auc_score,
    n: int = 2000,
    seed: int = 0,
) -> PairedDifference:
    """Paired bootstrap of the difference between two models on the same cases.

    Sec. 7.1 requires paired comparisons when models are evaluated on identical examples.
    The same resampled indices are applied to both models in every replicate, so the
    covariance between them is retained rather than discarded.
    """
    y_true = np.asarray(y_true)
    score_a = np.asarray(score_a)
    score_b = np.asarray(score_b)
    rng = np.random.default_rng(seed)
    diffs: list[float] = []
    n_obs = len(y_true)
    for _ in range(n):
        idx = rng.integers(0, n_obs, n_obs)
        if len(np.unique(y_true[idx])) < 2:
            continue
        first = _safe(metric, y_true[idx], score_a[idx])
        second = _safe(metric, y_true[idx], score_b[idx])
        if not (np.isnan(first) or np.isnan(second)):
            diffs.append(first - second)
    array = np.asarray(diffs)
    return PairedDifference(
        mean=float(array.mean()),
        std_error=float(array.std(ddof=1)) if len(array) > 1 else float("nan"),
        ci_low=float(np.percentile(array, 2.5)),
        ci_high=float(np.percentile(array, 97.5)),
        n_resamples=len(array),
    )


def bootstrap_mean_ci(
    values: ArrayLike, n: int = 2000, seed: int = 0, alpha: float = 0.05
) -> tuple[float, float]:
    """95% percentile bootstrap CI for the mean of a per-case quantity.

    Used for the primary faithfulness endpoint (Sec. 7.2), where the estimand is a mean of
    paired per-case differences rather than a metric computed over resampled labels.
    """
    array = np.asarray(values, dtype=float)
    if array.size == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = array[rng.integers(0, array.size, (n, array.size))].mean(axis=1)
    return float(np.percentile(means, 100 * alpha / 2)), float(np.percentile(means, 100 * (1 - alpha / 2)))


def paired_mean_difference(
    treatment: ArrayLike,
    control: ArrayLike,
    eligible: ArrayLike | None = None,
    n: int = 2000,
    seed: int = 0,
) -> PairedDifference:
    """Paired mean difference between two per-case quantities, with a bootstrap CI.

    Sec. 7.2 primary faithfulness endpoint: the mean of ``treatment - control`` over eligible
    cases. The same resampled case indices are used for both arms, so the pairing is kept.
    """
    treatment = np.asarray(treatment, dtype=float)
    control = np.asarray(control, dtype=float)
    if eligible is None:
        eligible = np.ones(len(treatment), dtype=bool)
    eligible = np.asarray(eligible, dtype=bool)
    # The estimand is defined over eligible cases only, so resample that subset rather than
    # drawing ineligible rows and discarding them.
    observed = (treatment - control)[eligible]
    if observed.size == 0:
        return PairedDifference(float("nan"), float("nan"), float("nan"), float("nan"), 0)
    rng = np.random.default_rng(seed)
    draws = observed[rng.integers(0, observed.size, (n, observed.size))].mean(axis=1)
    return PairedDifference(
        mean=float(observed.mean()),
        std_error=float(observed.std(ddof=1)) if observed.size > 1 else float("nan"),
        ci_low=float(np.percentile(draws, 2.5)),
        ci_high=float(np.percentile(draws, 97.5)),
        # The replicate count, not len(observed). These differ whenever `n` differs from the
        # eligible-case count, which is the normal case: reporting the case count here made
        # a 2000-resample bootstrap claim to have run 20 replicates (audit F6).
        n_resamples=int(draws.size),
    )


# --------------------------------------------------------------------------- classification


def classification_metrics(y_true: ArrayLike, probability: ArrayLike) -> dict[str, float]:
    """AUROC, balanced accuracy, sensitivity, specificity and the confusion matrix (Sec. 7)."""
    y_true = np.asarray(y_true)
    predicted = (np.asarray(probability) >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, predicted, labels=[0, 1]).ravel()
    with np.errstate(divide="ignore", invalid="ignore"):
        sensitivity = tp / (tp + fn) if (tp + fn) else float("nan")
        specificity = tn / (tn + fp) if (tn + fp) else float("nan")
    return {
        "auroc": auc(y_true, probability),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, predicted)),
        "accuracy": float(accuracy_score(y_true, predicted)),
        "sensitivity": float(sensitivity),
        "specificity": float(specificity),
        "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn),
        "majority_accuracy": float(max(y_true.mean(), 1 - y_true.mean())),
    }


# --------------------------------------------------------------------------- concepts


def concept_metrics(
    predicted: ArrayLike,
    truth: ArrayLike,
    concept_ids: Sequence[str],
    majority_prediction: ArrayLike | None = None,
) -> dict[str, object]:
    """Per-concept accuracy and macro F1 against valid ground-truth annotations (Sec. 7).

    Only concepts with real labels appear here, which is why unannotated concepts may never
    reach this function (Sec. 6.2).
    """
    predicted = np.asarray(predicted)
    truth = np.asarray(truth)
    rows = []
    for j, cid in enumerate(concept_ids):
        pred_j, true_j = predicted[:, j], truth[:, j]
        row: dict[str, object] = {
            "concept_id": cid,
            "accuracy": float((pred_j == true_j).mean()),
            "f1_macro": float(f1_score(true_j, pred_j, average="macro", zero_division=0)),
        }
        if majority_prediction is not None:
            row["majority_accuracy"] = float((true_j == np.asarray(majority_prediction)[j]).mean())
        rows.append(row)
    macro_f1 = float(np.mean([float(r["f1_macro"]) for r in rows])) if rows else float("nan")
    return {
        "per_concept": rows,
        "concept_accuracy": float(np.mean([float(r["accuracy"]) for r in rows])) if rows else float("nan"),
        "concept_f1_macro": macro_f1,
    }


def redundancy_matrix(levels: ArrayLike, concept_ids: Sequence[str]) -> dict[str, dict[str, float]]:
    """Training-set correlation between concept indicators (Sec. 7).

    Reported as evidence, not as proof that two clinically distinct concepts are
    interchangeable.
    """
    indicators = np.column_stack([(np.asarray(levels)[:, j] > 0).astype(float) for j in range(np.asarray(levels).shape[1])])
    out: dict[str, dict[str, float]] = {}
    for i, cid in enumerate(concept_ids):
        out[cid] = {}
        for j, other in enumerate(concept_ids):
            if i == j:
                continue
            a, b = indicators[:, i], indicators[:, j]
            out[cid][other] = 0.0 if a.std() == 0 or b.std() == 0 else float(np.corrcoef(a, b)[0, 1])
    return out


# --------------------------------------------------------------------------- statistics


def paired_concept_accuracy(
    predicted_a: ArrayLike,
    predicted_b: ArrayLike,
    truth: ArrayLike,
    concepts_a: Sequence[str] | None = None,
    concepts_b: Sequence[str] | None = None,
    n: int = 2000,
    seed: int = 0,
) -> PairedDifference:
    """Paired bootstrap of **concept-level accuracy** difference (Sec. 2.4 H2, audit F3).

    H2 claims the agent-edited bank outperforms the unconstrained bank *on concept-level
    performance*. A classification-AUROC comparison is a different estimand and cannot
    answer it.

    The two conditions usually predict over **different concept sets**, so the comparison is
    made where they overlap: concepts present in both banks. Banks with no overlap have no
    shared estimand and return ``nan`` rather than a misleading number.

    The resampling unit is the case, matching every other paired estimator here, so the same
    cases contribute to both arms and the pairing is preserved.
    """
    predicted_a = np.asarray(predicted_a)
    predicted_b = np.asarray(predicted_b)
    truth = np.asarray(truth)
    if not (predicted_a.shape == predicted_b.shape == truth.shape):
        raise ValueError(
            f"concept predictions must share a shape: {predicted_a.shape}, "
            f"{predicted_b.shape}, {truth.shape}"
        )

    if concepts_a is not None and concepts_b is not None:
        shared = [cid for cid in concepts_a if cid in set(concepts_b)]
        if not shared:
            return PairedDifference(float("nan"), float("nan"), float("nan"), float("nan"), 0)
        index_a = [list(concepts_a).index(cid) for cid in shared]
        index_b = [list(concepts_b).index(cid) for cid in shared]
        predicted_a, predicted_b, truth = predicted_a[:, index_a], predicted_b[:, index_b], truth[:, index_a]
    n_rows, n_concepts = truth.shape
    rng = np.random.default_rng(seed)
    correct_a = (predicted_a == truth).astype(float)
    correct_b = (predicted_b == truth).astype(float)
    diffs: list[float] = []
    for _ in range(n):
        idx = rng.integers(0, n_rows, n_rows)
        diffs.append(
            float((correct_a[idx] - correct_b[idx]).mean())
        )
    array = np.asarray(diffs)
    return PairedDifference(
        mean=float(array.mean()),
        std_error=float(array.std(ddof=1)) if len(array) > 1 else float("nan"),
        ci_low=float(np.percentile(array, 2.5)),
        ci_high=float(np.percentile(array, 97.5)),
        n_resamples=len(array),
    )


def holm_correction(p_values: Sequence[float]) -> list[float]:
    """Holm step-down correction (Sec. 7.1, App. A).

    Implemented directly so the study does not gain a dependency for six lines of arithmetic.
    """
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort(p_values)
    adjusted = np.empty(m, dtype=float)
    running = 0.0
    for rank, index in enumerate(order):
        value = (m - rank) * float(p_values[index])
        running = max(running, min(value, 1.0))
        adjusted[index] = running
    return [float(v) for v in adjusted]


def wilcoxon_paired(
    sample_a: Sequence[float], sample_b: Sequence[float]
) -> tuple[float, float]:
    """Two-sided Wilcoxon signed-rank test for paired seed-wise results (Sec. 7.1)."""
    a = np.asarray(sample_a, dtype=float)
    b = np.asarray(sample_b, dtype=float)
    if len(a) != len(b):
        raise ValueError("paired samples must have equal length")
    if np.allclose(a, b):
        return float("nan"), 1.0
    try:
        statistic, p_value = scipy_stats.wilcoxon(a, b, alternative="two-sided")
        return float(statistic), float(p_value)
    except ValueError:
        return float("nan"), float("nan")


def multiple_comparison_table(
    comparisons: dict[str, tuple[float, float]],
    alpha: float = 0.05,
) -> dict[str, dict[str, float]]:
    """Apply Holm across the named secondary comparisons.

    ``comparisons`` maps a comparison name to ``(statistic, raw p-value)``.
    """
    names = list(comparisons)
    raw = [comparisons[name][1] for name in names]
    adjusted = holm_correction(raw)
    return {
        name: {
            "statistic": round(comparisons[name][0], 4),
            "p_raw": round(float(raw[i]), 6),
            "p_holm": round(adjusted[i], 6),
            "significant": bool(adjusted[i] < alpha),
        }
        for i, name in enumerate(names)
    }
