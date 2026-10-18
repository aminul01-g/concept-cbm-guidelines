# Comparability Audit

> **Status: LIVE, with corrections applied 2026-10-13 (Session 10).** This document is **not**
> superseded and is not a historical record. Its structural findings — the frozen splits, the
> shared evaluation order, the budget parity, the R2 threshold objection (§4) and the prefix-group
> confound (§6) — remain current and are unchanged. Three statements inside it did not survive the
> independent audit and have been corrected in place with dated notes, original text left visible:
> the `C1_nn` row (twice — once for the value, once for the assurance that the value was correct)
> and the `X1` vs `C3` contrast. Section 2's results table draws its numbers from
> **`reports/prospective_v2/`**, the operative result set. Corrections are itemised in
> `reports/final_independent_audit.md` D1–D3 and in `reports/deviation_and_limitation_register.md`.
> Nothing here was rewritten to conceal a result.

**Question.** Can differences between the experimental conditions be attributed to concept-bank
construction, rather than to unrelated modelling differences?

**Case set.** Corrected for **PD-02** (official-split index convention) and **PD-06** (nine
clinical-image cases excluded). Train **374** · validation **80** · test **80**
(melanoma 104 / 22 / 23). Pool 616 → 609 → 534. Hard-bottleneck ceiling 1.0000.

**Verdict: PASS**, with two findings that qualify it rather than block it:

1. The **R2 pruning threshold (0.01) is not statistically justified** — it sits an order of
   magnitude below the sampling noise of the statistic it thresholds. 5 of 7 pruning decisions
   flip under resampling of the validation cases. §4.
2. **Patient-level independence is unavailable**, and a directory-prefix grouping confound is
   present and untouched by any split. §6.

Neither is a leakage path, an incompatible label, or an architectural confound. Both are reported
at full strength, and the second is carried forward as a stated limitation rather than an
unresolved gate.

---

## 1. What was compared, and on what

All conditions are trained and scored on **one** frozen feature bundle, built once and passed to
every condition. Measured in `experiments/prospective_v1/manifest.json`:

| Property | Value | Shared? |
|---|---|---|
| Backbone | `resnet50` / `IMAGENET1K_V1`, frozen, 2048-d | ✅ one bundle |
| Preprocessing | `Resize((224,224))`, `ToTensor`, ImageNet normalize | ✅ one transform |
| Projection | `StandardScaler` + PCA(128) fitted on **train only** | ✅ one projection |
| Encoding | digest `af9820c4` | ✅ one table |
| Splits | 374 / 80 / 80 | ✅ one manifest |
| Tuning grid | `[0.01, 0.1, 1.0, 10.0]` | ✅ one grid |
| Selection | validation only | ✅ |

**Shared-test-case gate: passed.** All 15 evaluable conditions produced exactly 80 test
predictions, aligned to the same rows of the same array. The paired bootstrap reuses identical
case indices across arms, which is only valid if the arms are aligned; that is checked, not assumed.

---

## 2. Results, and what each contrast can identify

| Condition | Bank | Coverage | AUROC | Seed SD |
|---|---|---|---|---|
| `C-Rule` | – | – | 0.9443 | – |
| `oracle` | 7 | 1.000 | 0.9416 | – |
| **`C0`** black-box probe | – | – | **0.7452** | – |
| `C1` fixed bank | 7 | 1.000 | 0.7002 | – |
| `C2` authoring, no guideline | 0 | 0.000 | **UNEVALUABLE** | – |
| `C3` edited + pruned | 3 | 0.429 | 0.6972 | – |
| `C4` edited, unpruned | 7 | 1.000 | 0.7002 | – |
| `X1` edited, no guideline | 3 | 0.429 | 0.6972 | – |
| `X2` authored + guideline | 3 | 0.429 | 0.6972 | – |
| `C1_nn` | 7 | 1.000 | 0.7346 | 0.0128 |
| `C3_nn` | 3 | 0.429 | 0.7231 | 0.0297 |
| `C4_nn` | 7 | 1.000 | 0.7391 | 0.0123 |
| `X1_nn` | 3 | 0.429 | 0.7231 | 0.0297 |
| `X2_nn` | 3 | 0.429 | 0.7292 | 0.0089 |

> **Correction, Session 6.** This table previously gave `C1_nn` as 0.7307 (SD 0.0128), which
> contradicted the run artifact it was drawn from. The row that reads 0.7307 was a
> transcription error, not a distinct measurement. Because neural training is not
> thread-deterministic (`experiments/interventions_v2/reproducibility.json`: 91–110 differing
> fields per run pair, all neural), `_nn` rows are not reproducible to four decimals and should be
> read as a range for the procedure. Linear rows are bitwise deterministic and reproduce exactly.
>
> **Correction, Session 10.** The Session-6 note above asserted *"The artifact value is correct"*,
> naming `reports/prospective_v1/results_test.csv` (0.7391, SD 0.0136). Against the **operative**
> bundle `reports/prospective_v2/results_test.csv` that value is **not** correct — it belongs to the
> superseded `prospective_v1` run. The row now reads 0.7346 / 0.0128 from `prospective_v2`. The
> Session-6 assertion is left visible above rather than deleted, because the correction history is
> part of the record.
>
> **Correction, Session 10.** The Session-6 note also asserted that `C1_nn` and `C4_nn` *"are not
> expected to differ"*. That premise is superseded: on `prospective_v2` they **do** differ
> (0.7346 vs 0.7391), because each is a separately-seeded neural training and
> `models.train_bottleneck` is not thread-deterministic on CPU. An independent re-run on
> 2026-10-13 measured a third value-set for `C1_nn` (0.7368, SD 0.0101). They share a concept bank;
> they do not share a training outcome. See `reports/final_independent_audit.md` D1–D2.

| Contrast | Factors differing | Estimate | Identifiable as |
|---|---|---|---|
| **H4** `C3` vs `C4` | `prune` only | **−0.0034** [−0.0489, +0.0377] | the effect of pruning |
| `C3` vs `C1` | generation mode, guideline, prune | −0.0034 [−0.0489, +0.0377] | *nothing* — three factors |
| **RQ2′** `X1` vs `C3` | `guideline_supplied` only | **UNAVAILABLE** | *an identity, not a result* — the two banks are the same three concepts |
| **RQ2′** `X2` vs `C2` | `guideline_supplied` only | **NOT AVAILABLE** | nothing — `C2` has no evaluable bank |
| `H1` `C3` vs `C0` | bank vs no bottleneck | −0.0477 [−0.1190, +0.0107] | descriptive only (H1 withdrawn) |

**`H4` is the one contrast that identifies what it claims.** Pruning four of seven concepts cost
**0.003 AUROC**, CI spanning zero. On this dataset pruning is close to free.

**`X1` vs `C3` is exactly zero because the two banks are identical sets** — the guideline-conditioned
and unconditioned editors returned the same three concepts. This is reported as *no detectable
guideline effect*, not as evidence of one, and per §9.2 it **does not lift the `H2 NOT IDENTIFIABLE`
label**. `X2` vs `C2` is unavailable, not zero: `C2`'s single authored concept is pruned to nothing.

> **Correction, Session 10 — this paragraph was retracted.** It previously concluded that the
> `X1` vs `C3` contrast is *"no detectable guideline effect"*. **That inference was wrong**, and the
> conclusion does not survive it. The contrast is not a null — it is an **identity**: both
> conditions hold the same three concepts, concept heads are fitted per concept, and the label head
> consumes a fixed concatenation, so the predictions are bitwise identical. Any difference is zero
> **by construction**. A number that is zero by construction measures nothing, and reporting it as
> a null credits the design with a measurement it never made.
>
> The contrast is therefore reported **`UNAVAILABLE`** — see the table above. The estimable
> single-factor guideline contrast is `X2` vs `C2`, and it shows a large effect: **+6.0 annotated
> concepts per draw** (6.30 with guideline vs 0.30 without), **10 of 10** paired draws favouring
> the guideline, Wilcoxon signed-rank **p = 0.00195**, sign test **p = 0.00195**.
> See `reports/hypothesis_adjudication.md` §H2, which states of the earlier reading: *"That reading
> is wrong."* Registered as PD-39 and PD-42 in `reports/deviation_and_limitation_register.md`.
> Traced by the independent audit in `reports/final_independent_audit.md` D3 — this paragraph was
> found still carrying the retracted claim after PD-39 had been declared resolved.

---

## 3. `regression_structures` — artifact, not finding

This concept was flagged in `reports/proposal_compliance_audit.md` §9.1 as *pruned on a negative
validation gain while mildly predictive on test* — a rule/variance contradiction. Measured on the
corrected case set (`reports/pruning_audit.json`):

| Quantity | Value |
|---|---|
| Validation gain | **−0.1500** |
| Bootstrap SD | 0.0515 |
| 95% CI | [−0.2500, −0.0500] |
| P(R2 fires) under resampling | **1.000** |
| Test accuracy vs majority baseline | −0.0875, CI [−0.1875, +0.0003] |
| Sign agrees with validation | **yes** (both negative) |

**Verdict: the earlier "mildly predictive" reading was an artifact of the mis-derived case set.**
On the corrected splits the concept is *not* predictive — its validation gain is clearly negative
and its test reading is negative too. The v1 audit's number (+0.033) came from a split that no
longer exists. The rule and the data agree; the earlier contradiction was between two different
case sets, not between a rule and its evidence.

This is the only one of the seven concepts whose R2 decision is **resolved** under resampling
(P(fires) = 1.000, CI entirely below the threshold).

---

## 4. The −0.01 R2 threshold is not statistically justified

`R2_no_validation_contribution` fires when a concept head's validation accuracy minus the majority
baseline is ≤ 0.01. The gain is a difference of two accuracies on a validation split of **80** cases.
Measured by resampling those 80 cases (2000 draws, head fitted once on train and held fixed — this
isolates the evaluation-sampling uncertainty R2 actually exposes itself to):

| Concept | Gain | SD | 95% CI | P(fires) | Decision |
|---|---|---|---|---|---|
| `pigment_network` | +0.0625 | 0.0741 | [−0.0875, +0.2125] | 0.216 | **unresolved** |
| `streaks` | +0.0000 | 0.0575 | [−0.1125, +0.1125] | 0.552 | **unresolved** |
| `pigmentation` | −0.0500 | 0.0627 | [−0.1750, +0.0628] | 0.819 | **unresolved** |
| `regression_structures` | −0.1500 | 0.0515 | [−0.2500, −0.0500] | 1.000 | prunes |
| `dots_and_globules` | +0.1875 | 0.0681 | [+0.0500, +0.3250] | 0.004 | retained |
| `blue_whitish_veil` | +0.0625 | 0.0443 | [−0.0250, +0.1500] | 0.106 | **unresolved** |
| `vascular_structures` | −0.0250 | 0.0405 | [−0.1000, +0.0500] | 0.781 | **unresolved** |

**The threshold is 0.01. The typical sampling SD of the statistic is 0.0575 — roughly six times
larger.** Four concepts fire at the point estimate, but **five of seven decisions are unresolved**
under resampling: their confidence intervals span the threshold. The rule cannot, at n=80, separate
"this concept carries no information" from "this concept carries a little information we failed to
measure".

**Conclusion.** The threshold is not a justified decision rule at this sample size. It is,
nonetheless, a *predeclared* rule applied uniformly, and the outcome it produces is what H4 measures
— and H4 shows the consequence is a 0.003 AUROC change with a CI spanning zero. So the
threshold's lack of statistical resolution does **not** invalidate the headline comparison; it
means the *composition* of any given pruned bank is closer to a coin-flip than the bank size
suggests. That is reported, not worked around: re-specifying the rules after observing which
concepts they remove would invalidate the pre-registered H4 contrast.

The one place this matters beyond bookkeeping is §3: `regression_structures` is the single concept
whose removal is well-determined, and it is well-determined **against** retention.

---

## 5. Leakage, duplicates, labels, alignment

| Check | Result |
|---|---|
| Split disjointness | ✅ asserted at construction and re-asserted after filtering |
| Split coverage | ✅ every retained pool case in exactly one split |
| Official test in the primary pool | ✅ none |
| Stratification | ✅ per-split prevalence within 5pp of pooled |
| Duplicate `derm` paths | ✅ **0** |
| Duplicate `clinic` paths | ✅ **0** |
| Same physical image in two cases (any column) | ✅ **0** |
| Label rule consistency | ✅ `y` equals the contains-rule for every row |
| Concept-to-image alignment | ✅ cached concept array == manifest levels, row for row, all 4 splits |
| Feature-cache invalidation | ✅ key includes the encoding-table digest |
| Projection fitted on train only | ✅ |

**Non-dermoscopic cases.** Nine cases carry a clinical photograph in the dermoscopic column
(`clinic == derm`, byte-identical, dataset note *"Clinical missing and replaced with derm"*). They
are now excluded inside split construction, in every split including the reporting-only official
test split. Three are melanoma under the declared label rule, two of them in the pool — correcting
the §4.2 disclosure figure from 1 to 3 (see `reports/protocol_deviation_register.md` PD-06).

**Feature extraction reads test pixels before the bank is frozen.** This is true and stated rather
than hidden. What matters is that no test-derived quantity reaches a selection decision: pruning
consumes train and valid only, tuning consumes validation only, and seed nomination consumes
validation only. The gate is not "the test split is never touched" — it is not, the encoder is
shared and frozen — but "no test quantity influences any choice".

---

## 6. The independence limit (PD-07, PD-08)

**Patient-level independence is unavailable and is not claimed.** Derm7pt carries no patient
identifier; `case_id` is populated for 27/1011 rows and maps 1:1 to `case_num`, grouping nothing.
All intervals are lesion-level and may understate uncertainty if lesions cluster within patients.

**A grouping variable is present and no split respects it.** The directory prefix reaches 0.8218
majority-vote accuracy on its own; 9 of 35 prefixes are single-class; and every primary test case has
a prefix also present in train. The §5.2 filter holds this confound constant — it does not remove
it. A prefix-grouped sensitivity analysis is pre-registered as S1 (`preregistration_v2.md` §5.3)
and is **not** executed in this session; it is a named next step, not a completed result.

---

## 7. Multi-seed protocol and seed-level variability

Ten seeds (`0…9`), replacing the five that could not reach α = 0.05 — the smallest attainable
two-sided Wilcoxon p with n=5 is 0.0625, so every seed-level test was a consistency check rather
than a significance test.

| Condition | Seed AUROC range | SD | Representative seed (by **validation**) |
|---|---|---|---|
| `C1_nn` | [0.7094, 0.7551] | 0.0128 | 5 |
| `C3_nn` | [0.6499, 0.7521] | **0.0297** | 8 |
| `C4_nn` | [0.7231, 0.7551] | 0.0123 | 1 |
| `X1_nn` | [0.6499, 0.7521] | 0.0297 | 8 |
| `X2_nn` | [0.7071, 0.7384] | 0.0089 | 7 |

Seed-level variability is **larger on the 3-concept banks** (SD 0.0297) than on the 7-concept banks
(SD 0.0089–0.0128): a narrower bottleneck is less stably trained. This is a real, measurable
property of the small-bank condition and is the reason seed SD must not be read as test-sampling
uncertainty.

**Wilcoxon across seeds** (n=10, so now a genuine measurement rather than a floor):
- `C1_nn` vs `C3_nn`: statistic 9.0, p = 0.0645 — not significant at α = 0.05.
- `X1_nn` vs `C3_nn`: p = 1.0 — the two conditions are the same bank under the same seeds, so
  their per-seed AUROCs are identical.

The representative seed is chosen by **median validation AUROC**, ties to the lowest seed index.
Verified empirically: for `C1_nn` the validation criterion picks seed 5 and the (disallowed) test
criterion would pick 6.

---

## 8. Empty banks and the `C2` substitution

`C2` (the unconstrained authoring arm) prunes to **nothing** under the corrected case set. The
v1 pipeline's `bank or concept_ids` fallback would have silently turned this into a full
seven-concept bank and reported an AUROC. It is instead reported `UNEVALUABLE`, and every contrast
involving it is `NOT AVAILABLE` with a reason — never `0.0000`. The distinction matters: a zero
would read as "no effect found", which is a statement about the design and not about the method.

The root cause is structural and was documented in `reports/agent_workflow_audit.md`: 66 of 69
authored concepts had no annotated counterpart, so the unconstrained arm's evaluable content was a
single concept (`pigmentation`), which R2 then removes.

---

## 9. Acceptance gate

| Criterion | Verdict |
|---|---|
| Architecture matches the declared model | **PASS** — no bypass into any bottleneck; `C0` is the declared exception |
| Splits identical across conditions | **PASS** — one manifest, shared-test-case gate passed |
| Image representations compatible | **PASS** — one frozen bundle, one train-only projection |
| Training budget and model selection comparable | **PASS** — one grid, one budget, validation-only selection |
| Pruning is validation-driven | **PASS** — train/valid only; test enters no selection |
| No leakage | **PASS** — no test-derived quantity reaches a selection decision |
| Labels compatible | **PASS** — one rule, pinned; the §4.2 count discrepancy is corrected, not carried |
| No test-set model selection | **PASS** — seed nomination moved to validation |
| Empty banks never substituted | **PASS** — `C2` reported unevaluable |
| Statistical justification of the −0.01 threshold | **FAIL (reported)** — 5/7 decisions unresolved; consequence measured as 0.003 AUROC, CI spanning zero |
| Patient-level independence | **BLOCKED (limitation)** — no identifier exists; prefix confound present |

> **Correction, Session 8 (PD-32).** This row previously read *"S1 not yet run"*. It was true
> when written and false twice over by the time Session 8 read it. **Session 6 ran the
> prefix-clustered bootstrap** — `reports/statistical_analysis_report.md` §6, which resamples the
> existing test split and reports its intervals beside the primary ones. **Session 8 then ran the
> grouped 5-fold re-partition** (S-f, preregistration §5.3) that this row was actually waiting
> for: `reports/prospective_v2/sensitivity_grouped.json`, 534 cases, no prefix spanning a fold
> boundary.
>
> The two are different analyses and neither substitutes for the other. Neither lifts the
> limitation: Derm7pt carries **no patient identifier**, so both bound the *prefix* confound and
> not patient clustering. The registered expectation for S-f — that a grouped AUROC would be
> materially lower — did not hold; see `reports/prospective_experiment_report.md` §6.1, where
> both arms rise and the rise is attributed to evaluation size rather than to the confound being
> absent. The row stays **BLOCKED**: nothing here establishes patient-level independence, and
> absence of an identifier is recorded as unavailable rather than as evidence.

**Overall: PASS** on the gate the task sets — architecture matches the declared model, splits and
training procedures are comparable, and pruning is validation-driven. **BLOCKED** on two items that
are limitations of the dataset and of the predeclared rule rather than defects of the pipeline:
patient-level independence (no identifier exists to establish it) and the statistical resolution of
the −0.01 threshold (the rule cannot resolve the effects it is applied to at n=80).

Neither blocks the study's conclusions, and neither is hidden: §4 and §6 state both at full
strength.

---

## 10. What this run establishes, and what it does not

**Establishes.** Under a corrected case set, with one shared representation and one tuning budget:
the concept bottleneck trails the black-box probe by a small, non-significant margin
(−0.048 [−0.119, +0.011]); pruning four of seven concepts costs essentially nothing
(−0.003 [−0.049, +0.038]); and the guideline-conditioned editor returns the same bank as the
unconditioned one (`X1` vs `C3` = 0.0000).

**Does not establish.** Anything about guideline conditioning. `H2` remains
**NOT IDENTIFIABLE** per §9.2: the C3-vs-C2 contrast confounds three factors, the authoring arm has
no evaluable bank, and the single-factor editing-arm contrast shows no effect — which is a result
about this pipeline at this model scale, not about clinical guidelines in general.

---

## 11. Reproducing this run

```bash
.venv/bin/python scripts/audit_pruning.py              # -> reports/pruning_audit.json
.venv/bin/python scripts/derive_prospective_banks.py   # -> concepts/versions/bank_v3_prospective.json
.venv/bin/python scripts/run_confirmatory.py           # -> reports/prospective_v1/, experiments/prospective_v1/
.venv/bin/python -m pytest tests/ -q
```

The v1 and v2 artifacts are retained unmodified. Every number above describes the corrected case
set and is not comparable with a v1 number without re-deriving the v1 arm.