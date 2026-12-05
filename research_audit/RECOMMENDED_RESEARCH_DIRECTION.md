# Recommended Research Direction — Concept-CBM Guidelines (post-audit, post-Session-30)

**Date:** 2026-12-05 · **Basis:** `INDEPENDENT_SCIENTIFIC_AUDIT.md`,
`LITERATURE_AND_NOVELTY_MATRIX.md`, Session 30 results (`results_v2.json`).
This document supersedes the pre-S30 framing locally; the remote repository retains the
earlier direction documents at commit `88c1554`.

## Recommended title

**"What the Concept Bottleneck Costs Depends on How You Fold: Folding-Scheme, Encoding and
Estimand Sensitivity of Concept-Bottleneck Equivalence Claims on Derm7pt"**

(Working title for the measurement paper the evidence actually supports. The original
"guideline-conditioned agent curation improves…" framing is **not** defensible: H2 is
unidentifiable in the executed record and the consolidated notebook's agent invocation
fell back to the seed bank.)

## Refined problem statement

Concept bottleneck models are routinely claimed to match black-box accuracy ("mediation
costs nothing") on the basis of random-fold evaluations. On Derm7pt — the main public
benchmark with clinician concept annotations — the natural grouping variable (filename
prefix) is diagnosis-coded, so random folds are not innocent. This project measures how
much of the CBM cost/equivalence story survives when (a) folds respect that grouping,
(b) the concept encoding is collapsed from 3 levels to binary, and (c) the estimand
(per-repeat AUROC vs pooled repeat-averaged OOF) is varied — and reports where the
original guideline-conditioning question stands after identifiability analysis.

## Research gap (defensible, narrow)

See Literature Matrix. In one sentence: grouped-CV leakage is quantified for medical
imaging generally (Yagis 2021; Roberts 2021) and CBM remedies/leakage are characterised
(#1–#9), but **no published study stress-tests a CBM-vs-black-box equivalence claim under
.grouped folding on Derm7pt or tests the encoding-ceiling implication empirically**.
That is a measurement gap, not a method gap.

## Research questions (refined, testable)

- **RQ1′** (answered, S30): How large is the random-vs-prefix-grouped AUROC difference
  per condition/encoder/estimand?
- **RQ2′** (answered, S30): Does binary encoding change oracle/learned CBM AUROC vs
  3-level encoding?
- **RQ3′** (answered, S30): Is hard/soft CBM ≈ black box under grouped folds, per estimand?
- **RQ4′** (open, needs new execution): Does guideline conditioning change the *bank*
  (not just the narrative) when arms are forced to diverge, and does any bank difference
  change annotated-concept accuracy? — requires the agent experiment in §4 below.
- **RQ5′** (open): Are soft-CBM probability outputs calibrated enough for any clinical
  reading, under grouped folds? (S24 slopes already say "no" for R50 soft; formal
  calibration study still missing.)

## Hypotheses status

| Hypothesis | Status after this cycle |
|---|---|
| H-A folding effect > 0 for BB | **Supported** (S30 v2: R50 +0.026, DermLIP +0.013; Holm p ≤ 0.029; bootstrap agrees) |
| H-B 3-level oracle > binary oracle (AUROC) | **Refuted in direction** (−0.0022; negligible magnitude; both estimands) |
| H-C grouped hard-CBM cost within ±0.05 | **Estimand-dependent**: per-repeat CIs [−0.055,−0.034] R50 / [−0.047,−0.032] DermLIP; pooled-OOF CIs include 0. Report both; do not collapse to a verdict. |
| H2 guideline conditioning improves bank | **Unidentifiable** (unchanged; requires RQ4′ experiment) |
| H1 non-inferiority at 0.02 (original) | **Not testable** (unchanged) |

## Contributions: demonstrated vs proposed

**Demonstrated (evidence in hand):**
1. Powered random-fold decomposition + remedy controls (S24/S28, frozen record). [Medium confidence — remote artifacts]
2. Encoding-ceiling census and correction of the pool inconsistency claim (S27). [Medium]
3. Prefix identifiability analysis (S26) + **S30 folding/encoding/estimand sensitivity** (new). [High for S30]
4. Identifiability & provenance audit trail, incl. the §4 agent-fallback disclosure. [High]

**Proposed (not demonstrated — do not claim):**
5. A guideline-conditioning effect (needs RQ4′).
6. Clinical usefulness of displayed explanations (needs human study; none exists).
7. Generalisation beyond Derm7pt/PH² (needs new data + licences).

## Proposed methodology & required experiments (next cycle, in priority order)

1. **RQ4′ agent-identifiability experiment (the only path to resurrecting H2).**
   Design requirements, preregistered before any draw: (i) a pulled, version-pinned local
   model with logged raw calls (the `invalid_fallback` failure must be impossible —
   abort, don't fall back); (ii) arms that *must* diverge — e.g. guideline-conditioned
   editing constrained to checklist-mapped concepts vs unconstrained authoring from the
   same seed bank, ≥10 draws/arm; (iii) a predeclared draw-selection rule that retains
   only bank-divergent pairs for the causal contrast (identical-bank pairs reported as
   unidentifiable, counted, not silently dropped); (iv) endpoint = annotated-concept
   accuracy/F1 on the 7 annotated concepts under grouped folds (S30 protocol reused).
   Feasibility here: blocked in the slimmed copy (agent code deleted; model not pulled).
   Estimated effort once the full repo is restored: days, not weeks.
2. **Calibration study (RQ5′).** Reliability curves, ECE, calibration slope/intercept per
   condition under grouped folds (S30 OOF predictions already saved for v2 — can be
   computed without refitting). Cheap, high reviewer value.
3. **Manuscript merge** of S27/S30 corrections (drafted in `MANUSCRIPT_REVISION.md`).
4. **Licence resolution:** R50-primary paper; DermLIP as sensitivity with explicit
   research-use-only statement, or written permission. Do not redistribute DermLIP features.
5. **Multi-dataset extension** only via legitimately accessible data (PH² already used as
   consistency check; ISIC/Derm7pt derivatives require their own agreements — do not
   manufacture access). Patient-level grouping remains impossible on Derm7pt; state it.

## Risks and limitations of this direction

- The contribution is measurement on one small public dataset; reviewers at methods venues
  will ask "what is new beyond a sensitivity analysis?" — the honest answer is the
  estimand/folding fragility of a widely-copied claim, demonstrated twice (S24→S30).
- Grouped folds are partially class-disjoint (diagnosis-coded prefix), so H-A cannot be
  sold as pure leakage quantification.
- Without experiment (1), the paper must drop guideline-effect language entirely —
  including in the title.

## Why this direction is stronger than the current (pre-S30) approach

The pre-S30 narrative asked the data a causal question (H2) it structurally cannot answer,
while sitting on an unexamined folding assumption. The recommended direction asks only
questions the data can answer, answers two of them with a preregistered experiment whose
sanity gate demonstrably works, and quarantines the unanswerable question as future work
with a concrete identifiability-respecting design. That is the difference between a
defence-ready story and a submission-ready measurement paper.
