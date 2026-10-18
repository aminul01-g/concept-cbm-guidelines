# Session 15 — Repaired Concept Bottleneck and Oracle-Gap Audit: Protocol

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 15
**Status:** written before any Session 15 execution; no Session 15 result was produced before this file
**Mode:** read-only with respect to every historical artifact; new files only (`reports/session15_*`, `scripts/session15_oracle_gap_audit.py`, `experiments/session15_oracle_gap_audit/`, `tests/test_session15_oracle_gap_audit.py`)

---

## 1. Objective and scope

This is an **audit**: it independently re-derives the Session 13 oracle diagnostic and the Session 14 repaired-versus-shipped comparison from raw frozen artifacts, verifies their provenance and comparability contract, and adds one new, clearly-labelled diagnostic that isolates the downstream-head convention inside the oracle gap. It is not a new model-development campaign.

Explicitly out of scope: E3, encoder training or fine-tuning, any new pretrained encoder, any hyperparameter sweep beyond the deterministic reconstructions defined below, any change to splits, banks, concept definitions, or labels, and any test-based selection of any kind.

## 2. Established provenance (verified during reconnaissance, re-verified by the run)

### 2.1 What 0.913806 is

`0.913806` is an **oracle-concept ceiling**, not shipped-system performance:

* Primary source: `scripts/encoder_diagnostic.py:174-184` (`_oracle_auc`), recorded in `reports/encoder_diagnostic.json` block B as `ceiling_shipped_pruned_bank`. It fits a binary `LogisticRegression(C=1.0, max_iter=5000)` on the **true one-hot C3 concept levels of the train split only**, applies it to true test-concept one-hots, and scores AUROC on the 80 corrected test cases. Fixed `C=1.0` is a diagnostic convention, not the pipeline's validation-tuned convention.
* Session 13 independently reproduced the same value with the pipeline's own procedure (`models.tune_c` over `[0.01, 0.1, 1.0, 10.0]` on the validation split, final fit on train): the tuned selection returned `C=1.0`, so both conventions coincide for this bank.
* `reports/session13_oracle_bottleneck_protocol.md` records its plan; its SHA-256 is recorded in `reports/session13_oracle_bottleneck_results.json` (`audit.protocol_sha256`), whose text states it was written before execution. Session 15 accepts the Session 13 refit-oracle comparison as historically **preregistered**; every comparison Session 15 adds is **exploratory** and labelled as such.

### 2.2 Artifacts under audit

| Artifact | Path | Role |
|---|---|---|
| Shipped C3 | `experiments/prospective_v2/checkpoints/C3.npz` | frozen comparator (bank `pigment_network`, `dots_and_globules`, `blue_whitish_veil`; input space `concept_probabilities`) |
| Repaired C3 | `experiments/session14_concept_head_regularization/repaired_C3.npz` | Session 14 primary intervention (extended concept-head lattice, `C*=0.001`; label head refit, `label_C=1.0`) |
| Refit gate | `experiments/session14_concept_head_regularization/refit_gate_C3.npz` | byte-identical to shipped C3 (checked) |
| C1 / oracle | `experiments/prospective_v2/checkpoints/C1.npz`, `oracle.npz` | Session 13 secondary anchors |
| Session 13 outputs | `reports/session13_oracle_bottleneck_results.json` (+ protocol, script) | refit-oracle per-case probabilities and anchors |
| Session 14 outputs | `reports/session14_concept_head_regularization_results.json` (+ protocol, script, index) | repaired/shipped per-case probabilities and anchors |

### 2.3 The one missing weight artifact and its reconstruction

The C3 refit-oracle head was **not persisted as a checkpoint**; Session 13 stored its per-case test probabilities in the results JSON. The head is reconstructed deterministically in this session (train-only fit, validation-tuned `C`), and the reconstruction is **verified bit-for-bit against the recorded per-case probabilities** before the oracle comparison is used. If the reconstruction did not match, the oracle branch would be reported BLOCKED (Section 8).

## 3. Comparison contract (verified before any metric is computed)

* **Cases:** the corrected prospective test split of `data/manifests/primary_splits.csv` (`split == "test"`), 80 cases, in manifest row order; verified against the test feature-cache name digest (`c864f17f6f8d`) and by in-order equality of `y` and all seven concept columns.
* **Labels:** `y` from the feature cache equals the manifest `y` in row order (both sessions already established this; re-checked here).
* **Concept bank:** C3 = `pigment_network`, `dots_and_globules`, `blue_whitish_veil`; the nine-column one-hot/multinomial layout is common to all arms (three concepts × three levels).
* **Metric:** `metrics.auc` (`sklearn.metrics.roc_auc_score`) for every AUROC in every arm, as in Sessions 13 and 14.
* **Unit of analysis:** the test case (one lesion per `case_num`). No patient identifier exists in Derm7pt; case-level bootstrap may understate uncertainty if lesions cluster within acquisition-batch prefixes. No independence claim is made.
* **Downstream heads are not identical across the compared arms.** Shipped C3 uses its frozen label head (trained at label `C=0.1` on shipped concept probabilities); repaired C3 uses a **separately refit** label head (label `C=1.0`, selected by the same procedure on the repaired probabilities). The shipped-versus-repaired contrast therefore measures the **combined intervention** (concept heads + label head), not concept-head regularization alone. The frozen-head oracle diagnostic below exists precisely to separate the input change from the head change inside the oracle condition.
* **Training data permitted:** the corrected train split (374 cases) for any head fit; the validation split (80 cases) for `C` selection only; test labels and test concept levels never enter any fit, tuning, or selection step. Test concept levels appear only as *inputs* of oracle conditions and as scoring truth.
* **Missing values:** none (manifest has no missing concept levels or labels; verified).
* **Probability clipping:** the concept log-loss endpoint uses the pinned scikit-learn 1.9.1 arithmetic (`eps = np.finfo(float64).eps`, clip, **no** renormalisation after clipping), the same implementation asserted against `sklearn.metrics.log_loss` to ≤1e-12 in Session 14 (deviation `PREREG-CLIP` there). Session 15 re-asserts the equality on its own helpers.

## 4. Comparisons

### 4.1 Phase 3A — shipped versus repaired C3 (reproduction of the preregistered Session 14 comparison)

Both arms are replayed from the stored checkpoints (no refit) on the frozen 80 test cases.

* **Estimand:** `Δ_AUROC = AUROC(repaired_C3) − AUROC(shipped_C3)`; paired percentile bootstrap over cases, n=2000, seed 0, identical resample indices for both arms, 95% percentile interval (`metrics.paired_difference`). A CI containing zero is not evidence of equivalence.
* **Context endpoints (same cases):** mean per-case per-concept log-loss (paired, `metrics.paired_mean_difference`) and per-concept argmax accuracy for both arms.
* **Reproduction targets** (Session 14's audited values, tolerance 5×10⁻⁷ on AUROC/diffs, 1e-6 on intervals): AUROC 0.697178 vs 0.703280; Δ_AUROC = +0.006102, CI [−0.040555, +0.053827]; Δ_logloss = −0.165442, CI [−0.265622, −0.077780].

### 4.2 Phase 3B — oracle diagnostics (reproduction + new exploratory condition)

All oracle conditions consume **true** test concept one-hots at inference and are upper-bound diagnostics, never deployable systems. Their height bounds what is achievable *given these annotations*; it does not validate annotation quality (inherent circularity).

1. **Refit-head oracle (reproduction, historically preregistered).** Train-only fit of a binary logistic head on true C3 one-hots, `C` tuned on validation (`models.tune_c`, shipped grid). Compared with the shipped predicted arm: `oracle_refit − shipped`, target +0.216629, CI [+0.0927, +0.3446].
2. **Frozen-head oracle (NEW, exploratory, not preregistered in any earlier session).** The **shipped C3 label head exactly as stored** (no fitting of any kind — pure forward pass of stored coefficients on true one-hot C3 levels). This holds the downstream function literally fixed and changes only the concept input, which is the tightest available version of "holding the downstream evaluation procedure fixed". It is a counterfactual forward pass, not a trained model; its inputs (hard one-hots) are out of the distribution the head was fitted on.
3. **Convention contrast (NEW, exploratory).** `oracle_refit − oracle_frozen` quantifies how much of the measured ceiling is a property of the head convention: "same procedure, head refit on oracle inputs" versus "same head, inputs changed".
4. **Residual gap (NEW, exploratory).** `oracle_refit − repaired` and `oracle_frozen − repaired` express the remaining diagnostic gap of the current best deployable arm.
5. **Secondary replay anchors (verification only).** Predicted C1 replay (0.700229), oracle.npz replay (0.941648), and `oracle_all7 − predicted_C1` (+0.241419, CI [+0.1238, +0.3682]) reproduce Session 13's secondary claims from stored checkpoints.

### 4.3 Provenance reconstructions (verification, not new conditions)

* **Repaired-arm reconstruction.** Re-run Session 14's exact fitting procedure (shipped grid for gate semantics: extended grid `[1e-6 … 10]`, predeclared argmin with larger-`C` float-tie break, label head on the unchanged shipped procedure) and verify the stored `repaired_C3.npz` arrays and test probabilities are reproduced (arrays ≤5×10⁻⁷; probabilities ≤5×10⁻⁷). This verifies the intervention's provenance; no reconstruction artifact is persisted.
* **Refit-oracle reconstruction** (Section 2.3) verified against Session 13's recorded per-case probabilities (≤5×10⁻⁷).

## 5. Preregistered versus exploratory

**Preregistered (this document, written before execution):** input-hash gating; split/alignment contract; Phase 3A estimand, estimator, direction, and reproduction targets; Phase 3B item 1 reproduction; the reconstructions; the anchor list; the status rules; the output paths.

**Exploratory (by declaration):** Phase 3B items 2–4 (frozen-head oracle, convention contrast, residual gaps). These are diagnostic decompositions suggested by the Session 15 brief; no selection is made on them and no headline claim depends on them. Session 13's original oracle contrast is treated as historically preregistered but is **re-verified as a reproduction** here, not re-analysed with new endpoint choices.

## 6. Uncertainty

* Estimators: `metrics.paired_difference` (AUROC contrasts) and `metrics.paired_mean_difference` (per-case log-loss contrast); percentile bootstrap, n=2000, seed 0, case-level; identical indices for both arms.
* Not captured: label-head tuning variance, concept-head selection variance, annotation noise, patient-level/prefix clustering (unavailable), dataset dependence, and the head-convention choice itself (for oracle contrasts — which is why both conventions are reported).
* A CI containing zero is not evidence of equivalence; no equivalence margin is claimed at n=80.

## 7. Verification anchors (expected before execution; checks, not results)

| Anchor | Expected | Tolerance |
|---|---|---|
| shipped_C3 replay AUROC | 0.697178 | 5×10⁻⁷ |
| repaired_C3 replay AUROC | 0.703280 | 5×10⁻⁷ |
| predicted_C1 replay AUROC | 0.700229 | 5×10⁻⁷ |
| oracle.npz (all-7) replay AUROC | 0.941648 | 5×10⁻⁷ |
| oracle_C3 refit AUROC | 0.913806 | 5×10⁻⁷ |
| Session 13 primary pair | +0.216629, CI [+0.0927, +0.3446] | 5×10⁻⁷ / 1e-3 |
| Session 14 Δ_AUROC | +0.006102, CI [−0.040555, +0.053827] | 5×10⁻⁷ / 1e-6 |
| Session 14 Δ_logloss | −0.165442, CI [−0.265622, −0.077780] | 1e-6 |
| Session 13 secondary pair | +0.241419, CI [+0.1238, +0.3682] | 5×10⁻⁷ / 1e-3 |
| `encoder_diagnostic.json` block B | `ceiling_shipped_pruned_bank` = 0.913806; `bottleneck_shipped_pruned_bank` = 0.6972 | exact / 5×10⁻⁵ |
| Input caches, checkpoints, manifest | Session 13/14 recorded SHA-256 digests | exact |
| Session 13/14 protocol & script hashes | Session 13/14 recorded SHA-256 digests | exact |

## 8. Stop conditions and status rules

* Any input SHA-256 mismatch or split-alignment failure → **BLOCKED**: abort before writing any output; report the exact mismatch; never regenerate.
* Any required artifact missing → the affected branch is reported BLOCKED; nothing is fabricated.
* Any anchor or reconstruction outside tolerance → recorded in the results; status at most **PARTIAL**; nothing is silently repaired.
* Output paths already exist → abort (`refusing to overwrite`); outputs are never overwritten.
* **PASS** requires: all input hashes match, alignment holds, repaired reconstruction and refit-oracle reconstruction pass, all anchors reproduce, and all comparisons are computed.

## 9. Outputs

* `reports/session15_oracle_gap_results.json` — conditions, per-case probabilities, comparisons, anchors, checks, hashes, limitations, status.
* `reports/session15_oracle_gap_analysis.md` — interpretation and audit trail.
* `experiments/session15_oracle_gap_audit/hash_ledger.json` — input and output hash ledger.
* `experiments/session15_oracle_gap_audit/per_case_predictions.csv` — per-case labels, C3 concept levels, and arm probabilities (Derm7pt is public; no patient identifiers exist).
* `scripts/session15_oracle_gap_audit.py`, `tests/test_session15_oracle_gap_audit.py`, `reports/session15_test_results.md`.

## 10. Limitations carried forward (stated wherever results are reported)

1. Oracle conditions consume ground-truth annotations at inference and are **upper bounds**; never system performance.
2. The oracle fits (or consumes) the same annotations that define its ceiling; annotation quality cannot be adjudicated.
3. Phase 3A measures the **combined** Session 14 intervention (concept heads + refit label head), not concept-head regularization alone.
4. The frozen-head oracle is an out-of-distribution forward pass of a head fit on soft probabilities; it is a diagnostic, not a model.
5. Case-level bootstrap at n=80; no patient identifier; prefix/lesion clustering not modelled; a CI containing zero is not equivalence.
6. Derm7pt-only evidence; no clinical-validity, deployment, or patient-level-generalisation claim is supported.
