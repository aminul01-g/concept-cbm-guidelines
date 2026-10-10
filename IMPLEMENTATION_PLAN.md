# Implementation Plan

**Created:** 2026-10-10 (reconstructed during remediation, `reports/remediation_plan.md` Phase 0.3)
**Governs:** implementation of `Final_Research_Proposal_Guideline_Conditioned_CBM.md`
**Audit:** `reports/proposal_compliance_audit.md`
**Code state referenced:** run `2026-10-10T14:24:13`, Python 3.12.13, torch 2.14.1+cpu, device `cpu`

> **Why this file exists now.** This document was cited seven times as the authority for the
> locked decisions — `README.md:10,116`, `src/concept_cbm/data.py:3`, `config.py:49`,
> `schema.py:40`, `reports/novelty_search.md:107` — and did not exist (audit finding F8.1,
> `reports/proposal_compliance_audit.md` §10.1). Everything below is reconstructed from code,
> tests, committed artifacts and the pre-registration. Each decision states the evidence it
> rests on and how to re-derive it. Where a decision cannot be evidenced, it says so rather
> than asserting one.

---

## 1. Scope

The study asks whether an LLM agent editing a guideline-grounded concept bank produces a
better concept bottleneck model than the alternatives — on concept quality, guideline
coverage, and measured faithfulness — without unacceptable classification loss
(proposal §2.1, Aim).

Everything in `src/concept_cbm/` is built to answer that question on one dataset, with one
frozen encoder, under one pre-registration.

---

## 2. Verified gap analysis

Measured against the code and the committed run, not against intention.

| Proposal obligation | Where it is satisfied | Gap |
|---|---|---|
| §6.2 ten-field structured schema | `schema.py:144-232`; `ConceptRecord.validate()` enforces the §6.2 rule that unannotated concepts may not claim supervised accuracy | none |
| §6.4 logged agent workflow | `agent.py` — propose / accept / reject / prune / flag across seven stages | **`revise` was emitted without any revision occurring** (F4) |
| §6.5 conditions C0–C4 | `experiments.py`; C1–C4 plus C0, plus added `C-Rule` and `oracle` | none |
| §6.8 masking / correction / matched random control | `faithfulness.py` | **control arm draws uniformly from all concepts, so it is diluted with no-ops** (F5) |
| §6.7 seven-element explanation trace | `explain.py:80-157`; items 4 and 7 present and explicitly unavailable with reasons | none |
| §7 metrics | `metrics.py` | **Wilcoxon + Holm implemented and never called** (F6) |
| §7.2 primary faithfulness endpoint | `faithfulness.py:257-323` | **eligibility ignores concept-profile consistency** (F2) |
| §5.4 Derm7pt inconsistency decision | — | **never chosen or applied** (F2, Critical) |
| §12 release: configs, banks, logs, manifests | present | **`IMPLEMENTATION_PLAN.md` and `reports/reproducibility.md` missing** (F8) |

Three gaps change results, not just paperwork: **F2** (a mandatory pre-registration gate
was skipped), **F4** (the headline audit-trail artifact records decisions that did not
happen), **F5** (a control arm that is not exchangeable with its treatment arm).

---

## 3. Locked decisions

Six decisions were taken before the run. Each is stated with its evidence and its cost.

### 3.1 D1 — Primary test split re-derived from the official train+valid pool

**Decision.** The official Derm7pt test split is **reporting-only**. The primary splits are
re-derived from the official train + valid pool, stratified on the melanoma label, and
written to `data/manifests/` before any model is trained.

**Evidence.** The official test split was executed roughly five times during pipeline
debugging before the pre-registration existed (`configs/preregistration.md` §2). No model,
hyperparameter or concept was selected on its test performance, but the split is not claimed
to be untouched.

**Cost.** The primary test split is not the published one, so cross-study comparison is lost.
Recorded in `reports/dataset_audit.md` §2 and `data/manifests/split_summary.json`.

**Code.** `data.py:149-193`, `config.py:30-37`.

### 3.2 D2 — `H1` non-inferiority margin withdrawn; `H1` reported descriptively

**Decision.** The provisional 0.02 AUROC non-inferiority margin is withdrawn. `H1` is
reported as an observed difference with a measured 95% paired CI.

**Evidence — this is a withdrawal on evidence, not convenience.** The measured
paired-bootstrap standard error for a `C-Rule` vs `C0` AUROC difference was **0.0285**,
against a 0.02 margin. §7.1 requires the margin be justified; a margin below the resolvable
scale cannot be. `tests/test_report_and_gate.py:79-84` asserts the retired margin cannot
creep back into the configuration.

**Cost.** `H1` cannot be declared "met" or "not met"; it is a measurement.

**Code.** `configs/preregistration.md` §5, `pipeline.py:197-204`.

### 3.3 D3 — `C-Rule` and `oracle` added to the condition set

**Decision.** Two conditions not in the proposal's §6.5 list are evaluated anyway:

- **`C-Rule`** — the published seven-point score applied directly, no learning.
- **`oracle`** — a logistic model on the *true* three-level concepts.

**Evidence.** The proposal's condition set never compares a guideline-derived bottleneck to
the guideline it is derived from. Omitting that comparison is what allowed a bank-curation
result to be read as a success. §7 requires reporting all relevant metrics; the rule is the
relevant comparison.

**Cost.** Two extra conditions to fit and report. Recorded in `configs/preregistration.md` §3
and the run manifest's `deviations`.

**Consequence, measured.** `C-Rule` scores **0.956** against a best bottleneck of **0.819** —
the gate fires `BOTTLENECK UNDERPERFORMS PUBLISHED RULE`. Adding this condition is what
surfaced the study's central negative result.

**Code.** `experiments.py:59-82`, `pipeline.py:116-137`.

### 3.4 D4 — Pruning restricted to train/valid statistics; the LLM never prunes

**Decision.** Stage 5 pruning is deterministic and consumes **train and validation only**.
The LLM proposes and reviews redundancy; it does not remove concepts. Rule thresholds are
predeclared constants (`agent.PRUNING_RULES`) fixed before any test set is touched.

**Evidence.** §6.4 Step 5 requires pruning to follow "predefined training/validation rules";
§6.8 E forbids using test-set intervention outcomes to select concepts. Delegating pruning to
the LLM would make concept selection depend on a stochastic call whose influence cannot be
bounded.

**Cost.** Pruning is cruder than an LLM judge. On the committed run rule `R2` fired on
`regression_structures` at a −0.086 validation gain on n=93, while the concept is in fact
mildly predictive on test (+0.033 over majority, `reports/concept_quality.csv`). That is a
variance problem at n=93, not a logic error, and it directly produced C3's 7→2 reduction.

**Code.** `agent.py:374-435`, `pipeline.py:73-84`.

### 3.5 D5 — No narrative rendering; no localization section

**Decision.** §6.7 permits an LLM to render the structured trace as prose provided the prose
is checked against it. **Only the structured record is emitted.** Localization is reported as
explicitly unavailable, not omitted.

**Evidence.** Rendering narrative adds an unsupported-claim surface for no analytical gain;
every claim in the structured record is recomputable from the trained head. Derm7pt ships no
lesion masks and no attribute-level region annotations, so §6.6 forbids claiming validated
attribute localization — and §6.6 itself notes a lesion mask would not establish it either.

**Cost.** Output is less readable. Bought: no unsupported prose claim is possible, which is
what makes H5 checkable.

**Code.** `explain.py:5-12,120-128`, `configs/preregistration.md` §12.

### 3.6 D6 — No citation is invented; verification is by exact identifier only

**Decision.** Nothing here is auto-generated to fill a citation gap. Where a citation cannot
be resolved it is left marked. The inline `CITATION UNVERIFIED` markers at `agent.py:55`
(guideline text) and `schema.py:38-40` (Argenziano criterion weights) stand, and the Argenziano
reference remains **unverified**.

**Evidence.** Verification was attempted on 2026-10-10 by
`scripts/verify_citations.py`, which resolves **only identifiers supplied with the reference**
— never a bibliographic search. **10 of 14 verified.** Search was rejected after it produced
a 2026 SSRN paper for Koh (2020), a 2022 follow-up for Adebayo (2018), and a laser-physics
paper for a guessed Oikarinen arXiv id; a guessed Argenziano DOI returned 404.

**Cost.** Four references remain unverified, one of which (**Argenziano 1998**) determines the
`MAJOR_CRITERIA` 2-vs-1 weighting. Until a human supplies its identifier, the schema's
criterion weights rest on an unverified claim. Verification also establishes only that the
verified works *exist* — the characterisations written about them still come from search
output rather than full texts, which §3.3 forbids relying on.

**Code.** `scripts/verify_citations.py`, `reports/citation_verification.json`,
`schema.py:38-40`, `agent.py:41-57`, `reports/novelty_search.md` §7.

---

## 4. What the study expected, and what it found

**Expected in advance.** The agent would reduce bank size. Whether that reduces *classification*
performance was open.

**Observed (run `2026-10-10T14:24:13`, primary test split n=91, 22 melanoma):**

| Condition | Bank | AUROC | Concept accuracy |
|---|---|---|---|
| `C-Rule` | – | **0.956** | – |
| `oracle` | 7 | 0.953 | – |
| `C0` | – | 0.854 | – |
| `C1_nn` | 7 | 0.819 | 0.597 |
| `C1` | 7 | 0.788 | **0.706** |
| `C2` | 5 | 0.769 | 0.664 |
| `C4` | 3 | 0.758 | 0.645 |
| `C3` | 2 | 0.735 | **0.577** |
| `C3_nn` | 2 | 0.696 | 0.527 |

Gate: **`BOTTLENECK UNDERPERFORMS PUBLISHED RULE`**, tolerance **0.0503** (measured, never
configured).

**This is a negative result.** The proposal's §8 pre-authorises it and the README leads with
it rather than burying it. The study has established that the bottleneck underperforms the
published rule it is derived from; it had **not** established whether the agent-edited bank is
better or worse than the alternatives on concept quality and coverage, because H2 was never
tested as written (F3). Closing that gap is the purpose of the current remediation.

---

## 5. Threats to validity, recorded rather than resolved

| # | Threat | Status |
|---|---|---|
| T1 | Official test split executed ~5× during debugging | Disclosed; primary split re-derived (D1) |
| T2 | Frozen ResNet-50, not a vision-language encoder | Recorded deviation; §6.3 permits a specified general-purpose backbone |
| T3 | Small test split (n=91) | Every CI reported; `H1` withdrawn on this basis (D2) |
| T4 | Profile-inconsistency constraint never applied | **F2 — being closed by the current remediation** |
| T5 | Control arm not exchangeable with treatment arm | **F5 — being closed by the current remediation** |
| T6 | `revise` action records a decision that never happened | **F4 — being closed by the current remediation** |
| T7 | No clinician reviewer; LLM review is not clinical validation | Declared in `agent.audit_sample`; no expert-validation claim made anywhere |
| T8 | 10/14 citations verified; 4 unverified, incl. Argenziano 1998 | Declared (D6) |

---

## 6. Reproducing the run

See `README.md` "Reproduce" and `reports/reproducibility.md` (added by the current
remediation). Artifact hashes for the audited state are in
`reports/pre_remediation_hashes.txt`.

---

## 7. Citation status

**10 of 14 references verified** by exact-identifier resolution; **4 unverified**, needing a
human. No citation was invented and no identifier was guessed — searches return plausible
near-misses, which is why they are not used. Full evidence, including what verification does
*not* establish, is in `reports/novelty_search.md` §7 and
`reports/citation_verification.json`. See D6.

---

*Reconstructed 2026-10-10 under `reports/remediation_plan.md` Phase 0.3. Every figure quoted
here was read from a committed artifact or recomputed from `data/Derm7pt/release_v0` in the
session that wrote this file; the reproduction commands are in
`reports/proposal_compliance_audit.md` §12.*