# Session 14 — Concept-Head Regularization-Lattice Repair: Preregistration

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 14
**Status:** written before any Session 14 execution; no Session 14 result was produced before this file
**Mode:** read-only with respect to every historical artifact; new files only (`reports/session14_*`, `scripts/session14_concept_head_regularization.py`, `experiments/session14_concept_head_regularization/`, `tests/test_session14_concept_head_regularization.py`)

---

## 1. Scientific hypothesis and competing explanations

Session 13 established (PASS) that the shipped C3 bottleneck's gap to the annotation-oracle ceiling is dominated by concept-prediction error, and recommended an isolated, preregistered concept-head improvement. The diagnosed defect available for an *isolated* repair is D-2 (`reports/scientific_failure_analysis.md` §6.1): every linear concept bottleneck's shared `C_concept` is selected at the grid edge `0.01`, and the validation log-loss surface is monotone toward that edge, so the tuning step "is effectively 'pick the strongest regularisation offered'" — the tuned hyperparameter was never actually tuned. This session repairs that lattice on the deployed C3 bottleneck and evaluates the consequence. Nothing else changes: this is not a richer representation, a different encoder, a different loss, or class weighting — each of those lacks supporting validation evidence in the existing artifacts (E1/E2 closed the frozen-feature representation route; E3 is deferred under `method_decision.md` §8.4).

* **H-lattice (primary, concept pathway).** With the concept-head tuning lattice extended below `0.01`, validation selection finds a new optimum `C* ≈ 0.01` or below, and the repaired concept probabilities have better test probability quality (mean per-concept per-case log-loss) than the shipped heads.
* **H-deployed (co-primary, deployed consequence).** The repaired bottleneck's test AUROC differs from the shipped C3's 0.697178 in the improving direction.
* **H-null (competing).** The boundary selection is harmless: the lattice extension selects `0.01` again (no interior optimum exists), or any validation-selected gain is selection overfit on the 80 validation cases and does not transfer to test. Either outcome is reportable and ends the D-2 hypothesis for this bank.
* **H-decoupled (competing).** Regularization changes probability calibration but not discrimination: test log-loss improves while concept accuracy and/or downstream AUROC do not. Both endpoints are reported separately so this case is visible rather than averaged away.
* **H-degenerate (competing).** The extended optimum sits at the new edge (`1e-6`) and produces effectively prior-like (constant) concept heads. Detected by the constant-head check; reported explicitly; never regenerated, substituted, or rescued.

This is a method-repair experiment on a deployable pipeline. No oracle consumes test annotations; no ceiling language attaches to the repaired arm.

## 2. Primary estimands

**Co-primary 1 — concept-pathway probability quality.**
`Δ_logloss = mean over the 80 test cases of [mean over the 3 C3 concepts of (LL_repaired(case, concept) − LL_shipped(case, concept))]`

* `LL_arm(case, concept) = −log p̂_arm(true level)` from the arm's normalized 3-level probability block for that concept, with the probability clipped to `[1e-15, 1−1e-15]` and renormalized per block exactly as `sklearn.metrics.log_loss` does internally; the script asserts that the mean of its per-case values equals `sklearn.metrics.log_loss` on the same levels/probabilities to ≤ 1e-12 before the estimand is used.
* Negative values favor the repaired arm. Uncertainty via `metrics.paired_mean_difference` (`src/concept_cbm/metrics.py:280-314`) over the per-case quantity.

**Co-primary 2 — deployed bottleneck AUROC.**
`Δ_AUROC = AUROC(test) of repaired_C3 − AUROC(test) of shipped_C3`, both on exactly the same 80 cases in the same array order, AUROC as `metrics.auc` (`metrics.py:30-39`). Positive values favor the repaired arm. Uncertainty via `metrics.paired_difference` (`metrics.py:225-261`).

Both co-primaries are reported in full whether or not they are significant. Neither is used to select anything after the run.

## 3. Fixed evaluation cases and unit of analysis

* Case set: corrected prospective set (`prospective_v2`), train 374 / valid 80 / test 80; the case order and split digests are those of `data/manifests/primary_splits.csv`, verified against the feature-cache digests as in Session 13.
* Unit of analysis: the **test case**. The bootstrap resamples cases; the same resample indices are used for both arms in every replicate.
* Test labels and test concept levels never enter a fit, a tuning decision, or a selection step in this session. Test data is read only for final scoring; test concept levels appear only as scoring truth.

## 4. Conditions

### 4.1 `shipped_C3` (existing artifact, replayed)

The frozen checkpoint `experiments/prospective_v2/checkpoints/C3.npz` replayed through `confirmatory.apply_checkpoint(..., input_space="concept_probabilities")` on the same train-fitted projection (`models.fit_projection`). No refit, no re-tuning. Expected AUROC 0.697178.

### 4.2 `refit_gate_C3` (harness gate, new fit)

The shipped procedure refit from scratch, exactly as `experiments.run_linear_cbm` (experiments.py:108-141) does it: shared `C_concept = models.tune_concept_c(train z, train levels, valid z, valid levels)` over the **shipped** grid `[0.01, 0.1, 1.0, 10.0]`; heads `models.fit_concept_heads`; label head `LogisticRegression(C=models.tune_c(p_train, y_train, p_valid, y_valid), max_iter=5000)`.

**Gate requirement:** the gate's concept-head arrays, label-head arrays, and test class-1 probabilities must reproduce the stored `C3.npz` arrays to ≤ 5×10⁻⁷, and its test AUROC must reproduce 0.697178 to ≤ 5×10⁻⁷. If the gate fails, the session is BLOCKED: the repaired arm is not computed, because a failure means the fitting path or environment is not the one that produced the shipped artifact.

### 4.3 `repaired_C3` (primary intervention, new fit)

Identical to §4.2 in every respect **except the concept-head tuning lattice**:

* Extended grid `C_ext = [1e-6, 1e-5, 1e-4, 1e-3, 0.01, 0.1, 1.0, 10.0]` (superset of the shipped grid).
* Selection: `models.tune_concept_c` unchanged — single shared `C_concept`, validation mean log-loss over the bank's 3 concepts, same normalization, same `max_iter=5000`, same solver defaults.
* Tie-break (predeclared): strict smallest loss; if two grid points' validation mean log-losses differ by < 1×10⁻¹² (float-tie), the **larger** `C` (weaker shrinkage) is selected, to avoid reporting a degenerate prior-like head as a tuned optimum.
* Label head: refit on the repaired `p_train` with the **unchanged shipped label procedure** (shipped grid, `models.tune_c`). The label lattice is not part of the intervention (the C3 label head selected 0.1, an interior point; no edge defect binds there).
* Constant-head check: per concept, if the repaired head's train-predicted argmax is a single level for all 374 train cases, the fact is recorded for that concept.

### 4.4 Exploratory conditions (predeclared, no confirmatory weight)

* `repaired_C1`: the same lattice repair applied to the all-seven-concept bank (shared `C_concept` over 7 concepts), with the same extended grid and tie-break; shipped-procedure counterpart `refit_gate_C1` checked against `C1.npz` (expected 0.700229).
* Reported descriptively only: the lattice curves, the selected C for both banks, and the same co-primary quantities for the C1 pair. No headline number or claim is drawn from the exploratory conditions.

### 4.5 One-variable scope

Features (frozen ResNet-50 layer4 7×7-GAP, 2048-d), projection (`StandardScaler → PCA(min(128, n−1, d), random_state=0)`, train-only), split, bank, solver, `max_iter`, and the label head's procedure are identical across `refit_gate_C3` and `repaired_C3`. The only difference is the concept-head lattice. No encoder training, no E1/E2 re-execution, no E3, no new pretrained encoder, no change to any loss, weight, or aggregation.

## 5. Consistency requirements (held constant)

| Element | Value |
|---|---|
| Concept bank | C3: `pigment_network`, `dots_and_globules`, `blue_whitish_veil` (checkpoint-index bank) |
| Feature representation | frozen ResNet-50 `layer4` 7×7-GAP, 2048-d; projection as in §4.5, fitted on train only |
| Concept heads | one multinomial logistic per concept; shared `C_concept`; `max_iter=5000` |
| Label-head procedure | binary `LogisticRegression(max_iter=5000)`; `models.tune_c` on shipped grid |
| Training data | the 374 corrected train cases only |
| Validation use | concept-`C` selection and label-`C` selection only; 80 corrected validation cases |
| Test evaluation | the same 80 corrected test cases, same order, `metrics.auc` / per-case log-loss |

### 5.1 Unavoidable differences between compared conditions

These are the intervention's definition, stated wherever results are reported:

1. **Concept-head regularization.** The repaired arm's concept heads are fit at a lattice-selected `C*` that may differ from 0.01; the shipped arm's heads are frozen at 0.01. This is the intervention.
2. **Tuning surface.** Both arms select on validation with the identical criterion; the repaired arm's grid additionally contains below-edge points. Selection variance is therefore part of the intervention, not an error.
3. **Label-head inputs.** The repaired label head consumes repaired concept probabilities (refit by design); the shipped arm's label head consumes shipped probabilities. The label-head *procedure* is identical.

## 6. Interpretation rules and claims

1. The concept pathway is **improved** only if the Δ_logloss 95% CI excludes zero with negative direction; **worsened** only if it excludes zero with positive direction; otherwise **not resolved at this n**.
2. The deployed bottleneck is **improved** only if Δ_AUROC's 95% CI excludes zero with positive direction; symmetric for worsened; otherwise **not resolved**.
3. A non-significant result is **not** evidence of equivalence, and no equivalence margin is claimed (none is justified at n=80).
4. If validation selects `C* = 0.01` again (H-null, no interior optimum), the lattice-repair hypothesis is reported as unsupported for this bank; any residual differences are reported as the same model modulo numerical noise.
5. If `C* = 1e-6` (new edge), the boundary is **still binding**: reported as an open property of the tuning criterion, not as a repaired optimum.
6. Constant-head outcomes are reported per concept; the run is not repeated, re-tuned, or rescued.
7. The repaired arm is a deployable method evaluated like any pipeline arm. It carries no ceiling interpretation; `0.913806` remains Session 13's diagnostic oracle context only.
8. The exploratory C1 results never support confirmatory claims.

## 7. Uncertainty

Per-case class-1 probabilities and per-case per-concept log-losses are saved for every condition alongside `y_test`, so paired resampling keeps both arms' covariance.

* Estimators: `metrics.paired_difference` (AUROC contrast) and `metrics.paired_mean_difference` (per-case log-loss contrast).
* Resampling unit: **case** (the 80 test rows). Replicates: **2000**; seed **0**; identical indices for both arms in every replicate. Percentile 95% intervals; companion percentile-bootstrap p-values recorded with the caveat in `metrics.py:85-112`.
* Not captured by these intervals: validation-selection variance (the lattice choice is itself data-dependent; no nested/CV scheme exists and none is added — the interval conditions on the selected model), training variance (linear fits are deterministic here), annotation noise, and patient-level clustering (no patient identifier exists in Derm7pt; the M11 prefix confound is inherited unchanged).
* Resolution context to be stated alongside the downstream estimate: this split resolves concept-accuracy steps of 1/80 = 0.0125, and prior audit work measured a paired-bootstrap SE of 0.0604 for a cross-model AUROC contrast (`reports/feasibility_gate.json`); the downstream contrast here is between two highly correlated models, so its SE is expected smaller but is not assumed.

## 8. Verification anchors (expected before execution)

| Anchor | Expected |
|---|---|
| `shipped_C3` replay AUROC | 0.697178 (≤ 5×10⁻⁷) |
| `refit_gate_C3` array identity vs `C3.npz` | max abs diff ≤ 5×10⁻⁷ (coefs, intercepts, classes) |
| `refit_gate_C3` test-probability identity vs replay | max abs diff ≤ 5×10⁻⁷ |
| `shipped_C1` replay AUROC (exploratory) | 0.700229 (≤ 5×10⁻⁷) |
| `refit_gate_C1` identity vs `C1.npz` (exploratory) | max abs diff ≤ 5×10⁻⁷ |
| Input cache / manifest / checkpoint SHA-256s | match Session 13's recorded digests exactly |
| Environment | python 3.12.13, numpy 2.5.3, scikit-learn 1.9.1, scipy 1.18.1 (Session 13's recorded environment) |

Anchor reproductions are checks, not results. The gate is computed in-memory; no historical checkpoint is written, moved, or modified.

## 9. Stop conditions and deviation policy

* Any cache/checkpoint/manifest SHA-256 mismatch or split-digest mismatch → abort; report BLOCKED with the exact mismatch. Never regenerate.
* `refit_gate_C3` outside tolerance → session BLOCKED; the repaired arm is not reported.
* Any anchor outside tolerance → record the discrepancy; status is at most PARTIAL; nothing is silently repaired.
* Required artifacts missing → the affected condition is BLOCKED; nothing is fabricated.
* No existing script, report, checkpoint, cache, split file, or preregistration document is modified; all outputs are new files; the script aborts rather than overwrite any existing output.
* No test-based selection of any kind, including "report whichever lattice point maximizes test AUROC" — the lattice curve is reported on **validation** only; test AUROC appears per condition, never per lattice point.
* The only deviations permitted are additive corrections recorded in the results JSON's audit section with a written reason.

## 10. Outputs

* `reports/session14_concept_head_regularization_results.json` — conditions, per-case scores, lattice curves (validation), anchors, paired comparisons, hashes, limitations, status.
* `reports/session14_concept_head_regularization_analysis.md` — human-readable analysis and audit trail (Session brief Phase 4/5).
* `experiments/session14_concept_head_regularization/` — `index.json` (sha256 + arrays + selection metadata) and condition `.npz` files (`refit_gate_C3`, `repaired_C3`, `repaired_C1`); new namespace, nothing overwritten.
* `scripts/session14_concept_head_regularization.py` — the single new script producing the artifacts above.
* `tests/test_session14_concept_head_regularization.py` — unit tests (lattice selection and tie-break, per-case log-loss equivalence, refusal-to-overwrite, gate determinism on synthetic data).
* `reports/session14_test_results.md` — test-run record.
