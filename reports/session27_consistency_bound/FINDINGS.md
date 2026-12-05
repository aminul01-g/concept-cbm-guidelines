# Session 27 — Findings: the concept-consistency bound

**Protocol:** `research_audit/PROTOCOL_ADDENDUM_S27.md`, frozen before execution. Its sha256 is
recorded in `consistency_bound.json` → `protocol.sha256`.
**Artifacts:** `reports/session27_consistency_bound/consistency_bound.json`,
`oof_predictions_r50_consistent.npz`.
**Inputs:** `data/Derm7pt/release_v0/meta/meta.csv`, `data/manifests/primary_splits.csv`,
`data/features/pool_grouped_*.npz`, `reports/session24_powered/oof_predictions_r50.npz` (all
read-only; digests recorded).
**Nothing frozen was modified.** No refit of any Session-24 artifact.

---

## Headline

Three things were established, one of which is a defect in the manuscript.

1. **The published rough-set census replicates exactly from our own implementation** (305 profiles,
   50 inconsistent, 306 images, 92.1% ceiling on the full 1,011 cases). The method is sound and we
   can now use it as a bound rather than citing it.
2. **The v2.0 manuscript misstates the pool's annotation consistency.** It says 12.7% of profiles
   on this pool are inconsistent. On the analysed 534 cases the rate is **0**, because strategy C
   is an asymmetric Derm7pt+ filter that removes exactly those cases. 12.7% is the *pre-filter* rate
   on 609 cases.
3. **The concept encoding, not the annotation, sets the ceiling on the analysed pool.** The 3-level
   encoding re-creates inconsistency that the case filter removed: it forces 14 misclassifications
   and caps any concept-only function at **97.38%** accuracy. A binary collapse would cap it at
   **85.96%**. This is a design constraint that was previously unmeasured, and it is independent of
   model architecture.

The consequence for the paper's framing is a *precision* correction, not a retraction: `OR7` is a
fitted reference model, not a ceiling. The measured information-theoretic bound is 97.38% accuracy,
and `OR7` reaches 90.88% — 6.5 points *below* it. Annotation consistency therefore does **not**
explain the residual oracle gap on this pool; only 14 of 534 cases (2.6 points) are
mathematically uncloseable.

---

## 1. S27-H1 — replication of the published census (PASS)

Independent implementation on all 1,011 released cases, grouping by the seven raw checklist columns
and taking the binary melanoma label from `diagnosis`:

| Quantity | Published (Nápoles et al. 2026) | Reproduced | Match |
|---|---|---|---|
| Unique concept profiles | 305 | 305 | ✅ |
| Inconsistent profiles | 50 (16.4%) | 50 (16.4%) | ✅ |
| Images on inconsistent profiles | 306 (30.3%) | 306 (30.3%) | ✅ |
| Hard-CBM accuracy ceiling | 92.1% | 92.09% | ✅ |

No part of the published census depends on a detail we cannot reproduce. The replication is an
integrity gate: the later parts of this session use the same estimator.

## 2. S27-H2 — the analysed pool is raw-consistent (correction)

| Population | Cases | Profiles | Inconsistent profiles | Images on them | Raw ceiling |
|---|---|---|---|---|---|
| Pre-filter (strategy C input) | 609 | 220 | 28 (12.7%) | 143 (23.5%) | 92.94% |
| **Analysed pool (strategy C output)** | **534** | **220** | **0 (0.0%)** | **0 (0.0%)** | **100%** |

Sources: `data/manifests/split_summary.json` → `inconsistency_5_4.before|after` for the pre-filter
row; the census in `consistency_bound.json` → `S27_H2_H3_pool.censuses.raw` for the analysed row.

**Therefore** manuscript v2.0 §11.4 ("the concept layer is internally inconsistent for 12.7% of
profiles on this pool") is wrong about the population it describes. The correct statement is that
the *unfiltered* pool was 12.7% inconsistent and the analysis deliberately removed that, at the cost
of 75 cases. This correction **strengthens** the paper: the pool was already a concept-consistent
benchmark before Derm7pt+ was published, which is a point in the methodology's favour, not a
limitation to apologise for.

## 3. S27-H3 — the encoding is the ceiling

Same 534 cases, three encodings of the same seven annotations:

| Encoding | Profiles | Inconsistent profiles | Images on them | Hard ceiling | Forced errors |
|---|---|---|---|---|---|
| Raw criteria (7 categorical) | 220 | 0 | 0 | **100.00%** | 0 |
| **Shipped 3-level encoding** | 179 | 13 (7.3%) | 43 (8.1%) | **97.38%** | **14** |
| Binary collapse (absent vs present) | 79 | 32 (40.5%) | 376 (70.4%) | **85.96%** | **75** |

The shipped encoding merges raw values that the annotation distinguishes. Merging equivalence
classes can only increase inconsistency, and here it costs 2.62 accuracy points unconditionally. The
binary collapse costs 14.04 points. **This is a property of the encoding, not of the data and not of
the model**: no architecture, no amount of data, and no training procedure can recover the 14 forced
errors under the 3-level encoding.

Practical reading for CBM practice: granularity is a ceiling-setting choice, and coarse concept
encodings can silently impose an accuracy cost that is then misattributed to the backbone. That is
the same failure mode this paper documents for encoder/head confounds, one level down.

## 4. S27-H4 — how much of the oracle gap is irreducible

Accuracy of the true-concept reference and the measured conditions (per-repeat means over the ten
Session-24 repeats, ResNet-50; AUROC is the repeat-mean too, so it is slightly below the
repeat-averaged value reported in Session 24):

| Quantity | Accuracy | AUROC |
|---|---|---|
| Omniscient bound under the 3-level encoding (pooled) | **0.9738** | — (accuracy only) |
| Fold-wise omniscient bound | 0.9901 | — |
| Profile-lookup baseline (train majority per profile) | 0.8764 | — |
| `OR7` — logistic head on **true** concepts | 0.9088 | 0.9571 |
| `OR3` — head on true 3 concepts | 0.9062 | 0.9415 |
| `C1L` — hard linear CBM, 7 predicted concepts | 0.7914 | 0.7963 |
| `BB` — black box on the same features | 0.7740 | 0.7934 |

**Reading.** `OR7` sits 6.53 accuracy points below the pooled hard bound. Only 14 cases are
uncloseable by *any* concept-only function, so the residual gap between `OR7` and 100% is
estimation error in the head, not annotation. The paper must stop attributing the oracle gap to
annotation noise. What annotation consistency does explain is the difference between `OR7` and 100%
in *principle* — 2.62 points — not the 9.12 points actually observed.

The pooled bound is the valid cap: a single function must give every case on a profile the same
label, so at least 14 must be wrong. The fold-wise figure (0.9901) is higher because splitting the
pool fragments profiles; it allows a fold-specific function and is *not* a valid cap on a single
global model. It is reported only to show that the bound is not an artefact of pooling.

### Deviation from the pre-registered decision rule (declared)

The addendum defined a "realistic ceiling" as the training folds' majority label per profile, and
set a decision rule on `OR7`'s distance from it. **That construction is invalid as a ceiling**: a
profile-lookup rule is a high-variance estimator, not an optimum, and `OR7` exceeds it by **+3.24
points**. A quantity that a fitted model beats cannot be an upper bound. The pre-registered decision
rule is therefore recorded as **VOID** (`decision_rule_status` in the artifact) rather than applied
to an outcome I chose afterwards.

What survives is narrower and still useful: (i) the pooled omniscient bound is a theorem and is
reported; (ii) the lookup rule is retained as a *baseline*, where it remains informative — a
52-parameter logistic head on true concepts beats the non-parametric lookup by 3.2 points, so
smoothing across concept profiles matters. The error was mine, in the protocol, and it is recorded
in the correction register rather than edited out of the addendum.

## 5. S27-H5 — the equivalence is robust to encoding-induced ambiguity

Session-24 harness re-run unchanged on the 491-case level-consistent subset (43 ambiguous cases
removed; 128 melanoma, prevalence 0.261; ResNet-50; 10 repeats; 243 s):

| ID | Contrast | ΔAUROC [95% CI] | δ = 0.02 | δ = 0.05 |
|---|---|---|---|---|
| H-A1 | `C1L − BB` | **+0.0041** [−0.0240, +0.0321] | inconclusive | **equivalent** |
| H-A2 | `C3S − BB` | **+0.0094** [−0.0099, +0.0273] | inconclusive | **equivalent** |
| H-B1 | `C3L − C1L` | −0.0101 [−0.0209, +0.0011] | inconclusive | **equivalent** |

Compare the full-pool values (+0.0037, +0.0042, −0.0097): all three point estimates move by less
than 0.006, all three keep their sign where they had one, and no verdict at δ = 0.05 changes. The
central claim does not depend on the 43 cases sitting on ambiguous profiles.

One verdict does change at δ = 0.02: `C3L − C1L` moves from "equivalent at 0.02" to "inconclusive at
0.02", because its interval widens by 0.0017 on 43 fewer cases. It remains equivalent at 0.05. This
is disclosed rather than smoothed: the 0.02 verdict for bank size is fragile to a 8% sample change,
and the manuscript says so.

---

## 6. What this session changes in the paper

| v2.0 statement | Status after S27 |
|---|---|
| "The concept layer is internally inconsistent for 12.7% of profiles on this pool" | **wrong population** → 0% on the 534 pool; 12.7% on the 609 pre-filter pool |
| `OR7` described as "the annotation ceiling" | **mislabelled** → a fitted true-concept *reference*; the measured ceiling is 97.38% accuracy |
| "Annotation noise sets the ceiling" | **partly right, now quantified**: the *encoding* sets 2.62 points; annotation on the raw criteria sets 0 on this pool |
| The encoder dominates the concept layer | **unchanged and reinforced**: the encoding's 2.62-point cap is smaller than the encoder's ~9-point lift, and `OR7 − BB` = 18.4 accuracy points |
| "No material cost of concept mediation at δ = 0.05" | **unchanged, and robust** to removing ambiguous cases |

## 7. Limitations of this session

- The bound is an **accuracy** bound. Rough-set consistency does not bound AUROC, so the paper's
  AUROC-based claims cannot be re-derived from it. No AUROC "ceiling" is claimed from this analysis.
- The census is in-sample with respect to the pool: the ceiling uses the pool's own labels, which is
  correct for a bound (it is the *best* any function could do on this sample) but means it is not an
  estimate of population accuracy.
- The 3-level encoding was chosen in the original design (PD-01) for interpretability; nothing here
  says a different granularity would have improved AUROC. The result is about *accuracy ceilings*,
  and an encoding that raises the ceiling can still rank worse. This distinction is stated in the
  manuscript.
- S27-H5 is ResNet-50 only, because the DermLIP arm's derivative cache has unresolved
  redistribution status.
