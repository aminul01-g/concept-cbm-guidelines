# Recommended Research Direction

**Inputs:** `INDEPENDENT_SCIENTIFIC_AUDIT.md` (Phase 1), `LITERATURE_AND_NOVELTY_MATRIX.md` (Phase 2).
**Rule applied:** choose the strongest claim that the available data can *actually* establish, not
the most impressive-sounding one.

---

## 1. Recommended title

**"The price of a concept: a powered decomposition of the accuracy cost of concept mediation in
dermoscopic concept bottleneck models, with a demonstration that attribution displays — not
models — misrank concepts"**

Short form for a specialist venue: *"What does a concept bottleneck cost? A powered
decomposition on Derm7pt, and a repair for unfaithful attribution displays."*

The previous title ("Guideline-Conditioned, LLM-Agent-Edited CBMs with Faithfulness Audits")
should be **retained only as the project/subtitle of the agent component**, which is now a
secondary, scoped result. It over-promises: the guideline-conditioning premise failed and the
authoring agent is a 3B model.

---

## 2. Refined problem statement

Concept bottleneck models trade accuracy for inspectability. On small clinical datasets that
trade is usually reported as a single point estimate on a single split, with the encoder, the
head family, the concept bank, and the dataset's concept noise all varying at once. This project
has 534 labelled Derm7pt cases, two frozen encoders (generic ResNet-50 and domain-pretrained
DermLIP), and four head families. It is therefore in a position to answer a question the
literature states but does not measure: **how much accuracy does each design choice actually
cost, and is any of it recoverable?**

A second, independent question follows from the project's own audit: the explanation trace is
arithmetically exact (residuals ≤ 7.8×10⁻¹⁶) yet its displayed concept ranking agrees with the
model's masked-concept effects only 2.5% of the time. Is that a property of the *model*, or of
the *display convention* — and does a principled attribution repair it?

## 3. Motivation

- **Clinical.** A hospital choosing between an interpretable concept model and a black box needs
  the cost in AUROC *with an interval*, not a point estimate from 80 cases.
- **Scientific.** The CBM literature (Havasi et al. 2022; CBM-Suite 2026) names concept
  expressiveness as the binding constraint; the Derm7pt literature (Nápoles et al., Sci Rep
  2026) names annotation noise. These are different causal claims with different remedies
  (better encoder vs better annotations). A decomposition at adequate power separates them.
- **Methodological.** "Faithfulness" is used loosely. Showing that a display convention, not the
  architecture, causes a 0.025 agreement rate converts a vague warning into an actionable
  requirement for CBM explanation interfaces.

## 4. Research gap (from Phase 2)

> The components exist — concept-level ceilings, head expressiveness, encoder domain alignment,
> attribution faithfulness — but no study measures them **jointly, at power, under a declared
> decision rule on a clinical concept set**.

## 5. Research questions

| ID | Question | Why it is answerable here |
|---|---|---|
| **RQ-A** | Does a hard concept bottleneck cost accuracy relative to a black-box probe on identical frozen features, and by how much? | paired AUROC on 534 cases, repeated nested CV, TOST at declared margins |
| **RQ-B** | How much of that cost is attributable to head expressiveness (linear hard vs soft K-level), bank size (7 vs 3), and encoder domain alignment (R50 vs DermLIP)? | 2 encoders × 3 bottlenecks, identical folds |
| **RQ-C** | Does injecting the *published clinical rule* as a structural constraint on the concept→label map (a monotone 2-parameter head) match the free 52-parameter head, and does it improve calibration? | TOST + log-loss on the same predicted concepts |
| **RQ-D** | Is the guideline-conditioned LLM-agent bank distinguishable from a fixed bank? (existing, re-scoped) | frozen artifacts; kept as a scoped negative result, not a headline |
| **RQ-E** | Is the displayed concept ranking a faithfulness failure of the model or of the display convention, and can it be repaired? | exact Shapley vs removal vs shipped display on the frozen checkpoint |

## 6. Hypotheses (declare before execution)

**H-A1.** A linear hard bottleneck (7 concepts) has AUROC below the black-box probe by more than
0.02 (i.e. non-inferiority at δ = 0.02 is rejected).
**H-A2.** A soft K×3 bottleneck is non-inferior to the black-box probe at δ = 0.05.
**H-B1.** Bank size (7 vs 3 concepts) does not change AUROC by more than 0.02 (equivalence at 0.02).
**H-B2.** Replacing the generic encoder with a frozen domain-pretrained encoder improves the
bottleneck's AUROC by more than 0 (direction, not margin).
**H-C1.** The rule-structured monotone head is non-inferior to the free linear head at δ = 0.02
on AUROC while using 2 free parameters instead of 52.
**H-C2.** The rule-structured head has lower log-loss than the free head on the same concepts.
**H-E1.** The shipped display's top-1 agreement with removal effects is low (< 0.5) *and* the
exact-Shapley ordering agrees with removal effects more often than the shipped display does.

Each hypothesis is falsifiable and has a declared decision rule in
`EXPERIMENTAL_IMPROVEMENT_PLAN.md` §4. **No hypothesis was written after seeing a new result**;
all were fixed before the session-24 scripts were first executed (timestamp in
`reports/session24_powered/protocol_snapshot.json`).

## 7. Proposed contributions

**Established (already executed in the frozen evidence base):**
1. The placebo-controlled finding that the 3B agent responds to *some* guideline, not its content.
2. A blockable-experiment discipline: an experiment that failed its own gate reported as not run.
3. The corrective-intervention endpoint on predicted concepts (+0.2816, exact null).

**New in this revision (executed in Phase 4):**
4. A powered decomposition of the accuracy cost of concept mediation (encoder × head × bank),
   with equivalence testing and a measured power statement.
5. A rule-structured monotone head as a **model-level** form of guideline conditioning, with a
   parameter-efficiency and calibration comparison.
6. An attribution-display analysis that explains the 0.025 rank agreement analytically and
   measures a repaired convention (exact Shapley over concept blocks).
7. A metadata audit correcting the "prefix" variable to Derm7pt's diagnosis-code directory and
   re-describing the grouped-split sensitivity analysis.

**Explicitly not claimed:** guideline-agent curation as a novel method; CBM unfaithfulness as a
new phenomenon; any clinical, deployment, or patient-level validity; generalisation beyond
Derm7pt.

## 8. Proposed methodology

- **Data:** the corrected 534-case strategy-C pool (`data/manifests/primary_splits.csv`), all
  three primary splits pooled *for cross-validation only*; the frozen 80-case test results are
  retained untouched as the confirmatory record and are never re-used for model selection.
- **Design:** repeated stratified 5-fold CV × 10 repeats; nested hyperparameter selection inside
  each training fold; identical folds across all conditions.
- **Conditions:** black box; hard linear CBM (7, 3); soft bottleneck (7, 3, 5 seeds); rule head
  on predicted concepts (3, 7); rule head with permuted weights (negative control); oracle
  ceilings; dataset rule.
- **Encoders:** frozen ResNet-50 (committed features) and frozen DermLIP ViT-B/16 (same harness,
  new features extracted under the study's existing non-commercial research use; **not
  committed** while the licence question is open).
- **Attribution study:** exact Shapley over concept blocks (≤ 128 coalitions) on the frozen C3
  checkpoint, three attribution conventions, one declared reference distribution.
- **Statistics:** paired AUROC differences; case-level cluster bootstrap (B = 2000); TOST at
  δ = 0.02 and 0.05; Holm correction over the declared family; label-permutation negative
  control; consecutive power calculation from the observed paired variance.

## 9. Required experiments (Phase 4)

| # | Experiment | Artifact |
|---|---|---|
| N1 | Powered repeated-CV evaluation, R50 encoder | `reports/session24_powered/` |
| N2 | Same harness, DermLIP encoder | `reports/session24_powered/` |
| N3 | Rule-structured + permuted-weight heads | `reports/session24_powered/` |
| N4 | Label-permutation negative control | `reports/session24_powered/permutation_control.json` |
| N5 | Attribution conventions (shipped / removal / Shapley) | `reports/session25_attribution/` |
| N6 | Metadata audit of the prefix variable; S-f re-description | `reports/session26_metadata/` |

## 10. Expected evidence

- A table of AUROC/log-loss/Brier with TOST verdicts at two margins for ~10 conditions × 2
  encoders, each with a repeat-level SD and a case-bootstrap CI.
- A measured statement of the form: "on Derm7pt the hard linear bottleneck costs X AUROC
  (95% CI), the soft bottleneck costs Y, and the rule head recovers Z of it with 2 parameters".
- An attribution table: top-1 agreement and Kendall τ for three conventions, plus efficiency
  residuals.

## 11. Risks

| Risk | Mitigation |
|---|---|
| The powered result contradicts the frozen result | Report both; the frozen 80-case result is a single split of the same pool, so a contradiction is informative and must be explained, not hidden |
| Rule head is worse than free head | That is a publishable negative about "guideline-as-constraint"; report it with the permuted-weight control |
| DermLIP extraction is blocked by licence or hardware | Record as blocker; the decomposition stands on the R50 arm with head/bank factors |
| Reviewer objects that 534-case CV re-uses cases | Standard practice; documented as a *new* declared protocol; no held-out claim is made |
| Attribution repair does not improve agreement | Report the analytic decomposition; the finding "absolute decomposition vs reference-relative effect" is still the explanation |

## 12. Why this is stronger than the current approach

| Current | Revised |
|---|---|
| Central hypothesis untested at adequate power | Tested with TOST on 534 cases, two margins |
| "Bottleneck vs black box" conflates head family | Head family and bank size are separate factors |
| Negative result about a 3B agent as the headline | Agent result demoted to a scoped secondary; measurement becomes the headline |
| Rank disagreement reported as an unexplained oddity | Explained analytically and repaired, with numbers |
| Mis-specified grouping variable in a sensitivity analysis | Corrected, with the correction registered |
| Contribution described as "a methodology" with no measurable claim | Contribution is a set of measured, decision-grade claims |
