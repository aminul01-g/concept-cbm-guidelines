# Session 23I — C1_nn Consistency Audit (corrected candidate)

**Status:** corrected candidate audit sidecar; **no experiment, adjudication, or test was re-run**.
This document supersedes `paper/session23g_c1nn_consistency_audit.md` as the corrected sidecar for
the C1_nn position. The Session 23G file is **preserved byte-identically** and is not edited,
replaced, or deleted.

**Correction applied (gate A09, finding F-23H-01):** the Session 23G execution inventory placed
the primary-symmetry estimate, its confidence interval and its eligible-case count in the same
columns as the secondary displacement-matched Holm p-values, so that the Holm-adjusted p of 0.147
read as though it belonged to an estimate of 0.0624 with a 95% CI of [0.0270, 0.0992]. It does
not. This sidecar separates the two estimands into distinct, separately labelled tables and
rewrites the derived inference so that each inference stays attached to its own estimand.
**No result, interval, sample size, p-value, count, or evidence status has been changed.**

- Entry/exit HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
- Predecessor sidecar (superseded, preserved): `paper/session23g_c1nn_consistency_audit.md`
- Predecessor reconciliation: `paper/session23f_c1nn_reconciliation.md`
- Audit that raised the defect: `paper/session23h_candidate_audit_report.md` (F-23H-01),
  `paper/session23h_c1nn_reconciliation.md` §4
- Canonical payload: `reports/prospective_v2/interventions/faithfulness_v2.json` at commit
  `21d444e53e61efef712be9ecb38cc0cb3335c008` (tag `session8-prospective-v2`)
- Historical run-1 payload: `reports/interventions_v2/faithfulness_v2.json`
- Frozen adjudication: `reports/adjudication_v2/` — **run 1; historical; not regenerated**

> **No adjudication was re-run in Session 23I.** Nothing in this document may be read as a claim
> that the frozen adjudication was regenerated, updated, or corrected. The frozen bundle is the
> historical run-1 artifact and is byte-identical to its recorded digests.

## 1. Decision

The final committed A16 execution is canonical for the candidate: **9 of 30** Holm-corrected
secondary comparisons are significant. The original run and the three earlier A16 executions left
**10 of 30**. The entire difference is the run-dependent `C1_nn` displacement-matched comparison.
No adjudication was re-run, and no code or artifact was changed.

This remains Session 23G's Option A: report the canonical committed result in the candidate, with
the original and earlier results disclosed in the manuscript, matrix, plan, and this audit. The
candidate does **not** claim a new adjudication, and does **not** claim a stable 9/30 result.

## 2. The two estimands

The `C1_nn` condition carries **two different estimands** in the same payload record. They are
reported separately throughout this document and are never interchangeable.

| | **Estimand A — primary symmetry** | **Estimand B — secondary displacement-matched** |
|---|---|---|
| Payload field | `primary.C1_nn.v2_primary_symmetry` | `secondary_family_holm["C1_nn:displacement_matched"]` |
| Definition | mean over draws and eligible cases of `[(loss_before − loss_after_corrective) − (loss_before − loss_after_decoy)]`, null 0.0 | same contrast, computed on the **displacement-matched** intervention draw |
| Holm family member? | **No.** This endpoint is **not** a member of the 30-comparison Holm secondary family. | **Yes.** This is the member of the 30-comparison Holm family (3 endpoints × 10 conditions). |
| Role in the reported count | none — it does not enter the 9/30 or 10/30 count | it is the **only** comparison whose committed artifacts vary across the five executions, and therefore the **only** source of the count difference |
| Status in the candidate | reported as a descriptive primary endpoint | reported as a secondary family member with its own raw and Holm-adjusted p-values |

**Why the distinction matters.** The two estimands differ in the intervention draw: the
displacement-matched arm draws its interventions from the eligible concept set
(`selection_rule: "uniform over the eligible concept set in BOTH arms"`, `n_random: 100`,
`interventions_per_arm: 1`), so changing the representative seed changes the statistic and its
bootstrap interval. The eligible-case count happens to be identical between the two estimands in
each of the five executions, which is why the Session 23G table looked self-consistent on the
page; the *statistics* are nevertheless different quantities on different draws.

## 3. Execution inventory — Estimand A (primary symmetry endpoint)

**Not a member of the Holm family. These values do not enter the 9/30 or 10/30 count.**

| Execution | Commit | Interventions stage started | Seed | Mean | 95% CI | n eligible | p |
|---|---|---|---:|---:|---|---:|---:|
| Original run 1 | pre-`174e0b0` tree | 2026-10-12T19:24:28 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 1e-12 (floor) |
| A16 `174e0b0` | `174e0b0` | 2026-10-12T22:37:03 | 1 | 0.0633 | [0.0344, 0.0926] | 74 | 1e-12 (floor) |
| A16 `12d68c8` | `12d68c8` | 2026-10-12T23:13:09 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 1e-12 (floor) |
| A16 `bca0ca3` | `bca0ca3` | 2026-10-12T23:36:47 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 1e-12 (floor) |
| **A16 — canonical** | **`21d444e`** | **2026-10-12T23:44:45** | **8** | **0.0624** | **[0.0270, 0.0992]** | **73** | 1e-12 (floor) |

Source path for every row: `primary.C1_nn.v2_primary_symmetry.paired_difference.mean_diff` /
`.ci_low` / `.ci_high`, and `primary.C1_nn.v2_primary_symmetry.n_eligible`. Values are
**reproduced from the committed payload, not recomputed.**

**Reading this table (Estimand A only).** The primary symmetry point estimate is positive in
every one of the five executions, and its 95% CI excludes zero in every one of the five,
including the canonical execution (0.0624, [0.0270, 0.0992], n = 73). This statement is about
the primary endpoint alone. It carries **no** claim about Holm-adjusted significance, because
the primary endpoint is not a member of the Holm family.

## 4. Execution inventory — Estimand B (secondary displacement-matched, Holm family member)

**This is the estimand that carries the significance decision and the 9/30 versus 10/30 count.**

| Execution | Commit | Interventions stage started | Seed | Statistic | 95% CI | p_raw | p_holm | Significant | Holm family total |
|---|---|---|---:|---:|---|---:|---:|---|---:|
| Original run 1 | pre-`174e0b0` tree | 2026-10-12T19:24:28 | 5 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| A16 `174e0b0` | `174e0b0` | 2026-10-12T22:37:03 | 1 | 0.0695 | [0.0400, 0.0995] | 0.0 | 0.0 | yes | **10/30** (historical) |
| A16 `12d68c8` | `12d68c8` | 2026-10-12T23:13:09 | 5 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| A16 `bca0ca3` | `bca0ca3` | 2026-10-12T23:36:47 | 5 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| **A16 — canonical** | **`21d444e`** | **2026-10-12T23:44:45** | **8** | **0.0494** | **[0.0146, 0.0853]** | **0.007** | **0.147** | **no** | **9/30** (canonical) |

Source paths: statistic, p_raw and p_holm from
`secondary_family_holm["C1_nn:displacement_matched"]`; the 95% CI from
`primary.C1_nn.v2_secondary_displacement_matched.paired_difference.ci_low` / `.ci_high`. Values
are **reproduced from the committed payload, not recomputed.**

**Reading this table (Estimand B only).** The canonical displacement-matched statistic is 0.0494
with a 95% CI of [0.0146, 0.0853] and a raw p of 0.007, but its **Holm-adjusted p of 0.147 does
not exclude zero**, so the comparison is **not** significant in the canonical execution, and the
family total is 9/30. In the original run and the three earlier A16 executions the same
comparison is significant (Holm-adjusted p = 0.024, and 0.0 at `174e0b0`) and the family total is
10/30.

**This is the sentence the Session 23G sidecar got wrong.** The Session 23G table and its
derived sentence at `:48-50` — "The point estimate remains positive and the 95% CI excludes zero,
but the Holm-adjusted result is not significant" — mixed the two estimands: the CI that excludes
zero belonged to Estimand A (0.0624, [0.0270, 0.0992]) while the Holm-adjusted p belonged to
Estimand B (0.0494, [0.0146, 0.0853]). The corrected statement is two statements, one per
estimand, in §3 and §4 above.

## 5. Canonical descriptive execution versus the frozen adjudication

These are **different artifacts with different inputs**. This distinction is preserved from
Session 23G and is not altered by the A09 correction.

| | Canonical descriptive execution | Frozen adjudication bundle |
|---|---|---|
| Artifact | `reports/prospective_v2/interventions/faithfulness_v2.json` at `21d444e` | `reports/adjudication_v2/` |
| Execution consumed | final committed A16 execution, seed 8, started 2026-10-12T23:44:45 | **original run 1**, seed 5, started 2026-10-12T19:24:28 |
| Holm total it encodes | **9/30** | **10/30** (`reports/adjudication_v2/hypothesis_verdicts.json` → `holm_after_correction: 10`) |
| Role | the source of the candidate's reported count | the source of the H3 / RQ verdict tables the manuscript cites |
| Status | canonical, current | **historical run-1 artifact; not regenerated** |

**Adjudication input wiring (read, not re-run).**

- `src/concept_cbm/adjudication.py:551-552` hardcodes the run-1 manifest and CSV:
  `"v2_manifest": experiments / "interventions_v2" / "manifest.json"`,
  `"v2_faithfulness": reports / "interventions_v2" / "faithfulness_v2.csv"`.
- `scripts/build_adjudication.py:1143` overrides **only** the `v2_faithfulness` CSV with
  `INTERVENTION_INPUT`; the default `INTERVENTION_INPUT = "reports/interventions_v2/faithfulness_v2.csv"`
  at `:65`. The manifest path is **not** overridden.
- The H3 and Holm summaries therefore read `inputs["v2_manifest"]`, i.e. run 1.
- No run-2 adjudication artifact exists. `reports/adjudication_v2/` contains only the run-1 bundle.

**Consequence.** The number the frozen run-1 adjudication consumed (10/30) and the canonical
number the candidate reports (9/30) differ. This is not a contradiction once the two
execution-specific counts are disclosed, but the disclosure must sit next to the tables that cite
the frozen bundle, not only in the front matter. **That adjacent disclosure is still outstanding
(finding F-23H-09); it is an A05/A06 item and was not applied in Session 23I.** Re-running
adjudication would create a new analysis artifact and is outside this session's authorisation.

## 6. Configuration hashes and provenance

All four A16 executions were invoked with `configs/prospective_v2.json` sha256
`df83379bd5af70476aa5229c7327375ccb576edc12710813ab1fb2426226004b`; each interventions-stage
manifest records the interventions config sha256
`06acd4612f64ec3d41b811ea24534bfa9ceb0adca182f6d82ed8c879e44f1332` and
`registered_in: configs/preregistration_v2.md Sec. 10.2 A15`.

The original run used `configs/prospective_v1.json` sha256
`8d9531bb63bc66c5b39744d719916f1cb26b99b1b618fc4b32c6a181b5249246`.

All three config digests were recomputed in Session 23I and match the values above. All five
`started` timestamps were re-read from the corresponding
`experiments/prospective_v2/interventions/manifest.json` (run 1 from
`experiments/interventions_v2/manifest.json`) and match the Session 23G table exactly.

Additional provenance notes, carried forward unchanged:

- `174e0b0` records `p_raw = 0.0` and `p_holm = 0.0` for the displacement-matched comparison
  under an earlier p-value writer. The values are reproduced from the committed payload, not
  recomputed. The comparison is significant there and the family total remains 10/30.
- `12d68c8` and `bca0ca3` are numerically identical for both estimands and for the family total.
  They are separate executions (distinct interventions-stage timestamps), not one payload copied
  into two commits.
- The canonical execution changes the representative seed (8), the eligible cases (73), the
  primary mean (0.0624), the displacement-matched statistic (0.0494) and its Holm-adjusted p
  (0.147).

## 7. H3 core control

The C1_nn count does **not** alter the H3 core result. Re-verified in Session 23I from
`reports/prospective_v2/interventions/faithfulness_v2.json` (`primary.C3`) and from
`reports/adjudication_v2/hypothesis_verdicts.json`:

- C3 mean difference: **0.2816** (95% CI **0.1622–0.4042**, n = 55/80 eligible).
- Excludes zero in **10/10** conditions.
- Resolves `delta_min = 0.05` in **1/10** conditions (C4_nn, MDE 0.045306).
- The frozen adjudication's H3 verdict is unchanged; only the family count is run-dependent.

## 8. Why the count moves

The C1_nn condition is the only secondary comparison whose committed artifacts vary across runs.
Two mechanisms are visible in the payloads:

1. **Seed-dependent eligibility.** The eligible-case count is 72, 74, 72, 72, and 73 across the
   five executions, so the paired sample and the bootstrap resampling differ.
2. **Seed-dependent intervention draws.** The displacement-matched comparison draws interventions
   from the eligible concept set; changing the representative seed changes the draws and
   therefore the statistic.

The other 29 comparisons are identical across all five executions, so the family total is
**10/30** in the original run and the three earlier A16 executions, and **9/30** in the final
committed A16 execution. The candidate does not attribute the change to a code defect, a data
change, or a repaired analysis; the artifacts show run-to-run variation under the same protocol.

## 9. Correction to Session 23F (unchanged)

Session 23F inferred the original run's values from the parent of `21d444e`. That inference was
wrong: `21d444e^` is `bca0ca3`, a seed-5 A16 execution, not the original run-1 artifact. The
parent's C1_nn values (primary 0.0867 / displacement-matched 0.0744, Holm-adjusted p 0.024,
10/30) are numerically identical to run 1, which made the inference look plausible, but the
provenance is different. This audit uses the committed run-1 path and payload, not the parent
commit.

## 10. Candidate patch map (Session 23I)

| Location | Candidate treatment |
|---|---|
| `paper/session23i_c1nn_consistency_audit.md` | this document; the two estimands separated into §3 and §4 |
| `paper/session23i_candidate_manuscript.md` §6.2 | 9/30 final committed A16; original/earlier 10/30 disclosed; C1_nn named as the sole difference (unchanged from 23G) |
| `paper/session23i_candidate_manuscript.md` §7.3 | same pairing; no isolated 9/30 claim (unchanged from 23G) |
| `paper/session23i_candidate_manuscript.md` §9.2 | R2 cell corrected to point at the section that carries the correction (§7.5) — see the Session 23I execution report, A10 |
| `paper/session23g_candidate_claim_matrix.json` (C009, C031) | not edited; C009 `holm_significant` 9, original/earlier 10, canonical payload and run-dependence recorded; C031 verification status remains `reported_not_independently_reverified` |
| `paper/session23g_candidate_figure_table_plan.md` (T7) | not edited; 9/30 canonical and 10/30 original/earlier in one row |
| Release checklist | no adjudication re-run; no submission/release approval |

## 11. What changed relative to `paper/session23g_c1nn_consistency_audit.md`

| # | Change | Effect on results |
|---|---|---|
| 1 | The single 5-row inventory table is replaced by two separately labelled tables: §3 Estimand A (primary symmetry) and §4 Estimand B (secondary displacement-matched, Holm member). | none — same values, re-sourced per estimand |
| 2 | The mixed-estimand derived sentence at 23G `:48-50` is replaced by one inference per estimand (§3 and §4 "Reading this table" paragraphs). | none — the primary-endpoint reading and the Holm-decision reading are each stated against their own estimand |
| 3 | §2 adds an explicit estimand-definition table naming the payload field of each estimand and stating that the primary endpoint is not a Holm family member. | none — clarifies, does not alter |
| 4 | §5 is restructured as a canonical-versus-frozen-adjudication table. | none — the same run-1 provenance and the same "not regenerated" statement, made explicit |
| 5 | §10 patch map is re-pointed at the Session 23I manuscript. | none |
| 6 | §11 is new: this delta table. | none |

**Nothing else changed.** The 9/30 canonical count, the 10/30 historical count, all five
execution records, all five timestamps, all three config hashes, all intervals, all p-values, the
H3 core values, the Session 23F correction, and every evidence status are carried forward
unchanged. No evidence status was upgraded.

## 12. Validation summary

- Canonical payload re-read at `21d444e`: **9** significant entries of 30; displacement-matched
  statistic 0.0494, CI [0.0146, 0.0853], p_raw 0.007, p_holm 0.147; primary symmetry 0.0624,
  CI [0.0270, 0.0992], n = 73.
- Historical run-1 payload re-read: **10** significant entries of 30; displacement-matched 0.0744,
  CI [0.0339, 0.1157], p_raw 0.001, p_holm 0.024; primary symmetry 0.0867, CI [0.0469, 0.1283],
  n = 72.
- Earlier A16 payloads re-read via `git show` at `174e0b0`, `12d68c8` and `bca0ca3`: **10**
  significant entries of 30 each, with the per-estimand values recorded in §3 and §4.
- Holm family size confirmed as 30 in every one of the five executions.
- H3 C3 values re-verified and unchanged: 0.2816, [0.1622, 0.4042], 10/10, 1/10.
- Three config sha256 values recomputed; five `started` timestamps re-read; all match.
- `21d444e^` confirmed to be `bca0ca3`.
- Adjudication input wiring re-read at `src/concept_cbm/adjudication.py:545-560` and
  `scripts/build_adjudication.py:64-65, 1135-1150`.
- **No experiment, adjudication, test, training, inference, benchmark, or figure generation was
  executed.** No model was loaded. No feature, metric, or payload was recomputed; every value is
  reproduced from the committed artifact. No held-out label was read. No restricted artifact was
  accessed.

## 13. Open items carried forward (not closed by this sidecar)

| ID | Item | Status |
|---|---|---|
| F-23H-09 | The frozen run-1 adjudication's own 10/30 is disclosed in the manuscript front matter but **not adjacent to the verdict tables** that cite it. | **Open.** A05/A06. Not applied here. |
| U3 | Whether the δmin-resolution count is also run-dependent (1/10 vs 2/10). | **Unresolved.** The 2/10 figure was not reproducible from the committed artifacts. Reported, not corrected. |
| U4 | The C1_nn seed-level Wilcoxon p is 0.0371 in the committed artifact and 0.01953125 in one rerun record. | **Unresolved.** The committed value governs. |
| U5 | Whether a provenance-preserving re-adjudication is required before submission. | **Author decision.** Not taken here. |
| U6 | Whether the `174e0b0` `p_raw = 0.0 / p_holm = 0.0` values are a p-value-writer artifact. | **Not determinable** from the committed artifacts. |
| — | Whether the frozen run-1 adjudication's manifest input should be re-pointed into a new namespace. | **Not done.** Would create a new analysis artifact; requires separate authorisation. |
