"""Experimental conditions (final proposal Sec. 6.5) and the Sec. 7.2 primary endpoint.

.. warning::

   **This module evaluates the v1 banks and is retained as the historical path.**
   ``pipeline.run_study`` reproduces ``concepts/versions/bank_v1.json``, whose ``C2`` was
   guideline-derived by construction -- see ``reports/agent_workflow_audit.md`` §4 and
   ``configs/preregistration_v2.md`` §10.2 A13. The repaired generation procedures live in
   ``conditions.py`` and are run by ``scripts/generate_banks.py``; they write to ``bank_v2.json``
   and are **not** yet wired into this module, because doing so would silently replace a
   historical result with a new one. Any condition table produced from this module is a v1
   result and must be labelled as such.

Conditions in the v1 pipeline, all on identical splits and the same frozen encoder:

==============  ==================================================================
``C0``           black-box probe on the image features, no concept bottleneck
``C1``           fixed guideline bank: every annotated checklist concept
``C2``           unconstrained LLM bank, pruned: same pipeline with guideline text withheld
``C3``           guideline-conditioned agent bank, pruned by the Sec. 6.4 Step 5 rules
``C4``           the same guideline-conditioned proposals with pruning omitted
``C-Rule``       the published seven-point score applied directly, no learning
``oracle``       logistic model on the *true* three-level concepts (ceiling, not a condition)
``*_nn``         neural softmax bottleneck variants, averaged over seeds
==============  ==================================================================

In the v1 pipeline ``C2`` differs from ``C3`` only in whether the guideline text was supplied,
which is what the contrast was intended to isolate. Measurement showed it does not: the
candidate list, the instruction and the worked example were guideline-derived in both arms, and
the two banks came out identical. See the warning above.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression

from . import config as cfgmod, metrics, models
from .faithfulness import faithfulness_test, masking_effects

LEVELS = 3


@dataclass
class ConditionResult:
    """A fitted condition together with everything downstream stages need."""

    name: str
    bank: list[str]
    is_concept_based: bool
    n_seeds: int = 1
    test_proba: np.ndarray | None = None
    concept_probabilities: np.ndarray | None = None
    concept_heads: Any = None
    head: Any = None
    classification: dict[str, float] = field(default_factory=dict)
    concept_report: dict[str, Any] = field(default_factory=dict)
    per_seed: list[dict[str, Any]] = field(default_factory=list)
    seed_auroc: list[float] = field(default_factory=list)
    hyperparams: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    representative_seed: int | None = None
    #: The fitted estimator itself, retained so it can be exported as a checkpoint. Held as an
    #: opaque object: nothing downstream may re-fit or mutate it, and the only supported use is
    #: ``confirmatory.export_checkpoints`` serialising its parameters.
    label_model: Any = None
    #: What ``label_model`` consumes: ``projected_features`` for C0, ``concept_probabilities``
    #: for a bottleneck, ``onehot_true_concepts`` for the oracle ceiling.
    label_model_input: str | None = None


# --------------------------------------------------------------------------- baselines


def run_label_only(z_train, y_train, z_valid, y_valid, z_test):
    """C0. Directly image-to-label; deliberately not concept-mediated (Sec. 6.3)."""
    c = models.tune_c(z_train, y_train, z_valid, y_valid)
    head = LogisticRegression(C=c, max_iter=5000).fit(z_train, y_train)
    return head.predict_proba(z_test)[:, 1], dict(C_label=c)


def run_rule_baseline(score_test: np.ndarray) -> np.ndarray:
    """C-Rule. The published seven-point score applied directly, with no learning.

    This is the baseline the Sec. 6.5 condition list omitted: the score the seven concepts
    were designed to implement.
    """
    return np.asarray(score_test, dtype=float)


def run_oracle(levels_train, y_train, levels_valid, y_valid, levels_test):
    """Ceiling for a perfect bottleneck: a label model on the *true* concept levels."""
    train = models.onehot_levels(levels_train)
    valid = models.onehot_levels(levels_valid)
    test = models.onehot_levels(levels_test)
    c = models.tune_c(train, y_train, valid, y_valid)
    head = LogisticRegression(C=c, max_iter=5000).fit(train, y_train)
    return head.predict_proba(test)[:, 1], dict(C_label=c)


# --------------------------------------------------------------------------- linear CBM


def run_linear_cbm(
    name: str,
    bank: Sequence[str],
    concept_ids: Sequence[str],
    levels: dict[str, np.ndarray],
    z: dict[str, np.ndarray],
    y: dict[str, np.ndarray],
) -> ConditionResult:
    """Fit a linear concept bottleneck restricted to ``bank`` and score the test split."""
    indices = [list(concept_ids).index(cid) for cid in bank]
    train_levels, valid_levels, test_levels = (levels[s][:, indices] for s in ("train", "valid", "test"))

    concept_c = models.tune_concept_c(z["train"], train_levels, z["valid"], valid_levels)
    heads = models.fit_concept_heads(z["train"], train_levels, concept_c)
    p_train = models.predict_concepts(heads, z["train"])
    p_valid = models.predict_concepts(heads, z["valid"])
    p_test = models.predict_concepts(heads, z["test"])

    label_c = models.tune_c(p_train, y["train"], p_valid, y["valid"])
    cbm = models.LinearCBM(
        concept_c=concept_c,
        label_c=label_c,
        label_head=LogisticRegression(C=label_c, max_iter=5000).fit(p_train, y["train"]),
    )
    return ConditionResult(
        name=name,
        bank=list(bank),
        is_concept_based=True,
        test_proba=cbm.predict_proba(p_test),
        concept_probabilities=p_test,
        concept_heads=heads,
        head=models.LinearHead(cbm),
        hyperparams=dict(C_concept=concept_c, C_label=label_c, n_concepts=len(bank)),
    )


# --------------------------------------------------------------------------- neural CBM


def run_neural_cbm(
    name: str,
    bank: Sequence[str],
    concept_ids: Sequence[str],
    levels: dict[str, np.ndarray],
    z: dict[str, np.ndarray],
    y: dict[str, np.ndarray],
    device: torch.device | None = None,
) -> ConditionResult:
    """Neural softmax bottleneck over ``CFG['seeds']`` (Sec. 6.9, App. A).

    The seed reported for concept metrics and interventions is the one with median AUROC, so
    a single unlucky run cannot drive the reported numbers. The mean probability across seeds
    is used for the classification table, which is what Sec. 7.1 asks for when reporting
    across seeds.
    """
    device = device or cfgmod.get_device()
    indices = [list(concept_ids).index(cid) for cid in bank]
    train = models._as_tensors(z["train"], levels["train"][:, indices], y["train"])
    valid = models._as_tensors(z["valid"], levels["valid"][:, indices], y["valid"])
    test = models._as_tensors(z["test"], levels["test"][:, indices], y["test"])

    fitted = []
    for seed in cfgmod.CFG["seeds"]:
        model = models.SoftmaxBottleneckModel(z["train"].shape[1], len(bank))
        model, best_epoch = models.train_bottleneck(model, train, valid, True, seed, device)
        head = models.NeuralHead(model, device)
        distributions = models.bottleneck_distributions(model, test, device)
        fitted.append(dict(
            seed=seed,
            best_epoch=best_epoch,
            proba=head.proba(distributions),
            distributions=distributions,
            head=head,
            auroc=metrics.auc(y["test"], head.proba(distributions)),
        ))

    order = sorted(range(len(fitted)), key=lambda i: fitted[i]["auroc"])
    representative = fitted[order[len(order) // 2]]
    return ConditionResult(
        name=name,
        bank=list(bank),
        is_concept_based=True,
        n_seeds=len(fitted),
        test_proba=np.mean([row["proba"] for row in fitted], axis=0),
        concept_probabilities=representative["distributions"],
        head=representative["head"],
        representative_seed=representative["seed"],
        per_seed=[dict(condition=name, seed=r["seed"], best_epoch=r["best_epoch"], auroc=r["auroc"])
                  for r in fitted],
        seed_auroc=[r["auroc"] for r in fitted],
        notes=[f"concept metrics and interventions use seed {representative['seed']} (median AUROC)"],
    )


# --------------------------------------------------------------------------- evaluation


def evaluate_condition(
    result: ConditionResult,
    y_test: np.ndarray,
    levels_test: np.ndarray,
    concept_ids: Sequence[str],
    train_probabilities: np.ndarray | None,
    n_random: int,
    boot_n: int,
    seed: int,
    consistent: np.ndarray | None = None,
) -> None:
    """Attach classification, concept-quality and intervention metrics to a condition.

    ``consistent`` marks test cases whose concept profile is shared by both classes.
    Proposal Sec. 5.4 requires them excluded from the primary faithfulness endpoint
    unless option A is chosen; Sec. 11.4 warns against treating interventions on
    inconsistent profiles as primary evidence of faithfulness.
    """
    result.classification = metrics.classification_metrics(y_test, result.test_proba)
    if result.concept_probabilities is None:
        return

    indices = [list(concept_ids).index(cid) for cid in result.bank]
    truth = levels_test[:, indices]
    predicted = argmax_levels(result.concept_probabilities)
    majority = per_concept_majority(train_probabilities) if train_probabilities is not None else None

    report = metrics.concept_metrics(predicted, truth, result.bank, majority)
    per_concept, _ = masking_effects(
        result.head, y_test, result.concept_probabilities, result.bank, len(result.bank)
    )
    report["masking"] = per_concept
    report["faithfulness"] = faithfulness_test(
        result.head, y_test, result.concept_probabilities, predicted, truth, result.bank,
        n_random=n_random, seed=seed, boot_n=boot_n, consistent=consistent,
    ).as_dict()
    result.concept_report = report


def argmax_levels(probabilities: np.ndarray) -> np.ndarray:
    """(N, K*LEVELS) -> (N, K) argmax level per concept."""
    return probabilities.reshape(len(probabilities), -1, LEVELS).argmax(axis=2)


def per_concept_majority(train_probabilities: np.ndarray) -> np.ndarray:
    """Per-concept majority level, computed independently for each concept column."""
    levels = argmax_levels(train_probabilities)
    return np.array([np.bincount(levels[:, j], minlength=LEVELS).argmax() for j in range(levels.shape[1])])
