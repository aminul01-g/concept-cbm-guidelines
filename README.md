# Guideline-Conditioned Concept Bottleneck Models on Derm7pt — audited slim edition

> **One-line honest summary:** in the experiments verified in this repository, a
> soft concept bottleneck shows no detectable AUROC cost versus a black box on the
> same frozen features, while a hard (argmax) bottleneck trails in the
> prefix-grouped protocol; the encoder, the folding scheme, and the averaging
> method all move the answer — and the 534-case analysis pool is itself a
> label-dependently filtered, non-representative sample.

This repository is the **slim audited edition** of the Concept-CBM guidelines
project: a consolidated notebook, seven post-Session-29 experiment packages
(scripts + results), the data manifests, and the independent audit trail.
Every number quoted here is either recomputed live by the notebook or read from
a result artifact present in this tree. Claims from the earlier full edition
(core pipeline, powered Session-24 evaluation, remedy architectures,
faithfulness adjudication, manuscript) were **removed from this edition because
their artifacts are not in this tree**; that full revision-2.2 tree remains in
git history at `e9ae20f78` (message-only rewrite of `88c155447`; trees identical).
The notebook's §10 inventory lists exactly what was removed and why.

**No clinical use.** Nothing here supports diagnosis, triage, deployment, or
patient-level decision-making. This is a measurement study on public research data.

---

## Key findings (all artifacts in this tree)

| # | Finding | Evidence |
|---|---|---|
| 1 | The published seven-point checklist rule is strong **on this dataset**: AUROC 0.944 on the 80-case primary test (23 melanoma), 0.953 on the 534-case pool — because the checklist *is* a diagnostic rule and the pool was label-dependently filtered (see Limitations). Do not generalise to unfiltered clinical populations. | Notebook §1 (recomputed live) |
| 2 | **Soft CBM shows no detectable AUROC cost** vs black box under prefix-grouped folds: pooled-OOF differences −0.004 (ResNet-50, 95% CI [−0.029, +0.022]) and +0.007 (DermLIP, [−0.010, +0.024]). CIs include 0 and lie inside ±0.05 — "consistent with equivalence at a 0.05 margin", not proof of exact parity. | `prefix_grouped_cv_encoding` (Session 30) |
| 3 | **Hard CBM trails in this protocol under both folding schemes** (per-repeat grouped: −0.044 ResNet-50 / −0.039 DermLIP; pooled-OOF intervals include 0 and the estimands disagree). Magnitude is protocol-bound (see Methods) and must not be quoted as a universal CBM property. | Session 30 |
| 4 | **Folding matters:** the filename prefix is a diagnosis-coded source directory (Cramér's V ≈ 0.61 with the label). Random folding inflates black-box AUROC by +0.026 (ResNet-50) / +0.013 (DermLIP) versus prefix-grouped folds. Grouped folds are partly class-disjoint, so this is a folding-scheme effect, not a pure leakage estimate. | Sessions 26/30 (`data/manifests/`, notebook §1–2) |
| 5 | **Binary collapse costs ≈0 AUROC at the oracle** (−0.002), despite the 3-level encoding's lower theoretical *accuracy* ceiling (97.38%). Accuracy and AUROC ceilings are different objects. | Session 30 v2 |
| 6 | **Cross-cohort transfer is hard and uneven:** soft-CBM minus black-box is +0.064 [0.029, 0.101] PH²→Derm7pt but +0.001 [−0.046, +0.041] (inconclusive, 40 PH² melanomas) Derm7pt→PH². The true-concept checklist rule transfers best (0.936 / 0.945) — a ceiling/reference, not a deployable image model. | `cross_dataset_transfer` (Session 31) |
| 7 | **Calibration differentiates encoders, not mediation:** grouped DermLIP slopes 0.91–1.00 (ECE ≤ 0.035); ResNet-50 slopes 0.62–0.71 (ECE ≈ 0.065) for black box and both bottlenecks. AUROC parity must not be read as probability quality. | `calibration_audit` (Session 32) |
| 8 | **Agent bank choice responds to the guideline prompt, with no detectable downstream gain:** in 9/9 valid pairs the guideline arm picked exactly the three major criteria; downstream AUROC difference −0.016 [−0.066, +0.035]. Effective sample is tiny (1 distinct guideline bank; 3 distinct unconstrained downstream values), so the archived CI is optimistic. One model (Qwen2.5:3b), one prompt. | `agent_bank_identifiability` (Session 33) |
| 9 | **PD-CBM debiasing does not help:** prefix-debiased concept heads cost −0.008 grouped AUROC (all 10 repeats negative). On the official test (n=393, reporting-only) soft-CBM parity is inconclusive (−0.002 [−0.033, +0.031]). | `prefix_debiased_cbm` (Session 34) |
| 10 | **Synthetic concept-label noise hurts in proportion to rate:** 20% uniform noise costs −0.045 AUROC (train-side) / −0.121 (oracle test-side). Single split, single seed; uniform synthetic noise ≠ clinician error. | `concept_label_noise_sensitivity` (Session 35) |
| 11 | **Licence-clean CLIP ViT-B/16 reproduces the pattern as point estimates:** grouped black box 0.824, soft CBM 0.823, hard CBM 0.759 (no paired CI archived; on Derm7pt→PH² transfer CLIP soft trails black box by −0.050 point). ResNet-50 + CLIP are the redistributable encoder line. | `clip_encoder_evaluation` (Session 36) |

## Research questions

1. **Mediation cost.** What does a concept bottleneck cost in AUROC versus a black
   box on identical frozen features — and does the answer survive prefix-grouped
   folding and pooled-OOF averaging?
2. **Encoding.** Does collapsing the 3-level Derm7pt concept encoding to binary
   change bottleneck performance?
3. **Transfer & calibration.** Does soft/hard mediation behave differently across
   cohorts (Derm7pt ↔ PH²), and are the probabilities calibrated under grouping?
4. **Guideline effect (RQ4′).** When the two agent arms are forced to diverge,
   does a guideline-conditioned prompt produce a better downstream concept bank?
5. **Remedies & robustness.** Can prefix-debiasing (PD-CBM), a licence-clean
   encoder (CLIP), or label-noise adjudication close the observed gaps?

Answers: (1) soft ≈ no detectable cost, hard trails in-protocol — §2 of the
notebook; (2) ≈0 AUROC at the oracle; (3) direction-dependent, encoder-bound
calibration; (4) bank choice diverges, downstream effect inconclusive; (5) no —
PD-CBM is a negative result, CLIP reproduces point-estimate parity, noise value
is quantified but no clinician study has been run.

## Repository contents

```
concept_cbm_guidelines.ipynb          Audited notebook (41 cells; §§0-11) — start here
concept_cbm_guidelines_defence.html   HTML export of the notebook (regenerated 2026-12-05)
defence_auroc_dashboard.png           Session-30 AUROC dashboard figure

data/manifests/                       Case lists: official/primary splits,
                                      exclusion lists, split summary (tracked)

experiments/
  prefix_grouped_cv_encoding/         Session 30: grouping x encoding, 10x5 repeats, both encoders
  cross_dataset_transfer/             Session 31: Derm7pt <-> PH2 transfer (ResNet-50)
  calibration_audit/                  Session 32: calibration of Session-30 OOF predictions
  agent_bank_identifiability/         Session 33: guideline vs unconstrained agent banks (frozen logged calls)
  prefix_debiased_cbm/                Session 34: PD-CBM grouped/lesion evals + official-test eval
  concept_label_noise_sensitivity/    Session 35: synthetic noise value-of-information
  clip_encoder_evaluation/            Session 36: CLIP ViT-B/16 grouped + transfer evaluation

research_audit/                       Independent audit trail (read in order below)
  FINAL_RESEARCH_ASSESSMENT.md        Overall verdict, addenda, push state — read first
  INDEPENDENT_SCIENTIFIC_AUDIT.md     Claim-by-claim audit with confidence levels
  EXPERIMENTAL_IMPROVEMENT_PLAN.md    Session-30 preregistration + deviation log (D-30.1)
  LITERATURE_AND_NOVELTY_MATRIX.md    Verified prior art and novelty assessment
  INDEPENDENT_PEER_REVIEW.md          Adversarial simulated peer review
  PUBLICATION_READINESS_ASSESSMENT.md Venue readiness (specialist venues only)
  RECOMMENDED_RESEARCH_DIRECTION.md   Strongest defensible claim and framing
  RESEARCH_CONTRIBUTION_DEFENCE.md    Q&A defence brief
  MANUSCRIPT_REVISION.md              Historical merge package (superseded; see assessment)
  CLINICIAN_VALIDATION_PROTOCOL.md    Ready-to-run, NOT executed clinician protocol
```

Not tracked (gitignored local inputs, required to rerun): `data/Derm7pt/`
(raw release), `data/PH2/` (external cohort mirror), `data/features/`
(cached encoder feature pools). Redistribution of Derm7pt/PH2 images and
DermLIP-derived features is restricted by their research terms.

## Data

- **Derm7pt** (Kawahara et al., 2019): dermoscopic images with binary melanoma
  label and seven clinician-annotated checklist concepts (3-level encodings).
  The analysed pool is **534 cases (149 melanoma, 27.9%)** after the
  inconsistency filter — which dropped 75 cases, **all non-melanoma**
  (label-dependent filtering; the pool is not a representative sample).
  Primary/reporting splits and exclusion lists are in `data/manifests/`.
- **PH²**: 200 cases (40 melanoma) used only for cross-cohort consistency and
  transfer checks (Sessions 31/36). Small positive count ⇒ wide uncertainty.
- **No patient identifiers exist in Derm7pt.** The filename prefix is a
  diagnosis-coded directory (9 of 33 prefixes are single-class), so
  patient-level splitting is impossible and grouped folds are partly
  class-disjoint. Lesion-stem groups in-pool are all singletons.
- **Encoders:** frozen ResNet-50 and DermLIP ViT-B/16 features (DermLIP:
  research-use-only licence, row alignment assumed not gated), plus open CLIP
  ViT-B/16 (Session 36). Feature caches are not redistributed with this repo.

## Methods in brief (shared protocol, Sessions 30–36)

- Repeated 5-fold CV ×10 repeats on the 534-case pool (or the stated transfer
  design); 128-d PCA of frozen features; per-concept logistic heads; sequential
  (Koh et al. convention) label-head training; Session-24-matched regularisation
  for the primary Session-30 protocol (C=0.01 concept/black-box, C=1.0 label).
- **Declared limitation:** in every local session script the label head is
  trained on concept-head predictions for the same train cases the concept heads
  were fitted on (in-sample probabilities). Absolute CBM levels are therefore
  protocol-bound and likely pessimistic; cross-fitted concept predictions would
  be cleaner. This is stated in each script and in notebook §0.
- **Uncertainty language:** repeat-level CIs measure split-seed variability on a
  fixed dataset (same 534 cases reshuffled), not population sampling error.
  Pooled-OOF case bootstraps measure case resampling of already-averaged
  predictions. Where estimands disagree, both are reported; neither alone is a
  full population CI.

## How to run

Environment used for all verified results: Python 3.12.13, numpy 2.5.5,
pandas 3.1.2, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2
(torch/open_clip only for Session-36 feature extraction; a local Ollama
`qwen2.5:3b` only to make a *new* Session-33 logged run).

```bash
# 1) Notebook — top-to-bottom refits Sessions 30-32 and 34-36 live (~8 min,
#    Session 33 is hash-verified only, never re-drawn). Requires data/ inputs:
jupyter nbconvert --to notebook --execute --inplace concept_cbm_guidelines.ipynb
#    (or simply open it: outputs are already executed, 0 errors)

# 2) Standalone session scripts (from repo root):
python experiments/prefix_grouped_cv_encoding/run_prefix_grouped_cv.py
python experiments/cross_dataset_transfer/run_cross_dataset_transfer.py
python experiments/calibration_audit/run_calibration_audit.py
python experiments/agent_bank_identifiability/run_agent_identifiability.py  # needs Ollama; overwrites frozen log — don't rerun casually
python experiments/prefix_debiased_cbm/run_pdcbm.py
python experiments/prefix_debiased_cbm/run_pdcbm_official_test.py
python experiments/concept_label_noise_sensitivity/run_label_noise_sensitivity.py
python experiments/clip_encoder_evaluation/extract_clip_features.py        # torch/open_clip
python experiments/clip_encoder_evaluation/run_clip_evaluation.py
```

Rerun guarantee (verified 2026-12-05 by full notebook re-execution in a scratch
copy): all metrics CSVs, figures, OOF `.npz` files and CLIP feature arrays
reproduce **bit-identically**; result JSONs are identical except runtime fields.
Feature-pool regeneration (ResNet-50/DermLIP extraction from images) lives in
the full revision-2.2 tree in git history (`e9ae20f78` and ancestors, `src/`).

## Limitations (read before quoting any number)

- Label-dependently filtered pool (75 dropped cases all non-melanoma);
  AUROCs do not generalise to unfiltered clinical populations.
- No patient identifiers; diagnosis-coded prefixes confound all Derm7pt folding.
- Single dataset family; PH² subset has only 40 melanomas (transfer claims are
  direction-dependent and partly inconclusive).
- In-sample label-head training throughout Sessions 30–36 (protocol-bound levels).
- No clinician validation of any kind — `CLINICIAN_VALIDATION_PROTOCOL.md` is a
  ready-to-run protocol only; nothing is simulated.
- DermLIP features are research-use-only and their row alignment is assumed;
  ResNet-50/CLIP are the redistributable primary line.
- Agent evidence is one 3B model, one prompt, mode-collapsed draws; downstream
  guideline effect is inconclusive, not negative proof.
- Official-test (n=393) results are reporting-only (split used earlier in the
  project history; 2 lesion stems overlap the pool).

## Suggested citation

```bibtex
@misc{aminul2026conceptcbm,
  title  = {Guideline-Conditioned Concept Bottleneck Models on Derm7pt:
            An Audited Slim Edition (Sessions 30-36)},
  author = {Aminul Islam Bhuiyan},
  year   = {2026},
  note   = {Independent audit cycle; full revision-2.2 tree in git history},
  url    = {https://github.com/aminul01-g/concept-cbm-guidelines}
}
```

## Contact

Aminul Islam Bhuiyan — [@aminul01-g](https://github.com/aminul01-g)
