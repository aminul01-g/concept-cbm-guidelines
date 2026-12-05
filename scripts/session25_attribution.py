"""Session 25 — why CBM attribution displays misrank concepts, and what a faithful display needs.

The frozen Session-21 audit reported a striking fact: the displayed concept ranking agrees with the
model's masked-concept effect in only 2.5% of cases (Kendall tau -0.53). This script tests three
explanations against the frozen C3 checkpoint:

1. **Convention artefact.** The shipped display ranks concepts by the *absolute* logit
   decomposition ``W_j . p_j + b/K`` (`src/concept_cbm/models.py:140`), while the audit compares it
   to a *reference-relative* removal effect ``W_j . (p_j - r)``. The two differ by the per-concept
   constant ``W_j . r + b/K``, which is not a property of the case. If this explanation holds, the
   shipped ranking is reproducible in closed form and its disagreement with removal effects is
   deterministic.
2. **Reference choice.** Removal effects depend on the reference distribution. We compare four
   references: the audit's neutral level, the training-mean concept distribution, uniform, and
   absence.
3. **Object mismatch.** Attributions answer "how much did concept j contribute"; a *decision*
   explanation answers "which concepts are sufficient". These are different objects, and the
   Session-21 audit's S1 check implicitly asserts the first explains the second. We measure the
   minimal sufficient concept subset per case (exact enumeration, 3 concepts = 8 coalitions).

Everything is computed on the frozen checkpoint and the frozen 80-case test split. No model is
refitted, no label file beyond the frozen test label vector is read, and nothing is written outside
``reports/session25_attribution/``.

Usage:
    .venv/bin/python scripts/session25_attribution.py
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import data as datamod  # noqa: E402
from concept_cbm import models  # noqa: E402

OUT = ROOT / "reports" / "session25_attribution"
CHECKPOINT = ROOT / "experiments" / "prospective_v2" / "checkpoints" / "C3.npz"
LEVELS = 3
BANK = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]


def load_checkpoint():
    """Rebuild the C3 concept heads and label head from the frozen checkpoint."""
    payload = np.load(CHECKPOINT, allow_pickle=True)
    heads = []
    for j in range(len(BANK)):
        classes = payload[f"concept_{j}_classes"].astype(int)
        coefficient = payload[f"concept_{j}_coef"]
        intercept = payload[f"concept_{j}_intercept"]
        if len(classes) == 1:             # constant head: the concept never varies
            heads.append(("const", np.eye(LEVELS)[classes[0]]))
        else:
            heads.append(("lr", (coefficient, intercept, classes)))
    label_coef = payload["label_coef"].reshape(-1)
    label_intercept = float(payload["label_intercept"][0])
    return heads, label_coef, label_intercept


def concept_probabilities(heads, z: np.ndarray) -> np.ndarray:
    columns = []
    for kind, head in heads:
        if kind == "const":
            columns.append(np.tile(head, (len(z), 1)))
        else:
            coefficient, intercept, classes = head
            block = np.zeros((len(z), LEVELS))
            if len(classes) == 2:          # binary head: one logit, sigmoid on the second class
                logit = z @ coefficient[0] + intercept[0]
                positive = 1.0 / (1.0 + np.exp(-logit))
                block[:, classes[0]] = 1.0 - positive
                block[:, classes[1]] = positive
            else:                          # multinomial head: softmax over the present classes
                logits = z @ coefficient.T + intercept
                logits = logits - logits.max(axis=1, keepdims=True)
                probabilities = np.exp(logits)
                probabilities /= probabilities.sum(axis=1, keepdims=True)
                block[:, classes] = probabilities
            columns.append(block)
    return np.concatenate(columns, axis=1)


def label_logit(blocks: np.ndarray, coef: np.ndarray, intercept: float) -> np.ndarray:
    return blocks @ coef + intercept


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ids = datamod.concept_ids()
    idx = [ids.index(c) for c in BANK]

    def load(split: str):
        path = next((ROOT / "data" / "features").glob(f"{split}_*resnet50_lvl3_af9820c4.npz"))
        with np.load(path) as handle:
            return handle["X"], handle["y"].astype(int), handle["c"].astype(int)

    x_train, y_train, _ = load("train")
    x_test, y_test, levels_test = load("test")
    projection = models.fit_projection(x_train)
    z_train, z_test = projection(x_train), projection(x_test)

    heads, coef, intercept = load_checkpoint()
    p_train = concept_probabilities(heads, z_train)
    p_test = concept_probabilities(heads, z_test)

    # ---- reproduction gate: the refitted trace must match the frozen one
    from sklearn.metrics import roc_auc_score
    reproduced_auroc = float(roc_auc_score(y_test, label_logit(p_test, coef, intercept)))
    gate_auroc = 0.697178
    gate = dict(reproduced_auroc=reproduced_auroc, frozen_auroc=gate_auroc,
                max_abs_difference=abs(reproduced_auroc - gate_auroc),
                passed=bool(abs(reproduced_auroc - gate_auroc) < 1e-6))

    n_concepts = len(BANK)
    blocks_test = p_test.reshape(len(p_test), n_concepts, LEVELS)
    blocks_train = p_train.reshape(len(p_train), n_concepts, LEVELS)
    v_full = label_logit(p_test, coef, intercept)
    coefficient_blocks = coef.reshape(n_concepts, LEVELS)

    references = {
        "train_mean": blocks_train.mean(axis=0),
        "uniform": np.full((n_concepts, LEVELS), 1.0 / LEVELS),
        "absent": np.eye(LEVELS)[np.zeros(n_concepts, dtype=int)],
        "neutral_typical": np.eye(LEVELS)[np.ones(n_concepts, dtype=int)],
    }

    def flatten(blocks: np.ndarray) -> np.ndarray:
        return blocks.reshape(len(blocks), n_concepts * LEVELS)

    # ---------------------------------------------------------------- attributions
    shipped = blocks_test * coefficient_blocks[None, :, :]
    shipped = shipped.sum(axis=2) + intercept / n_concepts      # the displayed convention

    attribution = {"shipped_absolute": shipped}
    v_baseline = {}
    for name, reference in references.items():
        logit_reference = float(reference.reshape(-1) @ coef + intercept)
        v_baseline[name] = logit_reference
        removal = blocks_test * coefficient_blocks[None, :, :]
        removal = removal.sum(axis=2) - (coefficient_blocks * reference[None, :, :]).sum(axis=2)
        attribution[f"removal_{name}"] = removal

    # exact Shapley over concept blocks, one reference at a time (2^3 = 8 coalitions)
    def value(subset, reference):
        blocks = np.tile(reference, (len(blocks_test), 1, 1)).copy()
        for j in subset:
            blocks[:, j, :] = blocks_test[:, j, :]
        return label_logit(flatten(blocks), coef, intercept)

    shapley = {}
    for name, reference in references.items():
        phi = np.zeros((len(blocks_test), n_concepts))
        players = list(range(n_concepts))
        for j in players:
            others = [p for p in players if p != j]
            for size in range(len(others) + 1):
                weight = (math.factorial(size) * math.factorial(n_concepts - size - 1)
                          / math.factorial(n_concepts))
                for subset in itertools.combinations(others, size):
                    with_j = value(list(subset) + [j], reference)
                    without_j = value(list(subset), reference)
                    phi[:, j] += weight * (with_j - without_j)
        shapley[name] = phi
        attribution[f"shapley_{name}"] = phi

    # ---------------------------------------------------------------- agreement metrics
    def top1(matrix):
        return np.argmax(matrix, axis=1)

    def agreement(a, b):
        same = float((top1(a) == top1(b)).mean())
        taus = [kendalltau(a[i], b[i]).statistic for i in range(len(a))]
        return dict(top1_agreement=same, mean_kendall_tau=float(np.nanmean(taus)),
                    sign_agreement=float((np.sign(a) == np.sign(b)).mean()))

    names = list(attribution)
    pairwise = {}
    for a, b in itertools.combinations(names, 2):
        pairwise[f"{a}|{b}"] = agreement(attribution[a], attribution[b])

    # per-case mask effect definition used by the Session-21 audit: relevance of concept j
    masked = attribution["removal_neutral_typical"]
    # The frozen Session-21 S1 check defines the "mask effect" as logit(masked) - logit(original),
    # i.e. the change measured *after* masking to the neutral level. Relevance-oriented attribution
    # uses the opposite orientation (logit(original) - logit(masked)). Both are computed here so the
    # record contains the audit's convention, the corrected orientation, and their relationship.
    attribution["mask_effect_as_frozen_audit"] = -attribution["removal_neutral_typical"]
    key_pairs = {
        "s1_as_frozen_audit": ("mask_effect_as_frozen_audit", "shipped_absolute"),
        "s1_corrected_orientation": ("removal_neutral_typical", "shipped_absolute"),
        "mechanism_vs_display_neutral": ("removal_neutral_typical", "shipped_absolute"),
        "mechanism_vs_removal_trainmean": ("removal_neutral_typical", "removal_train_mean"),
        "shapley_vs_removal_same_ref": ("shapley_neutral_typical", "removal_neutral_typical"),
        "shipped_vs_shapley_trainmean": ("shipped_absolute", "shapley_train_mean"),
    }
    key = {name: agreement(attribution[a], attribution[b]) for name, (a, b) in key_pairs.items()}

    # ---------------------------------------------------------------- analytic check
    # With a linear label head the value function is modular in the blocks, so exact Shapley must
    # equal the single-block removal effect for the same reference. Any deviation is a bug.
    analytic = {}
    for name in references:
        difference = np.abs(attribution[f"shapley_{name}"] - attribution[f"removal_{name}"])
        analytic[name] = dict(max_abs_difference=float(difference.max()))
        # and the shipped display differs from the reference-relative one by a per-concept
        # constant (W_j . r_j + b/K), independent of the case
        constant = (coefficient_blocks * references[name][None, :, :]).sum(axis=2) \
            + intercept / n_concepts
        residual = np.abs(
            (attribution["shipped_absolute"] - attribution[f"removal_{name}"]) - constant[None])
        analytic[name]["shipped_minus_removal_constant_max_deviation"] = float(residual.max())
        analytic[name]["per_concept_constant"] = constant.tolist()

    # ---------------------------------------------------------------- decision faithfulness
    # Minimal sufficient concept subset: hold the subset at instance values, all others at the
    # reference, and require the predicted class to be preserved.
    def minimal_sufficient(reference) -> dict:
        reference_blocks = np.tile(reference, (len(blocks_test), 1, 1))
        predicted = (v_full > 0).astype(int)
        sizes, sufficient_any = [], []
        for i in range(len(blocks_test)):
            found = None
            for size in range(1, n_concepts + 1):
                for subset in itertools.combinations(range(n_concepts), size):
                    blocks = reference_blocks[i].copy()
                    for j in subset:
                        blocks[j] = blocks_test[i, j]
                    if (float(label_logit(flatten(blocks[None]), coef, intercept)[0]) > 0) == bool(
                            predicted[i]):
                        found = subset
                        break
                if found is not None:
                    break
            sizes.append(len(found) if found is not None else n_concepts)
            sufficient_any.append(found is not None)
        sizes = np.asarray(sizes)
        return dict(mean_minimal_size=float(sizes.mean()),
                    distribution={str(k): int((sizes == k).sum())
                                  for k in range(1, n_concepts + 1)},
                    fraction_single_concept_sufficient=float((sizes == 1).mean()),
                    fraction_all_required=float((sizes == n_concepts).mean()))

    decision = {name: minimal_sufficient(reference) for name, reference in references.items()}

    # the practical question: does the top-1 *displayed* concept belong to the minimal sufficient set?
    def top1_inside_sufficient(reference) -> float:
        reference_blocks = np.tile(reference, (len(blocks_test), 1, 1))
        predicted = (v_full > 0).astype(int)
        hits = 0
        for i in range(len(blocks_test)):
            top = int(np.argmax(attribution["shipped_absolute"][i]))
            blocks = reference_blocks[i].copy()
            blocks[top] = blocks_test[i, top]
            preserved = (float(label_logit(flatten(blocks[None]), coef, intercept)[0]) > 0) == bool(
                predicted[i])
            hits += int(preserved)
        return hits / len(blocks_test)

    shipped_top1_sufficiency = {name: top1_inside_sufficient(reference)
                                for name, reference in references.items()}

    # ---------------------------------------------------------------- display sufficiency
    def display_displacement(reference) -> dict:
        blocks = np.tile(reference, (len(blocks_test), 1, 1))
        reconstruction = flatten(blocks) @ coef + intercept
        displacement = np.abs(v_full - reconstruction)
        flips = int(((reconstruction > 0) != (v_full > 0)).sum())
        return dict(mean_abs_logit_displacement=float(displacement.mean()),
                    median_abs_logit_displacement=float(np.median(displacement)),
                    flips=flips, n=len(v_full))

    display = {name: display_displacement(reference) for name, reference in references.items()}

    orientation = dict(
        top1_overlap_between_orientations=float(
            (np.argmax(attribution["mask_effect_as_frozen_audit"], axis=1)
             == np.argmax(attribution["removal_neutral_typical"], axis=1)).mean()),
        note=("the frozen audit ranks concepts by the post-masking change; relevance attribution "
              "ranks them by the drop under removal. The two orderings are opposite by "
              "construction, so an agreement computed against one is not an agreement computed "
              "against the other"),
    )
    payload = dict(
        bank=BANK,
        orientation=orientation,
        n_cases=int(len(p_test)),
        reproduction_gate=gate,
        baselines=v_baseline,
        pairwise_agreement=pairwise,
        key_agreements=key,
        analytic=analytic,
        decision_faithfulness=decision,
        shipped_top1_preserves_decision=shipped_top1_sufficiency,
        display_sufficiency=display,
        mechanism_reference_masking=dict(
            definition="removal with the audit's neutral (typical/regular) reference",
            quantities="per-concept logit delta",
        ),
    )
    (OUT / "attribution_results.json").write_text(cfgmod.dump_json(payload))

    print(json.dumps({k: payload[k] for k in
                      ("reproduction_gate", "key_agreements", "analytic")},
                     indent=2, default=str)[:2600])
    print("\ndecision faithfulness (train-mean reference):", decision["train_mean"])
    print("shipped top-1 preserves decision:", {k: round(v, 3)
                                                for k, v in shipped_top1_sufficiency.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
