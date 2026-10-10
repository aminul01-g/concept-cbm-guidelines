# Pre-Registration — Derm7pt Concept Bottleneck Study

**Written:** 2026-10-10
**Governs:** the study run that follows this file's creation timestamp
**Repository:** `concept-cbm-guidelines`
**Corresponding proposal:** `Final_Research_Proposal_Guideline_Conditioned_CBM.md`, Appendix A

> This file is written **before** the run it governs, per Appendix A and Sec. 7.1. Anything
> added to it afterwards must be recorded in §10 as an amendment with its own date.

---

## 1. Primary dataset and classification task

| Item | Value |
|---|---|
| Dataset | Derm7pt (`data/Derm7pt/release_v0`), dermoscopy |
| Target | Binary melanoma vs non-melanoma, derived from the `diagnosis` field |
| Unit of analysis | One lesion per `case_num` |
| Concept vocabulary | The seven-point checklist, three-level encoding |
| Frozen encoder | ImageNet ResNet-50 (see §7 deviations) |

## 2. Splits

The official Derm7pt test split has been **retired from the primary endpoint**. The primary
splits are re-derived from the official train + valid pool and written to
`data/manifests/` before any model is trained.

| Split | Source | Fraction | Seed |
|---|---|---|---|
| train | official train + valid | 0.70 | 20261010 |
| valid | official train + valid | 0.15 | 20261010 |
| test | official train + valid | 0.15 | 20261010 |
| official_test | official test, **reporting only** | — | — |

Stratified on the melanoma label. Disjointness is asserted at construction and re-tested in
`tests/test_splits_and_encoding.py`.

**Disclosed test-set history.** The official test split was executed approximately five times
during pipeline debugging on 2026-10-10, before this pre-registration existed. Those runs were
used to debug tensor-shape and agent-protocol faults; no model, hyperparameter, or concept was
selected on the basis of its test performance. It is nevertheless **not claimed to be
untouched**, which is why the primary test split is re-derived and the official split is
reporting-only.

## 3. Experimental conditions

All conditions share the same splits, the same frozen encoder, and the same tuning budget.

| Condition | Definition |
|---|---|
| `C0` | Black-box logistic probe on the image features. No concept bottleneck. |
| `C1` | Fixed guideline bank: all seven annotated checklist concepts. |
| `C2` | Unconstrained LLM bank: same schema, guideline text withheld. |
| `C3` | Guideline-conditioned agent bank: proposal stage, then validation-driven pruning. |
| `C4` | The same guideline-conditioned proposals with pruning omitted. |
| `C-Rule` | The published seven-point score applied directly, no learning. |
| `oracle` | Logistic model on the **true** three-level concepts. Ceiling, not a condition. |
| `C1_nn`, `C3_nn` | Neural softmax bottleneck variants, averaged over seeds. |

`C-Rule` and `oracle` are **not** in the proposal's Sec. 6.5 list. They are added because the
published rule is the baseline a guideline-driven method must beat, and omitting it hides the
study's central result. See §9.

## 4. Endpoints

**Primary classification endpoint.** AUROC for `C3` versus `C0` on the primary test split.

**Primary faithfulness endpoint** (Sec. 7.2). The paired difference between ground-truth
concept-correction effects and matched random-intervention effects, on eligible annotated
cases: the mean per-case improvement in target-class log-loss under targeted correction minus
the mean improvement under an equal-sized random correction, with a bootstrap CI.

**Secondary.** Concept accuracy and macro F1 per concept (annotated concepts only); guideline
coverage; training-set concept correlation; masking effects per concept.

## 5. Non-inferiority

**H1 is reported descriptively. No non-inferiority test is performed.**

The provisional 0.02 AUROC margin is withdrawn. Justification, not preference:

- The measured paired-bootstrap standard error for a C-Rule vs `C0` AUROC difference on the
  official test split was **0.0285**, against a paired bootstrap CI of `[+0.0825, +0.1952]`
  (2 000 resamples, 2026-10-10).
- Pairing reduced the standard error by only ~4% versus the unpaired estimate (0.0297),
  because the two models make nearly uncorrelated ranking errors.
- A 0.02 margin is below the resolvable scale at every available test-set size.

`H1` is therefore reported as an observed difference with a 95% paired CI. The **gate**
tolerance in §6 is measured per run and is not 0.02.

## 6. Feasibility gate and its tolerance

Evaluated in this fixed order; the first branch that fires decides.

| # | Condition | Branch |
|---|---|---|
| 1 | `oracle < rule − tol` | `CONCEPTS INSUFFICIENT vs GUIDELINE` |
| 2 | `best bottleneck < rule − tol` | `BOTTLENECK UNDERPERFORMS PUBLISHED RULE` |
| 3 | `oracle < C0 − tol` | `CONCEPTS INSUFFICIENT` |
| 4 | `best bottleneck < C0 − tol` | `IMPROVE CONCEPT PREDICTION` |
| 5 | otherwise | `PROCEED` |

`tol` is **not** configured. It is measured at run time as the standard error of a paired
bootstrap of the `C-Rule` vs `C0` AUROC difference on the primary test split, and is written
to `reports/feasibility_gate.json` alongside the decision.

## 7. Concept inclusion rules

- Only concepts present in `concepts/schema/concept_schema_v1.0.0.json` are eligible.
- A concept must carry a named seven-point `criterion_id` and a source section.
- A concept must be annotated to enter supervised concept-accuracy metrics (Sec. 6.2).
- Each criterion maps to at most one concept.
- The agent may propose only annotated concepts. It may not invent concepts, because no
  annotations exist for them and Sec. 6.2 forbids supervised evaluation without labels.
- Missing concept labels are a **hard error**, not an implicit negative (Sec. 6.3). Guarded by
  `assert_no_missing_concepts`.

## 8. Agent configuration

| Setting | Value |
|---|---|
| Backend | Ollama, local |
| Model | `local/qwen2.5:3b` |
| Temperature | 0.0 |
| Generation bound | `num_predict = 800` |
| Validation | Strict schema check; on failure the response is re-requested up to 3 times |
| Stage 4 semantics | `flag` may overlap `keep`; the proposal stage must be a strict partition |

Model selection was empirical, recorded 2026-10-10: `local/qwen2.5:3b` returned schema-valid
partitions 3/3 at ~5 s per call; `ornith-1.5:9b` returned 0/3 and timed out on every attempt.
Sec. 10.3 requires the model and API settings to be documented and pinned.

Responses are cached by a hash of backend, model and prompt. Cached responses are reused
verbatim; the cache is part of the released artifact.

## 9. Pruning rules (predeclared, before any run)

Applied only to train/validation statistics. Each fired rule is named in the edit log.

| Rule | Threshold | Meaning |
|---|---|---|
| `R1_near_zero_variance` | modal level share ≥ 0.98 | no usable variance |
| `R2_no_validation_contribution` | validation accuracy gain ≤ 0.01 | head does not beat the majority baseline |
| `R3_duplicate_definition` | training correlation ≥ 0.90 | duplicate operational definition |

Thresholds live in `concept_cbm.agent.PRUNING_RULES` and are echoed into the run manifest.

## 10. Statistics

- 95% CIs from **2 000** bootstrap resamples over test cases.
- Resampling unit: the case. On Derm7pt one `case_num` is one lesion, so image-level and
  case-level resampling coincide; this is stated rather than assumed.
- Paired bootstrap for every model-versus-model comparison, reusing identical indices across
  the two arms.
- Wilcoxon signed-rank across seeds for paired conditions; Holm correction across secondary
  comparisons, α = 0.05.
- Five seeds `[0, 1, 2, 3, 4]` for stochastic conditions; reported as mean ± SD. Seed SD is
  training variance and is **not** interchangeable with the test-sampling bootstrap CI.
- Seeded conditions report concept metrics and interventions from the **median-AUROC seed**,
  identified in the `note` column.

## 11. Intervention definitions

- **Masking.** Each concept replaced by the prespecified neutral level
  (`typical_or_regular` = 1). The training mean is **not** used, because the concepts are
  categorical. Measured as target-class logit and log-loss change.
- **Correction.** Only concepts the model predicted **incorrectly** are replaced; all others
  are held fixed. Reported as loss improvement, logit delta, directional hit rate, and the
  fraction of corrections that improve, worsen, or negligibly affect loss.
- **Random control.** 100 matched random controls per condition, each selecting exactly as
  many concepts per case as the targeted intervention did, drawn from the same pool.

## 12. Deviations recorded before the run

| Deviation | Section | Reason |
|---|---|---|
| ResNet-50 instead of a vision-language encoder | Sec. 6.3 | Sec. 6.3 permits a specified general-purpose backbone. Changing it after test inspection would be a worse deviation. |
| `C2` cannot contain invented concepts | Sec. 6.5 | No annotations exist for unannotated concepts. Implemented as pruning without guideline text. |
| `C-Rule` and `oracle` added to the condition set | Sec. 6.5 | The published rule is the baseline a guideline-driven method must beat. |
| BUSI, CBIS-DDSM, ISIC 2018 retired | Sec. 5.1–5.3 | Archive inspection 2026-10-10: `CBIS-DDSM-...tcia` is a 439 KB manifest with no DICOM data; `ISIC-images.zip` holds 129 unlabelled images; BUSI ships as a `.rar` and its split folders exceeded published counts, with no patient identifiers for the leakage control Sec. 5.5 requires. |
| No narrative rendering | Sec. 6.7 | Decision D5. Emitting the structured record only removes the risk of an unsupported prose claim. |
| No localization section | Sec. 6.6 | Derm7pt has no lesion masks and no attribute-level region annotations. The trace records this as explicitly unavailable rather than fabricating evidence. |

## 13. Amendments

None yet. Any change after this timestamp must be appended here with its own date and a reason.
