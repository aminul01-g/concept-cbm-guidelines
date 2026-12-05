# Protocol addendum S29 — external replication on PH²

**Status:** frozen before execution. **Date:** 2026-12-05.
**Relationship to the main protocol.** Extends `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`
(Session 24) and `PROTOCOL_ADDENDUM_S28.md` without modifying either. Its sha256 is recorded in every
artifact it produces.

**Why this addendum exists.** Every claim in this project is measured on one cohort. Revision 2.1
lists that as limitation 1 and `FINAL_RESEARCH_ASSESSMENT.md` §E1 as the blocker that no analysis
inside Derm7pt can address. There is exactly one public dermoscopic cohort with clinician-annotated
dermoscopic criteria other than Derm7pt: **PH²** (Mendonça et al., EMBC 2013; 200 images, 80 common
naevi / 80 atypical naevi / 40 melanomas, Hospital Pedro Hispano, Portugal, one acquisition device).
It carries five of this project's seven concepts. This addendum specifies what can and cannot be
learned from running the same decomposition on it.

**What this addendum is designed to detect.** Not equivalence — 40 positive cases cannot support an
equivalence claim at any margin this project uses. It is designed to detect a **contradiction**: a
large, same-sign reversal of the mediation cost or of the rule-head result on an independent cohort.

---

## S29-H1 — Provenance gate (integrity, not science)

**Statement.** The PH² data used here are the official release metadata
(`PH2_dataset.txt`, the PH² Browser export format documented by the ADDI project) with its 200
images, and they satisfy: 200 metadata rows = 200 images, names identical as sets, clinical diagnosis
counting 80/80/40 (matching the published description), and criteria codes drawn only from
{A, T, AT, P}.

**Decision rule.** PASS iff all four hold. FAIL blocks every later section.

**Declared provenance deviation (S29-D1).** The official distribution point
(`fc.up.pt/addi/ph2 database.html`) returns HTTP 404 on 2026-12-05; the reachable publication of the
release is a GitHub mirror that re-encodes the BMPs as JPEG and republishes the metadata file
unchanged. The JPEG re-encoding is a declared deviation from the original pixels: it affects feature
extraction equally for every condition, so it can bias the cohort's *level* but not a *contrast
between conditions*. The metadata export is used as published and is cross-checked against the
clinical-diagnosis counts.

## S29-H2 — Concept mapping (declared before any fitting)

PH² annotates five of the seven concepts, in the vocabulary A (absent) / T (typical) / AT (atypical)
/ P (present). The mapping onto this project's three-level encoding
(`src/concept_cbm/data.py:ENCODING_TABLE`) is:

| PH² code | level | rationale |
|---|---|---|
| A | 0 | absent = absent |
| T | 1 | typical/regular = level 1 in every Derm7pt column |
| P | 1 | present but not atypical = level 1; this is exactly how `blue_whitish_veil` and `regression_structures` are encoded in Derm7pt |
| AT | 2 | atypical/irregular = level 2 |

Bank = **five** concepts (pigment network, dots/globules, streaks, regression areas, blue-whitish
veil). `pigmentation` and `vascular_structures` are not annotated in PH² and are absent from the
bank. Published rule weights and thresholds are inherited from Session 24 unchanged
(PN 2, BWV 2, DG 1, ST 1, REG 1; thresholds PN 2, DG 2, ST 2, REG 1, BWV 1).

**Two consequences, declared now, before fitting:**

1. PH²'s `pigment_network` column has **no absent cases** (all 200 lesions have a network), so level
   0 is unobserved for that concept.
2. PH²'s `streaks` column is binary (A/P), so it never reaches level 2 and the primary rule head
   **cannot credit the streaks criterion at all**. The primary rule head is therefore run as
   declared, and a second, explicitly-labelled sensitivity head is run with the streaks threshold
   set to 1. Both are reported; neither is chosen after seeing the result.

## S29-H3 — External consistency of the mediation decomposition

**Design.** Identical pipeline to Session 24: frozen ResNet-50 features, `StandardScaler` + `PCA(128)`
fitted on the training fold, `RepeatedStratifiedKFold(5 splits × 10 repeats,
random_state=20261205)`, nested selection of `C` on inner 3-fold CV over the Session-24 grid, inner
split for neural early stopping. Conditions: `BB`, `C1L5`, `C1S5` (5 seeds), `R5`, `R5_sens`,
`OR5`.

**Declared measurements.** Per-condition AUROC on repeat-averaged out-of-fold predictions with a
case-level cluster bootstrap (B = 2,000) 95% interval; per-repeat SD; the contrasts `C1L5 − BB`,
`C1S5 − BB`, `R5 − C1L5`, `R5_sens − C1L5`, `OR5 − C1L5`; per-concept accuracy of `C1L5`.

**Decision rule (no equivalence claim is permitted).** Let `I` be the bootstrap interval of
`C1L5 − BB`.

- **Contradiction** iff `I` excludes ±0.10 and the point estimate has the opposite sign to the
  Derm7pt estimate (+0.0041). In that case the manuscript states that the "no detected cost of
  concept mediation" result does not travel to PH², and every claim is scoped to Derm7pt.
- **Consistent** iff the point estimate lies within ±0.05 of zero (the Derm7pt verdict's own margin),
  reported with the measured interval and the explicit statement that this cohort cannot test
  equivalence.
- **Uninformative** otherwise, reported as such.

The same rule, with `R5 − C1L5` against Derm7pt's −0.0046, is applied to the rule-head result.
**Declared limitation:** with 40 positives, a point estimate this cohort produces carries a
sampling standard error around 0.05 AUROC; the design is a consistency check, not a replication test,
and the manuscript must say so in those words.

## S29-H4 — Does the encoding ceiling reproduce out of cohort?

**Design.** Apply the Session-27 rough-set census (`scripts/session27_consistency_bound.py`) to the
PH² five-concept three-level encoding: number of profiles, inconsistent profiles, images on them,
hard accuracy ceiling, forced misclassifications. Then place `OR5`'s OOF accuracy against that
ceiling.

**Decision rule.** Descriptive. If the five-concept encoding is inconsistent on PH² as well, the
manuscript's statement that "concept granularity sets a ceiling that is easily misattributed to the
backbone" gains its first out-of-cohort instance. If PH²'s encoding is perfectly consistent, that is
reported too, and the claim is explicitly *not* generalised.

---

## What this addendum is not allowed to do

- It cannot pool PH² with Derm7pt, average across cohorts, or use PH² for any model selection or
  margin choice.
- It cannot describe a wide-interval result as replication, confirmation, or equivalence.
- It cannot substitute a different PH² mirror after seeing results; the mirror and its file hashes are
  recorded in the artifact.
- It cannot touch anything in `reports/session24_powered/` or `reports/session28_*`.

## Compute

CPU only. Feature extraction for 200 images (ResNet-50): minutes. Fifty folds × six conditions:
≈ 5 minutes.
