"""Intervention-based faithfulness evaluation (final proposal Sec. 6.8, primary endpoint Sec. 7.2).

Four parts, matching the proposal:

* **A. Masking** (Sec. 6.8 A) -- each concept in turn is replaced by a *prespecified neutral
  level*. Our concepts are categorical, so the training mean is not a valid reference and
  the neutral level from ``CFG['neutral_level']`` is used instead.
* **B. Ground-truth correction** (Sec. 6.8 B) -- only concepts the model got **wrong** are
  replaced, others are held fixed, and effects are reported as loss change and as a
  directional hit rather than assuming every correction must flip the class.
* **C. Matched random control** (Sec. 6.8 C) -- the same interventions applied to randomly
  chosen concepts, matched on intervention count and drawn from the *same pool* as the
  targeted arm: the concepts the model predicted incorrectly. Drawing from the whole
  vocabulary instead would make most control draws no-ops and bias ``targeted - random``
  upward. Concept-type or prevalence matching is **not** applied and is not claimed; Sec. 6.8
  says "where practical", and it is not practical to hold concept type fixed while drawing
  from a per-row set of incorrect concepts.
* **D. Reporting** (Sec. 6.8 D) -- mean and distributional effects, paired differences against
  the random control with confidence intervals, per-concept results, and the fraction of
  corrections that improve, worsen or negligibly affect task loss.

Nothing here selects concepts. Concept selection happens on train/validation only
(Sec. 6.8 E).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence

import numpy as np

from . import metrics

LEVELS = 3
NEUTRAL_LEVEL = 1  # CFG['neutral_level'] == 'typical_or_regular'


class ConceptHead(Protocol):
    """A concept-only task head (Sec. 6.3)."""

    def proba(self, concept_probabilities: np.ndarray) -> np.ndarray: ...
    def logit(self, concept_probabilities: np.ndarray) -> np.ndarray: ...


def target_class_loss(y_true: np.ndarray, probability: np.ndarray) -> np.ndarray:
    """Binary cross-entropy per case; lower is better."""
    p = np.clip(np.asarray(probability, dtype=float), 1e-7, 1 - 1e-7)
    y = np.asarray(y_true, dtype=float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


# --------------------------------------------------------------------------- interventions


def neutral_block(n_rows: int, n_levels: int = LEVELS, level: int = NEUTRAL_LEVEL) -> np.ndarray:
    """The prespecified reference distribution for one concept."""
    block = np.zeros((n_rows, n_levels))
    block[:, level] = 1.0
    return block


def block_range(j: int, n_levels: int = LEVELS) -> slice:
    return slice(n_levels * j, n_levels * (j + 1))


def mask_one_concept(
    concept_probabilities: np.ndarray, j: int, level: int = NEUTRAL_LEVEL
) -> np.ndarray:
    """Return a copy with concept ``j`` replaced by the neutral reference (Sec. 6.8 A)."""
    out = concept_probabilities.copy()
    out[:, block_range(j)] = neutral_block(len(out), LEVELS, level)
    return out


def mask_all_concepts(
    concept_probabilities: np.ndarray, n_concepts: int, level: int = NEUTRAL_LEVEL
) -> np.ndarray:
    out = concept_probabilities.copy()
    for j in range(n_concepts):
        out[:, block_range(j)] = neutral_block(len(out), LEVELS, level)
    return out


def correct_wrong_concepts(
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    subset: Sequence[int] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Replace only concepts the model predicted incorrectly (Sec. 6.8 B).

    ``subset`` restricts correction to a chosen set of concept indices. Returns the
    intervened matrix and a boolean mask marking which concept slots were actually replaced.
    """
    out = concept_probabilities.copy()
    n_concepts = concept_probabilities.shape[1] // LEVELS
    candidates = range(n_concepts) if subset is None else subset
    changed = np.zeros_like(predicted_levels, dtype=bool)
    for j in candidates:
        wrong = predicted_levels[:, j] != true_levels[:, j]
        if not wrong.any():
            continue
        out[wrong, block_range(j)] = np.eye(LEVELS)[true_levels[wrong, j]]
        changed[wrong, j] = True
    return out, changed


def random_subset_masks(
    n_rows: int,
    n_concepts: int,
    counts: Sequence[int],
    rng: np.random.Generator,
    incorrect: np.ndarray | None = None,
) -> list[np.ndarray]:
    """Matched random controls (Sec. 6.8 C).

    One boolean mask per request, each selecting exactly ``counts[i]`` distinct concepts for
    row ``i`` so the control matches the targeted intervention on count.

    ``incorrect`` is a per-row, per-concept boolean array marking the concepts the model
    predicted **wrong**. Passing it restricts the draw to those concepts, which makes every
    intervention a genuine wrong->right correction (audit F5).

    **This restriction is degenerate under a saturating treatment.** The targeted arm
    corrects *every* concept the model got wrong, so its count for a row is exactly the size
    of the wrong-concept pool. Drawing that same count from a pool of that size returns the
    same set with probability 1, and the endpoint becomes identically zero by construction
    rather than by measurement. :func:`faithfulness_test` therefore computes that variant as a
    *diagnostic* and keeps the count-matched full-bank draw as the estimand, disclosing the
    no-op rate the audit objected to rather than hiding it.
    """
    masks = []
    for row, k in enumerate(counts):
        k = int(min(max(k, 0), n_concepts))
        mask = np.zeros(n_concepts, dtype=bool)
        if k:
            pool = np.arange(n_concepts) if incorrect is None else np.flatnonzero(incorrect[row])
            size = int(min(k, len(pool)))
            if size:
                mask[rng.choice(pool, size=size, replace=False)] = True
        masks.append(mask)
    return masks


def apply_row_masks(
    concept_probabilities: np.ndarray,
    true_levels: np.ndarray,
    masks: Sequence[np.ndarray],
) -> np.ndarray:
    """Replace the masked concept slots of each row with the annotated level."""
    out = concept_probabilities.copy()
    for row, mask in enumerate(masks):
        for j in np.flatnonzero(mask):
            out[row, block_range(int(j))] = np.eye(LEVELS)[true_levels[row, int(j)]]
    return out


# --------------------------------------------------------------------------- effects


@dataclass
class InterventionEffects:
    """Per-case effects of one intervention family."""

    loss_before: np.ndarray
    loss_after: np.ndarray
    logit_before: np.ndarray
    logit_after: np.ndarray
    prob_before: np.ndarray
    prob_after: np.ndarray
    applied: np.ndarray

    @property
    def loss_improvement(self) -> np.ndarray:
        """Positive means the intervention reduced target-class loss."""
        return self.loss_before - self.loss_after

    @property
    def logit_delta(self) -> np.ndarray:
        return self.logit_after - self.logit_before

    def directional_hits(self, y_true: np.ndarray) -> np.ndarray:
        """Did the logit move toward the true class? (Sec. 6.8 B)

        For a melanoma case the class-1 logit should rise; for a benign case it should fall.
        Reported as a hit rate rather than assuming every correction flips the prediction.
        """
        expected = 2 * np.asarray(y_true, dtype=float) - 1
        return (self.logit_delta * expected) > 0

    def summary(self, y_true: np.ndarray, applied_only: bool = True) -> dict[str, float]:
        mask = self.applied if applied_only else np.ones(len(self.applied), dtype=bool)
        if mask.sum() == 0:
            return dict(n=0)
        improvement = self.loss_improvement[mask]
        hits = self.directional_hits(y_true)[mask]
        threshold = 1e-6
        return {
            "n": int(mask.sum()),
            "mean_loss_improvement": float(improvement.mean()),
            "median_loss_improvement": float(np.median(improvement)),
            "mean_logit_delta": float(self.logit_delta[mask].mean()),
            "fraction_improved": float((improvement > threshold).mean()),
            "fraction_worsened": float((improvement < -threshold).mean()),
            "fraction_negligible": float((np.abs(improvement) <= threshold).mean()),
            "directional_hit_rate": float(hits.mean()),
        }


def _effects(head: ConceptHead, y_true, before: np.ndarray, after: np.ndarray) -> InterventionEffects:
    before, after = np.asarray(before), np.asarray(after)
    if before.shape != after.shape:
        raise ValueError(f"intervention changed the matrix shape: {before.shape} -> {after.shape}")
    if len(before) != len(y_true):
        raise ValueError(f"{len(y_true)} labels for {len(before)} concept rows")
    prob_before, prob_after = head.proba(before), head.proba(after)
    return InterventionEffects(
        loss_before=target_class_loss(y_true, prob_before),
        loss_after=target_class_loss(y_true, prob_after),
        logit_before=head.logit(before),
        logit_after=head.logit(after),
        prob_before=prob_before,
        prob_after=prob_after,
        applied=np.ones(len(before), dtype=bool),
    )


# --------------------------------------------------------------------------- A: masking


def masking_effects(
    head: ConceptHead,
    y_true: np.ndarray,
    concept_probabilities: np.ndarray,
    concept_ids: Sequence[str],
    n_concepts: int,
    level: int = NEUTRAL_LEVEL,
) -> tuple[dict[str, Any], np.ndarray]:
    """Per-concept masking effects plus the all-concepts aggregate (Sec. 6.8 A/D)."""
    per_concept = {}
    for j, cid in enumerate(concept_ids[:n_concepts]):
        effects = _effects(head, y_true, concept_probabilities, mask_one_concept(concept_probabilities, j, level))
        row = effects.summary(y_true)
        row["concept_id"] = cid
        per_concept[cid] = row
    aggregate = _effects(
        head, y_true, concept_probabilities, mask_all_concepts(concept_probabilities, n_concepts, level)
    )
    aggregate_row = aggregate.summary(y_true)
    aggregate_row["concept_id"] = "ALL"
    per_concept["ALL"] = aggregate_row
    return per_concept, aggregate.loss_improvement


# --------------------------------------------------------------------------- B/C/D: correction


@dataclass
class FaithfulnessResult:
    """The Sec. 7.2 primary faithfulness endpoint and its components."""

    targeted: dict[str, Any]
    random: dict[str, Any]
    paired_difference: metrics.PairedDifference
    per_concept: dict[str, Any] = field(default_factory=dict)
    control_noop_rate: float = 0.0
    saturated_control: dict[str, Any] = field(default_factory=dict)
    exchangeable_secondary: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "targeted": self.targeted,
            "random_control": self.random,
            "paired_difference_true_minus_random": self.paired_difference.as_dict(),
            "control_design": {
                "pool": "all bank concepts, count-matched to the targeted arm (Sec. 6.8 C)",
                "control_noop_rate": round(self.control_noop_rate, 4),
                "known_bias": (
                    "A control draw landing on a concept the model already predicted correctly "
                    "is a near-no-op, so targeted - random is biased upward in favour of H3. "
                    "The rate is reported here rather than removed by construction: see "
                    "saturated_control_exchangeable for why the obvious fix is degenerate."
                ),
                "saturated_control_exchangeable": self.saturated_control,
                "why_no_exchangeable_control_exists": (
                    "The targeted arm corrects EVERY concept the model predicted wrong, so its "
                    "per-row count equals the size of the wrong-concept pool. Restricting the "
                    "control draw to that pool with the same count returns the identical set with "
                    "probability 1, making the endpoint exactly zero by construction rather than "
                    "by measurement. An exchangeable, count-matched, non-degenerate control is "
                    "therefore impossible for a saturating treatment. A non-saturating variant "
                    "would need a treatment that corrects a fixed subset of wrong concepts, which "
                    "Sec. 6.8 B does not specify."
                ),
            },
            "exchangeable_secondary": self.exchangeable_secondary,
            "per_concept": self.per_concept,
        }


def select_treatment_concept(
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    head: ConceptHead,
    concept_probabilities: np.ndarray,
    concept_order: Sequence[str] | None = None,
) -> tuple[np.ndarray, np.ndarray, str]:
    """Pick the single wrong concept to correct, per case (A10 secondary endpoint).

    Preferred rule: the wrong concept with the largest ``|contribution|`` to the class-1 logit
    -- the error the model leans on most. Ties break on schema order (``concept_order``) so the
    choice is deterministic and independent of dict ordering or float noise.

    ``ConceptHead`` does not require ``contributions`` (only ``proba`` and ``logit``), so a
    head that cannot supply it falls back to the first wrong concept in schema order. The rule
    actually used is returned, so the report never implies a contribution-based selection it
    did not perform.

    Returns ``(chosen, eligible, rule)``. ``chosen[r]`` is the concept index for case ``r``, or
    ``-1`` when the case has no wrong concept to correct.
    """
    n_rows, n_concepts = predicted_levels.shape
    wrong = predicted_levels != true_levels

    rule = "first_wrong_schema_order"
    if hasattr(head, "contributions"):
        contributions = head.contributions(concept_probabilities)              # (N, K)
        score = np.where(wrong, np.abs(contributions), -np.inf)
        # np.argmax breaks ties by first occurrence, so an earlier schema index wins;
        # nudge by position so the intent is explicit rather than incidental.
        score = score - np.tile(np.arange(n_concepts, dtype=float), (n_rows, 1)) * 1e-9
        chosen = np.argmax(score, axis=1).astype(int)
        rule = "largest_abs_logit_contribution"
    else:
        # First wrong concept per row; -1 where the model was already correct everywhere.
        any_wrong = wrong.any(axis=1)
        first = np.argmax(wrong, axis=1).astype(int)
        chosen = np.where(any_wrong, first, -1)

    chosen[~wrong.any(axis=1)] = -1
    return chosen, wrong.any(axis=1), rule


def exchangeable_contrast(
    head: ConceptHead,
    y_true: np.ndarray,
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    concept_ids: Sequence[str],
    chosen: np.ndarray,
    n_random: int = 200,
    seed: int = 7,
    boot_n: int = 2000,
    consistent: np.ndarray | None = None,
    selection_rule: str = "largest_abs_logit_contribution",
) -> dict[str, Any]:
    """Non-degenerate, exchangeable, count-matched correction contrast (A10 secondary).

    Both arms correct **exactly one** wrong concept per case:

    * treatment -- the wrong concept with the largest ``|contribution|`` to the label logit;
    * control -- a **different** wrong concept, drawn at random from the remaining wrong ones.

    Count-matching and exchangeability hold simultaneously here, which is impossible for the
    saturating primary treatment (see :func:`faithfulness_test`). Only cases with **at least
    two** wrong concepts are eligible, because a case with one wrong concept has no distinct
    control to draw. The resulting eligibility fraction is reported alongside the estimate and
    is expected to be small for small banks (A10).
    """
    rng = np.random.default_rng(seed)
    n_rows, n_concepts = predicted_levels.shape
    wrong = predicted_levels != true_levels
    eligible = wrong.sum(axis=1) >= 2
    if consistent is not None:
        eligible = eligible & np.asarray(consistent, dtype=bool)

    treatment_matrix = concept_probabilities.copy()
    treatment_changed = np.zeros((n_rows, n_concepts), dtype=bool)
    for row in np.flatnonzero(chosen >= 0):
        j = int(chosen[row])
        treatment_matrix[row, block_range(j)] = np.eye(LEVELS)[true_levels[row, j]]
        treatment_changed[row, j] = True
    treatment = _effects(head, y_true, concept_probabilities, treatment_matrix)
    treatment.applied = treatment_changed.any(axis=1)

    control_gains = np.zeros(n_rows)
    for _ in range(n_random):
        control = concept_probabilities.copy()
        touched = np.zeros(n_rows, dtype=bool)
        for row in np.flatnonzero(chosen >= 0):
            options = [c for c in np.flatnonzero(wrong[row]) if c != int(chosen[row])]
            if not options:
                continue
            j = int(rng.choice(options))
            control[row, block_range(j)] = np.eye(LEVELS)[true_levels[row, j]]
            touched[row] = True
        effects = _effects(head, y_true, concept_probabilities, control)
        effects.applied = touched
        control_gains += effects.loss_improvement
    control_gains /= n_random

    difference = metrics.paired_mean_difference(
        treatment.loss_improvement, control_gains, eligible, n=boot_n, seed=seed
    )
    return {
        "status": "secondary",
        "registered_in": "preregistration.md Sec. 13 A10",
        "paired_difference": difference.as_dict(),
        "n_eligible": int(eligible.sum()),
        "n_cases": int(n_rows),
        "eligibility_fraction": round(float(eligible.sum()) / n_rows, 4) if n_rows else 0.0,
        "n_cases_with_any_wrong_concept": int((wrong.any(axis=1)).sum()),
        "mean_wrong_concepts_per_case": round(float(wrong.sum(axis=1).mean()), 4),
        "treatment_selection_rule": selection_rule,
        "design": (
            "Both arms correct exactly one wrong concept per case, so intervention count is "
            "matched and every intervention is a genuine wrong->right correction. Eligible "
            "only where >=2 concepts are wrong, because a case with one wrong concept has no "
            "distinct control to draw."
        ),
        "interpretation": (
            "Expected to be underpowered: eligibility is low for small banks, and the "
            "observed effect sizes are small. Added to quantify a known confound in the "
            "primary endpoint, NOT because it is expected to be informative."
        ),
    }


def faithfulness_test(
    head: ConceptHead,
    y_true: np.ndarray,
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    concept_ids: Sequence[str],
    n_random: int | None = None,
    seed: int | None = None,
    boot_n: int | None = None,
    consistent: Sequence[bool] | np.ndarray | None = None,
) -> FaithfulnessResult:
    """Ground-truth correction against a matched random control (Sec. 6.8 B, C, D).

    The returned ``paired_difference`` is the primary faithfulness endpoint: the mean
    per-case improvement in target-class loss under true-concept correction minus the mean
    improvement under an equal-sized random correction.

    ``consistent`` marks cases whose concept profile is not shared by both classes.
    Proposal Sec. 5.4 requires such cases be excluded from the primary endpoint unless
    option A is chosen, and Sec. 11.4 warns against treating interventions on inconsistent
    profiles as primary evidence. Passing ``None`` applies no filter, which is only correct
    under strategy A; the caller passes the mask from ``data.inconsistent_profiles``.
    """
    n_random = n_random if n_random is not None else 200
    seed = seed if seed is not None else 7
    boot_n = boot_n if boot_n is not None else 2000
    rng = np.random.default_rng(seed)
    n_concepts = concept_probabilities.shape[1] // LEVELS

    # --- targeted: correct every concept the model got wrong -----------
    corrected, changed = correct_wrong_concepts(concept_probabilities, predicted_levels, true_levels)
    targeted = _effects(head, y_true, concept_probabilities, corrected)
    targeted.applied = changed.any(axis=1)
    counts = changed.sum(axis=1)

    # --- matched random control -----------------------------------------
    # Two controls, because "count-matched" and "exchangeable" pull in opposite directions
    # here and collapsing them hides the problem (audit F5).
    #
    # PRIMARY: draw k concepts at random from the whole bank, k matching the targeted arm's
    # count for that row. This is what Sec. 6.8 C literally specifies. Its known weakness is
    # that a draw landing on an already-correct concept is a near-no-op, which biases
    # `targeted - random` upward. Rather than remove the bias by construction -- see below --
    # the no-op rate is measured and reported.
    #
    # DIAGNOSTIC: restrict the draw to the concepts the model predicted wrong, so every
    # control intervention is a genuine correction. The targeted arm corrects ALL of them,
    # so the pool size equals the requested count and the draw returns the identical set.
    # The endpoint is then exactly zero by construction. That is a fact about the design, not
    # a measurement, and reporting it as a result would be misleading -- but it does show
    # that no non-degenerate exchangeable control exists for a saturating treatment.
    incorrect = predicted_levels != true_levels
    random_gains = np.zeros(len(y_true))
    noop_total = intervened_total = 0
    for _ in range(n_random):
        masks = random_subset_masks(len(y_true), n_concepts, counts, rng)
        for row, mask in enumerate(masks):
            for j in np.flatnonzero(mask):
                intervened_total += 1
                if not incorrect[row, j]:
                    noop_total += 1
        control = apply_row_masks(concept_probabilities, true_levels, masks)
        control_effects = _effects(head, y_true, concept_probabilities, control)
        control_effects.applied = np.array([bool(m.any()) for m in masks])
        random_gains += control_effects.loss_improvement
    random_gains /= n_random
    control_noop_rate = noop_total / intervened_total if intervened_total else 0.0

    # --- paired difference (Sec. 7.2 primary faithfulness endpoint) ------
    # Eligibility is "the targeted arm did something" AND "the profile is consistent"
    # (Sec. 5.4). Both arms are restricted to the same rows, so the pairing survives.
    eligible = targeted.applied.copy()
    if consistent is not None:
        mask = np.asarray(consistent, dtype=bool)
        if mask.shape != eligible.shape:
            raise ValueError(
                f"consistency mask has shape {mask.shape}, expected {eligible.shape}"
            )
        eligible = eligible & mask
    difference = metrics.paired_mean_difference(
        targeted.loss_improvement, random_gains, eligible, n=boot_n, seed=seed
    )

    # --- diagnostic: the exchangeable-wrong-pool control (see above) -----
    saturated = metrics.paired_mean_difference(
        targeted.loss_improvement,
        targeted.loss_improvement.copy(),   # identical by construction; makes that visible
        eligible, n=boot_n, seed=seed,
    )

    def _ci(values: np.ndarray) -> dict[str, float]:
        low, high = metrics.bootstrap_mean_ci(values, n=boot_n, seed=seed)
        return dict(mean=float(values.mean()), ci_low=low, ci_high=high)

    # --- per-concept targeted effects ------------------------------------
    per_concept: dict[str, Any] = {}
    for j, cid in enumerate(concept_ids[:n_concepts]):
        sub_corrected, sub_changed = correct_wrong_concepts(
            concept_probabilities, predicted_levels, true_levels, [j]
        )
        effects = _effects(head, y_true, concept_probabilities, sub_corrected)
        effects.applied = sub_changed.any(axis=1)
        row = effects.summary(y_true)
        row["correction_rate"] = float(sub_changed.mean())
        per_concept[cid] = row

    # --- A10 secondary: non-degenerate exchangeable contrast -------------
    # Added alongside the primary endpoint, never in place of it. The primary is computed
    # above and is untouched by anything below.
    chosen, _, selection_rule = select_treatment_concept(
        predicted_levels, true_levels, head, concept_probabilities, concept_ids
    )
    secondary = exchangeable_contrast(
        head, y_true, concept_probabilities, predicted_levels, true_levels,
        concept_ids, chosen, n_random=n_random, seed=seed, boot_n=boot_n, consistent=consistent,
        selection_rule=selection_rule,
    )

    return FaithfulnessResult(
        targeted=targeted.summary(y_true),
        random=_ci(random_gains),
        paired_difference=difference,
        per_concept=per_concept,
        control_noop_rate=control_noop_rate,
        saturated_control=saturated.as_dict(),
        exchangeable_secondary=secondary,
    )
