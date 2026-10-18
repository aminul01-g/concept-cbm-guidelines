# Session 16 — Concept Sufficiency, Error Attribution, and Next-Experiment Decision: Protocol

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 16
**Status:** written before any Session 16 execution; no Session 16 result was produced before this file
**Mode:** read-only with respect to every historical artifact and every tracked file; new files only (`reports/session16_*`, `scripts/session16_concept_sufficiency.py`, `experiments/session16_concept_sufficiency/`, `tests/test_session16_concept_sufficiency.py`). No commit.

---

## 1. Objective and scope

This session answers, from frozen artifacts only, three questions and writes one new experiment protocol:

1. **Concept sufficiency** (Phase B): are the audited concepts (shipped C3 bank `pigment_network`, `dots_and_globules`, `blue_whitish_veil`; context: all seven) sufficient in the sense of being learnable from the available images, associated with the target label, not duplicative of each other, and not leaving major prediction value on the table?
2. **Error attribution** (Phase C): where do errors come from — representation, bank composition, downstream head, label noise, or evaluation noise — using per-concept probability quality, concept-error ↔ label-error association, and error concentration, with uncertainty estimates.
3. **Annotation evidence** (Phase D): what the released annotations can and cannot support (granularity, balance, repeatedly annotated cases, annotator information).
4. **Next-experiment protocol** (Phase F): a preregistered, executable follow-up in `reports/session16_next_experiment_protocol.md` that distinguishes at least two surviving explanations.

**Zero-fitting stance.** Session 16 performs **no model fitting, tuning, or selection of any kind**. Every model quantity is (a) a replay of a stored checkpoint through the shipped deterministic pipeline, (b) a pure forward pass of stored coefficients, or (c) a read of a frozen per-case artifact. The only train-computed objects recomputed for replay parity are the pipeline's deterministic feature projection and the split digests, neither of which consumes labels. New analyses are explicitly labelled **exploratory** or **descriptive**; none of them is used to select, tune, or change any component, and no headline claim depends on them.

Explicitly out of scope: E3 execution, encoder/downloads, any training, any hyperparameter sweep, any change to splits, banks, concept definitions, labels, thresholds, or metrics, and any test-based selection. Oracle-adjacent diagnostics remain non-deployable upper bounds and are never presented as system performance.

## 2. Inputs, provenance, and namespace

All inputs are SHA-256 gated before anything is computed; a mismatch aborts before writing (Section 9).

| Input | Role | Digest source |
|---|---|---|
| `data/features/{train,valid,test}_*_resnet50_lvl3_af9820c4.npz` | frozen feature caches (X, y, 7 concept levels) | recorded (Session 13/14/15 ledgers) |
| `data/manifests/primary_splits.csv` | corrected splits (374/80/80), in-order labels and levels | recorded |
| `experiments/prospective_v2/checkpoints/index.json` | bank metadata for shipped arms | recorded (Session 15 ledger) |
| `experiments/prospective_v2/checkpoints/{C1,C3,oracle}.npz` | stored checkpoints (replay only) | recorded |
| `experiments/session14_concept_head_regularization/{index.json,repaired_C1.npz,repaired_C3.npz}` | repaired arms (replay only) | recorded |
| `reports/session14_concept_head_regularization_results.json` | per-concept and per-case anchors | recorded |
| `reports/session15_oracle_gap_{results.json}`, `experiments/session15_oracle_gap_audit/{hash_ledger.json,per_case_predictions.csv}` | oracle columns and label–probability anchors | recorded (Session 15 ledger) |
| `data/Derm7pt/release_v0/meta/meta.csv` | annotation evidence | first record; content-anchored (Section 7) |
| `reports/encoder_diagnostic.json`, `scripts/encoder_diagnostic.py` | bank-composition and feature-sufficiency evidence | recorded (Session 15 ledger) |
| `reports/method_decision.md`, `reports/guideline_coverage_and_redundancy.json`, `reports/dataset_audit.md`, `reports/annotation_eligibility.md` | historical provenance citations | first record (hash ledger; not analysis inputs except where noted) |

**Fresh namespace.** Session 16 outputs are listed in Section 11 and were verified absent before this file was written. The script refuses to overwrite any of them; a rerun requires a fresh namespace. The pre-existing dirty working tree (staged Session 8–15 changes; 68 porcelain entries, recorded baseline in the run audit) is not touched: Session 16 adds only new untracked files.

## 3. Phase A — provenance and research-question audit

The analysis report contains an evidence table with columns `question | evidence | artifact_and_location | verified_status | limitation` and statuses `verified`, `partially_verified`, `not_available`, `contradicted`. Rules:

* `verified` requires an independent check performed **by this session**: hash gate, alignment gate, replay recomputation, or an exact read of a hash-gated artifact.
* `partially_verified` covers recorded values confirmed from hash-gated artifacts whose underlying computation Session 16 deliberately does not re-execute (e.g., the 127-subset oracle enumeration, fitted feature-sufficiency heads).
* `not_available` covers evidence the repository cannot produce (annotation repeats, patient identifiers, external datasets).
* No row may be upgraded on trust; the machine-readable table is stored in the results JSON.

## 4. Phase B — concept sufficiency (new, exploratory/descriptive)

### B1. Bank and concept documentation

Read from `checkpoints/index.json`, the bank files' recorded definitions and `concepts/schema/concept_schema_v1.0.0.json`: the C3 bank, its order, the C1 bank (all seven), concept granularity (three-level for `pigment_network`, `streaks`, `pigmentation`, `dots_and_globules`, `vascular_structures`; two-level for `regression_structures`, `blue_whitish_veil`), and the annotation source. Cross-check the index bank against the literal `C3_BANK` constant; abort on mismatch.

### B2. Concept–label association table (descriptive)

For each of the 7 concepts × each split (train 374 / valid 80 / test 80):

* prevalence per level and per class (`n(y=1)`);
* **Cramér's V** between level (fixed categories of the full split table) and `y` (binary), `V = sqrt(chi2 / (n · min(r−1, c−1)))`, `chi2` from `scipy.stats.chi2_contingency(correction=False)` on the observed table with fixed level categories (empty categories contribute zero and do not change the denominator); 95% percentile bootstrap CI over cases (n=2000, seed 0; degenerate resamples with one class are skipped and counted);
* **ordinal AUROC** = AUROC of `y` against the level used as an ordinal score (ties handled by `sklearn`); 95% bootstrap CI (`metrics.bootstrap_ci`, n=2000, seed 0);
* **presence AUROC** = AUROC of `y` against `level > 0`; 95% CI likewise;
* **atypical AUROC** = AUROC of `y` against `level > 1`; recorded `null` where level 2 never occurs in the split (both binary concepts);
* chi-square p-value recorded for completeness only; **no multiplicity correction and no selection** is applied — the table is descriptive and no claim of significance is made;
* minimum expected cell count and a flag when any expected count < 5 (chi-square approximation caveat).

All 21 rows (7 concepts × 3 splits) are written to `experiments/session16_concept_sufficiency/concept_label_association.csv` and a compact train/test table appears in the analysis report.

### B3. Redundancy, co-occurrence, and the annotation-side value of non-C3 concepts

* **Prevalence and co-occurrence** on train: indicator matrix `level > 0`; pairwise correlation (`metrics.redundancy_matrix`) and pairwise Cramér's V between concepts (3×3 or mixed tables), reported as a 7×7 matrix with the strongest pairs noted. Correlation is evidence of shared structure, never proof of clinical interchangeability.
* **Annotation-side value of the four non-C3 concepts** (upper-bound diagnostics, never deployable):
  1. *Reproduction from frozen columns*: the paired contrast `oracle_all7 − oracle_C3_refit` computed from the Session 15 stored per-case probabilities (AUROC difference, case-level percentile bootstrap n=2000, seed 0). Both conditions consume true test annotations; this is a diagnostic decomposition only.
  2. *New fit-free analogue*: the stored C1 label head applied unchanged to true all-seven one-hots (`oracle_C1_frozen`, pure forward pass) versus the stored C3 label head applied to true C3 one-hots (`oracle_C3_frozen`, recomputed fresh and anchored to Session 15's 0.929825). Both heads were fitted on soft probability inputs, so hard one-hots are out-of-distribution; the contrast is a convention-matched diagnostic, not a model.

## 5. Phase C — error attribution (new, exploratory/descriptive)

Four arms are replayed on the frozen 80 test cases: `shipped_C3`, `repaired_C3` (Session 14 arm), `shipped_C1` (all seven), `repaired_C1`. Everything is a read of stored checkpoints; nothing is fitted.

### C1. Per-concept probability quality

For each concept of each arm: mean log-loss (pinned sklearn clip convention, no renormalisation; parity against `sklearn.metrics.log_loss` asserted ≤1e-12), argmax accuracy, OVR macro AUROC (mean over levels present as positives; levels used recorded), and multiclass Brier score. Each point estimate carries a case-level 95% percentile bootstrap CI (n=2000, seed 0). Paired shipped-vs-repaired differences per concept are bootstrapped with identical case resamples (per-concept log-loss difference, accuracy difference, macro-AUROC difference; macro-AUROC resamples that leave a used level without both classes are skipped and counted).

The C3 concepts are **primary**; the C1 arms are context. All point estimates are anchored against the Session 14 recorded per-concept table (Section 7).

### C2. Concept error versus label error (association only)

Per case: concept error = mean per-concept log-loss over the arm's bank (primary shipped_C3; sensitivity: repaired_C3 and shipped_C1); label error = label log-loss of the arm's stored label head output (eps-clipped) and `|y − p|`. Report Spearman ρ between concept error and label error with a case-level bootstrap CI (n=2000, seed 0), plus per-concept ρ, plus the overlap between the top-20% concept-error cases and top-20% label-error cases. Explicit reading rule: these are correlations at n=80 between errors that share upstream features; no causal direction is claimed.

### C3. Error concentration

Sort cases by shipped_C3 concept log-loss: the share of total concept log-loss carried by the top 10% / 25% / 50% of cases; the number of cases with ≥2 concepts argmax-wrong; the share of total concept log-loss by concept. The five hardest cases are listed by `case_num` only (Derm7pt is public; no patient identifiers exist).

### C4. Shipped-versus-repaired consistency

Per-concept paired differences from C1 summarised per arm pair (C3 bank; C1 bank). Direction and interval recorded; a CI containing zero is reported as "no difference established", never as equivalence.

### C5. Prefix-clustered sensitivity (exploratory)

The directory prefix (first component of the manifest `derm` path) is a grouping variable (PD-08). The per-case C3 concept log-loss difference `shipped − repaired` and the per-case C1 concept log-loss difference `shipped − repaired` are re-bootstrapped with `metrics.paired_mean_difference_clustered` (prefixes resampled, all cases within drawn prefixes; n=2000, seed 0). Cluster counts and sizes are recorded. This sensitivity is never the primary number.

## 6. Phase D — annotation-quality evidence (descriptive)

From `data/Derm7pt/release_v0/meta/meta.csv` (all 1011 rows, not the loader's 1010):

* row count, unique `case_num` (contiguity), column inventory; null counts per concept column (expected 0);
* observed raw vocabulary per concept (`data.list_concept_vocabulary`), demonstrating the encoding table covers every observed value;
* seven-point score reconstruction from encoded levels (the exact formula asserted in `tests/test_splits_and_encoding.py`) with agreement count/rate against the dataset's own `seven_point_score`; expectation ≥ 99%;
* metadata distributions: `level_of_diagnostic_difficulty` (expected low/medium/high = 385/372/254), populated `case_id` (expected 27) and `notes` (expected 9);
* explicit absence inventory: no annotator identifiers, no repeated annotations, no disagreement records, no patient identifiers — stated as `not_available` evidence, with the consequence that annotation noise cannot be quantified from the released data and that annotation-based agreement statistics are impossible without new annotation work.

## 7. Verification anchors (expected before execution; checks, not results)

Tolerances: exact recomputation 5×10⁻⁷ on AUROC and per-concept log-loss/macro-AUROC; 1×10⁻⁹ on accuracies; 1×10⁻¹² on per-case probability reproduction; content anchors on integer counts exact.

| Anchor | Expected | Source |
|---|---|---|
| Replay AUROCs: shipped_C3 / repaired_C3 / predicted_C1 / oracle_all7 / oracle_C3_refit / oracle_C3_frozen | 0.697178 / 0.703280 / 0.700229 / 0.941648 / 0.913806 / 0.929825 | Session 15 |
| Replay AUROCs: shipped_C1 / repaired_C1 | 0.700229 / 0.699466 | Session 14 |
| Per-concept table: 3 C3 concepts × {logloss, accuracy, macro-AUROC} × {shipped, repaired} | Session 14 `secondary_per_concept.C3` | Session 14 |
| Per-concept table: 7 concepts × {logloss, accuracy, macro-AUROC} × {shipped, repaired} | Session 14 `secondary_per_concept.C1_exploratory` | Session 14 |
| Per-case label probabilities vs Session 14 stored arrays (shipped_C3, shipped_C1 / repaired_C3, repaired_C1) | max abs diff ≤ 1e-12 / ≤ 5e-7 | Session 14 |
| Per-case label probabilities vs Session 15 stored columns (6 conditions) | max abs diff ≤ 1e-12 | Session 15 |
| `encoder_diagnostic.json` content: best 6-of-7 subset 0.947368; realised banks 0.940885 / 0.913806; ceiling 0.033562; resolvable margin 0.079845; composition cost −0.027079; prediction cost −0.216606; prediction share 0.888879; incremental value of predicted concepts +0.000763; features-only 0.784897; concepts+features 0.785660; mean concept accuracy (shipped heads) 0.746429 | as listed | Session 15 ledger (hash-gated) |
| `meta.csv` content: 1011 rows; 0 concept nulls; case_id 27; notes 9; difficulty 385/372/254 | as listed | dataset_audit.md / annotation_eligibility.md |
| Split alignment: n 374/80/80; digests `b26986b30912`/`c3e788dd308c`/`c864f17f6f8d`; `y` and 7 concept columns equal in order | exact | manifest + caches |
| Seven-point reconstruction agreement | ≥ 0.99 | tests/test_splits_and_encoding.py |

## 8. Preregistered versus exploratory

**Preregistered (this document):** input gating, split/alignment contract, the six replay AUROCs, the per-concept anchor table, the meta/diagnostic content anchors, the analysis definitions in Sections 4–6 (estimators, directions, CIs, seeds), the status rules, and the output paths.

**Exploratory/descriptive (by declaration):** every new Session 16 quantity — association table, redundancy matrix, annotation-side value contrasts, per-concept quality with CIs, error-attribution associations, concentration summaries, and the prefix-clustered sensitivity. None is used for selection or tuning; none carries confirmatory weight.

**Phase F** is a protocol document only; E3 is not executed in Session 16. It freezes: the eligibility rule, the candidate shortlist in order, endpoints, comparison method, go/no-go thresholds, stopping rules, leakage safeguards, and the deviations procedure. Its preregistration is complete when the file is written; execution belongs to a later session.

## 9. Stop conditions and status rules

* Any input SHA-256 mismatch, split-alignment failure, or missing required artifact → **BLOCKED**: abort before writing any output; report the exact mismatch; never regenerate or substitute.
* Any anchor outside tolerance → recorded in the results JSON; status at most **PARTIAL**; nothing is silently repaired.
* Any output path already exists → abort (`refusing to overwrite`).
* **PASS** requires: all input hashes match; alignment holds; replay-matrix consistency ≤1e-12; sklearn log-loss parity ≤1e-12; all anchor rows pass; the seven-point reconstruction ≥ 0.99; every primary (C3) metric defined.
* Statuses of hypotheses H1–H6 are assigned by predeclared mapping rules in the results payload, with evidence references; a hypothesis that the repository cannot distinguish is recorded `unresolved`, not guessed.

## 10. Estimators and uncertainty (conventions)

* Percentile bootstrap, n = 2000, seed 0, case level, identical resamples across paired arms; p-values (where reported) are percentile-bootstrap two-sided from the same draws, `metrics.bootstrap_p_value` semantics (floor 1e-12).
* CI containing zero ≠ equivalence; no equivalence margin is claimed at n = 80. The minimum resolvable margin context is the recorded 0.0798 (2.8× the paired-bootstrap SE of 0.0285).
* Not captured by any interval here: label-head tuning variance, concept-head selection variance, annotation noise, prefix/lesion clustering (except C5, exploratory), dataset dependence, and the head-convention choice for oracle contrasts.

## 11. Outputs

* `reports/session16_concept_sufficiency_protocol.md` (this file).
* `reports/session16_concept_sufficiency_results.json` — status, audit block, evidence table, all computed tables, anchors, checks, limitations.
* `reports/session16_concept_sufficiency_analysis.md` — interpretation, evidence table, hypothesis table.
* `reports/session16_next_experiment_protocol.md` — Phase F (E3) protocol.
* `experiments/session16_concept_sufficiency/hash_ledger.json` — inputs and outputs.
* `experiments/session16_concept_sufficiency/per_case_concept_errors.csv` — per-case levels, per-arm per-concept predicted level and log-loss, per-arm label log-loss.
* `experiments/session16_concept_sufficiency/concept_label_association.csv` — the 21-row association table.
* `scripts/session16_concept_sufficiency.py`, `tests/test_session16_concept_sufficiency.py`, `reports/session16_test_results.md`.

## 12. Limitations carried forward (stated wherever results are reported)

1. The audited annotations are single, unadjudicated per case; annotation noise cannot be quantified; oracle-adjacent quantities consume the same annotations and are upper bounds, never systems.
2. The corrected test split is 80 cases (23 positives); intervals are wide and a null result is not equivalence.
3. No patient identifier exists; the prefix grouping is not patient identity; C5 is a sensitivity, not a design fix.
4. Concept-level metrics measure agreement with one annotation pass, not clinical concept validity or faithfulness.
5. Derm7pt-only evidence; no clinical-validity, deployment, patient-level-generalisation, or external-validity claim is supported.
