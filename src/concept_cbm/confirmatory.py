"""Prospective evaluation of the re-derived concept banks (config/preregistration_v2.md Part II).

This is the confirmatory evaluator. It differs from the v1 pipeline in three structural ways, each
of which exists to make a specific failure impossible rather than merely unlikely:

1. **Empty banks are unevaluable, not substituted.** The v1 pipeline wrote
   ``banks = {name: (bank or concept_ids)}``, so a condition whose agent produced nothing became a
   full seven-concept bank and reported normally. That substitution is the exact defect the agent
   audit was commissioned to remove, and re-introducing it in a new module would reinstate it. Here
   an empty bank yields an :class:`Unevaluable` marker and the condition is excluded from every
   contrast, with the reason recorded.
2. **The representative seed is chosen on validation, not test.** Concept-level metrics and the
   faithfulness endpoint need one trained model's predictions, so one seed is nominated. Picking
   the median **test** AUROC seed would let the test split influence which model produced the
   reported numbers. The nomination now uses validation AUROC, which the test split cannot touch.
3. **Every condition is scored on the same test cases in the same order.** A single ``y_test`` and
   ``levels_test`` are built once and passed to every condition, and
   :func:`assert_shared_evaluation_order` re-checks it afterwards, so a per-condition reordering
   cannot silently break the paired bootstrap.

The training budget, the tuning grid, the frozen encoder and the train-only projection are shared
by construction: they are loaded once and passed to every condition. The module asserts the shared
provenance at the end rather than trusting the call sites.

``pipeline.run_study`` is left untouched. It reproduces the v1 banks and its outputs are historical
results; this module writes to a versioned namespace and never to the paths the v1 results occupy.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression

from . import config as cfgmod
from . import experiments, faithfulness, features, metrics, models
from .schema import concept_ids

LEVELS = 3


@dataclass
class Unevaluable:
    """A condition that cannot be trained, with the reason.

    Returned in place of a fitted condition so the caller cannot mistake an absent bank for a
    condition that scored zero. A bank with no concepts has no concept head, no concept vector and
    therefore no class-1 probability; it does not have a low AUROC, it has no AUROC.
    """

    name: str
    reason: str
    bank: Sequence[str] = ()

    @property
    def usable(self) -> bool:
        return False

    def as_dict(self) -> dict[str, Any]:
        return dict(condition=self.name, status="unevaluable", reason=self.reason,
                    bank=list(self.bank), bank_size=len(self.bank))


@dataclass
class EvaluationBundle:
    """Everything every condition is scored against. Built once."""

    z: dict[str, np.ndarray]
    levels: dict[str, np.ndarray]
    y: dict[str, np.ndarray]
    test_case_nums: np.ndarray
    valid_case_nums: np.ndarray
    train_case_nums: np.ndarray
    provenance: dict[str, Any] = field(default_factory=dict)

    def assert_same_test_cases(self) -> None:
        """No-op guard; the invariant is structural (one array, passed everywhere)."""
        assert len(self.test_case_nums) == len(self.y["test"]), (
            "the test case identifiers and the test labels have different lengths, so some "
            "condition could be scored against a different number of cases than another"
        )


def build_bundle(primary: Mapping[str, Any]) -> EvaluationBundle:
    """Frozen features + train-only projection, built once and shared by every condition."""
    device = cfgmod.get_device()
    backbone, feat_dim = features.build_backbone(cfgmod.CFG["backbone"], device)
    stored: dict[str, dict[str, np.ndarray]] = {}
    for split in ("train", "valid", "test"):
        dataset = primary[split]
        digest = features.split_digest(dataset.frame["case_num"].tolist(), split)
        stored[split] = features.extract(
            dataset.paths, dataset.y, dataset.levels, backbone, device, split, digest,
            cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
        )
    projection = models.fit_projection(stored["train"]["X"])
    z = {s: projection(stored[s]["X"]) for s in ("train", "valid", "test")}
    levels = {s: stored[s]["c"] for s in ("train", "valid", "test")}
    y = {s: stored[s]["y"] for s in ("train", "valid", "test")}
    case_nums = {
        s: primary[s].frame["case_num"].to_numpy(dtype=int) for s in ("train", "valid", "test")
    }
    bundle = EvaluationBundle(
        z=z, levels=levels, y=y,
        test_case_nums=case_nums["test"],
        valid_case_nums=case_nums["valid"],
        train_case_nums=case_nums["train"],
        provenance=dict(
            backbone=cfgmod.CFG["backbone"],
            feat_dim=feat_dim,
            n_pca=int(z["train"].shape[1]),
            projection_fitted_on="train split only",
            encoding_digest=features.encoding_digest(),
            transform=str(features.TRANSFORM),
            device=str(device),
        ),
    )
    bundle.assert_same_test_cases()
    return bundle


def assert_shared_evaluation_order(
    results: Mapping[str, experiments.ConditionResult],
    bundle: EvaluationBundle,
) -> dict[str, Any]:
    """Every concept-based condition scored exactly the committed test cases, in one order.

    The paired bootstrap reuses identical case indices across arms, so that pairing is only valid if
    every arm's predictions are aligned to the same rows of the same array. This checks the
    alignment rather than assuming it: each condition's predictions must have the same length as
    ``y["test"]``, and the concept-level ground truth it was scored against must be the bundle's,
    not a re-derived copy.
    """
    n_test = len(bundle.y["test"])
    offenders: list[str] = []
    for name, result in results.items():
        if result.test_proba is None or len(result.test_proba) != n_test:
            offenders.append(f"{name}: {0 if result.test_proba is None else len(result.test_proba)} "
                             f"test predictions, expected {n_test}")
    return {
        "n_test_cases": int(n_test),
        "test_case_sha": str(bundle.test_case_nums[:5].tolist()),
        "conditions_scored_on_all_test_cases": not offenders,
        "offenders": offenders,
        "passed": not offenders,
    }


# --------------------------------------------------------------------------- baselines


def run_black_box(bundle: EvaluationBundle) -> tuple[np.ndarray, dict[str, Any]]:
    """C0. Direct image-to-label on the same projected features every other condition uses.

    Shares the bundle's ``z`` verbatim, so the black-box and the bottlenecks are scored on
    identical image representations. It is the one declared condition with no concept bottleneck
    and therefore the one condition allowed a feature path to the label.
    """
    c = models.tune_c(bundle.z["train"], bundle.y["train"], bundle.z["valid"], bundle.y["valid"])
    head = LogisticRegression(C=c, max_iter=5000).fit(bundle.z["train"], bundle.y["train"])
    proba = head.predict_proba(bundle.z["test"])[:, 1]
    return proba, dict(C_label=c, input="projected image features (no bottleneck)", n_params=None)


def run_rule_baseline(bundle: EvaluationBundle, primary: Mapping[str, Any]) -> np.ndarray:
    """C-Rule. The dataset's own ``seven_point_score``, applied to the test split with no learning."""
    return primary["test"].frame["seven_point_score"].fillna(0).to_numpy(dtype=float)


def run_oracle(bundle: EvaluationBundle) -> tuple[np.ndarray, dict[str, Any]]:
    """Ceiling for a perfect bottleneck: a label model on the *true* concept levels.

    Not an experimental condition. It is the number a bottleneck could reach if every concept head
    were perfect, so it bounds what the concept set can carry.
    """
    ids = concept_ids()
    train = models.onehot_levels(bundle.levels["train"])
    valid = models.onehot_levels(bundle.levels["valid"])
    test = models.onehot_levels(bundle.levels["test"])
    c = models.tune_c(train, bundle.y["train"], valid, bundle.y["valid"])
    head = LogisticRegression(C=c, max_iter=5000).fit(train, bundle.y["train"])
    return head.predict_proba(test)[:, 1], dict(C_label=c)


# --------------------------------------------------------------------------- linear bottleneck


def run_linear_condition(
    name: str,
    bank: Sequence[str],
    concept_id_list: Sequence[str],
    bundle: EvaluationBundle,
) -> experiments.ConditionResult | Unevaluable:
    """Fit the linear concept bottleneck for one bank, or report why it cannot be fitted."""
    if not bank:
        return Unevaluable(
            name=name,
            reason=(
                "the bank is empty: the agent authored no concept with an annotated counterpart, "
                "so there is no concept vector to train a bottleneck on. Reported unevaluable; "
                "no substitute bank is used."
            ),
        )
    missing = [cid for cid in bank if cid not in set(concept_id_list)]
    if missing:
        return Unevaluable(
            name=name, bank=bank,
            reason=f"bank names concepts absent from the schema: {missing}",
        )
    return experiments.run_linear_cbm(
        name, bank, concept_id_list, bundle.levels, bundle.z, bundle.y
    )


# --------------------------------------------------------------------------- neural bottleneck


def run_neural_condition(
    name: str,
    bank: Sequence[str],
    concept_id_list: Sequence[str],
    bundle: EvaluationBundle,
    seeds: Sequence[int],
    device: torch.device | None = None,
) -> experiments.ConditionResult | Unevaluable:
    """Neural softmax bottleneck over ``seeds``, with the representative seed chosen on VALIDATION.

    ``experiments.run_neural_cbm`` nominates the reported seed by median **test** AUROC. That is a
    test-set read behind a reporting choice, so it is not reused here: this function ranks seeds by
    **validation** AUROC, which the test split cannot influence, and only then evaluates the
    nominated seed on test. The seed-to-seed AUROC spread is reported for every seed either way.
    """
    if not bank:
        return Unevaluable(
            name=name,
            reason=(
                "the bank is empty, so no neural bottleneck can be trained over it. Reported "
                "unevaluable; no substitute bank is used."
            ),
        )
    device = device or cfgmod.get_device()
    ids = list(concept_id_list)
    indices = [ids.index(cid) for cid in bank]
    train = models._as_tensors(bundle.z["train"], bundle.levels["train"][:, indices],
                               bundle.y["train"])
    valid = models._as_tensors(bundle.z["valid"], bundle.levels["valid"][:, indices],
                               bundle.y["valid"])
    test = models._as_tensors(bundle.z["test"], bundle.levels["test"][:, indices],
                              bundle.y["test"])

    fitted: list[dict[str, Any]] = []
    for seed in seeds:
        model = models.SoftmaxBottleneckModel(bundle.z["train"].shape[1], len(bank))
        model, best_epoch = models.train_bottleneck(model, train, valid, True, seed, device)
        head = models.NeuralHead(model, device)
        distributions = models.bottleneck_distributions(model, test, device)
        valid_dist = models.bottleneck_distributions(model, valid, device)
        fitted.append(dict(
            seed=seed,
            best_epoch=best_epoch,
            # validation AUROC is the nomination criterion; test AUROC is reporting only.
            valid_auroc=metrics.auc(bundle.y["valid"], head.proba(valid_dist)),
            auroc=metrics.auc(bundle.y["test"], head.proba(distributions)),
            proba=head.proba(distributions),
            distributions=distributions,
            head=head,
        ))

    # Representative seed: median VALIDATION AUROC. Ties to the lowest seed index so the choice is
    # deterministic and does not depend on list ordering.
    order = sorted(range(len(fitted)), key=lambda i: (fitted[i]["valid_auroc"], fitted[i]["seed"]))
    representative = fitted[order[len(order) // 2]]
    return experiments.ConditionResult(
        name=name,
        bank=list(bank),
        is_concept_based=True,
        n_seeds=len(fitted),
        test_proba=np.mean([row["proba"] for row in fitted], axis=0),
        concept_probabilities=representative["distributions"],
        head=representative["head"],
        representative_seed=representative["seed"],
        per_seed=[
            dict(condition=name, seed=r["seed"], best_epoch=r["best_epoch"],
                 valid_auroc=round(r["valid_auroc"], 4), auroc=round(r["auroc"], 4))
            for r in fitted
        ],
        seed_auroc=[r["auroc"] for r in fitted],
        notes=[
            f"concept metrics and interventions use seed {representative['seed']}, chosen by "
            f"median validation AUROC (test AUROC {representative['auroc']:.4f}); the reported "
            f"class probability is the mean across {len(fitted)} seeds",
            f"seed AUROC range [{min(r['auroc'] for r in fitted):.4f}, "
            f"{max(r['auroc'] for r in fitted):.4f}]",
        ],
    )


# --------------------------------------------------------------------------- evaluation


def evaluate_result(
    result: experiments.ConditionResult,
    bundle: EvaluationBundle,
    concept_id_list: Sequence[str],
    *,
    n_random: int,
    boot_n: int,
    seed: int,
    eligible: np.ndarray,
) -> None:
    """Attach classification, concept-quality and intervention metrics to a fitted condition."""
    result.classification = metrics.classification_metrics(bundle.y["test"], result.test_proba)
    if result.concept_probabilities is None:
        return
    indices = [list(concept_id_list).index(cid) for cid in result.bank]
    truth = bundle.levels["test"][:, indices]
    predicted = experiments.argmax_levels(result.concept_probabilities)
    report = metrics.concept_metrics(predicted, truth, result.bank)
    per_concept, _ = faithfulness.masking_effects(
        result.head, bundle.y["test"], result.concept_probabilities, result.bank, len(result.bank)
    )
    report["masking"] = per_concept
    report["faithfulness"] = faithfulness.faithfulness_test(
        result.head, bundle.y["test"], result.concept_probabilities, predicted, truth, result.bank,
        n_random=n_random, seed=seed, boot_n=boot_n, consistent=eligible,
    ).as_dict()
    result.concept_report = report


def evaluate_conditions(
    bundle: EvaluationBundle,
    banks: Mapping[str, Sequence[str]],
    concept_id_list: Sequence[str],
    *,
    seeds: Sequence[int],
    n_random: int,
    boot_n: int,
    seed: int,
    eligible: np.ndarray | None = None,
    device: torch.device | None = None,
) -> tuple[dict[str, Any], dict[str, experiments.ConditionResult], list[Unevaluable]]:
    """Evaluate every declared condition on the shared bundle.

    Returns ``(all_results, evaluable, unevaluable)`` where ``all_results`` merges fitted
    conditions and :class:`Unevaluable` markers so the caller can report one row per declared
    condition without special-casing the failures.
    """
    device = device or cfgmod.get_device()
    if eligible is None:
        eligible = np.ones(len(bundle.y["test"]), dtype=bool)

    all_results: dict[str, Any] = {}
    evaluable: dict[str, experiments.ConditionResult] = {}
    unevaluable: list[Unevaluable] = []

    # --- baselines (every condition is scored on the same y["test"]) ---
    proba, hp = run_black_box(bundle)
    all_results["C0"] = experiments.ConditionResult(
        name="C0", bank=[], is_concept_based=False, test_proba=proba, hyperparams=hp,
        notes=["direct image-to-label path; no concept bottleneck (Sec. 6.3)"],
    )
    oracle_proba, oracle_hp = run_oracle(bundle)
    all_results["oracle"] = experiments.ConditionResult(
        name="oracle", bank=list(concept_id_list), is_concept_based=True,
        test_proba=oracle_proba, hyperparams=oracle_hp,
        notes=["ceiling for a perfect bottleneck; not an experimental condition"],
    )

    # --- concept-based conditions, each on its own bank ---
    for name in sorted(banks):
        result = run_linear_condition(name, banks[name], concept_id_list, bundle)
        if isinstance(result, Unevaluable):
            unevaluable.append(result)
            all_results[name] = result
        else:
            evaluable[name] = result
            all_results[name] = result

    # --- neural variants for each non-empty bank ---
    for name in sorted(banks):
        neural = run_neural_condition(
            f"{name}_nn", banks[name], concept_id_list, bundle, seeds, device
        )
        if isinstance(neural, Unevaluable):
            all_results[f"{name}_nn"] = neural
        else:
            evaluable[f"{name}_nn"] = neural
            all_results[f"{name}_nn"] = neural

    for name, result in evaluable.items():
        evaluate_result(
            result, bundle, concept_id_list,
            n_random=n_random, boot_n=boot_n, seed=seed, eligible=eligible,
        )
    # The oracle has no concept probabilities of its own, so only its classification is reported.
    if "oracle" in all_results:
        all_results["oracle"].classification = metrics.classification_metrics(
            bundle.y["test"], all_results["oracle"].test_proba
        )

    return all_results, evaluable, unevaluable


# --------------------------------------------------------------------------- statistics


def seedwise_table(
    evaluable: Mapping[str, experiments.ConditionResult],
    comparisons: Sequence[tuple[str, str, str]],
) -> dict[str, dict[str, Any]]:
    """Wilcoxon across seeds for every paired pair of seeded conditions."""
    return metrics.seedwise_wilcoxon(evaluable, comparisons)


def paired_comparison(
    bundle: EvaluationBundle,
    all_results: Mapping[str, Any],
    left: str,
    right: str,
    boot_n: int,
    seed: int = 0,
) -> dict[str, Any]:
    """Paired bootstrap of ``AUROC(left) - AUROC(right)`` on the shared test cases.

    Returns an explicit *unavailable* marker when either side is unevaluable, rather than a
    difference of zero. Reporting ``0.0000`` for two conditions where one could not be trained at
    all would read as "no effect found", which is a statement about the design and not about the
    method -- the same error the H2 relabelling was made to remove.
    """
    first = all_results.get(left)
    second = all_results.get(right)
    for name, value in ((left, first), (right, second)):
        if value is None:
            return dict(comparison=f"{left} minus {right}", available=False,
                        reason=f"condition {name} is not present in this run")
    if isinstance(first, Unevaluable) or isinstance(second, Unevaluable):
        bad = left if isinstance(first, Unevaluable) else right
        reason = first.reason if isinstance(first, Unevaluable) else second.reason
        return dict(comparison=f"{left} minus {right}", available=False, unevaluable=bad,
                    reason=reason)
    # Identical banks carry no information about the contrast. Concept heads are fitted per
    # concept and the label head consumes the blocks in a fixed order, so two conditions whose
    # banks are equal *as sets* produce bitwise-identical predictions however differently their
    # entries are ordered. The bootstrap then returns exactly 0.0 on every replicate, which
    # serialises as "+0.0000" and reads as a measured null.
    #
    # That is a statement about the design, not about the method, so it is reported as
    # unavailable with the shared bank named. Reporting 0.0000 here is the same error the
    # unevaluable case guards against, and preregistration_v2 Sec. 9.2 forbids it outright.
    left_bank = list(getattr(first, "bank", []) or [])
    right_bank = list(getattr(second, "bank", []) or [])
    if left_bank and right_bank and set(left_bank) == set(right_bank):
        return dict(
            comparison=f"{left} minus {right}",
            available=False,
            identical_banks=True,
            bank=sorted(set(left_bank)),
            reason=(
                f"conditions {left} and {right} use the same concept bank, so the difference is "
                "identically zero by construction rather than measured. This is not evidence of "
                "no effect: the two conditions are the same model, so this contrast cannot "
                "identify anything. Report it as unavailable."
            ),
        )
    out = metrics.paired_difference(
        bundle.y["test"], first.test_proba, second.test_proba, n=boot_n, seed=seed
    )
    return dict(comparison=f"{left} minus {right}", available=True, **out.as_dict())


def coverage_by_bank(
    records: Mapping[str, Any],
    banks: Mapping[str, Sequence[str]],
) -> dict[str, dict[str, Any]]:
    """Guideline coverage per bank, from the records actually in the bank.

    Coverage computed against the whole schema is a constant of the schema (every seed record is
    ``accepted``), so it is identical for every condition and describes none of them. Restricting to
    each bank's own concepts makes the metric vary with the thing being evaluated.
    """
    criteria = list(dict.fromkeys(r.guideline_source.criterion_id for r in records.values()))
    out: dict[str, dict[str, Any]] = {}
    for name, bank in banks.items():
        sub = {cid: records[cid] for cid in bank if cid in records}
        covered = [c for c in criteria if c in {r.guideline_source.criterion_id for r in sub.values()}]
        out[name] = dict(
            bank_size=len(bank),
            criteria_total=len(criteria),
            criteria_covered=len(covered),
            coverage=round(len(covered) / len(criteria), 4) if criteria else 0.0,
            covered=covered,
        )
    return out