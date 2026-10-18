# Session 13 — Oracle-Concept Bottleneck: Analysis and Audit Trail

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Status:** **PASS** — all input hashes verified, all six anchor reproductions inside tolerance, checkpoint identity confirmed by refit, nothing historical modified
**Artifacts:** `scripts/session13_oracle_bottleneck.py` → `reports/session13_oracle_bottleneck_results.json` (this file is the human-readable companion)
**Protocol:** `reports/session13_oracle_bottleneck_protocol.md` (written before any result; SHA-256 recorded in the results JSON)

---

## 1. What was measured

The missing matched comparator for the shipped C3 bottleneck: a binary label head on **true annotated one-hot concept levels** of the bank `pigment_network`, `dots_and_globules`, `blue_whitish_veil`, with its regularization constant selected by the pipeline's own procedure (`models.tune_c`, validation split, grid `[0.01, 0.1, 1.0, 10.0]`) and final fit on the train split only. Compared against the frozen shipped checkpoint replay (`C3.npz`) on exactly the same 80 corrected test cases, same row order.

Primacy of the comparison: the primary estimate is `oracle_C3_tuned − predicted_C3`; the C-grid panel and the fixed-C replays are reported for provenance and completeness and were not used to select anything.

## 2. Provenance resolution: what 0.913806 actually is

`0.913806` is an **oracle-concept** number, not shipped-system performance: it is produced by `scripts/encoder_diagnostic.py:174-184` (`_oracle_auc`) as the diagnostic's "ceiling_shipped_pruned_bank" block — true C3 one-hot levels, train-fit label head, test-eval, at **fixed `C=1.0`** (a diagnostic convention, not the validation-tuned pipeline convention). It was previously the only oracle-with-C3-bank number in the project, and its conventions did not match the shipped C3 pipeline (`C=1.0` vs validation-tuned).

This session closes that gap with an independent measurement. The two conventions **coincide for this bank**: `models.tune_c` selected `C=1.0` — validation log-loss across the grid was 0.463527 (0.01), 0.330952 (0.1), **0.305196 (1.0)**, 0.306610 (10.0). The matched-convention oracle is therefore 0.913806 as well, now established by its own fit rather than inferred from the fixed-C diagnostic. Historical definitions stand; nothing needed revision.

## 3. Results

### 3.1 Conditions (AUROC on the 80 corrected test cases)

| Condition | Provenance | Input space | AUROC |
|---|---|---|---|
| `predicted_C3_checkpoint` | frozen `checkpoints/C3.npz`, replayed | predicted concept probabilities | 0.697178 |
| **`oracle_C3_tuned` (primary)** | **new fit, validation-tuned `C=1.0`** | **true C3 one-hot levels** | **0.913806** |
| `oracle_C3_fixed_C1` | diagnostic convention replay | true C3 one-hot levels | 0.913806 |
| `predicted_C1_checkpoint` | frozen `checkpoints/C1.npz`, replayed | predicted concept probabilities (all 7) | 0.700229 |
| `oracle_all7_tuned_checkpoint` | frozen `checkpoints/oracle.npz`, replayed | true all-7 one-hot levels | 0.941648 |
| `oracle_all7_fixed_C1` | diagnostic convention replay | true all-7 one-hot levels | 0.940885 |
| `features_only_C0_checkpoint` | frozen `checkpoints/C0.npz`, replayed | projected image features (context only) | 0.745233 |

### 3.2 Paired bootstrap comparisons (case-level, n=2000, seed 0, 95% percentile CI)

| Comparison | Difference | 95% CI | p |
|---|---|---|---|
| **Primary: oracle_C3_tuned − predicted_C3** | **+0.216629** | **[+0.0927, +0.3446]** | <1e-12 |
| Secondary: oracle_all7_tuned − predicted_C1 | +0.241419 | [+0.1238, +0.3682] | <1e-12 |
| Historical mixed-convention: oracle_C3_fixed − predicted_C3 | +0.216629 | [+0.0927, +0.3446] | <1e-12 |
| Convention sensitivity: oracle_C3_tuned − oracle_C3_fixed | 0.000000 | [0, 0] | 1.0 |

The historical mixed-convention row is numerically identical to the primary row because the tuned selection returned `C=1.0`; the sensitivity row is exactly zero because the two arms are the same fit by construction, not merely close.

### 3.3 Exploratory C-grid panel (no selection; descriptive only)

| C | oracle_C3 AUROC | predicted_C3 AUROC |
|---|---|---|
| 0.01 | 0.919146 | 0.691838 |
| 0.1 | 0.927536 | 0.697178 |
| 1.0 | 0.913806 | 0.707857 |
| 10.0 | 0.927536 | 0.706331 |

Two observations, neither promoted: (a) the predicted arm stays in 0.69–0.71 across two orders of magnitude of `C` and never approaches the oracle arm — the information-loss conclusion does not depend on the regularization choice; (b) the oracle arm's test maximum (0.9275) sits at non-tuned `C` values, which is a test-set coincidence the protocol pre-committed not to select on. The validation-tuned estimate remains 0.913806.

## 4. Interpretation against the protocol hypotheses

* **H-prediction — supported.** Substituting true concepts for predicted concepts inside the same bottleneck recovers +0.2166 AUROC [0.0927, 0.3446] on the shipped bank. The shipped gap (0.9138 − 0.6972 ≈ 0.217) is dominated by **concept-prediction error**, i.e. by the concept heads / encoder representation, not by the bottleneck's downstream geometry.
* **H-downstream — not supported.** Two independent checks: (a) the C3 oracle reaches 0.9138 with only 3 concepts, far above the features-only reference 0.7452 — the label head and compressed representation can clearly exploit a correct concept vector; (b) the predicted arm fails to rise at *any* `C` in the panel, so the shortfall is not a regularization artifact. The downstream architecture is not the binding constraint.
* **H-annotation — not adjudicated (cannot be).** The oracle fits the same annotations that define its ceiling. A high oracle bounds what is achievable *given these annotations*; it says nothing about annotation noise or clinical validity. This circularity is inherent and restated in §6.

The all-7 matched pair (+0.2414) replicates the same pattern one level up: the seven-concept oracle is the project's highest measured ceiling (0.9416), and the all-7 predicted bottleneck (0.7002) is no better than the 3-concept predicted bottleneck (0.6972) — additional predicted concepts currently buy nothing, while additional *true* concepts buy ~0.028.

## 5. Verification and audit trail

**Input integrity (all verified before computation; all match again after):** three feature caches, four checkpoints, and the split manifest, SHA-256-compared to dossier digests (`98a3853…`, `7dd19e2…`, `423656d…`; checkpoints `001e4b4…`, `bad45ae…`, `a788536…`, `24a9c58…`; manifest `5bfae41…`). Split membership digests (`features.split_digest`) match the cache filenames for train/valid/test; manifest labels and all seven concept columns align **in row order** with the caches (checked, not assumed).

**Anchor reproductions (all within tolerance; exact recomputations at 5e-7, 4-dp historical at 5e-5):**

| Anchor | Expected | Recomputed | Verdict |
|---|---|---|---|
| predicted_C3 replay | 0.697178 | 0.697178 | pass |
| predicted_C1 replay | 0.700229 | 0.700229 | pass |
| features_only_C0 replay | 0.745233 | 0.745233 | pass |
| oracle.npz replay | 0.9416 (4 dp) | 0.941648 | pass |
| oracle_C3 fixed C=1.0 | 0.913806 | 0.913806 | pass |
| oracle_all7 fixed C=1.0 | 0.940885 | 0.940885 | pass |

**Checkpoint identity (refit-back check):** refitting C3 and C1 through `experiments.run_linear_cbm` reproduces the stored label-head coefficients and concept-head coefficients at 0.0 max-abs difference and test probabilities within 2.0e-7 / 1.4e-7 (float32 checkpoint storage of float64 fits). The oracle refit (`experiments.run_oracle`) matches `oracle.npz` at 0.0 coefficient difference and 0.0 probability difference. No checkpoint was written, moved, or modified.

**Matrix-path consistency:** the locally implemented concept-probability forward pass used by the C-grid panel agrees with the reference `confirmatory.apply_checkpoint` replay at ≤1e-12 on the test split before being used.

**Repository state:** git HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` unchanged; all 23 tracked artifacts in the pre-execution hash manifest verify clean (`sha256sum -c`); `git status --porcelain` diff versus the pre-execution snapshot shows **only the three new Session 13 files** (protocol, results JSON, script). No existing script, report, checkpoint, cache, split, or preregistration file was touched.

**Environment:** Python 3.12.13, numpy 2.5.3, scikit-learn 1.9.1, scipy 1.18.1, pandas 3.0.6 (recorded in the results JSON with platform string). Determinism: `fit_projection` `random_state=0`; LR solvers deterministic; bootstrap seed 0.

**Reproduce:** from the repository root, `.venv/bin/python scripts/session13_oracle_bottleneck.py` (refuses to overwrite an existing results file).

**Deviations:** none. The protocol's stop conditions never triggered. Tolerance headroom: the largest anchor error was 0.0 (exact anchors) and 4.8e-5 (the 4-dp oracle replay at 0.941648 vs its rounded recording 0.9416), inside its relaxed tolerance.

## 6. Limitations (restated from the results artifact)

1. The oracle consumes ground-truth annotations at inference and is an **upper bound**, not a deployable system; it must never be cited as system performance.
2. The oracle fits the annotations it consumes; its height does **not** validate annotation quality or clinical utility (H-annotation circularity).
3. The paired bootstrap captures **test-sampling variance only** — not annotation noise, not label-head tuning variance, and not patient-level clustering (Derm7pt has no patient identifier). With 80 test cases the primary CI is wide; a CI containing zero would not have been evidence of equivalence, and the one here excludes zero by a margin.
4. The oracle arm bypasses encoder, projection, and concept heads by construction; the comparison isolates concept-prediction error **within the shipped bank**, not encoder capability in general.
5. The C-grid panel is exploratory; no value from it is promoted to a headline estimate.

## 7. Conclusion and recommendation for the next session

Within the shipped C3 bottleneck and the corrected prospective split, **concept-prediction error accounts for essentially the entire oracle gap**: true concepts recover +0.2166 AUROC (≈100% of the 0.217 shortfall), reaching the annotation ceiling of 0.913806 while the features-only arm sits at 0.745233. The downstream label head is not implicated; the constraint is the image→concept pathway (concept heads on the frozen 128-d projected representation).

Recommendation: treat 0.913806 as the audited C3-bank ceiling *given these annotations* and stop spending sessions on oracle diagnostics — the lever is concept-head/representation quality. The next session's natural target is an isolated, preregistered concept-head improvement (e.g. richer bottleneck input representation) with deployed-model claims kept strictly separate from ceiling language.
