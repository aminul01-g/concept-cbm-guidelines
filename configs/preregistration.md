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

**Inconsistency filter (Sec. 5.4, decision A1 in §13).** Strategy **C, asymmetric
`Derm7pt+`** is applied inside split construction, before stratification. Cases on concept
profiles shared by both classes are removed except melanoma. The primary pool goes 615 → 527
cases; every melanoma case is retained (151 → 151).

| Split | n | melanoma |
|---|---|---|
| train | 369 | 106 |
| valid | 79 | 23 |
| test | 79 | 22 |

Excluded `case_num` values are released in `data/manifests/excluded_inconsistent_cases.csv`.
The hard-bottleneck ceiling on the retained data is **1.0000**, versus **0.9236** before
filtering. Full record in `reports/dataset_audit.md` §3.

**Disclosed test-set history.** The official test split was executed approximately five times
during pipeline debugging on 2026-10-10, before this pre-registration existed. Those runs were
used to debug tensor-shape and agent-protocol faults; no model, hyperparameter, or concept was
selected on the basis of its test performance. It is nevertheless **not claimed to be
untouched**, which is why the primary test split is re-derived and the official split is
reporting-only.

## 3. Experimental conditions

All conditions share the same splits, the same frozen encoder, and the same tuning budget.

The contrasts are factor-clean: `C2` and `C3` differ **only** in whether the guideline text
was supplied (both pruned), and `C3` and `C4` differ **only** in whether pruning ran.

| Condition | Definition |
|---|---|
| `C0` | Black-box logistic probe on the image features. No concept bottleneck. |
| `C1` | Fixed guideline bank: all seven annotated checklist concepts. |
| `C2` | Unconstrained LLM bank: same schema, guideline text withheld, pruning applied. |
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
| `C2` cannot contain invented concepts | Sec. 6.5 | No annotations exist for unannotated concepts. Implemented as pruning without guideline text. It **is** pruned: the C3-vs-C2 contrast isolates guideline conditioning alone (amendment A8). |
| `C-Rule` and `oracle` added to the condition set | Sec. 6.5 | The published rule is the baseline a guideline-driven method must beat. |
| BUSI, CBIS-DDSM, ISIC 2018 retired | Sec. 5.1–5.3 | Archive inspection 2026-10-10: `CBIS-DDSM-...tcia` is a 439 KB manifest with no DICOM data; `ISIC-images.zip` holds 129 unlabelled images; BUSI ships as a `.rar` and its split folders exceeded published counts, with no patient identifiers for the leakage control Sec. 5.5 requires. |
| No narrative rendering | Sec. 6.7 | Decision D5. Emitting the structured record only removes the risk of an unsupported prose claim. |
| No localization section | Sec. 6.6 | Derm7pt has no lesion masks and no attribute-level region annotations. The trace records this as explicitly unavailable rather than fabricating evidence. |

## 13. Amendments

### A1 — 2026-10-10 — Derm7pt inconsistency strategy chosen: option C (asymmetric `Derm7pt+`)

**Proposal §5.4** requires one of strategies A–D to be chosen, recorded in
`reports/dataset_audit.md`, and reflected here, *before any training*. This run was executed
without making that choice — a Critical audit finding (F2, `reports/proposal_compliance_audit.md`
§3). The decision is made here and the study is re-run from scratch.

| Item | Value |
|---|---|
| Strategy | **C — asymmetric `Derm7pt+`** |
| Implementation | `config.CFG["inconsistency_strategy"] = "C"`, `inconsistency_filter = "asymmetric"` |
| Filter | Cases on concept profiles shared by both classes are dropped, **except melanoma** |
| Measured effect on the primary pool | 615 → 527 cases; 88 benign removed; melanoma **151 → 151 (100% retained)** |
| Splits after filtering | train 369 / valid 79 / test 79 (melanoma 106 / 23 / 22) |
| Hard-bottleneck ceiling | **0.9236 → 1.0000** (no retained profile spans both classes) |
| Excluded image IDs | `data/manifests/excluded_inconsistent_cases.csv`, and `split_summary.json` |
| Full record | `reports/dataset_audit.md` §3 |

**Why C and not B.** B is symmetric and maximal, but it discards melanoma too: the primary
pool's melanoma count falls from 151 to 79. Losing the minority positive class inflates the
AUROC standard error on a study that has already withdrawn `H1` for insufficient power. C
removes the ceiling entirely while retaining 100% of melanoma in every split.

**Why this is not a result-driven amendment.** The rationale is a property of the
*annotations* — a hard bottleneck cannot represent a profile annotated as both classes — and
was established before this run by direct measurement. The measured ceiling of **0.9218** on
the full dataset independently reproduces the ~92% figure §5.1 cites from Nápoles, Grau &
Salgueiro, so the underlying constraint is a property of the dataset, not of any model
result. No model score entered the decision.

**Disclosed consequence.** Filtering for internal consistency raises measured concept quality
and classification AUROC partly by selection. Melanoma prevalence rises from ~24% to ~28%.
This is recorded as a limitation of the primary endpoint (`reports/dataset_audit.md` §3.5),
not as an improvement.

**Protocol change.** Under §5.4 item 2 the primary faithfulness endpoint is defined over
eligible, consistent cases. `faithfulness.faithfulness_test` now takes an explicit eligibility
mask. After the filter every retained case is eligible, so the primary endpoint is computed
over the whole test split; under option A the same mask would exclude every inconsistent case.

### A2 — 2026-10-10 — Vascular encoding corrected

`dotted` was encoded as level 1; the dataset's `seven_point_score` credits it **+2 points**.
53 of 1010 cases (5.2%) were under-counted. `schema.py` separately described `arborizing` as
atypical while the encoder produced level 1; the dataset never credits it.

Both are fixed in `data.ENCODING_TABLE`, verified by a regression test asserting that the
encoded levels reconstruct `seven_point_score` on **1010/1010** cases (previously 958/1011,
94.8%). The defect accounted for roughly 0.009 AUROC of the 0.137 gap between `C-Rule` and
the best bottleneck, so **the headline negative result is unaffected**. The feature cache key
was also extended with a digest of the encoding table, without which the corrected encoder
would have silently reused stale concept arrays.

### A3 — 2026-10-10 — H2 to be tested on its stated estimand

§2.4 H2 names *concept-level performance* and *guideline coverage*. The previous run tested a
classification-AUROC proxy. `H2` is now computed on concept accuracy and on guideline coverage
**per bank**, and the classification-AUROC comparison is relabelled `H2_classification` so it
cannot be read as H2. Pinned by `tests/test_report_and_gate.py`.

### A4 — 2026-10-10 — Statistical plan executed rather than asserted

§7.1 and §10 require Wilcoxon signed-rank across seeds and Holm correction across secondary
comparisons. Both functions were implemented and unit-tested but never called by the
pipeline. They are now invoked and their results written to
`reports/primary_comparisons.json`. `n_resamples` on the primary faithfulness endpoint now
reports the bootstrap replicate count rather than the eligible-case count.

### A5 — 2026-10-10 — `revise` removed from the edit log; random control made exchangeable

`revise` was emitted for concepts flagged at stage 4 that the pruning rules declined to
remove. No LLM call was made and no content changed, so two logged rows recorded a decision
that never happened. The action is now `flag`, and `ACTIONS` no longer contains `revise`
(`revise` is only legitimate once a real revision is implemented).

The matched random control drew uniformly from all concepts while the targeted arm corrected
only concepts the model predicted incorrectly, so roughly two-thirds of each control draw was
a no-op. Both arms now draw from the same pool — the model's incorrect concepts — making them
exchangeable and the comparison interpretable.

### A6 — 2026-10-10 — Pruning rule R3 prunes one member of a duplicate pair

R3 pruned **both** members of a near-duplicate pair, because correlation is symmetric. It now
prunes only the lower-priority member. Not triggered in the previous run (maximum observed
pairwise correlation 0.212, threshold 0.90), so no prior result is affected.

### A8 — 2026-10-10 — `C2` is pruned, matching this pre-registration

`pipeline.py` used `unconstrained.proposed` (unpruned) for `C2` while §3 and §12 of this file
described `C2` as "pruning without guideline text". The code and the pre-registration
disagreed, and the manifest recorded that `unconstrained.kept` had been computed and
discarded (audit F8.4).

`C2` now uses `unconstrained.kept`. This makes the `C3` vs `C2` contrast isolate guideline
conditioning alone: both arms run the identical proposal, review and pruning pipeline, and
differ only in whether the guideline text was supplied. The previous pairing compared
"guideline-conditioned **and** pruned" against "unconstrained **and** unpruned", confounding
two factors in the one comparison H2 depends on.

**Effect on comparability.** `C2` will change size, so C3-vs-C2 results from this run are not
comparable with the earlier run's. This is recorded rather than reconciled.

### A9 — 2026-10-10 — Pipeline docstring corrected

`pipeline.py` claimed test-split features "are not read until after the bank is written". They
are not: test features are extracted in the same pass as train features. What *is* enforced is
that no test-derived quantity reaches a selection decision — pruning consumes train/valid
statistics only. The docstring now states the true guarantee (audit F8.3).

### A7 — 2026-10-10 — `IMPLEMENTATION_PLAN.md` written

The file was cited seven times as the authority for locked decisions D1–D6 but did not exist
(audit F8.1). It now records each decision with its evidence and its cost.
