# Faithfulness Design Audit

**Date:** 2026-10-11 · **Scope:** intervention-based faithfulness endpoint, protocol v1 and v2
**Verdict:** the v1 control is **invalid**, not merely biased. Redesigned under
`configs/preregistration_v2.md` §10.2 A15, implemented in `src/concept_cbm/faithfulness.py`,
analysed in `reports/statistical_analysis_plan.md`, executed by `scripts/run_intervention_audit.py`.

---

## 1. Answer to the question that prompted this audit

> *Determine whether the current null intervention results reflect a genuinely weak model–concept
> relationship, an inadequate control design, or both.*

**Predominantly an inadequate control design.** On the corrected bundle, the retained v1 endpoint
(`targeted − matched-random`) excludes zero in **2 of 10** conditions, and **all 10 conditions sit
below their own minimum detectable effect**. The redesigned endpoint, which controls correctly,
excludes zero in **10 of 10**, with the two arms behaving exactly as a concept-using head must:
correcting a wrong concept reduces loss, corrupting a correct concept increases it, by nearly equal
amounts.

| | v1 `targeted − random` | v2 symmetry contrast |
|---|---|---|
| Conditions excluding zero | **2 / 10** | **10 / 10** |
| Conditions below their own MDE | **10 / 10** | **0 / 10** |
| `C3` point estimate | +0.0551 [−0.0123, +0.1210] | **+0.2816 [+0.1622, +0.4042]** |
| `C3` MDE (80%, α=.05) | 0.0947 | 0.1696 |
| Estimate exceeds own MDE | no | yes |
| Sign interpretable? | **no** — difference of two different interventions | yes — concept sensitivity |

The weak relationship that remains is real but is a statement about effect size, not about whether
the head uses concepts at all: the concept effect is present and symmetric, but too small relative
to `δ_min = 0.05` in 9 of 10 conditions (§13).

**The v1 endpoint is retained, reported, and labelled `retained_historical`.** Nothing was deleted
and no previously reported number changed.

---

## 2. Reconstruction of the existing implementation

| Arm | Function | Reference value | Count |
|---|---|---|---|
| A masking | `mask_one_concept` / `mask_all_concepts` | neutral level 1 (`typical_or_regular`) | 1 / all |
| B targeted correction | `correct_wrong_concepts` | annotated level | every wrong concept |
| C matched random | `random_subset_masks` + `apply_row_masks` | annotated level | `k` = B's per-row count |
| D reporting | `InterventionEffects.summary`, `metrics.paired_mean_difference` | — | — |
| A10 secondary | `select_treatment_concept` + `exchangeable_contrast` | annotated level | exactly 1 per arm |

Arms A–D map to proposal §6.8 A–D; the A10 secondary is the non-degenerate single-concept contrast
added in v1. `faithfulness_test` composes them; `confirmatory.evaluate_result` and
`experiments.evaluate_condition` call it.

---

## 3. Interventions hit the representation the head actually consumes — **PASS**

This was the first thing to verify, because if it were false every number below would be about the
wrong object.

`LinearHead.proba`/`logit` (`models.py:290-303`) and `NeuralHead.proba`/`logit`
(`models.py:313-328`) take the `(N, K·3)` concept-probability matrix **directly**. There is no
intervening re-encoding, no embedding lookup, and no second bottleneck.

Critically, the label head was **fitted on exactly that tensor**: `experiments.run_linear_cbm`
fits `label_head` on `p_train = models.predict_concepts(heads, z["train"])`
(`experiments.py:115-123`), and the neural equivalent is `bottleneck_distributions`
(`confirmatory.py`). So the tensor the interventions write into is the tensor the head consumes and
was trained on. **Verified.**

### 3.1 What *is* wrong: the interventions are off-manifold — **FAIL, undisclosed**

The head is trained on **soft** concept distributions; every intervention writes a **hard one-hot**.

| Measured (corrected bundle, `C1`) | Value |
|---|---|
| Mean max concept probability | 0.806 |
| Fraction of blocks with max probability > 0.99 | 0.1107 |
| Mean L1 displacement, argmax → one-hot | 0.388 |
| Mean L1 displacement, corrective intervention | 1.6079 |
| Mean L1 displacement, decoy intervention | 1.8348 |
| Arms displacement-balanced? | **No** (difference 0.227) |

A one-hot write displaces the block by `2·(1 − p[target])`, so a correction — which moves mass to
a level the model did *not* favour — displaces the representation less than a corruption does.

**This was not disclosed anywhere in protocol v1.** It is a shared distortion affecting both arms
rather than an asymmetry that invalidates a contrast, so it is recorded as a measured limitation
and controlled for by the **displacement-matched robustness arm** (§11.3), which holds: `C3`
`+0.2712 [+0.1464, +0.4036]` against a primary of `+0.2816 [+0.1622, +0.4042]`. The contrast is
carried by *direction*, not by *how far* the representation moved.

It was **not** silently corrected: changing the intervention reference value would be a second
protocol change stacked on A15.

---

## 4. Reference values — **PASS**

Consistently defined and documented, with no per-arm drift:

- All interventions write a hard one-hot over `LEVELS = 3`.
- Masking reference is level 1, named `typical_or_regular`, sourced from `CFG['neutral_level']`.
- Correction reference is the annotated level, which exists only for annotated cases.
- The decoy reference (new in v2) is uniform over the **non-annotated** levels, so it can never
  coincide with the annotation. Asserted in `tests/test_intervention_design_v2.py::TestDecoyArm`.

---

## 5. Control diagnostics — where the null came from

### 5.1 F15-a: the "near-no-op" characterisation is false — **FAIL**

`faithfulness.py` described a control draw landing on an already-correct concept as "a near-no-op
… biases `targeted − random` upward". Measured, on the corrected bundle:

| Condition | Targeted | v1 control | — correction part | — **reinforcement part** | Reinforcement share of interventions |
|---|---|---|---|---|---|
| `C1` | +0.2454 | +0.1347 | +0.1232 | **+0.0101** | 60.7% |
| `C3` | +0.2459 | +0.1375 | +0.1193 | **+0.0194** | 48.8% |
| `X2` | +0.2459 | +0.1278 | +0.1118 | **+0.0168** | 47.0% |
| `C4_nn` | +0.0874 | +0.0878 | +0.0720 | **+0.0139** | 48.6% |

An intervention on an already-correct concept writes a one-hot at a level the model already
favours, which moves probability **toward the truth**. It is a systematic reinforcement effect,
not a null one, and it is **not exchangeable with a correction**. The existing disclosure had the
direction right and the mechanism and magnitude wrong.

### 5.2 F15-b: the control partially reproduces the treatment — **FAIL, previously unquantified**

Because the targeted arm corrects *every* wrong concept, the wrong-concept pool has exactly size
`k`; a count-matched draw of `k` from `K` overlaps it in expectation by `k·(k/K)`.

Expected intervention-weighted already-correct fraction is `1 − Σk²/(K·Σk)` — **not**
`1 − mean(k)/K`, because rows with many wrong concepts contribute proportionally more
interventions. (My first implementation used the naive form; the resulting mismatch against
measurement is what surfaced the error, and the test suite now pins the weighted form.)

| Condition | mean `k` | `K` | expected already-correct | **measured** | control reproduces the treatment in |
|---|---|---|---|---|---|
| `C1` | 1.775 | 7 | 0.6117 | 0.6089 ✓ | **38.8%** |
| `C3` | 0.975 | 3 | 0.4701 | 0.4754 ✓ | **53.0%** |
| `X2` | 0.975 | 3 | 0.4701 | 0.4610 ✓ | **53.0%** |
| `C3_nn` | 1.262 | 3 | 0.3498 | 0.3492 ✓ | **65.0%** |

The formula predicts the measured rate to within 0.005 in **all ten** conditions. **Between 39% and
65% of the v1 control's interventions are ones the treatment also makes.** The control is not an
independent comparator.

### 5.3 The two biases cancel — **why the endpoint landed near zero**

F15-a pushes `targeted − random` **up**; F15-b pushes it **down**. They partially cancel. `C3`'s
`+0.0551` is the residue of two comparable and oppositely-signed defects, and its interval spans
zero. This is the mechanism behind the original null, and it is not visible anywhere in the v1
output.

### 5.4 F15-d: a latent power defect — **found and fixed**

`metrics.paired_mean_difference` sets `PairedDifference.std_error` to the **standard deviation of
the per-case differences**, not the standard error of their mean — wrong by `sqrt(n)`, ≈8× at
n ≈ 67. Any MDE computed from it is wrong. Both endpoints now report `standard_error_of_mean`,
`per_case_sd_of_difference` and `mde` separately, and the distinction is asserted in tests.

An earlier draft of A15 and of the SAP claimed an 11.2× SE advantage for v2 and an MDE of 0.81 for
v1. Both came from this bug and are **withdrawn**. The corrected figures are in §13.

---

## 6. The redesigned control

**Corrective-vs-decoy symmetry contrast.** Per eligible case, per draw:

- **treatment** — correct one **uniformly-drawn wrong** concept to its annotated level;
- **control** — corrupt one **uniformly-drawn correct** concept to a uniformly-drawn
  **non-annotated** level.

Both arms: exactly one intervention, one concept, paired on the case. Selection is **uniform in
both arms** — this is what makes the null exact, and it is why A10's largest-|contribution| rule
is *not* reused here (that rule makes the treatment a maximum by construction and biases upward).

**Why it is non-degenerate.** The arms act on disjoint, non-empty concept sets, so no draw can
return the treatment's own intervention — unlike the restricted-pool draw rejected in A10, which
returns the identical set with probability 1.

**Falsification tests** (`tests/test_intervention_design_v2.py`, all passing):

| Control head | Required | Result |
|---|---|---|
| concept-ignoring (all-zero weights) | exactly 0 | **0.0 exactly**, CI `[0,0]` ✓ |
| level-invariant within block | exactly 0 | **0.0 exactly** ✓ |
| faithful | > 0, excludes 0 | +0.968, CI excludes 0 ✓ |
| **sign-flipped faithful** | **< 0** | **−1.255**, CI entirely below 0 ✓ |

The sign-flipped case matters most: it shows the endpoint is not trivially positive. The
level-invariant case shows the contrast is driven by *level* sensitivity, not by any change in the
concept vector.

---

## 7. Preserved original results

`reports/prospective_v1/` and `experiments/prospective_v1/` are **byte-identical** before and
after this audit, asserted by content digest in the run manifest
(`preserved_namespaces_untouched: true`). The v1 endpoint is recomputed under v2 and reproduces
A14 **exactly in this run for all ten conditions**:

| Condition | A14 recorded | Recomputed under v2 | Match |
|---|---|---|---|
| `C1` | +0.0779 [0.0006, 0.1578] | +0.0779 [+0.0006, +0.1578] | ✓ |
| `C3` | +0.0551 [−0.0123, 0.1210] | +0.0551 [−0.0123, +0.1210] | ✓ |
| `X2` | +0.0644 [−0.0018, 0.1298] | +0.0644 [−0.0018, +0.1298] | ✓ |
| `C4_nn` | −0.0085 [−0.0603, 0.0463] | −0.0085 [−0.0603, +0.0463] | ✓ |

That agreement is **guaranteed for the linear conditions only** (§12) — those reproduce bitwise.
The neural rows matching is a property of this run; neural values move between runs by roughly
±0.01–0.02 in this endpoint, and A14's recorded neural values are one draw from that distribution.

`tests/test_intervention_design_v2.py::TestPreservationOfTheV1Control` fails if any v1 number moves
when the v2 arms are enabled.

**The label is not cosmetic.** `FaithfulnessResult.as_dict` now emits
`"status": "retained_historical"` for the v1 endpoint and adds
`control_noop_rate_is_misnamed`, which states in the output itself that the field is not a no-op
rate.

---

## 8. Eligible cases

Rule (fixed pre-evaluation): a case qualifies when the Sec. 5.4 inconsistency policy accepts it
**and** it has at least one wrong concept **and** at least one correct concept — otherwise one arm
has no available intervention.

| Condition | Inconsistency policy | **Symmetry (v2)** | A10 secondary |
|---|---|---|---|
| `C1` / `C4` | 80/80 (1.000) | **67 (0.8375)** | 39 (0.4875) |
| `C3` / `X1` / `X2` | 80/80 (1.000) | **55 (0.6875)** | 19 (0.2375) |
| `C1_nn` | 80/80 (1.000) | **73 (0.9125)** | 58 (0.7250) |
| `C4_nn` | 80/80 (1.000) | **73 (0.9125)** | 61 (0.7625) |

The linear rows are exact (§12). The neural rows are one draw: neural training varies between runs
(§12), so `C1_nn`'s symmetry eligibility moves within roughly 71–77 across the runs observed, and
its A10 eligibility within roughly 58–60. Both stay well above the A10 level for `C1`/`C4` and far
above A10's figure for the 3-concept banks.

The inconsistency column is **1.000 by construction** — the option-C filter has already removed
every inconsistent profile — which is a consequence of §5.2, not an independent verification. The
symmetry column is the real constraint, and it is far less restrictive than A10's.

---

## 9. Effect definitions and counts

Definitions per the SAP §5.1. Negligibility threshold `1e-6` absolute log-loss, unchanged from v1
so counts stay comparable. Improvements over v1: **probability and logit deltas are now reported
alongside loss**, and counts are reported for both arms.

`C3` (linear, deterministic):

| Quantity | Corrective | Decoy |
|---|---|---|
| mean loss improvement | **+0.1546** | **−0.1270** |
| fraction improved | 0.65 | 0.18 |
| fraction worsened | 0.35 | 0.82 |
| fraction negligible | 0.00 | 0.00 |
| directional hit rate | 0.662 | 0.315 |
| mean logit delta | reported | reported |
| mean probability delta | reported | reported |

`C1`: corrective `+0.1032` (hit 0.589), decoy `−0.0191` (hit 0.358).

The corrective arm improves loss in ~65% of cases and the decoy degrades it in ~82%; directional
hits run 0.66 vs 0.32 for `C3`. This is the signature of a head that reads the concept vector.

---

## 10. Paired comparisons

Every comparison is paired on the case. Both v2 arms intervene on identical rows in every draw
(asserted in `TestDesignInvariants`). `metrics.paired_mean_difference` reuses one set of resampled
case indices for both arms, preserving the covariance. The runner refuses to proceed if the two
arms' eligible-row sets differ.

---

## 11. Uncertainty

### 11.1 Resampling unit

**The case (lesion).** 2000 percentile-bootstrap resamples, seed 0; 100 random controls per case,
seed 7.

### 11.2 Repeated observations from the same patient

**Derm7pt carries no patient identifier**, so no repeated-measures correction is possible and none
is fabricated. `case_id` is populated for 27/1011 rows and maps 1:1 to `case_num` — it is not a
grouping key. Absence of an identifier is recorded as *unavailable*, not as evidence of
independence.

The directory prefix **is** a real grouping variable (0.8218 majority-vote accuracy alone; every
primary test case shares a prefix with train), so a **cluster bootstrap** over prefixes
(`metrics.paired_mean_difference_clustered`) is reported as sensitivity analysis **S1**:

| Condition | Lesion-level CI | Prefix-cluster CI (S1) | Widens? |
|---|---|---|---|
| `C1` | [+0.0728, +0.1720] | [+0.0750, +0.1680] | no |
| `C3` | [+0.1622, +0.4042] | [+0.1600, +0.4091] | no |

**S1 does not materially change the conclusion.** Reported as a sensitivity result, never as the
primary. The prefix confound itself remains — §5.3 holds it constant, it does not remove it.

### 11.3 Robustness arm: displacement-matched

Choosing the decoy's target level to match the treatment's displacement isolates direction from
magnitude: `C1` `+0.1345 [+0.0867, +0.1868]`, `C3` `+0.2712 [+0.1464, +0.4036]`, against primaries
of `+0.1223` and `+0.2816`. The conclusion is unchanged.

### 11.4 Multiplicity

| Family | Size | Correction |
|---|---|---|
| Primary — classification AUROC (C3 vs C0) **and** symmetry contrast | 2, fixed in advance | none; both reported |
| Secondary — v1 endpoint, A10, displacement-matched | 3 per condition | Holm, α = 0.05 |
| Exploratory | any | none; labelled exploratory |

---

## 12. Reproducibility

Measured across **four independent full runs (six run pairs)**, not assumed
(`experiments/interventions_v2/reproducibility.json`).

| | Worst case across 6 pairs |
|---|---|
| Numeric fields compared | 1405 |
| Differing fields — **LINEAR conditions** | **0** |
| Differing fields — NEURAL conditions | **110** (per-pair range 91–110) |

**LINEAR conditions are bitwise reproducible.** `C1`, `C3`, `C4`, `X1` and `X2` produced zero
differing fields in every pair. This is the family the primary claims rest on.

**Neural conditions are not reliably reproducible.** Every pair differed, by 91–110 fields. The
intervention path is pure NumPy under fixed seeds and *is* deterministic given a model; the source
is `models.train_bottleneck`, whose torch thread scheduling is not deterministic — consistent with
preregistration_v2 §10.1 A12, which already falsified a determinism premise in this project.

**A methodological note worth recording.** An earlier two-pass version of this check returned
`identical=True`, and a three-run comparison found one matching pair. Both were coincidence: with
four runs, every pair differs for the neural conditions. A single matching pair was therefore
**rejected as evidence of determinism**, and the gate was changed to require zero differing fields
across *all* pairs. Reporting "reproducible" from two runs would have been wrong.

---

## 13. Power and sample adequacy

MDE = `(z₁₋α/₂ + z_power) · SE of the mean`, α = 0.05, power = 0.8. `δ_min = 0.05` log-loss per
eligible case, fixed before evaluation.

Linear rows are exact (§12); neural rows are one draw.

| Condition | Estimate | SE of mean | MDE | Estimate > MDE? | Excludes 0? | Resolves `δ_min`? |
|---|---|---|---|---|---|---|
| `C1` | +0.1223 | 0.0261 | 0.0730 | yes | yes | no |
| `C3` | +0.2816 | 0.0605 | 0.1696 | yes | yes | no |
| `X2` | +0.2687 | 0.0598 | 0.1676 | yes | yes | no |
| `C4_nn` | +0.0552 | 0.0162 | 0.0453 | yes | yes | **yes** |
| `C3_nn` | +0.1296 | 0.0253 | 0.0707 | yes | yes | no |

**Finding on adequacy — reported, not resolved by lowering the bar.**

1. **Every estimate exceeds its own MDE.** The primary endpoint is adequately powered to detect an
   effect of the size it observed.
2. **Only 1 of 10 conditions resolves `δ_min = 0.05`** (`C4_nn`; the neural figures move run to
   run, see §12). The study is **underpowered for the pre-specified practically important
   threshold**, even though it can detect its own effect. The honest reading: the concept effect is
   clearly present, but its magnitude cannot be pinned down to 0.05 log-loss per case with 80 test
   cases.
3. **The sample size that would resolve `δ_min`** is
   `n × (MDE / δ_min)²`. For `C3`: `55 × (0.1696/0.05)² = 633` eligible cases; for `C1`,
   `67 × (0.0730/0.05)² = 143`. Against 80 test cases this is a 2–8× increase in the eligible pool.
   Options: the 393-case reporting split (reporting-only, never selectable), or additional data.
4. **The threshold was not moved after the fact.** `δ_min` was fixed in
   `configs/interventions_v2.json` before the run and is unchanged. §7 of the SAP discloses that
   the design pilot reported `+0.158`, so the threshold is known to sit below the observed effect;
   what that disclosure protects is the narrower claim that **no threshold, arm definition,
   eligibility rule, seed or resample count changed after the evaluation.**

---

## 14. Limitations

1. **The intervention is off-manifold** (§3.1). Controlled for, not fixed.
2. **No patient identifier**, so all intervals are lesion-level and may understate uncertainty if
   lesions cluster. The prefix-cluster sensitivity interval does not widen, but the prefix batch
   confound is shared between train and test and is not removed.
3. **Nondeterminism in neural conditions** (§12). Linear results are exact; neural are not.
4. **Underpowered for `δ_min`** in 8 of 10 conditions (§13).
5. **One seed per condition for the neural representative** — seed-level spread is not carried in
   the intervention endpoints.
6. **The design choice saw outcome data** (A15 §4). The pilot ran on the superseded v1 split and
   informed which design to adopt. The non-exchangeability argument in §5 stands on its own
   without outcome data, but the pilot did make the new endpoint look favourable, which is why the
   v1 endpoint is retained and reported alongside rather than discarded.
7. **The prefix confound is held constant, not removed** — inherited from §5.2 option C.

---

## 15. Deliverables

| Artefact | Path |
|---|---|
| This audit | `reports/faithfulness_design_audit.md` |
| Statistical analysis plan | `reports/statistical_analysis_plan.md` |
| Versioned intervention configuration | `configs/interventions_v2.json` |
| Amendment | `configs/preregistration_v2.md` §10.2 A15 |
| Implementation | `src/concept_cbm/faithfulness.py`, `src/concept_cbm/metrics.py` |
| Tests | `tests/test_intervention_design_v2.py` (33 tests) |
| Runner | `scripts/run_intervention_audit.py` |
| Results | `reports/interventions_v2/`, `experiments/interventions_v2/manifest.json` |

**Acceptance gate.** Targeted and random interventions are now implemented according to a
defensible, prespecified comparison: count-matched exactly, paired on the case, uniform selection
in both arms, with a null that is exact and verified by four falsification controls including a
sign-flip. The uncertainty estimates are reproducible for every linear condition and their
nondeterminism is measured and attributed for the neural ones. A null would have been an
acceptable result; an invalid control is not — and the v1 control is reported as invalid.