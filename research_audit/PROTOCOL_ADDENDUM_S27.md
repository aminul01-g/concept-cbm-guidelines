# Protocol addendum S27 — the concept-consistency bound

**Status:** frozen before execution. **Date:** 2026-12-05.
**Relationship to the main protocol.** This addendum extends
`research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md` (Session 24) without modifying it: the main
protocol's sha256 is recorded in `reports/session24_powered/results_*.json`, so appending to that
file would invalidate the ledger. This file is separate, and its own sha256 is recorded in every
artifact it produces.

**Why this addendum exists.** Phase 5 of the revision-2 manuscript (§11, limitation 4) states that
"the concept layer is internally inconsistent for 12.7% of profiles on this pool". That number is
the *pre-filter* rate recorded in `data/manifests/split_summary.json`
(`inconsistency_5_4.before.profile_rate = 0.1273`). The analysed 534-case pool is the **after**
state (`...after.profile_rate = 0.0`), because strategy C is an asymmetric Derm7pt+ filter that
removes every case sitting on a raw-concept-inconsistent profile while retaining all melanoma
cases. If that is right, the manuscript's limitation is misstated, and the binding constraint on
accuracy is something else. This addendum specifies an analysis that can decide the question, and
that quantifies the constraint instead of asserting it.

**Relationship to published work.** Nápoles, Grau & Salgueiro (*Scientific Reports* 16:26545, 2026;
arXiv:2604.19323) apply rough-set theory to Derm7pt and report 305 unique concept profiles, 50
inconsistent (16.4%), spanning 306 images (30.3%), with a hard accuracy ceiling of 92.1% for any
hard CBM on the raw data. Their unit of analysis is the **raw** seven-point-checklist criteria.
The models in this study do not consume raw criteria: they consume a 3-level encoding
(`src/concept_cbm/data.py:ENCODING_TABLE`). A coarser partition can only merge equivalence classes,
so it can only *increase* inconsistency and *lower* the ceiling. Nobody has measured that effect.

---

## S27-H1 — Replication (integrity gate, not a scientific claim)

**Statement.** An independent implementation of the rough-set census, applied to
`data/Derm7pt/release_v0/meta/meta.csv` (n = 1,011), reproduces the published census exactly:
305 profiles, 50 inconsistent profiles, 306 images on inconsistent profiles, ceiling 0.921.

**Decision rule.** PASS iff all four quantities match to the published precision. A FAIL is
reported as a failure of *this replication* and blocks the interpretation of every later part of
this addendum; it does not by itself impugn the published paper.

**Falsifiable.** Yes — the script prints the four quantities.

## S27-H2 — The analysed pool is raw-consistent (correction of the manuscript)

**Statement.** On the 534-case analysed pool, the number of images sitting on a
raw-criteria-inconsistent profile is **0**, and the raw-concept ceiling is 1.000.

**Decision rule.** Report the exact counts. If 0, the manuscript's 12.7% limitation (v2.0 §11.4)
is factually wrong about the analysed population and is corrected to distinguish the pre-filter
population (609 cases, 12.7%) from the analysed population (534 cases, 0%). If not 0, the manuscript
statement stands and this addendum is withdrawn.

## S27-H3 — The concept encoding imposes a measurable hard ceiling

**Statement.** Because the CBM consumes 3-level encodings, the set of concept-consistent cases is
smaller than the raw set, and any concept-only classifier is bounded below 1.000 accuracy.

**Declared measurements.** For each of three encodings of the same 534 cases — (i) raw criteria (7
categorical columns), (ii) the shipped 3-level encoding, (iii) a binary present/absent collapse —
report: number of profiles, number of inconsistent profiles, number of images on inconsistent
profiles, the theoretical ceiling (majority label within each profile), and the number of forced
misclassifications (`n − ceiling·n`).

**Decision rule.** Descriptive; no null hypothesis. The claim admitted to the manuscript is exactly
"the 3-level encoding caps achievable accuracy at C_3level on this pool, and the binary collapse
would cap it at C_binary". Any statement attributing the ceiling to *annotation noise* on this pool
is withdrawn.

## S27-H4 — How much of the oracle gap is irreducible

**Statement.** The label head on *true* concepts (`OR7`) approaches, but cannot exceed, the
achievable ceiling under the encoding it consumes. Two ceilings are distinguished:

- **Theoretical (omniscient):** for each test profile, the best possible label given the test
  fold's own labels. This is an upper bound that no trainable model can reach, because it uses the
  test labels.
- **Realistic (train-derived):** the training folds' majority label for each profile, applied to
  the test fold, with the training prior as the fallback for unseen profiles. This is the best a
  concept-only learner can do *honestly*, under the same folds as Session 24.

**Declared measurements.** Per repeat (10 repeats, 5 folds, the Session-24 splitter seed 20261205):
realistic-ceiling accuracy and theoretical-ceiling accuracy on the held-out fold. Compare with the
measured out-of-fold accuracy of `OR7`, `C1L`, `C3L`, `BB`, `C1S` from
`reports/session24_powered/oof_predictions_r50.npz` (already computed; not re-run).

**Decision rule.** Let `G = realistic_ceiling − acc(OR7)`. If `G ≤ 0.02`, the manuscript may state
that the true-concept head is within 2 points of the best achievable concept-only accuracy on this
pool, so the remaining distance to 1.000 is irreducible under the encoding. If `G > 0.02`, the
manuscript states that the head leaves `G` of accuracy on the table and must not describe the
oracle gap as annotation-bound. The threshold 0.02 is declared now, before execution, and is the
same practical margin used elsewhere in this project.

## S27-H5 — Robustness of the mediation result to encoding-induced ambiguity

**Statement.** The Session-24 equivalence verdicts (`C1L − BB`, `C3S − BB` at δ = 0.05) do not
depend on the 43 cases that sit on level-inconsistent profiles.

**Design.** Re-run the Session-24 harness unchanged on the 491-case level-consistent subset, ResNet-50
encoder, 10 repeats, identical fold seed. Contrasts and TOST verdicts exactly as Session 24.

**Decision rule.** If both verdicts remain "equivalent at 0.05" with the same sign structure, the
central claim is robust to encoding-induced ambiguity and the manuscript says so. If either verdict
changes, the manuscript must report the subset analysis as a scope condition on the central claim.
Either outcome is reported.

**Declared limitation.** ResNet-50 only. The DermLIP arm is excluded from S27-H5 because its
feature cache is a research-use derivative whose redistribution status is unresolved (see
`docs/LIMITATIONS_AND_DEFENCE_RISKS.md`); running it would add a second arm that cannot be shared.

---

## What this addendum is not allowed to do

- It cannot revise, resample or refit anything in `reports/prospective_v2/`, `reports/adjudication_v2/`
  or `reports/session24_powered/`. It only *reads* those artifacts.
- It cannot turn a descriptive census into a hypothesis test. S27-H3 and S27-H4 are descriptive
  bounds; no p-value is attached to them.
- It cannot be edited after execution. Deviations, if any, are appended in a clearly marked
  deviations section and the pre-execution digest is retained in the artifact.

## Compute

CPU only. S27-H1…H4: seconds. S27-H5: ≈4 minutes (same cost as one Session-24 arm).
