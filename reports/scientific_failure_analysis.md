# Scientific Failure Analysis

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 12 — scientific failure diagnosis, 2026-10-13
**Evidence base:** `reports/prospective_v2/`, `reports/adjudication_v2/`, `experiments/prospective_v2/`, `concepts/versions/`, `src/concept_cbm/`, `configs/`
**Status:** diagnostic only. No experiment was rerun, no threshold was tuned, no artifact was modified.
**Relationship to prior reports:** this document *contradicts* parts of `reports/final_research_verdict.md` and `reports/final_research_report.md`. Those documents are **not edited here**. The contradictions are recorded in §12 and are routed to the author for decision.

---

## 1. Executive summary

Five findings. Two of them are new, are not in any deviation register, and change the study's standing conclusion.

**F1 — Every preliminary finding reproduces exactly, and all four belong to a superseded run.**
All four quoted values were verified against the v1 artifacts to full precision. They are accurate statements *about the v1 run*. That run was computed on the mis-derived PD-02 case set and is formally superseded. The corrected re-run (`reports/prospective_v2/`) changes the numbers materially: C3 AUROC 0.6972 (not 0.719), C1 0.7002 (not 0.770), C0 0.7452 (not 0.750), C3 bank 3 concepts (not 2). **No preliminary finding is wrong; every one of them is out of date.** Any downstream reasoning built on them — including the framing of this session's brief — is reasoning about a run the project has already retired.

**F2 — The C2/C3 collapse was a genuine implementation defect. It is diagnosed and it is fixed.**
`src/concept_cbm/agent.py:356-404` uses a single prompt template. When `guideline=None`, the prompt still (i) enumerates all seven checklist criteria as a *closed candidate list*, (ii) instructs the agent to "cover the guideline's criteria", and (iii) ends with a worked example listing all seven names. The "unconstrained" arm therefore received the guideline's own criteria as its answer sheet. Both arms proposed the same five concepts in different order (`experiments/manifest.json:84-120`), and the deterministic R2 rule pruned both to the same two. **This is an implementation defect, not an ineffective intervention and not insufficient evidence.** In v2 the conditions were redesigned (`configs/conditions/`, three differing factors, machine-checked prompt hashes), and C2 now produces an **empty bank** and is reported `unevaluable`. The defect is resolved. The contrast it was meant to support is now permanently non-identifiable (§4.3).

**F3 — BLOCKER. The current headline conclusion rests on two quantities that are not measurements of what they claim to measure.**
`reports/final_research_verdict.md:85` reports *"Agent worse by 0.0714"* on concept accuracy and states the difference is *"measured, direct, and not attributable to imprecision."* I re-derived it from the frozen checkpoints. On the three concepts C3 and C1 share, **their per-case concept predictions are bit-identical on all 80 test cases.** The repository's own pre-registered overlap-restricted estimator, `metrics.paired_concept_accuracy`, returns **0.0, se 0.0, p = 1.0** on that same comparison. The −0.0714 is the arithmetic mean of the four concepts R2 removed (**0.800**) minus the three it kept (**0.675**) — and R2 removed exactly the four highest-accuracy concepts, so the drop is mechanically guaranteed. It is not an imprecision problem. It is a **non-estimand**: the macro-mean over a different column subset of a dense annotation matrix. The estimator designed to remove this artifact exists, was run on v1 (where it returned 0.0, se 0.0), and **was never run on the corrected split** — `pipeline.py:113` is its only call site and the v2 path omits it.

The second pillar, "guideline coverage worse by 0.571", is weaker still: `guideline_coverage` computes `covered / 7`, the denominator is derived from the concept schema, and C3's seed bank **is** C1's bank. Coverage is therefore identically `bank_size / 7` (verified for every bank in the repository) and cannot distinguish a curated bank from a subset of the bank it was curated from.

**F4 — BLOCKER. A published paired comparison is computed on misaligned label/prediction vectors, and its sign is wrong.**
`scripts/run_grouped_sensitivity.py:224` passes `oof["C3"]` and `oof["C0"]` — accumulated in **fold order** — against `y_pool`, which line 217 sorted into **pool-row order**. Line 218 reorders correctly for the pooled AUROCs; line 224 does not. The artifact contradicts itself: `pooled_out_of_fold_auroc` reports C3 **0.790726** *ahead of* C0 **0.768151**, while `comparison.mean_diff` reports **−0.0304** (C3 behind). Three documents propagate the claim that "the contrast is stable" under re-partitioning. **The sign is not stable.** This defect appears in no deviation register (PD-01…PD-56). The independent audit re-ran the buggy code and confirmed it reproduces — a guard that confirms the bug is not a guard.

**F5 — Comparability passes; the faithfulness experiment is the weakest surviving component.**
Splits, encoder, PCA, training budget, tuning procedure, seed count and leakage controls all verify clean on the corrected split. Test-split leverage in v1 was real (representative seed nominated by test AUROC) and is corrected in v2. The faithfulness endpoint has a defensible core argument — the v1 control was genuinely invalid, and "inconclusive" was correctly *not* read as "no effect" — but the replacement endpoint carries its own defects (§8), and the live results table still displays the endpoint the study itself declares invalid, unlabelled, next to a contradictory value in `reports/interventions_v2/`.

**Consequence for the standing conclusion.** `reports/final_research_verdict.md` reaches "the proposal's aim is not supported" on three legs: concept accuracy (F3, non-estimand), guideline coverage (F3, identically `bank_size/7`), and classification AUROC (genuinely inconclusive). Remove the first two and what remains is: *the guideline-conditioning contrast is not identifiable on this dataset, and the classification contrasts are inconclusive.* That is a **narrower and more defensible** statement than "the agent bank was falsified". It points to Option 3 in §10.

---

## 2. Scope, method, and what this document is not

**Method.** Read-only inspection of code, configuration, preregistration, logs and stored artifacts; independent re-derivation of headline numbers from frozen checkpoints and cached features; cross-checking of prose claims against the machine-readable artifacts they cite. Where a sub-finding required computation it was reproduced from cached data, not taken on trust.

**This document does not:**
- rerun any experiment or train any model;
- alter any threshold, seed, split, or condition;
- overwrite, supersede or silently replace any historical artifact;
- use the locked test set to select anything;
- claim that the study's hypothesis is supported, or that it has been refuted, where the evidence does not decide.

**The distinction that governs everything below.** Three of the four preliminary findings concern the *superseded v1 run*. The current standing conclusion concerns the *corrected run*. Conflating them is the single most common error available in this repository, and it is the one this document is written to prevent. Findings are labelled:

- **[FACT]** — verified against an artifact or by re-derivation in this session.
- **[FACT-v1]** — verified, but describes the superseded run.
- **[HYPOTHESIS]** — consistent with the evidence, not established by it.

---

## 3. Task 1 — Evidence verification

| # | Preliminary finding | Verdict | Verified value | Source |
|---|---|---|---|---|
| 1 | C3 retained 2 of 7 concepts and 2 of 7 guideline criteria | **[FACT-v1] reproduced exactly** | `bank_size` 2, `criteria_total` 7, `criteria_covered` 2, `coverage` 0.2857 | `reports/guideline_coverage_and_redundancy.json:130-137`; `reports/primary_comparisons.json:68-71`; `reports/results_test.csv:7` |
| 2 | C3 concept accuracy ≈ 0.563 vs ≈ 0.676 for C1 | **[FACT-v1] reproduced exactly** | 0.5632911 / 0.6763110 (full precision) | `reports/results_test.csv:7`, `:5`; `reports/concept_quality.csv:2-12` |
| 3 | C3 AUROC ≈ 0.719; C1 ≈ 0.770; C0 ≈ 0.750 | **[FACT-v1] reproduced exactly** | 0.719298 / 0.769537 / 0.7504 | `reports/adjudication/reproduction.csv:15-17`; `reports/feasibility_gate.json:9` |
| 4 | C2 and C3 produced identical two-concept banks | **[FACT-v1] reproduced as to membership, imprecise as to wording** | Same two IDs, **reversed order** (`["dots_and_globules","pigment_network"]` vs `["pigment_network","dots_and_globules"]`). There is no per-condition bank file; both are keys in one `concepts/versions/bank_v1.json`. | `concepts/versions/bank_v1.json:11-18`; `reports/primary_comparisons.json:12-16`; `concepts/historical/MANIFEST.json:24` |
| 5 | Faithfulness comparisons inconclusive, CIs spanning zero | **[FACT-v1] reproduced, and the interpretation is correct** | v1 endpoint excludes zero in 2/10 conditions; all 10 below their own MDE | `reports/faithfulness_design_audit.md:15-20` |
| 6 | The 0.02 noninferiority margin was withdrawn | **[FACT-v1] reproduced** | `feasibility_gate.json:31-32`; registered `POST-HOC` (PD-11) | `reports/feasibility_gate.json` |
| 7 | Pruning "may have" have removed useful concepts | **[FACT] confirmed and strengthened — this is now measured** | 3 of the 4 concepts R2 removed beat their own majority baseline on the held-out test split | `reports/prospective_v2/concept_quality.csv`; see §7 |
| 8 | Small validation sample may have made selection unstable | **[FACT] confirmed quantitatively** | n=80 ⇒ gain granularity 1/80 = 0.0125; threshold 0.01 ⇒ R2 reduces to a **one-case margin**; median bootstrap SD 0.0575 = **5.75×** the threshold; 5 of 7 decisions unresolved | `reports/pruning_audit.json:53-169` |

### 3.1 Corrections to the brief

| Item | Correction |
|---|---|
| "identical banks" | Identical **as sets**, not as ordered lists. Immaterial to any model: concept heads are fitted per column and the label head consumes the concatenated probability vector, so a permutation cannot change a prediction. Verified by re-derivation. |
| "unverifiable" items | Nothing in the brief is unverifiable. All eight claims trace to a named artifact. |
| Omissions | The brief does not state that the v1 run is **superseded**. This is the most consequential fact in the document and it changes how every finding must be read. |
| `experiments/manifest_v3.json` | **Not evidence for any claim.** Different date, different model (`ornith-1.5:9b`), `boot_n` 1000 vs 2000, a 6-concept bank missing `dots_and_globules`, and a `PROCEED` decision the later gate reverses. |

---

## 4. Task 2 — Concept-bank collapse

### 4.1 Was a real language model involved?

**[FACT] Yes.** 53 recorded HTTP calls to a local Ollama server (`local/qwen2.5:3b`, digest `357c53fb…`) in `concepts/provenance/calls_v2.jsonl`. The 11 C2 calls carry 11 distinct `response_sha256` values with visibly different authored concept names; the 10 C3 calls include a real revision (`streaks: revise` with replacement definition text). Concept *text* is never string-interpolated.

**[FACT] What *is* a literal:** the guideline (`agent.py:119-135`, rewritten to disk on every run by `load_guideline`, `agent.py:195-200`), the unconstrained task description (`agent.py:1196-1202`), the post-hoc projection vocabulary (`schema.py:79-92`, explicitly never shown to a model), and the 7 concept records that define C1 and seed C3 (`schema.py:222-314`). The guideline defect is real and is carried as PD-03; it is not the cause of the collapse.

### 4.2 Root cause of the v1 collapse

**[FACT] A prompt-template defect.** `agent.py:356-404` is one template. With `guideline=None` it still emits:

```
Candidate concepts, each annotated in the dataset:
{rows}                      # always all seven criteria

Select the concepts that belong in the bank, aiming for the SMALLEST set that still covers
the guideline's criteria. ...

HARD RULE: the "select" and "reject" lists together must contain every one of these names
exactly once, no more and no fewer:
{names}

Worked example listing all seven names:
{"select": {names}, "reject": []}
```

The unconstrained arm was handed the guideline's own criteria as a closed candidate list and a worked answer key. Verbatim reproduction: `reports/agent_workflow_audit_prompt_v1.txt:26-57`.

**[FACT] The cached responses confirm the mechanism.** `concepts/agent_cache.json` holds two propose responses containing the **same five concepts in different order**: `["dots_and_globules","pigment_network","streaks","pigmentation","regression_structures"]` (C2) and `["pigment_network","streaks","pigmentation","regression_structures","dots_and_globules"]` (C3). R2 then removed the same three from both (`concepts/versions/bank_v1.json:26-30`). The identical output is the *consequence*, not a coincidence.

**[FACT] Ruled out by inspection:**
- *Determinism forcing identity* — no seed reaches the backend (`agent.py:1114-1120`, `seed: None` for Ollama). The backend is measurably nondeterministic at temperature 0: no arm met the reproducibility bar (`determinism_claim_permitted: false`).
- *Caching collapsing the arms* — the cache key is `sha256(backend + model + prompt)` (`agent.py:825-828`), so it cannot merge arms whose prompts differ. In v2 the four arm prompts hash to four distinct values, each verified byte-for-byte against the call log.
- *A hidden 2-concept cap* — no `max_concepts` or truncation exists anywhere. The only budget is a **range**, `[3, 9]`.
- *Semantic dedup collapsing distinct concepts* — `claimed` is a set, each schema concept is claimable once; unmatched concepts are rejected, never force-matched (66 of 69 C2-authored concepts were rejected this way).
- *Serialization losing the distinction* — both arms are written to distinct keys in one file (`conditions.py:825-831`); the bank-version hash collision that *detects* the identity is intentional.

### 4.3 Status after the fix

| Run | C2 | C3 | Identical? |
|---|---|---|---|
| v1 | 2 concepts | 2 concepts (reversed) | **yes** |
| v2 | `[]` — `unevaluable` | 3 concepts | no |
| v3 / prospective_v2 | `[]` — `unevaluable` | 3 concepts | no |

**[FACT] The residual identity is different and already documented:** `C3 ≡ X1` (bank id `58581346485a9d79` for both), with X2 set-equal. `comparisons.json` records this as `not_identifiable` with the correct reason.

**[FACT] The v2 repair introduced a second, permanent problem.** C2 prunes to nothing. The unconstrained arm authored concepts, but only `pigmentation` mapped to an annotated counterpart above the R2 threshold (gain −0.0500), so the arm has no evaluable bank. The intended C2-vs-C3 contrast is **now permanently non-identifiable on this dataset** — not merely unmeasured. This is a data-and-design outcome, not a coding error, and no repair to the pipeline can restore it. PD-05 records it as blocking.

**[FACT] A v1-faithfulness artifact of the same cause.** Despite identical banks and identical AUROC, `faithfulness_paired` differs between C2 (0.022) and C3 (0.0167) in `reports/results_test.csv:6-7`, while `primary_comparisons.json:103-106` reports the classification difference as exactly 0.0. Per-concept intervention values agree only to ~1e-16. The cause is float non-determinism amplified through bootstrap resampling. Undocumented in v1; the concept-intervention table still has no identity guard (`report.py:253-283`, unlike `confirmatory.py:462-474`).

---

## 5. Task 3 — Concept quality and guideline coverage

**This section contradicts the study's current headline conclusion. The contradiction is stated plainly and the existing documents are left untouched for the author to reconcile.**

### 5.1 What `concept_accuracy` computes

**[FACT]** `metrics.py:410-439` computes `concept_accuracy = np.mean([per-concept accuracy])` — an **unweighted macro-mean over the bank's own concepts**.

**[FACT] The value is bank-independent per concept.** Concept heads are fitted one per column (`models.py:84-93`): head *j* is a function of `(features, labels_j)` and nothing else. I re-derived per-case predictions for all five linear arms from the frozen checkpoints in `experiments/prospective_v2/checkpoints/`:

```
C1: k=7  macro concept accuracy = 0.7464285714
C3: k=3  macro concept accuracy = 0.6750000000
C4: k=7  macro concept accuracy = 0.7464285714
X1: k=3  macro concept accuracy = 0.6750000000
X2: k=3  macro concept accuracy = 0.6750000000

=== shared-concept identity: C1 vs C3, same 80 test cases ===
  pigment_network       predictions bit-identical: True   acc C1=0.6250   acc C3=0.6250
  dots_and_globules     predictions bit-identical: True   acc C1=0.5500   acc C3=0.5500
  blue_whitish_veil     predictions bit-identical: True   acc C1=0.8500   acc C3=0.8500
```

### 5.2 The −0.0714 is forced by composition

```
macro contrast as published      C3 − C1 = −0.0714285714

pre-registered overlap-restricted estimator, applied to prospective_v2:
  C3 vs C1 : PairedDifference(mean=0.0, std_error=0.0, ci_low=0.0, ci_high=0.0, p=1.0)
  C3 vs C4 : PairedDifference(mean=0.0, std_error=0.0, ci_low=0.0, ci_high=0.0, p=1.0)

concepts R2 removed, measured on the same 80 cases:
  streaks 0.725 | pigmentation 0.7625 | regression_structures 0.800 | vascular_structures 0.9125
  mean of removed = 0.800      mean of retained = 0.675
```

R2 removed **exactly the four highest-accuracy concepts**. Any bank containing only the three lowest-accuracy concepts must score below the seven-concept mean. The published deficit is that arithmetic, nothing else. It is **deterministic**, not stochastic — so "not attributable to imprecision" is true of the wrong quantity, and the quantity that *is* attributable to imprecision (the AUROC contrast) is the one the verdict treats as inconclusive.

**[FACT] The correct estimator was built, pre-registered, and run on v1 — but never on v2.** `metrics.paired_concept_accuracy` is documented in its own docstring as the fix for exactly this ("the two conditions usually predict over different concept sets, so the comparison is made where they overlap"). On v1 it returned `mean_diff 0.0, se 0.0` (`reports/primary_comparisons.json:19-32`). Its only call site is `pipeline.py:113`, inside the **v1** code path. `experiments/prospective_v2/comparisons.json` contains **no concept-accuracy contrast at all** — only five AUROC contrasts. The `concept_accuracy` column in `results_test.csv` (C1/C4 0.7464, C3/X1/X2 0.675) is the unnormalized macro-mean.

**[FACT] A latent defect in the estimator itself.** The shape guard at `metrics.py:487-491` runs *before* the overlap reindexing, so passing two differently-sized banks raises `ValueError` rather than reindexing. `pipeline.py` therefore reindexes itself before calling. The function's documented no-overlap branch is unreachable through its own API. Tests pass because `tests/test_metrics_stats.py` always supplies pre-aligned arrays.

### 5.3 The baseline-adjusted statistic reverses the sign

**[FACT]** `accuracy_minus_majority` in `reports/concept_quality.csv`:

| run | C1 | C3 |
|---|---|---|
| v1 (n=79) | +0.0814 | **+0.2278** |
| v2 (n=80, true test-label majority) | +0.0750 | **+0.1000** |

On the statistic the repository already computes and that corrects for concept difficulty, the smaller bank looks **better**. Both estimates are unadjusted for multiplicity over seven concepts, so neither is a finding — but they demonstrate that the direction of the macro-mean is not robust to the estimator chosen.

**[FACT] The v1 `majority_accuracy` column was not a neutral baseline.** It is the accuracy of always predicting **the model's own modal train prediction** (`experiments.py:249-252`), a self-consistency statistic, and it is blank for every `*_nn` arm. Three of seven concepts are reported worse than it. v2 fixed this to the true test-label majority (`run_confirmatory.py:207-209`); on that basis **five of seven concepts beat their baseline** and two tie it exactly.

### 5.4 Annotation quality — what the data does and does not support

**[FACT] The annotation matrix is dense.** 1011 rows × 7 concept columns, **0 missing cells** (7,077 cells verified). All seven concepts are scored on the identical case set, so the "different case subsets per concept" failure mode does not apply. Measured directly from `data/Derm7pt/release_v0/meta/meta.csv`.

**[FACT] Missing-label handling does not fabricate negatives here.** `data.py:129-131` maps a missing value to level 0 ("absent"), but this branch is **unreachable**: `assert_no_missing_concepts` (`data.py:166-194`) runs before encoding and raises, with an error message that names the exact hazard. **No missing annotation is treated as a negative label anywhere in the run, because none exists.** One acknowledged gap: the guard tests `isna()`, `"nan"` and `""` but not clinician-typed sentinels (`"?"`, `"n/a"`, `"unknown"`, `"-"`), none of which occur in the released rows (`reports/annotation_eligibility.md:85-99`).

**[FACT] Two concepts lose information by encoding choice, not by dataset defect:**
- `pigmentation` — `diffuse` vs `localized` is a real axis (265 vs 40 irregular) with no counterpart in the published criterion; collapsed into one level.
- `vascular_structures` — 8 recorded morphologies; "atypical" is not self-defining and was resolved by residual analysis against the dataset's own `seven_point_score` (`schema.py:300-303`). **The `dotted`/`linear irregular` restriction that determines level 2 is absent from the guideline the agent reads.**

**[FACT] Guideline coverage is `bank_size / 7` and carries no independent information.** `schema.py:356-362` enforces a strict 1:1 concept↔criterion bijection and `report.py:302` derives the denominator from the schema. Verified for every bank: C1 7/7 = 1.000, C2 0/7 = 0.000, C3 3/7 = 0.4286, C4 7/7 = 1.000, X1/X2 3/7 = 0.4286. Reading coverage "together with bank_size" — as `guideline_coverage_and_redundancy.json:90-94` advises — collapses the two to one number.

**[FACT] C3's seed bank is C1's bank.** `bank_v2.json → unpruned_banks.C3 == banks.C1`. The agent accepted or revised all seven; the agent's contribution to C3's composition is **zero**, and the bank that reaches evaluation is the seed bank minus whatever the deterministic R2 rule removed (`reports/concept_bank_comparison.md:89-96, 224-229`). The guideline-conditioned arm is compared against the guideline's own hand-written content, restricted to a subset of it.

**[FACT] No clinical validity is established anywhere.** `human_review.status = not_performed` for every condition; the generation report states in each block that *"LLM self-review is not clinical validation and no expert-validated clinical correctness is claimed."* The study's own audits conclude:
- every concept metric describes **internally-consistent cases only** (`dataset_audit.md:180-183`); concept accuracy falls from 0.7464/0.6750 to 0.6381/0.5200 on the unfiltered re-report;
- a **prefix-only** classifier reaches 0.7625 accuracy / 0.7037 AUROC on this split, with **80/80** test cases sharing a prefix with train; the effective sample size is smaller than the case count (`dataset_audit.md:251-278`);
- no patient identifier exists, so lesion-level intervals may understate uncertainty (PD-07, open);
- no localization claim is supported: no lesion masks, no attribute-level region annotations.

**[FACT]** The dataset annotations establish **coverage and availability**. They do not establish clinical validity, and this document does not claim they do.

---

## 6. Task 5 — Classification comparability

Verified by re-deriving all seven corrected-run AUROCs from `experiments/prospective_v2/checkpoints/` (C0 0.7452, C1/C4 0.7002, C3/X1/X2 0.6972, oracle 0.9416).

| Dimension | Verdict | Evidence |
|---|---|---|
| Same splits | **PASS** | One manifest, one seed. Feature-cache labels bitwise equal to the split manifest; cache digest matches `split_digest(test case_nums)`. Verified. |
| Same encoder / PCA | **PASS** | One bundle built once (`confirmatory.py:101-102`); PCA on train only, `random_state=0`. Not persisted, but deterministically reproducible — my refit reproduced every AUROC exactly. |
| Same training budget | **PASS** | Identical code path for all `*_nn`; `best_epoch` ∈ [21,43] across 50 seed-runs, i.e. early stopping working, not unequal budgets. |
| Same tuning grid / procedure | **PASS with caveats** | Grid `[0.01,0.1,1.0,10.0]`, validation-only selection, re-verified independently. Caveats below. |
| Same seeds | **PASS on v2** | 10 seeds for every `*_nn`; linear arms are **deterministic and seedless**, not "1 seed" (`C1.npz` and `C4.npz` are byte-identical). |
| Leakage controls | **PASS on v2** | Pruning, tuning and representative-seed nomination all consume train+valid only. |
| Inconsistency filter | **PASS** | Applied once, before stratification, identically for all conditions. |

### 6.1 Real comparability defects

**D-1 — the declared tuning-budget invariant is false as written.** `configs/prospective_v2.json:70` asserts *"no condition may tune a quantity another condition does not."* Each bottleneck tunes **two** quantities (`C_concept`, `C_label`); C0 tunes **one**; the neural arms tune **none**. The bias favours the bottlenecks, so the headline negative (C3 − C0 = −0.0477) is conservative — the confound does not rescue the finding. The invariant still does not hold.

**D-2 — the grid is too narrow; every selection lands on the boundary.** C0's validation log-loss is monotone in C (0.4625 → 0.6607 → 1.4923 → 2.5012), so `C=0.01` is the grid edge. Every bottleneck likewise selects `C_concept = 0.01`, the edge. No condition has an identified interior optimum; the tuning step is effectively "pick the strongest regularisation offered". Symmetric, so comparability holds — but the tuned hyperparameter is not really tuned.

**D-3 — `C4` *is* `C1`.** `sha256(C1.npz) == sha256(C4.npz)`. C4 declares `prune: false`; the agent accepted all seven; so C4's unpruned bank equals the schema equals C1's bank. Consequently `H4 C3 vs C4` and `C3 vs C1` are **the same contrast** — `comparisons.json` reports both as −0.0034, [−0.0489, +0.0377], p 0.895. `comparability_audit.md:98` lists H4's differing factor as `prune` only, which is empirically true, but the report never states that the unpruned arm collapsed onto the fixed bank. **H4 therefore cannot speak to the guideline-conditioned editor at all**: its unpruned comparator is indistinguishable from the hand-written baseline.

**D-4 — H4 is untested on the neural arms.** `C3_nn` 0.7231 vs `C4_nn` 0.7391 is in the table but in no test. The seed-level Wilcoxon covers only `(C1_nn, C3_nn)` and `(X1_nn, C3_nn)` — 2 of 6 declared banks.

**D-5 — the faithfulness endpoint is not comparable across bank sizes.** Eligibility is condition-dependent, so reported contrasts average over different case subsets: A15 eligible n ranges 52–73; A10 eligible n ranges 19–61. The 7-concept and 3-concept arms are averaged over different n. Disclosed as PD-37 but not framed as a comparability caveat on the classification audit.

**D-6 — the prefix confound is real but not differential.** I re-measured it: 80/80 test cases share a prefix with train; prefix-only accuracy 0.7625, AUROC 0.7037. Prefix η² on each arm's score is 0.583–0.600 against **0.589 for the label itself** — indistinguishable. Within the 26 informative-prefix cases AUROC rises to 0.933 for every arm; within the 54 mixed-prefix cases to 0.605–0.673. The ordering `C0 > bottlenecks` is preserved in both strata, so the confound compresses the headline result rather than manufacturing it. The caution that *does* bind: a classifier given only the directory name matches the concept bottlenecks. **Documentation defect:** three inconsistent figures circulate for one fact — 0.8210 / 0.8218 and 79/79 / 80/80 across ≥8 files. PD-08 carries stale values.

**D-7 — BLOCKER. The S-f paired comparison is misaligned; the sign is wrong.**
```
scripts/run_grouped_sensitivity.py
216:  order = np.argsort(np.asarray(oof_index))
217:  y_pool = y_all[np.asarray(oof_index)[order]]            # pool-row order
218:  pooled = {arm: auc(y_pool, np.asarray(oof[arm])[order])}   # correctly reordered
224:  paired = confmod_paired(oof["C3"], oof["C0"], y_pool, ...)   # oof NOT reordered
```
`oof` accumulates in **fold order**. Line 224 pairs mismatched vectors. The artifact self-contradicts:

| quantity | artifact |
|---|---|
| `pooled_out_of_fold_auroc.C3` | **0.790726** |
| `pooled_out_of_fold_auroc.C0` | **0.768151** |
| `comparison.mean_diff` | **−0.0304** [−0.0650, +0.0043] |

Correctly aligned, the paired point estimate is **+0.0226** [−0.0081, +0.0546]. Both intervals span zero, so *"S-f does not resolve C3 vs C0"* survives — but the point estimate, its direction, and the propagated prose claim do not. `prospective_experiment_report.md:106`, `final_research_report.md:385-387` and `protocol_deviation_register.md:606` all state the contrast is stable across re-partitioning. It is not. **Unregistered.**

---

## 7. Task 4 — Pruning

### 7.1 Rules and pre-registration status

**[FACT]** `PRUNING_RULES` (`agent.py:576-580`): R1 modal share ≥ 0.98; R2 validation accuracy gain ≤ 0.01; R3 |correlation| ≥ 0.90. All three match `configs/preregistration.md:162-164`. Verified across all 30 commits: the thresholds have **never** been altered. R1 and R3 have never fired (max modal share 0.8182; max correlation 0.2777). **R2 accounts for 100% of pruning decisions.**

**[FACT] One post-hoc rule-semantics change exists and is documented:** amendment A6 (`preregistration.md:286-290`) made R3 prune only the lower-priority member of a duplicate pair. Same day as the run, classified `corrective`, and verifiably inert here.

**[FACT] The pre-registration file is committed after the run it claims to precede.** `preregistration.md` first appears in `2066a9e` alongside 12 amendments citing audit findings from that run. The repository makes this timing criticism of PD-11 (`preregistration_v2.md:82-85`) but never of §9.

### 7.2 Per-concept decisions (corrected split, n_valid = 80)

| Concept | validation gain | Decision | Test-split accuracy | vs majority baseline | R2 was right? |
|---|---|---|---|---|---|
| `pigment_network` | +0.0625 | kept | 0.6250 | +0.1750 | yes |
| `dots_and_globules` | +0.1875 | kept | 0.5500 | +0.1250 | yes |
| `blue_whitish_veil` | +0.0625 | kept | 0.8500 | **0.0000** | tie — kept on a positive validation gain |
| `streaks` | 0.0000 | **removed** | 0.7250 | **+0.0875** | **no** |
| `pigmentation` | −0.0500 | **removed** | 0.7625 | **+0.1125** | **no** |
| `regression_structures` | −0.1500 | **removed** | 0.8000 | **+0.0250** | **no** |
| `vascular_structures` | −0.0250 | **removed** | 0.9125 | 0.0000 | tie |

**[FACT] Three of four removals were of concepts that beat their own majority baseline on the held-out test split.** The preliminary finding "pruning may have removed useful concepts" is confirmed. The per-concept test-split deltas are themselves unresolvable at n=80 (MDE ≈ 0.157, larger than every delta), so this is a directional argument, not a significance claim.

**[FACT] The statistic operates an order of magnitude below its own resolution.** n=80 ⇒ every accuracy is a multiple of 1/80 = 0.0125, so `gain = k/80`. The threshold 0.01 falls strictly between k=0 and k=1:

> **R2 at n=80 is exactly: "prune unless the concept head beats the constant majority predictor on at least ONE of the 80 validation cases."**

Median bootstrap SD is 0.0575 — **5.75× the threshold**. Minimum detectable effect is 0.10–0.18, **10–18× the threshold**. `streaks` was decided on the difference between one case and zero, against a median of 11.4 discordant cases. `P(true gain = 0.03 measured as ≤ 0.01)` is 31–39% per concept; **0.93–0.96 across seven**. The existing bootstrap reports 5 of 7 decisions unresolved.

**[FACT] The reported bootstrap is a lower bound on the true selection variance.** `audit_pruning.py:106-109` fits the head once on train and holds it fixed, so refitting variance is excluded. The "5 of 7 unresolved" figure is conservative in the direction that flatters the rule.

### 7.3 The estimator constant that moves the bank — highest-severity pruning finding

**[FACT]** `validation_accuracy_gain` hard-codes `c: float = 1.0` (`agent.py:998`). Nothing in the pre-registration, in `curate_bank`, `compute_pruning_inputs`, `apply_pruning_rules`, or in any test specifies or justifies it. Meanwhile `models.tune_concept_c` selects `C_concept` on validation and — I reproduced it exactly — **rejects C=1.0 by a factor of ~4 in mean validation concept log-loss**:

| bank | C=0.01 | C=0.1 | C=1.0 | C=10.0 | tuned |
|---|---|---|---|---|---|
| C1/C4 (7 concepts) | **0.8590** | 1.5180 | 3.5625 | 6.4957 | **0.01** |
| C3/X1/X2 (3 concepts) | **0.9661** | 1.7471 | 4.2297 | 7.2980 | **0.01** |

**R2 screens concepts with a model the procedure itself would never deploy.** Re-running R2 at the tuned C:

| concept | as shipped (C=1.0) | at C=0.01 |
|---|---|---|
| `streaks` | 0.0000 → pruned | **+0.0500 → kept** |
| `pigmentation` | −0.0500 pruned | 0.0000 pruned |
| `regression_structures` | −0.1500 pruned | −0.0250 pruned |
| `vascular_structures` | −0.0250 pruned | −0.0375 pruned |
| pruned count | **4/7** | **3/7** |

Bank composition is **not invariant to an unspecified, untuned constant**: coverage moves 0.429 → 0.571 and `streaks` returns. This is not "a threshold adjusted after seeing results" — the 0.01 threshold is honestly pre-registered. It is a quantity that was **never controlled at all**, with a demonstrated effect on the reported bank.

### 7.4 Validation-set reuse and ordering

**[FACT] No test leakage.** Pruning uses train+valid; the corrected run asserts the frozen bank id (`run_confirmatory.py:75-79`).

**[FACT] The same 80 validation cases serve four decisions:** R2 pruning (7 calls), `C_concept` tuning, `C_label` tuning, and neural `best_epoch` + representative-seed nomination. There is no nested or cross-fitted scheme. No multiplicity correction is applied to pruning, because R2's calls are treated as a *selection rule* rather than tests. This is defensible, but it means the pruned bank's own validation performance is not estimable.

**[FACT] No strict circularity in ordering:** pruning runs strictly before hyperparameter selection (`pipeline.py:217-222` then `:292-300`; `run_evidence_package.py:56-92`). Three real couplings remain: shared validation cases; the bank determines the tuning space; and R2 thresholds a head the pipeline never trains (§7.3).

### 7.5 An unreconciled sign contradiction

**[FACT]** `audit_pruning.py:256-259` fits its own diagnostic head at **C=1.0, unswept**. Every number in `prospective_v2/concept_quality.csv` uses the **tuned** `C_concept = 0.01`. On the same 80 cases and the same features, `regression_structures` reads **−0.0875** in `pruning_audit.json:177` and **+0.0250** (`beats_majority_baseline: True`) in `concept_quality.csv:5`. `comparability_audit.md:131-153` concludes *"the concept is not predictive"* on the strength of the first and never reconciles the second. **Unregistered.**

### 7.6 Does selection instability get measured?

**[FACT] Partly.** R2's own bootstrap exists and is credible (`BOOTSTRAP_N=2000`, seed 20261011) and reports `resolved_by_resampling` per concept. Three gaps: R1/R3 stability is *claimed* in the docstring (`audit_pruning.py:13-16`) and *not computed* (`rule_stability` iterates only R2's output, `gains` is passed but unused); the bootstrap cannot see the C-sensitivity because it holds the head fixed; and train-split variation is never resampled. No test exercises `validation_accuracy_gain` on real data — `tests/test_schema_and_agent.py:197-241` feeds hand-written dicts and `tests/test_confirmatory_evaluation.py:142-156` pins only the constant and its ratio to the SD.

### 7.7 Consequences

| Condition | bank | coverage | classification AUROC |
|---|---|---|---|
| C1 / C4 | 7 | 7/7 = 1.000 | 0.7002 |
| C3 / X1 / X2 | 3 | 3/7 = 0.429 | 0.6972 |
| C2 | ∅ | 0/7 = 0.000 | unevaluable |

**[FACT]** Pruning bought a 7→3 compaction and a 1.000→0.429 coverage reduction at **−0.0034 AUROC, CI [−0.0489, +0.0377], p 0.895**. The interval is 0.0978 wide against a 0.02 margin — five times the margin — so no equivalence claim is licensed, and the adjudication correctly refuses one (`equivalence_check.outcome = "inconclusive_interval_too_wide"`). **[HYPOTHESIS]** The classification cost of pruning is small. Not established; the interval cannot exclude it.

**[FACT]** `reports/concept_bank_comparison.md:224-229` states the consequence plainly: *"R2 is doing most of the selecting … Pruned-bank contrasts between the agent arms therefore largely measure R2, not the agent."*

---

## 8. Task 6 — Faithfulness experiment

### 8.1 The correction intervention

**[FACT]** `faithfulness.py:99-120`. For every (row, concept) slot where `argmax` ≠ the ground-truth annotated level, overwrite that concept's 3-cell block with a hard one-hot at the **annotated** level. Verified strictly local: both heads are row-wise linear maps (`models.py:291-293`, `:313-328`), so editing row *r* cannot move any other row. Reproduced C1/C3 from the checkpoints and matched the manifest.

**[FACT] No circularity of the kind suspected.** The correction target is `true_levels`, never `predicted` (`faithfulness.py:118`). No self-agreement loop, no re-fitting, no metric computed on the intervened matrix other than the head output.

**[FACT] A different and real conditioning effect:** arm assignment is determined by test-set model error (`wrong = predicted != true`, `faithfulness.py:301`). The estimand is conditional on test-set model error — a quantity that did not exist when the endpoint was designed — and the pooled CI resamples cases without modelling that selection.

### 8.2 Controls

| Arm | Count-matched | Baseline-matched | Magnitude-matched | Concept pool |
|---|---|---|---|---|
| v1 `C_random_v1` | yes (per row, exact k) | yes | no — it *reinforces* the model's argmax (+0.0101/+0.0194) | no — 39–65% overlap with treatment |
| v2 `C2_decoy_control` | yes (1 = 1) | yes | **no** — decoy moves 12–14% further | no — disjoint by design |
| v1 masking | — | — | — | **no control at all** |

**[FACT] The v1 control's flaw is correctly diagnosed** by the repository itself: `faithfulness_design_audit.md:4` — *"the v1 control is invalid, not merely biased"* — on measured evidence (`expected_control_reproduces_treatment_fraction` 0.3883 / 0.5299 against `measured_control_noop_rate` 0.6089).

**[FACT] The v2 decoy control's magnitude mismatch is disclosed** (`manifest → arms_balanced: false`; L1 displacement 1.6172 corrective vs 1.8115 decoy for C3) and answered by a registered secondary arm, `displacement_matched_symmetry`, whose estimate matches the primary (+0.2712 vs +0.2816 for C3).

### 8.3 The endpoint is not standard faithfulness

**[FACT]** The contrast reduces algebraically to `mean over eligible cases of [BCE(y, p_after_decoy) − BCE(y, p_after_corrective)]`. The null is genuinely exact — I re-ran it with a concept-ignoring head and got 0.0 / 0.0 / contrast 0.0. It establishes: *perturbing the concept vector in the annotation-implied direction moves the target-class loss more than perturbing it away does, at an off-manifold input.* That is weaker than "the explanation is faithful" — there is no comprehensiveness or sufficiency test and no insertion/deletion on the classification score.

**[FACT] A semantics-free intervention reproduces part of the effect.** Writing a *correct* concept's own argmax as a one-hot (zero semantic change, L1 displacement 0.33):

| condition | A corrective | B decoy | **C sharpen-argmax** | A−B (headline) | **A−C** |
|---|---|---|---|---|---|
| C1 | +0.1059 | −0.0146 | **+0.0114** | +0.1205 | **+0.0944** |
| C3 | +0.1551 | −0.1249 | **+0.0398** | +0.2800 | **+0.1154** |

Roughly 14% (C3) of the primary contrast is attributable to off-manifold hardening alone. The registered `displacement_matched_symmetry` arm does **not** bound this — it matches the decoy to the treatment, not to a semantics-free write.

**[FACT] Pooled mechanistic quantities are misleading for the decoy arm.** The decoy's class-antisymmetric response is **+0.6124 on benign** and **−0.1690 on melanoma**; pooled over a 36/64 class split it reads **+0.3283 — positive**. Corrupting a correct concept *raises* the melanoma logit on average. Reporting `mean_logit_delta` as a single pooled number for this arm inverts its meaning.

**[FACT] `fraction_improved` and `directional_hit_rate` are the same number.** `loss_improvement > 0 ⟺ logit_delta · (2y−1) > 0` for BCE. The manifest shows 16 identical digits. SAP §8 item 4 promises three independent count families on loss, probability and logit; they are three copies of one statistic.

### 8.4 Statistical hygiene

| Defect | Evidence |
|---|---|
| Registered `bootstrap_seed: 0` never used; every interval uses `random_control_seed: 7`; the manifest records the unused parameter | `interventions_v2.json:146-148` vs `run_intervention_audit.py:129`, `:311` |
| `no_retraining: true` is **false** — `run_intervention_audit.py:151-159` re-fits everything, neural included, for all 10 seeds, on every run. The SAP claims frozen bottlenecks are "reloaded"; `load_checkpoint` is never called. 91–110 differing numeric fields per run pair. | `experiments/interventions_v2/reproducibility.json` |
| Displayed v1 decomposition does not reproduce the endpoint: `random` mean/CI over all 80 rows, `targeted`/endpoint over eligible only (+0.1051 vs 0.0779 for C1; +0.1100 vs 0.0551 for C3) | `faithfulness.py:1016-1018`, `:1133-1134`; reproduced |
| `p_raw: 0.0` re-emitted by `multiple_comparison_table` (rounding to 6 dp) — the exact defect the statistical report promises cannot recur | `metrics.py:583` |
| `v2_se` column contains the per-case SD, not a standard error | `faithfulness_v2.csv:1`; `metrics.py:306` |
| Primary "family of 2, fixed in advance" against **10 uncorrected** primary estimates | `interventions_v2.json:158-164` |
| Secondary family declared as 3, executed as 30 | `run_intervention_audit.py:247-256` |
| `reports/concept_interventions.csv`: **56 uncontrolled estimates**, per-cell n from 16 to 79, no CI/SE/p column, C2/C3 rows duplicated, masking arm uncontrolled | `concept_interventions.csv`; `report.py:253-283` |
| `fraction_improved` ≡ `directional_hit_rate` | §8.3 |
| MC variance of the 100 draws (sd 0.0030) outside every interval | measured |
| Two claims that an assertion exists, where `grep -n assert scripts/run_intervention_audit.py` returns one hit — inside the docstring | `faithfulness_design_audit.md:281-282`; `statistical_analysis_plan.md:155-156` |

**[FACT] Duplicate models reported as separate conditions.** I refit and verified bitwise identity: `{C1, C4}`, `{C3, X1, X2}`, `{C3_nn, X1_nn}`. Reported primary estimates: C1 and C4 both 0.1223 (correct); C3 and X1 both 0.2816 (correct); **C3 0.2816 vs X2 0.2687 — both wrong to report as separate estimates.** Measured across 15 draw seeds: paired gap mean 0.0004, sd 0.0073; the reported 0.0129 single-seed gap is Monte-Carlo noise on a bitwise identity. "10/10 conditions" is really ~6 distinct models.

**[FACT] The live table shows the endpoint the study declares invalid.** `report.py:205-209` still reads `faithfulness.paired_difference_true_minus_random`. `prospective_v2/results_test.csv` shows C3 `faithfulness_paired = 0.0551 [-0.0123, 0.1210]` with **no status label and no pointer to A15**, while `reports/interventions_v2/` shows **+0.2816**. Two live artifacts, opposite answers, one unlabelled.

**[FACT] The headline effect size is the family maximum.** `H3.effect = 0.2816` is C3's value — the largest of six distinct estimates — quoted alone with n = 55. X2 (same model) is 0.2687.

### 8.5 Is "nonsignificant" read correctly?

**[FACT] Yes, and this is the strongest reasoning in the study.** `adjudication_v2/hypothesis_detail.json → H3.v1_rows_invalid_not_null`: *"That is an invalid control, not a null finding."* The pipeline documents **why** the old null is uninformative — MDE 0.043–0.112 against estimates in −0.0085…+0.0779, and 39–65% control overlap — rather than asserting a null. **Preserve this verbatim.** No nonsignificant result in this document is interpreted as proof of no effect, including the AUROC contrasts in §9.

### 8.6 Over-claims in the faithfulness write-up

1. *"Predominantly an inadequate control design"* asserts the control was the **dominant** cause. A weak model–concept relationship and a biased control are **additive** explanations; the design cannot separate them.
2. *"The v1 endpoint's expected difference is near zero **by construction**"* — measured overlap is 38.8–65%, not 100%. The expected difference is *small*, not *identically zero*.
3. *"Prefix-cluster sensitivity (S1) agrees in every case, so the result does not depend on treating lesions as independent"* — S1 is ~2% different. A 28-cluster bootstrap over ~3 cases/cluster carries almost no information beyond case resampling; the statistical report says so itself. S1 is **uninformative, not confirmatory**.
4. `C2`/`C2_nn` are silently **absent** from `faithfulness_v2.csv`; the manifest's `unevaluable` list is empty while `statistical_analysis_plan.md:37-40` claims they are "reported unevaluable".

---

## 9. Task 7 — Ranked failure mechanisms

Confidence: **High** = verified by re-derivation or an artifact pair that cannot both be right. **Medium** = multiple consistent artifacts, no decisive test. **Low** = plausible, one line of evidence.

| # | Mechanism | Supporting evidence | Contradicting evidence | Conf. | Class | Diagnostic experiment | Expected observation if correct | Consequence if unresolved |
|---|---|---|---|---|---|---|---|---|
| **M1** | The 0.0714 concept-accuracy deficit is a **macro-mean composition artifact**, not a measurement of bank quality | Shared-concept predictions **bit-identical** on 80/80 cases (re-derived); `paired_concept_accuracy` = 0.0/se 0.0/p 1.0; R2 removed the 4 highest-accuracy concepts (0.800 vs 0.675); baseline-adjusted margin **reverses sign** | None found. The published claim is not defended anywhere | **High** | **Measurement** | Run `paired_concept_accuracy` on the frozen v2 checkpoints for C3-vs-C1, C3-vs-C4, C3-vs-X1. No new data, no new model | Returns exactly 0.0 with se 0.0 for every pair sharing concepts | The study's central negative conclusion rests on a non-estimand; the proposed mechanism is unrefuted |
| **M2** | The v1 C2/C3 collapse was a **prompt-template defect** that leaked the guideline into the "unconstrained" arm | `agent.py:356-404` emits the 7-criteria closed list and the worked example regardless of `guideline`; cached responses are the same 5 concepts reordered; prompt reproduced verbatim at `agent_workflow_audit_prompt_v1.txt:26-57` | None. Already documented in `agent_workflow_audit.md` §3–§4 | **High** | **Implementation** (already fixed) | Diff the four v2 arm prompts against `calls_v2.jsonl` hashes | Four distinct hashes, each matching; C2 arm shows no criterion names | Historical only — the defect is resolved in v2 |
| **M3** | **Guideline coverage is identically `bank_size/7`** and cannot separate a curated bank from a subset of itself | 1:1 bijection (`schema.py:356-362`); denominator from schema (`report.py:302`); verified for all 7 banks; C3's seed bank **is** C1's | None | **High** | **Measurement** | Drop `bank_size` and recompute coverage; check whether any two banks with equal size have equal coverage | Perfect equality for every bank pair of equal size | "Agent worse on coverage by 0.571" is a restatement of bank size |
| **M4** | R2 is **selection-unstable at n=80**: threshold 0.01 is one case, SD 0.0575, MDE 0.10–0.18 | `1/80 = 0.0125` granularity; 5/7 unresolved; P(true 0.03 pruned) 0.93–0.96; `streaks` decided on 1-vs-0 cases | Reported bootstrap is a **lower bound** (head fixed); the repo's own audit already says 5/7 unresolved | **High** | **Design / data (n)** | Nested or repeated random 80-case validation subsets; report P(concept pruned) | Concept set varies across subsets; `streaks` flips | Bank composition is unreproducible in principle at this n |
| **M5** | R2 thresholds a head at **unspecified C=1.0** that the pipeline's own tuning rejects (C=0.01, 4× lower log-loss) | `agent.py:998` default; `tune_concept_c` reproduced; at C=0.01 `streaks` survives, coverage 0.429→0.571 | C=1.0 is the sklearn default, i.e. an ordinary choice, not a tuned one | **High** | **Implementation / methodological** | Re-run R2 at `C_concept=0.01` and at the full grid; report the bank under each | Bank changes at C=0.01; coverage rises to 4/7 | Bank composition is a free parameter nobody controlled |
| **M6** | The S-f paired contrast is **misaligned**; the reported sign is wrong | `run_grouped_sensitivity.py:224` pairs fold-order `oof` with pool-order `y_pool`; artifact self-contradiction (C3 0.7907 > C0 0.7682 vs mean_diff −0.0304); aligned recomputation +0.0226 | None | **High** | **Implementation** | Re-run the paired bootstrap with `oof` reordered by `[order]` | `mean_diff` becomes positive, CI still spanning zero | A propagated stability claim is false in three documents |
| **M7** | **Pruned-bank contrasts measure R2, not the agent** | Agent accepted all 7 in the editing arm; bank = seed minus R2; stated at `concept_bank_comparison.md:224-229` | None | **High** | **Design** | Compare agent output *before* pruning across arms | Pruned contrasts ≈ 0; unpruned contrasts diverge | Every agent-arm conclusion is a pruning conclusion |
| **M8** | **C4 ≡ C1**, so H4 and "C3 vs C1" are one contrast and H4 cannot speak to the editor | `sha256(C1.npz) == sha256(C4.npz)`; both contrasts report −0.0034, p 0.895 | None | **High** | **Design** | Hash all eight linear checkpoints in a clean environment | 8/8 byte-identical on re-run; C1≡C4 and C3≡X1 | A "pruning" result is presented as evidence about guideline conditioning |
| **M9** | The v2 faithfulness endpoint is partly carried by an **off-manifold one-hot write**; a semantics-free sharpen-argmax reproduces ~14% (C3) | Read-only replication of the A/B contrast plus a semantics-free arm; displacement 1.61 vs 0.39 | A soft half-step retains ~70% of the effect, which is reassuring; the paired design and exact null are sound | **Medium** | **Measurement** | Register a semantics-free sharpen-argmax arm as a third control; pre-specify its δ_min | A−C substantially smaller than A−B, with C > 0 | H3/RQ3 is the study's only confirmed positive; if it is a sharpening artifact the positive collapses |
| **M10** | H3's headline effect is the **family maximum** reported without multiplicity, over ~6 models counted as 10 | C3 0.2816 is the max of six; X2's twin 0.2687 differs by Monte-Carlo noise (sd 0.0073); declared family of 2 vs 10 executed | Holm over 30 leaves the direction unchanged; the effect is large relative to its CI | **Medium** | **Statistical** | Holm or max-T across the ~6 *distinct* models | Direction survives; the point estimate shrinks toward the mean of six | Effect size overstates what the method supports |
| **M11** | The **prefix confound** inflates all AUROCs, and a directory-name-only classifier matches the bottlenecks | Prefix-only AUROC **0.7037** vs C1/C4 0.7002, C3 0.6972; 80/80 test overlap | η² on the prefix (0.583–0.600) equals that on the label (0.589); ordering preserved in both strata | **Medium** | **Data** | Grouped CV with the prefix fully withheld from every fold; and a lesion-level resampling interval | AUROCs fall substantially and compress toward each other | Reported AUROC gaps may be prefix-driven rather than concept-driven |
| **M12** | **Strategy-C filtering** measures concepts on internally-consistent cases only; the magnitudes do not transfer | Concept accuracy 0.7464/0.6750 → 0.6381/0.5200 unfiltered; ≥ half the positive class is in the boundary region | Option C is pre-registered as the analysis choice and disclosed (PD-18) | **Medium** | **Design / data** | Report every concept metric on the unfiltered pool alongside the filtered primary | Filtered metrics are systematically optimistic | Concept-quality magnitudes describe an easier population than the data |
| **M13** | The **guideline is a build artifact** of a Python string literal, contains agent instructions, and contains no criterion definitions | `agent.py:119-135`, `agent.py:195-200`; the file is byte-identical to `GUIDELINE_TEXT.strip()+"\n"`; the "CITATION UNVERIFIED" marker was still inside the conditioning text | Pinned, versioned, byte-stable and hash-recorded; both arms conditioned identically in v2 | **Medium** | **Data / methodological (PD-03)** | Promote to a structured extract from Argenziano 1998 with per-criterion definitions; re-derive `criterion_id` from it | Prompt hashes change; bank composition changes | The independent variable is defined but not documented; no external claim about it is supportable |
| **M14** | **R1/R3 stability is claimed but never computed**; `compute_pruning_inputs` fails open to pruning | `audit_pruning.py:13-16` vs `rule_stability` reading only R2's output; `agent.py:602` `.get(cid, 0.0)` silently removes unmeasured concepts | Vacuous in practice — R1/R3 never fire (max 0.8182 and 0.2777 vs 0.98/0.90); gains are computed for all ids on every committed run | **Low** | **Implementation** | Assert R1/R3 stability is computed; change `.get` to raise | Test fails today | Latent; a future dataset with a near-duplicate pair would be pruned unreportedly |
| **M15** | **v1 leakage** — representative seed nominated by test AUROC; the 0.02 margin withdrawn on a test-set measurement | `experiments.py:181-185`; PD-11 registered `POST-HOC` | Both are v1; v2 selects by median **validation** AUROC (`confirmatory.py:279`) and asserts the frozen bank id | **Low** (historical) | **Implementation (fixed)** | Already executed in v2 | Clean | Historical only |
| **M16** | **`regression_structures` sign contradiction** between the pruning audit and the results table | `pruning_audit.json:177` −0.0875 (C=1.0, unswept) vs `concept_quality.csv:5` +0.0250 (tuned C), same 80 cases; `comparability_audit.md:131-153` concludes from the first | Neither file flags the other | **Medium** | **Measurement** | Compute the per-concept margin under both heads on the same split | Signs differ; the tuned head — the one that produced the reported model — gives +0.0250 | An audit conclusion ("not predictive") rests on an estimator the study does not use |

### 9.1 Established facts vs open hypotheses

**Established (verified in this session by re-derivation, not by reading prose):**
- The −0.0714 deficit is a composition artifact; the overlap-restricted difference is exactly 0.0.
- Per-concept predictions are bit-identical across every linear arm sharing a concept.
- Guideline coverage equals `bank_size / 7` for every bank in the repository.
- R2's threshold reduces to a one-case margin at n = 80; the estimator constant C = 1.0 is unspecified and moves the bank.
- C4 is byte-identical to C1; C3 is byte-identical to X1; X2 is a permutation of C3.
- The S-f paired contrast is misaligned and its sign is wrong.
- `paired_concept_accuracy` is implemented and pre-registered but was never run on the corrected split.
- The split, encoder, training budget, seed count and leakage controls are comparable on the corrected run.

**Open hypotheses requiring test (do not report as findings):**
- That pruning's classification cost is genuinely negligible — the interval is five times the margin.
- That the H3 effect survives removal of the off-manifold write.
- That the AUROC ordering is concept-driven rather than prefix-driven.
- That R2 would have retained `streaks` on a larger validation set rather than by chance of the constant C.
- That the correct-split concept-accuracy contrast (M1) is exactly 0.0 rather than merely near-zero at a larger n. It is exactly 0.0 here *because* the predictions are bit-identical; that identity is itself a consequence of per-column-independent heads and may not hold for the neural arms at larger n.

---

## 10. Task 8 — Recommended next scientific decision

### **Recommendation: Option 3 — narrow or reformulate the research question.**

### 10.1 Why not Option 4 for the whole study

Option 4 would be correct for the *central claim* alone. H2/RQ2 is not identifiable in principle on this dataset: C2 prunes to an empty bank, C3 ≡ X1, the C2/C3 arms differ on three declared factors simultaneously, and the guideline is a code artifact rather than a documented clinical extract. No pipeline repair restores a contrast that has no second arm. **The central claim should be retired.**

But Option 4 applied to the entire study would discard two results that survive scrutiny and reproduce byte-for-byte: the pruning/compaction contrast (H4/RQ4, with its tolerance explicitly inconclusive) and the faithful-use contrast (H3/RQ3), whose design argument is sound even though its reported magnitude needs the §8 repairs. Throwing away reproducible work to obtain a cleaner negative is not a scientific decision; it is a presentational one.

### 10.2 The narrowed question

> **Given a fixed, fully annotated guideline-derived concept bank, does a validation-stability-driven selection rule that reduces the bank to a compact subset preserve lesion classification while lowering explanation-monitoring burden — and does the concept bottleneck consume concept evidence in the direction the annotations imply?**

Every element of this question is supported by an artifact that reproduces:
- the compaction contrast is measured (7→3, AUROC −0.0034, CI [−0.0489, +0.0377]) with its precision honestly stated;
- the annotation density (1011/1011, 0 missing) and the completeness of the criterion mapping are established facts;
- the prefix confound, the strategy-C boundary restriction, and the absence of clinician review are documented limitations with named remedies.

And every element is *not* supported by the current evidence: the guideline-conditioning contrast has no second arm; the coverage and concept-accuracy estimands do not survive correction; the S-f stability claim is sign-reversed.

### 10.3 The decision is evidential, not metric-driven

This recommendation is chosen **because the current claim is not identifiable**, not because it is likely to score better. Concretely:
- Option 1 (repair without changing the scientific definition) is **insufficient**: the defect is structural, not a bug. C2 has no bank. C3 ≡ X1. No repair creates a second arm.
- Option 2 (revise the method, document the change) is **premature and would consume the one remaining clean asset**: the frozen, digest-protected `prospective_v2` artifacts and the byte-reproducible checkpoints. Revising the selection rule now would require re-deriving banks and re-running, destroying the clean comparison base — and the current diagnostics (M4, M5) must complete first to specify what "repaired" would even mean.
- Option 3 preserves every artifact, requires no new data, and produces a claim the current evidence can carry.
- Option 4 for the whole study discards reproducible results to obtain a rhetorically cleaner negative.

### 10.4 What must happen before any new claim is made

These are **measurement corrections**, not methodological changes, and are required under Option 3 as well as any other:

1. Run `paired_concept_accuracy` on the frozen v2 checkpoints (M1). No new compute of consequence.
2. Correct the S-f paired comparison and withdraw the propagated stability claim (M6).
3. Retire "Agent worse by 0.0714" and "worse on coverage by 0.571" from the reader-facing conclusions, or restate them as composition facts.
4. Label the superseded v1 endpoint in `results_test.csv`, or remove the column (M10, §8.4).
5. Register M1, M2, M3, M6, M8, M9, M16 as deviations. They currently appear in no register.

### 10.5 Explicitly not recommended

Do **not** widen the negative. A stronger statement than "the guideline-conditioned contrast is not identifiable and the classification contrasts are inconclusive" is not supported once M1 and M3 are applied. Do not present H3 as a clean confirmation until the semantics-free control arm (M9) is registered and run. Do not re-tune R2's threshold or its C before M4 and M5 complete — doing so would convert a diagnosed instability into an outcome-selected parameter.

---

## 11. Unresolved questions

**Cannot be resolved by any experiment in this repository:**

1. **Clinician review of any concept bank.** `human_review.status = not_performed` for all six conditions. An automated harness establishes internal consistency and model reproduction; a trace that faithfully records a wrong model passes every check. Unblocked only by a human domain reviewer.
2. **Guideline provenance (PD-03).** The conditioning text is machine-written from a Python string literal. G-3/G-4 remain open. Not a documented clinical extract.
3. **Patient-level independence (PD-07).** No patient identifier exists. Every lesion-level interval in this study may understate uncertainty.
4. **The `location` metadata discrepancy.** `reports/annotation_eligibility.md:35` states the `location` column has 12 body sites; `meta.csv` has 9. Flagged in Session 7, still unedited.

**Resolvable but not yet done:**

5. Does the corrected concept-accuracy contrast equal 0.0 at larger n, or is bit-identity specific to linear heads at this n?
6. Would R2 retain `streaks` under any C in the tuning grid, or only under C=0.01?
7. Is the H3 effect robust to a semantics-free control (M9)?
8. Do the AUROC gaps survive a grouped CV that withholds the prefix entirely (M11)?
9. Is R1/R3 stability genuinely computed anywhere (§7.6, M14)?
10. Why does `regression_structures` change sign between the audit head and the results head (M16)?

**Cannot be established from the available evidence, stated explicitly:**

11. **Whether guideline conditioning helps or hurts.** No second arm exists. Not "inconclusive" — non-identifiable.
12. **Whether pruning's classification cost is negligible.** The interval is 0.0978 wide against a 0.02 margin. It cannot exclude the margin however it is centred.
13. **Whether the C1→C3 concept-accuracy deficit is a quality difference.** M1 shows it is not, on this split, with these estimators.

---

## 12. Conflicts with existing documents (recorded, not acted on)

Per the author's instruction, nothing was edited. These conflicts require the author's decision.

| # | Document | Statement | This analysis | Evidence |
|---|---|---|---|---|
| C-1 | `final_research_verdict.md:85` | "Agent worse by 0.0714 … measured, direct, and not attributable to imprecision" | **Withdraw.** Composition artifact; overlap-restricted difference is 0.0 (se 0.0) | §5.2; re-derivation from `checkpoints/` |
| C-2 | `final_research_verdict.md`, §3 | "Agent worse [on coverage] by 0.571" | **Withdraw as a quality claim.** Identically `bank_size/7`; C3's seed bank is C1's | §5.4 |
| C-3 | `prospective_experiment_report.md:106`; `final_research_report.md:385-387`; `protocol_deviation_register.md:606` | "What is stable under re-partitioning is the contrast: C3 trails C0 by a similar margin on both" | **False.** Sign flips under correct alignment | §6.1 D-7 |
| C-4 | `comparability_audit.md:131-153` | `regression_structures` is "artifact, not finding … not predictive" | **Contradicted** by `concept_quality.csv:5` on the same 80 cases under the tuned head | §7.5, M16 |
| C-5 | `results_test.csv` (`faithfulness_paired`) | C3 = 0.0551, unlabelled | Contradicts `reports/interventions_v2/` (+0.2816) in the same repository | §8.4 |
| C-6 | `comparability_audit.md:50` | "All 15 evaluable conditions" | 15 rows, **13** evaluable (C2/C2_nn unevaluable), **10** gated | §6 |
| C-7 | `dataset_audit.md:271` vs `comparability_audit.md:230` and 6 others | prefix accuracy 0.8210 / 0.8218; 79/79 vs **80/80** | Three inconsistent figures for one fact | §6.1 D-6 |
| C-8 | `configs/prospective_v2.json:70` | "no condition may tune a quantity another condition does not" | False as written (2 / 1 / 0) | §6.1 D-1 |
| C-9 | `faithfulness_design_audit.md:281-282`; `statistical_analysis_plan.md:155-156` | "the runner refuses to proceed if the two arms' eligible-row sets differ" | No such assertion exists; one `assert` hit, inside the docstring | §8.4 |
| C-10 | `interventions_v2` manifest | `no_retraining: true`; "frozen bottlenecks are reloaded" | False — the neural arms are retrained every run | §8.4 |

---

## 13. Recommended diagnostic experiments

Ordered by information gained per unit of compute. **D1–D3 require no new data and no new model.**

**D1 — Recompute the overlap-restricted concept contrast on the frozen v2 checkpoints.** *No new compute.* Re-run `metrics.paired_concept_accuracy` for C3-vs-C1, C3-vs-C4, C3-vs-X1, C3-vs-X2. **Prediction if M1 is correct:** exactly 0.0, se 0.0, p 1.0 for every pair with concept overlap, because the predictions are bit-identical. **Cost:** minutes. **Resolves:** M1, C-1, and whether the corrected split needs any concept-accuracy claim at all.

**D2 — Correct the S-f paired comparison and re-derive the interval.** Re-run with `oof[arm][order]`. **Prediction if M6 is correct:** `mean_diff` becomes positive (≈ +0.0226), CI still spanning zero, and the three propagated stability sentences become false. **Cost:** one grouped-sensitivity re-run. **Resolves:** M6, C-3. Do not reuse the existing interval in any document until this completes.

**D3 — Recompute the R2 bank across the tuning grid.** Re-run `validation_accuracy_gain` at C ∈ {0.01, 0.1, 1.0, 10.0} on the cached features; report the pruned bank and coverage under each. **Prediction if M5 is correct:** `streaks` survives at C = 0.01 and is removed at C = 1.0; coverage moves 0.429 ↔ 0.571. **Cost:** seconds — the heads are already fitted by `tune_concept_c`. **Resolves:** M5, and quantifies how much of the reported bank is a free parameter.

**D4 — Nested selection stability for R2.** Repeated 80-case validation subsets (or nested CV) over the full pool; report P(concept retained) and the modal bank. **Prediction if M4 is correct:** the bank varies across subsets; `streaks` and `blue_whitish_veil` are the unstable members. **Cost:** one day. **Resolves:** M4, and establishes whether a 3-concept bank is even reproducible at this n.

**D5 — Semantics-free control arm for the faithfulness endpoint.** Register `sharpen-argmax` as a third arm (write a correct concept's own argmax as a one-hot) with a pre-specified δ_min, before any further faithfulness analysis. **Prediction if M9 is correct:** A−C is substantially smaller than A−B while C > 0. **Cost:** one day, no new data. **Resolves:** M9 — the single highest-leverage test for the study's only confirmed positive.

**D6 — Prefix-withheld grouped CV.** Grouped CV where the prefix is withheld from every fold, plus lesion-level resampling intervals. **Prediction if M11 is correct:** AUROCs fall and compress toward each other; the C0-vs-bottleneck ordering weakens. **Cost:** two days. **Resolves:** M11, and bounds PD-08 with a number rather than a disclosure.

**D7 — Per-concept margin under both heads.** Compute each concept's margin against its majority baseline under the tuned `C_concept` and under the audit's C=1.0, on the same split. **Prediction if M16 is correct:** `regression_structures` flips sign (−0.0875 → +0.0250). **Cost:** seconds. **Resolves:** M16, C-4.

**D8 — Structured guideline extract (requires a domain reviewer).** Promote the guideline to a per-criterion structured extract from Argenziano et al. 1998 with the vascular-atypia rule included. **Prediction:** prompt hashes change and bank composition changes. **Cost:** unbounded — human-gated. **Resolves:** M13, PD-03, G-3/G-4.

**Not recommended:** re-tuning R2's threshold, raising or lowering the C constant, or changing the analysis population to chase a different bank. Each would convert a diagnosed instability into an outcome-selected parameter.

---

## 14. Reproduction

Commands executed read-only in this session:

```
git status --short ; git log --oneline
.venv/bin/python -m pytest tests/ -q                      # 574 passed in 22.35s
# independent re-derivation of the corrected run:
#   rebuild projected features from data/features/{train,valid,test}_*.npz
#   models.fit_projection(train X) -> z
#   confirmatory.load_checkpoint(experiments/prospective_v2/checkpoints, cond)
#   reconstruct concept probabilities; experiments.argmax_levels
#   -> macro concept accuracy per arm; bitwise identity per shared concept
#   -> metrics.paired_concept_accuracy on the shared concepts
```

Checkpoints were read and applied; no model was refitted, no split was regenerated, no threshold was applied to any selection. `experiments/prospective_v2/checkpoints/` and `concepts/historical/` were not modified.

**Repository state on entry:** tree at `21d444e` with 37 files staged from prior sessions (a Session-9/10 deliverable set), plus the checkpoint supersession move into `checkpoints_superseded/`. No unstaged modifications. Session 12 made **no changes** other than adding this file.

---

## 15. Session status

| Task | Status |
|---|---|
| 1 — Verify the evidence | **COMPLETE.** All 8 preliminary findings traced to named artifacts; 3 confirmed and strengthened beyond the brief; 0 unverifiable; all 8 superseded-but-accurate. |
| 2 — Diagnose collapse | **COMPLETE.** Implementation defect, diagnosed and fixed. Contrast permanently non-identifiable. |
| 3 — Concept quality / coverage | **COMPLETE.** Two non-estimands identified; contradicts the current headline conclusion. |
| 4 — Pruning | **COMPLETE.** Reconstructed; instability quantified; unspecified estimator constant identified as the highest-severity pruning finding. |
| 5 — Comparability | **COMPLETE.** Passes on 7 dimensions; 7 defects found, 1 blocker-grade and unregistered. |
| 6 — Faithfulness | **COMPLETE.** Correct v1 reading preserved; 11 defects in the replacement endpoint. |
| 7 — Ranked mechanisms | **COMPLETE.** 16 mechanisms; facts separated from hypotheses. |
| 8 — Recommendation | **COMPLETE.** Option 3, justified on identifiability grounds. |

**Overall: PARTIAL.**

Complete as a diagnosis. Partial as a resolution: four conflicts (C-1 to C-4) require the author to amend reader-facing documents, and 10 diagnostic experiments remain — of which D1–D3 and D7 are near-free, and D8 is gated on a human domain reviewer. Four questions (§11.11–13) cannot be answered with the current evidence and are recorded as such rather than resolved.