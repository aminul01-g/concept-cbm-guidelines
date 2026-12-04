# Session 23H — C1_nn Reconciliation

**Session:** 23H (independent audit and reconciliation of the Session 23G C1_nn position)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only audit. **No experiment, adjudication, test, training, inference,
figure, Git mutation, weight-blob access, or external communication was performed.**
**Decision:** `AUDIT_COMPLETE_WITH_BLOCKERS`.

> **No adjudication was re-run in Session 23H.** Nothing in this document may be read as a claim
> that the frozen adjudication was regenerated, updated, or corrected. The adjudication remains
> the historical run-1 artifact, byte-identical.

## 1. Scope and what this document does

This document audits the Session 23G "Option A" decision (final committed A16 execution canonical
for C1_nn, 9/30) against the committed artifacts and the adjudication code paths. It:

1. re-derives the five-execution inventory from the committed payloads;
2. **separates the two estimands that the Session 23G table conflates** (finding F-23H-01);
3. establishes exactly which payload the frozen adjudication consumed;
4. separates confirmed facts from unresolved discrepancies;
5. states a publication-safe reporting recommendation.

It does not rerun adjudication, does not regenerate any artifact, and does not change the
canonical or historical counts.

## 2. Execution inventory — two estimands, correctly separated

Every row below was re-derived in Session 23H by reading the committed payload at each commit
(`git show <rev>:reports/prospective_v2/interventions/faithfulness_v2.json`, and
`reports/interventions_v2/faithfulness_v2.json` for run 1). **No value is recomputed; every value is
reproduced from the payload.**

The two estimands are:

- **Primary symmetry** — `primary.C1_nn.v2_primary_symmetry`. Mean over draws and eligible cases
  of `[(loss_before − loss_after_corrective) − (loss_before − loss_after_decoy)]`, null 0.0.
  **This endpoint is not a member of the Holm secondary family.**
- **Secondary displacement-matched** — `secondary_family_holm["C1_nn:displacement_matched"]`.
  This **is** the member of the 30-comparison Holm family, and it is the only comparison whose
  committed artifacts vary across executions.

| Execution | Commit | Interventions stage started | Seed | Primary symmetry mean | Primary symmetry 95% CI | n eligible | Secondary DM statistic | Secondary DM 95% CI | p_raw | p_holm | Significant | Holm total |
|---|---|---|---:|---:|---|---:|---:|---|---:|---:|---|---:|
| Original run 1 | pre-`174e0b0` tree | 2026-10-12T19:24:28 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| A16 | `174e0b0` | 2026-10-12T22:37:03 | 1 | 0.0633 | [0.0344, 0.0926] | 74 | 0.0695 | [0.0400, 0.0995] | 0.0 | 0.0 | yes | **10/30** (historical) |
| A16 | `12d68c8` | 2026-10-12T23:13:09 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| A16 | `bca0ca3` | 2026-10-12T23:36:47 | 5 | 0.0867 | [0.0469, 0.1283] | 72 | 0.0744 | [0.0339, 0.1157] | 0.001 | 0.024 | yes | **10/30** (historical) |
| **A16 — canonical** | **`21d444e`** | **2026-10-12T23:44:45** | **8** | **0.0624** | **[0.0270, 0.0992]** | **73** | **0.0494** | **[0.0146, 0.0853]** | **0.007** | **0.147** | **no** | **9/30** |

**Count provenance.** The rows reading **10/30** are the original run 1 and the three earlier
A16 executions (historical). The single row reading **9/30** is the final committed A16 execution
`21d444e` (canonical). No other execution exists in the record.

**Payload and manifest provenance (all re-verified in Session 23H):**

- Canonical payload: `reports/prospective_v2/interventions/faithfulness_v2.json` at commit
  `21d444e53e61efef712be9ecb38cc0cb3335c008` (tag `session8-prospective-v2`).
- Historical run-1 payload: `reports/interventions_v2/faithfulness_v2.json`.
- All four A16 executions used `configs/prospective_v2.json`, sha256
  `df83379bd5af70476aa5229c7327375ccb576edc12710813ab1fb2426226004b` (recomputed).
- Every interventions-stage manifest, including run 1, records
  `configs/interventions_v2.json` sha256
  `06acd4612f64ec3d41b811ea24534bfa9ceb0adca182f6d82ed8c879e44f1332` (recomputed) and
  `registered_in: configs/preregistration_v2.md Sec. 10.2 A15`.
- The original run used `configs/prospective_v1.json`, sha256
  `8d9531bb63bc66c5b39744d719916f1cb26b99b1b618fc4b32c6a181b5249246` (recomputed).
- Every `started` timestamp above was re-read from the corresponding
  `experiments/prospective_v2/interventions/manifest.json` (run 1 from
  `experiments/interventions_v2/manifest.json`). All five match the Session 23G table exactly.
- `174e0b0` records `p_raw = 0.0` and `p_holm = 0.0` for C1_nn under an earlier p-value writer.
  The values are reproduced from the committed payload, not recomputed. C1_nn is significant there
  and the family total remains 10/30.
- `12d68c8` and `bca0ca3` are numerically identical for C1_nn and for the family total. They are
  separate executions (distinct intervention-stage timestamps), not one payload copied into two
  commits.

## 3. Canonical 9/30 and historical 10/30 — provenance

**Confirmed.**

- The **canonical** count is **9 of 30** Holm-significant secondary comparisons in the final
  committed A16 execution `21d444e`. The only difference from the other four executions is
  `C1_nn:displacement_matched`, whose Holm-adjusted p is 0.147 and therefore does not exclude zero.
- The **historical** count is **10 of 30** in the original run 1 and in the three earlier A16
  executions.
- The Holm family size is 30 in every execution (3 endpoints × 10 conditions). The family
  membership does not change; only C1_nn's outcome does.
- The **Session 23G correction of Session 23F is confirmed.** Session 23F inferred the original
  run's values from the parent of `21d444e`. That inference was wrong: `21d444e^` is `bca0ca3`, a
  seed-5 A16 execution, not the original run-1 artifact. The parent's C1_nn values
  (0.0867 primary / 0.0744 secondary, p_holm 0.024, 10/30) are numerically identical to run 1,
  which made the inference look plausible, but the provenance differs. This document uses the
  committed run-1 path and payload, not the parent commit.

**Why the count moves (mechanisms visible in the payloads, not attributed to a defect):**

1. **Seed-dependent eligibility.** The eligible-case count for C1_nn is 72, 74, 72, 72, 73 across
   the five executions, so the paired sample and the bootstrap resampling differ.
2. **Seed-dependent intervention draws.** The displacement-matched comparison draws interventions
   from the eligible concept set; changing the representative seed changes the draws and therefore
   the statistic.

The other 29 comparisons are identical across all five executions, so the family total is
**10/30 in the original run and the three earlier A16 executions** and **9/30 in the final
committed A16 execution**.

## 4. F-23H-01 — the Session 23G table conflates the two estimands

**Severity: HIGH. This is a defect in `paper/session23g_c1nn_consistency_audit.md`, not in the
committed data, and not in the candidate manuscript.**

`paper/session23g_c1nn_consistency_audit.md:31-37` renders the execution inventory with a single
row per execution that places the primary-symmetry estimate, CI and n in the same columns as the
secondary displacement-matched Holm p-values. The Session 23G row for the canonical execution reads:

> | A16 `21d444e` | `21d444e` | 2026-10-12T23:44:45 | 8 | 0.0624 | [0.0270, 0.0992] | 73 | 0.007 | 0.147 | no | **9/30** (canonical) |

Read as written, the Holm-adjusted p of 0.147 is attached to an estimate of 0.0624 with a 95% CI
of [0.0270, 0.0992]. **It is not.** In the committed payload:

| Field | Value | Source path |
|---|---:|---|
| Primary symmetry mean | 0.0624 | `primary.C1_nn.v2_primary_symmetry.paired_difference.mean_diff` |
| Primary symmetry CI | [0.0270, 0.0992] | `…paired_difference.ci_low` / `ci_high` |
| Primary symmetry n | 73 | `…v2_primary_symmetry.n_eligible` |
| Primary symmetry p | 1e-12 | `…paired_difference.p_value` (floor marker) |
| Secondary DM statistic | **0.0494** | `secondary_family_holm["C1_nn:displacement_matched"].statistic` |
| Secondary DM CI | **[0.0146, 0.0853]** | `…paired_difference.ci_low` / `ci_high` (primary block, `v2_secondary_displacement_matched`) |
| Secondary DM p_raw | 0.007 | `secondary_family_holm[...].p_raw` |
| Secondary DM p_holm | 0.147 | `secondary_family_holm[...].p_holm` |

The primary-symmetry endpoint is **not** a member of the Holm secondary family. The same
conflation is present in every other row of the table (run 1 and the seed-5 A16 executions show
0.0867 / [0.0469, 0.1283] / 72 with p_holm 0.024, where the p-values belong to 0.0744; `174e0b0`
shows 0.0633 / [0.0344, 0.0926] / 74 with p_holm 0.0, where the p-values belong to 0.0695).

**The derived sentence at lines 48-50** — "The point estimate remains positive and the 95% CI
excludes zero, but the Holm-adjusted result is not significant" — is therefore a mixed-estimand
claim: the CI that excludes zero belongs to the primary symmetry endpoint; the Holm-adjusted p
belongs to a different statistic on a different estimand.

**Scope of the defect.**

| Artifact | Carries the conflation? | Evidence |
|---|---|---|
| `paper/session23g_c1nn_consistency_audit.md:31-37, 48-50` | **Yes** | the table and the derived sentence |
| `paper/session23g_candidate_manuscript.md:429-433, 550-553` | **No** | names the "run-dependent `C1_nn` displacement-matched comparison" explicitly; attaches no CI to the p-values |
| `paper/session23g_candidate_claim_matrix.json` (C009, C031) | **No** | names the displacement-matched comparison; carries the two-estimand distinction in `statistics.holm_run_dependence` |
| `paper/session23g_candidate_figure_table_plan.md` (T7) | **No** | pairs the canonical 9/30 with the historical 10/30 counts; no CI is attached to a p-value |
| `paper/session23f_c1nn_reconciliation.md` | **No** | reports the two runs as separate payload pairs |

**Required correction (gate A09, not applied in Session 23H):** split the Session 23G table into
two column groups — *primary symmetry* (mean, 95% CI, n eligible) and *secondary
displacement-matched, Holm family member* (statistic, 95% CI, p_raw, p_holm, significant) — and
rewrite the derived sentence so that each inference stays attached to its own estimand. The
canonical 9/30 and historical 10/30 values do not change.

## 5. The frozen adjudication's actual input source

**Confirmed by reading the code and the artifacts. No adjudication was re-run.**

| Fact | Evidence |
|---|---|
| The adjudication's input map hardcodes the **run-1** manifest and CSV | `src/concept_cbm/adjudication.py:551-552` — `"v2_manifest": experiments / "interventions_v2" / "manifest.json"`, `"v2_faithfulness": reports / "interventions_v2" / "faithfulness_v2.csv"` |
| The build script overrides **only** the faithfulness CSV | `scripts/build_adjudication.py:1143` — `("v2_faithfulness", INTERVENTION_INPUT)`; the default `INTERVENTION_INPUT = "reports/interventions_v2/faithfulness_v2.csv"` at `:65` |
| The manifest path is **not** overridden | `scripts/build_adjudication.py:1141-1143` overrides `prospective_results`, `prospective_per_seed` and `v2_faithfulness` only |
| H3 and the Holm summary read the run-1 manifest | `inputs["v2_manifest"]`, per `paper/session23f_p0_remediation_report.md:63` and `paper/session23f_c1nn_reconciliation.md` |
| The frozen adjudication therefore encodes **run 1 (10/30)** | `reports/adjudication_v2/hypothesis_verdicts.json` (H3 detail, `holm_after_correction: 10`); `reports/adjudication_v2/rq_verdicts.json`; `reports/adjudication_v2/h2_analysis.json` |
| **No run-2 adjudication artifact exists** | `reports/adjudication_v2/` contains only the run-1 bundle; the last committed state of `experiments/adjudication_v2/manifest.json` is unchanged since the run-1 build |

**Consequence.** The number the frozen run-1 adjudication consumed (**10/30**) and the canonical
number the candidate manuscript reports (**9/30**) differ, and the manuscript cites the frozen file
as the source of its verdict tables. This is *not* a contradiction once the two execution-specific counts are
disclosed, but the disclosure must sit next to the tables, not only in the front matter
(finding F-23H-09).

**The Session 23F recommendation to "re-point the adjudication" is not taken in Session 23H.** It
is recorded as an available option in `paper/session23f_c1nn_reconciliation.md` and
`paper/session23f_p0_remediation_report.md:67`. Re-pointing would create a new analysis artifact
and requires separate authorization.

## 6. H3 core control — unchanged

**Confirmed.** The C1_nn count does not alter the H3 core result.

- C3 mean difference **0.2816** (95% CI **0.1622 – 0.4042**, n = 55/80 eligible).
- Excludes zero in **10/10** conditions.
- Resolves `delta_min = 0.05` in **1/10** conditions (C4_nn, MDE 0.045306).
- The frozen adjudication's H3 verdict is unchanged; only the family count is run-dependent.

Every one of these values was re-read from
`reports/prospective_v2/interventions/faithfulness_v2.json` (`primary.C3`) and from
`reports/adjudication_v2/hypothesis_verdicts.json` in Session 23H.

## 7. Confirmed facts versus unresolved discrepancies

### 7.1 Confirmed (re-derived from committed artifacts in Session 23H)

| # | Fact |
|---|---|
| C1 | The canonical count is 9/30 and comes from `21d444e`'s `reports/prospective_v2/interventions/faithfulness_v2.json`. |
| C2 | The historical count is 10/30 and comes from `reports/interventions_v2/faithfulness_v2.json` and the three earlier A16 executions. |
| C3 | C1_nn:displacement_matched is the **only** comparison whose committed artifacts vary across the five executions. |
| C4 | The Holm family size is 30 in every execution. |
| C5 | The frozen adjudication consumed run 1 and encodes 10/30. |
| C6 | No run-2 adjudication artifact exists. |
| C7 | No adjudication was re-run in Session 23G or Session 23H. |
| C8 | The H3 core result (0.2816, CI, n, 10/10, 1/10) is identical across the canonical payload and the frozen adjudication. |
| C9 | All five interventions-stage `started` timestamps and all three config sha256 values re-verify exactly. |
| C10 | The Session 23G correction of Session 23F's `21d444e^` inference is correct. |
| C11 | The candidate manuscript, claim matrix and figure plan do **not** carry the estimand conflation. |

### 7.2 Unresolved or discrepant

| # | Item | Status |
|---|---|---|
| U1 | The Session 23G sidecar table's estimand conflation (F-23H-01) | **Open — gate A09.** Not corrected in Session 23H. |
| U2 | The frozen run-1 adjudication's own 10/30 is disclosed only in the manuscript front matter, not adjacent to the verdict tables (F-23H-09) | **Open.** Recommended as a one-sentence addition. |
| U3 | Whether the δmin-resolution count is also run-dependent | **Unresolved.** Session 23D records "1/10 vs 2/10" across runs (`paper/session23d_unresolved_items.md:176-179`); 1/10 is confirmed in both the committed A16 payload and the run-1 payload, and the 2/10 figure was **not reproducible** from the committed artifacts. Reported as unresolved; not corrected. |
| U4 | The C1_nn seed-level Wilcoxon p is 0.0371 in the committed artifact and 0.01953125 in one rerun record | **Unresolved** (F-23H-05). The committed value governs; the disagreeing sign test is omitted from the manuscript. |
| U5 | Whether a provenance-preserving re-adjudication is required before submission | **Author decision D1.** See §8. |
| U6 | Whether the `174e0b0` `p_raw = 0.0 / p_holm = 0.0` values are a p-value-writer artifact that would change under a corrected writer | **Not determinable** from the committed artifacts; values are reproduced, not recomputed, per the Session 23G rule. |

## 8. Recommendation for publication-safe reporting

**Recommended (author decision D1): dual transparent disclosure, no re-adjudication.**

The manuscript may report both execution-specific counts without rerunning adjudication, provided
all four conditions below are met. They are all achievable by editing the candidate manuscript and
its sidecars; none requires a new analysis.

1. **Correct the estimand conflation** in `paper/session23g_c1nn_consistency_audit.md` (gate
   A09). Until this is done, the sidecar mis-describes the payload.
2. **Disclose the adjudication's own count adjacent to the tables that cite it** (finding
   F-23H-09). One sentence in §2.1 or §6.2 and one in §11.5: the frozen adjudication encodes the
   original run-1 A16 execution (10/30); the candidate reports the final committed A16 payload
   (9/30) as canonical; no adjudication was re-run.
3. **Label `reports/adjudication_v2/` as the historical run-1 artifact** everywhere it is cited as
   a source of a verdict, so that a reader who opens the JSON is never surprised.
4. **Never state that the adjudication was re-run.** No document in the 23H package claims this.

**When a separately authorized, provenance-preserving re-adjudication would instead be required:**
if the venue expects the adjudication artifact and the reported count to agree, or if the author
prefers a single authoritative artifact over dual disclosure. A re-adjudication would have to
re-point the manifest input (not merely the CSV) into a **new namespace**, leaving
`reports/adjudication_v2/` byte-identical and cross-labelled as superseded. That is the pattern
Session 23F described at `paper/session23f_p0_remediation_report.md:67`. It creates a new analysis
artifact, so it requires separate authorization and is **not** performed or proposed as performed
here.

**Not recommended:** presenting 9/30 as a stable result, or presenting the adjudication as a
run-2 adjudication. Both are contradicted by the record.

## 9. Validation performed in Session 23H

- Re-read the canonical and run-1 payloads and re-derived the significant counts (9 and 10) and the
  C1_nn family entries.
- Re-read the C1_nn payload at `174e0b0`, `12d68c8`, `bca0ca3` and `21d444e` via `git show`.
- Re-read the primary-symmetry and secondary-displacement-matched blocks of the C1_nn primary
  record in the canonical and run-1 payloads, and confirmed the two-estimand distinction.
- Read `src/concept_cbm/adjudication.py:545-560` and `scripts/build_adjudication.py:64-65,
  1135-1150` to confirm the input wiring.
- Recomputed the three config sha256 values and re-read all five interventions-stage
  `started` timestamps.
- Confirmed `21d444e^` is `bca0ca3`.
- Confirmed the H3 core values in the canonical payload and in `reports/adjudication_v2/`.
- Confirmed the candidate manuscript, claim matrix and figure plan carry no estimand conflation.

## 10. Checks not performed in Session 23H

- **No adjudication was re-run.** No verdict was regenerated. The frozen bundle was read, not
  rewritten.
- **No experiment, training, inference, benchmark, figure, or test was run.**
- **No model was loaded** and no feature, metric, or payload was recomputed. Every value is
  reproduced from the committed artifact.
- The δmin 2/10 rerun figure and the C1_nn seed-level rerun p of 0.01953125 were **not**
  reproduced; they are reported as unresolved.
- No held-out label was read. No restricted artifact was accessed.
