# Session 13 — Oracle-Concept Bottleneck: Information-Loss Protocol

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 13
**Status:** written before any Session 13 execution; no result in this session was produced before this file
**Mode:** read-only with respect to every historical artifact; new files only (`reports/session13_*`, `scripts/session13_oracle_bottleneck.py`)

---

## 1. Scientific hypothesis and competing explanations

The shipped linear concept bottleneck on the corrected prospective case set scores AUROC 0.697178 (C3 bank, three concepts) against an annotation-oracle ceiling the evidence dossier records as 0.913806. This session measures how much of that ~0.217 gap is **concept-prediction error inside the shipping pipeline**, and what residual cannot be attributed to it.

* **H-prediction (primary).** The gap is dominated by concept-prediction error: a bottleneck that receives the true annotated concepts instead of predicted ones recovers most of the oracle level. If so, the binding constraint is the concept heads / encoder representation, not the downstream label head.
* **H-downstream (competing).** The downstream label head or the compressed concept representation cannot exploit the concept vector even when it is correct. If the oracle arm scores materially below the features-only arm or approaches the predicted arm, the downstream architecture is implicated.
* **H-annotation (competing).** The annotations themselves are noisy or misaligned with the label. An oracle cannot adjudicate this: it fits the same annotations that define its ceiling, so a high oracle bounds what is achievable **given these annotations**, not their clinical validity. This session cannot measure annotation quality; it can only state the circularity.

The measurement is a diagnostic upper bound, not a deployed system and not a new encoder experiment.

## 2. Primary comparison and exact AUROC estimand

**Primary estimand:** `AUROC(test) of oracle_C3_tuned − AUROC(test) of predicted_C3`, where

* AUROC is `sklearn.metrics.roc_auc_score(y_test, p_positive)` exactly as implemented in `src/concept_cbm/metrics.py:30-39`;
* `y_test` is the binary melanoma label of the 80 corrected test cases;
* both arms are scored on **exactly the same 80 cases in the same array order** (the row order of `data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz`);
* the estimand is the case-level (lesion-level) AUROC difference; no patient level exists in Derm7pt (no patient identifier — `reports/encoder_experiment_evidence_dossier.md` §9.3), so all uncertainty is image-level.

## 3. Fixed evaluation cases and unit of analysis

* Case set: corrected prospective set (`prospective_v2`), train 374 / valid 80 / test 80.
* Unit of analysis: the **test case** (one lesion per `case_num`). The bootstrap resamples cases.
* Test labels never enter a fit, a tuning decision, or a model-selection step anywhere in this session. Test concept levels appear only as *inputs* of the oracle condition (that is the definition of an oracle) and as scoring truth.

## 4. Conditions

### 4.1 Oracle condition (new measurement)

`oracle_C3_tuned`: a binary logistic label head consuming **one-hot true concept levels** of the C3 bank (`pigment_network`, `dots_and_globules`, `blue_whitish_veil`), 9 binary columns.

* `C_label` selected by `models.tune_c` (`src/concept_cbm/models.py:70-78`) on the **validation split only**, grid `[0.01, 0.1, 1.0, 10.0]` (`configs/config.json` `C_grid`), minimising validation log-loss.
* Final head fit on the **train split only** (`LogisticRegression(C=C_label, max_iter=5000)`).
* This is the pipeline's own oracle procedure (`confirmatory.py:176-188` `run_oracle`) restricted to the C3 bank. The C3-bank version of this procedure exists in no historical artifact; it is the missing matched comparator.

### 4.2 Predicted condition (existing artifact, replayed)

`predicted_C3`: the frozen shipped checkpoint `experiments/prospective_v2/checkpoints/C3.npz`, replayed through `confirmatory.apply_checkpoint(..., input_space="concept_probabilities")` on the same train-fitted projection `models.fit_projection`. No refit, no re-tuning; this is the model the prospective experiment shipped and reported at 0.697178.

### 4.3 Secondary conditions (prespecified)

* `oracle_all7_tuned`: frozen `oracle.npz` replay (`input_space="onehot_true_concepts"`, all seven concepts) — matched-bank partner of `predicted_C1` (frozen `C1.npz`).
* `predicted_C1`: frozen `C1.npz` replay — all-seven predicted bottleneck (0.700229).
* `features_only_C0`: frozen `C0.npz` replay — contextual reference (0.745233), not part of the oracle comparison.
* Historical mixed-convention pair: `oracle_C3_fixed_C1` (exact replay of the diagnostic's `_oracle_auc`, fixed C=1.0, expected 0.913806) versus `predicted_C3`.
* Convention sensitivity: `oracle_C3_tuned` versus `oracle_C3_fixed_C1`.

### 4.4 Exploratory C-grid panel (predeclared, no selection)

AUROC of the C3 oracle and of the C3 predicted label head at C ∈ {0.01, 0.1, 1.0, 10.0} on the same train-only fit / test-only scoring. All four values per arm are reported as a descriptive surface. The primary oracle estimate remains the validation-tuned one; the panel is never used to select anything, and no maximum is promoted to a headline number.

## 5. Consistency requirements (held constant)

| Element | Value |
|---|---|
| Concept bank | C3: `pigment_network`, `dots_and_globules`, `blue_whitish_veil` (checkpoint-index bank, confirmed identical in `encoder_diagnostic.py:78-81`) |
| Feature representation | frozen ResNet-50 `layer4` 7×7-GAP, 2048-d; projection `StandardScaler → PCA(min(128, n−1, d), random_state=0)` fitted on train only |
| Label-head architecture | binary `LogisticRegression(max_iter=5000)` |
| Training data | the 374 corrected train cases only |
| Validation tuning | `models.tune_c`, log-loss on the 80 corrected validation cases, grid `[0.01, 0.1, 1.0, 10.0]` |
| Test evaluation | the same 80 corrected test cases, same order, `metrics.auc` |

### 5.1 Unavoidable differences between the compared conditions

These are properties of the intervention, not protocol deviations, and are stated wherever results are reported:

1. **Input distribution.** The oracle consumes hard one-hot true levels; the predicted arm consumes soft concept probabilities produced by frozen concept heads from images. This is the intervention itself.
2. **Bypass of the image pathway.** The oracle arm involves no encoder, no projection and no concept heads — by definition. "Feature representation" is therefore a consistent requirement only for the predicted arm; the oracle's ceiling is a statement about the concept vectors, not about the encoder.
3. **Tuning surface.** The oracle tunes only the label-head `C`; the predicted arm's `C_label` was tuned on predicted probabilities (and its concept heads were tuned on validation separately, in the historical run). The tuning *procedure* is identical; its *inputs* necessarily differ.
4. **Convention.** The historical 0.913806 uses fixed `C=1.0`; the primary oracle uses validation-tuned `C`. Both are reported; the matched pair uses tuned-vs-tuned.

## 6. Oracle is an upper bound, not a deployable system

`oracle_C3_tuned` and `oracle_C3_fixed_C1` consume ground-truth concept annotations at inference time. They are unattainable by any deployed system, must never be described as system performance, and their height does not establish annotation quality, concept validity, or clinical utility. They bound the value of a *perfect* concept predictor given the existing bank and label head.

## 7. Uncertainty

Per-case class-1 probabilities for every condition are saved alongside `y_test`, so paired resampling keeps both arms' covariance.

* Estimator: `metrics.paired_difference` (`src/concept_cbm/metrics.py:225-261`) — percentile bootstrap of AUROC(a) − AUROC(b).
* Resampling unit: **case** (the 80 test rows).
* Replicates: **2000**; random seed **0**; identical resample indices for both arms in every replicate.
* Interval: percentile 95% [2.5, 97.5]. The companion percentile-bootstrap p-value is recorded, with the caveat in `metrics.py:85-112`.
* Non-degenerate resamples only (a replicate without both classes is skipped; the actual replicate count is recorded).
* Not captured by this interval: label-head tuning variance, training-seed variance (linear fits are deterministic), annotation noise, and patient-level clustering (unavailable). A CI containing zero is **not** evidence of equivalence.

## 8. Verification anchors (expected before execution)

| Anchor | Expected |
|---|---|
| C3 checkpoint replay | 0.697178 (dossier §10.2; E1 harness) |
| C1 checkpoint replay | 0.700229 |
| C0 checkpoint replay | 0.745233 |
| oracle.npz replay | 0.9416 (prospective report, 4 dp) |
| Diagnostic replay, C3 fixed C=1.0 | 0.913806 (`encoder_diagnostic.json` `ceiling_shipped_pruned_bank`) |
| Diagnostic replay, all-7 fixed C=1.0 | 0.940885 |

Anchor reproductions are checks, not results. Exact recomputations assert within 5×10⁻⁷; 4-dp historical values within 5×10⁻⁵. Checkpoint identity is additionally checked by refitting heads through the pipeline and comparing coefficients to the stored arrays, without writing to any checkpoint.

## 9. Stop conditions and deviation policy

* Any cache SHA-256 or split-digest mismatch → abort the run; report BLOCKED with the exact mismatch. Never regenerate.
* Any anchor outside tolerance → record the discrepancy in the results and analysis; the run may continue but the session status is at most PARTIAL; nothing is silently repaired.
* Required artifacts missing (checkpoints, annotations, splits) → the affected condition is reported BLOCKED; nothing is fabricated or reconstructed from rounded summaries.
* No existing script, report, checkpoint, cache, split file, or preregistration document is modified; outputs are new files and the script aborts rather than overwrite if an output exists.
* No encoder training, no E1/E2 re-execution, no E3, no new pretrained encoder.

## 10. Outputs

* `reports/session13_oracle_bottleneck_results.json` — conditions, per-case scores, anchors, paired comparisons, hashes, limitations, status.
* `reports/session13_oracle_bottleneck_analysis.md` — human-readable analysis and audit trail (Phase 5 of the session brief).
* `scripts/session13_oracle_bottleneck.py` — the single new script producing the results artifact.
