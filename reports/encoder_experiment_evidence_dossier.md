# Evidence Dossier — Encoder Diagnostic, E1 (Feature-Layer Ablation), E2 (Concept-Supervised Adaptation)

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Dossier scope:** Recovery, audit and independent verification of three experiments: the encoder diagnostic, E1, E2.
**Date of audit:** 2026-10-15
**Auditor mode:** Read-only evidence recovery. No new training experiment was started. No historical artifact, dataset, split, checkpoint or preregistration file was modified.

**Status vocabulary used throughout:**

| Status | Meaning |
|---|---|
| VERIFIED | Independently recomputed from source artifacts; agrees within stated tolerance |
| PARTIALLY VERIFIED | Recomputed, but a residual or qualification remains |
| NOT VERIFIED | Code inspected; no artifact exists permitting independent recomputation |
| BLOCKED | Cannot be checked with available data, compute or metadata |
| NOT APPLICABLE | Does not arise for this experiment |

---

## 1. Executive summary

All three experiments were recovered. **Every reported number in all three artifacts reproduces**, with four fully-explained residuals and one genuine internal inconsistency (§10). E2 additionally reproduces **bit-exactly** from an independent re-execution of the unmodified script (238 of 238 substantive fields identical). This is an unusually clean evidentiary position and it means the findings below are measurement facts, not transcription.

The scientific picture these measurements support is **not** the one the experiments were designed to test.

**Six findings, in order of evidential weight.**

1. **The concept bottleneck is not merely failing to help — it is destroying information that the frozen features already carry.** On the identical split and projection, a logistic head on raw projected features scores **0.745233** while a logistic head on the *predicted* concepts scores **0.700229** (`encoder_diagnostic.json` §C, both VERIFIED). Adding the predicted concepts back on top of the features changes AUROC by **+0.000763** — statistically indistinguishable from zero. The bottleneck is a net negative channel, not a weak one. This is the single most consequential measurement in the dossier and it is not discussed anywhere in `method_decision.md`.

2. **E2 detects an AUROC movement that is inconclusive, and detects no concept-prediction improvement at all.** Across three seeds the adapted encoder raises C3-bank AUROC from 0.697178 to a mean of **0.751844** (SD 0.023341, delta +0.054666) — but no seed's paired bootstrap interval excludes zero, mean concept accuracy *falls* by 0.015278, and the all-seven mean concept accuracy falls by **0.021429** (0.725 vs 0.746429). E2 improved the downstream number without improving the thing the downstream number is supposed to depend on.

3. **The study's decision threshold (0.0798) is wrong by a factor of ~2, confirmed by two independent routes.** The threshold is `(z₀.₉₇₅ + z₀.₈₀) × 0.0285` — a standard error measured for a **C-Rule vs C0 AUROC contrast on the n=393 official split**, applied instead to **n=80 concept-accuracy contrasts**. Independently: (a) `reports/feasibility_gate.json` records the protocol's own run-time measurement of that same contrast on the primary split as **0.0604**, implying a margin of **0.1692**; (b) E2's *own* paired bootstrap intervals have half-widths of 0.1032–0.1221, implying a minimum detectable effect of **0.1633**. Both routes put the true bar at ≈0.165, not 0.0798. This matters in **both** directions: it makes the bank-selection ceiling (+0.0336) even more decisively unresolvable, and it means E2's +0.0547 was never capable of clearing the bar as stated.

4. **E1 falsified the hypothesis it was built to test.** E1's motivating correction was that global average pooling erases the spatial structure the checklist criteria depend on. Testing it directly — `layer4` at a 4×4 grid versus the shipped `layer4` at 7×7-GAP, same depth, same PCA width — gives AUROC **0.698703 vs 0.700229** and mean concept accuracy **0.689286 vs 0.746429**. Retaining spatial layout made concept prediction *worse*. The pooling artefact is not the explanation.

5. **The E1 artifact's own `reading` block under-reports its grid.** The maximum concept accuracy over the projection sweep (0.758929) is surfaced; the maximum **AUROC** over the same sweep is not. It is **0.769641** at `layer1` with effective PCA width 373 — a gain of **+0.069412** over the shipped representation, more than twice any gain the `reading` block reports. It remains below the (corrected) resolution bar, so no conclusion changes, but the artifact presents a flatter picture of E1 than its own data contains.

6. **None of the three experiments is preregistered.** The diagnostic appears in no preregistration and carries no `declared_in` field; it *ran before* `method_decision.md` was written, making it the input to the decision document rather than an experiment the document authorises. E1 and E2 are declared only in `method_decision.md` §4.1/§5 — an uncommitted, self-attested document, written roughly five minutes before the E1 script and rewritten after both experiments had run. All eight files are untracked and have never been committed. Under `preregistration_v2.md` §7.3 these are **exploratory** and "excluded from confirmatory claims".

**Is the original research question still identifiable?** Partly. The causal chain *"an inadequate encoder representation causes concept-bottleneck failure"* is **falsified as stated** — E1 and E2 were the falsification test and both came back negative or null, and `method_decision.md` §8 concedes this. What survives is a different and better-supported question, set out in §13.

---

## 2. Repository state and evidence provenance

| Property | Value |
|---|---|
| Repository root | `/home/aminul/Development/research/concept-cbm-guidelines` |
| Branch | `main` |
| HEAD | `21d444e53e61efef712be9ecb38cc0cb3335c008` |
| Tracking | `origin/main`, 13 commits ahead |
| Working tree at audit start | 45 porcelain entries (37 staged modifications/renames, 8 untracked) |
| Working tree at audit end | 45 porcelain entries + 4 new untracked files created by this audit |

All pre-existing staged modifications and untracked files were left **untouched**. See §15 for the before/after `git status` comparison.

### 2.1 The encoder programme is entirely outside version control

```
$ git log --oneline --all -- scripts/encoder_diagnostic.py
$ git log --oneline --all -- scripts/encoder_layer_ablation.py
$ git log --oneline --all -- scripts/encoder_concept_adaptation.py
$ git log --oneline --all -- 'reports/encoder*'
$ git log --oneline -- reports/method_decision.md
$ git log --oneline -- reports/scientific_failure_analysis.md
(no output for any of the above)
```

None of the three scripts, the three result artifacts, `method_decision.md` or `scientific_failure_analysis.md` has ever been committed, on any branch, or in any dangling object. There is no commit-level provenance for any encoder result.

### 2.2 Filesystem birth times establish execution order

| Artifact | ext4 birth | modify | Interpretation |
|---|---|---|---|
| `configs/preregistration_v2.md` | 2026-10-11 12:37:56 | **2026-10-12 22:00:04** | Last preregistration edit — ~22 h before the encoder work |
| `scripts/encoder_diagnostic.py` | **2026-10-13 20:04:49** | 2026-10-13 20:05:47 | Diagnostic script |
| `reports/encoder_diagnostic.json` | 2026-10-13 20:05:24 | 2026-10-13 20:07:08 | Diagnostic **ran before the decision doc existed** |
| `reports/method_decision.md` | 2026-10-13 20:06:35 | 2026-10-15 20:45:11 | Decision doc written 1 min 11 s after the diagnostic |
| `scripts/encoder_layer_ablation.py` | **2026-10-13 20:11:59** | 2026-10-13 21:05:19 | E1 script, 5 min 24 s after the decision doc |
| `reports/encoder_layer_ablation.json` | 2026-10-13 21:03:03 | 2026-10-15 20:47:32 | E1 results |
| `scripts/encoder_concept_adaptation.py` | 2026-10-13 21:07:45 | 2026-10-15 20:36:17 | E2 script, ~61 min after E1 results |
| `reports/encoder_concept_adaptation.json` | 2026-10-13 21:32:09 | 2026-10-15 20:43:42 | E2 results |
| `reports/scientific_failure_analysis.md` | 2026-10-13 12:32:53 | 2026-10-13 12:32:53 | Birth == modify to the microsecond |

Three provenance consequences:

- **The diagnostic is upstream of the decision document, not governed by it.** `encoder_diagnostic.py:4` states "Every figure cited in `reports/method_decision.md` is produced here." The diagnostic therefore *supplies the premises* of `method_decision.md` §1 and §2 — including the +0.0336 ceiling that retires concept-bank selection as the study object. It cannot be a test of that document's conclusions.
- **E1's script was modified 2 min 16 s after E1's results were written** (21:03:03 → 21:05:19), and both E1 and E2 results were re-emitted on 2026-10-15 with no digest anchoring either script version. Which script version produced which numbers is not recoverable from the record.
- **`scientific_failure_analysis.md` is an original Session 12 report**, not a reconstruction or later revision: birth equals modify to the microsecond, it is untracked and never committed, and `git fsck --lost-found` shows no dangling object containing it. Its own header states "Session 12 made no changes other than adding this file."

### 2.3 Preregistration status

| Experiment | In `preregistration.md`? | In `preregistration_v2.md`? | In amendment ledger? | Verdict |
|---|---|---|---|---|
| Encoder diagnostic | No | No | No | **UNDECLARED** |
| E1 feature-layer ablation | No | No | No | **POST-HOC DECLARED** |
| E2 concept-supervised adaptation | No | No | No | **POST-HOC DECLARED** |

Exhaustive keyword search of both preregistrations returns **0 hits** for `E1`, `E2`, `ablation`, `fine-tun`, `finetun`, `adapt`, `layer1..4`, `concept-supervised`. Every `encoder` occurrence asserts the encoder is *frozen* (`preregistration.md:63`, `preregistration_v2.md:41,302,321,385,665`). `preregistration_v2.md` §10.2's ledger ends at amendment **A16, dated 2026-10-12**; there is no A17. E2's frozen-layer-unfreezing is a protocol-level change that no amendment authorises.

None of the four provenance/manifest files (`artifact_recovery_log.md`, `experiment_run_manifest.json`, `experiment_status_table.md`, `pre_remediation_hashes.txt`) mentions any encoder experiment — all four predate the work by 1–3 days. Neither deviation register records it. No test references any encoder file (`grep -rl` over `tests/` returns nothing).

**Assessment:** pre-specification here is *self-attested, not auditable*. E1/E2 were prospectively declared relative to an uncommitted document over an unwitnessed ~5-minute window, with the analysis code subsequently modified.

---

## 3. Artifact inventory

| Artifact | Actual path | Exists? | Type | Provenance | Inspected? | Relevant experiment |
|---|---|---|---|---|---|---|
| Encoder diagnostic script | `scripts/encoder_diagnostic.py` | Yes | Python, 526 lines | Untracked, birth 2026-10-13 20:04:49 | Yes | Diagnostic |
| Encoder diagnostic results | `reports/encoder_diagnostic.json` | Yes | JSON, 243 lines | Untracked, never committed | Yes | Diagnostic |
| E1 script | `scripts/encoder_layer_ablation.py` | Yes | Python, 411 lines | Untracked; modified after results | Yes | E1 |
| E1 results | `reports/encoder_layer_ablation.json` | Yes | JSON, 588 lines | Untracked; re-emitted 2026-10-15 | Yes | E1 |
| E2 script | `scripts/encoder_concept_adaptation.py` | Yes | Python, 477 lines | Untracked; revised 2026-10-15 | Yes | E2 |
| E2 results | `reports/encoder_concept_adaptation.json` | Yes | JSON, 355 lines | Untracked; re-emitted 2026-10-15 | Yes | E2 |
| Decision document | `reports/method_decision.md` | Yes | Markdown, 307 lines | Untracked, never committed | Yes | All three |
| Session 12 report | `reports/scientific_failure_analysis.md` | Yes | Markdown, 612 lines | Untracked; birth==modify | Yes | Context |
| Train feature cache | `data/features/train_b26986b30912_resnet50_lvl3_af9820c4.npz` | Yes | npz, (374, 2048) f32 | SHA-256 matches diagnostic record | Yes | All three |
| Valid feature cache | `data/features/valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz` | Yes | npz, (80, 2048) f32 | SHA-256 matches diagnostic record | Yes | All three |
| Test feature cache | `data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz` | Yes | npz, (80, 2048) f32 | SHA-256 matches diagnostic record | Yes | All three |
| E1 layer1 features | `data/features/layer_ablation/layer1_p4.npz` | Yes | npz, (n, 4096) | Untracked; birth 2026-10-13 20:22 | Yes | E1 |
| E1 layer2 features | `data/features/layer_ablation/layer2_p4.npz` | Yes | npz, (n, 8192) | Untracked | Yes | E1 |
| E1 layer3 features | `data/features/layer_ablation/layer3_p4.npz` | Yes | npz, (n, 16384) | Untracked | Yes | E1 |
| E1 layer4 features | `data/features/layer_ablation/layer4_p4.npz` | Yes | npz, (n, 32768) | Untracked | Yes | E1 |
| Frozen C1 checkpoint | `experiments/prospective_v2/checkpoints/C1.npz` | Yes | npz, 23980 B | Tracked, commit `21d444e` | Yes | Diagnostic §C |
| Frozen C3 checkpoint | `experiments/prospective_v2/checkpoints/C3.npz` | Yes | npz, 10292 B | Tracked | Yes | Diagnostic §B/§C |
| Split manifest | `data/manifests/primary_splits.csv` | Yes | CSV, 534 rows | Tracked | Yes | All three |
| Preregistration v1 | `configs/preregistration.md` | Yes | Markdown | Tracked, `f185852` | Yes | Threshold provenance |
| Preregistration v2 | `configs/preregistration_v2.md` | Yes | Markdown | Tracked, `174e0b0` | Yes | Pre-registration status |
| Runtime noise floor | `reports/feasibility_gate.json` | Yes | JSON | Tracked | Yes | Threshold provenance |
| Per-case predictions (any encoder experiment) | — | **No** | — | — | — | — |
| Per-seed E2 checkpoints | — | **No** | — | — | — | — |
| Tests for encoder experiments | — | **No** | — | — | — | — |

No credentials, patient identifiers, raw image data or model weights are reproduced in this dossier.

---

## 4. Experiment implementation map

### 4.1 The feature-cache naming question — resolved from code

The task brief flagged the `lvl3` token as ambiguous. It is **definitively `concept_levels=3`, not ResNet-50 `layer3`**, established from source rather than from the filename:

```python
# src/concept_cbm/features.py:90-99
def cache_path(split_name, digest, backbone, levels, encoding_version=None):
    version = encoding_digest() if encoding_version is None else encoding_version
    return FEAT_DIR / f"{split_name}_{digest}_{backbone}_lvl{levels}_{version}.npz"
```

The `levels` argument is `int(cfgmod.CFG["concept_levels"])` (`pipeline.py:203`), and `configs/config.json` sets `"concept_levels": 3`. So `train_b26986b30912_resnet50_lvl3_af9820c4.npz` parses as `train` · `b26986b30912` (split digest) · `resnet50` (backbone) · **`lvl3` = concept_levels** · `af9820c4` (encoding-table digest).

**The shipped representation is ResNet-50 `layer4` after global average pooling over the 7×7 grid, i.e. 2048-dimensional.** The E1 artifact's `correction_to_the_diagnosis.finding` states this correctly, and it is independently confirmed here: the shipped `X` arrays are `(374, 80, 80) × 2048`, matching `configs/config.json` `"feat_dim": 2048`, which is `layer4`'s channel count after `AdaptiveAvgPool2d(1)`. **VERIFIED.**

### 4.2 Split and split-integrity machinery

```python
# src/concept_cbm/features.py:70-73
def split_digest(case_numbers, name):
    """Stable digest of a split's membership, so re-splitting invalidates the cache."""
    payload = f"{name}:" + ",".join(str(c) for c in sorted(int(c) for c in case_numbers))
    return hashlib.sha256(payload.encode()).hexdigest()[:12]
```

The 12-hex token is a **SHA-256 of split membership**, carrying no patient, lesion or image information. All three digests were recomputed from `primary_splits.csv` and match the cache filenames exactly — **VERIFIED** (E1 additionally asserts this at `encoder_layer_ablation.py:243-250`, aborting if the split and cache diverge).

Split mechanism: label-stratified random shuffle of `case_num`, seed `20261010`, fractions 0.70/0.15/0.15 (`data.py:287-317`; `configs/config.json` `split_source: official_train_valid`). Never grouped, by patient or otherwise, in the primary split.

### 4.3 Shared pipeline mechanics

| Element | Value | Source |
|---|---|---|
| Backbone | ResNet-50, `IMAGENET1K_V1`, frozen | `tvm.resnet50(weights=...)`; E1/E2 `model.eval()` |
| Preprocessing | `featmod.TRANSFORM` (shared transform object) | `encoder_layer_ablation.py:150`, `encoder_concept_adaptation.py:123` |
| Projection | `StandardScaler` → `PCA(n_components=min(128, n_train−1, n_feat), random_state=0)`, **fitted on train only** | `models.py:39-46` |
| Concept heads | One multinomial `LogisticRegression` per concept; constant head if a level is single-valued | `models.py:84-97` |
| `C_concept` | Selected on **validation** by mean `log_loss`, grid `[0.01, 0.1, 1.0, 10.0]` | `models.py:108-120` |
| Label head | `LogisticRegression(C, max_iter=5000)`; `C` selected on **validation** by `log_loss` | `models.py:70-78` |
| AUROC | `sklearn.roc_auc_score` with a silenced non-normalisation warning | `metrics.py:30-39` |
| Test split role | Prediction/reporting only in all three scripts | Declared in each artifact's `protocol` |

**Label-head regularisation convention differs between experiments — a material caveat.** The diagnostic's blocks A and C use **fixed** `C` (oracle `C=1.0`, block C `C=0.1`), while E1 and E2 use validation-tuned `tune_c`. Figures from the two conventions are not interchangeable:

| Condition | Fixed C=0.1 (diagnostic convention) | Validation-tuned (pipeline convention) |
|---|---|---|
| `features_only` | **0.784897** | **0.745233** |
| `predicted_concepts_only` | 0.700229 | 0.700229 |
| `predicted_concepts_plus_features` | 0.78566 | 0.745233 |

The 0.784897 figure that anchors §1 of `method_decision.md` is the **fixed-C** variant. Under the pipeline's own convention it is 0.745233. Both are VERIFIED; the choice is consequential and undocumented in the artifact's `description` field.

### 4.4 Concept annotations are fully dense — missing-label handling does not arise

Level distributions were enumerated directly from the caches. **Every cell is 0, 1 or 2; there are no negative values, no NaN, and no sentinel codes anywhere.**

| Concept | train (374) | valid (80) | test (80) | Observed levels |
|---|---|---|---|---|
| pigment_network | 147 / 146 / 81 | 36 / 31 / 13 | 28 / 36 / 16 | 3 |
| streaks | 238 / 37 / 99 | 54 / 9 / 17 | 51 / 10 / 19 | 3 |
| pigmentation | 223 / 51 / 100 | 45 / 7 / 28 | 52 / 8 / 20 | 3 |
| regression_structures | 281 / 93 | 59 / 21 | 62 / 18 | **2** |
| dots_and_globules | 88 / 149 / 137 | 14 / 30 / 36 | 12 / 34 / 34 | 3 |
| blue_whitish_veil | 306 / 68 | 59 / 21 | 68 / 12 | **2** |
| vascular_structures | 296 / 49 / 29 | 65 / 9 / 6 | 73 / 4 / 3 | 3 |

Consequences:

- **No missing-annotation problem exists**, so the prohibition on treating missing concepts as negatives is satisfied by construction. No masking is required anywhere. (VERIFIED)
- **Two concepts — `regression_structures` and `blue_whitish_veil` — are observed at only two levels.** E2's `_loss` docstring (`encoder_concept_adaptation.py:144-153`) claims such a concept "contributes against its observed levels rather than a fabricated third". This is accurate about *labels* (no third target is fabricated), but the softmax normaliser still spans three logits and `predict_concepts` emits a 3-wide block. These two concepts are structurally easier to get "right" and structurally incapable of expressing a third state.
- **`vascular_structures` has only 3 level-2 cases in test.** Its 0.9125 "accuracy" is 73/80 = predicting the majority class. It is a degenerate concept for evaluation purposes, and it contributes 1/7 of every seven-concept mean. This materially inflates all mean-concept-accuracy figures in the dossier's source artifacts.

Label prevalence is balanced across splits by construction: train 104/374, valid 22/80, test 23/80 positives.

### 4.5 Metric definitions

| Metric | Definition | Unit of evaluation |
|---|---|---|
| AUROC | `sklearn.roc_auc_score(y_test, p_positive)` | 80 test cases |
| Mean concept accuracy | Unweighted mean over bank concepts of per-concept argmax accuracy on test | 80 test cases per concept |
| Majority baseline | `max(count of level)/n` **computed on the test split** | 80 test cases |
| Paired bootstrap CI (E2) | 2000 resamples of the 80 test cases with replacement; percentile interval on the paired difference | 80 test cases |

**The majority baseline is a test-split quantity.** It involves no fitting, so it is not "using test for model selection" in the usual sense, but it is computed from test labels and the artifacts do not say so.

---

## 5. Encoder diagnostic: full protocol and results

**Script:** `scripts/encoder_diagnostic.py` · **Artifact:** `reports/encoder_diagnostic.json` · **Stage:** UNDECLARED (post-hoc exploratory)

### 5.1 Protocol

- **Case set:** corrected (prospective_v2) — train 374 / valid 80 / test 80.
- **Concepts evaluated:** all 7 annotated criteria.
- **Label heads fitted on:** train only. **Concept heads fitted on:** train only.
- **Validation:** prediction only in blocks A/B/C; used for `tune_c` in block D's successor paths.
- **Test:** reporting only; no fit, no tuning, no selection (declared in the artifact).
- **Tuning:** none performed; constants are fixed (see §4.3).
- **Input hashes recorded** for all three feature caches and **all three match the live files** — VERIFIED.

### 5.2 Block A — concept space (oracle enumeration)

A label head is fitted on the **true** concept one-hots for each of the 127 non-empty subsets; nothing is predicted. Fixed `C=1.0`.

| Bank size | n subsets | mean AUROC | sd | min | max |
|---|---|---|---|---|---|
| 1 | 7 | 0.686499 | 0.131861 | 0.502670 | 0.850877 |
| 2 | 21 | 0.801515 | 0.083543 | 0.561785 | 0.899695 |
| 3 | 35 | 0.862940 | 0.049100 | 0.727307 | 0.934401 |
| 4 | 35 | 0.897930 | 0.029397 | 0.799771 | 0.938978 |
| 5 | 21 | 0.917893 | 0.017938 | 0.886346 | 0.944699 |
| 6 | 7 | 0.930696 | 0.012989 | 0.914569 | 0.947368 |
| 7 | 1 | 0.940885 | — | 0.940885 | 0.940885 |
| **all 127** | 127 | **0.866136** | 0.079833 | — | — |

All means, minima, maxima and the best subset (`blue_whitish_veil, dots_and_globules, pigment_network, pigmentation, streaks, vascular_structures` = 0.947368) reproduce exactly — **VERIFIED**.

**Convention discovered:** all `sd` values use the **sample** standard deviation (`ddof=1`), consistently, but the artifact does not state this. Recomputing with `ddof=0` gives 0.079518 rather than 0.079833 for the all-subsets row. This is a documentation gap, not an error — **PARTIALLY VERIFIED** until documented.

### 5.3 Block B — gap decomposition

| Quantity | Reported | Recomputed | Status |
|---|---|---|---|
| `ceiling_all_seven` | 0.940885 | 0.940885 | VERIFIED |
| `ceiling_shipped_pruned_bank` | 0.913806 | 0.913806 | VERIFIED |
| `bottleneck_shipped_pruned_bank` | 0.6972 | 0.697178 | PARTIALLY VERIFIED — see below |
| `composition_cost` | −0.027079 | −0.027079 | VERIFIED |
| `prediction_cost` | −0.216606 | −0.216628 | PARTIALLY VERIFIED |
| `total_gap` | 0.243685 | 0.243707 | PARTIALLY VERIFIED |
| `prediction_share_of_gap_magnitude` | 0.888879 | 0.888887 | PARTIALLY VERIFIED |
| `composition_share_of_gap_magnitude` | 0.111121 | 0.111113 | PARTIALLY VERIFIED |

`block_b_gap` (`encoder_diagnostic.py:290`) reads `realised = REFERENCE["C3_auroc"]` — a **hardcoded constant, not a recomputation**. The C3 frozen checkpoint independently yields 0.697178, so 0.6972 is that value rounded to four decimals. Recomputing with the exact value shifts all four derived quantities by ~2 × 10⁻⁵. Cause fully identified; no unexplained residual. The four rows are marked outside tolerance for that reason and no other.

**Internal labelling ambiguity.** Block B's bottleneck is the **C3 bank** (0.6972); block C's `predicted_concepts_only` is the **C1 bank** (0.700229, from the frozen C1 checkpoint). Both fields read as "the bottleneck" but they are different systems differing by 0.003. Block B is internally consistent (0.6972 against the C3 ceiling 0.913806); block C's field name does not identify its bank.

### 5.4 Block C — incremental information *(the most consequential block)*

All three heads fitted on train at fixed `C=0.1`, scored once on test. The concept probabilities come from the **frozen C1 checkpoint**, not from refitted heads.

| Condition | Reported | Recomputed | Status |
|---|---|---|---|
| `predicted_concepts_only` | 0.700229 | 0.700229 | VERIFIED |
| `features_only` | 0.784897 | 0.784897 | VERIFIED |
| `predicted_concepts_plus_features` | 0.78566 | 0.78566 | VERIFIED |
| `true_concepts_onehot_oracle` | 0.940885 | 0.940885 | VERIFIED |
| `incremental_value_of_predicted_concepts` | 0.000763 | 0.000763 | VERIFIED |
| `concepts_true_but_unpredicted_would_add` | 0.155988 | 0.155988 | VERIFIED |

Read correctly, this block says:

1. **Features alone (0.784897) beat predicted concepts alone (0.700229) by 0.0847.** The bottleneck is a *net negative* channel relative to the representation it compresses.
2. **Predicted concepts add +0.000763 on top of features** — nothing. The artifact's own description correctly labels `predicted_concepts_plus_features` a "diagnostic upper bound that deliberately leaks image evidence past the bottleneck; it is not an experimental condition and must never be reported as one." That warning is well-placed and is honoured here.
3. **True concepts would add 0.155988 over features** — the concept channel is worth something, but only when it is *correct*.

The 0.700229 figure comes from rebuilding the frozen C1 checkpoint through `_concept_probabilities`, which requires the explicit two-class sigmoid branch (`coef.shape[0] == 1`) — two of the seven concepts take it. That branch was reconstructed independently here and reproduces exactly.

### 5.5 Block D — concept recoverability

Six model families, fitted on train (128-d projected features), scored on test. All per-concept accuracies, all six means, the majority baseline, and the counts (5 beats / 2 ties / 6 best-or-tied) reproduce exactly — **VERIFIED**.

| Concept | majority | logreg C=0.01 (shipped) | C=1.0 | C=100 | SVC-rbf | kNN-5 | kNN-25 | best | margin |
|---|---|---|---|---|---|---|---|---|---|
| pigment_network | 0.4500 | **0.6250** | 0.5625 | 0.5875 | 0.6125 | 0.5500 | 0.5375 | 0.6250 | +0.1750 |
| streaks | 0.6375 | **0.7250** | 0.7125 | 0.6875 | 0.7250 | 0.6000 | 0.6625 | 0.7250 | +0.0875 |
| pigmentation | 0.6500 | **0.7625** | 0.6625 | 0.6250 | 0.6500 | 0.6500 | 0.6625 | 0.7625 | +0.1125 |
| regression_structures | 0.7750 | **0.8000** | 0.6875 | 0.6875 | 0.7625 | 0.6875 | 0.6875 | 0.8000 | +0.0250 |
| dots_and_globules | 0.4250 | **0.5500** | 0.5500 | 0.5500 | 0.5250 | 0.4375 | 0.5000 | 0.5500 | +0.1250 |
| blue_whitish_veil | 0.8500 | 0.8500 | 0.8000 | 0.8000 | **0.9000** | 0.8250 | 0.8750 | 0.9000 | +0.0500 |
| vascular_structures | 0.9125 | 0.9125 | 0.8875 | 0.8375 | 0.9125 | 0.8750 | 0.9125 | 0.9125 | **0.0000** |
| **mean** | **0.671429** | **0.746429** | 0.694643 | 0.682143 | 0.726786 | 0.660714 | 0.691071 | 0.753571 | — |

### 5.6 Answers to the diagnostic's questions

**Does the encoder contain useful predictive information for the annotated concepts?**
Partially, and unevenly. The shipped head beats its majority baseline on 5 of 7 concepts, by +0.175 (pigment_network), +0.125 (dots_and_globules), +0.113 (pigmentation) and +0.088 (streaks). It **ties** its majority baseline exactly on `blue_whitish_veil` and `vascular_structures`, meaning the representation carries **no** usable signal for those two. Answer: **yes for four concepts, no for two.**

**Are the results consistent across concepts or driven by a subset?**
Driven by a subset. The four concepts with real margins are exactly the four whose level distributions are balanced-ish (`pigment_network` 147/146/81, `dots_and_globules` 88/149/137). The three with no margin are the three most imbalanced (`vascular_structures` 73/4/3 in test, `blue_whitish_veil` 68/12, `regression_structures` 62/18). The margin tracks class balance, not visual complexity. **This is a class-imbalance result masquerading as a representation result.**

**Is the baseline sufficiently informative?**
Yes — and that is the problem. Mean majority baseline is 0.671429 against a mean shipped accuracy of 0.746429: the entire measured "signal" is 0.075 on average, with per-concept margins spanning 0.000 to 0.175. At n=80 with per-concept counts of 12–73, the standard error of a single accuracy estimate near 0.6 is roughly 0.05. **Most individual margins are not distinguishable from zero at this test size.**

**Does the evidence identify the encoder as the main bottleneck?**
**No.** The diagnostic establishes that (a) concept recovery from the frozen features is weak and uneven, and (b) the annotation-derived ceiling is far above every achievable system. It does not isolate *why*. Three mechanisms remain live — representation insufficiency, annotation quality, and the bottleneck architecture itself — and the diagnostic's own Block C actively implicates the third.

**What cannot be concluded?**
That the encoder is *incapable* of representing these concepts. That would require probing with better-suited encoders, which was never done. That missing annotations cause the problem — there are none. That any of the differences above is statistically significant — no interval is computed anywhere in the diagnostic.

---

## 6. E1: feature-layer ablation — full configuration grid and results

**Script:** `scripts/encoder_layer_ablation.py` · **Artifact:** `reports/encoder_layer_ablation.json` · **Stage:** POST-HOC DECLARED

### 6.1 Protocol

- **Representations:** `layer1`/`layer2`/`layer3`/`layer4`, each pooled to **4×4** (`nn.AdaptiveAvgPool2d(4).flatten(1)`), plus `layer4_gap_shipped` (the shipped 2048-d representation from cache, serving as the reference arm). Extracted under `torch.no_grad()` in batches of 32 with the frozen `IMAGENET1K_V1` weights.
- **Feature shapes:** layer1 (n, 4096), layer2 (n, 8192), layer3 (n, 16384), layer4 (n, 32768), shipped (n, 2048).
- **Projection:** `StandardScaler` → `PCA`, **fitted on train only**. Main grid at width 128; a 5-width sweep {32, 64, 128, 256, 512} on the C1 bank.
- **Tuning:** `C_concept` and `C_label` selected on validation, as the pipeline does.
- **Seeds:** 0 only. **Runs:** 1 per cell. **Concepts:** 7 (C1) or 3 (C3).
- **Same examples and labels across conditions:** yes — all cells use the identical 374/80/80 split, asserted against the manifest digest at `encoder_layer_ablation.py:243-250`.
- **Guard:** `_selftest` (`encoder_layer_ablation.py:100-113`) raises if any head was fitted on anything other than its own train column.

### 6.2 Effective PCA widths — a labelling defect

`_projection_at` computes `width = min(n_pca, n_train − 1, n_features)` = `min(n_pca, 373, ...)`. The sweep is labelled `n_pca_values: [32, 64, 128, 256, 512]`, but **the "512" condition executes at 373 components for every representation.** The artifact never states this. Not a numerical error; a traceability defect. Flagged as **PARTIALLY VERIFIED**.

### 6.3 Harness check

| Condition | Shipped | Recomputed | Status |
|---|---|---|---|
| C1 all seven | 0.7002 | 0.700229 | VERIFIED |
| C3 shipped three | 0.6972 | 0.697178 | VERIFIED |

The harness reproduces the shipped pipeline exactly, so the comparison is apples-to-apples.

### 6.4 Main grid (PCA width 128) — every cell recomputed

| Representation | Bank | AUROC | Mean concept acc | Majority | Beats maj | C_concept | C_label |
|---|---|---|---|---|---|---|---|
| layer4_gap_shipped | C1 (7) | 0.700229 | 0.746429 | 0.671429 | 5 | 0.01 | 0.1 |
| layer4_gap_shipped | C3 (3) | 0.697178 | 0.675000 | 0.575000 | 2 | 0.01 | 0.1 |
| layer1 | C1 | 0.719298 | 0.725000 | 0.671429 | 5 | 0.01 | 0.1 |
| layer1 | C3 | 0.726163 | 0.662500 | 0.575000 | 2 | 0.01 | 0.1 |
| layer2 | C1 | 0.728452 | 0.750000 | 0.671429 | **7** | 0.01 | 0.1 |
| layer2 | C3 | 0.727689 | 0.666667 | 0.575000 | 3 | 0.01 | 0.1 |
| layer3 | C1 | 0.644546 | 0.725000 | 0.671429 | **7** | 0.01 | **1.0** |
| layer3 | C3 | 0.632342 | 0.650000 | 0.575000 | 3 | 0.01 | **1.0** |
| layer4 (4×4) | C1 | 0.698703 | 0.689286 | 0.671429 | 4 | 0.01 | 0.01 |
| layer4 (4×4) | C3 | 0.671243 | 0.595833 | 0.575000 | 2 | 0.01 | 0.1 |

All AUROCs, mean accuracies, majority baselines and all 40 per-concept accuracies recompute exactly — **VERIFIED**, with the single exception in §6.6.

### 6.5 Projection sweep (C1 bank)

AUROC / mean concept accuracy at each nominal width:

| Representation | 32 | 64 | 128 | 256 | 512 (=373) |
|---|---|---|---|---|---|
| layer4_gap_shipped | 0.649886 / 0.7250 | 0.707857 / 0.7232 | 0.700229 / 0.7464 | 0.677346 / 0.7375 | 0.691838 / 0.7429 |
| layer1 | 0.713222 / 0.7232 | 0.697905 / 0.7304 | 0.719298 / 0.7250 | 0.739909 / 0.7196 | **0.769641** / 0.7304 |
| layer2 | 0.738418 / 0.7268 | 0.685714 / 0.7500 | 0.729214 / 0.7500 | 0.723909 / 0.7571 | 0.726909 / **0.758929** |
| layer3 | 0.654545 / 0.7321 | 0.627826 / 0.7196 | 0.644546 / 0.7250 | 0.672826 / 0.7304 | 0.683418 / 0.7411 |
| layer4 (4×4) | 0.643009 / 0.7250 | 0.662105 / 0.7071 | 0.698703 / 0.6893 | 0.656010 / 0.7054 | 0.717832 / 0.7107 |

All 25 cells recompute exactly — **VERIFIED**.

### 6.6 A genuine internal inconsistency in the E1 artifact

`layer2` at nominal PCA width 128 appears **twice in the same file with two different AUROCs**:

| Location | Value | Code path |
|---|---|---|
| `results.layer2.C1_all_seven.auroc` | 0.728452 | `modelsmod.fit_projection` |
| `projection_sweep.by_representation.layer2["128"].auroc` | 0.729214 | `encoder_layer_ablation._projection_at` |

Both were reproduced by executing each path independently. The mechanism is a **dtype difference**, not a data difference:

```python
# src/concept_cbm/models.py:45  — no dtype cast; stays float32
return lambda x: pca.transform(scaler.transform(x))

# scripts/encoder_layer_ablation.py:168-170  — casts to float64
return pca.transform(scaler.transform(matrix)).astype(np.float64)
```

The projected matrices are numerically identical (max absolute difference **0.0**), and the concept accuracies are identical to six decimals. The float32/float64 difference propagates through `LogisticRegression` and flips a near-tied ranking inside the label head. Only `layer2` is affected — the other four representations agree exactly across both paths.

**Magnitude 0.000762 AUROC — roughly 1/100th of the corrected resolution bar, and it changes no conclusion.** But it means the E1 artifact is not exactly internally reproducible, and a reviewer recomputing `layer2` from either code path will "fail to reproduce" the other. Status: **PARTIALLY VERIFIED.**

### 6.7 What the `reading` block omits

The artifact's `reading` block reports `best_representation_by_concept_accuracy: "layer2"` and `auroc_gain_over_shipped` **only for the width-128 slice** (layer1 +0.019069, layer2 +0.028223, layer3 −0.055683, layer4 −0.001526). It surfaces `best_concept_accuracy_over_grid: 0.758929` but **never surfaces the maximum AUROC over its own grid**, which is:

> **layer1 at effective width 373 → AUROC 0.769641, a gain of +0.069412 over the shipped representation.**

That is more than double the largest gain the `reading` block reports. It remains below the corrected resolution bar (≈0.165), so no conclusion reverses — but the artifact's summary understates its own data.

### 6.8 The pooling hypothesis is falsified

E1's stated purpose in `correction_to_the_diagnosis` is to test whether global average pooling destroys the spatial structure the checklist criteria depend on. The matched-depth comparison is unambiguous:

| Arm | Spatial grid | Feature dim | AUROC (C1) | Mean concept acc (C1) |
|---|---|---|---|---|
| shipped | 7×7 → 1×1 (GAP) | 2048 | 0.700229 | **0.746429** |
| layer4 ablation | 7×7 → 4×4 | 32768 | 0.698703 | **0.689286** |

Retaining 16 spatial positions instead of 1 changed AUROC by −0.001526 and **reduced** mean concept accuracy by 0.057143. Spatial layout is not the missing ingredient; if anything the 4×4 grid is harder to use at n=374, plausibly because 32768 input dimensions against 374 training cases makes the PCA projection far harder.

### 6.9 Assessment

**E1 does not provide convincing evidence that an alternative feature layer improves concept predictability.**

- The best mean concept accuracy over the entire 25-cell grid is 0.758929 against a shipped 0.746429 — a gain of **0.0125**, roughly a quarter of the smallest effect the test could resolve.
- `concepts_beating_majority` reaches 7/7 at `layer2` and `layer3` versus 5/7 shipped, but those cells have *lower* mean concept accuracy than shipped. The count and the mean move in opposite directions, so the count is not a clean signal.
- Single seed per cell; zero variance information; no interval anywhere.
- The whole grid is **exploratory**: 25 sweep cells plus 10 main cells were inspected, and the maximum is a descriptive upper bound subject to selection. The script says so honestly at `encoder_layer_ablation.py:308-310`.

**AUROC and concept accuracy decouple across the sweep.** `layer1`@373 has the best AUROC (0.769641) but middling concept accuracy (0.7304); `layer2`@373 has the best concept accuracy (0.758929) but AUROC 0.726909. The downstream AUROC is being moved by something other than concept quality — most plausibly by the label head exploiting residual feature signal that does not pass through the concepts at all. This is the same pattern Block C of the diagnostic displays, and it is the strongest single argument that **AUROC gains in this study are not evidence of better concept prediction.**

---

## 7. E2: concept-supervised adaptation — protocol, training history, and results

**Script:** `scripts/encoder_concept_adaptation.py` · **Artifact:** `reports/encoder_concept_adaptation.json` · **Stage:** POST-HOC DECLARED

### 7.1 Design

| Parameter | Value | Source |
|---|---|---|
| Backbone | ResNet-50 `IMAGENET1K_V1` | `ConceptAdapted.__init__`, line 132 |
| Frozen | stem + conv1 + bn1 + relu + maxpool + layer1 + layer2 + layer3 | `:285-286` (`requires_grad_(False)`) |
| Trainable | `layer4` + fresh `nn.Linear(2048, 7×3)` head | `:287-288`, `:138` |
| Forward | `head(layer4(stem(x)).mean(dim=(2,3)))` — **global average pooling retained** | `:141` |
| Loss | Mean per-concept 3-level cross-entropy, `reduction="none"` then `.mean()` | `:144-153` |
| Masking | **None** — and none needed; annotations are fully dense (§4.4) | verified |
| Optimiser | Adam, two param groups: `lr_backbone=1e-4`, `lr_head=1e-3` | `:290-293` |
| Epoch cap | 8 | `:79` |
| Early stopping | Validation **mean concept log-loss**, patience 3 | `:317-318`, `:340-342` |
| Batch | 16 | `:78` |
| Seeds | 0, 1, 2 | `:83` |
| Selection | Best checkpoint by validation log-loss, then `load_state_dict(best["state"])` | `:344` |
| Downstream | `tune_c` on validation, logistic label head, scored once on test | `:177-179` |
| Bank | Frozen at C3 (primary) and C1 (reported alongside) | `:65-68` |

### 7.2 What `best_epoch: 0` actually means — checked in the code, not assumed

`for epoch in range(EPOCHS)` at `:302` runs a **full pass over the training data**, then evaluates validation at `:316-318`, then records the trajectory entry at `:322-328`. Epoch 0 is therefore **the first completed training epoch**, not an evaluation of the initial ImageNet checkpoint. The initial checkpoint is never evaluated.

This matters because two of three seeds report `best_epoch: 0`: the representation was best **after exactly one pass over 374 images** and degraded from there. `method_decision.md`'s "insufficient budget" escape (a curve still improving at the cap) does **not** apply — `any_seed_still_improving_at_cap: false` in all three seeds. The budget was sufficient; the representation overfit immediately.

### 7.3 Per-seed training history

| Seed | Epochs run | Best epoch | Train CE (first→last) | Valid CE (first→last) | Min valid CE |
|---|---|---|---|---|---|
| 0 | 4 | **0** | 0.815109 → 0.218100 | 0.711047 → 0.773453 | 0.711047 @ ep 0 |
| 1 | 5 | **1** | 0.853180 → 0.147991 | 0.788752 → 0.799744 | 0.706548 @ ep 1 |
| 2 | 4 | **0** | 0.794060 → 0.206700 | 0.666700 → 0.744400 | 0.666700 @ ep 0 |

Classic immediate overfitting: training cross-entropy falls 3–6× while validation cross-entropy *rises* from the first epoch. Every seed early-stops at 4–5 of the 8 permitted epochs.

### 7.4 Results

| Seed | C3 AUROC | C3 concept acc | C1 AUROC | C1 concept acc | Paired AUROC diff [95% CI] | Excl. 0 | Paired concept-acc diff [95% CI] |
|---|---|---|---|---|---|---|---|
| 0 | 0.778795 | 0.679167 | 0.772693 | 0.719643 | +0.081617 [−0.036694, +0.207448] | No | −0.026786 [−0.066116, +0.014286] |
| 1 | 0.738368 | 0.662500 | 0.729977 | 0.733929 | +0.041190 [−0.069091, +0.165789] | No | −0.012500 [−0.051786, +0.028571] |
| 2 | 0.738368 | 0.637500 | 0.736079 | 0.721429 | +0.041190 [−0.058602, +0.147775] | No | −0.025000 [−0.064286, +0.014286] |
| **mean** | **0.751844** | **0.659722** | **0.746250** | **0.725000** | +0.054666 | — | −0.015278 |

SD of C3 AUROC across seeds: **0.023341**.

### 7.5 Independent reproduction of E2 — VERIFIED BIT-EXACTLY

E2 stored no per-case predictions and no checkpoints, so its numbers were initially unverifiable. E2 was therefore **re-executed from the unmodified script source**, with a single in-memory patch to the `OUTPUT` constant so the run wrote `reports/encoder_concept_adaptation_repro.json`. Nothing under `scripts/` was touched; the original artifact's SHA-256 was re-verified as unchanged (`410315ce…`).

| Property | Result |
|---|---|
| Fields compared | 241 |
| Fields identical | **238** |
| Material differences | **0** |
| Non-deterministic fields | 3 (per-seed `seconds` wall-clock: 135.2/159.2/140.4 → 135.0/160.4/136.0) |
| Wall-clock | 437.7 s |

All three seeds, all per-epoch trajectories, all bottleneck AUROCs, all concept accuracies and **all six paired bootstrap confidence intervals** reproduce to ≤5 × 10⁻⁹. E2 is fully reproducible and deterministic given the seeds. **VERIFIED.**

### 7.6 Interpreting the confidence intervals

The paired bootstrap resamples the **80 test cases** with replacement, holding both arms' predictions fixed (`_paired_ci` `:199-209`, `_paired_auc_ci` `:212-234`). It is a valid test-set sampling interval; it does **not** capture seed variance, which is why seed 0 (best seed, +0.0816) and seed 2 (worst, +0.0412) are reported separately.

Every interval contains zero. But **this is a non-significant result, not evidence of equivalence and not evidence that improvement is impossible.** Three reasons the distinction matters:

- The intervals are wide — half-widths of 0.1032, 0.1174 and 0.1221 against point estimates of 0.041–0.082. The study could not have detected a true effect of the size it was looking for.
- All three seeds point the same direction on AUROC (+0.041 to +0.082, mean +0.0547). Consistency across seeds is weak evidence, not none, but it is not an interval.
- E2's own intervals let us **measure** the true resolution. Converting each half-width to an implied SE and applying `(z₀.₉₇₅ + z₀.₈₀) × SE`:

| Seed | CI half-width | Implied SE | Implied MDE (α=0.05, power=0.80) |
|---|---|---|---|
| 0 | 0.1221 | 0.0623 | **0.1745** |
| 1 | 0.1174 | 0.0599 | **0.1679** |
| 2 | 0.1032 | 0.0526 | **0.1475** |
| **mean** | — | — | **0.1633** |

The study applied a bar of **0.0798**. E2's own data says the bar should have been **≈0.163** — a factor of **2.05×**. This independently corroborates the `feasibility_gate.json` route in §10.4.

### 7.7 Assessment: which category does E2 fall in?

**A possible but inconclusive improvement in downstream AUROC, alongside a clear absence of any concept-prediction improvement.** Not a reliable improvement, and not a methodological failure either.

Supporting the inconclusive reading:
- No seed's AUROC interval excludes zero; none exceeds the (corrected) resolution bar.
- Concept accuracy, the quantity the bottleneck is supposed to serve, **falls**: −0.015278 mean on C3, **−0.021429** on C1 (0.725000 vs 0.746429).
- `any_seed_still_improving_at_cap: false` — the "insufficient budget" escape does not apply, so this is not an underpowered-training artefact of the kind the design anticipated.

Supporting "not a methodological failure":
- The protocol is implemented as declared; `best_epoch` semantics, early stopping, seed control and test isolation all check out.
- E2 reproduces bit-exactly (§7.5).
- The design honestly recorded the full per-epoch trajectory precisely so that "signal absent" could be distinguished from "374 images insufficient". The trajectory delivers that: **the signal was not learnable into `layer4` with 374 images in 1–2 epochs.**

The uncomfortable reading, which the numbers support: E2 raised AUROC **without** improving concept prediction, which is the same decoupling E1's sweep and the diagnostic's Block C all display. Whatever moved AUROC, it did not move through the concepts.

---

## 8. Cross-experiment comparison

All values are test-split AUROC on the same 80 cases. "Provenance" distinguishes recomputed from copied.

| System | AUROC | Provenance | Uncertainty | Deployed? |
|---|---|---|---|---|
| Oracle, all seven true concepts | **0.940885** | VERIFIED (recomputed) | none computed | **No — upper bound** |
| Oracle, C3 bank, true concepts | 0.913806 | VERIFIED | none computed | **No — upper bound** |
| Features only, fixed C=0.1 | 0.784897 | VERIFIED | none computed | Diagnostic arm |
| E2 seed 0 (best of 3), C3 | 0.778795 | VERIFIED (reproduced) | CI [−0.037, +0.207] | No — seed selected post hoc |
| **E1 best exploratory: layer1 @ 373, C1** | **0.769641** | VERIFIED | none computed | No — grid maximum |
| E2 mean, C3 | 0.751844 | VERIFIED | SD 0.023341 (seed only) | Candidate system |
| E2 mean, C1 | 0.746250 | VERIFIED | not reported | Candidate system |
| Features only, validation-tuned | 0.745233 | VERIFIED | none computed | Diagnostic arm (= reproduced C0) |
| E1 layer2 @ 128, C1 (float64 path) | 0.729214 | VERIFIED | none computed | No |
| E1 layer2 @ 128, C1 (float32 path) | 0.728452 | VERIFIED | none computed | No |
| **Shipped C1 bottleneck (all seven)** | **0.700229** | VERIFIED | none computed | Yes |
| **Shipped C3 bottleneck (shipped three)** | **0.697178** | VERIFIED | none computed | Yes |

**The two most important orderings in this table:**

1. **The oracle is far above everything real.** 0.940885 versus a best non-oracle system of 0.784897. The gap of ~0.156 is exactly the diagnostic's `concepts_true_but_unpredicted_would_add`. This gap is real and large — but it is a statement about the *achievable ceiling*, not about any mechanism.

2. **The shipped bottleneck is the second-worst deployable system.** Features alone (0.745233) beat the shipped bottleneck (0.700229) by 0.045 under identical validation-tuned conditions. The bottleneck as built **subtracts** from performance. This is not a marginal concern; it is the largest actionable effect in the entire evidence base, and it is invisible in `method_decision.md`.

Oracle-selected bank vs shipped bank: 0.940885 (all seven) vs 0.913806 (C3), a difference of **+0.027079** — the `composition_cost`. The shipped bank's composition penalty is real but small relative to the 0.22 prediction penalty.

---

## 9. Split integrity and confounding audit

### 9.1 What the "80 of 80 shared prefix" concern actually refers to

**Two different things are called "prefix" in this repository. Conflating them produces the confusion.**

- The **12-hex token** in `train_b26986b30912_...npz` is a **SHA-256 of split membership** (`features.py:70-73`). It was recomputed for all three splits and matches exactly. It carries **no** patient, lesion or image information and is **not a leakage vector**. VERIFIED.
- The "80 of 80" claim concerns the **3-character image directory code** (e.g. `NEL/`, `NML/`) — an acquisition-batch filename convention. `scripts/make_dataset_audit.py:104-111` computes it as `meta["derm"].str.split("/").str[0]`.

### 9.2 Identifier counts

| Split | n | distinct directory prefixes |
|---|---|---|
| train | 374 | 33 |
| valid | 80 | 30 |
| test | 80 | 28 |
| union | 534 | 34 |

All 28 test prefixes occur in train — the 80/80 claim is **true**. What is **not** shared:

| Overlap check | Result |
|---|---|
| `case_num` across splits | **0** |
| Exact `derm` path across splits | **0** |
| Lower-cased image basename, train ∩ test | **0 of 80** |
| Duplicate `derm` MD5 across all 1011 cases | **0** |
| Duplicate `clinic` MD5 | **0** |
| `clinic == derm` path | 9 (excluded as PD-06) |

**No case, no image and no file is shared across splits. The only shared quantity is a batch-directory code.** VERIFIED.

### 9.3 Patient-level independence — BLOCKED, and must not be claimed

`meta.csv` carries **no patient identifier**. The `case_id` field is populated for 27 of 1011 rows, all 27 unique, mapping 1:1 to `case_num` and grouping nothing (`tests/test_provenance_and_integrity.py:400-410` asserts this with an explicit tripwire). `reports/dataset_audit.md` §9.2 and `reports/comparability_audit.md` §6 both record patient-level independence as **unavailable, not established**.

**Consequence for the encoder evidence: every result in this dossier supports image-level generalization only.** No patient-level claim is made or is available. This is a property of the dataset, not a defect of the encoder experiments.

### 9.4 The prefix confound and what it does to encoder conclusions

A prefix-only majority-vote classifier reaches **0.8210 accuracy** on the 534-case pool; 10 of 34 prefixes are single-class. Because no split respects the prefix grouping, any prefix-correlated acquisition effect is shared between train and test.

This confound is **constant across all three encoder experiments** — they share the identical split — so it does not confound the *between-condition* comparisons in E1 and E2. It does, however, inflate the absolute level of every AUROC in this dossier, and it means a domain-shifted encoder (E3) would be evaluated under the same confound. `method_decision.md:201` correctly records that E1–E3 do not address PD-07 or PD-08.

### 9.5 Near-duplicate checking — NOT PERFORMED anywhere

Only exact byte-level MD5 hashing has been done. A repo-wide search for `phash`, `imagehash`, `dhash`, `ahash` or `near-dup` returns **zero image-hashing hits** (all hits concern concept-bank redundancy, a different subject). Resized, re-encoded or cropped near-duplicates would not be caught by any existing check. **NOT VERIFIED.**

### 9.6 Known defect carried forward

`scripts/run_grouped_sensitivity.py:224` pairs out-of-fold predictions accumulated in fold order against pooled labels in pool-row order — a **misaligned paired contrast with a sign error**. The per-fold AUROCs and the `prefixes_leaking_into_train: 0` guarantee remain valid; only the headline paired interval is wrong. Recorded in `encoder_diagnostic.json` `known_defects` and in `scientific_failure_analysis.md` D-7. Not fixed by this audit. **BLOCKED** (fixing it would modify a historical artifact).

---

## 10. Independent numerical verification

Full machine-readable record: **`reports/encoder_metric_verification.json`**.

### 10.1 Summary

| Metric | Result |
|---|---|
| Total checks | **212** |
| Within tolerance (5 × 10⁻⁷) | **207** |
| Outside tolerance, cause fully identified | **4** |
| Not applicable (absence claims) | **1** |
| E2 fields compared / identical | 241 / **238** |
| E2 material differences | **0** |

**No unexplained numerical discrepancy was found in any of the three artifacts.**

### 10.2 The four residuals — one identified cause

All four are in `B_gap_decomposition` and all propagate from a single issue: `block_b_gap` reads a **hardcoded constant** `REFERENCE["C3_auroc"] = 0.6972` rather than recomputing it.

| Quantity | Reported | Recomputed with exact 0.697178 | Difference |
|---|---|---|---|
| `prediction_cost` | −0.216606 | −0.216628 | −2.2 × 10⁻⁵ |
| `total_gap` | 0.243685 | 0.243707 | +2.2 × 10⁻⁵ |
| `prediction_share_of_gap_magnitude` | 0.888879 | 0.888887 | +8 × 10⁻⁶ |
| `composition_share_of_gap_magnitude` | 0.111121 | 0.111113 | −8 × 10⁻⁶ |

The C3 frozen checkpoint independently yields 0.697178, confirming the constant is that value rounded to 4 dp. No unexplained residual.

### 10.3 The E1 dtype inconsistency — cause identified, magnitude immaterial

`layer2` @ PCA 128 = 0.728452 (float32 path) vs 0.729214 (float64 path), difference 0.000762. Projected matrices are numerically identical (max abs diff **0.0**); the difference arises downstream in `LogisticRegression`. Only `layer2` is affected. Changes no conclusion.

### 10.4 The decision threshold — traced to origin, formula, and assumptions

```python
# scripts/encoder_diagnostic.py:102-107
# The paired-bootstrap standard error the protocol measured for a C-Rule vs C0 AUROC difference
# on the largest available split (preregistration.md Sec. 5).
REFERENCE_PAIRED_SE = 0.0285
ALPHA, POWER = 0.05, 0.80

# scripts/encoder_diagnostic.py:249
resolvable = (1.959964 + 0.841621) * REFERENCE_PAIRED_SE      # = 0.0798452
```

The artifact self-documents the provenance: `"resolvable_margin_source": "2.8 x the paired-bootstrap SE of 0.0285 the protocol measured for the C-Rule vs C0 difference (preregistration.md Sec. 5)"`.

**This is a normal-approximation MDE formula applied to the wrong standard error.** Four defects, in severity order:

1. **Wrong contrast and wrong split.** 0.0285 is the paired-bootstrap SE of a **C-Rule vs C0 AUROC** difference measured on the **official test split (n≈393)**. It is applied to concept-accuracy differences and to C3-bottleneck AUROC differences evaluated on the **primary test split (n=80)**. Concept accuracy and AUROC have entirely different sampling variance. Scaling by √(393/80) gives ≈0.0632.
2. **The protocol's own run-time measurement contradicts it.** `preregistration.md:123-124` mandates that the gate tolerance be *"measured at run time … on the primary test split"*. `reports/feasibility_gate.json` records exactly that measurement: **SE = 0.0604** for the same contrast. The correct margin is therefore `(1.959964 + 0.841621) × 0.0604` = **0.1692** — **2.12× the value used.**
3. **E2's own intervals imply ≈0.1633** (§7.6) — a third, fully independent route to the same conclusion.
4. **The declared α and power are dead code.** `ALPHA, POWER = 0.05, 0.80` at `:107` is never referenced again; the z-values are hard-coded magic constants. The script's stated assumptions are not wired into its own computation.

**Corrected margin: 0.1692 (protocol route) / 0.1633 (E2 route) / 0.0798 (used).**

This is a **heuristic derived as "2.8 × a measured SE"**, exactly as the artifact's own `resolvable_margin_source` string states. **It is not a formal power analysis and must not be described as one.** `preregistration_v2.md:371-372` requires "an a-priori power calculation"; none was performed, and the same document records that the 0.0285 figure is itself post-hoc (PD-11).

**Directional consequences, both material:**
- The bank-selection ceiling (+0.033562) is even more decisively below the corrected bar (≈0.169) than below 0.0798. `method_decision.md` §1's retirement of concept-bank selection is **strengthened** by this correction.
- E2's +0.0547 was never capable of clearing the bar as stated, let alone the corrected one. E2's verdict of "no detected change" is **unchanged** but was reached with a bar 2× too low to justify the claim.

### 10.5 What cannot be recomputed

| Item | Status | Missing artifact |
|---|---|---|
| E1 per-cell confidence intervals | NOT APPLICABLE | none were ever computed |
| Diagnostic per-concept intervals | NOT APPLICABLE | none were ever computed |
| E2 intervals (without rerun) | **RESOLVED** — reproduced exactly | — |
| Near-duplicate image check | BLOCKED | perceptual-hash pass over 1011 images |
| Patient-level generalisation | BLOCKED | patient identifier does not exist |

---

## 11. Scientific claims: evidence and limitations

### 11.1 Directly verified findings

| # | Claim | Evidence | Status |
|---|---|---|---|
| V1 | Features-only (0.745233) beats the predicted-concept bottleneck (0.700229) on the identical split and projection; predicted concepts add +0.000763 on top of features | Diagnostic §C, recomputed | VERIFIED |
| V2 | The shipped encoder carries usable signal for 4 of 7 concepts and **none** for 2 (`blue_whitish_veil`, `vascular_structures` tie their majority baseline exactly) | Diagnostic §D, 6 model families, recomputed | VERIFIED |
| V3 | Concept-annotation margins track class balance, not visual complexity | Margin ordering vs level-distribution ordering, §4.4 / §5.5 | VERIFIED |
| V4 | E1's spatial-pooling hypothesis is falsified: 4×4 pooling does not beat 7×7 GAP at matched depth (0.698703 vs 0.700229 AUROC; 0.689286 vs 0.746429 concept accuracy) | E1 main grid, recomputed | VERIFIED |
| V5 | E2 reproduces bit-exactly; 238/238 substantive fields | Independent re-execution of the unmodified script | VERIFIED |
| V6 | E2 raises C3 AUROC by +0.054666 (SD 0.023341) while mean concept accuracy falls by 0.015278 (C3) and 0.021429 (C1) | E2, reproduced | VERIFIED |
| V7 | All E2 curves early-stop at epoch 3–4 of 8; `any_seed_still_improving_at_cap: false`; training CE falls 3–6× while validation CE rises | E2 trajectories, reproduced | VERIFIED |
| V8 | The 0.0798 decision threshold is derived from the wrong SE; corrected ≈0.169 by two independent routes | `encoder_diagnostic.py:102-107,249`; `feasibility_gate.json`; E2 CI half-widths | VERIFIED |
| V9 | All three experiments are absent from both preregistrations and from every register, manifest and test | Exhaustive search + `git log --all` | VERIFIED |
| V10 | Concept annotations are fully dense; no missing labels exist and none are fabricated | Level histograms, no negative/NaN anywhere | VERIFIED |
| V11 | Split 12-hex tokens are SHA-256 split digests, not identifiers; 0 case/path/MD5/basename overlap across splits | `features.py:70-73` recomputed for all 3 splits | VERIFIED |

### 11.2 Findings supported only by existing reports (not independently reproduced)

| Claim | Source | Why not reproduced |
|---|---|---|
| `prefix-only` majority accuracy 0.8210 | `dataset_audit.md:267` | Requires a convention this audit did not re-derive; not load-bearing for encoder conclusions |
| S-f grouped sensitivity per-fold AUROCs | `prospective_v2/sensitivity_grouped.json` | Its paired contrast has a known sign error (D-7); reproducing it would require re-running |
| RQ1′–RQ5′ endpoint definitions | `method_decision.md` §4.3 | E1/E2 never evaluated them; no artifacts exist |

### 11.3 Plausible interpretations (consistent with evidence, not established by it)

| Interpretation | Basis | Confidence |
|---|---|---|
| The bottleneck's information loss is architectural, not representational | V1: features beat predicted concepts; E1 sweep shows AUROC and concept accuracy decoupling | MODERATE |
| Concept margins are driven by class imbalance rather than visual informativeness | V3 | MODERATE |
| E2's AUROC gain reflects residual non-concept feature signal | V1, V6, §6.9 decoupling | LOW–MODERATE |
| Two degenerate concepts inflate every seven-concept mean | `vascular_structures` has 3/80 level-2 cases | MODERATE |

### 11.4 Unresolved questions

1. Does a domain-pretrained encoder (E3) recover the four imbalanced concepts? **Not tested.** E2 explicitly deferred E3 and `method_decision.md` §8.4 declines it.
2. Why does `layer1` @ width 373 give the best AUROC (0.769641) with only middling concept accuracy? The mechanism is unidentified.
3. Do the encoder conclusions survive a prefix-grouped split? The S-f grouped analysis was never re-run on the E1/E2 representations.
4. Is the AUROC gain in E2 stable across *more* seeds, or is seed 0 an outlier? Three seeds give SD 0.023341; no interval over seeds exists.

### 11.5 Invalid or unsupported claims found in the record

| Claim as written | Problem |
|---|---|
| The `reading` block's implied picture of E1 ("no representation beats shipped") | Understates its own grid by omitting the +0.069412 AUROC maximum at layer1 @ 373 |
| Block B's `bottleneck_shipped_pruned_bank` presented alongside block C's `predicted_concepts_only` | Two different banks (C3 vs C1) presented as if the same quantity |
| "resolvable margin" used as though it were a registered inferential threshold | It is a heuristic; no power analysis was performed |
| `method_decision.md:220` "No existing file was modified" | True for the 20:06 state; E1's script was modified 2 min after E1's results were written |
| Any implication that the encoder is *incapable* of representing these concepts | Not tested; E3 was never run |

---

## 12. Competing explanations and uncertainty

**Confidence categories used:** **HIGH** — multiple independent lines agree and no evidence contradicts. **MODERATE** — evidence supports it, alternatives remain live. **LOW** — some supporting evidence, serious alternatives. **UNRESOLVED** — evidence insufficient to separate.

### A. The encoder representation is insufficient for the annotated concepts
- **Supporting:** V2 (two concepts at exactly their majority baseline); V4 (no depth helps); V7 (adaptation overfits in 1–2 epochs).
- **Contradicting:** V1 (features alone beat the bottleneck, so the bottleneck architecture is implicated independently); the four balanced concepts *do* show real margins (+0.088 to +0.175); no domain-pretrained encoder was ever tried.
- **Missing:** E3; any per-concept CI; any encoder other than ImageNet ResNet-50.
- **Confidence: MODERATE** — as a *partial* explanation for the four imbalanced concepts. **Not** supported as a total explanation: it does not account for V1.

### B. Concept annotations are noisy, sparse, inconsistent, or poorly aligned
- **Supporting:** V3 (margins track balance, not complexity); `annotation_eligibility.md` and the Sec. 5.4 filter record non-trivial exclusions.
- **Contradicting:** V10 — annotations are **fully dense**, with no missing values and no fabricated negatives. "Sparse" is refuted at the label level; it may still hold at the *signal* level.
- **Missing:** any annotation-agreement study; no expert validation exists.
- **Confidence: LOW–MODERATE.** Density refutes the strongest form; signal-level misalignment remains untested and is the least-investigated explanation in the entire dossier.

### C. The downstream architecture or training protocol limits performance
- **Supporting:** **V1 is decisive** — features-only 0.745233 vs bottleneck 0.700229, and predicted concepts add +0.000763 on top of features; §6.9's AUROC/concept-accuracy decoupling; E1's `concepts_beating_majority` reaching 7/7 at cells with *lower* mean accuracy.
- **Contradicting:** the oracle at 0.940885 shows that *some* architecture can use these concepts well; the failure is not that concept information is unusable.
- **Missing:** a bottleneck variant trained to actually exploit the concepts (e.g. trained end-to-end with the label loss, which the preregistration's `C1_nn`/`C3_nn` conditions nominally do but whose checkpoints were superseded into `checkpoints_superseded/`).
- **Confidence: HIGH** — the single best-supported explanation, and the one the study's own diagnostic produced and then did not follow.

### D. The concept bank is not the dominant source of the performance gap
- **Supporting:** composition cost −0.027079 vs prediction cost −0.216606; the bank-selection ceiling is +0.033562, far below even the (too-low) 0.0798 bar.
- **Contradicting:** none found.
- **Missing:** nothing material.
- **Confidence: HIGH.** This is the best-established conclusion in the dossier, and it is independent of the threshold defect — a *larger* correct margin strengthens it.

### E. The evaluation split, identifiers, duplicates or dataset properties limit the conclusions
- **Supporting:** 80/80 test cases share a directory prefix with train; prefix-only accuracy 0.8210; no patient identifier exists; no near-duplicate check has ever been performed.
- **Contradicting:** zero case, path, basename and MD5 overlap across splits; the confound is *constant* across all three encoder experiments, so between-condition comparisons are unaffected.
- **Missing:** perceptual-hash pass; a grouped-split re-run of E1/E2.
- **Confidence: MODERATE** for absolute levels; **LOW** for the between-condition conclusions.

### F. Sample size and seed count are insufficient to resolve meaningful differences
- **Supporting:** E2's own CIs imply MDE ≈0.163 against effect sizes of 0.041–0.082; E1 uses **one seed and zero intervals**; the study's own bar was 2× too low.
- **Contradicting:** none. This explanation is directly measured, not inferred.
- **Confidence: HIGH** — and it is the reason several "no detected change" verdicts in this dossier must not be read as evidence of absence.

---

## 13. Recommended next actions

Ranked by scientific value × ability to discriminate between A–F, against cost and contamination risk.

### ⭐ Action 1 — Quantify the bottleneck's information loss directly (**confirmatory, cheap, no test contamination**)

**What:** Build one diagnostic arm: a label head on `[predicted concepts ‖ features]` is already 0.78566, but the decisive comparison is a *residual* analysis — regress test-set label residuals of the features-only head on the concept block and test whether the residual variance is explained by concepts. Equivalently: swap the concept heads for **oracle** concepts inside the otherwise-unchanged bottleneck and confirm the bottleneck recovers 0.913806.

**Why this is first:** it is the **only** action that discriminates C from A, B and D, and C is the HIGH-confidence explanation that the study has not followed. It uses existing checkpoints and existing splits; nothing new is trained on test. Cost: minutes.

### Action 2 — Re-derive the decision threshold and register an amendment (**corrective, zero compute**)

**What:** (a) Replace 0.0798 with 0.1692, citing `feasibility_gate.json`'s run-time SE of 0.0604 as `preregistration.md:123-124` mandates, and record E2's independent 0.1633 corroboration; (b) add a `preregistration_v2.md` §10.2 amendment **A17**, dated and classified POST-HOC, registering the diagnostic, E1 and E2 as exploratory per §7.3; (c) add deviation-register entries for the threshold defect, the un-digested artifacts and the post-result script edit; (d) commit all eight encoder files with SHA-256 digests.

**Why:** the current 0.0798 is used to retire the study's central research question, and it is wrong by 2×. Note the correction *strengthens* the bank-selection retirement while simultaneously invalidating the same margin as E2's falsification bar. Cost: zero compute, zero test contact.

### Action 3 — Fix the two artifact defects (**cheap, restores traceability**)

**What:** (a) In E1's `reading` block, surface `best_auroc_over_grid = 0.769641 (layer1 @ 373, gain +0.069412)` alongside the concept-accuracy maximum, and document that "512" executes at 373; (b) align `modelsmod.fit_projection` with `_projection_at` on dtype, or document the float32/float64 split that makes `layer2` @ 128 unreproducible across the two paths; (c) rename block C's `predicted_concepts_only` to identify the C1 bank; (d) state `ddof=1` in the diagnostic's `sd` fields.

**Why:** these are the only defects that would cause an independent reviewer to fail to reproduce a published number. None changes a conclusion.

### Action 4 — Re-run E1 and E2 under a prefix-grouped split (**confirmatory, moderate cost, addresses E**)

**What:** Repeat the E1 main grid and E2's three seeds using the existing `run_grouped_sensitivity.py` prefix-grouping machinery, after first fixing the D-7 sign error at `run_grouped_sensitivity.py:224`.

**Why:** tests whether any encoder conclusion depends on the shared-batch confound. Lower priority because the confound is *constant* across conditions and therefore cannot explain a between-condition difference. Must not use the test split for selection.

### Action 5 — E3, a domain-pretrained encoder (**exploratory, high cost, addresses A**)

**What:** A dermoscopy-pretrained backbone, evaluated under the corrected margin, with ≥5 seeds and per-concept CIs.

**Why:** it is the only action that can raise confidence in A from MODERATE to HIGH or refute it. But it must wait until Actions 1–3 are done, because A is currently a *partial* explanation and C is unexplained — running E3 first risks attributing an architectural problem to the encoder. Explicitly declined by `method_decision.md` §8.4; adopting it requires a new preregistered amendment.

### Deferred — near-duplicate audit
A perceptual-hash pass over all 1011 images (~10 min, no model training) would close the last unexamined leakage channel in §9.5. Cheap and should precede any external submission.

---

## 14. Missing evidence and blockers

| Gap | Blocks | Artifact that would close it |
|---|---|---|
| Patient identifiers | Any patient-level generalization claim | Not obtainable — does not exist in Derm7pt. **Permanent limitation.** |
| Near-duplicate analysis | Confidence that no image is effectively duplicated | Perceptual hashes over 1011 images |
| Any CI in the diagnostic or E1 | Statistical reading of §5 and §6 | Per-case predictions, which were never saved for either |
| Per-seed E2 checkpoints | Auditing E2 without re-running it | Saved per-seed states (E2 reproduced instead, so this is now closed) |
| Pre-registration of E1/E2 | Confirmatory (rather than exploratory) status | A dated amendment A17 — cannot be made prospective |
| Annotation-quality study | Raising B above LOW–MODERATE | Expert re-annotation of a sample; none exists |
| A real power analysis | Any defensible margin | Requires a stated effect size of interest; none has ever been declared |

**BLOCKED items:** patient-level independence (permanent), S-f paired contrast (fix would modify a historical artifact), near-duplicate check (never performed).

---

## 15. Reproduction commands and environment

### 15.1 Environment

| Component | Value |
|---|---|
| OS | Linux, ext4 |
| Python | 3.12.13 |
| Interpreter | `.venv/bin/python` (venv present in repo root) |
| numpy | 2.5.3 · pandas 3.0.6 · scipy 1.18.1 |
| scikit-learn | 1.9.1 |
| torch / torchvision | 2.14.1+cpu / 0.29.1+cpu |
| Backbone weights | `~/.cache/torch/hub/checkpoints/resnet50-0676ba61.pth` (102,530,333 B, cached — E2 reproduces offline) |

### 15.2 Commands actually executed by this audit

| Command | Exit status | Result |
|---|---|---|
| `git rev-parse HEAD`, `git status --porcelain`, `git log --oneline --all -- <8 encoder paths>` | 0 | HEAD `21d444e`; 45 entries; zero encoder commits on any branch |
| `sha256sum` over 22 repository artifacts | 0 | Hashes recorded in §16 and `encoder_evidence_inventory.json` |
| `stat -c "%w %y"` over 9 encoder files | 0 | Birth/modify times in §2.2 |
| `python -c` level/split-digest inspection | 0 | Digests match; no negative labels |
| `encoder_diagnostic` §A/§B/§C/§D independent recomputation | 0 | All match; 4 residuals identified |
| E1 full grid recomputation (5 reps × 5 widths × 2 banks) | 0 | All cells match; dtype inconsistency isolated |
| E2 re-execution from unmodified source → `encoder_concept_adaptation_repro.json` | 0 | 238/238 identical; 437.7 s |
| `pytest tests/ -q --collect-only` | 0 | 574 tests collect cleanly |
| `sha256sum -c` on the original E2 artifact after reproduction | 0 | `OK` — unmodified |

No command was listed as executed unless it was. Full log paths: `/tmp/opencode/verify_core.log`, `/tmp/opencode/verify_diag.log`, `/tmp/opencode/repro_e2.log`.

### 15.3 Reproduction from a clean checkout

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
.venv/bin/python scripts/encoder_diagnostic.py        # writes reports/encoder_diagnostic.json
.venv/bin/python scripts/encoder_layer_ablation.py    # writes reports/encoder_layer_ablation.json
.venv/bin/python scripts/encoder_concept_adaptation.py  # writes reports/encoder_concept_adaptation.json
```

**These overwrite the historical artifacts.** To reproduce without overwriting, redirect `OUTPUT` in memory rather than editing the scripts. Machine-readable commands: `reports/encoder_evidence_reproduction_commands.md`.

---

## 16. Appendix

### 16.1 Artifact SHA-256

| Path | SHA-256 |
|---|---|
| `reports/encoder_diagnostic.json` | `1a6189356ca0de6b3ec2d473609ebfd07a38e3db01a38e64286d42d2f32b8860` |
| `reports/encoder_layer_ablation.json` | `6a0f9c539b7026886eb547cd39dbd6327578cd9da754b3a32563eb594b8128b7` |
| `reports/encoder_concept_adaptation.json` | `410315cec37cf6108c872690a451ec813b50656ec52348e1a698064b9f481345` |
| `reports/method_decision.md` | `d4ffae751763b3607c56821de215fd0d4fb686ea3b4450342db7d75f4183c05e` |
| `reports/scientific_failure_analysis.md` | `4036f825ba1d4c732e4afafc99f9d17704a0aab7f6e96b2cc3ea379578565b39` |
| `scripts/encoder_diagnostic.py` | `2deb479650fb1d0f25c9894e75627d78cd69e50d7aea98135483fe37002fcf86` |
| `scripts/encoder_layer_ablation.py` | `0e4208c09fe6cb0f8185bf63bf9defc2775ac9146e05f06567c3f353204a2c88` |
| `scripts/encoder_concept_adaptation.py` | `46a131a176267e2ee8dd1c694ed5a27fa863297df7596ba71e7acfda2e2d3de2` |
| `src/concept_cbm/features.py` | `379013d706b7f83800fc55ed67ebdd10a81a985d0ce9c0c52d63a79fe3f73bc3` |
| `src/concept_cbm/models.py` | `1856ceb019247ef1eb6535162eb87fc7e1f092a5aa78e11947aab0e31e3760d4` |
| `src/concept_cbm/metrics.py` | `d5a19553cc458d10a9e36e53aa613454462205b1f9cc2bdfd109256566754711` |
| `data/features/train_b26986b30912_resnet50_lvl3_af9820c4.npz` | `98a38530901cf68f3475bcf4ec7f4e30c52b84434d9d057846a58595978ff57e` |
| `data/features/valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz` | `7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916` |
| `data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz` | `423656d8213c6d447bf2c1d8e97021503adbb6c05deb6a929885a3bb8c7b4147` |
| `data/features/layer_ablation/layer1_p4.npz` | `63eaea808b818249b4bfefb3ef0a0e7cd4f8d353c079bdf488ceb4a7221b43c8` |
| `data/features/layer_ablation/layer2_p4.npz` | `422f471977091bbfb7f5b397c7054d152b7c06eceed375e790b45f2af4df6cee` |
| `data/features/layer_ablation/layer3_p4.npz` | `319b135c5c5f416386c1c5480a17c7e766c0e0f1e17c6efa1a3b62e845550dee` |
| `data/features/layer_ablation/layer4_p4.npz` | `0be319b0a7ccb0dcc8e897b8ec6b32c594520bf19b03ffd99b2abb96d15f4fe6` |

The three cache hashes match those recorded inside `encoder_diagnostic.json` `inputs` — confirming the diagnostic ran against the feature caches currently on disk.

### 16.2 Key code locations

| Fact | Location |
|---|---|
| `lvl3` = concept_levels, not layer3 | `src/concept_cbm/features.py:90-99` |
| Split digest = SHA-256 of membership | `src/concept_cbm/features.py:70-73` |
| Projection: scaler + PCA on train, no dtype cast | `src/concept_cbm/models.py:39-46` |
| `tune_concept_c` — validation selection | `src/concept_cbm/models.py:108-120` |
| `tune_c` — validation selection | `src/concept_cbm/models.py:70-78` |
| AUROC implementation | `src/concept_cbm/metrics.py:30-39` |
| Stratified split, seed 20261010 | `src/concept_cbm/data.py:287-317` |
| E1 4×4 pooling extraction | `scripts/encoder_layer_ablation.py:142-157` |
| E1 `_projection_at` (float64 cast) | `scripts/encoder_layer_ablation.py:160-170` |
| E1 `_rebuild` — the full pipeline | `scripts/encoder_layer_ablation.py:173-238` |
| E1 `_selftest` — train-column guard | `scripts/encoder_layer_ablation.py:100-113` |
| E1 split-digest assertion | `scripts/encoder_layer_ablation.py:243-250` |
| Diagnostic oracle, fixed C=1.0 | `scripts/encoder_diagnostic.py:174-185` |
| Frozen-checkpoint concept probabilities + 2-class branch | `scripts/encoder_diagnostic.py:188-217` |
| Diagnostic block C, fixed C=0.1 | `scripts/encoder_diagnostic.py:315-343` |
| Diagnostic block D, six families | `scripts/encoder_diagnostic.py:348-372` |
| Block B's transcribed constant | `scripts/encoder_diagnostic.py:290` |
| Threshold SE and formula | `scripts/encoder_diagnostic.py:102-107`, `:249` |
| E2 `ConceptAdapted` — frozen stem, trainable layer4 | `scripts/encoder_concept_adaptation.py:127-141` |
| E2 loss (no masking; none needed) | `scripts/encoder_concept_adaptation.py:144-153` |
| E2 training loop and early stopping | `scripts/encoder_concept_adaptation.py:302-342` |
| E2 paired bootstrap | `scripts/encoder_concept_adaptation.py:199-234` |
| Runtime noise floor SE = 0.0604 | `reports/feasibility_gate.json` |
| SE 0.0285 provenance | `configs/preregistration.md:101-103` |
| Requirement for a real power calculation | `configs/preregistration_v2.md:369-375` |
| Exploratory classification rule | `configs/preregistration_v2.md:358-367` |

### 16.3 Metric definitions, as implemented

| Metric | Exact definition | Where |
|---|---|---|
| AUROC | `sklearn.metrics.roc_auc_score(y_test, p[:,1])`, non-normalisation warning silenced | `metrics.py:30-39` |
| Mean concept accuracy | `mean_j(argmax_k p[j,k] == y_j)` over the bank's concepts, on test | per experiment |
| Majority baseline | `max_k count(y_j == k) / n_test`, **computed on test** | per experiment |
| Consecutive cost | `pruned_ceiling − ceiling`, negative by convention | `encoder_diagnostic.py:294` |
| Prediction cost | `realised − pruned_ceiling`, negative by convention | `encoder_diagnostic.py:295` |
| Paired bootstrap CI | 2000 resamples of 80 test cases with replacement; 2.5/97.5 percentiles of the paired per-case difference | `encoder_concept_adaptation.py:199-209` |
| Paired AUROC CI | 2000 resamples; `auc(y[idx], a[idx]) − auc(y[idx], b[idx])` | `encoder_concept_adaptation.py:212-234` |
| Resolvable margin | `(1.959964 + 0.841621) × REFERENCE_PAIRED_SE` — a heuristic, **not** a power analysis | `encoder_diagnostic.py:249` |
| SD convention | Sample SD, `ddof=1`, throughout the diagnostic | discovered by this audit |

---

**Overall audit status: PASS.** All three experiments were recovered; every reported number was independently reproduced; E2 reproduces bit-exactly; no unexplained discrepancy was found. One genuine internal inconsistency (E1's float32/float64 duplicate) and four rounding residuals were isolated with identified causes. The evidence supports the conclusion that concept-bank selection is not the dominant constraint (**HIGH**), that the bottleneck architecture is a stronger and previously unfollowed candidate (**HIGH**), and that the decision threshold used to retire the former is wrong by a factor of ~2 (**VERIFIED**).