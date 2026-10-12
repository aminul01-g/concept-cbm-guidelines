# Prospective Experiment Report

**Generated:** 2026-10-12T23:46:50 · **Session:** 8 · **Config:** `prospective_v2` (`configs/preregistration_v2.md Sec. 10.2 A16`)

**Generated from artifacts.** Every value below is read from the JSON/CSV this run wrote; none is typed in. Regenerate with `.venv/bin/python scripts/render_experiment_report.py`.

## 1. What this run establishes

- **Run status: primary experiments complete.** Stage outcomes: {'success': 13}
- **Research classification: PARTIAL.** The classification and faithfulness endpoints, the declared secondary analyses and the reproduction checks are complete. The question the study was built to answer is not answerable with this pipeline, and a successful re-run does not change that.
- **`H2 NOT IDENTIFIABLE`** stands: C3 and C2 differ on three declared factors (guideline_supplied, generation_mode, seed_bank), so the contrast estimates their joint effect. C2 additionally has no evaluable bank under the corrected case set: its single authored concept is pruned to nothing.

## 2. Case set

| split | n | melanoma |
|---|---|---|
| train | 374 | 104 |
| valid | 80 | 22 |
| test | 80 | 23 |
| official test (reporting only) | 393 | 100 |

Derived from the official train+valid pool with the §5.4 inconsistency filter (option C) and the PD-06 non-dermoscopic exclusion applied **inside** split construction. The bank id is `d99493a887b8f189…` and matches the id the protocol fixes.

## 3. Primary classification endpoint

| condition | bank | AUROC | seed SD | concept acc. | coverage |
|---|---|---|---|---|---|
| `C-Rule` | 0 | 0.9443 | — | — | — |
| `oracle` | 7 | 0.9416 | — | — | — |
| `C0` | 0 | 0.7452 | — | — | — |
| `C1` | 7 | 0.7002 | — | 0.7464 | 1.000 |
| `C3` | 3 | 0.6972 | — | 0.6750 | 0.429 |
| `C4` | 7 | 0.7002 | — | 0.7464 | 1.000 |
| `X1` | 3 | 0.6972 | — | 0.6750 | 0.429 |
| `X2` | 3 | 0.6972 | — | 0.6750 | 0.429 |
| `C1_nn` | 7 | 0.7346 | 0.0128 | 0.6089 | 1.000 |
| `C3_nn` | 3 | 0.7231 | 0.0297 | 0.5792 | 0.429 |
| `C4_nn` | 7 | 0.7391 | 0.0123 | 0.6232 | 1.000 |
| `X1_nn` | 3 | 0.7231 | 0.0297 | 0.5792 | 0.429 |
| `X2_nn` | 3 | 0.7292 | 0.0089 | 0.6042 | 0.429 |
| `C2` | 0 | **UNEVALUABLE** | — | — | — |
| `C2_nn` | 0 | **UNEVALUABLE** | — | — | — |

| contrast | factors differing | estimate | readable as |
|---|---|---|---|
| **H1 C3 vs C0 (classification, descriptive)** | bank vs none | -0.0477 [-0.1190, +0.0107] | descriptive (H1 withdrawn) |
| **H4 C3 vs C4 (pruning)** | `prune` only | -0.0034 [-0.0489, +0.0377] | the effect of pruning |
| **RQ2' X1 vs C3 (guideline, editing arm)** | guideline only | **UNAVAILABLE** | **an identity, not a result** |
| **RQ2' X2 vs C2 (guideline, authoring arm)** | guideline only | **UNAVAILABLE** | `C2` has no evaluable bank |
| **C3 vs C1 (agent-edited vs fixed bank)** | bank provenance | -0.0034 [-0.0489, +0.0377] | descriptive |

**Neural conditions are not bit-reproducible.** `models.train_bottleneck` is not thread-deterministic on CPU; every non-`_nn` row above is bitwise deterministic and reproduces exactly, every `_nn` row is a range for the procedure rather than a measurement. No neural value is quoted beyond the precision the ledger records.

## 4. Faithfulness

### 4.1 Primary endpoint — corrective-vs-decoy symmetry (A15)

| condition | symmetry | 95% CI | eligibility | corrective | decoy |
|---|---|---|---|---|---|
| `C1` | +0.1223 | [+0.0728, +0.1720] | 0.838 | +0.1032 | -0.0191 |
| `C3` | +0.2816 | [+0.1622, +0.4042] | 0.688 | +0.1546 | -0.1270 |
| `C4` | +0.1223 | [+0.0728, +0.1720] | 0.838 | +0.1032 | -0.0191 |
| `X1` | +0.2816 | [+0.1622, +0.4042] | 0.688 | +0.1546 | -0.1270 |
| `X2` | +0.2687 | [+0.1502, +0.3897] | 0.688 | +0.1532 | -0.1155 |
| `C1_nn` | +0.0624 | [+0.0270, +0.0992] | 0.912 | +0.0360 | -0.0265 |
| `C3_nn` | +0.1296 | [+0.0826, +0.1772] | 0.662 | +0.0638 | -0.0658 |
| `C4_nn` | +0.0552 | [+0.0225, +0.0878] | 0.912 | +0.0257 | -0.0295 |
| `X1_nn` | +0.1296 | [+0.0826, +0.1772] | 0.662 | +0.0638 | -0.0658 |
| `X2_nn` | +0.1336 | [+0.0794, +0.1865] | 0.650 | +0.0558 | -0.0779 |

Sign convention: upward is improvement. A **positive** symmetry value means correcting a wrong concept helps and corrupting a right one hurts, which is what a head that uses the concept looks like; **zero** means the head does not respond to the concept vector at all. Eligibility differs by arm and is printed beside every estimate.

### 4.2 Retained v1 endpoint (§6.2) — reported, not deleted

A15 replaced the primary endpoint but kept this one, under its own name, because swapping a pre-registered estimand after seeing results is the larger threat. Its known biases are stated in the intervention manifest: the control is a *reinforcement* rather than a no-op, and it partially reproduces the treatment. A null from it is uninformative for most conditions.


## 5. Secondary endpoints

| # | endpoint | status | where |
|---|---|---|---|
| S-a | complete | complete | exchangeable single-concept contrast (A10)True |
| S-b | complete | complete | per-concept accuracy and macro F1 with the majority baselineTrue |
| S-c | complete | complete | guideline coverage per bankTrue |
| S-d | complete | complete | training-set concept correlation against the R3 thresholdTrue |
| S-e | complete | complete | per-concept masking and correction effects with nTrue |
| S-f | complete | complete | prefix-grouped 5-fold AUROCTrue |
| S-g | complete | complete | unfiltered re-report of the headline metricsTrue |
| S-h | complete | complete | C-Rule, oracle and C0 referencesTrue |
| S1 | complete | complete | prefix-clustered bootstrap (Session 6; distinct from S-f)True |
| — | complete | complete | the half A10 cannot supply: whether the head ignores a concept or only ignores concepts that are already rightTrue |

## 6. Sensitivity analyses

### 6.1 S-f — prefix-grouped 5-fold (Sec. 5.3)

Pool of 534 cases, 34 directory prefixes, grouping seed fixed at `20261012` before evaluation. No prefix spans a fold boundary; the script raises if one does.

| arm | primary 80-case split | S-f pooled out-of-fold (534) |
|---|---|---|
| `C0` | 0.7452 | 0.7682 |
| `C3` | 0.6972 | 0.7907 |

`C3 − C0` out of fold: -0.0304 [-0.0650, +0.0043].

**Read this carefully, because the pre-registered expectation did not hold.** Sec. 5.3 anticipated a *materially lower* grouped AUROC. Both arms rose instead. The two columns are not like-for-like — 534 pooled out-of-fold predictions against one 80-case split — so the rise is most plausibly the evaluation size, and **no claim is made that the prefix confound is absent**. What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both. The grouped analysis bounds the prefix confound, not patient clustering, because there is no patient identifier (PD-07) and none was fabricated.

### 6.2 S-g — unfiltered re-report (Sec. 6.4)

The filter removed 75 cases, of which 0 are melanoma.

| condition | concept accuracy, recovered (n=75) | majority baseline | concept accuracy, primary test (n=80) |
|---|---|---|---|
| `C1` | 0.6381 | 0.7048 | 0.7464 |
| `C3` | 0.5200 | 0.6533 | 0.6750 |
| `C4` | 0.6381 | 0.7048 | 0.7464 |

**This is the selection effect of PD-18, quantified.** Restoring the inconsistent cases drops concept accuracy for every arm below its primary-test value and, for `C1`/`C4`, **below the majority-class baseline** — on cases no model ever saw.

**The AUROC half of Sec. 6.4 could not be evaluated, and is reported as such.** All 75 recovered cases are benign, so an AUROC over them is undefined; and the whole unfiltered pool contains the 374 training cases, so scoring it in-sample inflates every arm. The pre-committed expectation therefore stands recorded and unanswered. The rejected variant and its measured values are published in `reports/prospective_v2/unfiltered.json` under `rejected_variants`, so the error is on the record rather than repeated quietly.

## 7. Explanation traces

- 80 of 80 traces audited, each recomputed over 40 checks; pass rate 1.0.
- **Model reproduction: verified.** 80 of 80 cases reproduce the stored model outputs bit for bit. Had this failed, the stored traces would not have been produced by the model they name and nothing else about them would be trustworthy.
- **Mutation coverage**: the pre-audit 12-check suite detected 40 of 349 displayed-field mutations; the current 40-check suite detected 349 of 349.
- A suite that cannot fail is evidence of nothing. The earlier "20/20 automated checks pass" was twelve weak checks, not evidence of trace accuracy.
- **The manual accuracy audit is still unperformed.** H5's second clause — that each concept really maps to the criterion it cites — is a human judgement and is the only route to closing it.

## 8. Verdicts

| | item | verdict | effect | 95% CI | n |
|---|---|---|---|---|---|
| | **H1** | `not_testable_under_the_original_protocol` | — | — | — |
| | **H2** | `not_identifiable` | — | — | — |
| | **H3** | `confirmed` | +0.2816 | [+0.1622, +0.4042] | 55 |
| | **H4** | `confirmed` | -0.0034 | [-0.0489, +0.0377] | 80 |
| | **H5** | `inconclusive_due_to_insufficient_precision` | — | — | — |
| | **RQ1** | `inconclusive_due_to_insufficient_precision` | -0.0477 | [-0.1190, +0.0107] | 80 |
| | **RQ2** | `not_identifiable` | — | — | — |
| | **RQ3** | `confirmed` | +0.2816 | [+0.1622, +0.4042] | 55 |
| | **RQ4** | `confirmed` | -0.0034 | [-0.0489, +0.0377] | 80 |
| | **RQ5** | `not_confirmed` | — | — | — |

4 of 10 verdicts are `confirmed` (H3, H4, RQ3, RQ4). Nothing was forced to a positive result; the three interventions found in this study were all reported at full strength.

## 9. What this run does not reproduce

- **The agent stage.** The pinned backend is not deterministic at temperature 0 (A12): 8 identical prompts produced 5 distinct outcomes. `concepts/agent_cache.json` remains the only thing that reproduces `bank_v2.json`. The prospective run itself makes **zero** agent calls and is unaffected.
- **Neural AUROC to four decimals.** Not thread-deterministic on CPU.
- **`C-Rule` as a re-implementation.** It reads the dataset's `seven_point_score` field (PD-04).
- **Patient-level independence.** Unavailable; not inferred from the absence of an identifier.
- **Anything about clinical guidelines.** `H2 NOT IDENTIFIABLE` is a statement about this pipeline at this model scale, not about the guidelines.

