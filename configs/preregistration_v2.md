# Pre-Registration v2 — Derm7pt Concept Bottleneck Study

**Written:** 2026-10-11, **before** any new confirmatory test-set evaluation.
**Governs:** the confirmatory experiment(s) defined in this file. It does **not** govern the
completed v1 study.
**Supersedes:** nothing. `configs/preregistration.md` (v1) remains the operative protocol for the
v1 run and is **preserved unmodified**.
**Companion documents:** `reports/dataset_audit.md`, `reports/guideline_provenance_audit.md`,
`reports/annotation_eligibility.md`, `reports/protocol_deviation_register.md`.

---

## 1. Relationship to v1, and how to read this file

v1 was written 2026-10-10 and ran once under it. Its §13 carries twelve amendments (A1–A12),
several of which were made after results were seen.

**The distinction this file enforces:**

| Zone | Contents | Status |
|---|---|---|
| **Part I (§1–§3)** | What v1 actually committed to, restated verbatim in substance. | Historical. Not re-specified. |
| **Part II (§4–§9)** | The confirmatory protocol. Fixed **now**, before any new evaluation. | **Prospective. Binding.** |
| **Part III (§10)** | The amendment ledger, separating v1's retrospective entries from v2's prospective ones. | Ledger. |

**Rule.** Nothing in Part II may be changed after a v2 test split is evaluated. Any change is
appended to §10 as a v2 amendment with its own date and an explicit statement of whether it was
made before or after the evaluation it affects. **No amendment may be back-dated to appear
prospective.**

---

## 2. Part I — what v1 committed to

Restated for reference. Full text: `configs/preregistration.md`.

### 2.1 Data and task

Derm7pt dermoscopy. Binary melanoma vs non-melanoma from `diagnosis`. One `case_num` = one
lesion = one dermoscopic image. Concept vocabulary = the seven-point checklist, three-level
encoding. Frozen ImageNet ResNet-50 encoder.

### 2.2 Splits

Primary splits re-derived from the official train+valid pool, seed `20261010`, fractions
0.70/0.15/0.15, stratified on the melanoma label, disjointness asserted at construction. Official
test split retired from the primary endpoint and retained as **reporting-only** after ~5 debugging
executions preceded the preregistration (PD-17).

### 2.3 Conditions

`C0` black-box probe · `C1` fixed 7-concept guideline bank · `C2` unconstrained LLM bank, pruned
· `C3` guideline-conditioned agent bank, pruned · `C4` guideline-conditioned, unpruned ·
`C-Rule` published score applied directly · `oracle` logistic model on true concepts (ceiling, not
a condition) · `C1_nn`/`C3_nn` neural-softmax variants, 5 seeds.

### 2.4 v1 endpoints, and their status

| v1 endpoint | Status after v1 |
|---|---|
| Primary classification: AUROC `C3` vs `C0` | Computed. −0.0317, 95% CI [−0.1230, +0.0605]. |
| Primary faithfulness: targeted − matched-random | Computed. Retained pre-registered. |
| Secondary: exchangeable contrast (A10) | Computed. Labelled secondary. |
| H1 non-inferiority @ 0.02 margin | **WITHDRAWN BEFORE TESTING (PD-11).** |
| H2 | **NOT IDENTIFIABLE** (PD-05). |

### 2.5 The H1 withdrawal — mandatory wording

Proposal §2.4 H1 named a **provisional 0.02 AUROC non-inferiority margin**. v1 §5 withdrew it
before any non-inferiority test was executed, on measured grounds: the paired-bootstrap SE for the
reference contrast was 0.0285, so 0.02 was below the resolvable scale at every available test
size.

**The margin was never tested. H1 was never met, never failed, and was never shown.** H1 is
reported descriptively as a difference with a 95% paired CI. The following phrasings are false
and must not appear:

- ✗ "the 0.02 AUROC margin was tested" · ✗ "H1 was met within 0.02"
- ✗ "H1 failed" · ✗ "the margin was not reached"
- ✓ "H1 was withdrawn before testing; the observed C3−C0 difference is −0.0317 (95% CI −0.1230 to +0.0605)"

The withdrawal itself is **post-hoc**: it appears in a document whose header claims to precede the
run, and its justification is a measurement taken on the official test split during the debugging
phase that the same document discloses. The decision is sound; the timing is not prospective.
(PD-11.)

---

## 3. Part I — what v1 did **not** commit to, and v2 now fixes

| Gap | v2 section |
|---|---|
| The checklist citation was unverified while underpinning the score weighting | PD-01 — **resolved** `10.1001/archderm.134.12.1563` |
| The guideline file is a machine-written summary, not a clinical extract | PD-03, §9.1 |
| Official split index files were read with the wrong key | PD-02, §4.1 |
| `C-Rule` reads the dataset's field, not the published rule | PD-04, §6.3 |
| 9 cases carry a clinical image in the dermoscopic column | PD-06, §4.2 |
| Patient identity unavailable; lesion/patient conflated in v1 §10 | PD-07, §5 |
| A grouping variable is ignored by every split | PD-08, §5.3 |
| Option C's primary metrics are not raw-data estimates | PD-18, §6 |

---

# PART II — CONFIRMATORY PROTOCOL

> Everything below is fixed as of 2026-10-11, before any new test-split evaluation. Binding.

## 4. Preconditions — must be satisfied before any v2 run

A v2 run is **blocked** until all of these are true and are asserted by a test that fails if they
are not.

### 4.1 Correct the official split index convention (PD-02)

The index convention shall be resolved **explicitly**, not inferred, by asserting that the three
index files **partition the released dataset exactly once** — union equals the full `case_num`
set, no ghost references, no unassigned cases. Under the `case_num` reading this assertion
**fails today** (1011 unassigned, one ghost `case_num == 0`); under the row-offset reading it
passes.

If the row-offset reading is correct, the loader shall be corrected and **all manifests
regenerated**. The regenerated `official_test` reporting split will contain 101 melanoma cases,
not 100.

> **Scope limit — this is not a silent fix, and it invalidates v1.** Correcting the loader moves
> the primary splits. Measured, not estimated:

> | Quantity | Loader as written | Upstream reading |
> |---|---|---|
> | Rows loaded | 1010 | 1011 |
> | train + valid pool | **615** | **616** |
> | Primary splits after §5.2 | 369 / 79 / 79 | **378 / 81 / 80** |
> | Primary-split cases changing membership | — | **438 of 527** |

> Melanoma counts per split are unchanged (106 / 23 / 22), but **438 of 527 primary cases change
> membership**. Every number in `reports/results_test.csv`, `reports/primary_comparisons.json` and
> `reports/feasibility_gate.json` was computed on the mis-derived pool and is **superseded** —
> they describe a different case set, not a marginally different one.
>
> **No selection bias flows from this.** The correction is a property of the released index files,
> not of any observed result, and no model, hyperparameter, concept or threshold was ever selected
> on the official split. But the v1 results are still void as *estimates for the corrected data*,
> and no v2 number may be compared against a v1 number without re-deriving the v1 arm.

### 4.2 Exclude the nine clinical-image cases (PD-06)

`case_num` 565, 800, 824, 827, 833, 834, 839, 844, 851 have `clinic` == `derm` (byte-identical,
MD5-verified) and `notes` = *"Clinical missing and replaced with derm"*. These are clinical images
in a dermoscopy study.

**Rule:** the v2 analysis population excludes all nine. They are released in
`data/manifests/excluded_non_dermoscopic_cases.csv` with the reason, per proposal §5.4 item 4 and
§5.5. Exclusion is applied **inside** split construction so the manifests describe exactly what is
evaluated. The same exclusion applies to the reporting-only official test split, because a clinical
photograph is out of scope in every split.

**Disclosure requirement:** the count (9) and the melanoma count must appear in every v2 report.

> **Correction (2026-10-11, Session 4).** This section originally read *"the count (9) and the
> **melanoma count (1)**"*. Measured against the study's own declared target — binary melanoma vs
> non-melanoma from `diagnosis`, which `data.py` implements as `diagnosis` containing `melanoma` —
> **three** of the nine are melanoma, not one: `case 800` (melanoma, >1.5 mm) and `case 824`
> (melanoma metastasis) in the pool, plus `case 827` (melanoma metastasis) in the official test
> split. The figure of 1 counted only the primary-melanoma spelling and excluded metastases, which
> contradicts §2.1's target definition and the loader's long-standing behaviour.
> **The disclosure figure is 3**, of which 2 fall in the train+valid pool. Pool 616 → 609, pool
> melanoma 151 → 149. The label rule is now pinned by test so the two definitions cannot drift
> apart again. Recorded as PD-06 in `reports/protocol_deviation_register.md`; this is a correction
> of a miscount, not a change of protocol.

### 4.3 Re-verify encoding fidelity

`ENCODING_TABLE` shall reconstruct `seven_point_score` on **100% of the v2 analysis
population**, asserted by test. Currently 1010/1010 on the loader view. Supported independently
by the upstream `derm7pt/dataset.py` scoring tables and by the Argenziano et al. (1998) weighting.

### 4.4 Pin the conditioning text by hash

The guideline text fed to the agent shall be **read from a committed file**, not written by the
pipeline (§9.1). The run manifest shall record its SHA-256. A mismatch between the recorded and
the actual hash is a hard failure.

---

## 5. Eligible populations

### 5.1 Primary analysis population

| | Value |
|---|---|
| Source | `meta.csv`, rows whose official split is resolvable after §4.1 |
| Exclusions | §4.2 (9 non-dermoscopic), then §5.2 (inconsistency) |
| Unit of analysis | one `case_num` = one lesion = one dermoscopic image |
| Label | `diagnosis` contains `melanoma` (case-insensitive) |
| Concepts | all 7 annotated columns; 0 missing cells measured |

### 5.2 Inconsistency handling — option C retained, with a specified unfiltered arm

**Primary: option C (asymmetric `Derm7pt+`), as pre-registered in v1 A1 and unchanged.** Cases on
concept profiles shared by both classes are dropped except melanoma.

- Primary pool (official train+valid): **615 → 527**; melanoma **151 → 151** (100% retained).
- Splits: train 369 / valid 79 / test 79 (melanoma 106 / 23 / 22).
- Hard-bottleneck ceiling: 0.9236 → **1.0000**.

**Mandatory disclosure, restated.** Every v2 primary number describes internally-consistent
cases only. None is an estimate of raw-data performance. The primary split **cannot** reproduce
or falsify the inconsistency finding, because the filter removes exactly the cases that would.

**Option A is not available as stated.** Proposal §5.4 option A requires soft or probabilistic
concepts; every bottleneck in this study is hard. Option A as written would misdescribe the
architecture.

### 5.3 Resampling unit and the independence limit (PD-07, PD-08)

**Resampling unit: the case (`case_num`), i.e. the lesion.**

Verified at lesion level: 1011 unique `case_num`; 0 duplicate `derm` paths; 0 duplicate `clinic`
paths; 0 duplicate MD5s across cases.

**Patient-level independence is NOT established and is not claimed.**

- Derm7pt carries **no patient identifier**. `case_id` is populated for 27/1011 rows and parses as
  the case's own concatenated image numbers, mapping 1:1 to `case_num` — it is not a grouping key.
- Proposal §5.5 requires patient-level splits only where reliable identifiers exist; §7.1
  requires the resampling unit and its limits to be documented. **Absence of an identifier is
  recorded as unavailable, not as evidence of independence.**
- A grouping variable **is** present: the directory prefix reaches **0.8218** majority-vote
  accuracy alone, 9 of 35 prefixes are single-class, and **79/79 primary test cases have a prefix
  also present in train**. No split respects it.

**Consequences, stated as limitations:**
1. All confidence intervals are lesion-level and may understate uncertainty if lesions cluster
   within patients.
2. Any prefix-correlated batch effect is shared between train and test. **The §5.2 filter holds
   this confound constant; it does not remove it.**

**Mandatory sensitivity analysis (S1).** Repeat the primary classification endpoint under a
**prefix-grouped** 5-fold split (group = directory prefix), chosen **by a seed fixed in the run
manifest before evaluation**. Reported as a sensitivity analysis, never as the primary result. If
the grouped-split AUROC is materially lower, that is the more honest generalisation estimate and
must be reported alongside the primary.

---

## 6. Endpoints

### 6.1 Primary endpoint

**AUROC for `C3` versus `C0` on the primary test split**, as v1 §4 and proposal §7.2 specify.

Not altered. Reported as a point estimate with a 95% paired-bootstrap CI (2000 resamples over
cases, identical indices across arms).

> **Standing limitation, restated from PD-05.** This endpoint does **not** identify the effect of
> guideline conditioning. `C2` and `C3` are the same two concepts, so that contrast carries zero
> information. This endpoint measures the performance of a guideline-conditioned bank against a
> black-box probe. It is **not** evidence that the guideline caused anything. Any v2 report must
> carry the `H2 NOT IDENTIFIABLE` label until §9.2 is satisfied.

### 6.2 Primary faithfulness endpoint

> **SUPERSEDED as the primary endpoint by §10.2 A15, which was written before any intervention
> evaluation on the corrected bundle.** The text below is retained verbatim as the statement of
> what v2 originally committed to. The §6.8 C matched-random control it relies on was shown by the
> design audit to measure a mixture of two different interventions rather than a control on the
> treatment. The endpoint is still **computed and reported**, labelled `retained_historical`; it is
> not deleted and its A14 numbers stand as recorded. The primary faithfulness endpoint for
> protocol v2 is the **corrective-vs-decoy symmetry contrast** specified in `configs/interventions_v2.json`
> and analysed in `reports/statistical_analysis_plan.md`.

Unchanged from v1 §4 and A10: the paired difference between ground-truth concept-correction
effects and matched random-intervention effects on eligible annotated cases — mean per-case
improvement in target-class loss under targeted correction minus the mean under an
equal-sized random correction, with a 95% bootstrap CI.

Eligibility: `faithfulness_eligible_mask` (case not on an inconsistent profile). Under option C
this is **1.0000 by construction**, which is a consequence of §5.2, not an independent
verification.

**Retained as primary.** Swapping a pre-registered estimand after seeing results would be a larger
validity threat than the bias it removes. Its upward bias is a stated limitation.

### 6.3 Secondary endpoints

| # | Endpoint | Note |
|---|---|---|
| S-a | Exchangeable single-concept contrast (v1 A10) | **Labelled secondary.** Eligibility 0.7215 (C1) / 0.1646 (C3) must be printed next to every estimate. |
| S-b | Per-concept accuracy and macro F1 | Annotated concepts only. Majority-class baseline printed alongside. |
| S-c | Guideline coverage per bank | Vocabulary coverage, **not** clinical validity. |
| S-d | Training-set concept correlation | Maximum observed 0.255; R3 threshold 0.90 never approached. |
| S-e | Per-concept masking and correction effects | Reported per concept with `n`. |
| S-f | Prefix-grouped 5-fold AUROC (§5.3 S1) | **New.** Sensitivity analysis. |
| S-g | Unfiltered (option-A-style) re-report of headline metrics (§6.4) | **New.** No retraining. |
| S-h | `C-Rule`, `oracle`, `C0` references | `oracle` is a ceiling, not a condition. |

### 6.4 Dual reporting (proposal §5.4 item 1) — **new in v2**

Proposal §5.4 option D requires that whichever strategy is primary, the inconsistency rate be
disclosed alongside results. v1 disclosed the rate; v2 additionally **re-reports the primary
classification and concept-quality metrics on the unfiltered pool**, using the already-committed
frozen models and the already-frozen encoder.

- **No retraining. No new model selection. No new hypothesis.** One forward pass per condition
  over the recovered cases.
- Label: `*_unfiltered`. Never pooled with the primary numbers.
- Purpose: quantify how much of the option-C result is selection (PD-18). This is the asymmetry
  of C that option D exists to address, at near-zero cost.
- **Pre-committed expectation, fixed now:** the unfiltered AUROC will be **lower** than the
  filtered AUROC, by an amount attributable partly to the reinstated hard-bottleneck ceiling
  (0.9218) and partly to the restored benign cases. Recorded so a *higher* unfiltered number
  cannot later be read as a discovery.

### 6.5 `C-Rule` is not a re-implementation of the published rule (PD-04)

`C-Rule` reads `meta.csv:seven_point_score`. It does **not** recompute the score from the
annotations.

The field agrees with the published rule on 1010/1010 cases, which **validates the field**. But
the baseline measures **the dataset's annotation**, not the published algorithm run on this
study's encoder.

**Mandatory wording.** ✗ *"our bottleneck came within X of the published seven-point rule."*
✓ *"the dataset's own seven-point score, which reproduces the published 2/1 weighting on all
cases, reaches AUROC 0.973; our best bottleneck reaches 0.784."*

---

## 7. Statistical procedures

### 7.1 Estimands fixed now

| Hypothesis | Estimand | Primary? |
|---|---|---|
| H1 | *Withdrawn.* Descriptive difference + CI only. **No non-inferiority test.** | no |
| H2 | Concept accuracy and guideline coverage, `C3` vs `C2` | **NOT IDENTIFIABLE** (§9.2) |
| H2-classification | AUROC `C3` vs `C2` | Reported, **relabelled so it cannot be read as H2** |
| H3 | Faithfulness contrast (§6.2) | primary |
| H4 | Pruning: count/redundancy vs classification within tolerance | secondary |
| H5 | Trace validity | secondary |

### 7.2 Procedures

1. **Point estimates and 95% CIs** for every primary metric.
2. **Paired bootstrap**, 2000 resamples over cases, **identical indices reused across arms** for
   every model-vs-model comparison.
3. **Resampling unit: the case** (lesion). Patient-level is unavailable — §5.3. The limit is
   stated with every interval, not in a footnote.
4. **Holm correction** across planned secondary comparisons, α = 0.05.
5. **5 seeds** `[0,1,2,3,4]` for stochastic conditions; reported mean ± SD. Seed SD is training
   variance and is **not** interchangeable with the test-sampling bootstrap CI. Seeded conditions
   report concept metrics and interventions from the **median-AUROC seed**, named in `note`.
6. **Ruled out:** non-inferiority testing of any kind (§7.4). The retired 0.02 margin must not
   reappear.
7. **Ruled out:** a test-set-derived quantity entering any selection decision — concept pruning,
   model choice, hyperparameter choice. Pruning consumes train/valid statistics only.

### 7.3 Multiplicity policy

| Family | Family size | Correction |
|---|---|---|
| Primary (classification + faithfulness) | 2, **fixed in advance** | none; both reported |
| Secondary | fixed by the table in §6.3 | **Holm**, α = 0.05 |
| Exploratory | any | **none; labelled exploratory and excluded from confirmatory claims** |

The primary family is not selectable after the fact. Any additional primary endpoint is an
amendment under §10 and requires a stated justification.

### 7.4 Non-inferiority: permanently retired for this dataset

Non-inferiority testing is **not performed in v2**. A margin must be justified by an a-priori
power calculation on the available test-split size, and the measured reference SE is **0.0285**
on the largest available split — larger than the retired 0.02. Any margin below the resolvable
scale would be unfalsifiable. Should a future dataset support one, it enters as a new protocol
with its own pre-specified margin, not as a reinstatement here.

---

## 8. Conditions, tuning budget, and analysis sets

### 8.1 Conditions

`C0` · `C1` · `C2` · `C3` · `C4` · `C-Rule` · `oracle` (ceiling) · `C1_nn` · `C3_nn`.

All share the same splits, the same frozen encoder, and the same tuning budget.

**Factor cleanliness.** `C2`/`C3` differ **only** in whether the guideline text was supplied
(both pruned, per A8). `C3`/`C4` differ **only** in whether pruning ran. Neither contrast may be
re-described as anything else.

### 8.2 Tuning budget

Identical across all learned conditions. Tuning uses **validation only**. No test-derived quantity
enters any selection decision. The budget is fixed here and is not adjustable per condition.

### 8.3 Seed-level inference — a stated power limit

**Five seeds cannot attain α = 0.05.** The minimum attainable two-sided Wilcoxon signed-rank p
with n=5 is **0.0625**. Seed-level tests are reported as **consistency checks, never as
significance tests**. This is a property of the seed count, not of any result, and is printed
with the statistic.

Any seed-level inference is therefore **descriptive**. Confirmatory inference rests on the
test-split bootstrap.

---

## 9. The guideline conditioning variable — standing limits

### 9.1 The conditioning text is a summary, and the pipeline writes it (PD-03)

`configs/guidelines/derm7pt_seven_point.md` is:
- a **summary**, not a structured extract of the checklist;
- **machine-written** by `agent.load_guideline` from the `GUIDELINE_TEXT` literal (byte-identical,
  MD5 `c4a9c272a1506aa5`); editing the `.md` is silently reverted.

**It must never be presented as the complete clinical guideline.** v2 remediates: the file
becomes a committed, read-only structured extract carrying, per criterion — published name,
major/minor, points, published definition, dataset column, observed vocabulary, and the
operational definition with its provenance (`guideline` vs `dataset-derived`). Its SHA-256 is
pinned in the run manifest (§4.4).

Two content requirements:

- **Atypical vascular pattern.** The guideline names the criterion but the conditioning text does
  not enumerate subtypes. The operational rule — atypical iff `dotted` or `linear irregular` —
  is **dataset-derived**, and must be labelled as such. It is supported by the dataset's own
  `seven_point_score` (residual is exactly +2 for those two subtypes and exactly 0 for every
  other) and by upstream `derm7pt/dataset.py`.
- **Edition qualifier.** Every mention must read **"dermoscopic (ELM) seven-point checklist,
  Argenziano et al. 1998"**. A distinct naked-eye Glasgow checklist exists with different
  features; conflating them is a substantive error.

Non-clinical instructions in the conditioning text (*"Redundant criteria should be merged or
pruned"*, and the removed `CITATION UNVERIFIED` line) must be identified as **instructions to the
agent**, not clinical content. The first is retained deliberately; the `distractor` perturbation
carries the identical sentence, so it does not discriminate between arms.

### 9.2 `H2` is NOT IDENTIFIABLE (PD-05) — binding label

Unless §9.3 succeeds, **every v2 report carries `H2: NOT IDENTIFIABLE`** on:

1. `C2` and `C3` being the same two concepts (`reports/primary_comparisons.json`:
   `"available": false`).
2. The backend being nondeterministic at temperature 0: 8 identical prompts produced 5 distinct
   outcomes (A12), so a single draw per variant cannot separate a guideline effect from noise.
3. The K=10 perturbation experiment finding guideline variants' distributions overlap heavily
   relative to within-variant spread.

**The stated conclusion is:** *the curation stage is not guideline-responsive at the pinned
model scale, so no claim about the value of guideline conditioning can be made with this
pipeline.* This bounds **this pipeline at this model scale**. It is **not** a claim about clinical
guidelines in general.

**A negative result must never be reported as a difference of 0.0000.** That number is
identically zero by construction and is not a measurement.

### 9.3 What would be required to lift the label

All four, fixed now:

1. A model whose proposal stage is **verified reproducible** — 8/8 identical outputs on repeated
   identical prompts, measured and recorded, not asserted.
2. Guideline perturbations with K ≥ 10 draws per variant, reporting the full distribution of
   selections **and** of schema-validation statuses.
3. Pre-specified tests: `P(real == none)`, `P(real == distractor)`, `P(real == real_rotated)`,
   within-variant entropy.
4. Separation exceeding within-variant spread. If it does not, the honest conclusion is that
   sampling noise dominates — a stronger and more useful statement than "the banks coincided".

**The model is not changed for v2.** `ornith-1.5:9b` returned schema-valid partitions 0/3 on
2026-10-10; swapping models is a larger protocol change than the question warrants.

### 9.4 Reproducibility anchor

`concepts/agent_cache.json` is the **only** thing making the committed banks reproducible. Without
it the bank may be 5 or 7 concepts, or a schema failure. This is a limitation of Contribution 2
(auditable agent editing), not only of reproduction, and must be stated as such.

---

## 10. Amendment ledger

### 10.1 v1 amendments — retrospective, carried forward

v1 §13 A1–A12 are reproduced verbatim in `configs/preregistration.md` and classified in
`reports/protocol_deviation_register.md` as POST-HOC (PD-11 … PD-16). **A1–A12 are not v2
protocol and carry no v2 authority.** Summary:

| ID | Subject | Classification |
|---|---|---|
| A1 | Inconsistency strategy C chosen after the first run | POST-HOC |
| A2 | Vascular encoding corrected after a 5.2% reconstruction failure | POST-HOC |
| A3 | `H2` relabelled to its stated estimand | POST-HOC (corrective) |
| A4 | Statistical plan executed rather than asserted | corrective |
| A5 | `revise` removed from edit log; random control made exchangeable | corrective |
| A6 | R3 prunes one member of a duplicate pair | corrective |
| A7 | `IMPLEMENTATION_PLAN.md` written (file deleted in `3b6c87c`) | corrective |
| A8 | `C2` uses the pruned bank, matching v1 §3 | corrective (factor-cleanliness repair) |
| A9 | Pipeline docstring corrected | corrective |
| A10 | Exchangeable contrast added as **secondary** | POST-HOC, honestly labelled |
| A11 | Guideline-sensitivity experiment | POST-HOC |
| A12 | A11's determinism premise **falsified** | POST-HOC, self-disclosing |

### 10.2 v2 amendments

#### A16 — 2026-10-12 — the two declared analyses that were never run are run, and the results move to a second namespace. **PRE-EVALUATION.**

**Written before the `prospective_v2` run is executed.** Recorded here as §10.2 requires, with its
own date and an explicit statement of before/after. Four items, none of which alters a value,
a threshold, an arm definition or an eligibility rule.

**1. Two pre-registered secondary analyses had never been executed.** §5.3 makes S-f
mandatory and §6.4 specifies S-g; neither produced an artifact in Sessions 4–7.

| | declared | status before A16 | confusion it invites |
|---|---|---|---|
| **S-f** prefix-grouped 5-fold AUROC | §5.3, §6.3 | never run | Session 6 ran a **prefix-cluster bootstrap**, which resamples the existing test split. It does not re-partition the pool, so no prefix is held out. Reading one as the other would claim a confound control that was never imposed. |
| **S-g** unfiltered option-A-style re-report | §6.4, §6.3 | never run | Option C's selection effect (PD-18) was disclosed but never quantified. |

Both are now executed. **S-f** partitions the filtered pool into 5 folds grouped by directory
prefix, with the grouping seed **fixed here, before evaluation**, as §5.3 requires. **S-g**
scores the already-fitted frozen models over the unfiltered pool — official train+valid, PD-06
exclusion applied, §5.2 filter **disabled** — with **no retraining and no new selection**. Both
are labelled sensitivity and are never reported as primary.

**2. The results move to a second namespace.** `configs/prospective_v2.json` writes to
`reports/prospective_v2/` and `experiments/prospective_v2/`. Every value it carries over from
`configs/prospective_v1.json` is unchanged, so this is the same protocol executed twice, and the
two runs are therefore comparable. The Session 4–7 outputs are **retained unmodified** and
digest-protected: `reports/prospective_v1`, `experiments/prospective_v1` and `concepts/historical`
are checked before and after every writing stage, and a stage that changes one is a failed
stage. Neither set is overwritten.

**3. Fitted parameters are exported and digest-verified.** `experiments/prospective_v2/checkpoints/`
holds the per-condition linear coefficients and intercepts and the neural `state_dict`s. On a
re-run the linear conditions **must** match exactly; the neural conditions are recorded with the
run-to-run variation already measured (91–110 differing fields, `experiments/interventions_v2/reproducibility.json`)
rather than asserted equal, because `models.train_bottleneck` is not thread-deterministic on CPU.

**4. Figures are generated.** `scripts/render_figures.py` writes them from
`reports/prospective_v2/*.csv|json` using the matplotlib already pinned in `environment.lock`.
The three tracked PNGs from the v1 run have no generator in the tree; they are retained as
history and marked superseded, not deleted.

**Before or after evaluation.** **BEFORE.** No `prospective_v2` stage has been executed at the
time of writing. The A14 run (`prospective_v1`) had already been evaluated, and A16 is written
after it; what makes this prospective is that it precedes every evaluation of the artifacts it
governs.

**What this amendment does not do.** It does not make RQ2 or H2 identifiable, and it does not
restore H1's non-inferiority margin. §9.2's binding label stands unchanged. S-f is a sensitivity
analysis on a grouping key that is not a patient identifier (PD-07), so it bounds the prefix
confound and not patient clustering. S-g quantifies the selection effect already disclosed by
PD-18; it does not repair it.

---

#### A15 — 2026-10-11 — the faithfulness control is redesigned after a design audit; the §6.2 endpoint is replaced. **PRE-EVALUATION.**

**Written before any intervention evaluation on the corrected bundle (374/80/80).** Recorded
first in §10.2 because it is the newest amendment. Full reconstruction, measurements and code
references are in `reports/faithfulness_design_audit.md`; the analysis is fixed in
`reports/statistical_analysis_plan.md`; the implementation is versioned in
`configs/interventions_v2.json`.

**Why this is an amendment and not a footnote.** §6.2 and A10 both accept the §6.8 C
matched-random control as biased and retain it on that basis. The audit establishes something
stronger: **the control does not measure the same intervention as the treatment**, so it is not
a control. A stated bias is a limitation a reader can discount; a control that answers a
different question cannot be carried by one. A10's stated reason for *not* replacing the
primary — that swapping a pre-registered estimand after seeing results is the larger threat —
is accepted in general and overridden here for one reason: **no v1 `targeted − random` number
is deleted, suppressed, or re-labelled.** Both endpoints are computed, both are reported, and
the v1 one keeps its own name.

**1. What the audit measured** (superseded v1 split, `concepts/historical/features_v1`, 79
cases, C1 7-concept bank; the design defect is structural and does not depend on the run):

| Quantity | Value |
|---|---|
| Targeted (saturating) mean loss improvement | `+0.1661` |
| Matched-random control, as implemented | `+0.1271` |
| — of which genuine **correction** component | `+0.1040` |
| — of which **reinforcement** component (already-correct concepts) | `+0.0270` |
| Reported §6.2 endpoint `targeted − random` | `+0.0411` |
| Share of the endpoint supplied by the non-exchangeable component | **≈69%** |
| Measured `control_noop_rate` | `0.5837` |

**2. Three findings, each independently sufficient.**

- **F15-a — the "near-no-op" characterisation is false.** An intervention on a concept the
  model already predicted correctly writes a hard one-hot at that level, which moves probability
  *toward* the truth. Measured mean improvement `+0.0173`, positive in **78.6%** of cases. It is
  a reinforcement intervention, not a null one, and it is systematic rather than noise. The
  existing disclosure in `faithfulness.py` describes it as "a near-no-op … biases `targeted − random`
  upward" — right in direction, wrong in mechanism and wrong by a factor of ~3 in magnitude.
- **F15-b — a second bias runs the opposite way and is unquantified.** The targeted arm corrects
  *every* wrong concept, so the wrong-concept pool has exactly size `k`; a count-matched draw of
  `k` from `K` overlaps it in expectation by `k·(k/K)`. The control is therefore *partially a copy
  of the treatment*, shrinking the endpoint in proportion to `k/K`. The expected
  intervention-weighted already-correct fraction is `1 − Σk²/(K·Σk)`, which is **not** `1 − mean(k)/K`
  because rows with many wrong concepts contribute proportionally more interventions. Measured on
  the corrected bundle the formula predicts the observed rate to within 0.005 in every condition,
  and the control **reproduces the treatment's own intervention in 39–65% of its interventions**
  (`C1` 38.8%, `C3` 53.0%). Neither bias was previously quantified; they partially cancel, which
  is why the endpoint landed near zero.
- **F15-c — the endpoint is uninformative for most conditions.** With the SE of the **mean**
  (not the per-case SD that `PairedDifference.std_error` holds — see F15-d), the v1 endpoint's
  minimum detectable effect at 80% power and α = 0.05 is **0.043–0.112** across the ten conditions,
  against point estimates of −0.0085 to +0.0779. **Eight of ten conditions are below their own
  MDE**, and **8 of 10 intervals span zero**. A null from this endpoint is uninformative for
  almost every condition. The A14 run agrees: `C3` `[−0.0123, 0.1210]`, `C4_nn` `[−0.0603, 0.0463]`.
- **F15-d — a latent defect in the power machinery, found and fixed during this audit.**
  `metrics.paired_mean_difference` sets `PairedDifference.std_error` to the **standard deviation of
  the per-case differences**, not the standard error of their mean — off by a factor of `sqrt(n)`,
  which is ~8× at n ≈ 67. Any MDE computed from that field is wrong. Both endpoints now report
  `standard_error_of_mean`, `per_case_sd_of_difference` and `mde` separately, and the discrepancy is
  asserted in `tests/test_intervention_design_v2.py`. An earlier draft of this amendment claimed
  the v1 MDE was "an order of magnitude" above the effect scale; that figure came from this bug
  and is withdrawn. The corrected comparison is in item 3.

**3. The replacement.** A **corrective-vs-decoy symmetry contrast**. On each eligible case:

- **treatment** — correct one uniformly-drawn concept the model predicted *wrong*, to its
  annotated level;
- **control** — corrupt one uniformly-drawn concept the model predicted *right*, to a uniformly
  drawn level that is **not** its annotated level.

Both arms apply exactly one intervention to one concept, so intervention count is matched
exactly. Selection is **uniform in both arms**, which is what makes the null exact: contrast `= 0`
iff the head's output does not respond to the concept vector at all. The endpoint is
`mean(Δcorrective − Δdecoy)`, positive when the head uses the concept, zero when it does not.
Direction of improvement is **upward**.

This is not the A10 secondary, and does not replace it — A10 stays. A10 requires ≥2 wrong
concepts per case (eligibility 0.7215 for C1, 0.2375 for C3) and corrects exactly one concept
in both arms, so it cannot distinguish "head ignores this concept" from "head ignores concepts
that are already right". The decoy arm is what supplies that half of the design.

Measured pilot on the superseded v1 split: eligibility **0.9494** (75/79); corrective `+0.0754`;
decoy `−0.0827`; symmetry contrast **`+0.1581`**, SE of the mean **`0.0256`**, 95% CI
**`[+0.1089, +0.2093]`**, MDE `0.0716`. The v1 endpoint on the same split gives `+0.0411`,
SE of the mean `0.0332`, MDE `0.0930`. The redesign's benefit is therefore **not** a large variance
reduction — the SE ratio is about **1.3×**, not the order of magnitude first claimed. The benefit
is that the v2 contrast **excludes zero** (`+0.1581` vs an MDE of `0.0716`) where the v1 endpoint
did not (`+0.0411` vs an MDE of `0.0930`), and that its sign has a meaning — a concept-using head
gains on correction and loses on corruption, near-symmetrically — where `targeted − random` has
none. Corrective and decoy effects are near-equal in magnitude, which is the signature of a head
whose concept weights are real and symmetric rather than of an artefact.

**4. Disclosure — the design choice saw outcome data, and that is recorded here rather than
buried.** The pilot in item 3 ran on the **superseded v1 split**, which the PD-02/PD-06 corrections
replaced before the confirmatory run existed. It is a *design-phase* diagnostic, not a test
result, and it informed which design to adopt. It did **not** inform: the hypothesis direction
(which follows from the mechanism, not the number), the eligibility rule, or the analysis. The
**corrected bundle (374/80/80) had not been touched when this amendment was written**, and its
symmetry contrast is the first look. To the extent the pilot made the new endpoint look
favourable, that risk is real and is why A15 keeps the v1 endpoint reported alongside rather than
discarded. Every quantity in item 3 is labelled *pilot* wherever it appears in the audit and the
SAP.

**5. What does not change.** Sec. 5.2 option C, Sec. 5.3 (resampling unit, no patient identifier,
prefix-clustered sensitivity S1), Sec. 5.4 eligibility, the classification endpoint, the banks,
the encoder, the splits, model selection, and the A10 secondary. No model is retrained and no
test-set quantity enters any selection decision.

**6. Undisclosed defect this amendment does NOT fix.** Interventions write a **hard one-hot** into
a head trained on **soft** concept distributions (measured mean max-probability 0.806; only 9.4%
of blocks exceed 0.99; mean L1 displacement 0.749). Every intervention in every arm is therefore
off-manifold. This is a shared distortion rather than an asymmetry, so it does not by itself
invalidate the contrast, and it is **recorded as a measured limitation with a displacement-matched
robustness arm** rather than silently fixed: changing the intervention reference value would be a
second protocol change stacked on this one.

#### A14 — 2026-10-11 — the corrected case set is executed and the prospective run is specified. **PRE-EVALUATION.**

**Written before any prospective test-split evaluation is executed.** Recorded here as §10.2
requires, with its own date and an explicit statement of before/after.

**What changed.** A13 replaced the `C2` procedure and revised RQ2 to RQ2′. This amendment executes
the §4 preconditions that A13 left open, and fixes the parameters of the run that A13's banks will
be evaluated under. Four items.

1. **§4.1 executed — the loader reads `*_indexes.csv` as row offsets.** `data.load_metadata` mapped
   official-split membership by `case_num`; upstream `derm7pt/dataset.py` maps it by 0-based row
   offset. The loader now maps by positional row offset and asserts the three index files partition
   every released row exactly once (`data.assert_index_partition`). Measured: 1010 → **1011** rows
   loaded, official-test melanoma 100 → **101**, pool 615 → **616**. The two PD-02 gate tests were
   inverted from asserting the defect to asserting the fix, and a new test asserts the loader's
   per-case assignment matches the row-offset reading case by case.
2. **§4.2 executed — the nine clinical-image cases are excluded inside split construction.** Pool
   616 → **609** (seven of the nine; two are in the official test split), pool melanoma 151 → **149**.
   The exclusion is written to `data/manifests/excluded_non_dermoscopic_cases.csv`.
3. **§4.2 disclosure corrected from 1 melanoma to 3.** §4.2 as written said "the melanoma count
   (1)". Measured against §2.1's own target definition, **three** of the nine are melanoma: case 800
   (primary) and cases 824 and 827 (both `melanoma metastasis`). The figure of 1 counted only the
   primary spelling and excluded metastases, contradicting both the declared target and the
   loader's long-standing behaviour. The label rule is now pinned by test.
4. **Case set after 1–3.** Primary splits **374 / 80 / 80**, melanoma **104 / 22 / 23**; hard-
   bottleneck ceiling 1.0000. All manifests regenerated; the superseded feature caches preserved
   under `concepts/historical/features_v1/`.

**The run this amendment specifies**, in `configs/prospective_v1.json`:

| Item | Value |
|---|---|
| Banks | `concepts/versions/bank_v3_prospective.json`, re-derived by `scripts/derive_prospective_banks.py` |
| Agent calls | **0.** The agent's unpruned outputs are frozen in `bank_v2.json`; only R1/R2/R3 are re-run |
| Seeds | **10** (`0…9`) |
| Empty bank | **unevaluable**, never substituted |
| Representative seed | median **validation** AUROC (was: median test AUROC) |
| Model selection | validation only |
| Outputs | `reports/prospective_v1/`, `experiments/prospective_v1/` |
| Retained | every v1 and v2 artifact, unmodified |

**Why the representative-seed criterion changed.** The v1 pipeline chose which seed's predictions
produced the reported concept metrics by median **test** AUROC (`experiments.run_neural_cbm`). The
choice affects only which trained model's outputs are reported, not which model is trained, so it
is not model selection — but it is a test-derived quantity behind a reporting decision, and §7.2
item 7 rules out "a test-set-derived quantity entering any selection decision". Nominating on
validation removes the reading without changing what is estimable. Test AUROC is still recorded per
seed.

**Before or after evaluation.** **BEFORE.** No prospective test-split evaluation has been executed
under this amendment at the time of writing. §9.2's binding label on H2 is unchanged and this
amendment does not attempt to lift it; `C2` still has no evaluable bank, so the C3-vs-C2 contrast
remains unavailable rather than zero.

**What this amendment does not do.** It does not make RQ2 identifiable. It corrects which cases are
studied and fixes how the run is parameterised. `RQ2′` remains answerable only through `X1` vs `C3`
and `X2` vs `C2`, and both arms converge to the same pruned bank, which is a result about this
pipeline at this model scale and not about guidelines.

#### A13 — 2026-10-11 — the `C2` procedure is replaced, and RQ2 is revised. POST-HOC.

**What changed.**

1. The `C2` ("unconstrained") procedure is replaced. Under v1 it was *the identical pipeline
   with the guideline text withheld*; measurement in `reports/agent_workflow_audit.md` §4 shows
   that withholding the text left the candidate list (the seven checklist criteria), the
   instruction ("cover **the guideline's criteria**") and the worked example (all seven names)
   in place. The arm was guideline-derived by construction, and its label was wrong about what
   it measured. It is replaced by a free-form authoring stage (`agent.author_concepts`) with no
   guideline, no candidate list and no criterion names, followed by a fixed, predeclared
   projection onto the annotated pool.
2. `C3` becomes an *editing* stage (`agent.edit_bank`) over the full annotated bank, with
   `accept` / `revise` / `reject` per concept. `revise` is reintroduced as a real action with a
   before/after pair, replacing the v1 removal recorded in A5.
3. Two attribution arms are added: `X1` (edit, no guideline) and `X2` (author, guideline).
   `C3` vs `C2` differs on three factors and cannot isolate the guideline; `X1` vs `C3` and
   `X2` vs `C2` each differ on one.
4. **RQ2 is revised to RQ2′** (§9.2, `reports/agent_workflow_audit.md` §10): the guideline's
   effect is estimated *within a fixed procedure*, not across two procedures.
5. `K = 10` independent draws per agent arm with the cache bypassed, and the reported draw
   chosen by a rule fixed in advance
   (`modal_agent_output_bank_over_valid_draws_ties_to_lowest_draw_index`).

**Before or after evaluation.** **POST-HOC.** The v1 banks, logs and cache are historical
results and are preserved unchanged in `concepts/historical/` with hashes; they are not
overwritten. No v2 test-split evaluation has been run on the new banks, so the amendment is
recorded before any confirmatory evaluation of them — but it is recorded after the v1
evaluation it replaces, and it is labelled accordingly.

**Justification.** The v1 contrast was not weak by chance: its two arms could not differ for a
reason attributable to guidance. That was measurable only after the prompt and cache were
inspected directly (`reports/agent_workflow_audit_prompt_v1.txt`). Declaring the v1 result
"no effect found" would have been a statement about the design, not about guidelines.

**What this amendment does not do.** It does not make RQ2 identifiable as a guideline effect.
§9.2's binding label stands; §9.3's requirements are unchanged and remain unmet.

---

## 11. Reporting requirements

Every v2 report must state:

1. **`H2: NOT IDENTIFIABLE`** unless §9.3 has been satisfied.
2. **The guideline edition** as *dermoscopic (ELM), Argenziano et al. 1998*, DOI
   `10.1001/archderm.134.12.1563`, PMID 9875194 — and that the conditioning text is a **summary**.
3. **The inconsistency strategy** (C), the counts removed, and that all primary numbers describe
   filtered cases only.
4. **The inconsistency rate** on the full dataset (50/305 profiles, 16.4%; 306/1011 images, 30.3%)
   and the hard-bottleneck ceiling (0.9209).
5. **The §4.1 index correction** and that official-test numbers are superseded.
6. **The 9 excluded non-dermoscopic cases** (§4.2).
7. **That patient-level independence is unavailable**, that the resampling unit is the lesion, and
   the prefix-grouping confound.
8. **That H1 was withdrawn before testing** — never phrased as tested, met, or failed (§2.5).
9. **That `C-Rule` is the dataset's score field**, not a re-implementation of the published rule.
10. **Eligibility fractions** next to every intervention estimate.
11. **That seed SD ≠ bootstrap CI**, and that n=5 seeds cannot reach α = 0.05.
12. **The cached-response dependency** (§9.4).

---

## 12. Acceptance gate for this protocol

| Criterion | Status |
|---|---|
| Guideline provenance resolved or explicitly limited | **PASS** — resolved (PD-01) + limited (PD-03, §9) |
| Annotation availability established from actual data | **PASS** — 7/7 criteria, 0/7077 cells missing |
| v1 preserved and distinguished from v2 | **PASS** — §1, §10.1 |
| H1 withdrawal recorded; margin not described as tested | **PASS** — §2.5, PD-11 |
| Patient independence not inferred without evidence | **PASS** — §5.3, PD-07 |
| Protocol written before new confirmatory test-set evaluation | **PASS** — this file, 2026-10-11 |
| Preconditions defined and gating | **PASS** — §4 |
| Experimental question answerable as posed | **BLOCKED** — PD-05, §9.2 |

**Session 2 verdict: PASS** on the three acceptance criteria. **BLOCKED** on the study's
experimental objective, which no change to this protocol can fix: guideline conditioning is not
an identifiable independent variable at this model scale with this backend.

The correct next action is **not** another run. It is either a model with verified-reproducible
proposal behaviour (§9.3) or a different independent variable. Reporting a number from the
current pipeline as evidence about guideline conditioning would be the one thing this protocol
exists to prevent.