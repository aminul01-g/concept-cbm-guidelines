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
git history at `97dfb19dfe2052aa28c71a8a268140f1f327c0b6` (pre-rewrite
`e9ae20f79e003705a851ca3d53eafc5f1e382524`, a message-only rewrite of
`88c155447`; trees identical — see [History & authorship](#history--authorship)).
The notebook's §10 inventory lists exactly what was removed and why.

**No clinical use.** Nothing here supports diagnosis, triage, deployment, or
patient-level decision-making. This is a measurement study on public research data.

**Start here:** `concept_cbm_guidelines.ipynb` (§§0–11, outputs already executed)
→ the [Key findings](#key-findings-all-artifacts-in-this-tree) below →
[How to run](#how-to-run) if you want to reproduce anything.

---

## Key findings (all artifacts in this tree)

| # | Finding | Evidence |
|---|---|---|
| 1 | The published seven-point checklist rule is strong **on this dataset**: AUROC 0.944 on the 80-case primary test (23 melanoma), 0.953 on the 534-case pool — because the checklist *is* a diagnostic rule and the pool was label-dependently filtered (see Limitations). Do not generalise to unfiltered clinical populations. | Notebook §1 (recomputed live) |
| 2 | **Soft CBM shows no detectable AUROC cost** vs black box under prefix-grouped folds: pooled-OOF differences −0.004 (ResNet-50, 95% CI [−0.029, +0.022]) and +0.007 (DermLIP, [−0.010, +0.024]). CIs include 0 and lie inside ±0.05 — “consistent with equivalence at a 0.05 margin”, not proof of exact parity. (CIs recomputed in notebook §2 from the OOF artifacts; not archived in `results_v2.json`.) | `prefix_grouped_cv_encoding` (Session 30) |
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

Short answers live in the notebook's §9 (Overall conclusions); the full
claim-by-claim verdict table (including what was *removed* and why) is the
notebook's opening [Audit verdicts at a glance](#notebook-guide-what-each-section-does)
and §10.

## Notebook guide (what each section does)

`concept_cbm_guidelines.ipynb` — 41 cells, outputs executed (0 errors).
`concept_cbm_guidelines_defence.html` beside it is an HTML export regenerated
from this edition; `defence_auroc_dashboard.png` is redrawn from Session 30
alone (§2). A top-to-bottom run refits Sessions 30–32 and 34–36 live (~8 min);
§5 (agent) is hash-verified only, by design (see below).

| Section | Contents | Live refit? |
|---|---|---|
| §0 Environment & inventory | Fails loudly unless all 30 required artifacts are present; records Python/library versions | live (check only) |
| §1 Data audit | Pool construction and the label-dependent filter; prefix/diagnosis confounding; the published 7-point rule recomputed (0.944 primary test / 0.953 pool) | live recomputation |
| §2 Folding × encoding (Session 30) | Random vs prefix-grouped folds × 3-level vs binary encoding, both encoders; per-repeat and pooled-OOF contrasts; dashboard figure | **live (~3 min)** |
| §3 Cross-dataset transfer (Session 31) | Derm7pt ↔ PH² both directions, ResNet-50, 5 shared concepts, alignment gate | **live (~25 s)** |
| §4 Calibration (Session 32) | Recalibration slope/intercept, 10-bin ECE, Brier on Session-30 repeat-averaged OOF predictions | **live (no refitting)** |
| §5 Agent bank identifiability (Session 33) | Guideline vs unconstrained concept-bank authoring by `qwen2.5:3b`; frozen logged calls prompt-hash-verified (20/20) | **hash-verified only — never re-drawn** (Ollama seeds do not reproduce draws; a rerun would overwrite the frozen evidence) |
| §6 PD-CBM + official test (Session 34) | Prefix-debiased concept heads (grouped + lesion-stem evals); amended official-test evaluation with its alignment failure disclosed | **live (~1.5 min)** |
| §7 Label-noise sensitivity (Session 35) | Uniform synthetic corruption, train-arm and oracle test-arm; single split/seed, no CIs | **live (~20 s)** |
| §8 CLIP encoder (Session 36) | CLIP ViT-B/16 feature extraction (bit-identical arrays) + grouped/transfer evaluation | **live (~2.5 min)** |
| §9 Overall conclusions | The seven conclusions that survive the audit, with caveats attached | — |
| §10 Removed-claims inventory | Exactly what earlier editions claimed that was removed, and which missing artifact justifies each removal | — |
| §11 Rerun verification | Per-script rerun table vs archived outputs (bit-identical MD5s listed in the hash cell) | executed 2026-12-05 |

Shared protocol limitation (declared in §0 and every session script): the label
head is trained on concept-head predictions for the *same train cases* the
concept heads were fitted on (in-sample probabilities). Absolute CBM levels are
therefore protocol-bound and likely pessimistic; cross-fitted concept
predictions would be the cleaner design.

Uncertainty language used throughout: repeat-level CIs measure split-seed
variability on a fixed dataset (the same 534 cases reshuffled), not population
sampling error. Pooled-OOF case bootstraps measure case resampling of
already-averaged predictions. Neither alone is a full population CI; where they
disagree, both are shown.

## Experiments (Sessions 30–36)

Each package is self-contained: script(s) + result artifacts. All numbers below
are read from the cited artifacts (or recomputed live by the notebook).

### Session 30 — `experiments/prefix_grouped_cv_encoding/`
- **Question:** folding scheme × concept encoding (preregistered in
  `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`, Session 30).
- **Protocol v2 (primary):** scaler → PCA-128 → logistic heads; C=0.01
  (black-box/concept), C=1.0 (label/oracle); 10×5 repeated CV; random-stratified
  vs prefix-grouped (`StratifiedGroupKFold`). Conditions: black box, hard
  CBM3-L, soft CBM3-S (3 major concepts: pigment network, dots/globules,
  blue-whitish veil), true-concept oracle OR7 — learned encodings in 3-level
  and binary form. Encoders: ResNet-50 and DermLIP.
- **Artifacts:** `run_prefix_grouped_cv.py`, `results_v2.json`,
  `condition_metrics_v2.csv`, `per_repeat_metrics_v2.csv`,
  `oof_predictions_v2.npz`, `fig_grouped_vs_random_v2.png`.
- **Headline:** soft CBM ≈ no detectable pooled-OOF cost (−0.004 R50 / +0.007
  DermLIP, CIs inside ±0.05); hard CBM trails per-repeat grouped by −0.044 /
  −0.039 under both schemes; binary collapse ≈0 AUROC at the oracle (−0.002);
  random folding inflates black-box AUROC by +0.026 / +0.013.

### Session 31 — `experiments/cross_dataset_transfer/`
- **Question:** does mediation transfer across cohorts? ResNet-50, binary
  5-concept encoding, both directions (Derm7pt→PH², PH²→Derm7pt), gated on
  within-PH² alignment (BB 0.954 ≥ 0.90, OR5 0.940 ≥ 0.88 — passed).
- **Artifacts:** `run_cross_dataset_transfer.py`, `results.json`,
  `condition_metrics.csv`, `fig_cross_dataset_transfer.png`.
- **Headline:** soft-minus-black-box +0.064 [0.029, 0.101] PH²→Derm7pt but
  +0.001 [−0.046, +0.041] Derm7pt→PH² (inconclusive; 40 PH² melanomas). The
  true-concept rule transfers best both ways (0.936 / 0.945).

### Session 32 — `experiments/calibration_audit/`
- **Question:** are the probabilities calibrated, per encoder? No refitting:
  recalibration slope/intercept, 10-bin ECE and Brier score on Session-30
  repeat-averaged grouped OOF predictions.
- **Artifacts:** `run_calibration_audit.py`, `calibration_metrics.csv`,
  `reliability_bins_grouped.csv`, `fig_reliability_grouped.png`, `results.json`.
- **Headline:** grouped DermLIP slopes 0.91–1.00 (ECE ≤ 0.035); ResNet-50 slopes
  0.62–0.71 (ECE ≈ 0.065) — for black box and both bottlenecks alike.
  Calibration differentiates encoders, not mediation.

### Session 33 — `experiments/agent_bank_identifiability/`
- **Question (RQ4′):** does a guideline-conditioned prompt change which concepts
  an agent selects, and does that help downstream? Ollama `qwen2.5:3b`,
  temperature 0.7, 10 paired draws per arm; every call logged.
- **Artifacts:** `run_agent_identifiability.py` (do not rerun casually — it
  overwrites the frozen log), `calls.jsonl` (20 logged calls, 19 valid),
  `results.json`.
- **Headline:** bank choice diverged in 9/9 valid pairs (guideline arm picked
  exactly the three major criteria every time; 1 distinct guideline bank —
  mode-collapsed draws); downstream AUROC difference −0.016 [−0.066, +0.035]:
  inconclusive, with an effective sample of ~3 distinct downstream values.
  Prompt SHA-256s reconstructed from the script match all 20 logged calls.

### Session 34 — `experiments/prefix_debiased_cbm/`
- **Question:** can prefix-debiasing help? PD-CBM fits concept heads with prefix
  inverse-propensity weights (train fold only, clipped [0.25, 4]) and an
  unweighted label head. Eval A: prefix-grouped CV; Eval B: lesion-stem grouping
  (all 534 stems are singletons in-pool — detects nothing about same-patient
  duplicates, and Derm7pt has no patient IDs); Eval C2: official-test evaluation
  amended after the preregistered Eval-C alignment failed (395 manifest rows vs
  393 feature rows; the two PD-06 test cases 827/834 filtered, after which
  alignment is exact). The official test is reporting-only/contaminated by
  earlier use — treat results as an inconclusive check, not a holdout.
- **Artifacts:** `run_pdcbm.py`, `run_pdcbm_official_test.py`, `results.json`,
  `results_evalc2.json`, `per_repeat_metrics.csv`.
- **Headline:** debiasing hurts — grouped PD−STD −0.008, negative in all 10
  repeats. Official test (n=393): STD−BB −0.002 [−0.033, +0.031], inconclusive.

### Session 35 — `experiments/concept_label_noise_sensitivity/`
- **Question:** what is annotation quality worth, under synthetic noise?
  Uniform random corruption of concept labels; train-arm (soft CBM3) and
  test-arm (3-concept oracle on corrupted test concepts). One grouped split,
  one noise seed (42) per rate, no CIs. Uniform flips are not clinician error
  patterns — this bounds the stakes, it does not estimate any real rater.
- **Artifacts:** `run_label_noise_sensitivity.py`, `noise_sensitivity.csv`,
  `fig_noise_sensitivity.png`, `results.json`.
- **Headline:** 20% noise costs −0.045 AUROC train-side / −0.121 oracle-side,
  roughly proportional to rate.

### Session 36 — `experiments/clip_encoder_evaluation/`
- **Question:** does a licence-clean encoder reproduce the pattern? OpenCLIP
  ViT-B/16 (OpenAI weights, `force_quick_gelu=True`); features extracted to
  `clip_pool534.npz` (stores `y`/`c`, gated) and `clip_ph2_200.npz` (stores
  `names`, order asserted). Note: the stored licence field asserts “permissive
  use (verify via open_clip registry)” — an assertion in the file, not a
  verification performed here.
- **Artifacts:** `extract_clip_features.py` (36a), `run_clip_evaluation.py`
  (36b), `clip_pool534.npz`, `clip_ph2_200.npz`, `results.json`.
- **Headline:** grouped CV (repeat means, no paired CIs archived): black box
  0.824, soft CBM 0.823, hard CBM 0.759. Derm7pt→PH² transfer: soft trails
  black box by −0.050 point (0.773 vs 0.822). Parity claims for CLIP are
  point-estimate statements only.

## Data

- **Derm7pt** (Kawahara et al., 2019): dermoscopic images with binary melanoma
  label and seven clinician-annotated checklist concepts (3-level encodings).
  Official splits total 1,011 cases (train 413 / test 395 / valid 203).
  The analysed pool is **534 cases (149 melanoma)** built as follows:
  1. Official train+valid = 616 cases.
  2. PD-06 removes 7 non-dermoscopic cases → 609.
  3. An asymmetric inconsistency filter drops 75 cases on inconsistent raw
     concept profiles — **all 75 are non-melanoma** (melanoma cases on
     inconsistent profiles are retained). Prevalence inflates from 24.5%
     (149/609) to 27.9% (149/534).
  This is label-dependent selection: the pool is made consistent *by
  construction* on the raw vocabulary, and no performance measured on it
  estimates performance on the unfiltered clinical population.
  Primary/reporting splits and exclusion lists are tracked in
  `data/manifests/` (`official_splits.csv`, `primary_splits.csv`,
  `split_summary.json`, `excluded_inconsistent_cases.csv`,
  `excluded_non_dermoscopic_cases.csv`).
- **PH²**: 200 cases (40 melanoma) used only for cross-cohort consistency and
  transfer checks (Sessions 31/36). Small positive count ⇒ wide uncertainty.
- **No patient identifiers exist in Derm7pt.** The filename prefix is a
  diagnosis-coded directory (33 prefixes, 9 single-class; Cramér's V ≈ 0.61
  with the label), so patient-level splitting is impossible and grouped folds
  are partly class-disjoint. Lesion-stem groups in-pool are all singletons.
- **Encoders:** frozen ResNet-50 and DermLIP ViT-B/16 features, plus open CLIP
  ViT-B/16 (Session 36). ResNet-50 pool files carry `y`/`c` and are gated
  against the manifest in the scripts; the DermLIP derivative file carries only
  `X` (row alignment assumed, not gated; research-use-only licence). Feature
  caches are not redistributed with this repo (see `.gitignore`).
- **Not tracked (local inputs required to rerun):** `data/Derm7pt/` (raw
  release, incl. `release_v0/meta/meta.csv`), `data/PH2/` (external cohort
  mirror), `data/features/` (cached ResNet-50/DermLIP feature pools).
  Redistribution of Derm7pt/PH² images and DermLIP-derived features is
  restricted by their research terms. ResNet-50 extraction code for the cached
  pools lives in the full revision-2.2 tree in git history (`src/`, see
  [History & authorship](#history--authorship)); CLIP extraction is in-tree
  (`experiments/clip_encoder_evaluation/extract_clip_features.py`).

## Methods in brief (shared protocol, Sessions 30–36)

- Repeated 5-fold CV ×10 repeats on the 534-case pool (or the stated transfer
  design); 128-d PCA of frozen features; per-concept logistic heads; sequential
  (Koh et al. convention) label-head training; Session-24-matched
  regularisation for the primary Session-30 protocol (C=0.01 concept/black-box,
  C=1.0 label; seed bases recorded in `results_v2.json`).
- **Declared limitation:** in every local session script the label head is
  trained on concept-head predictions for the same train cases the concept
  heads were fitted on (in-sample probabilities). Absolute CBM levels are
  therefore protocol-bound and likely pessimistic; cross-fitted concept
  predictions would be the cleaner design. This is stated in each script and in
  notebook §0.
- **Uncertainty language:** repeat-level CIs measure split-seed variability on a
  fixed dataset (same 534 cases reshuffled), not population sampling error.
  Pooled-OOF case bootstraps measure case resampling of already-averaged
  predictions. Where estimands disagree, both are reported; neither alone is a
  full population CI.

### Glossary

| Term | Meaning |
|---|---|
| BB | Black-box classifier on frozen encoder features (no concepts) |
| CBM3-S / CBM3-L | Concept bottleneck on the 3 major concepts; **S**oft (probabilities) / **L** (hard/argmax) mediation |
| CBM5-S / CBM5-L | Same, with the 5 concepts shared between Derm7pt and PH² (transfer sessions) |
| OR3 / OR5 / OR7 | Oracle bottlenecks fed *true* concept labels (3 / 5 / 7 concepts) — ceilings/references, not image models |
| PD-CBM | Prefix-debiased CBM: concept heads fit with prefix inverse-propensity weights (Session 34) |
| Pooled-OOF | AUROC computed once over all out-of-fold predictions pooled/collected across repeats (“case bootstrap” CIs resample cases) |
| Per-repeat | AUROC computed per CV repeat, then averaged (CIs measure split-seed variability) |
| Session N | One preregistered experiment round under `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md` |

## How to run

Environment used for all verified results (Python 3.12.13): numpy 2.5.5,
pandas 3.1.2, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2
(torch/open_clip only for Session-36 feature extraction; a local Ollama
`qwen2.5:3b` only to make a *new* Session-33 logged run). Pinned in
`requirements.txt`.

```bash
pip install -r requirements.txt
# place the gitignored data inputs first (see Data above):
#   data/Derm7pt/release_v0/meta/meta.csv, data/PH2/mirror/…, data/features/…

# 1) Notebook — top-to-bottom refits Sessions 30-32 and 34-36 live (~8 min;
#    Session 33 is hash-verified only, never re-drawn):
jupyter nbconvert --to notebook --execute --inplace concept_cbm_guidelines.ipynb
#    (or simply open it: outputs are already executed, 0 errors)

# 2) Standalone session scripts (from repo root):
python experiments/prefix_grouped_cv_encoding/run_prefix_grouped_cv.py   # ~3 min
python experiments/cross_dataset_transfer/run_cross_dataset_transfer.py   # ~25 s
python experiments/calibration_audit/run_calibration_audit.py             # seconds, no refitting
python experiments/agent_bank_identifiability/run_agent_identifiability.py  # needs Ollama; overwrites frozen log — don't rerun casually
python experiments/prefix_debiased_cbm/run_pdcbm.py                       # ~1.5 min with Eval-C2
python experiments/prefix_debiased_cbm/run_pdcbm_official_test.py
python experiments/concept_label_noise_sensitivity/run_label_noise_sensitivity.py  # ~20 s
python experiments/clip_encoder_evaluation/extract_clip_features.py        # torch/open_clip, ~2 min
python experiments/clip_encoder_evaluation/run_clip_evaluation.py
```

Rerun guarantee (verified 2026-12-05 by full notebook re-execution in a scratch
copy; per-script table and MD5s in notebook §11): all metrics CSVs, figures,
OOF `.npz` files and CLIP feature arrays reproduce **bit-identically**; result
JSONs are identical except runtime fields. The one deliberate exception is
Session 33: Ollama seeds do not reproduce draws (a test rerun produced
different draws), so its logged calls are frozen evidence, verified by
reconstructed prompt hashes (20/20), never re-drawn.

## Repository contents

```
concept_cbm_guidelines.ipynb          Audited notebook (41 cells; §§0-11) — start here
concept_cbm_guidelines_defence.html   HTML export of the notebook (regenerated 2026-12-05)
defence_auroc_dashboard.png           Session-30 AUROC dashboard figure
requirements.txt                      Pinned rerun environment
CITATION.cff                          Citation metadata (GitHub Cite button)

data/manifests/                       Case lists: official/primary splits,
                                      exclusion lists, split summary (tracked, 5 files)

experiments/                          Sessions 30-36 (32 files)
  prefix_grouped_cv_encoding/         Session 30: grouping x encoding, 10x5 repeats, both encoders
  cross_dataset_transfer/             Session 31: Derm7pt <-> PH2 transfer (ResNet-50)
  calibration_audit/                  Session 32: calibration of Session-30 OOF predictions
  agent_bank_identifiability/         Session 33: guideline vs unconstrained agent banks (frozen logged calls)
  prefix_debiased_cbm/                Session 34: PD-CBM grouped/lesion evals + official-test eval
  concept_label_noise_sensitivity/    Session 35: synthetic noise value-of-information
  clip_encoder_evaluation/            Session 36: CLIP ViT-B/16 grouped + transfer evaluation

research_audit/                       Independent audit trail (10 files; guide below)
```

Tracked everywhere (`.gitignore`): raw inputs `data/Derm7pt/`, `data/PH2/`,
`data/features/` stay local. Everything else above is committed, including the
Session-36 CLIP feature arrays under `experiments/clip_encoder_evaluation/`
(result artifacts, gated in the eval script).

## Audit trail guide (`research_audit/`)

Read in this order; later documents supersede earlier ones where they conflict.

| Document | Answers | Status |
|---|---|---|
| `FINAL_RESEARCH_ASSESSMENT.md` | What is the overall verdict, and what is the current push state? | **Read first** — includes addenda for Sessions 31–36, rerun verification, and this repo's history notes |
| `INDEPENDENT_SCIENTIFIC_AUDIT.md` | Claim-by-claim audit with confidence levels — which original claims survived? | Core audit record |
| `EXPERIMENTAL_IMPROVEMENT_PLAN.md` | What was preregistered for Sessions 30+ before execution? Deviation log (D-30.1) | Preregistration of record |
| `RESEARCH_CONTRIBUTION_DEFENCE.md` | How are the claims defended under questioning? | Q&A brief |
| `RECOMMENDED_RESEARCH_DIRECTION.md` | What is the strongest defensible claim and framing? | Supersedes earlier framings |
| `PUBLICATION_READINESS_ASSESSMENT.md` | Is this publishable, and where? | Specialist venues only |
| `INDEPENDENT_PEER_REVIEW.md` | What would an adversarial reviewer attack? | Simulated review |
| `LITERATURE_AND_NOVELTY_MATRIX.md` | What prior work exists and what is actually novel here? | Verified references |
| `MANUSCRIPT_REVISION.md` | Historical manuscript merge package | Superseded — see assessment |
| `CLINICIAN_VALIDATION_PROTOCOL.md` | How would a clinician study be run? | Ready-to-run protocol only; **not executed** — nothing is simulated |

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
  ResNet-50/CLIP are the redistributable primary line. (CLIP's stored licence
  field is an assertion in the file, not a verification performed here.)
- Agent evidence is one 3B model, one prompt, mode-collapsed draws; downstream
  guideline effect is inconclusive, not negative proof.
- Official-test (n=393) results are reporting-only (split used earlier in the
  project history; 2 lesion stems overlap the pool).
- Repeat-level inference measures split variability on a fixed dataset, not
  population sampling error (see Methods).

## History & authorship

- **Slim edition provenance:** this tree is the owner-directed replacement of
  2026-12-05 (`chore(repo): replace revision-2.2 tree with slim audited
  edition`), which removed 514 revision-2.2 files (core `src/` pipeline,
  `paper/`, `reports/`, `scripts/`, `tests/`, `configs/`, `concepts/`, `docs/`,
  root metadata). That full tree remains recoverable in git history at
  `97dfb19dfe2052aa28c71a8a268140f1f327c0b6` (pre-rewrite hash
  `e9ae20f79e003705a851ca3d53eafc5f1e382524`, itself a message-only rewrite of
  `88c155447577db0bdc48c7164a9a0c56d362be29`; trees identical). Gitignored data
  inputs stayed local and untracked throughout.
- **Authorship rewrite (2026-12-05):** all commits were rewritten so that every
  commit's author *and* committer is the single maintainer identity
  `aminul01-g <aminulamin0001@gmail.com>` (previously 17 commits used the local
  `Concept CBM Study <study@localhost>` identity and web merges used the GitHub
  web identity). No trees were altered (HEAD tree identical before/after) and
  commit messages/dates are preserved; co-author trailers are stripped by
  construction of the rewrite (none were present). `.mailmap` is retained so
  any future variant identity displays consistently. SHA mapping for commits
  cited in this repo's audit documents:

  | Pre-rewrite | Current |
  |---|---|
  | `e9ae20f79e003705a851ca3d53eafc5f1e382524` | `97dfb19dfe2052aa28c71a8a268140f1f327c0b6` |
  | `7ea0299560cc57dc6be2e3e2a4ffa1e76b2ac8d7` | `e157abff212c9fec4594967c828f05abae7ff31d` |
  | `ddf13d37623f7dd9c507bbe1f0e237dd2726a5b4` | `1b6b2d50e7e97cd2c1c164fb7aa32f5b054b4ab2` |
  | `5a2591d3ab8cf729e7825628e0bd9499d755b1a3` | `387e819d4b0c733b4523c3134b6734b5a4d99dc7` |
  | `6a6d9700c300a82e5a4ca3e97be0fa5026496a49` | `9065a1fe9032950cfd99a373eeb2b133de3309e3` |
  | `ef1510102c82ba701c388a770b535faf209ccb92` | `7714eabe9a4d1b370e6ffadc8ab8a9f3f85bcf12` |
  | `7d2adc95b8c4b7c60f73e334f6051c9e1f34986d` | `b9ea7d7e28e68734d911138d4b1c337b41e943b1` |
  | `a50efcb05927a1a88b3a9e2f2c8a0b399407cd35` | `637d84b46b260e6fc6d3517e862fdb7fc0b3bc58` |

  `88c155447…` and `488091d…` cited in earlier audit layers are not ancestors of
  current `main` (superseded by `e9ae20f` before this rewrite — see
  `FINAL_RESEARCH_ASSESSMENT.md`). Per this repo's existing convention, SHAs in
  earlier audit layers remain historical identifiers; the table above is the
  Rosetta stone. Local clones made before 2026-12-05 must be re-cloned or
  hard-reset to the rewritten `main`.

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

The same metadata is machine-readable in `CITATION.cff` (GitHub's “Cite this
repository” button).

## License

No `LICENSE` file is present in this repository, so default copyright applies
and reuse requires the author's permission. Dataset and feature materials
(Derm7pt, PH², DermLIP-derived features) remain under their own research
terms regardless (see [Data](#data)).

## Contact

Aminul Islam Bhuiyan — [@aminul01-g](https://github.com/aminul01-g)
