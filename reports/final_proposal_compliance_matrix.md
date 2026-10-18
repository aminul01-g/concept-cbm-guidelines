# Final Proposal Compliance Matrix

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Source proposal:** `Final_Research_Proposal_Guideline_Conditioned_CBM.md` §2 (Aim, O1–O7,
RQ1–RQ5, H1–H5)
**Adjudicated verdict bundle:** `reports/adjudication_v2/` (generated from the final
`prospective_v2` run; the narrative and analysis pointers in this bundle all resolve)
**Session:** 9 — proposal compliance and claim correction, 2026-10-13

---

## 0. How to read this document

### 0.1 The two axes, kept apart throughout

Every row below carries **two** verdicts, because they answer different questions and the
study's outcome depends on keeping them apart:

| Axis | Question | Source of truth |
|---|---|---|
| **Implementation** | Was the thing specified by the proposal actually built? | Code, logs, artifacts, tests |
| **Scientific support** | Does the evidence support the claim the element makes? | The adjudicated estimand, interval, and null |

An element can be fully implemented and scientifically unsupported. That combination is the
normal case here and is not a failure of the implementation — it is the answer.

### 0.2 Status vocabulary

| Status | Meaning |
|---|---|
| `met` | Built as specified, and the specification was met. |
| `met_weak_sense` | Built, but the qualifier in the objective's wording is not fully satisfied. |
| `partial` | Built; one named component is incomplete or mis-recorded. |
| `confirmed` | Tested with a pre-specified estimand; the interval excludes the null in the stated direction. |
| `not_confirmed` | Tested; the evidence does not support the claim. |
| `inconclusive_precision` | Tested; the interval is too wide to distinguish the claim from the null. Not a negative result and not a positive one. Canonical bundle string: `inconclusive_due_to_insufficient_precision`. |
| `not_identifiable` | The design cannot estimate the element's contrast. No amount of analysis of this data fixes it. |
| `not_testable_original_protocol` | The element's test was withdrawn or never specified. It was never tested, so it was never met, never failed, and was never shown. Canonical bundle string: `not_testable_under_the_original_protocol`. |

The short forms in the left column are this document's own vocabulary. The **canonical** strings —
the six in `adjudication.VERDICT_CATEGORIES`, enforced by `validate_verdicts` and emitted into
`reports/adjudication_v2/` — are the two after the arrow above. Join on those, not on the short
forms. All other rows map identically.

### 0.3 What is deliberately *not* changed here

`reports/proposal_compliance_audit.md` is a frozen historical audit written before remediation
(Session 7, 2026-10-10). Its verdicts — RQ3 "Null", H5 "Met", RQ5 "Yes", H3 "Tested — null",
RQ2 "No" — are **superseded** and are left exactly as written. This document does not rewrite
it; it supersedes it. The same applies to `reports/research_recovery_baseline.md` and the
Session-0–7 tables inside `README.md`, which are labelled rather than altered.

No historical preregistration or result record was modified in producing this matrix.
Verified in `reports/deviation_and_limitation_register.md` §7.

### 0.4 Headline

**Implementation: complete.** All seven objectives were built. All 15 pipeline stages
succeeded. 568 tests pass. A clean-environment reproduction matches 7/7 checkpoints and 8/8
linear conditions byte for byte.

**Scientific support: partial, and mostly negative.** Four of ten hypotheses and research
questions are confirmed. Three are non-identifiable or untestable. Two are inconclusive. One is
not confirmed.

**The proposal's aim is not supported.** The aim asked whether the agent-edited bank "improves
concept quality, guideline coverage, and measured faithfulness without unacceptable loss of
classification performance." On the corrected case set the agent-edited bank is *inferior* to
the fixed bank on every dimension measured, and its comparative value against the unconstrained
arm is not identifiable. The aim's answer is **no**, or more precisely **not answerable with
this pipeline** — and both halves of that sentence are reported.

---

## 1. Objectives (§2.2)

### O1 — Structured, guideline-referenced concept schema

| Field | Content |
|---|---|
| **Exact requirement** | "Define a structured, guideline-referenced concept schema for the selected lesion-imaging task." |
| **Required evidence** | A schema type with declared fields; each concept bound to a guideline criterion; validation that rejects malformed concepts before training. |
| **Historical status** | Implemented. `schema.py` defines a ten-field record; `ConceptRecord.validate()` enforces §6.2, including the rule that an unannotated concept may not declare a supervised accuracy. F1 found the encoder's vascular mapping disagreed with the dataset on 53/1010 cases (`dotted` encoded level 1, credited +2). |
| **Prospective status** | Schema unchanged. F1 corrected under amendment A2; the feature cache key was extended with an encoding digest. Reconstruction of the published seven-point score from encoded levels now agrees with the dataset field on 1010/1010. |
| **Artifacts** | `src/concept_cbm/schema.py`; A2 in `configs/preregistration.md` §13; `reports/dataset_audit.md` §2; `tests/test_splits_and_encoding.py` |
| **Remaining limitation** | **PD-03.** The "guideline" is a code artifact. `agent.load_guideline` *writes* `configs/guidelines/derm7pt_seven_point.md` from a `GUIDELINE_TEXT` literal on every run, so hand edits are silently reverted. The file carries criterion **names** only — no criterion definitions — and the atypical-vascular rule that determines concept level 2 is absent from it entirely. The variable is byte-stable and reproducible; it is not *documented*. |
| **Implementation verdict** | `met_weak_sense` |
| **Justification** | The schema exists and is enforced. But "guideline-referenced" is satisfied in the weak sense that each concept names a guideline criterion, not the strong sense that the criterion's definition is present and machine-usable. The distinction matters: it is the reason the guideline-conditioning variable cannot be independently audited against a clinical document. |

### O2 — Logged LLM-agent workflow with all five actions

| Field | Content |
|---|---|
| **Exact requirement** | "Implement a logged LLM-agent workflow that proposes, accepts, revises, rejects, and prunes concepts using explicit rules." |
| **Required evidence** | An edit log carrying one row per action, attributable to a specific prompt or configuration, with no fabricated entries; a reconciliation of logged calls against declared draws. |
| **Historical status** | All five actions declared. **F4: `revise` was fabricated** — it recorded a decision that never happened, with no LLM call and no content change. The v1 log could not distinguish the two arms at all (PD-26: all 13 rows carried the SHA-256 of the guideline file rather than of a prompt, and no rows existed for the `C2` arm). Schema failures destroyed their own evidence by popping the cache entry on validation failure (PD-27). |
| **Prospective status** | Repaired. `revise` removed from the log under A5 rather than left as a no-op. The Appendix B v2 schema (`EDIT_LOG_FIELDS_V2`) keys every row to its prompt, seed, decoding configuration and input-bank version. Every call — including those that failed validation — is written to `concepts/provenance/calls_v2.jsonl` with `validation_status`, `validation_error` and attempt number. Cross-check in `hypothesis_verdicts.json` confirms **every declared draw has a draw-level record**: C1 1/1, C2 10/10, C3 10/10, C4 10/10, X1 10/10, X2 10/10. |
| **Artifacts** | `src/concept_cbm/agent.py`; `concepts/provenance/calls_v2.jsonl`; `concepts/edits_v2.jsonl`; `configs/preregistration.md` §13 A5; `reports/agent_workflow_audit.md`; `reports/adjudication_v2/hypothesis_verdicts.json` → `cross_check` |
| **Remaining limitation** | **PD-28 (measured).** Pruning rule R2 removes 4 of the 7 annotated concepts on the committed split. Pruned-bank contrasts between agent arms therefore largely measure R2 rather than the agent. **PD-16.** The agent stage is not bit-reproducible on a fresh cache — A11's determinism premise was falsified by A12, where 8 identical prompts at temperature 0 gave 5 distinct outcomes. `concepts/agent_cache.json` is the sole anchor making the committed banks reproducible. |
| **Implementation verdict** | `met` |
| **Justification** | The workflow is built, every action is genuinely exercised, every call is logged with its validation outcome, and the log reconciles against the declared draws. The workflow is auditable. What is *not* established is that the agent is what determined the reported bank — the pruning rules are, by measurement. That is an attribution limit, not a logging limit. |

### O3 — Train comparable CBMs under three bank regimes

| Field | Content |
|---|---|
| **Exact requirement** | "Train comparable CBMs using fixed guideline-written, unconstrained LLM-generated, and guideline-conditioned agent-edited concept banks." |
| **Required evidence** | A trained model per regime, all on the same backbone, features, splits, and evaluation protocol; a shared evaluation order gate. |
| **Historical status** | C1 (fixed), C2 (unconstrained), C3 (agent-edited) trained — but the v1 `C2` was guideline-derived by construction (PD-22): withholding the guideline *text* still left the seven criteria in the candidate list, in the instruction, and in the worked example. The label misdescribed what was measured. |
| **Prospective status** | All arms retrained under A13–A14. Final set: `C0` black-box, `C1` fixed, `C2` unconstrained, `C3` agent-edited, `C4` prune-only, plus attribution arms `X1` (edit, no guideline) and `X2` (author, with guideline), plus `C-Rule` and `oracle` beyond §6.5 (PD-19), plus neural `_nn` variants. Shared evaluation order gate passed: all conditions scored on the same 80 test cases, `test_case_sha` `[1, 14, 99, 105, 122]`, zero offenders. |
| **Artifacts** | `src/concept_cbm/experiments.py`; `reports/prospective_v2/results_test.csv`; `reports/prospective_v2/comparisons.json` → `shared_evaluation_order_gate`; `reports/experiment_run_manifest.json` |
| **Remaining limitation** | **PD-23.** C3 and C2 differ on **three** declared factors — `guideline_supplied`, `generation_mode`, and `seed_bank` — so their contrast estimates a joint effect and may not be described as *the effect of guideline conditioning*. **C2 has no evaluable bank** under the corrected case set: it prunes to zero concepts, so no downstream quantity is computable for it at all. Neural conditions are not bit-reproducible (91–110 differing fields between runs), so their AUROCs are a range for the procedure rather than a measurement. |
| **Implementation verdict** | `met` |
| **Justification** | Every regime in the proposal was trained, on a shared protocol, with a verified shared evaluation order. The word "comparable" is satisfied in the sense that matters for execution (same backbone, features, splits, gate) and *not* in the sense the proposal probably intended, which was that the three arms differ only in bank-generation regime. |

### O4 — Evaluate using only available labels and annotations

| Field | Content |
|---|---|
| **Exact requirement** | "Evaluate classification performance and concept quality using only the labels and annotations actually available in each dataset." |
| **Required evidence** | An enforcement point that raises before encoding on any missing annotation; an availability census derived from the data rather than asserted. |
| **Historical status** | `data.assert_no_missing_concepts` raises on missing labels before encoding, satisfying §6.3's prohibition on silently treating absent annotation as a negative. |
| **Prospective status** | Unchanged, and backed by a census: all 7 criteria available, **0 of 7077 cells missing**, no other concept annotations exist in Derm7pt. The census drove the §5.4 inconsistency gate (A1). |
| **Artifacts** | `reports/annotation_eligibility.md` §2; `configs/preregistration.md` §13 A1; `reports/dataset_audit.md` |
| **Remaining limitation** | **PD-24 (structural).** Derm7pt's only concept annotations are the seven-point checklist columns. Every evaluable bank on this dataset is therefore a subset of the guideline's own criteria, whatever the agent is told. "Unconstrained" can only ever mean *unconstrained in its selection*, never in its *vocabulary*. This is not repairable by prompt engineering and it is the root cause of RQ2/H2's non-identifiability. |
| **Implementation verdict** | `met` |
| **Justification** | Fully met. The enforcement point exists and the availability census is measured from the data. The limitation this exposes is a property of the dataset, not a failure of the objective. |

### O5 — Faithfulness via masking and ground-truth correction vs matched random controls

| Field | Content |
|---|---|
| **Exact requirement** | "Test concept faithfulness through masking and ground-truth correction, compared with matched random-intervention controls." |
| **Required evidence** | Both intervention types executed; a control that measures the same intervention as the treatment; the pre-registered endpoint retained and reported; the endpoint's own power and bias characterised. |
| **Historical status** | All three arms implemented. **F5 (High):** the random-intervention control was confounded — it was a no-op whenever it happened to land on a concept the model already predicted correctly, and `control_noop_rate` was 0.5837. On the v1 split the endpoint was **+0.0411**, of which ≈**69%** was supplied by a component the treatment does not share. The endpoint was therefore invalid, not null: **0 of 10** conditions excluded zero after Holm correction. |
| **Prospective status** | The v1 `targeted − random` endpoint is **still computed and still reported**, labelled `retained_historical`; no v1 number was deleted, suppressed, or relabelled. A10 added an exchangeable single-concept contrast as a **secondary**. A15, written **pre-evaluation**, replaced the **primary** with a corrective-vs-decoy symmetry contrast: treatment = correct one uniformly-drawn concept the model got wrong; control = corrupt one uniformly-drawn concept the model got right. Both arms apply exactly one intervention with uniform selection, so contrast = 0 iff the head does not respond to the concept vector at all. |
| **Artifacts** | `configs/interventions_v2.json`; `reports/interventions_v2/faithfulness_v2.csv`; `configs/preregistration_v2.md` §10.2 A15; `reports/faithfulness_design_audit.md`; `reports/statistical_analysis_report.md` |
| **Remaining limitation** | Three, all disclosed. (i) A15's design pilot ran on the superseded v1 split and had already reported +0.158, so the design choice saw outcome data. (ii) **A15 §6:** interventions write a **hard one-hot** into a head trained on **soft** distributions (mean max-probability 0.806, mean L1 displacement 0.749), so every intervention is off-manifold. Recorded as a measured limitation with a displacement-matched robustness arm; **not fixed**. (iii) Eligibility is sharply bank-dependent: 0.8375 at seven concepts, 0.688 at three. |
| **Implementation verdict** | `met` (by revision, fully disclosed) |
| **Justification** | The objective's components — masking, correction, matched random controls — were all built and all still reported. The control was redesigned once, pre-evaluated, with the superseded endpoint retained rather than replaced silently. This is the one place where the record shows a pre-registered estimand being changed, and the change is documented at the level of a protocol amendment with the reason stated. |

### O6 — Explanation trace with concepts, evidence, references, contributions

| Field | Content |
|---|---|
| **Exact requirement** | "Produce an explanation trace containing predicted concepts, available localized evidence, guideline references, and the model's concept-to-output contribution." |
| **Required evidence** | A per-case trace carrying all four elements; unavailable elements marked unavailable with a reason rather than fabricated; each displayed quantity recomputable from the trained head. |
| **Historical status** | Trace implemented with 7 elements. Localization recorded as unavailable rather than fabricated — Derm7pt has no lesion masks and no attribute-level region annotations (PD-20). The original harness ran 12 checks; mutation testing later showed it detected only **11.5%** (40/349) of single-field display mutations, missing 17 of 19 mutation types. The original "20/20 pass" was twelve weak checks passing, not evidence of accuracy. |
| **Prospective status** | Harness replaced: **12 → 40 checks, 100% mutation detection (349/349)**. 80/80 traces audited, pass rate 1.0. A refit bottleneck reproduces every stored probability, logit, concept level, confidence and per-concept contribution **bit for bit**. Guideline references present. |
| **Artifacts** | `src/concept_cbm/explain.py`; `reports/prospective_v2/explanation_traces.jsonl` (80 records); `reports/explanation_trace_audit.md`; `reports/localization_evaluation.md`; `reports/prospective_v2/explanation_trace_audit.json` |
| **Remaining limitation** | **Localization is incomplete, not merely absent.** `reports/localization_evaluation.md` grades **O6 item 4 INCOMPLETE**: lesion localization is `unavailable`, attribute localization is `incomplete`. Both are recorded with their own reasons in all 80 traces. The structural reason is that the backbone emits a pooled 2048-d vector with no spatial tensor and no hooks, so there is nothing to attribute to. §6.6 requires lesion-level and attribute-level localization to be distinguished; conflating them is the specific failure §6.6 names, so the distinction is preserved in the record even though both levels are empty. No spatial metric — IoU, pointing accuracy, region overlap — is reported, and none can be. |
| **Implementation verdict** | `partial` |
| **Justification** | Three of the four required elements are complete and verified to recompute bit for bit. The fourth, localized image evidence, is incomplete for a structural reason that the record states rather than papers over. **This is a partial objective, not a complete one**, and the study's own acceptance gate grades it that way. |

### O7 — Release reproducible artifacts

| Field | Content |
|---|---|
| **Exact requirement** | "Release reproducible code, configurations, concept-bank versions, edit logs, and split manifests, subject to dataset licensing restrictions." |
| **Required evidence** | Each named artifact class present on disk; a clean-environment reproduction that re-derives results from the committed inputs; a run ledger that fails the run if a protected namespace changes. |
| **Historical status** | Partial. `reports/reproducibility.md` and a clean-environment rerun were both missing (F8). The documented data command produced the wrong directory layout: the archive's root entry is `release_v0/`, so `unzip -d data/` produced `data/release_v0/` while the loader reads `data/Derm7pt/release_v0/` (PD-36). It survived seven sessions because the working copy had been created correctly by hand. |
| **Prospective status** | All present. 15/15 pipeline stages succeed. 568 tests. Two pre-registered analyses that had never been executed (S-f, S-g) were run under A16. Clean-environment reproduction: **7/7 linear checkpoints byte-identical**, **8/8 linear conditions byte-identical row for row**, all 23 frozen protocol inputs identical, 8/8 package versions identical. The ledger digests the historical and prospective namespaces before and after every stage and fails the run if either changes. |
| **Artifacts** | `src/`, `configs/`, `concepts/versions/`, `concepts/edits_v2.jsonl`, `concepts/provenance/calls_v2.jsonl`, `data/manifests/`, `environment.lock`, `reports/experiment_run_manifest.json`, `reports/reproducibility.md` Parts A–B, `reports/reproducibility_prospective.md` |
| **Remaining limitation** | Dataset licensing restricts redistribution; the manifest carries the restriction and the study observes it. The agent stage is not reproducible from the prompt alone (PD-16), so the committed `agent_cache.json` is load-bearing for bank reproduction. One documentation-level defect remains open: the Session-6 adjudication bundle in `reports/adjudication/` carries 10 dangling analysis pointers (see `reports/deviation_and_limitation_register.md` PD-41), though the operative bundle `reports/adjudication_v2/` is clean. |
| **Implementation verdict** | `met` |
| **Justification** | Every named artifact class is present, versioned, and the pipeline reproduces from committed inputs in a clean environment. The open item is a stale pointer in a superseded bundle, not a missing artifact. |

---

## 2. Research questions (§2.3)

### RQ1 — Can the agent-edited bank classify close to the black box?

| Field | Content |
|---|---|
| **Exact requirement** | "Can a guideline-conditioned, agent-edited concept bank support lesion classification with AUROC close to a black-box classifier using the same image representation?" |
| **Required evidence** | A paired difference between the agent-edited bottleneck and the black-box probe on the same frozen test set, with an interval; and a stated meaning for "close to". |
| **Historical status** | −0.117 AUROC, 95% CI [−0.233, +0.002], n=91, on the mis-derived v1 case set. |
| **Prospective status** | **C3 − C0 = −0.0477**, 95% CI **[−0.1190, +0.0107]**, SE 0.0325, 2000 resamples, p = 0.126, **n = 80**. Black-box 0.7452; bottleneck 0.6972. The interval spans zero, so the two are not distinguished at n=80. |
| **Artifacts** | `reports/prospective_v2/comparisons.json` → `"H1 C3 vs C0 (classification, descriptive)"`; `reports/adjudication_v2/rq_verdicts.json` → `RQ1` |
| **Remaining limitation** | Two, and the second is decisive. (i) "Close to" was never given a margin, so the question as written has no falsifiable form; the interval is simply too wide to support any closeness claim. (ii) **Every bottleneck trails the dataset's own seven-point score by 0.2052** (0.9443 vs 0.7391) — a gap far outside any interval computed here, and one that does not depend on this study's precision at all. |
| **Scientific verdict** | `inconclusive_precision` |
| **Justification** | The interval includes zero and is too wide to exclude a clinically meaningful shortfall, so the honest verdict is imprecision, not a yes and not a no. It would be wrong to report this as "the bottleneck matches the black box" and equally wrong to report it as "the bottleneck is worse". The 0.2052 gap to the published rule is a separate and much firmer fact. |

### RQ2 — Does the agent-edited bank improve concept quality, coverage, or redundancy?

| Field | Content |
|---|---|
| **Exact requirement** | "Does the agent-edited bank improve concept-level performance, guideline-criterion coverage, or redundancy compared with a fixed guideline-written bank and an unconstrained LLM-generated bank?" |
| **Required evidence** | A pre-registered contrast isolating the agent-edited bank against each comparator, on concept-level performance, coverage, and redundancy, each computed for a bank that exists. |
| **Historical status** | Coverage was computed against the schema rather than per bank; the concept-level difference was never tested (F3). The first run's `C2` and `C3` converged on the same two concepts, so the contrast carried zero information. |
| **Prospective status** | **Not identifiable, and the prospective run did not resolve it.** Two independent reasons. (i) **Confounding:** C3 vs C2 differ on three declared factors (`guideline_supplied`, `generation_mode`, `seed_bank`), so the contrast estimates their joint effect (PD-23). (ii) **C2 has no bank.** Its committed bank is empty — 66 of 69 authored concepts had no annotated counterpart in Derm7pt and cannot be supervised at all; the 3 that resolved all failed pruning rule R2. With no concept vector there is no concept vector to train a bottleneck on, so **no downstream quantity is computable for C2 at all**. The two attribution arms each isolate one factor: `X1` vs `C3` is **unavailable** (the two conditions use the identical bank, so the difference is identically zero by construction — an identity, not a result), and `X2` vs `C2` is **not available** (C2 empty). |
| **What is established instead** | Two narrower findings, both real and both correctly scoped. **(a) The guideline effect on authored output is confirmed:** `X2` (guideline) vs `C2` (no guideline) yields **+6.0 annotated concepts per draw** (mean 6.30 vs 0.30), 10 of 10 paired draws favour the guideline, Wilcoxon signed-rank p = **0.00195**, sign test p = **0.00195**, both agreeing at α = 0.05. **(b) The coverage disjunct on genuinely distinct banks is supported:** guideline conditioning raises covered criteria from 2/7 to 3/7 (0.286 → 0.429) while mean absolute redundancy rises from 0.0334 to 0.1338 — both below the full seven-concept bank's 0.1095. |
| **Artifacts** | `reports/adjudication_v2/rq_verdicts.json` → `RQ2.detail`; `reports/prospective_v2/comparisons.json` → `declared_not_identifiable`, `unevaluable`, `coverage_by_bank`; `reports/concept_bank_comparison.md`; `reports/adjudication_v2/seed_resolution.json` |
| **Remaining limitation** | The guideline changes **what the agent authors**. Whether that produces a bank that **classifies** better is a different question and this design cannot answer it. And finding (a) is **seed-level**: seeds resample the *training procedure*, not the case set. It bounds whether the procedure reproduces; it cannot bound how the model would perform on new lesions. That caveat travels with the finding. |
| **Scientific verdict** | `not_identifiable` |
| **Justification** | Not "no". The contrast the question names cannot be estimated: one comparator does not exist and the other differs on three factors. The A16 prospective rerun was explicitly scoped to confirm the negative not to lift this label, and it did not. The narrower guideline-on-authorship effect is confirmed and should be reported as exactly that. |

### RQ3 — Does ground-truth correction beat matched random interventions?

| Field | Content |
|---|---|
| **Exact requirement** | "Do correcting model-predicted concepts using valid ground-truth annotations improve the final prediction or target-class loss more consistently than matched random concept interventions?" |
| **Required evidence** | A pre-registered corrective-vs-control contrast under a control that measures the same intervention as the treatment; the superseded endpoint retained and reported. |
| **Historical status** | The pre-registered `targeted − matched-random` endpoint returned **+0.0551** on C3, CI [−0.0123, +0.1210], spanning zero. After Holm correction across the family, **0 of 10** conditions excluded zero. Critically, this was **invalid, not null**: the control was a no-op 58% of the time and ≈69% of the endpoint came from a non-exchangeable component. |
| **Prospective status** | **Confirmed** under the A15 corrective-vs-decoy symmetry contrast, whose null is exact: C3 = **+0.2816**, 95% CI **[+0.1622, +0.4042]**, SE 0.449, **n = 55**, eligibility 0.6875, corrective arm +0.1546, decoy arm −0.1270. Zero is excluded in **10 of 10** conditions. Cluster-robust CI [+0.1600, +0.4091] agrees. |
| **Artifacts** | `reports/interventions_v2/faithfulness_v2.csv`; `reports/adjudication_v2/rq_verdicts.json` → `RQ3`; `reports/hypothesis_adjudication.md#h3` |
| **Remaining limitation** | The pre-registered **minimum practically important effect** (0.05 target-class log-loss per eligible case) is resolved in only **1 of 10** conditions (`C4_nn` only). Confirmation is therefore for the direction and existence of the effect under an exact null — **not** a claim that the effect is clinically large. The threshold itself is disclosed as known to sit below the design pilot's +0.158, so it is not a-priori in the strict sense. |
| **Scientific verdict** | `confirmed` (scoped) |
| **Justification** | This is the strongest positive result in the study, and it is a real one: correcting a concept the model got wrong improves the prediction, and corrupting a concept it got right degrades it, by a margin that excludes zero in every condition under a control whose null is exact. It is a statement about **head responsiveness to the concept vector**, not about clinical usefulness, and the 1-in-10 practical-significance rate must travel with it. |

### RQ4 — Does validation-driven pruning improve compactness without performance loss?

| Field | Content |
|---|---|
| **Exact requirement** | "Does validation-driven concept pruning improve the compactness or generalization of the concept bank without reducing classification performance beyond a predefined tolerance?" |
| **Required evidence** | A pruned-vs-unpruned contrast on the same seed protocol; a pre-fixed tolerance tested by interval; the compactness change measured. |
| **Historical status** | Bank 7 → 2 concepts; C3 − C4 = −0.022, CI [−0.061, +0.013], on the v1 case set. |
| **Prospective status** | **C3 − C4 = −0.0034**, 95% CI **[−0.0489, +0.0377]**, SE 0.0214, p = 0.895, **n = 80**. Compactness **7 → 3 concepts**. Equivalence check against the 0.02 pre-fixed margin: interval half-width 0.0489, total width 0.0978 against a margin of 0.0200, outcome **`inconclusive_interval_too_wide`** — the interval cannot exclude the margin however it is centred. |
| **Artifacts** | `reports/adjudication_v2/hypothesis_verdicts.json` → `H4.detail`; `reports/adjudication_v2/rq_verdicts.json` → `RQ4`; `reports/prospective_v2/comparisons.json` → `"H4 C3 vs C4 (pruning)"` |
| **Remaining limitation** | Three. (i) **No equivalence claim is licensed.** Crossing zero, or overlapping another method's interval, is not evidence that two methods agree. (ii) **The coverage cost is real:** guideline coverage falls from 7/7 = 1.000 to 3/7 = 0.429. Compactness was bought with coverage and the bank does not report otherwise. (iii) **R2 itself is unstable:** R2 fires when a concept's validation gain is at or below 0.01, and the bootstrap SD of that gain statistic is about 0.0575 — roughly six times the threshold. Five of seven pruning decisions flip under resampling of the validation cases. The rules were predeclared and applied uniformly, and H4 measures their consequence, but **any particular pruned bank's composition is closer to a coin flip than its size suggests**. |
| **Scientific verdict** | `confirmed` for the compactness clause; `inconclusive_precision` for the tolerance clause |
| **Justification** | Pruning demonstrably reduced the bank from seven concepts to three, and no detectable classification cost was observed. The tolerance clause is underpowered rather than favourable: the interval is nearly five times wider than the margin it would have to exclude. The verdict is confirmed for the reduction and explicitly not confirmed for the equivalence. |

### RQ5 — Reproducible trace without unsupported narrative claims?

| Field | Content |
|---|---|
| **Exact requirement** | "Can the system generate a reproducible, case-specific explanation trace that accurately reflects the model's concepts and computations without unsupported narrative claims?" |
| **Required evidence** | Per-case traces; recomputation of every stored quantity from the trained head; a check that no emitted sentence asserts anything absent from the structured record; evidence that the concepts are correct. |
| **Historical status** | "20/20 traces pass" — later shown to mean twelve weak checks passing, with the harness detecting 11.5% of display mutations. Recorded as superseded, not deleted. |
| **Prospective status** | **Three clauses, three different answers.** (i) *Reproducible, case-specific* — **confirmed**: 80/80 traces, 40 recomputation checks each, and a refit bottleneck reproduces every stored probability, logit, concept level, confidence and per-concept contribution bit for bit. (ii) *Without unsupported narrative claims* — **confirmed on the automated checks.** A **deterministic narrative is rendered** (`deterministic_template_v1`, 16 sentences per trace, every sentence carrying an explicit `fields` list naming the structured record entries it draws from), so the clause is testable rather than vacuous. (iii) *Accurately reflects the model's concepts* — **not confirmed.** Nothing in this repository establishes that the concepts are clinically correct. |
| **Artifacts** | `reports/prospective_v2/explanation_traces.jsonl`; `reports/prospective_v2/explanation_trace_audit.json`; `reports/explanation_trace_audit.md`; `reports/hypothesis_adjudication.md#h5` |
| **Remaining limitation** | **No manual accuracy audit was performed.** `concepts/bank_generation_v2.json` records `human_review.status = not_performed` for every condition, with the explicit note that LLM self-review is not clinical validation. Separately, the clause the trace *can* satisfy is bounded: a trace that faithfully records a **wrong** model passes every automated check in the suite. The audit establishes internal consistency and model reproduction — never clinical correctness. |
| **Scientific verdict** | `not_confirmed` |
| **Justification** | Two of three clauses are established, and the third is neither established nor refuted. The question as a whole asks for all three together, so it is not confirmed. |

---

## 3. Hypotheses (§2.4)

### H1 — Non-inferiority of the CBM to the black box

| Field | Content |
|---|---|
| **Exact requirement** | "The proposed CBM will achieve AUROC within a predefined non-inferiority margin of the black-box baseline on the primary test set. A provisional margin of 0.02 AUROC will be considered, subject to sample size and advisor review before experimentation." |
| **Required evidence** | A one-sided non-inferiority test against a pre-fixed margin, with alpha, power, and the margin's attainability established before testing. |
| **Historical status** | **The 0.02 margin was withdrawn before any non-inferiority test was run.** Grounds, recorded in `configs/preregistration.md` §5: the measured paired-bootstrap SE for a C-Rule vs C0 AUROC difference on the official test split was **0.0285** (unpaired 0.0297), so a 0.02 margin sat below the resolvable scale at every available test-set size. The withdrawal was scientifically sound; its **timing was post-hoc**, because the justifying measurement was taken on the official test split during the debugging phase that the same document discloses (PD-11). |
| **Prospective status** | **Not testable under the original protocol.** The margin is reported as withdrawn and is **not** restored. Restoring 0.02 would retrofit a confirmatory test onto a decision withdrawn before any test ran. Instead, a **prospective sizing** is given, which is the only use of the number that does not manufacture a result. Observed difference **−0.0477**, 95% CI **[−0.1190, +0.0107]**, per-case SD 0.2959, SE of mean 0.03309, n = 80. |
| **Margin sizing** | **0.02 → `refuted`.** The point estimate is already beyond −margin, so non-inferiority at this margin is refuted by the point estimate itself; **no sample size could rescue it** (n = 1354 required for 80% power). **0.05 → `not_demonstrated_inconclusive`** (n = 217 required). **0.10 → `not_demonstrated_inconclusive`** (n = 54 required; attainable at n = 80). **0.15 → `demonstrated`** (n = 24 required). The smallest attainable margin at n = 80 is **0.10**. |
| **Mandatory wording** | "The 0.02 AUROC margin was withdrawn before testing. The observed C3−C0 difference is −0.0477 (95% CI −0.1190 to +0.0107). **It is false to say the margin was tested, that H1 was met, that it failed, or that the margin was not reached.**" |
| **Artifacts** | `configs/preregistration.md` §5; `configs/preregistration_v2.md` §2.4, §2.5, §7.1, §7.4; `reports/protocol_deviation_register.md` PD-11; `reports/adjudication_v2/hypothesis_verdicts.json` → `H1.detail` |
| **Remaining limitation** | Non-inferiority testing is **not performed in v2 at all**. Any margin below the resolvable scale would be unfalsifiable, and §7.4 states the retired margin must not reappear. One register item records that it does reappear under a new label — see `reports/deviation_and_limitation_register.md` PD-44. |
| **Scientific verdict** | `not_testable_original_protocol` |
| **Justification** | **This is the distinction the whole H1 row exists to protect.** A hypothesis that was withdrawn before testing has not been tested, so it cannot have been met, cannot have failed, and cannot have been "not reached". The observed difference is reported descriptively with its interval, and a prospective sizing is given so a reader can see exactly what margin the data could and could not have supported. Failing to demonstrate non-inferiority is **not** demonstrating inferiority — at 0.05 and 0.10 that is a precision failure and nothing more. |

### H2 — Agent-edited bank beats the unconstrained bank

| Field | Content |
|---|---|
| **Exact requirement** | "The guideline-conditioned agent-edited bank will outperform the unconstrained LLM-generated bank on concept-level performance for concepts with suitable ground-truth annotations, **or** improve guideline coverage without materially increasing redundancy." |
| **Required evidence** | Concept-level performance and coverage and redundancy for both banks, from a contrast that isolates the guideline. |
| **Historical status** | Not tested as written — the first run tested a classification-AUROC proxy (F3, corrected by A3, proxy renamed `H2_classification`). Both v1 arms converged on the same two concepts. The v1 verdict was a negative reading of a design that could not have produced a positive one. |
| **Prospective status** | **`not_identifiable` — and this verdict changed, and the change is itself the main result.** The previous "no guideline effect" reading was wrong: it was a paired statistic computed against a mislabelled baseline. The corrected evidence shows a guideline effect that is **real, large, and measured** (X2 vs C2: +6.0 annotated concepts per draw, 10/10 draws, Wilcoxon p = 0.00195, sign test p = 0.00195, agreeing at α = 0.05) and a coverage disjunct that is **supported** on genuinely distinct banks (2/7 → 3/7, 0.286 → 0.429; redundancy 0.0334 → 0.1338, below the full bank's 0.1095). |
| **Why the verdict is still `not_identifiable`** | The hypothesis as written compares **agent-edited against unconstrained**. C2 — the unconstrained arm — has **no evaluable bank**. Its committed bank is empty: 66 of 69 authored concepts have no annotated counterpart in Derm7pt and cannot be supervised, and the 3 that resolved all failed R2. There is no concept vector, so there is no model, so there is no concept-level performance to compare. Separately, C3 vs C2 differ on three factors and estimate a joint effect. **The corrected evidence answers a different, narrower question** — does the guideline change what the agent authors? — and that answer is yes. |
| **Artifacts** | `reports/hypothesis_adjudication.md#h2`; `reports/adjudication_v2/hypothesis_verdicts.json` → `H2.detail`; `reports/prospective_v2/comparisons.json` |
| **Remaining limitation** | The guideline-on-authorship finding is **seed-level**. Seeds resample the training procedure, not the case set, so the test bounds reproducibility of the procedure and cannot bound generalisation to new lesions. PD-24 is the structural root cause: with only the seven checklist columns annotated, an unconstrained arm cannot escape the guideline's vocabulary in selection. |
| **Scientific verdict** | `not_identifiable` |
| **Justification** | A hypothesis about a comparison cannot be confirmed or rejected when one side of the comparison does not exist. The A16 prospective rerun was scoped to confirm the negative and did not lift this label. What was lifted is a different and weaker claim — that the guideline does nothing — which is false. |

### H3 — Correction beats matched random interventions

| Field | Content |
|---|---|
| **Exact requirement** | "Ground-truth concept correction will improve the relevant prediction or reduce target-class loss more than matched random interventions, on average, for cases where valid concept annotations are available." |
| **Required evidence** | A corrective-vs-control contrast with an exchangeable control, on cases with valid annotations, with a pre-specified minimum important effect. |
| **Historical status** | Tested on the pre-registered `targeted − matched-random` endpoint and returned **+0.0551**, CI [−0.0123, +0.1210] on C3, spanning zero; 0/10 conditions excluded zero after Holm. **The endpoint was invalid, not null** — the control was a no-op 58.37% of the time and ≈69% of the endpoint came from a non-exchangeable component (F5). This distinction is mandatory: reporting it as a null result would credit the method with a test it did not pass. |
| **Prospective status** | **Confirmed.** C3 = **+0.2816**, 95% CI **[+0.1622, +0.4042]**, SE 0.449, **n = 55**, eligibility 0.6875, corrective +0.1546, decoy −0.1270. Zero excluded in **10/10** conditions. `C1`/`C4` +0.1223 [+0.0728, +0.1720]; `X2` +0.2687 [+0.1502, +0.3897]; `C4_nn` +0.0552 [+0.0225, +0.0878]. Cluster-robust intervals agree throughout. |
| **Artifacts** | `reports/interventions_v2/faithfulness_v2.csv`; `configs/interventions_v2.json` (A15); `reports/hypothesis_adjudication.md#h3` |
| **Remaining limitation** | The pre-registered **minimum practically important effect (0.05 log-loss/case)** is resolved in only **1 of 10** conditions. The threshold is disclosed as known to sit below the design pilot's +0.158, so it is not strictly a-priori. Interventions write a hard one-hot into a head trained on soft distributions (mean L1 displacement 0.749), an A15 §6 limitation that is measured, disclosed, and **not fixed**. |
| **Scientific verdict** | `confirmed` (scoped to existence and direction under an exact null) |
| **Justification** | The hypothesis as written — correction beats a matched random control — is supported, but only under a control that actually measures the same intervention. The pre-registered control did not, so its null is not a result about the method. The confirmation is real and the scope limit (1/10 on practical significance) travels with it. |

### H4 — Pruning reduces size while holding performance

| Field | Content |
|---|---|
| **Exact requirement** | "Validation-driven pruning will reduce concept count or redundancy while maintaining classification performance within the predefined tolerance." |
| **Required evidence** | Bank size before and after; a pruned-vs-unpruned contrast; the tolerance tested by interval. |
| **Historical status** | Bank 7 → 2 concepts; C3 − C4 = −0.022, CI [−0.061, +0.013], on the v1 case set. |
| **Prospective status** | **Confirmed** for the reduction: **7 → 3 concepts**. Contrast C3 − C4 = **−0.0034**, 95% CI **[−0.0489, +0.0377]**, p = 0.895, n = 80. Equivalence against the 0.02 pre-fixed margin: **`inconclusive_interval_too_wide`** — width 0.0978 against a margin of 0.0200. |
| **Artifacts** | `reports/adjudication_v2/hypothesis_verdicts.json` → `H4.detail`; `reports/hypothesis_adjudication.md#h4` |
| **Remaining limitation** | Coverage falls 1.000 → 0.429 and that cost is real. R2's threshold (0.01) sits roughly six bootstrap SDs below the SD of the statistic it thresholds (0.0575), so **five of seven pruning decisions flip under resampling**. Any particular pruned bank's composition is closer to a coin flip than its size suggests. |
| **Scientific verdict** | `confirmed` for the reduction; `inconclusive_precision` for the tolerance |
| **Justification** | One conjunct holds and one is underpowered. Reporting H4 as simply "confirmed" without that split would overstate it — and one field in the adjudicated JSON does exactly that; see `reports/deviation_and_limitation_register.md` PD-42. |

### H5 — Every displayed claim traces to a stored output or defined computation

| Field | Content |
|---|---|
| **Exact requirement** | "Each displayed concept, guideline reference, and reported model contribution can be traced to a stored model output, source criterion, or explicitly defined computation; unsupported claims will be treated as explanation failures." |
| **Required evidence** | Automated recomputation of every displayed quantity; provenance for each guideline reference; and — for the first clause — an audit that the referenced source criterion is the right one. |
| **Historical status** | "20/20 pass" on a 12-check harness later shown to detect only 11.5% of display mutations. Superseded, not deleted. |
| **Prospective status** | **`inconclusive_precision`** — H5 is a **conjunction**, and its clauses fare differently. **Computational clause: confirmed.** 80/80 traces, 40 checks each, 100% mutation detection (349/349), and bit-for-bit model reproduction from a refit bottleneck. **Source-criterion clause: unexamined.** `concepts/bank_generation_v2.json` records `human_review.status = not_performed` for every condition. No manual or expert audit procedure was defined, executed, or sampled, and no domain reviewer was available when the condition set was generated. |
| **Artifacts** | `reports/explanation_trace_audit.md`; `reports/prospective_v2/explanation_trace_audit.json`; `concepts/bank_generation_v2.json`; `reports/hypothesis_adjudication.md#h5` |
| **Remaining limitation** | The automated suite cannot answer the question it appears to answer. A trace that faithfully records a **wrong** model passes every check. Establishing the source-criterion clause requires clinical review that this study did not obtain and did not approximate. One further inconsistency is registered: the adjudicated JSON records `checks_per_trace: 12` — the superseded harness — while the 80/80 figure comes from the 40-check replacement (PD-43). |
| **Scientific verdict** | `inconclusive_precision` |
| **Justification** | A conjunction with one established clause and one unexamined clause is neither confirmed nor refuted. There is **no evidence against** H5's source-criterion clause — it simply has no evidence behind it. Reporting it as "met" because the automated checks pass would credit the study with an audit it did not perform. |

---

## 4. Scorecard

### 4.1 Implementation

| Element | Verdict | One-line basis |
|---|---|---|
| O1 | `met_weak_sense` | Schema built and enforced; the guideline file carries names, not definitions (PD-03). |
| O2 | `met` | All five actions genuinely exercised; 60/60 draw records reconciled. Attribution to the agent is limited by PD-28. |
| O3 | `met` | All regimes trained on a shared protocol with a verified evaluation-order gate. |
| O4 | `met` | Enforcement point present; availability census measured (0/7077 missing). |
| O5 | `met` (by revision) | Both intervention types and both controls built; the pre-registered endpoint retained as `retained_historical`. |
| O6 | **`partial`** | Three of four elements complete and bit-reproducible; localization is **incomplete**, graded so by the study's own gate. |
| O7 | `met` | Every artifact class present; 15/15 stages; clean-environment byte-identical. |

**6 met (one only weakly), 1 partial. Implementation is complete; O6's gap is localized and structural, and it is reported as a gap.**

### 4.2 Scientific support

| Element | Verdict | Effect [95% CI] | n |
|---|---|---|---|
| H1 | `not_testable_original_protocol` | −0.0477 [−0.1190, +0.0107] (descriptive) | 80 |
| H2 | `not_identifiable` | — | — |
| H3 | **`confirmed`** | +0.2816 [+0.1622, +0.4042], p = 1e-12 | 55 |
| H4 | **`confirmed`** (reduction) / `inconclusive_precision` (tolerance) | −0.0034 [−0.0489, +0.0377] | 80 |
| H5 | `inconclusive_precision` | — | — |
| RQ1 | `inconclusive_precision` | −0.0477 [−0.1190, +0.0107], p = 0.126 | 80 |
| RQ2 | `not_identifiable` | — | — |
| RQ3 | **`confirmed`** | +0.2816 [+0.1622, +0.4042], p = 1e-12 | 55 |
| RQ4 | **`confirmed`** (compactness) / `inconclusive_precision` (tolerance) | −0.0034 [−0.0489, +0.0377] | 80 |
| RQ5 | `not_confirmed` | — | — |

**4 confirmed, 3 non-identifiable or untestable, 2 inconclusive, 1 not confirmed. No hypothesis was tested and rejected. Not one was refuted by evidence against it — two were untestable, two were not identifiable, one was a conjunction with an unexamined clause.**

### 4.3 The aim, clause by clause

The proposal's aim (§2.1) is to "determine whether the resulting model improves concept quality, guideline coverage, and measured faithfulness without unacceptable loss of classification performance."

| Clause of the aim | Verdict |
|---|---|
| Improves **concept quality** | **No.** Agent-edited bank concept accuracy 0.6750 vs fixed bank's 0.7464 (C3 vs C1, n = 80, 3 concepts vs 7). |
| Improves **guideline coverage** | **No.** 3/7 = 0.429 vs 7/7 = 1.000. |
| Improves **measured faithfulness** | **Ambiguous.** The A15 symmetry contrast is **higher** for the agent bank (0.2816) than for the fixed bank (0.1223), but the agent bank is also smaller and so is *easier* to perturb coherently — eligibility differs (0.6875 vs 0.8375) and the banks are not otherwise comparable on this axis. Not established as an improvement. |
| **Without unacceptable loss of classification performance** | **Not established either way.** −0.0477 vs the black box, CI [−0.1190, +0.0107] — inconclusive. Against the fixed bank specifically: −0.0034, CI [−0.0489, +0.0377] — also inconclusive. |

**Aim verdict: not supported.** Where the agent bank is measurable against a comparator that exists, it is **inferior on concept accuracy and coverage and indistinguishable on classification**. Its comparison against the unconstrained arm is not identifiable. Stated in the form the proposal requires:

> The agent-edited concept bank was **inferior to the fixed guideline-written bank** on both concept-level accuracy (0.6750 vs 0.7464) and guideline coverage (3/7 vs 7/7), indistinguishable from it on classification AUROC (−0.0034, CI [−0.0489, +0.0377]), and **not comparable at all** to the unconstrained LLM bank, whose bank prunes to zero concepts and therefore cannot be trained. Nothing in this study supports the claim that guideline-conditioned agent curation improves a concept bank.

---

## 5. Traceability

Every verdict above is derived from the machine-readable bundle at `reports/adjudication_v2/`
(`verdicts.csv`, `hypothesis_verdicts.json`, `rq_verdicts.json`), which is generated from the
final `prospective_v2` run and whose ten analysis pointers all resolve. The superseded Session-6
bundle at `reports/adjudication/` carries the same numbers but ten dangling pointers; it is
retained unmodified and readers are directed to `reports/adjudication_v2/`.

The full deviation history — PD-01 through PD-44, including the withdrawn H1 margin, the C2/C3
confound, the A15 control redesign, the missing localization, and the narrative-rendering
supersession — is in `reports/deviation_and_limitation_register.md`.