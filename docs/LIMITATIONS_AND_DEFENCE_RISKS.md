# Limitations and defence risks

> **Revision 2.0 note.** Sections 1 and 2 below are updated to the powered re-evaluation. Everything
> else remains valid unless marked. The authoritative technical register for revision 2.0 is §11 of
> `paper/manuscript_v2.md`; corrections are registered in `reports/session24_corrections.json`, and
> the slide-level map is `docs/defence/REVISION_2_UPDATE.md`.

This document lists every limitation that could be raised in the viva, the risk it poses, and the
answer the evidence supports. It is deliberately blunt. The manuscript's §11 is the authoritative
technical register; this is the defence-facing companion.

---

## How to use this document

For each item:

- **Risk:** what an examiner may conclude if the limitation is not handled.
- **Mitigation:** what the study did about it.
- **Answer:** a short, defensible sentence.

Do not read this document during the viva. Rehearse the answers.

---

## 1. Sample size and statistical power

**Risk:** "Eighty test cases cannot support any conclusion." (v1.0) — and its successor: "Your
powered design still cannot resolve a two-point margin."

**Mitigation (revision 2.0).** The central classification question was re-asked on all **534**
labelled cases with repeated nested 5-fold cross-validation (10 repeats), paired equivalence tests at
0.02 and 0.05, a declared family with Holm correction, and a measured power statement. The design
resolves **0.036 AUROC** (ResNet-50) and **0.023** (DermLIP) at 80% power; a 0.02 margin needs 1,774
or 688 cases and **is not claimed**. The 0.05 margin is resolved and passed, and it corresponds to
1.4–4.7 balanced-accuracy points at 28% prevalence. A label-permutation control (60 null fits) shows
the pipeline manufactures no signal. Both variance models (case bootstrap; t-interval over repeats)
agree on every 0.05 verdict.

**Answer:** "The v1.0 interval was ±0.065 because it used 80 cases. I re-ran it on 534 with paired
equivalence tests: the difference is +0.004 and it is equivalent at a five-point margin, which is
about three balanced-accuracy points here. I do not claim a two-point margin — that needs about 1,774
cases and I say so in the abstract."

**Residual risk:** low for the 0.05 claim; **medium** for any reader who wants a 0.02 claim.

---

## 2. No patient identifiers and prefix confounding

**Risk:** "Your test cases are not independent; the effective sample is smaller than you think."

**Mitigation (revision 2.0).** Patient-level independence is **unavailable**: no patient identifier
exists in the release. The directory prefix is **Derm7pt's diagnosis-coded source folder** — 35
prefixes (34 in the pool), 9 (10) single-class, mean dominant-diagnosis share 0.479, Cramér's V 0.584
against the label — not a site, era or acquisition batch. It carries label information because it is
a coarse diagnosis code. The honest comparison is with the class prior: prefix-majority accuracy is
**0.7625 vs 0.7125** out-of-sample (+0.050) and 0.8146 vs 0.7210 in-sample (+0.094). No condition
sees the path, so this is not an image-only leakage channel. S-f's "prefix-disjoint" folds are
therefore a **class-proxy-grouped** partition (fold melanoma rates 0.232–0.365), not an independence
control, and revision 2.0 re-describes it as such.

**Answer:** "There is no patient identifier, so patient-level independence cannot be established and
I say so. The prefix is the dataset's diagnosis folder, not a patient or site ID: it beats the class
prior by five accuracy points out-of-sample, which is real but modest. I stopped using it as an
independence control, because grouping by a diagnosis code is grouping by a label proxy."

**Residual risk:** medium-high. Do not claim population-level generalisation.

---

## 3. Strategy-C filtering changes the case set

**Risk:** "You removed 75 cases, so your numbers are selected."

**Mitigation:** The filter is declared, asymmetric (all melanomas retained), and documented in
`data/manifests/split_summary.json` with the excluded IDs. The unfiltered re-report (S-g) is
reported separately: concept accuracies shift from 0.7464/0.6750 to 0.6381/0.5200. The filter makes
the hard-bottleneck problem well-defined; it is a design choice, not a silent exclusion.

**Answer:** "The filter is declared and asymmetric; it keeps every melanoma. Every concept metric
describes the filtered set, and I report the unfiltered numbers separately. The magnitudes are
strategy-C-specific; the negative conclusion does not depend on them."

**Residual risk:** medium. Be ready to name the 75-case exclusion and the 28/220 profile count.

---

## 4. The agent is small (qwen2.5:3b)

**Risk:** "A 3-billion-parameter model is too weak; GPT-4 would do better."

**Mitigation:** The scope is explicit. The study tests a local, reproducible, fully logged agent.
It does not claim that no agent can help. The sensitivity diagnostic shows the agent responds to
the presence of a guideline (p = 0.0) but not its content (distractor p = 0.4), which bounds the
mechanism at this scale.

**Answer:** "The claim is scoped to this agent. A stronger model is future work. What the study
establishes is that the assumed benefit does not appear under a controlled test at this scale, and
that the evaluation machinery can detect it if it does."

**Residual risk:** high if the claim is generalised. Keep it scoped.

---

## 5. The primary contrast is not identifiable

**Risk:** "Your main hypothesis was never actually tested."

**Mitigation:** The study says so, explicitly. H2/RQ2 are *not identifiable*, not "no effect". The
reasons are structural: three factors vary jointly (guideline, generation mode, seed bank), and
C2's committed bank is empty. The guideline effect on authoring is reported separately (+6.0
concepts per draw, 10/10, p = 0.00195).

**Answer:** "The contrast is not identifiable by design, and I report that rather than redefining
it. The guideline effect on what the agent writes is measured and real; the downstream comparison
cannot be run because the unconstrained bank is empty."

**Residual risk:** high. This is the central limitation. Own it.

---

## 6. C2's bank is empty

**Risk:** "Your pipeline is broken; an empty bank is a bug."

**Mitigation:** The empty bank is explained: 66 of 69 authored concepts had no annotated
counterpart in Derm7pt's seven-column vocabulary; the 3 that resolved failed the predeclared
pruning rule. The pipeline reports the condition as `unevaluable` and uses no substitute. An
earlier defect that substituted the full bank was found and fixed before the prospective run, and
it is regression-tested.

**Answer:** "The bank is empty because the agent's vocabulary does not map onto the dataset's seven
annotated columns. That is a finding about vocabulary mismatch. The pipeline reports it as
unevaluable; it does not substitute a bank."

**Residual risk:** medium. Be ready to explain the fix and the regression test.

---

## 7. E3 is one encoder and may overlap with Derm7pt

**Risk:** "DermLIP may have seen Derm7pt during pretraining, so the encoder result is contaminated."

**Mitigation:** The eligibility rule is documented-corpus based. Derm1M's documented sources are
about 79% web-sourced, and the study states that Derm7pt-derived figures cannot be positively
excluded. The comparison is one encoder, one dataset, no fine-tuning. The control is bit-exact.

**Answer:** "The overlap cannot be positively excluded; it is disclosed in §7.1. The claim is
scoped to this one encoder and this one dataset, and the control is bit-exact. It is a follow-up,
not a general claim about pretrained encoders."

**Residual risk:** medium. Do not claim general encoder superiority.

---

## 8. H3 is statistically significant but not practically large

**Risk:** "Your effect is significant, so it must be important."

**Mitigation:** The manuscript separates existence from magnitude. The MDE for C3 is 0.1696; the
preregistered practical threshold is 0.05; only 1 of 10 conditions resolves it. The confirmation is
for mechanism and direction, not magnitude.

**Answer:** "H3 confirms the mechanism: the head responds to the concept vector in the direction
correctness requires. It does not establish a practically large effect; the MDE is above the
preregistered threshold."

**Residual risk:** low if stated correctly.

---

## 9. Pruning is fragile and not equivalence

**Risk:** "You claim pruning is free, but 5 of 7 decisions flip."

**Mitigation:** The manuscript reports the fragility, the bootstrap SD (0.0575 vs the 0.01
threshold), and the coverage cost. It explicitly says "confirmed as a reduction, not equivalence".

**Answer:** "Pruning is compactness at no detected accuracy cost, not equivalence. The interval is
wider than the resolution floor, coverage falls from 1.000 to 0.429, and 5 of 7 decisions flip
under validation resampling. All three are in the manuscript."

**Residual risk:** low if stated correctly.

---

## 10. The trace is rank-inconsistent; no human study

**Risk:** "You claim faithfulness, but the ranking is wrong and there is no human evaluation."

**Mitigation:** The manuscript distinguishes mechanistic faithfulness from human plausibility. It
reports exact closure (residuals < 10⁻¹⁵) and rank disagreement (top-1 0.025, τ −0.533) together.
It says the manual trace audit was never defined and no human study exists.

**Answer:** "The trace is mechanically consistent but not a causal importance ranking. The
top-1 agreement with masked effects is 0.025. That is the finding: exactness and explanatory
usefulness are different. I do not claim human plausibility."

**Residual risk:** medium. This is the most interesting methodological point; do not oversell it.

---

## 11. Reproducibility items still open

| Item | Status | Answer |
|---|---|---|
| `C1_nn` run-to-run variance | Disclosed; observed 0.7391 / 0.7346 / 0.7368 | "The neural condition is not thread-deterministic; I quote the range, and the linear conditions are bitwise deterministic." |
| `ENV-OPENCLIP` lock delta | Disclosed | "The lock predates the open_clip tree; the delta is recorded, and the environment matches on 134 pins." |
| 9 git-dependent tests in a tree without `.git` | Disclosed | "The tests stage needs a git repository; 777 tests pass without it, and 788 pass + 2 skip with it." |
| DermLIP licence | Unresolved | "The weights are not tracked; the derived files are tracked and the licence question is disclosed. It is a release question, not a science question." |
| Nine analyses not executed | Listed in §11.10 | "I list them rather than substituting stand-in results." |

**Residual risk:** low if the disclosures are pointed to. Do not claim a perfect reproduction.

---

## 12. Historical documents contain superseded claims

**Risk:** "Your repository contradicts itself: an old report says the agent is worse by 0.0714, and
the manuscript says the paired difference is zero."

**Mitigation:** The repository preserves historical artifacts byte-identically and records
corrections in the manuscript, the correction register (§9.2), and the completion report. The
frozen artifact contains the defect by design; the correction is not silently rewritten into it.
The two reader-facing locations that carried the unsupported clause were corrected in the final
pass.

**Answer:** "The old report is the historical record of what was executed. The manuscript carries
the correction: the 0.0714 is a composition fact, and on shared concepts the paired difference is
exactly zero. I preserve the frozen bytes so the correction is auditable."

**Residual risk:** medium if the examiner reads the old report. Know the R1/R2/R6 corrections.

---

## 13. No clinical claim

**Risk:** "This is not clinically useful."

**Mitigation:** The study says so repeatedly. It uses a public, de-identified dataset, with no
patient-level analysis, no deployment, and no regulatory clearance. "Triage" names the research
question.

**Answer:** "It is a research study, not a clinical validation. The clinical question would need a
prospective study, a larger sample, and a human evaluation. I do not claim clinical utility."

**Residual risk:** low if stated clearly.

---

## 14. Licence and redistribution

**Risk:** "Your repository redistributes restricted model artifacts."

**Mitigation:** The weight blob is not tracked. The tracked DermLIP-derived features and
checkpoints are disclosed, and the licence question is unresolved. `NOTICE.md` states the terms
and makes no legal interpretation.

**Answer:** "The weights are not redistributed. The derived files are tracked, and I disclose that
the NoDerivatives question is unresolved. It is a release decision, separate from the scientific
defence."

**Residual risk:** low for the viva; higher for a public release. Do not make a legal claim.

---

## 15. What would change the conclusion

**Risk:** "Your conclusion is unfalsifiable."

**Mitigation:** The manuscript states what would change it: a larger, identifiable factorial
experiment with a non-empty unconstrained arm and a stronger agent. If guideline conditioning
improved concept quality or coverage under that design, the negative conclusion would be scoped to
this pipeline.

**Answer:** "A larger factorial experiment with a non-empty unconstrained arm and a stronger agent
could change the conclusion. That is the follow-up I would run first."

**Residual risk:** low.

---

## Summary risk table

| # | Limitation | Risk to defence | Defensible claim |
|---|---|---|---|
| 1 | n = 80 | Medium | No equivalence; large gap to rule is robust |
| 2 | No patient IDs / prefix | Medium-high | Independence unavailable; sensitivity reported |
| 3 | Strategy C | Medium | Declared; unfiltered numbers reported |
| 4 | Small agent | High if generalised | Scoped to qwen2.5:3b |
| 5 | H2 not identifiable | High | Own it; not "no effect" |
| 6 | C2 empty | Medium | Vocabulary mismatch; unevaluable |
| 7 | E3 overlap | Medium | Disclosed; one encoder, no fine-tuning |
| 8 | H3 not practical | Low | Mechanism, not magnitude |
| 9 | Pruning fragile | Low | Reduction, not equivalence |
| 10 | Trace rank / no human | Medium | Mechanistic only; exactness ≠ usefulness |
| 11 | Reproducibility items | Low | Disclosed and pointed to |
| 12 | Historical contradictions | Medium | Corrections recorded, frozen bytes preserved |
| 13 | No clinical claim | Low | Research only |
| 14 | Licence | Low (viva) | Weights not tracked; unresolved disclosed |
| 15 | Falsifiability | Low | Follow-up stated |

**The one sentence to remember:** *The study is strong where it is negative and scoped where it is
positive.*
