# Session 23G — C1_nn Consistency Audit

**Status:** candidate audit; no experiment, adjudication, or test was re-run. The candidate adopts
the final committed A16 execution as canonical and discloses the run-dependent count.

- Entry HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
- Predecessor reconciliation: `paper/session23f_c1nn_reconciliation.md`
- Canonical payload: `reports/prospective_v2/interventions/faithfulness_v2.json` at commit
  `21d444e53e61efef712be9ecb38cc0cb3335c008` (tag `session8-prospective-v2`)
- Historical run-1 payload: `reports/interventions_v2/faithfulness_v2.json`
- Frozen adjudication: `reports/adjudication_v2/` (run 1; not regenerated)

## 1. Decision

The final committed A16 prospective-v2 execution is canonical for the candidate: **9 of 30**
Holm-corrected secondary comparisons are significant. The original run and the earlier A16
executions left **10 of 30**. The entire difference is the run-dependent `C1_nn`
displacement-matched comparison. No adjudication was re-run, and no code or artifact was changed.

This is Option A: report the canonical committed result in the candidate, with the original and
earlier results disclosed in the manuscript, matrix, plan, and this audit. The candidate does not
claim a new adjudication or a stable 9/30 result.

## 2. Execution inventory

All four A16 executions were invoked with `configs/prospective_v2.json` sha256
`df83379bd5af70476aa5229c7327375ccb576edc12710813ab1fb2426226004b`; each run manifest records
the interventions config sha256
`06acd4612f64ec3d41b811ea24534bfa9ceb0adca182f6d82ed8c879e44f1332`.

| Execution | Commit | Started | Seed | C1_nn mean | 95% CI | n eligible | p_raw | p_holm | Sig. | Holm total |
|---|---|---:|---:|---:|---|---:|---:|---:|---|---:|
| Original run 1 | pre-`174e0b0` tree | 2026-10-12T19:24:28 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.001 | 0.024 | yes | **10/30** |
| A16 `174e0b0` | `174e0b0` | 2026-10-12T22:37:03 | 1 | 0.0633 | [0.0344, 0.0926] | 74 | 0.0 | 0.0 | yes | **10/30** |
| A16 `12d68c8` | `12d68c8` | 2026-10-12T23:13:09 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.001 | 0.024 | yes | **10/30** |
| A16 `bca0ca3` | `bca0ca3` | 2026-10-12T23:36:47 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.001 | 0.024 | yes | **10/30** |
| A16 `21d444e` | `21d444e` | 2026-10-12T23:44:45 | 8 | 0.0624 | [0.0270, 0.0992] | 73 | 0.007 | 0.147 | no | **9/30** |

Notes:

- The original run used `configs/prospective_v1.json` sha256
  `8d9531bb63bc66c5b39744d719916f1cb26b99b1b618fc4b32c6a181b5249246`.
- `174e0b0` records `p_raw = 0.0` and `p_holm = 0.0` for C1_nn under an earlier p-value writer;
  the values are reproduced from the committed payload, not recomputed. C1_nn is significant
  there and the family total remains 10/30.
- `12d68c8` and `bca0ca3` are numerically identical for C1_nn and for the family total. They are
  separate executions, not one payload copied into two commits.
- The final execution changes seed (8), eligible cases (73), mean (0.0624), and p_holm (0.147).
  The point estimate remains positive and the 95% CI excludes zero, but the Holm-adjusted result
  is not significant.

## 3. H3 core control

The C1_nn count does **not** alter the H3 core result:

- C3 mean difference: **0.2816** (95% CI **0.1622–0.4042**, n=55/80 eligible).
- Excludes zero in **10/10** conditions.
- Resolves `delta_min = 0.05` in **1/10** conditions (C4_nn, MDE 0.045306).
- The frozen adjudication's H3 verdict is unchanged; only the family count is run-dependent.

## 4. Why the count moves

The C1_nn condition is the only secondary comparison whose committed artifacts vary across runs.
Two mechanisms are visible in the payloads:

1. **Seed-dependent eligibility.** C1_nn selects a representative seed and then restricts to
   symmetry-eligible cases. The eligible count is 72, 74, 72, 72, and 73 across the executions,
   so the paired sample and the bootstrap resampling differ.
2. **Seed-dependent intervention draws.** The displacement-matched comparison draws interventions
   from the eligible concept set; changing the representative seed changes the draws and therefore
   the statistic.

The other conditions are stable at 10/30 in every inspected execution. The candidate does not
attribute the change to a code defect, a data change, or a repaired analysis; the artifacts show
run-to-run variation under the same protocol.

## 5. Adjudication provenance

- `src/concept_cbm/adjudication.py:551-552` hardcodes the run-1 manifest and CSV paths.
- `scripts/build_adjudication.py:1143` overrides only the `v2_faithfulness` CSV with the run-2
  input; the H3 and Holm summaries read `inputs["v2_manifest"]`.
- The frozen adjudication therefore encodes the original run (10/30). No run-2 adjudication
  artifact exists.
- Because the adjudication input path was not switched, the 9/30 count must be reported from the
  committed payload and the adjudication must be labelled historical. Re-running adjudication
  would create a new analysis and is outside Session 23G.

## 6. Correction to Session 23F

Session 23F inferred the original run's values from the parent of `21d444e`. That inference was
wrong: `21d444e^` is `bca0ca3`, a seed-5 A16 execution, not the original run-1 artifact. The
parent's C1_nn values (0.0867, p_holm 0.024, 10/30) are numerically identical to run 1, which made
the inference look plausible, but the provenance is different. This audit uses the committed
run-1 path and payload, not the parent commit.

## 7. Candidate patch map

| Location | Candidate treatment |
|---|---|
| Manuscript §6.2 (23D line 419) | 9/30 final committed A16; original/earlier 10/30 disclosed; C1_nn named as sole difference |
| Manuscript §7.3 (23D line 538) | Same pairing; no isolated 9/30 claim |
| Manuscript A.4 | 23G row records the reconciliation and no re-run |
| Matrix C009 | `holm_significant` 9; original/earlier 10; canonical payload and run-dependence recorded |
| Matrix C031 | C1_nn run-dependence expanded; verification status remains `reported_not_independently_reverified` |
| Figure/table plan T7 | 9/30 canonical and 10/30 original/earlier in one row |
| Release checklist | No adjudication re-run; no submission/release approval |

## 8. Validation summary

- Canonical payload: 9 significant entries of 30; C1_nn p_holm 0.147.
- Original payload: 10 significant entries of 30; C1_nn p_holm 0.024.
- Earlier A16 payloads: 10 significant entries of 30 each.
- H3 C3 values unchanged from the frozen adjudication.
- No experiment, adjudication, test, training, or figure generation was executed.
