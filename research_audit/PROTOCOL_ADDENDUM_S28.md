# Protocol addendum S28 — architectural baselines on identical frozen features and folds

**Status:** frozen before execution. **Date:** 2026-12-05.
**Relationship to the main protocol.** This addendum extends
`research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md` (Session 24) without modifying it: that file's
sha256 is recorded in `reports/session24_powered/results_*.json`, so appending to it would invalidate
the ledger. This file is separate; its own sha256 is recorded in every artifact it produces.

**Why this addendum exists.** Revision 2.1 states, as its central measurement (contribution B1), that
"a hard or soft concept bottleneck is equivalent to a black-box probe on identical frozen features at
a 0.05 AUROC margin", and §6.3 concludes that "the remaining constraint is concept prediction"
(`OR7 − C1L = +0.150` on ResNet-50). Both statements were measured with **linear-shaped heads only**:
multinomial logistic concept heads with a logistic or single-linear label head. The CBM literature
ships richer architectures that are specifically claimed to close exactly this gap — Concept
Embedding Models (Espinosa Zarlenga et al., NeurIPS 2022), hybrid side-channel CBMs, nonlinear
concept-to-label heads and teacher distillation (both proposed as remedies by CBM-Suite, Tapli et
al., CVPR 2026). Until they are run on the *same* frozen features and the *same* folds, the paper's
headline equivalence and its attribution of the residual gap cannot distinguish "concept mediation
is free" from "our head family is what made it look free".

This is the one remaining item in `FINAL_RESEARCH_ASSESSMENT.md` §A that could change a verdict.

**Design principle.** One variable at a time, everything else bit-identical to Session 24.

- The 534-case pool, the frozen feature caches, the `StandardScaler` + `PCA(128)` projection fitted
  on the training fold, the splitter (`RepeatedStratifiedKFold`, 5 splits × 10 repeats,
  `random_state=20261205`), the inner-split model selection, and the neural training loop
  (`concept_cbm.models.train_bottleneck`: Adam lr 1e-3, wd 1e-4, batch 64, ≤200 epochs, patience 20,
  class-weighted task CE, concept loss weight 1.0) are **reused by import, not re-implemented**.
- Every condition below is added *beside* the Session-24 conditions in the same fold loop, so a fold
  holds `BB`, `C1L`, `C1S` and the new conditions fitted on the same training rows and scored on the
  same test rows.

---

## S28-H1 — Integrity gate: the folds and the black box are the same objects

**Statement.** Recomputing `BB` inside this harness reproduces
`reports/session24_powered/oof_predictions_r50.npz` (`BB__r0…BB__r9`) **exactly** (max |Δ| = 0.0),
and the same for `dermlip`.

**Decision rule.** PASS iff max |Δ| = 0.0 for both encoders. Any non-zero difference is reported as
a defect in this harness and blocks interpretation of H-D0…H-D4: a baseline that lands on different
folds is not a baseline. (A tolerance of 1e-12 is *not* used; exactness is the point of the check,
because the entire Session-24 pipeline is deterministic given the folds.)

## S28-H2 — Declared family: does architecture move the mediation verdict?

Five contrasts on repeat-averaged out-of-fold predictions, AUROC, case-level cluster bootstrap
(B = 2,000, seed 0), TOST verdicts at δ = 0.02 and δ = 0.05, Holm over the family, α = 0.05.
Direction is (left − right).

| ID | Left | Right | What it isolates |
|---|---|---|---|
| H-D0 | `CEM7` | `C1S` | the embedding bottleneck vs a soft 21-dim bottleneck, both trained jointly |
| H-D1 | `CEM7` | `C1L` | the published CEM architecture vs the project's hard linear CBM |
| H-D2 | `CEM7` | `BB` | concept mediation *with a CEM* vs no concepts at all |
| H-D3 | `C1MLP7` | `C1L` | nonlinear concept→label head on identical predicted concepts |
| H-D4 | `C1DIST7` | `C1L` | teacher distillation into a concept-only head, identical concepts |

**Decision rules (all outcomes reported; none is treated as "the expected one").**

- If **any** of H-D1…H-D4 is *superior at 0.05*, the manuscript's §6.3 row "head family (linear hard
  → soft) +0.005, within a 0.02 tolerance" is **superseded**, and contribution B1 is restated as
  architecture-conditional: the revised sentence must name the architecture that wins, the
  magnitude, and the contrast ID. If H-D2 is superior at 0.05, the abstract's equivalence claim
  (`C1L/C3S` vs `BB`) is replaced by the measured superiority of the named architecture over the
  black box.
- If **all** are *equivalent at 0.02*, the existing verdict stands and is strengthened by the
  architecture control; the manuscript adds the result as a control row rather than a new claim.
- If any is *inferior at 0.05*, that architecture is reported as worse, and the "no detected cost"
  statement is scoped to the head families that were actually measured.
- `H-D0` decides whether any effect of H-D1 is attributable to the embedding layer rather than to
  joint training, because `C1S` is joint as well.

## S28-H3 — How much of the true-concept gap is label-head capacity?

**Declared measurement (descriptive, no p-value).** `OR7 − best concept-only condition` and
`OR7 − C1L` per encoder, on the same folds, plus accuracy against the Session-27 three-level hard
ceiling (97.378% on this pool, `reports/session27_consistency_bound/consistency_bound.json`).

**Decision rule.** Let `G = OR7 − C1L` (the gap §6.3 attributes to concept prediction) and
`G' = OR7 − max(CEM7, C1MLP7, C1DIST7, C1S)`. If the best concept-only architecture closes **≥50%**
of `G` (`G' ≤ 0.5·G`), the §6.3 sentence "the remaining constraint is concept prediction" is
**replaced** by the measured split: label-head capacity accounts for `1 − G'/G` of the gap. If it
closes **<25%**, the existing sentence stands and the new conditions are cited as the control that
rules out head capacity. Between 25% and 50%, the manuscript reports the split as partial without
changing the claim's direction. Thresholds are declared before execution.

## S28-H4 — Leakage anchor (exploratory, not part of the family)

`C1HYB7` is a hybrid CBM: the label head sees the 21-dim concept distribution **and** the 128-dim
projected image features (Espinosa Zarlenga et al. use the same baseline family). It is not a
concept-mediated model and cannot support any claim about interpretability. Its purpose is to
measure, on this feature space, how much AUROC is recoverable when the concept pathway is allowed a
bypass. Reported descriptively with its interval; **it never enters the Holm family and can never
overturn a concept-only verdict.**

---

## Condition specifications (frozen before execution)

Bank = the seven guideline concepts (`BANK7`), because that is the paper's object of study.

1. `CEM7` — **Concept Embedding Model** (Espinosa Zarlenga et al., NeurIPS 2022), adapted to 3-level
   concepts and fixed features:
   - probability generator: one linear layer `128 → 21`, reshaped `(K=7, 3)`, softmax per concept
     (the official `shared_prob_gen=True` default; one shared generator across concepts);
   - embedding: a learnable table `E ∈ R^{7×3×16}` (`emb_size = 16`, the official default);
     concept embedding `e_j = Σ_l p_{j,l} · E_{j,l}`; concatenated `7 × 16 = 112` dims;
   - label head: a **single linear layer** `112 → 2` (the official default when `c2y_layers` is
     not given);
   - loss: class-weighted task CE + `1.0 ×` concept NLL (the paper's α = 1 for non-CUB tasks);
   - training: `models.train_bottleneck` **unchanged**, five seeds averaged, early stopping on an
     inner stratified split;
   - **declared deviation:** training-time concept interventions (official default p = 0.25) are not
     used, because they change the training distribution and would confound architecture with
     augmentation. Inference is without interventions, as in every other condition here.
2. `C1MLP7` — identical hard linear concept layer to `C1L` (same tuned `C`, same predicted
   distributions), label head = one hidden layer of 32 units with LeakyReLU; Adam (lr 1e-3, wd 1e-4),
   batch 64, ≤200 epochs, early stopping on the inner split, five seeds averaged. This is the
   "nonlinearity between concepts and classifier" remedy of CBM-Suite.
3. `C1DIST7` — identical concepts; label head = single linear layer `21 → 2` trained on
   `0.5 · CE(y, student) + 0.5 · T² · KL(teacher_T ‖ student_T)` with `T = 2`, teacher = the fold's
   own logistic black box (`BB`) soft probabilities; Adam as above, early stopping on the inner
   split, five seeds averaged. This is the "distillation from a linear teacher" remedy of CBM-Suite.
4. `C1HYB7` — logistic head on `[21-dim concept distribution ⊕ 128-dim projected features]`, `C`
   selected by inner CV over the Session-24 grid.

## What this addendum is not allowed to do

- It cannot revise, resample or refit anything in `reports/session24_powered/`; it only reads those
  artifacts (for the H1 gate).
- It cannot introduce a new margin, a new metric, or a new fold seed after execution.
- It cannot report a condition that failed to converge as if it had: a condition whose OOF
  predictions are missing for any repeat is reported as incomplete and excluded from every contrast.
- It cannot be edited after execution; deviations go in a deviations section with the pre-execution
  digest retained in the artifact.

## Compute

CPU only. `CEM7` (5 seeds) + `C1MLP7` (5 seeds) + `C1DIST7` (5 seeds) per fold, two encoders,
50 folds each. Estimated 10–25 minutes per encoder; no GPU, no new dependency.
