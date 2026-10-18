# Final Research Verdict

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Session:** 9 — proposal compliance and claim correction, 2026-10-13
**Evidence base:** `reports/adjudication_v2/`, `reports/prospective_v2/`,
`reports/experiment_run_manifest.json`
**Element-by-element verdicts:** `reports/final_proposal_compliance_matrix.md`
**Deviations and limitations:** `reports/deviation_and_limitation_register.md`

---

## 1. The verdict

> **Implementation: COMPLETE.**
> All seven objectives were built. All 15 pipeline stages succeeded. 568 tests pass. A
> clean-environment reproduction matches 7 of 7 checkpoints and 8 of 8 linear conditions byte
> for byte.
>
> **Scientific support: PARTIAL, and predominantly negative.**
> Four of ten hypotheses and research questions are confirmed. Three are non-identifiable or
> untestable. Two are inconclusive. One is not confirmed. **No hypothesis was tested and
> rejected.**
>
> **The proposal's aim is not supported.** Guideline-conditioned agent curation did not improve
> concept quality or guideline coverage. It did not degrade classification in a way this study
> can detect. Its advantage over an unconstrained LLM bank is not identifiable in principle
> on this dataset, not merely unmeasured.

The research is **complete**. It did not succeed. Those are different statements and this
document keeps them apart.

### 1.1 Verdicts, verbatim from the adjudicated bundle

Canonical strings as emitted by `reports/adjudication_v2/verdicts.csv`. The `Verdict` column is
verbatim; the `Effect`/`n` columns are the bundle's own, **except for H1**, which the bundle leaves
empty (no effect size may ride on a verdict that says nothing was measured). H1's figures below are
**RQ1's** C3 − C0 result, repeated because the same contrast is what H1 would have tested had its
margin not been withdrawn. Labelled as descriptive; it is not an H1 estimate.

| Element | Verdict | Effect [95% CI] | n |
|---|---|---|---|
| **H1** | `not_testable_under_the_original_protocol` | −0.0477 [−0.1190, +0.0107] *(RQ1's figures, descriptive; no NI test was run — bundle row empty)* | 80 |
| **H2** | `not_identifiable` | — | — |
| **H3** | `confirmed` | +0.2816 [+0.1622, +0.4042], p = 1e-12 | 55 |
| **H4** | `confirmed` | −0.0034 [−0.0489, +0.0377] *(reduction confirmed; tolerance inconclusive)* | 80 |
| **H5** | `inconclusive_due_to_insufficient_precision` | — | — |
| **RQ1** | `inconclusive_due_to_insufficient_precision` | −0.0477 [−0.1190, +0.0107], p = 0.126 | 80 |
| **RQ2** | `not_identifiable` | — | — |
| **RQ3** | `confirmed` | +0.2816 [+0.1622, +0.4042], p = 1e-12 | 55 |
| **RQ4** | `confirmed` | −0.0034 [−0.0489, +0.0377] *(compactness confirmed; tolerance inconclusive)* | 80 |
| **RQ5** | `not_confirmed` | — | — |

**4 confirmed · 3 non-identifiable or untestable · 2 inconclusive · 1 not confirmed ·
0 tested and rejected.**

---

## 2. Why "complete" and "unsuccessful" are not in tension

A study is complete when every element it set out to evaluate has an evidence-based verdict.
That condition is met: all seventeen elements have one, and none was left unaddressed.

A study is successful when the evidence supports its hypothesis. That condition is not met for
the central claim. Six implementation tasks finishing does not make H2 supported, and the
run manifest's own classification says so in as many words:

> *"PARTIAL. The classification and faithfulness endpoints, the declared secondary analyses and
> the reproduction checks are complete and reproducible. The question the study was built to
> answer — whether guideline conditioning improves a concept bank — is not answerable with this
> pipeline at this model scale, and no rerun of it would answer it."*

---

## 3. Where the agent bank is inferior — stated explicitly

The proposal's residual gap was a **systematic combination**: a rule-constrained agent that
edits a guideline-grounded bank, a versioned audit log, and a pre-registered intervention
protocol across three bank regimes. The machinery was built and works. **The premise that
guideline-conditioned agent curation produces a better concept bank was not supported, and on
the dimensions that could be compared it was falsified.**

| Comparison | Agent-edited (C3) | Comparator | Result |
|---|---|---|---|
| Concept accuracy | **0.6750** (3 concepts) | Fixed bank (C1): **0.7464** (7 concepts) | **Agent worse by 0.0714** |
| Guideline coverage | **0.429** (3/7) | Fixed bank (C1): **1.000** (7/7) | **Agent worse by 0.571** |
| Classification AUROC | 0.6972 | Fixed bank (C1): 0.7002 | −0.0034, CI [−0.0489, +0.0377] — **indistinguishable** |
| Classification AUROC | 0.6972 | Unconstrained LLM bank (C2) | **Not comparable.** C2 prunes to zero concepts and has no trained model. |
| Classification AUROC | 0.6972 | Black-box probe (C0): 0.7452 | −0.0477, CI [−0.1190, +0.0107] — **inconclusive** |
| Classification AUROC | 0.6972 | **Dataset's own seven-point rule: 0.9443** | **Agent worse by 0.2052** |

All figures from `reports/prospective_v2/comparisons.json` and `reports/prospective_v2/results_test.csv`,
n = 80 frozen test cases.

Three things follow, and all three are stated because the record supports them:

1. **The agent bank is inferior on concept quality and on guideline coverage.** These are
   measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7
   criteria.
2. **The agent bank is indistinguishable from the fixed bank on classification.** This is *not*
   a finding of equivalence. The interval is 0.0978 wide against a 0.02 margin; it cannot
   exclude the margin however it is centred. The correct word is "not distinguished".
3. **The 0.2052 gap to the dataset's own published rule dwarfs every interval computed in
   this study.** That gap does not depend on this study's precision at all. Every learned
   bottleneck — agent-edited, fixed, or prune-only — sits far below the annotation rule it was
   built to approximate. That is the study's single most robust negative finding.

**Nothing in this study supports the claim that guideline-conditioned agent curation helps.**
Where a comparator exists, the agent is worse. Where the comparator does not exist, no claim
is made in either direction.

---

## 4. The one confirmed positive result, and its scope

H3 and RQ3 are the same finding under two names, and it is a real one.

> Correcting a concept the model predicted incorrectly **improves** the target-class prediction;
> corrupting a concept it predicted correctly **degrades** it. The contrast is **+0.2816**,
> 95% CI **[+0.1622, +0.4042]**, n = 55 eligible cases, and zero is excluded in **10 of 10**
> conditions.

The control here is exchangeable: both arms apply exactly one intervention with uniform
selection, so the contrast is exactly zero if and only if the head does not respond to the
concept vector at all. That null is exact and was pre-specified before evaluation.

Three scope limits travel with the result and are not optional:

- **Practical significance is not established.** The pre-registered minimum important effect
  (0.05 target-class log-loss per eligible case) is resolved in only **1 of 10** conditions on the
  committed run (`C4_nn`). **That count is run-dependent and should be quoted as a range, not a
  number:** `models.train_bottleneck` is not thread-deterministic, and an independent re-run
  measured **2 of 10**, with `C1_nn`'s `v2_resolves_delta_min` flipping `False → True`. Across the
  runs observed, the count is **1–2 of 10**. The eight linear conditions are bitwise deterministic
  and their flags never move; the movement is confined to the neural conditions. The confirmation
  is for existence and direction, not magnitude, and this limit does not change under either
  value. See `reports/final_independent_audit.md` D17.
- **The threshold is disclosed as not strictly a-priori.** The design pilot reported +0.158,
  so the 0.05 threshold is known to sit below the observed effect.
- **It is a statement about head responsiveness, not clinical value.** A head can respond
  correctly to a concept vector whose concepts are wrong.

The **superseded** endpoint carries a separate and mandatory label. The pre-registered
`targeted − matched-random` contrast returned +0.0551 on C3 and 0 of 10 conditions excluded zero
after Holm correction. **That is an invalid test, not a null result.** Reporting it as a null
would credit the method with a test it did not pass, and would simultaneously hide the real
positive result found under a valid control. Both errors appear in this repository's history
and both are corrected in the record.

---

## 5. Non-identifiable elements: what prevented identification, and whether a prospective experiment resolved it

Three elements are not answerable. For each: what blocked it, and what the Session-8
prospective rerun did about it.

### H2 and RQ2 — the C2/C3 contrast

| | |
|---|---|
| **Blocked by (i)** | **Confounding.** C3 and C2 differ on **three** declared factors — `guideline_supplied`, `generation_mode`, `seed_bank`. The contrast estimates their joint effect and may not be described as *the effect of guideline conditioning* (PD-23). |
| **Blocked by (ii)** | **The comparator does not exist.** C2's committed bank is **empty**. 66 of 69 authored concepts have no annotated counterpart in Derm7pt and cannot be supervised at all; the 3 that resolved all failed pruning rule R2. With no concept vector there is no model, so no concept-level performance, no coverage, no redundancy, and no AUROC can be computed for C2. |
| **Root cause** | **PD-24, structural.** Derm7pt's only concept annotations are the seven-point checklist columns. Every evaluable bank on this dataset is a subset of the guideline's own criteria, whatever the agent is told. "Unconstrained" can only ever mean *unconstrained in selection*, never in *vocabulary*. This is not repairable by prompt engineering. |
| **Resolved prospectively?** | **No.** Amendment A16 scoped the rerun explicitly: *"It does not make RQ2 or H2 identifiable, and it does not restore H1's non-inferiority margin."* The rerun confirmed the label rather than lifting it. |
| **What *was* established** | The guideline's effect **on what the agent authors**: X2 vs C2 yields **+6.0 annotated concepts per draw** (6.30 vs 0.30), **10 of 10** paired draws favour the guideline, Wilcoxon signed-rank p = **0.00195**, sign test p = **0.00195**, agreeing at α = 0.05. And the coverage disjunct on genuinely distinct banks is supported: **2/7 → 3/7** (0.286 → 0.429), with redundancy rising 0.0334 → 0.1338, still below the full bank's 0.1095. |
| **Caveat on the confirmed effect** | It is **seed-level**. Seeds resample the training procedure, not the case set. The test bounds whether the procedure reproduces; it cannot bound generalisation to new lesions. |

**This is a case where a previous verdict changed and the change is itself a result.** The v1
reading was "no guideline effect". That was a paired statistic computed against a mislabelled
baseline (PD-22). It was wrong. The corrected evidence shows a large, measured guideline effect
on the authored bank. The verdict on H2 *as written* nonetheless remains `not_identifiable`,
because H2 as written compares agent-edited against unconstrained, and unconstrained has no
bank.

**The A16 rerun did not resolve H2 or RQ2. A different dataset with concept annotations outside
the guideline's vocabulary, or a verified-reproducible proposal stage, would be required.**
Neither exists here, and the register records that `configs/preregistration_v2.md` §9.3 requires
the latter, which the pinned nondeterministic backend cannot provide.

### H1 — the withdrawn non-inferiority margin

| | |
|---|---|
| **Blocked by** | **A design decision, not a data limitation.** The provisional 0.02 AUROC margin was withdrawn before any non-inferiority test ran, on the measured ground that the paired-bootstrap SE for an AUROC difference on the official test split was **0.0285** — so 0.02 sat below the resolvable scale at every available test-set size. |
| **Resolved prospectively?** | **No, deliberately.** Restoring the margin would retrofit a confirmatory test onto a decision withdrawn before any test ran. A **prospective sizing** was given instead — the only use of the number that does not manufacture a result. |
| **Sizing** | 0.02 → **refuted** (the point estimate −0.0477 is already beyond it; no sample size could rescue it; n = 1354 would be needed). 0.05 → not demonstrated, inconclusive (n = 217). 0.10 → not demonstrated, inconclusive (n = 54). 0.15 → **demonstrated** (n = 24). The smallest attainable margin at n = 80 is **0.10**. |

---

## 6. Untestable is not failed

This distinction is the single most important thing in the document, and it is enforced in the
pre-registration as well as here.

| Element | Status | What may be said | What must not be said |
|---|---|---|---|
| **H1** | Withdrawn before testing | "The margin was withdrawn before testing. The observed C3−C0 difference is −0.0477 (95% CI −0.1190 to +0.0107)." | "The margin was tested." "H1 was met within 0.02." "H1 failed." "The margin was not reached." |
| **H5** | A conjunction whose second clause has no evidence behind it | "The computational clause is confirmed; the source-criterion clause was never examined." | "H5 is met." "H5 was rejected." |
| **H2 / RQ2** | Not identifiable | "The contrast cannot be estimated: the comparator has no bank and the arms differ on three factors." | "No." "The guideline has no effect." |

**No hypothesis in this study was tested and failed.** H1 was never tested. H2 and RQ2 could
never be estimated. H5 has one confirmed and one unexamined clause. There is **no evidence
against** any of them — there is simply insufficient or unestimable evidence, and the three
states are reported as three different verdicts rather than collapsed into one.

---

## 7. Negative results reported as negative results

The protocol required at §2.4: *"Negative findings will be reported rather than reinterpreted as
success."* That requirement was met on the substance, and breached in a few places in the prose.
Both facts belong in this verdict.

**Reported as negative, correctly:**

- The 0.2052 gap between every learned bottleneck and the dataset's own published rule.
- The agent bank's inferiority on concept accuracy and coverage.
- The emptiness of the unconstrained arm's bank, reported as `UNEVALUABLE` with no substitute
  bank used — where the v1 fallback would have silently turned it into a seven-concept bank.
- RQ2′ `X1` vs `C3` reported as **unavailable** rather than as the `+0.0000` it mathematically
  is, because the two conditions are the same bank. The protocol's own words: *"A negative
  result must never be reported as a difference of 0.0000. That number is identically zero by
  construction and is not a measurement."*
- The S-g analysis half that **could not be evaluated** (all 75 recovered cases are benign, so
  AUROC is undefined), reported as not evaluable against its pre-committed expectation.
- The old "no guideline effect" reading, which was **wrong**, retracted in public rather than
  quietly replaced.

**Reclassified or overstated in the prose, corrected in Session 9:**

| Where | What it said | Correction |
|---|---|---|
| `README.md` v1 table | RQ3 "**Null.** Every condition's CI spans zero." | RQ3 is **confirmed**, +0.2816. The v1 null came from an **invalid** endpoint — invalid, not null. |
| `README.md` update blockquote | "Measured answer to RQ2′: **no detectable guideline effect**" | Contradicts the adjudicated H2 finding of a confirmed guideline effect at p = 0.00195, **and** contradicts the README's own §"The guideline effect" 96 lines earlier. |
| `README.md` v1 table | RQ4 "AUROC delta **within tolerance**" | The equivalence check is `inconclusive_interval_too_wide`. No tolerance was met. |
| `README.md` limitations | "P(real = none) = 1.00 … no guideline effect is detectable" | The pre-correction statistic and the inference it supported, both explicitly retracted. |
| `README.md` limitations | "**No** clinical validation, no localization, **no verified citations**" | 11 of 14 references are verified by exact-identifier resolution. Contradicted by the README's own §"Citation status". |
| `README.md` / `experiment_status_table.md` / PD-20 / `rq_adjudication.md:154` | "**No narrative rendering**"; "narrative **unavailable**"; "confirmed **vacuously** — no narrative is emitted at all" | **False.** All 80 of 80 traces carry a populated 16-sentence narrative (`deterministic_template_v1`), added in commit `164b10a`. Rendering was implemented. |
| `hypothesis_verdicts.json` → H4 | "Pruning is confirmed to be **nearly free** in classification terms" | Field name is `no_equivalence_claim`; its content makes the equivalence-flavoured claim the analysis plan forbids. |
| `hypothesis_verdicts.json` → H5 | `checks_per_trace: 12` | The 80/80 figure comes from the **40-check** replacement suite. |

No historical preregistration or result record was altered to conceal any of this. Corrections
are **appended as dated notes** with the original text left intact and visible.

---

## 8. Limitations that bound every result above

1. **Case set.** n = 80 frozen test cases. Small. The precision limits in RQ1 and RQ4 follow
   directly and are not adjustable by analysis.
2. **Patient independence is not established.** `case_id` is populated for 27 of 1011 rows and
   parses as the case's own image numbers, not a patient identifier. Absence of an identifier is
   not evidence of independence (PD-07).
3. **A grouping variable is present and no split respects it.** Directory prefix reaches
   prefix-only majority-vote accuracy 0.8218; **79 of 79** primary test cases have a prefix
   also occurring in train (PD-08). The §5.4 filter holds the confound constant rather than
   removing it (PD-18). The S-f grouped sensitivity analysis ran; its pre-registered expectation
   **did not hold** and no claim is made that the confound is absent (PD-29).
4. **Backbone.** ResNet-50, not a vision-language encoder (PD-09). Frozen by design; not
   re-litigated.
5. **Single dataset.** BUSI, CBIS-DDSM and ISIC 2018 retired (PD-10). No two-domain
   contribution is claimed. Nothing here generalises beyond Derm7pt.
6. **Localization is incomplete.** Lesion-level `unavailable`, attribute-level `incomplete`.
   The backbone emits a pooled 2048-d vector with no spatial tensor and no hooks. No spatial
   metric — IoU, pointing accuracy, region overlap — is reported, and none can be.
7. **No clinical validation.** `human_review.status = not_performed` for every condition. LLM
   self-review is not clinical validation, and the repository says so.
8. **Agent nondeterminism.** A11's determinism premise was falsified by A12: 8 identical
   prompts at temperature 0 gave 5 distinct outcomes. `concepts/agent_cache.json` is the sole
   anchor making the committed banks reproducible (PD-16).
9. **Seed-level inference.** Ten seeds attain α = 0.05 (floor p = 0.00195), but seeds resample
   the training procedure, not the case set. Where the two tests disagree — `C1_nn` vs `C3_nn`,
   Wilcoxon p = 0.0371 on the committed run and **0.0195** on an independent re-run, against a
   sign test of p = 0.109 in both — the verdict does not turn on which value is quoted: both are
   below α = 0.05 and both disagree with the sign test. The *number* is run-dependent because
   `C1_nn` is; the *finding* is not. Both are reported. See `reports/final_independent_audit.md` D18.
10. **Guideline citations.** 11 of 14 references verified by exact-identifier resolution; three
    remain unverified (Oikarinen, BI-RADS, ISIC). Separately and more consequentially,
    **PD-03** means there is **no verifiable clinical-guideline document behind the conditioning
    variable** — only criterion names, written from a code literal on every run.

---

## 9. What would make this answerable

Stated so the limits are concrete rather than apologetic.

| Element | What is required |
|---|---|
| H1 | A test set large enough to resolve a margin worth defending: n ≈ 1354 for 0.02, n ≈ 217 for 0.05, n ≈ 54 for 0.10. Or a pre-specified margin at n = 80 no wider than 0.10. |
| H2 / RQ2 | A dataset with concept annotations **outside** the guideline's vocabulary, so an unconstrained arm can produce concepts that are not guideline criteria by construction. Or a verified-reproducible proposal stage, which §9.3 requires and the pinned backend cannot supply. |
| H5 | A clinical reviewer and a defined manual audit procedure, sampled and executed. Neither exists in this study. |
| RQ5, third clause | The same. A trace that faithfully records a wrong model passes every automated check in the suite. |
| O6 item 4 | A backbone exposing a spatial feature map, plus lesion masks or attribute-level region annotations. Derm7pt has neither. |
| RQ1, RQ4 | More cases. The intervals are too wide for the margins, and no analysis closes that. |

---

## 10. Closing statement

This study set out to build a reproducible procedure for auditing whether a rule-constrained
LLM agent can improve a guideline-grounded concept bank, and to measure that improvement with
pre-registered intervention-based faithfulness tests.

**The procedure was built, audited, and found to work.** Every edit is logged and reconciles
against its declared draws. Every stored quantity in every explanation trace recomputes from the
trained head, bit for bit. Every intervention contrast is reported with its control, its bias,
and its eligibility rate. Every negative result is on the record. The pipeline reproduces in a
clean environment.

**The improvement was not found.** The agent-edited bank is inferior to a fixed bank written by
hand on concept accuracy and on guideline coverage, and it is indistinguishable from it on
classification. Its advantage over an unconstrained LLM bank cannot be estimated on this
dataset at all, and the reason is structural rather than procedural.

**One thing was confirmed, and it matters:** concept bottleneck heads respond to their concept
vector in the direction correctness requires, by a margin that excludes zero under an exact
null in every condition tested. That is a genuine, useful, and properly scoped result about
interpretability. It is not evidence that guideline-conditioned agent curation works, and it is
not presented as such.

The proposal stated the expected contribution as "a transparent and reproducible
concept-curation and faithfulness-auditing procedure, rather than a claim of clinical
readiness." **That framing was accurate, and the study delivered exactly it.** The procedure
works. The intervention it was proposed to audit turns out not to improve the thing it was
proposed to improve, on the only dataset where it could be tested.

Both halves of that sentence are the result.

---

*Verdicts derived from `reports/adjudication_v2/` (generated from the final `prospective_v2`
run; ten analysis pointers, all resolving). Element-level reasoning in
`reports/final_proposal_compliance_matrix.md`. Full deviation history in
`reports/deviation_and_limitation_register.md`.*

> **Corrected — Session 10 (2026-10-13).** "Ten analysis pointers, all resolving" was previously
> **false**: the ten *files* resolved but every *anchor fragment* was dead. `#h1`…`#h5` and
> `#rq1`…`#rq5` matched nothing, because the headings are `## H1 — \`not_testable_under_the_
> original_protocol\`` and GitHub slugifies those to `h1--not_testable_under_the_original_protocol`.
> PD-41 repointed the directory and the anchors were never checked. Ten explicit anchors
> (`<a id="h1"></a>` and friends) were added to `reports/hypothesis_adjudication.md` and
> `reports/rq_adjudication.md`, and all twenty pointer occurrences across `verdicts.csv`,
> `hypothesis_verdicts.json` and `rq_verdicts.json` now resolve to both a real file and a real
> heading. The claim above is now true, and it is enforced by
> `tests/test_doc_references.py::test_analysis_pointers_resolve`. `reports/adjudication_v2/` was
> **not** regenerated — the fix is in the documents the pointers target, so the bundle's digests
> are unchanged. See `reports/final_independent_audit.md` D4.