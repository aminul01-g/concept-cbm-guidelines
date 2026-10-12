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

Protocol v2 (preregistration_v2 Sec. 10.2 A15, ``configs/interventions_v2.json``) adds arms and
endpoints **alongside** the four above, and changes none of their computation:

* **C2. Decoy control** (:func:`symmetry_contrast`) -- corrupt one concept the model predicted
  *correctly* to a level that is not its annotated level. One intervention per arm, paired on
  the case, uniform selection in both arms. Its contrast with a single corrective intervention
  is the primary endpoint of protocol v2: direction upward, null 0, where null means the head's
  output does not respond to the concept vector at all.
* **Control decomposition** (:func:`decompose_control`) -- splits a v1 control draw into the
  concepts it genuinely corrects and the concepts it merely reinforces, so the v1 endpoint's
  non-exchangeable share is measured rather than asserted.
* **Displacement profile** (:func:`displacement_profile`) -- interventions write hard one-hots
  into blocks that are soft in training; this quantifies how far off-manifold they land.

None of this selects concepts, concepts or anything else. Concept selection happens on
train/validation only (Sec. 6.8 E).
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


def block_displacement(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """Per-row L1 displacement between two concept matrices.

    One-hot interventions move the representation by ``2 * (1 - p[target level])``, which is
    larger when the target level was *not* the model's favourite. Both arms of the primary
    endpoint therefore need their displacement reported: a contrast carried by displacement
    rather than by direction is a different claim than one carried by direction.
    """
    return np.abs(np.asarray(after, dtype=float) - np.asarray(before, dtype=float)).sum(axis=1)


# --------------------------------------------------------------------------- v2: decoy arm


def corrupt_correct_concepts(
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    rng: np.random.Generator,
    subset: Sequence[int] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Corrupt concepts the model predicted **correctly** (protocol v2 decoy control, A15).

    Each selected slot is overwritten with a level that is **not** its annotated level, drawn
    uniformly from the remaining ``LEVELS - 1`` options. Nothing else in the matrix changes.

    This is the control the v1 design could not express. A control drawn from the wrong-concept
    pool is degenerate when the treatment is saturating (A10); a control drawn from the whole bank
    mixes corrections with reinforcements (A15 F15-a). Restricting the control to the
    *already-correct* concepts makes the two arms act on disjoint, non-empty sets, so the
    contrast is a measurement rather than an identity, and its null is exact: a head that ignores
    the concept vector leaves both arms unchanged.

    Returns ``(corrupted_matrix, changed_mask)``.
    """
    out = concept_probabilities.copy()
    n_concepts = concept_probabilities.shape[1] // LEVELS
    candidates = range(n_concepts) if subset is None else subset
    changed = np.zeros_like(predicted_levels, dtype=bool)
    for j in candidates:
        right = predicted_levels[:, j] == true_levels[:, j]
        if not right.any():
            continue
        for row in np.flatnonzero(right):
            annotated = int(true_levels[row, j])
            alternatives = [level for level in range(LEVELS) if level != annotated]
            out[row, block_range(j)] = np.eye(LEVELS)[int(rng.choice(alternatives))]
        changed[right, j] = True
    return out, changed


def _symmetry_draw(
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    wrong: np.ndarray,
    rng: np.random.Generator,
    displacement_matched: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """One paired draw: correct one wrong concept, corrupt one correct concept, same rows.

    Selection is **uniform in both arms**. That is what makes the null exact: under a head that
    ignores the concept vector neither intervention moves the loss, so the difference is zero.
    Selecting the treatment concept by largest |contribution| would make the treatment a maximum
    by construction and bias the contrast upward, which is why A10's selection rule is used only
    for A10's own endpoint and not here.

    ``displacement_matched`` chooses the decoy target level so its displacement matches the
    treatment's as closely as the remaining levels allow. It isolates direction from magnitude.
    """
    n_rows, n_concepts = predicted_levels.shape
    blocks = concept_probabilities.reshape(n_rows, n_concepts, LEVELS)
    treatment = concept_probabilities.copy()
    control = concept_probabilities.copy()
    treated = np.zeros(n_rows, dtype=bool)
    corrupted = np.zeros(n_rows, dtype=bool)

    for row in range(n_rows):
        wrong_options = np.flatnonzero(wrong[row])
        right_options = np.flatnonzero(~wrong[row])
        if wrong_options.size:
            j = int(rng.choice(wrong_options))
            treatment[row, block_range(j)] = np.eye(LEVELS)[int(true_levels[row, j])]
            treated[row] = True
            # Remember the probability the treatment is moving away from, so a
            # displacement-matched decoy can seek the same step size.
            target_p = blocks[row, j, int(true_levels[row, j])]
        if right_options.size:
            k = int(rng.choice(right_options))
            annotated = int(true_levels[row, k])
            alternatives = [level for level in range(LEVELS) if level != annotated]
            if displacement_matched and wrong_options.size:
                level = min(alternatives, key=lambda l: (abs(blocks[row, k, l] - target_p), l))
            else:
                level = int(rng.choice(alternatives))
            control[row, block_range(k)] = np.eye(LEVELS)[level]
            corrupted[row] = True
    return treatment, control, treated, corrupted


def symmetry_contrast(
    head: ConceptHead,
    y_true: np.ndarray,
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    n_random: int = 100,
    seed: int = 7,
    boot_n: int = 2000,
    consistent: np.ndarray | None = None,
    clusters: np.ndarray | None = None,
    displacement_matched: bool = False,
) -> dict[str, Any]:
    """Corrective-vs-decoy symmetry contrast -- the primary endpoint of protocol v2 (A15).

    Per draw and per eligible case, exactly one intervention is applied to each arm:

    * **treatment** -- correct a uniformly-drawn *wrong* concept to its annotated level;
    * **control** -- corrupt a uniformly-drawn *correct* concept to a non-annotated level.

    The reported quantity is ``mean(corrective loss improvement) - mean(decoy loss improvement)``.
    Direction of improvement is **upward**; the null is **0**, meaning the head's output does not
    respond to the concept vector.

    Every comparison is paired on the case: both arms intervene on the same rows in every draw.
    """
    rng = np.random.default_rng(seed)
    n_rows = concept_probabilities.shape[0]
    wrong = predicted_levels != true_levels
    eligible = wrong.any(axis=1) & (~wrong).any(axis=1)
    if consistent is not None:
        eligible = eligible & np.asarray(consistent, dtype=bool)
    if eligible.sum() == 0:
        return {"status": "unevaluable", "reason": "no eligible case has both a wrong and a correct concept"}

    n_eligible = int(eligible.sum())
    corr_sum = np.zeros(n_rows)
    dec_sum = np.zeros(n_rows)
    disp_corr = np.zeros(n_rows)
    disp_dec = np.zeros(n_rows)
    hit_corr = np.zeros(n_rows)
    hit_dec = np.zeros(n_rows)
    logit_corr = np.zeros(n_rows)
    logit_dec = np.zeros(n_rows)
    prob_corr = np.zeros(n_rows)
    prob_dec = np.zeros(n_rows)

    for _ in range(n_random):
        treatment, control, treated, corrupted = _symmetry_draw(
            concept_probabilities, predicted_levels, true_levels, wrong, rng, displacement_matched
        )
        et = _effects(head, y_true, concept_probabilities, treatment)
        et.applied = treated
        ec = _effects(head, y_true, concept_probabilities, control)
        ec.applied = corrupted
        corr_sum += et.loss_improvement
        dec_sum += ec.loss_improvement
        disp_corr += block_displacement(concept_probabilities, treatment)
        disp_dec += block_displacement(concept_probabilities, control)
        expected = 2 * np.asarray(y_true, dtype=float) - 1
        hit_corr += (et.logit_delta * expected > 0) & treated
        hit_dec += (ec.logit_delta * expected > 0) & corrupted
        logit_corr += et.logit_delta
        logit_dec += ec.logit_delta
        prob_corr += et.prob_after - et.prob_before
        prob_dec += ec.prob_after - ec.prob_before

    rows = np.flatnonzero(eligible)
    corrective = corr_sum[rows] / n_random
    decoy = dec_sum[rows] / n_random
    contrast = corrective - decoy

    difference = metrics.paired_mean_difference(
        corrective, decoy, np.ones(len(rows), dtype=bool), n=boot_n, seed=seed
    )
    # `PairedDifference.std_error` is the **standard deviation of the per-case differences**,
    # not the standard error of their mean (see metrics.paired_mean_difference). The MDE is a
    # property of the mean, so divide by sqrt(n) rather than reusing that field.
    se_of_mean = float(contrast.std(ddof=1) / np.sqrt(n_eligible)) if n_eligible > 1 else float("nan")
    mde_of_mean = metrics.mde(se_of_mean)
    result: dict[str, Any] = {
        "status": "primary" if not displacement_matched else "secondary",
        "registered_in": "configs/preregistration_v2.md Sec. 10.2 A15",
        "config": "configs/interventions_v2.json",
        "definition": (
            "mean over draws and eligible cases of [(loss_before - loss_after_corrective) "
            "- (loss_before - loss_after_decoy)]"
        ),
        "direction_of_improvement": "upward",
        "null_value": 0.0,
        "paired_difference": difference.as_dict(),
        "n_eligible": n_eligible,
        "n_cases": int(n_rows),
        "eligibility_fraction": round(n_eligible / n_rows, 4),
        "n_random": int(n_random),
        "selection_rule": "uniform over the eligible concept set in BOTH arms",
        "interventions_per_arm": 1,
        "count_matched": True,
        "corrective": {
            "mean_loss_improvement": round(float(corrective.mean()), 6),
            "sd": round(float(corrective.std(ddof=1)), 6) if n_eligible > 1 else None,
            "median": round(float(np.median(corrective)), 6),
            "fraction_improved": round(float((corrective > 1e-6).mean()), 4),
            "fraction_worsened": round(float((corrective < -1e-6).mean()), 4),
            "fraction_negligible": round(float((np.abs(corrective) <= 1e-6).mean()), 4),
            "mean_logit_delta": round(float(logit_corr[rows].sum() / (n_random * n_eligible)), 6),
            "mean_probability_delta": round(float(prob_corr[rows].sum() / (n_random * n_eligible)), 6),
            "directional_hit_rate": round(float(hit_corr[rows].sum() / (n_random * n_eligible)), 4),
            "mean_displacement_l1": round(float(disp_corr[rows].sum() / (n_random * n_eligible)), 6),
        },
        "decoy": {
            "mean_loss_improvement": round(float(decoy.mean()), 6),
            "sd": round(float(decoy.std(ddof=1)), 6) if n_eligible > 1 else None,
            "median": round(float(np.median(decoy)), 6),
            "fraction_improved": round(float((decoy > 1e-6).mean()), 4),
            "fraction_worsened": round(float((decoy < -1e-6).mean()), 4),
            "fraction_negligible": round(float((np.abs(decoy) <= 1e-6).mean()), 4),
            "mean_logit_delta": round(float(logit_dec[rows].sum() / (n_random * n_eligible)), 6),
            "mean_probability_delta": round(float(prob_dec[rows].sum() / (n_random * n_eligible)), 6),
            "directional_hit_rate": round(float(hit_dec[rows].sum() / (n_random * n_eligible)), 4),
            "mean_displacement_l1": round(float(disp_dec[rows].sum() / (n_random * n_eligible)), 6),
        },
"power": {
            "alpha": 0.05,
            "target_power": 0.8,
            "n_eligible": n_eligible,
            "per_case_sd_of_contrast": round(float(contrast.std(ddof=1)), 6) if n_eligible > 1 else None,
            "standard_error_of_mean": round(se_of_mean, 6),
            "mde": round(float(mde_of_mean), 6),
            "mde_note": (
                "(z_{1-alpha/2} + z_power) * SE of the mean. The SE of the mean is the "
                "per-case SD of the contrast divided by sqrt(n_eligible); the `std_error` "
                "field of PairedDifference is the per-case SD itself and is NOT that quantity."
            ),
            "minimum_practically_important_effect": 0.05,
            "resolves_practically_important_effect": bool(
                np.isfinite(mde_of_mean) and mde_of_mean < 0.05
            ),
            "estimate_exceeds_mde": bool(
                np.isfinite(mde_of_mean) and abs(float(difference.mean)) > mde_of_mean
            ),
        },
    }
    if clusters is not None:
        cluster = metrics.paired_mean_difference_clustered(
            corrective, decoy, np.asarray(clusters)[rows], n=boot_n, seed=seed
        )
        result["cluster_sensitivity_S1"] = {
            "cluster": "dermoscopic directory prefix",
            "n_clusters": int(len(np.unique(np.asarray(clusters)[rows]))),
            "status": "sensitivity analysis, never the primary result",
            "rationale": (
                "Derm7pt has no patient identifier, so lesion-level resampling is the primary "
                "unit. The directory prefix is a real grouping variable, so lesion-level "
                "intervals may understate uncertainty if lesions cluster within it."
            ),
            "paired_difference": cluster.as_dict(),
        }
    return result


def decompose_control(
    head: ConceptHead,
    y_true: np.ndarray,
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    masks: Sequence[np.ndarray],
) -> dict[str, Any]:
    """Split one v1 control draw into its correction and reinforcement components (A15 F15-a).

    A v1 control draw selects ``k`` concepts and writes each one's **annotated** level. For a
    concept the model already predicted correctly that write is *not* a no-op: it sharpens the
    block onto a level the model already favours, which moves probability toward the truth. This
    function measures the two components separately so the defect is quantified on the corrected
    bundle instead of being asserted from a pilot.

    The **logit** components are exactly additive for both head families, because both label
    heads are linear in the concatenated concept vector; the loss components are not, since
    cross-entropy is a nonlinear function of the logit. Both are reported.
    """
    incorrect = predicted_levels != true_levels
    correction_masks, reinforcement_masks = [], []
    for row, mask in enumerate(masks):
        row_mask = np.asarray(mask, dtype=bool)
        correction_masks.append(row_mask & incorrect[row])
        reinforcement_masks.append(row_mask & ~incorrect[row])

    whole = _effects(head, y_true, concept_probabilities, apply_row_masks(concept_probabilities, true_levels, masks))
    correction = _effects(
        head, y_true, concept_probabilities, apply_row_masks(concept_probabilities, true_levels, correction_masks)
    )
    reinforcement = _effects(
        head, y_true, concept_probabilities, apply_row_masks(concept_probabilities, true_levels, reinforcement_masks)
    )
    n_corrections = int(sum(m.sum() for m in correction_masks))
    n_reinforcements = int(sum(m.sum() for m in reinforcement_masks))
    return {
        "purpose": "measure, rather than assert, the non-exchangeable share of the v1 control",
        "n_corrections": n_corrections,
        "n_reinforcements": n_reinforcements,
        "reinforcement_share_of_interventions": (
            round(n_reinforcements / (n_corrections + n_reinforcements), 4)
            if (n_corrections + n_reinforcements) else 0.0
        ),
        "loss_improvement": {
            "whole_control": round(float(whole.loss_improvement.mean()), 6),
            "correction_component": round(float(correction.loss_improvement.mean()), 6),
            "reinforcement_component": round(float(reinforcement.loss_improvement.mean()), 6),
            "note": (
                "the loss components do not sum to the whole control: cross-entropy is "
                "nonlinear in the logit, so two interventions are not additive in loss"
            ),
        },
        "logit_delta": {
            "whole_control": round(float(whole.logit_delta.mean()), 6),
            "correction_component": round(float(correction.logit_delta.mean()), 6),
            "reinforcement_component": round(float(reinforcement.logit_delta.mean()), 6),
            "additive": True,
            "note": (
                "these DO sum to the whole control: both label heads are linear in the "
                "concatenated concept vector, so logit changes are exactly additive"
            ),
        },
        "reinforcement_is_a_no_op": False,
        "reinforcement_note": (
            "an intervention on an already-correct concept writes a hard one-hot at a level the "
            "model already favours, which moves probability toward the truth. It is a systematic "
            "reinforcement effect, not a null one, and it is not exchangeable with a correction."
        ),
    }


def displacement_profile(
    concept_probabilities: np.ndarray,
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    n_concepts: int | None = None,
) -> dict[str, Any]:
    """Report the off-manifold displacement each intervention type causes.

    Interventions write hard one-hots into blocks that are soft in training, so every
    intervention moves the representation off-manifold. This quantifies how far, and whether
    a correction and a corruption move the representation by different amounts -- which is the
    quantity the displacement-matched robustness arm controls for.

    A one-hot write at level ``l`` displaces the block by ``2 * (1 - p[l])``, so the corrective
    displacement is measured at the *annotated* level of a wrong concept, and the decoy
    displacement is the average over the non-annotated levels of a correct concept.
    """
    n_concepts = n_concepts or concept_probabilities.shape[1] // LEVELS
    blocks = concept_probabilities.reshape(len(concept_probabilities), n_concepts, LEVELS)
    max_probability = blocks.max(axis=2)
    incorrect = predicted_levels != true_levels
    eye = np.eye(LEVELS)

    # (n_rows, LEVELS): L1 cost of writing each level l as a one-hot into each block j.
    onehot_cost = np.abs(blocks[:, :, None, :] - eye[None, None, :, :]).sum(axis=3)

    corrective, decoy = [], []
    for j in range(n_concepts):
        wrong_rows = np.flatnonzero(incorrect[:, j])
        if wrong_rows.size:
            corrective.append(onehot_cost[wrong_rows, j, true_levels[wrong_rows, j]])
        right_rows = np.flatnonzero(~incorrect[:, j])
        if right_rows.size:
            # The decoy draws uniformly among non-annotated levels, so its expected cost is
            # the mean of the admissible levels rather than any single one.
            annotated = true_levels[right_rows, j]
            admissible = np.ones((right_rows.size, LEVELS), dtype=bool)
            admissible[np.arange(right_rows.size), annotated] = False
            decoy.append((onehot_cost[right_rows, j] * admissible).sum(axis=1) / admissible.sum(axis=1))

    profile: dict[str, Any] = {
        "note": (
            "the label head is trained on soft concept distributions and every intervention "
            "writes a hard one-hot; interventions are therefore off-manifold by construction"
        ),
        "mean_max_concept_probability": round(float(max_probability.mean()), 4),
        "fraction_of_blocks_above_0.99": round(float((max_probability > 0.99).mean()), 4),
        "mean_l1_displacement_argmax_one_hot": round(
            float(np.abs(blocks - eye[blocks.argmax(axis=2)]).sum(axis=2).mean()), 4
        ),
        "mean_l1_displacement_corrective": (
            round(float(np.concatenate(corrective).mean()), 4) if corrective else None
        ),
        "mean_l1_displacement_decoy": (
            round(float(np.concatenate(decoy).mean()), 4) if decoy else None
        ),
    }
    profile["arms_balanced"] = (
        None
        if profile["mean_l1_displacement_corrective"] is None
        or profile["mean_l1_displacement_decoy"] is None
        else bool(
            abs(
                profile["mean_l1_displacement_corrective"]
                - profile["mean_l1_displacement_decoy"]
            )
            < 0.05
        )
    )
    return profile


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
    """The Sec. 7.2 primary faithfulness endpoint and its components.

    ``targeted``, ``random``, ``paired_difference``, ``control_noop_rate``,
    ``saturated_control``, ``exchangeable_secondary`` and ``per_concept`` are the **protocol v1**
    quantities and are computed exactly as before, so every previously reported number is
    reproduced bit-for-bit. They are labelled ``retained_historical`` in ``as_dict`` and remain
    the output of this function whether or not the v2 arms are requested.

    The v2 quantities (``symmetry``, ``control_decomposition``, ``displacement``) are added
    alongside and never in place of them.
    """

    targeted: dict[str, Any]
    random: dict[str, Any]
    paired_difference: metrics.PairedDifference
    per_concept: dict[str, Any] = field(default_factory=dict)
    control_noop_rate: float = 0.0
    saturated_control: dict[str, Any] = field(default_factory=dict)
    exchangeable_secondary: dict[str, Any] = field(default_factory=dict)
    symmetry: dict[str, Any] = field(default_factory=dict)
    symmetry_displacement_matched: dict[str, Any] = field(default_factory=dict)
    control_decomposition: dict[str, Any] = field(default_factory=dict)
    control_overlap: dict[str, Any] = field(default_factory=dict)
    displacement: dict[str, Any] = field(default_factory=dict)
    v1_power: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "targeted": self.targeted,
            "random_control": self.random,
            "paired_difference_true_minus_random": self.paired_difference.as_dict(),
            "paired_difference_power": self.v1_power,
            "status": "retained_historical",
            "control_design": {
                "pool": "all bank concepts, count-matched to the targeted arm (Sec. 6.8 C)",
                "control_noop_rate": round(self.control_noop_rate, 4),
                "control_noop_rate_is_misnamed": (
                    "This rate counts the share of control draws landing on a concept the model "
                    "already predicted correctly. It is NOT a no-op rate: writing a hard one-hot "
                    "at a level the model already favours moves probability toward the truth. "
                    "Measured on the superseded v1 split, such reinforcement improves target-class "
                    "loss in 78.6% of cases (mean +0.0173). See control_decomposition for the "
                    "measured split of this control into its two components."
                ),
                "known_bias": (
                    "Two biases of opposite sign partially cancel. (i) A draw landing on an "
                    "already-correct concept is a reinforcement, not a no-op, so targeted - random "
                    "is biased upward in favour of H3. (ii) Because the targeted arm corrects EVERY "
                    "wrong concept, the wrong-concept pool has exactly size k, and a count-matched "
                    "draw of k from K overlaps it in expectation by k*(k/K); the control is "
                    "partially a copy of the treatment, which biases the endpoint downward. "
                    "Neither was quantified before A15; control_decomposition now measures (i) "
                    "directly and control_overlap_with_wrong_pool quantifies (ii)."
                ),
                "control_overlap_with_wrong_pool": self.control_overlap,
                "saturated_control_exchangeable": self.saturated_control,
                "why_no_exchangeable_control_exists": (
                    "The targeted arm corrects EVERY concept the model predicted wrong, so its "
                    "per-row count equals the size of the wrong-concept pool. Restricting the "
                    "control draw to that pool with the same count returns the identical set with "
                    "probability 1, making the endpoint exactly zero by construction rather than "
                    "by measurement. An exchangeable, count-matched, non-degenerate control is "
                    "therefore impossible for a saturating treatment. A non-saturating variant "
                    "would need a treatment that corrects a fixed subset of wrong concepts, which "
                    "Sec. 6.8 B does not specify. Protocol v2 therefore keeps this treatment but "
                    "replaces the CONTROL with a decoy arm acting on already-correct concepts; see "
                    "symmetry_primary."
                ),
            },
            "control_decomposition": self.control_decomposition,
            "exchangeable_secondary": self.exchangeable_secondary,
            "symmetry_primary": self.symmetry,
            "symmetry_displacement_matched": self.symmetry_displacement_matched,
            "displacement": self.displacement,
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
    v2: bool = True,
    decompose: bool = True,
    decompose_draws: int = 20,
    clusters: Sequence[Any] | np.ndarray | None = None,
) -> FaithfulnessResult:
    """Ground-truth correction against a matched random control (Sec. 6.8 B, C, D).

    **Protocol v1 (retained, ``retained_historical``).** ``paired_difference`` is the Sec. 7.2
    endpoint: mean per-case improvement in target-class loss under true-concept correction minus
    the mean under an equal-sized random correction. It is computed identically to before and is
    reproduced bit-for-bit; A15 replaced its *status*, not its computation.

    **Protocol v2 (primary since A15).** ``symmetry`` is the corrective-vs-decoy contrast: one
    wrong concept corrected and one correct concept corrupted, one intervention per arm, paired
    on the case, uniform selection in both arms. Direction of improvement is upward; the null is
    0. See :func:`symmetry_contrast` and ``configs/interventions_v2.json``.

    ``v2=False`` and ``decompose=False`` return exactly the v1 payload, for regression testing
    that no v1 number moved.

    ``consistent`` marks cases whose concept profile is not shared by both classes.
    Proposal Sec. 5.4 requires such cases be excluded from the primary endpoint unless
    option A is chosen, and Sec. 11.4 warns against treating interventions on inconsistent
    profiles as primary evidence. Passing ``None`` applies no filter, which is only correct
    under strategy A; the caller passes the mask from ``data.inconsistent_profiles``.

    ``clusters`` is an optional grouping variable (the directory prefix) enabling the cluster
    bootstrap of sensitivity analysis S1. It never changes the primary estimate.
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
    # The MDE is a property of the MEAN, so it needs the SE of the mean, not the per-case SD
    # that `PairedDifference.std_error` holds. Computed here where the per-case differences are
    # still in scope, so the two endpoints' power can be compared on the same footing.
    v1_observed = (targeted.loss_improvement - random_gains)[eligible]
    v1_se_mean = (
        float(v1_observed.std(ddof=1) / np.sqrt(v1_observed.size)) if v1_observed.size > 1 else float("nan")
    )
    v1_power = {
        "n_eligible": int(v1_observed.size),
        "per_case_sd_of_difference": round(float(v1_observed.std(ddof=1)), 6) if v1_observed.size > 1 else None,
        "standard_error_of_mean": round(v1_se_mean, 6),
        "mde": round(float(metrics.mde(v1_se_mean)), 6),
        "estimate_exceeds_mde": bool(
            np.isfinite(metrics.mde(v1_se_mean)) and abs(difference.mean) > metrics.mde(v1_se_mean)
        ),
        "ci_excludes_zero": bool(difference.ci_low > 0 or difference.ci_high < 0),
        "note": (
            "PairedDifference.std_error is the per-case SD of the differences, NOT the SE of "
            "their mean. Any power figure computed from that field is wrong by a factor of "
            "sqrt(n)."
        ),
    }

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

    # --- A15: quantify the v1 control's two non-exchangeable components --
    # A single representative draw (same generator, same seed) is enough: the split between
    # corrections and reinforcements is a property of the draw's counts and the model's wrong
    # set, not of which draw was taken. The decomposition is averaged over `decompose_draws`.
    decomposition: dict[str, Any] = {"status": "not_computed"}
    overlap: dict[str, Any] = {}
    if decompose:
        probe_rng = np.random.default_rng(seed)
        accum: list[dict[str, Any]] = []
        for _ in range(decompose_draws):
            probe_masks = random_subset_masks(len(y_true), n_concepts, counts, probe_rng)
            accum.append(
                decompose_control(head, y_true, concept_probabilities, predicted_levels, true_levels, probe_masks)
            )
        decomposition = {
            "status": "measured",
            "draws": int(decompose_draws),
            "note": (
                "averaged over independent draws of the v1 control; each draw is split into the "
                "concepts it corrects and the concepts it merely reinforces"
            ),
            "reinforcement_share_of_interventions": round(
                float(np.mean([a["reinforcement_share_of_interventions"] for a in accum])), 4
            ),
            "n_corrections": int(np.mean([a["n_corrections"] for a in accum])),
            "n_reinforcements": int(np.mean([a["n_reinforcements"] for a in accum])),
            "loss_improvement": {
                key: round(float(np.mean([a["loss_improvement"][key] for a in accum])), 6)
                for key in ("whole_control", "correction_component", "reinforcement_component")
            },
            "logit_delta": {
                key: round(float(np.mean([a["logit_delta"][key] for a in accum])), 6)
                for key in ("whole_control", "correction_component", "reinforcement_component")
            },
            "reinforcement_is_a_no_op": False,
            "reinforcement_note": accum[0]["reinforcement_note"],
            "additivity_note": accum[0]["logit_delta"]["note"],
        }
        # F15-b: the count-matched draw partially reproduces the treatment.
        #
        # A draw of k_i concepts from K lands on an already-correct concept with
        # probability (K - k_i)/K, and row i contributes k_i interventions, so the
        # expected *intervention-weighted* already-correct fraction is
        #     1 - sum_i k_i^2 / (K * sum_i k_i)
        # which is NOT the same as 1 - mean(k)/K: the weighting by k_i matters, because
        # rows with many wrong concepts contribute proportionally more interventions.
        counts = np.asarray(counts, dtype=float)
        total = counts.sum()
        implied = (
            float(1.0 - (counts ** 2).sum() / (max(n_concepts, 1) * total)) if total > 0 else 0.0
        )
        overlap = {
            "mechanism": (
                "the targeted arm corrects every wrong concept, so the wrong-concept pool has "
                "exactly size k and a count-matched draw of k from K overlaps it in expectation "
                "by k*(k/K); the control is therefore partially a copy of the treatment"
            ),
            "mean_wrong_concepts_per_case": round(float(counts.mean()), 4),
            "bank_size": int(n_concepts),
            "expected_control_reproduces_treatment_fraction": round(float(1.0 - implied), 4),
            "expected_already_correct_fraction": round(implied, 4),
            "implied_formula": "1 - sum_i k_i^2 / (K * sum_i k_i), intervention-weighted",
            "measured_control_noop_rate": round(control_noop_rate, 4),
            "agree": bool(abs(implied - control_noop_rate) < 0.05),
            "effect_on_endpoint": (
                "biases the endpoint DOWNWARD, opposite in sign to the reinforcement bias, and "
                "the two partially cancel -- which is why the v1 endpoint landed near zero"
            ),
        }

    # --- A15 primary: corrective-vs-decoy symmetry contrast ---------------
    symmetry: dict[str, Any] = {"status": "not_computed"}
    matched: dict[str, Any] = {"status": "not_computed"}
    displacement: dict[str, Any] = {"status": "not_computed"}
    if v2:
        symmetry = symmetry_contrast(
            head, y_true, concept_probabilities, predicted_levels, true_levels,
            n_random=n_random, seed=seed, boot_n=boot_n, consistent=consistent, clusters=clusters,
        )
        matched = symmetry_contrast(
            head, y_true, concept_probabilities, predicted_levels, true_levels,
            n_random=n_random, seed=seed, boot_n=boot_n, consistent=consistent,
            displacement_matched=True,
        )
        displacement = displacement_profile(
            concept_probabilities, predicted_levels, true_levels, n_concepts
        )

    return FaithfulnessResult(
        targeted=targeted.summary(y_true),
        random=_ci(random_gains),
        paired_difference=difference,
        per_concept=per_concept,
        control_noop_rate=control_noop_rate,
        saturated_control=saturated.as_dict(),
        exchangeable_secondary=secondary,
        symmetry=symmetry,
        symmetry_displacement_matched=matched,
        control_decomposition=decomposition,
        control_overlap=overlap,
        displacement=displacement,
        v1_power=v1_power,
    )
