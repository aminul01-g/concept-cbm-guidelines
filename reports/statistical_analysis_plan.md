# Statistical Analysis Plan — Intervention-Based Faithfulness (protocol v2)

**Version:** `interventions_v2` · **Date:** 2026-10-11
**Status:** FIXED BEFORE EVALUATION of the corrected bundle (train 374 / valid 80 / test 80).
**Governs:** `configs/interventions_v2.json` · **Amendment:** `configs/preregistration_v2.md` §10.2 A15
**Audit:** `reports/faithfulness_design_audit.md`

---

## 0. Standing statement about what this document is

This plan is written before the corrected bundle is evaluated. It therefore fixes, in advance:
the intervention reference values, the arm set, the eligibility rule, the primary endpoint and
its direction of improvement, the multiplicity handling, the resampling unit, the seeds, the
resample counts, and the power threshold.

**One disclosure, made here rather than buried.** A design-phase pilot measured the non-exchangeability
of the protocol-v1 control and compared candidate designs. It ran on the **superseded v1 split**
(`concepts/historical/features_v1`, 79 cases), which the PD-02/PD-06 corrections replaced before
the confirmatory run existed. Pilot quantities appear below and in the audit labelled **pilot**,
and in every case they come from that superseded split and not from the corrected bundle. The
corrected bundle had not been touched when this plan was written; its intervention results are
the first look. A15 §4 records this at the same level of detail.

The pilot influenced *which design to adopt*. It did not influence the direction of the hypothesis
(which follows from the mechanism), the eligibility rule, the seeds, the resample counts, or the
power threshold. §7 records the one place where that separation is imperfect and states what is
being protected.

---

## 1. Analysis populations

| Population | Definition | Source |
|---|---|---|
| Primary | train 374 / valid 80 / test 80, PD-02 row-offset convention, PD-06 nine non-dermoscopic cases excluded, Sec. 5.2 option C asymmetry | `configs/prospective_v1.json` §case_set; A14 |
| Conditions | C1, C3, C4, X1, X2 and their `_nn` variants; C2 and C2_nn reported `unevaluable` | `configs/prospective_v1.json` §banks |
| Reporting split | official_test, n = 393 | never used for selection |

C2 is unevaluable because its bank is empty. No substitute bank is used. This is unchanged from A14.

**No model is retrained for this plan.** The frozen linear and neural bottlenecks from the A14 run
are reloaded from the same bundle and re-evaluated under the new intervention arms. No test-set
quantity enters any selection decision: bank construction, pruning, hyperparameter choice and
representative-seed nomination all consumed train/valid statistics only, and none of them changes.

---

## 2. Intervention arms

All five arms, their reference values and their status are in `configs/interventions_v2.json` §arms.
Summary:

| Arm | Status | Intervenes on | Writes |
|---|---|---|---|
| A masking (one / all) | secondary | any | neutral level 1 |
| B targeted correction | secondary | every wrong concept | annotated level |
| C random v1 | **retained_historical** | k drawn from the whole bank, k matched | annotated level |
| C2 decoy control | **primary control** | one *correct* concept | uniformly drawn non-annotated level |

**C is retained, not deleted.** Its results are computed and reported under the same names as
before. A15 finding F15 documents why it is no longer primary.

### 2.1 Interventions are applied to the trained representation

Verified and re-verified in the audit: `LinearHead.proba`/`logit` (`models.py:290-303`) and
`NeuralHead.proba`/`logit` (`models.py:313-328`) take the `(N, K·3)` concept-probability matrix
directly, and the label head was fitted on exactly those soft distributions
(`experiments.py:119-123`, `confirmatory.py`). There is no intervening tensor.

**Recorded limitation, not corrected.** Interventions write a hard one-hot into a representation
whose blocks are soft (pilot: mean max-probability 0.806, 9.4% of blocks above 0.99, mean L1
displacement 0.749). Every intervention in every arm is off-manifold. This is a shared distortion,
not an asymmetry, so it does not by itself invalidate the contrast. It is carried as a limitation
with a displacement-matched robustness arm (§5.3).

---

## 3. Primary endpoint

**`corrective_vs_decoy_symmetry`.** On each eligible case, in each of 100 random draws:

- **treatment** — correct one uniformly-drawn wrong concept to its annotated level;
- **control** — corrupt one uniformly-drawn correct concept to a uniformly-drawn non-annotated level.

Both arms apply exactly one intervention to one concept, so intervention count is matched exactly.
Both arms intervene on the same row in every draw, so the comparison is paired.

```
endpoint = mean_over_draws_and_cases[ (L_before − L_after_corr) − (L_before − L_after_decoy) ]
```

**Direction of improvement: upward.** **Null: 0.**

| Contrast | Value | Meaning |
|---|---|---|
| `> 0` | positive | the head responds to the concept vector, and responds more to corrective than to corrupting interventions |
| `= 0` | null | the head's output does not respond to the concept vector |
| `< 0` | negative | the head responds more to corrupting than to corrective interventions |

**Why uniform selection in both arms is required.** Selecting the treatment concept by largest
`|contribution|` (A10's rule) makes the treatment magnitude a maximum by construction and biases
the contrast upward. Uniform selection in both arms is what makes the null exact.

**Why it is non-degenerate.** The treatment and control act on disjoint, non-empty concept sets.
No draw can return the treatment's own intervention. Unlike the restricted-pool draw rejected in
A10, this contrast is a measurement, not an identity. `tests/test_faithfulness.py` asserts that a
concept-ignoring head returns exactly 0 and that the endpoint is not identically zero.

---

## 4. Eligibility

A case is eligible for the primary endpoint when, within the bank's annotated concepts,

1. `data.faithfulness_eligible_mask` is true — the Sec. 5.4 inconsistency policy (option C), which
   is **1.0000 by construction** under the applied filter and is therefore not an independent
   verification; and
2. the case has **at least one wrong concept AND at least one already-correct concept** — otherwise
   one of the two arms has no available intervention.

Criterion 2 is a design requirement, not a filter chosen for its result. Pilot eligibility on the
superseded split was 0.9494. **The corrected bundle's eligibility fraction is reported beside every
estimate**, as A10 requires of its own secondary.

Eligibility uses only the model's own predictions and the annotations — no test-set quantity that
could constitute a selection decision enters it, and the rule was fixed before evaluation.

---

## 5. Effect quantities

### 5.1 Definitions

| Quantity | Definition |
|---|---|
| `loss` | binary cross-entropy of the target class; lower is better |
| `loss_improvement` | `loss_before − loss_after`; positive means the intervention reduced loss |
| `logit_delta` | `logit_after − logit_before`; class-1 logit |
| `directional_hit` | `logit_delta · (2·y_true − 1) > 0` |
| `probability` | class-1 probability from the same trained head |

**Negligibility threshold: `1e-6` absolute log-loss**, carried unchanged from protocol v1 so that
improve / worsen / negligibly-change counts stay comparable across versions. This is a numerical
floor, not a clinical one, and is reported as such.

Per arm and per concept, the counts and fractions reported are: `n`, mean, median, sd,
`fraction_improved` (`> 1e-6`), `fraction_worsened` (`< −1e-6`), `fraction_negligible`, and
`directional_hit_rate` — on loss, on probability, and on logit.

### 5.2 Pairing

Paired comparisons wherever the same cases are evaluated under both intervention conditions — which
is every comparison in this plan. `metrics.paired_mean_difference` applies one set of resampled
case indices to both arms in every replicate, preserving the covariance. The v2 runner additionally
asserts that the two arms share an identical eligible-row set before it computes anything.

### 5.3 Robustness arms

- **Displacement-matched symmetry** (secondary). The decoy target level is chosen to match the
  treatment's displacement magnitude, isolating *direction* from *magnitude*. Reported with the
  per-arm displacement profile either way, so a reader can see whether the primary contrast is
  carried by how far the representation moves or by which way it moves.
- **Prefix-cluster bootstrap** (sensitivity S1). See §6.2.

---

## 6. Uncertainty

### 6.1 Resampling unit

**The case (lesion).** 2000 resamples, percentile interval, bootstrap seed 0, random-control
seed 7, 100 random controls per case.

Derm7pt carries **no patient identifier**. `case_id` is populated for 27/1011 rows and parses as
the case's own concatenated image numbers, mapping 1:1 to `case_num` — it is not a grouping key.
**Absence of an identifier is recorded as unavailable, not as evidence of independence.** No
repeated-measures correction is possible because no reliable grouping key exists, and none is
fabricated.

### 6.2 Clustering sensitivity (S1)

The directory prefix is a real grouping variable: it reaches 0.8218 majority-vote accuracy alone,
9 of 35 prefixes are single-class, and every primary test case shares a prefix with train. Lesion-level
intervals may therefore understate uncertainty if lesions cluster within a prefix.

S1 repeats the primary endpoint under a **cluster bootstrap** resampling prefixes with replacement
and then all cases within each drawn prefix. **Reported as a sensitivity analysis, never as the
primary result.** If the clustered interval is materially wider, that is the more honest
uncertainty statement and is reported alongside the primary.

### 6.3 Multiplicity

| Family | Size | Correction |
|---|---|---|
| Primary — classification AUROC (C3 vs C0) **and** `corrective_vs_decoy_symmetry` | 2, fixed in advance | none; both reported |
| Secondary — A10 single-concept contrast, v1 `targeted − random`, displacement-matched symmetry | 3 | **Holm**, α = 0.05 |
| Exploratory | any | none; labelled exploratory, excluded from confirmatory claims |

The primary family is not selectable after the fact. `configs/interventions_v2.json` §multiplicity
is the binding copy of this table.

---

## 7. Power and sample adequacy

MDE = (z₁₋α/₂ + z_power) · SE_bootstrap, with α = 0.05 two-sided and power = 0.8.

**Minimum practically important effect: `δ_min = 0.05` target-class log-loss per eligible case**,
fixed before evaluation of the corrected bundle. Justification: 0.05 log-loss is roughly a 5%
relative change in the odds of the predicted class, the smallest change distinguishable above a
lesion's own annotation noise.

**Disclosure.** The design pilot reported a symmetry contrast of +0.158, so this threshold is known
to sit comfortably below the observed effect. Recording it does not make it a-priori in the strict
sense. What the threshold actually protects is narrower and is stated as such: **no threshold, arm
definition, eligibility rule, seed or resample count will be changed after the corrected-bundle
evaluation.** The MDE and the achieved interval width are reported regardless of the result, so a
reader can recompute adequacy independently.

**Pilot power comparison** (superseded v1 split, C1 7-concept bank, n = 79). *Both endpoints use
the SE of the mean; `PairedDifference.std_error` holds the per-case SD and must not be used for
this — see F15-d.*

| Endpoint | Estimate | SE of mean | 95% CI | MDE(80%, α=.05) | Excludes 0 |
|---|---|---|---|---|---|
| v1 `targeted − random` | +0.0411 | 0.0332 | [−0.023, +0.107] | **0.0930** | no |
| v2 symmetry contrast | +0.1581 | 0.0256 | [+0.109, +0.209] | **0.0716** | **yes** |

The SE ratio is about **1.3×**. The redesign's benefit is **not** primarily variance reduction —
it is that the v2 contrast excludes zero where the v1 endpoint did not, and that its sign is
interpretable. An earlier draft of this plan reported an 11.2× SE ratio and an MDE of 0.81 for the
v1 endpoint; both came from reading the per-case SD as the SE of the mean and are **withdrawn**.

**If the corrected-bundle evaluation is underpowered**, the plan requires: report the limitation
explicitly with the MDE; state what sample size would be needed for `δ_min`; consider additional
data or a justified redesign. **It does not permit lowering the standard after inspecting results.**

### 7.1 A defect in the power machinery, found during this audit

`metrics.paired_mean_difference` populates `PairedDifference.std_error` with
`observed.std(ddof=1)` — the **standard deviation of the per-case differences** — not the standard
error of their mean. Any MDE derived from it is too large by a factor of `sqrt(n)` (≈8× at n ≈ 67).
Both endpoints now report `standard_error_of_mean`, `per_case_sd_of_difference` and `mde` as
separate fields, computed where the per-case differences are in scope, and the distinction is
asserted in `tests/test_intervention_design_v2.py`. **The previously reported `se` values in
`reports/prospective_v1/results_test.csv` are unaffected numerically** — they are simply labelled
as the SD they have always been.

---

## 8. What is reported, whatever the result

1. Both the v2 primary endpoint and the retained v1 `targeted − random`, with intervals, for every
   evaluable condition.
2. The v1 control **decomposed** into its correction and reinforcement components, so the defect
   is measured on the corrected bundle and not merely asserted from the pilot.
3. Eligibility fraction beside every estimate.
4. Improve / worsen / negligibly-change counts on loss, probability and logit.
5. Per-arm displacement profiles.
6. MDE, achieved interval width, and the prefix-clustered sensitivity interval.
7. A statement of which pre-registered quantities were fixed before evaluation and which were not.

**A null is an acceptable result. An invalid control is not** — and the v1 control, though
retained, is reported as invalid rather than as a null finding.