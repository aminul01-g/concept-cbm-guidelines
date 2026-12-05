# Clinician Validation Protocol — ready-to-run (not yet executed)

**Date:** 2026-12-05 · **Status:** PROTOCOL ONLY. No clinician ratings exist in this
project and none are simulated here. This document specifies the smallest rigorous
human-validation study that would close the "no clinician validation" limitation, so it
can be executed with a collaborating dermatology unit without redesign. Analytical
motivation: Session 35 shows 20% concept-label noise costs 0.045 AUROC (train-side) to
0.121 (oracle test-side) — adjudication value is material and quantifiable.

## 1. Objectives

1. **Bank validity:** do blinded dermatologists judge each bank concept's definition
   correct, complete, and clinically meaningful (per concept)?
2. **Case-level concept accuracy:** do dermatologists agree with Derm7pt's per-case
   concept annotations (inter-rater reliability ceiling for any concept model)?
3. **Explanation utility:** do concept lists/traces from the bottleneck model help or
   mislead a clinician reader (rated blinded, model identity masked)?

## 2. Design

- **Raters:** ≥2 consultant dermatologists with dermoscopy experience, independent,
  blinded to model outputs and to each other in round 1; adjudication round only for
  disagreements on primary-endpoint items. (Minimum viable: 2 raters; preferred: 3 for
  Fleiss' κ robustness — cost driver, decide with site.)
- **Cases:** stratified random sample of **100 cases** from the 534-case pool
  (34 melanoma / 66 benign expected at pool prevalence; stratify by diagnosis and by
  prefix diversity so no single prefix dominates). Sample fixed by seed before rating;
  list frozen in an appendix at execution time.
- **Materials per case:** dermoscopic image, (no diagnosis, no model output in Task A).
  - **Task A (annotation reliability):** rate each of the 7 checklist concepts
    (absent / typical-or-regular / irregular-atypical-present scale as in Derm7pt).
  - **Task B (bank audit, once per concept):** rate each bank concept definition:
    correct / partly / incorrect; complete for its criterion: yes/no; would use in
    teaching: yes/no.
  - **Task C (explanation utility, blinded):** for 40 of the 100 cases, show the model's
    predicted concepts + contributions (no AUROC/diagnosis gold label shown); rate
    "consistent with image" and "would change my confidence" (5-pt Likert).
- **Blinding:** raters blinded to gold annotations, model predictions (Task A), and
  each other. Order randomised per rater. No LLM/model rater is substituted for a
  clinician at any point; automated audits (Session 33) are reported separately.

## 3. Endpoints and analysis plan (fixed in advance of execution)

- **Primary 1:** per-concept inter-rater agreement (Cohen's κ, pairwise; Fleiss' κ if
  3 raters) on Task A — establishes the annotation ceiling.
- **Primary 2:** per-concept bank-validity proportion (Task B "correct"), with exact
  95% CIs; concepts with upper CI < 0.80 flagged for revision.
- **Secondary:** Task C mean Likert scores by true diagnosis; agreement of raters with
  Derm7pt gold annotations (accuracy per concept) — contextualises model concept
  accuracy (S17/S30) against human reliability.
- No endpoint is powered for a superiority claim about the model; this is a measurement
  study. n=100 cases estimates κ≈0.7 with SE ≈ 0.07–0.09 (adequate for a validity
  audit; refine with the site statistician before locking).

## 4. Ethics, licensing, data handling

- IRB/ethics approval (or documented exemption for retrospective public-data rating) at
  the collaborating institution **before** recruitment. No patient contact; public
  dataset images only (Derm7pt research terms; PH² terms if PH² cases added — they
  restrict redistribution, keep ratings on-site).
- Raters consent to participate; honoraria budgeted by site. No patient identifiers
  exist in Derm7pt and none are sought (see Audit: lesion-stem proxy only).
- Rating sheets: one CSV per task (`rater_id, case_num, concept, rating, ...`) —
  template columns fixed here; store hashed rater IDs.

## 5. What this would and would not prove

Would: establish whether the bank definitions and case annotations are clinically
sound, and give the model a human-reliability reference point. Would not: validate
clinical deployment, estimate patient outcomes, or substitute for a prospective study.

## 6. Execution checklist for the owner

1. Secure collaborator + ethics route (site-dependent; start here — longest lead time).
2. Freeze the 100-case list (seeded, stratified) and rating sheets from §2.
3. Round 1 independent rating (Tasks A–C), κ computed blind.
4. Adjudication round for Task-B disagreements only; lock database.
5. Analyse per §3; merge as manuscript Supplement; archive sheets + κ analysis script
   with the same provenance discipline as Sessions 30–36.
