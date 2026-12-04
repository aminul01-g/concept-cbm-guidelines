# Session 23I — Execution Report

**Session:** 23I (A09 C1_nn estimand correction and A10 R2 manuscript consistency repair)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only correction session.
**Decision:** `COMPLETE_WITH_BLOCKERS`.

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |

> **No test, experiment, training, inference, adjudication, benchmark, figure generation, or
> held-out-label read occurred in this session.** The frozen adjudication bundle was read, never
> re-run. No restricted artifact was opened, read, copied, or hashed.

---

## 1. Scope and authorization

Session 23I was authorized to make exactly two editorial corrections to the Session 23G candidate
package and to record the supporting consistency, execution, and hash documentation:

- **A09** — remove the C1_nn estimand conflation from the Session 23G consistency-audit sidecar
  by separating the primary symmetry endpoint from the secondary displacement-matched Holm family
  member, and produce a **new** corrected sidecar.
- **A10** — repair the internal contradiction in the Session 23G candidate manuscript between its
  §9.2 correction ledger and its own body text, and produce a **new** corrected candidate
  manuscript.

It was **not** authorized to submit the paper, publish the repository, redistribute model-derived
artifacts, contact external parties, run new scientific experiments, apply any A06 living-document
correction, or modify any historical artifact.

**Constraints observed, and how each was honoured:**

| Constraint | How it was honoured |
|---|---|
| No commit, tag, push, reset, rebase, clean, or Git history mutation | No Git write command was run. `git rev-parse`, `git status`, `git diff`, `git log`, `git show`, `git ls-files`, `git tag -l` (read-only) only. HEAD, branch, and ref state are unchanged. |
| No file deletion; no prior deliverable overwritten or replaced | Nothing was deleted, overwritten, or replaced. The five new files were created only after each target path was confirmed absent. The Session 23G manuscript was **copied**, then edited in the copy; the original is byte-identical. |
| No modification of the proposal, preregistration, frozen adjudication outputs, historical experiment records, or Sessions 23B–23H | All were read-only. Verified by hash (§6). |
| No experiment, training, inference, adjudication, benchmark, test, or held-out-label access | **No test was run and no experiment, adjudication, training, inference, or benchmark was executed.** The adjudication was read, never re-run. |
| No access to, loading, copying, uploading, or redistribution of the restricted DermLIP weight blob | The blob was **never opened, read, copied, or hashed.** Only filesystem metadata was used. |
| No change to repository visibility; no artifact published | No visibility change. No artifact published. No push. |
| No email, permission request, or external communication | **None sent.** |
| No legal conclusion about licensing | Licensing remains `UNRESOLVED`. No legal view is offered anywhere in the package. |
| No claim of passing tests unless an authorised run occurred | **No test run occurred.** The current suite state is **not revalidated in Session 23I**. |
| No silent resolution of disagreement between historical evidence and candidate documents | Every disagreement is recorded as a numbered finding or author decision. One new finding (F-23I-01) was raised rather than silently reconciled. |
| All changes are new, clearly named Session 23I documentation-only files | Exactly five new files were created. Nothing else in the repository was written. |

## 2. Entry state

- HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, branch `main` — **matches the expected HEAD**.
- `git status --porcelain` showed untracked entries only: **0 tracked modifications, 0 staged
  changes, 42 untracked files** (30 under `paper/`, 12 under `reports/`).
- All five Session 23I target paths were confirmed **free** before creation, individually and by a
  repository-wide `*session23i*` search that returned nothing.
- The Session 23H hash ledger was cross-checked against recomputed SHA-256 over the Session
  23G/23H set: 16 predecessor files re-hashed, **15/15** comparable entries matched, and the
  16th (`reports/session23h_hash_ledger.json`) is the 23H ledger's own self-hash sentinel
  (`self_hash_omitted`), which is not comparable by design. **0 mismatches.**
- `paper/session23h_hash_ledger.json` was confirmed **absent** and
  `reports/session23h_hash_ledger.json` confirmed present; the latter was used. No path was
  guessed or substituted.
- No root `LICENSE` and no tracked licence file of any name.
- The restricted weight blob was not accessed. Only `ls -la` filesystem metadata was used.

## 3. Actions performed

1. **Repository inspection.** Confirmed path, branch, HEAD, tracked/staged/untracked state, and
   untracked inventory. No write operation.
2. **Session 23H package review.** Read `reports/session23h_execution_report.md`,
   `paper/session23h_candidate_audit_report.md`, `paper/session23h_c1nn_reconciliation.md`, and
   `paper/session23h_author_decision_log.md`; located the two HIGH findings F-23H-01 (A09) and
   F-23H-02 (A10) and the D5 decision record.
3. **Session 23G package review.** Read `paper/session23g_c1nn_consistency_audit.md`,
   `paper/session23g_candidate_manuscript.md`, `paper/session23g_candidate_claim_matrix.json`
   (C009, C014, C031), and `paper/session23g_candidate_figure_table_plan.md` (T7); read the
   manuscript §6.2, §6.4, §7.3, §7.5, §7.6, §7.8, §9.1–§9.4, §11, §12 and Appendix A.
4. **A09 evidence re-derivation.** Re-read the canonical payload at commit `21d444e` and at
   `174e0b0`, `12d68c8`, `bca0ca3` via `git show`, and the historical run-1 payload at
   `reports/interventions_v2/faithfulness_v2.json`; extracted **both** estimand blocks per
   execution; recomputed the significant counts (9, 10, 10, 10, 10) and the family size (30) for
   each; re-read all five `started` timestamps and the representative seed per execution; and
   recomputed all three config digests.
5. **A09 adjudication-provenance re-verification.** Read
   `src/concept_cbm/adjudication.py:545-560` and `scripts/build_adjudication.py:62-68, 1135-1150`
   to confirm the run-1 input wiring, and read
   `reports/adjudication_v2/hypothesis_verdicts.json` (`holm_after_correction: 10`).
6. **A09 H3 control re-verification.** Re-read `primary.C3` in the canonical payload and the
   adjudication bundle: 0.2816, [0.1622, 0.4042], n=55/80, 10/10 conditions excluding zero, 1/10
   resolving δmin (C4_nn, MDE 0.045306), C3 MDE 0.169626 not resolving.
7. **A10 evidence verification.** Read the R2 record in `reports/session23a_claim_corrections.json`
   (restatement, identity, verification block) and the C014 matrix row; read
   `reports/prospective_v2/concept_quality.csv` and derived the C1 seven-concept macro (0.746429),
   the C3 three-concept macro (0.675000), the removed-set mean (0.800000) and the retained-set mean
   (0.675000); confirmed `0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714`.
8. **A10 head-identity verification (read-only).** Compared the stored head arrays in the two
   shipped checkpoints `experiments/prospective_v2/checkpoints/C1.npz` and `C3.npz` for the three
   shared concepts (`pigment_network`, `dots_and_globules`, `blue_whitish_veil`): the `coef`,
   `intercept` and `classes` arrays are **bit-identical** in all three cases. This is a byte
   comparison of committed files — no model was loaded and no inference was performed. It
   corroborates the R2 paired-zero estimand independently of the Session 23A heavy verifier.
9. **A10 manuscript surgery.** Copied the Session 23G manuscript, then applied four
   documentation-level edits to the copy (§5). Diffed the result against the original.
10. **Cross-document verification.** Ran the fifteen checks recorded in
    `paper/session23i_consistency_checklist.md`, including a numeric-token multiset comparison
    between the Session 23G and Session 23I manuscripts.
11. **Deliverable authoring.** Created the five Session 23I documentation files, none of which
    modifies any existing artifact.

## 4. Files read (read-only) and files created

### Read (read-only; no write)

`reports/session23h_execution_report.md`; `reports/session23h_hash_ledger.json`;
`paper/session23h_candidate_audit_report.md`; `paper/session23h_c1nn_reconciliation.md`;
`paper/session23h_author_decision_log.md`; `paper/session23h_release_gate_register.md`;
`paper/session23g_c1nn_consistency_audit.md`; `paper/session23g_candidate_manuscript.md`;
`paper/session23g_candidate_claim_matrix.json`; `paper/session23g_candidate_figure_table_plan.md`;
`paper/session23g_candidate_release_checklist.md`; `paper/session23g_citation_change_log.md`;
`paper/session23f_license_discrepancy_register.md`; `paper/session23e_license_release_gate.md`;
`reports/session23a_claim_corrections.json`; `reports/adjudication_v2/hypothesis_verdicts.json`;
`reports/adjudication_v2/rq_verdicts.json`; `reports/adjudication_v2/h2_analysis.json`;
`reports/prospective_v2/interventions/faithfulness_v2.json` (working tree, and at `21d444e`,
`174e0b0`, `12d68c8`, `bca0ca3` via `git show`); `reports/interventions_v2/faithfulness_v2.json`;
`reports/prospective_v2/concept_quality.csv`; `experiments/prospective_v2/interventions/manifest.json`;
`experiments/interventions_v2/manifest.json`; `experiments/prospective_v2/checkpoints/C1.npz`;
`experiments/prospective_v2/checkpoints/C3.npz`; `configs/prospective_v1.json`;
`configs/prospective_v2.json`; `configs/interventions_v2.json`;
`src/concept_cbm/adjudication.py`; `scripts/build_adjudication.py`.

### Created (exactly five; all new)

| # | Path | Bytes | SHA-256 |
|---|---|---:|---|
| 1 | `paper/session23i_c1nn_consistency_audit.md` | see `reports/session23i_hash_ledger.json` | see `reports/session23i_hash_ledger.json` |
| 2 | `paper/session23i_candidate_manuscript.md` | see `reports/session23i_hash_ledger.json` | see `reports/session23i_hash_ledger.json` |
| 3 | `paper/session23i_consistency_checklist.md` | see `reports/session23i_hash_ledger.json` | see `reports/session23i_hash_ledger.json` |
| 4 | `reports/session23i_execution_report.md` | this file | reported at close-out (self-hash) |
| 5 | `reports/session23i_hash_ledger.json` | — | `self_hash_omitted` (sentinel, not a digest) |

The `reports/session23i_hash_ledger.json` is the authoritative size and digest record. This table
omits the sizes of files 1–3 so that the two documents cannot disagree; this report's own digest
is reported at session close-out immediately after it is written and is **not** embedded in itself.

## 5. A09 — C1_nn estimand conflation correction

**Defect.** `paper/session23g_c1nn_consistency_audit.md:31-37` rendered one row per execution
with the primary-symmetry mean, CI and n in the same columns as the secondary displacement-matched
Holm p-values. Read as written, the canonical row attached the Holm-adjusted p of 0.147 to an
estimate of 0.0624 with a 95% CI of [0.0270, 0.0992]. It does not. The derived sentence at
`:48-50` mixed the two estimands in the same way.

**Correction.** A new sidecar, `paper/session23i_c1nn_consistency_audit.md`, was created:

| Change | Detail |
|---|---|
| Estimand definitions | New §2 table names the payload field of each estimand (`primary.C1_nn.v2_primary_symmetry`; `secondary_family_holm["C1_nn:displacement_matched"]`), states that the primary endpoint is **not** a member of the 30-comparison Holm family, and states the role of each in the reported count. |
| Table split | The single 5-row inventory became **two separately labelled 5-row tables**: §3 Estimand A (mean, 95% CI, n eligible, p) and §4 Estimand B (statistic, 95% CI, p_raw, p_holm, significant, Holm family total). No row carries both estimands' quantities. |
| Derived inference | The mixed-estimand sentence was replaced by one single-estimand reading paragraph per table. §3 states the primary endpoint's estimate is positive with a CI excluding zero in all five executions, and states explicitly that this carries no Holm-significance claim. §4 states the canonical displacement-matched statistic 0.0494 [0.0146, 0.0853], p_raw 0.007, p_holm 0.147, not significant, family total 9/30, against 10/30 historically. |
| Canonical vs historical | Both counts retained and labelled at every occurrence: canonical 9/30 at `21d444e`; 10/30 at run 1, `174e0b0`, `12d68c8`, `bca0ca3`, each marked "(historical)". |
| Adjudication vs canonical | New §5 table sets the canonical descriptive execution (seed 8, started 2026-10-12T23:44:45, encodes 9/30) against the frozen adjudication bundle (**original run 1**, seed 5, started 2026-10-12T19:24:28, encodes 10/30), labelled "historical run-1 artifact; not regenerated". The header carries the explicit statement "No adjudication was re-run in Session 23I." |
| Provenance preserved | All five execution records, all five `started` timestamps, all three config digests, the `174e0b0` earlier p-value-writer note, the `12d68c8`/`bca0ca3` distinct-execution note, the H3 core control, and the Session 23F correction are carried forward unchanged. |
| Statuses not upgraded | No evidence status was changed. `paper/session23g_candidate_claim_matrix.json` (C009, C031) is byte-identical to its recorded digest; C031 remains `reported_not_independently_reverified`. |
| Change transparency | New §11 is an explicit delta table against the Session 23G sidecar, listing all six changes and stating that nothing else changed. |

**Manuscript impact: none.** The Session 23H reconciliation found the conflation only in the 23G
sidecar; the candidate manuscript, claim matrix, and figure/table plan name the displacement-matched
comparison explicitly and attach no CI to the p-values. **No manuscript edit was made for A09.**

## 6. A10 — R2 manuscript consistency repair

**Defect.** The candidate manuscript's §9.2 correction ledger asserted that "§7.3/§7.5 present
the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical
predictions on all 80 cases); 0.0714 is stated only as the composition identity 0.7464 − 0.6750 =
(4/7)(0.8000 − 0.6750)". Verified: `0.0714` occurred only at `:693`, `:701` and `:721`, all inside
the correction ledger; §7.3 and §7.5 contained no paired 0.0, no se 0.0, no CI [0,0], no p 1.0, no
bit-identical-predictions statement and no composition identity. The body reported the bare
magnitudes 0.746429 (C1) and 0.675000 (C3) at `:461-462`, `:595`, `:615` and `:806` with no
composition explanation. The claim matrix already recorded the treatment as implicit (C014,
`manuscript_section: "7.5 (implicit via R2 treatment)"`), so the manuscript ledger contradicted
both the body and the matrix.

**Chosen repair.** The body-paragraph option, matching the Session 23H D5 recommended default and
the location the claim matrix already designates. A new candidate,
`paper/session23i_candidate_manuscript.md`, was created by **copying** the Session 23G manuscript
and applying four documentation-level edits to the copy:

| # | Location | Edit |
|---|---|---|
| 1 | Front matter, after the Session 23G status block (`:37-52`) | New "Session 23I candidate status" block: source digest of the 23G candidate, the single correction applied (A10 / F-23H-02), an explicit statement that no scientific result, CI, sample size, p-value, hypothesis disposition or evidence status changed, that the citation record is unchanged, that no adjudication was re-run and no verdict bundle changed, that licensing remains `UNRESOLVED` and both submission and release remain `NOT CLEARED`, and that no experiment/test/training/inference/benchmark/figure/held-out-label access occurred. |
| 2 | §7.5 heading (`:586`) | "Coverage, redundancy, and the corrected redundancy comparison (R1)" → "Coverage, redundancy, and the corrected comparisons (R1, R2)". |
| 3 | §7.5 body, after the R1 paragraph (`:602-617`) | New paragraph **"The corrected concept-accuracy comparison (R2)."** stating: on the three shared concepts the fitted heads are the same objects and the paired concept-accuracy difference is exactly 0.0 (se 0.0, CI [0.0, 0.0], p = 1.0), per-case discrete predictions bit-identical on all 80 test cases; the Session 23A heavy-verifier attribution (`r2_shared_concept_identity`, `passed`) and the head-identity source paths; and the composition identity 0.0714 = (4/7) × (0.8000 − 0.6750) between C1's seven-concept macro 0.7464 and C3's three-concept macro 0.6750, with the mechanism stated from the verified set means. Ends with a pointer to the §9.3 withdrawal. |
| 4 | §9.2 R2 cell (`:726`) | "§7.3/§7.5 present the paired shared-concept difference …" → "§7.5 presents the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases) and states 0.0714 only as the composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750); the body carries this correction as of the Session 23I candidate". The false §7.3 pointer is removed. |
| 5 | Appendix A.4 (`:1022`) | New "23I" row recording A09 and A10, and that the Session 23G manuscript is preserved byte-identically with no adjudication re-run, no test run, and no result or status changed. |

**Verification of the inserted values (all re-derived from committed artifacts):**

| Value | Source | Verified |
|---|---|---|
| C1 seven-concept macro 0.746429 | `reports/prospective_v2/concept_quality.csv` | yes |
| C3 three-concept macro 0.675000 | same | yes |
| Removed-set mean 0.800000; retained-set mean 0.675000 | same | yes |
| `0.7464 − 0.6750 = 0.0714`; `(4/7)(0.8000 − 0.6750) = 0.0714` | arithmetic over the two macros and the set means | yes |
| Shared concept heads bit-identical (coef, intercept, classes) for all three shared concepts | `experiments/prospective_v2/checkpoints/C1.npz` vs `C3.npz` (byte comparison) | yes |
| Paired difference exactly 0.0, se 0.0, CI [0,0], p 1.0; per-case predictions bit-identical on all 80 cases | `reports/session23a_claim_corrections.json` R2 `restatement` / `verification` (verifier check `r2_shared_concept_identity`, result `passed`) | yes, as recorded; the head identity behind it was independently corroborated read-only |
| `0.0714` occurs only as the composition identity, never as a paired estimand | `paper/session23i_candidate_manuscript.md` `:610`, `:612`, `:616`, `:726`, `:734`, `:754`, `:1022` | yes |

**No value, interval, sample size, p-value, or source path was invented.** No CI or p-value was
added that does not appear in the frozen record.

**Not done, and not claimed.** The living-document realisation of R2
(`reports/final_research_verdict.md`, `reports/final_research_report.md`) remains deferred under
A06 and was **not** touched. The frozen verdict bundle and
`reports/adjudication_v2/rq_verdicts.json` were **not** altered. The manuscript does not claim the
R2 correction was applied to any section where it remains absent; the §9.2 cell now points only to
§7.5, which carries it.

## 7. New finding raised by this session

**F-23I-01 (MEDIUM, documentation).** The Session 23A R2 `restatement`
(`reports/session23a_claim_corrections.json`, R2) and the claim-matrix C014 `permitted_wording`
(`paper/session23g_candidate_claim_matrix.json`) both contain the clause "Pruning removed the four
**highest-accuracy** concepts". That clause is **not supported** by
`reports/prospective_v2/concept_quality.csv`:

| Concept | Accuracy | f1_macro | Pruning outcome |
|---|---:|---:|---|
| `vascular_structures` | 0.9125 | 0.50815 | removed |
| `blue_whitish_veil` | 0.85 | 0.657143 | **retained** |
| `regression_structures` | 0.8 | 0.632606 | removed |
| `pigmentation` | 0.7625 | 0.683872 | removed |
| `streaks` | 0.725 | 0.593137 | removed |
| `pigment_network` | 0.625 | 0.540447 | **retained** |
| `dots_and_globules` | 0.55 | 0.526728 | **retained** |

The removed set is neither C1's four highest-accuracy concepts nor its four highest-`f1_macro`
concepts. What **is** true, and what the identity rests on, is that the removed **set mean**
(0.800000) exceeds the retained **set mean** (0.675000). The R2 identity and the paired-zero
estimand are **unaffected** and fully verified.

**Action taken.** The §7.5 paragraph uses the evidence-supported formulation ("the removed set's
mean accuracy exceeds the retained set's, so the macro drop follows mechanically from the removal
set's composition") and does **not** reproduce the unsupported clause. The Session 23G claim matrix
is **preserved byte-identically** per the no-edit restriction; reconciling C014's `permitted_wording`
with the artifact is an A06 item and is escalated below as **D7**.

## 8. Author decisions raised (not decided in this session)

| ID | Decision | Recommended default | Owner |
|---|---|---|---|
| D7 | Should `paper/session23g_candidate_claim_matrix.json` C014 `permitted_wording` (and the corresponding Session 23A R2 `restatement` clause) be corrected to the evidence-supported formulation, so that the claim matrix does not permit a clause the frozen artifact contradicts? | Correct the wording to "the four removed concepts had a higher **mean** per-concept accuracy (0.8000) than the three retained (0.6750)", and leave the identity and the paired-zero estimand untouched. | Author (D7) |

D1 (C1_nn dual disclosure vs re-adjudication) and D5 (R2 realisation) remain as recorded in
`paper/session23h_author_decision_log.md`. D5's recommended default was adopted in this session
under the A10 authorisation.

## 9. Validation performed

| Check | Result |
|---|---|
| All five Session 23I target paths were absent before creation | **PASS** (confirmed individually and by a repository-wide `*session23i*` search returning nothing) |
| `reports/session23i_hash_ledger.json` parses as JSON | **PASS** |
| Every C1_nn value in the new sidecar re-checked against its evidence source | **PASS** (canonical payload at `21d444e` plus `174e0b0`, `12d68c8`, `bca0ca3` via `git show`, and the run-1 payload; 5/5 executions, 2/2 estimands, all counts, timestamps, seeds, and 3/3 config digests) |
| Primary symmetry and displacement-matched Holm member never conflated | **PASS** (row-level scan of all 12 inventory rows in the new sidecar: 0 conflated rows) |
| Every R2 correction and cross-reference checked against the actual candidate manuscript | **PASS** (15/15 checks in `paper/session23i_consistency_checklist.md`) |
| No scientific numeric token removed or altered between the 23G and 23I manuscripts | **PASS** (numeric-token multiset diff: 0 removed scientific tokens; the only removed token is the string `7.3` from the corrected "§7.3/§7.5" pointer) |
| Citation dispositions unchanged | **PASS** (12 verified / 2 retired / 0 unverified of 14; 0 `[CITATION NEEDED]` markers; 14 reference entries) |
| Session 23G and 23H files byte-identical to their recorded hashes | **PASS** (16 files re-hashed; 15/15 comparable recorded digests matched, the 16th is the 23H ledger's self-hash sentinel and is not comparable by design; 0 mismatches) |
| Frozen verdict bundle and adjudication outputs unaltered | **PASS** (6/6 digests in `reports/adjudication_v2/` unchanged; no adjudication re-run) |
| No tracked file modified and no staged change introduced | **PASS** (0 and 0) |
| No Git history mutation | **PASS** (HEAD and branch unchanged; no write command run) |
| The only new files are the five Session 23I deliverables | **PASS** |
| Restricted weight blob not accessed | **PASS** (never opened, read, copied, or hashed) |
| Licensing state is `UNRESOLVED` | **PASS** |
| Submission and artifact-release status are `NOT CLEARED` | **PASS** |

## 10. Validation NOT performed, and why

| Not performed | Reason |
|---|---|
| **Test suite execution** | No test execution is authorized in this session. **The current test state is not revalidated.** No test result is claimed. |
| Adjudication re-run / verdict regeneration | Out of scope; would create a new analysis artifact. The frozen adjudication is the historical run-1 bundle and is labelled as such. |
| Any experiment, training, inference, benchmark, figure generation | Not authorized. |
| Held-out label access | Not authorized and not performed. |
| Re-derivation of the R2 paired estimand by executing the Session 23A heavy verifier | The verifier re-derives the paired estimand by reloading frozen feature caches and refitting a projection; running it would be an experiment. Its recorded result (`r2_shared_concept_identity`, `passed`) was relied on, and the underlying head identity was independently corroborated by a read-only byte comparison of the two committed checkpoint archives. |
| Hashing or reading the restricted DermLIP weight blob | Prohibited. Only filesystem metadata was used. |
| Re-verification of the weight blob's content SHA-256 against disk | Requires hashing the restricted blob. The recorded value is carried forward unverified. |
| Live external licence or literature retrieval | No external retrieval was performed; no reference was added and no licence view is offered. |
| Applying any R1–R7 correction to any living document | Expressly deferred to A06. **No living document was edited.** |
| Editing `paper/session23g_candidate_claim_matrix.json` C014 (F-23I-01) | The 23G package is preserved byte-identically by instruction. Escalated as D7. |
| Re-issuing any hash pin, ledger, or verifier constant | Requires a commit and a separate authorisation. None was made. |
| Commit, tag, push, reset, rebase, clean, visibility change, external communication | Prohibited. None was performed. |

## 11. Exit state

| Property | Entry | Exit |
|---|---|---|
| HEAD | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (unchanged) |
| Branch | `main` | `main` (unchanged) |
| Tracked files modified | 0 | **0** |
| Staged changes | 0 | **0** |
| Untracked files | 42 | **47** (42 preserved + 5 new Session 23I files) |
| Git history mutations | — | **0** |
| Visibility | private | private (unchanged) |
| Predecessor files altered | — | **0** (16 files re-hashed, 0 mismatches) |
| Frozen adjudication altered | — | **0** (6/6 digests unchanged) |
| Restricted blob accessed | — | **No** |

## 12. Remaining blockers

| Gate | Blocker | Owner |
|---|---|---|
| A03 | No written DermLIP clarification; no approved exclusion plan | Author (D3) |
| A06 | 25 `READY` living-document corrections unapplied; hash pins not re-issued; frozen-bundle limb unresolved; F-23I-01's C014 wording reconciliation | Author (D2) + an authorised apply session |
| A07 | Suite not re-run; current state not revalidated; nondeterminism bounds not recorded as a dedicated statement | Author (D4, then authorise a test session) |
| A08 | No root LICENSE; stale sign-off rows; F6–F10 not rendered | Author |
| A11 | A07's premise is false; the 788/2 attribution is mis-stated | Author (D4) |
| A12 | Remediation documents untracked; stale PASS rows live on `origin/main` | Author (D6) |
| F-23H-09 | The frozen run-1 adjudication's own 10/30 is still disclosed only in the manuscript front matter, not adjacent to the verdict tables that cite it | Author (D1) + an authorised apply session |
| F-23I-01 | The Session 23A R2 restatement and C014 `permitted_wording` contain a clause the frozen artifact contradicts | Author (D7) — new |

**Closed in this session:** A09 (C1_nn estimand conflation) and A10 (R2 manuscript consistency
defect), on the evidence above.

## 13. Recommended next session

**A06 apply pass, after D7 is decided.** The A09 and A10 corrections are now in place in the
Session 23I package, so the next cheapest high-value step is the A06 apply pass: apply the 25
`READY` living-document corrections, re-issue the Session 18–22 hash pins in the same pass, add
the F-23H-09 run-1 disclosure adjacent to the verdict tables, and reconcile C014's `permitted_wording`
with the artifact per D7. That requires the author's decisions D2 and D7 and a separate
authorisation, because it edits tracked living documents and would normally accompany a commit.
A03 (author sends the drafted request or authorises the removal fallback) can proceed in parallel
but is author-only. A07 follows A11's re-scoping, in a separately authorised test session.

**Submission: NOT CLEARED. Artifact release: NOT CLEARED.**
