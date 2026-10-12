"""Result tables, the Sec. 7.2 primary endpoint, and the feasibility gate.

The gate tolerance is **measured, not assumed**. It is the standard error of a paired
bootstrap of the difference between C-Rule and C0 on the test split. The proposal's
abandoned 0.02 non-inferiority margin is not used anywhere (decision D2); Sec. 7.1 requires
the margin to be justified, and the measured noise floor is the only defensible scale at
this sample size.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd

from . import config as cfgmod, metrics
from .experiments import ConditionResult
from .schema import guideline_coverage

#: Ordered gate branches. The first that fires decides the outcome.
GATE_BRANCHES = (
    "CONCEPTS INSUFFICIENT vs GUIDELINE",
    "BOTTLENECK UNDERPERFORMS PUBLISHED RULE",
    "CONCEPTS INSUFFICIENT",
    "IMPROVE CONCEPT PREDICTION",
    "PROCEED",
)


# --------------------------------------------------------------------------- tolerance


def measure_noise_floor(
    y_test: np.ndarray,
    rule_score: np.ndarray,
    baseline_score: np.ndarray,
    boot_n: int | None = None,
) -> dict[str, Any]:
    """Measure the paired SE that sets the gate tolerance.

    Uses C-Rule against C0 because that is the comparison the gate actually makes about
    whether a bottleneck is distinguishable from a baseline at all. If even that difference
    cannot be resolved, no smaller claim should be either.
    """
    boot_n = boot_n or cfgmod.CFG["boot_n"]
    paired = metrics.paired_difference(y_test, rule_score, baseline_score, n=boot_n)
    return dict(
        comparison="C-Rule minus C0",
        se=round(paired.std_error, 4),
        difference=round(paired.mean, 4),
        ci=[round(paired.ci_low, 4), round(paired.ci_high, 4)],
        rationale=(
            "Gate tolerance is set to the measured paired-bootstrap standard error of the "
            "C-Rule versus C0 AUROC difference. A claim finer than this is not resolvable on "
            "this test split."
        ),
    )


# --------------------------------------------------------------------------- gate


@dataclass
class GateDecision:
    branch: str
    detail: str
    tolerance: float
    measurements: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        # measurements carries the best-bottleneck *name* alongside the AUROC values, so only
        # numeric entries are rounded.
        rounded = {
            key: (round(value, 4) if isinstance(value, (int, float)) and not isinstance(value, bool) else value)
            for key, value in self.measurements.items()
        }
        return dict(branch=self.branch, detail=self.detail,
                    tolerance=round(self.tolerance, 4), measurements=rounded)


def evaluate_gate(
    oracle_auroc: float,
    rule_auroc: float,
    label_only_auroc: float,
    best_bottleneck_auroc: float,
    best_bottleneck_name: str,
    tolerance: float,
) -> GateDecision:
    """Ordered gate. Checked in the order given by GATE_BRANCHES."""
    measurements = dict(
        oracle_auroc=oracle_auroc,
        rule_auroc=rule_auroc,
        label_only_auroc=label_only_auroc,
        best_bottleneck_auroc=best_bottleneck_auroc,
        best_bottleneck=best_bottleneck_name,
    )
    if oracle_auroc < rule_auroc - tolerance:
        return GateDecision(
            "CONCEPTS INSUFFICIENT vs GUIDELINE",
            (
                f"Even an oracle over ground-truth concepts ({oracle_auroc:.3f}) falls below the "
                f"published rule ({rule_auroc:.3f}) by more than the measured tolerance "
                f"({tolerance:.3f}). The concept set cannot reproduce the score it derives from, "
                "so a bottleneck built on it is capped below the rule by construction."
            ),
            tolerance, measurements,
        )
    if best_bottleneck_auroc < rule_auroc - tolerance:
        return GateDecision(
            "BOTTLENECK UNDERPERFORMS PUBLISHED RULE",
            (
                f"The best learned bottleneck ({best_bottleneck_name}, {best_bottleneck_auroc:.3f}) "
                f"falls below the published seven-point rule ({rule_auroc:.3f}) by more than the "
                f"measured tolerance ({tolerance:.3f}). A clinician applying the rule directly "
                "would do better than this model."
            ),
            tolerance, measurements,
        )
    if oracle_auroc < label_only_auroc - tolerance:
        return GateDecision(
            "CONCEPTS INSUFFICIENT",
            f"Oracle ({oracle_auroc:.3f}) is below the black-box probe ({label_only_auroc:.3f}) "
            f"beyond tolerance ({tolerance:.3f}); the concepts do not carry the label.",
            tolerance, measurements,
        )
    if best_bottleneck_auroc < label_only_auroc - tolerance:
        return GateDecision(
            "IMPROVE CONCEPT PREDICTION",
            f"Concepts are sufficient but the bottleneck ({best_bottleneck_auroc:.3f}) trails the "
            f"probe ({label_only_auroc:.3f}) beyond tolerance ({tolerance:.3f}).",
            tolerance, measurements,
        )
    return GateDecision(
        "PROCEED",
        f"The learned bottleneck ({best_bottleneck_auroc:.3f}) matches the black-box probe "
        f"({label_only_auroc:.3f}) within the measured tolerance ({tolerance:.3f}), and the "
        f"guideline rule ({rule_auroc:.3f}) does not dominate it.",
        tolerance, measurements,
    )


# --------------------------------------------------------------------------- tables


CONDITION_ORDER = ("C-Rule", "oracle", "C0", "C1", "C2", "C3", "C4", "C3_nn", "C1_nn")


def _interval(ci: tuple[float, float] | None) -> str:
    if ci is None or (np.isnan(ci[0]) or np.isnan(ci[1])):
        return ""
    return f"[{ci[0]:.3f}, {ci[1]:.3f}]"


#: Columns always present in the results table, in order, whether or not a condition
#: populates them. Downstream consumers (and the CSV contract) rely on the schema.
RESULT_COLUMNS = (
    "condition", "status", "bank_size", "auroc", "auroc_ci", "seed_sd",
    "balanced_accuracy", "sensitivity", "specificity",
    "tp", "fp", "tn", "fn",
    "concept_accuracy", "concept_f1_macro", "mask_drop_loss",
    "faithfulness_paired", "faithfulness_ci",
    "faithfulness_exch_secondary", "faithfulness_exch_n", "faithfulness_exch_eligibility",
    "note",
)


def results_table(
    conditions: Mapping[str, ConditionResult],
    intervals: Mapping[str, tuple[float, float]],
    seed_intervals: Mapping[str, tuple[float, float]] | None = None,
) -> pd.DataFrame:
    """Sec. 7 results table.

    ``auroc_ci`` is a test-sampling CI. Seeded conditions additionally report ``seed_sd``,
    which is training variance. The two measure different things and are not interchangeable.
    """
    rows = []
    for name, result in conditions.items():
        classification = result.classification
        row: dict[str, Any] = dict(
            condition=name,
            status="ok",
            bank_size=len(result.bank),
            auroc=round(classification.get("auroc", float("nan")), 3),
            auroc_ci=_interval(intervals.get(name)),
            seed_sd=round(float(np.std(result.seed_auroc, ddof=1)), 3) if result.n_seeds > 1 else None,
            balanced_accuracy=round(classification.get("balanced_accuracy", float("nan")), 3),
            sensitivity=round(classification.get("sensitivity", float("nan")), 3),
            specificity=round(classification.get("specificity", float("nan")), 3),
            tp=classification.get("tp"), fp=classification.get("fp"),
            tn=classification.get("tn"), fn=classification.get("fn"),
        )
        report = result.concept_report
        if report:
            row["concept_accuracy"] = round(float(report.get("concept_accuracy", float("nan"))), 3)
            row["concept_f1_macro"] = round(float(report.get("concept_f1_macro", float("nan"))), 3)
            masking = (report.get("masking") or {}).get("ALL")
            if masking:
                row["mask_drop_loss"] = round(float(masking.get("mean_loss_improvement", float("nan"))), 4)
            faithfulness = report.get("faithfulness") or {}
            paired = faithfulness.get("paired_difference_true_minus_random") or {}
            if paired:
                row["faithfulness_paired"] = round(float(paired.get("mean_diff", float("nan"))), 4)
                row["faithfulness_ci"] = (
                    f"[{paired.get('ci_low', float('nan')):.4f}, {paired.get('ci_high', float('nan')):.4f}]"
                )
            # A10 secondary endpoint, clearly labelled so it cannot be read as the primary.
            secondary = faithfulness.get("exchangeable_secondary") or {}
            if secondary.get("paired_difference"):
                diff = secondary["paired_difference"]
                row["faithfulness_exch_secondary"] = round(float(diff.get("mean_diff", float("nan"))), 4)
                row["faithfulness_exch_n"] = secondary.get("n_eligible")
                row["faithfulness_exch_eligibility"] = secondary.get("eligibility_fraction")
        if result.notes:
            row["note"] = "; ".join(result.notes)
        rows.append(row)
    frame = pd.DataFrame(rows)
    for column in RESULT_COLUMNS:                      # guarantee the schema
        if column not in frame.columns:
            frame[column] = np.nan
    frame = frame[list(RESULT_COLUMNS)]
    order = [
        CONDITION_ORDER.index(name) if name in CONDITION_ORDER else len(CONDITION_ORDER) + i
        for i, name in enumerate(frame["condition"])
    ]
    frame["_order"] = order
    return frame.sort_values("_order").drop(columns="_order").reset_index(drop=True)


def per_seed_table(conditions: Mapping[str, ConditionResult]) -> pd.DataFrame:
    rows = [row for result in conditions.values() for row in result.per_seed]
    return pd.DataFrame(rows)


def concept_quality_table(conditions: Mapping[str, ConditionResult]) -> pd.DataFrame:
    """Per-concept accuracy and macro F1, only for concepts with valid annotations (Sec. 7)."""
    rows = []
    for name, result in conditions.items():
        for entry in (result.concept_report.get("per_concept") or []):
            row = dict(condition=name, **entry)
            if "majority_accuracy" in entry:
                row["accuracy_minus_majority"] = round(
                    float(entry["accuracy"]) - float(entry["majority_accuracy"]), 4
                )
            rows.append(row)
    return pd.DataFrame(rows)


def intervention_table(conditions: Mapping[str, ConditionResult]) -> pd.DataFrame:
    """Per-concept masking and correction effects (Sec. 6.8 D).

    ``mean_loss_improvement`` is target-class log-loss improvement: positive means removing
    that concept HURT the model, which is what a concept the classifier relies on looks like.
    """
    rows = []
    for name, result in conditions.items():
        report = result.concept_report
        if not report:
            continue
        for cid, masking in (report.get("masking") or {}).items():
            rows.append(dict(
                condition=name, intervention="masking", concept_id=cid,
                n=masking.get("n"),
                mean_loss_improvement=masking.get("mean_loss_improvement"),
                mean_logit_delta=masking.get("mean_logit_delta"),
                fraction_improved=masking.get("fraction_improved"),
                fraction_worsened=masking.get("fraction_worsened"),
                fraction_negligible=masking.get("fraction_negligible"),
            ))
        for cid, correction in ((report.get("faithfulness") or {}).get("per_concept") or {}).items():
            rows.append(dict(
                condition=name, intervention="correction", concept_id=cid,
                n=correction.get("n"),
                mean_loss_improvement=correction.get("mean_loss_improvement"),
                mean_logit_delta=correction.get("mean_logit_delta"),
                fraction_improved=correction.get("fraction_improved"),
                fraction_worsened=correction.get("fraction_worsened"),
                fraction_negligible=correction.get("fraction_negligible"),
            ))
    return pd.DataFrame(rows)


def bank_coverage(
    records: Mapping[str, Any],
    banks: Mapping[str, Sequence[str]],
) -> dict[str, dict[str, Any]]:
    """Guideline coverage **per bank** (Sec. 7; audit F3).

    Coverage computed against the full schema is a constant of the schema, not a property of
    any bank: every seed record is ``accepted``, so the schema-level figure is 1.0 for every
    condition and answers a different question than RQ2 asks. Restricting the record set to
    each bank's own concepts makes the metric vary with the thing being evaluated.

    Reports coverage alongside bank size, because coverage alone is misleading: a bank of two
    concepts drawn from two criteria covers 2/7 criteria and is easy to read as equivalent to
    a bank of seven that covers 7/7.
    """
    criteria = list(dict.fromkeys(r.guideline_source.criterion_id for r in records.values()))
    out: dict[str, dict[str, Any]] = {}
    for name, bank in banks.items():
        sub = {cid: records[cid] for cid in bank if cid in records}
        coverage = guideline_coverage(sub, criteria)
        out[name] = {
            "bank_size": len(bank),
            "criteria_total": coverage["criteria_total"],
            "criteria_covered": coverage["criteria_covered"],
            "coverage": round(coverage["coverage"], 4),
            "covered": coverage["covered"],
            "missing": coverage["missing"],
        }
    return out


def coverage_and_redundancy(
    records,
    train_levels: np.ndarray,
    concept_ids: Sequence[str],
    banks: Mapping[str, Sequence[str]] | None = None,
) -> dict[str, Any]:
    """Guideline coverage and training-set redundancy, with the Sec. 7 caveats attached.

    When ``banks`` is given, coverage is reported per bank (audit F3). The schema-level
    figure is retained alongside it and explicitly labelled, because it describes the schema
    rather than any condition.
    """
    criteria = [r.guideline_source.criterion_id for r in records.values()]
    schema_coverage = guideline_coverage(records, list(dict.fromkeys(criteria)))
    redundancy = metrics.redundancy_matrix(train_levels, concept_ids)
    pairs = sorted(
        (
            {
                "concept_a": a,
                "concept_b": b,
                "correlation": round(value, 3),
                "criteria_a": records[a].guideline_source.criterion_id,
                "criteria_b": records[b].guideline_source.criterion_id,
            }
            for a, row in redundancy.items() for b, value in row.items()
        ),
        key=lambda r: -r["correlation"],
    )[:10]
    payload = {
        "schema_coverage": schema_coverage,
        "coverage_note": (
            "schema_coverage describes the 7-concept seed schema and is identical for every "
            "condition. The per-bank figures under coverage_by_bank are the ones that describe "
            "a condition (audit F3)."
        ),
        "redundancy_top_pairs": pairs,
        "caveats": [
            "Coverage measures vocabulary coverage, not clinical validity (Sec. 7).",
            "Concept correlation is evidence for review, not proof that clinically distinct "
            "concepts are interchangeable (Sec. 6.4 Step 4, Sec. 7).",
            "A smaller bank can score the same coverage ratio as a larger one; read coverage "
            "together with bank_size.",
        ],
    }
    if banks:
        payload["coverage_by_bank"] = bank_coverage(records, banks)
    return payload


# --------------------------------------------------------------------------- persistence


def write_json(payload: Any, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # allow_nan=False (defect D3): json.dumps otherwise emits the bare token NaN, which no
    # conformant JSON parser accepts, so the artifact is silently unreadable outside Python.
    try:
        body = json.dumps(payload, indent=2, default=_default, allow_nan=False, ensure_ascii=False)
    except ValueError as exc:
        raise ValueError(
            f"refusing to write non-strict JSON to {path}: {exc}. Use None (JSON null) "
            "instead of a non-finite float so the artifact is readable by a strict parser."
        ) from exc
    path.write_text(body)
    return path


def _default(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.bool_,)):
        return bool(value)
    raise TypeError(f"not JSON serialisable: {type(value).__name__}")
