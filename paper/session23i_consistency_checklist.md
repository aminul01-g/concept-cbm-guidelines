# Session 23I — Cross-Document Consistency Checklist

**Session:** 23I (A09 C1_nn estimand correction; A10 R2 manuscript consistency repair)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only correction. **No experiment, adjudication, test, training, inference,
benchmark, figure, held-out-label read, Git mutation, or weight-blob access was performed.**

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |

Documents checked:

- `paper/session23i_c1nn_consistency_audit.md` (A09 corrected sidecar)
- `paper/session23i_candidate_manuscript.md` (A10 corrected candidate manuscript)
- `reports/session23i_execution_report.md`
- Predecessors read but **not modified**: `paper/session23g_c1nn_consistency_audit.md`,
  `paper/session23g_candidate_manuscript.md`, `paper/session23g_candidate_claim_matrix.json`,
  `paper/session23g_candidate_figure_table_plan.md`, `paper/session23h_c1nn_reconciliation.md`,
  `paper/session23h_candidate_audit_report.md`, `paper/session23h_author_decision_log.md`

## Results

| # | Check | Result | Evidence location |
|---|---|---|---|
| 1 | C1_nn primary symmetry and displacement-matched estimands are distinct throughout the new sidecar | **PASS** | `paper/session23i_c1nn_consistency_audit.md` §2 (estimand-definition table naming `primary.C1_nn.v2_primary_symmetry` vs `secondary_family_holm["C1_nn:displacement_matched"]`, and stating the primary endpoint is **not** a Holm family member); §3 (Estimand A table, 5 rows, mean/CI/n only); §4 (Estimand B table, 5 rows, statistic/CI/p_raw/p_holm/significance/Holm total only); §3 and §4 each carry a single-estimand "Reading this table" paragraph. A row-level scan of all 12 inventory rows found **0** rows carrying a primary-symmetry estimate together with a Holm-adjusted p-value. |
| 2 | The 9/30 canonical and 10/30 historical execution counts remain correctly distinguished | **PASS** | Sidecar §4 (Estimand B table: canonical `21d444e` = 9/30; run 1 and `174e0b0`/`12d68c8`/`bca0ca3` = 10/30, each labelled "(historical)"); §1; §5 table row "Holm total it encodes" (canonical 9/30 vs frozen adjudication 10/30); §8. `paper/session23i_candidate_manuscript.md` §6.2 and §7.3 carry the same pairing unchanged from Session 23G. |
| 3 | The frozen adjudication's run-1 provenance is disclosed accurately | **PASS** | Sidecar §5 (canonical-vs-frozen table; "Execution consumed" = original run 1, seed 5, started 2026-10-12T19:24:28; "Status" = historical run-1 artifact, **not regenerated**); §5 wiring bullets citing `src/concept_cbm/adjudication.py:551-552` and `scripts/build_adjudication.py:65,1143`; the header block "**No adjudication was re-run in Session 23I.**" (`:26-28`); §1 ("No adjudication was re-run"). Verified against `reports/adjudication_v2/hypothesis_verdicts.json` → `holm_after_correction: 10` and the unchanged `reports/adjudication_v2/rq_verdicts.json` (sha256 `469e0f34…`). |
| 4 | The manuscript does not claim the R2 paired-zero correction exists in a section where it is absent | **PASS** | `paper/session23i_candidate_manuscript.md` §9.2 R2 cell (`:726`) now reads "**§7.5** presents the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases) and states 0.0714 only as the composition identity …". The false "§7.3/§7.5" pointer is removed. §7.5 (`:602-617`) now carries the correction. §7.3 (`:551-573`) contains no paired-zero claim, and none is asserted of it anywhere. A scan of the whole document found no remaining "§7.3/§7.5" pointer. |
| 5 | The R2 result, composition identity, and summary disposition agree wherever discussed | **PASS** | §7.5 (`:602-617`): paired difference exactly 0.0, se 0.0, CI [0.0, 0.0], p = 1.0; identity `0.0714 = (4/7) × (0.8000 − 0.6750)`; C1 macro 0.7464 and C3 macro 0.6750 named as the two macro accuracies. §9.2 R2 cell (`:726`): same values, same identity. §9.3 (`:754`): "the 0.0714 paired reading (R2)" remains in the *withdrawn as written* list, which is consistent with the body now stating 0.0714 only as a composition fact. §9.2 PD-57/PD-58 note (`:734`): unchanged. Arithmetic re-verified against `reports/prospective_v2/concept_quality.csv`: C1 seven-concept macro 0.746429; C3 three-concept macro 0.675000; removed-set mean 0.800000; retained-set mean 0.675000; 0.746429 − 0.675000 = 0.071429; (4/7)(0.800000 − 0.675000) = 0.071429. |
| 6 | No scientific result, confidence interval, sample size, p-value, hypothesis disposition, or evidence status has been silently changed | **PASS** | Full `diff -u` of `paper/session23g_candidate_manuscript.md` against `paper/session23i_candidate_manuscript.md` shows **4 hunks, all documentation-level** (front-matter status block; §7.5 heading; §7.5 R2 paragraph; §9.2 R2 cell; Appendix A.4 "23I" row). A numeric-token multiset comparison over both files reports **0 removed scientific tokens** — the only removed token is the string `7.3` from the corrected "§7.3/§7.5" pointer. All added tokens belong to the new R2 paragraph, the status block, and the Appendix A.4 row. All ten hypothesis/RQ dispositions, the H3 core values (0.2816, [0.1622, 0.4042], n=55, 10/10, 1/10), the 9/30 and 10/30 counts, the seven-point baseline, the pruning estimate and CI, and the S-f aligned value are unchanged. No claim-matrix or evidence-status field was edited; `paper/session23g_candidate_claim_matrix.json` is byte-identical to its recorded digest. |
| 7 | Existing citation dispositions remain unchanged | **PASS** | `paper/session23i_candidate_manuscript.md` §1 (`:244-245`) and §14 (`:954`): "12 of 14 references verified by exact identifier; 2 retired sources; 0 unverified" — identical to Session 23G. `[CITATION NEEDED]` marker count = **0**. §14 reference-list entries = **14**. No reference added, removed, promoted, or retired by this session; no citation text was edited. `paper/session23g_citation_change_log.md` is byte-identical to its recorded digest. |
| 8 | The central agent-editing objective is still described accurately as unvalidated by the intended experiment | **PASS** | `paper/session23i_candidate_manuscript.md` §4.6 (`:337-347`): Session 20 preregistration in "**DRAFT — NOT EXECUTED**" status, gate failed before execution, `agent_calls_made = 0`, `agent_edits_generated = 0`, `test_reads = 0`, `files_modified = 0`, "**No model-editing benefit claim exists in this study.**" §1 (`:69-71`): "blocked before execution by its own gate; it produced zero agent calls, zero edits, and zero test reads (Session 20)". §10.4 (`:815`): "the planned agent model-editing experiment never ran (gate failure; zero calls)". §11.10 and Appendix A.3 unchanged. Not touched by the A09/A10 corrections. |
| 9 | Licensing remains `UNRESOLVED` | **PASS** | `paper/session23i_candidate_manuscript.md` §12 (`:879`): "**UNRESOLVED** pending written clarification from the DermLIP authors"; front matter (`:31`, `:47`): release/redistribution status `UNRESOLVED` pending A03; Appendix A.2 / A.4 F-23C-04 row (`:1014`) unchanged. Sidecar carries no licensing statement and no licence view. `paper/session23f_license_discrepancy_register.md` and `paper/session23e_license_release_gate.md` are byte-identical to their recorded digests. |
| 10 | Submission and artifact-release status remain `NOT CLEARED` | **PASS** | `paper/session23i_candidate_manuscript.md` front matter (`:48`): "manuscript submission and public artifact release both remain **NOT CLEARED**". `paper/session23g_candidate_release_checklist.md` (`:3-4`): "Manuscript submission: NOT CLEARED. Public artifact release: NOT CLEARED." — byte-identical to its recorded digest, and not superseded by this session. `reports/session23h_execution_report.md` §10 and `paper/session23h_release_gate_register.md` carry the same statuses. This session's own deliverables assert the same statuses and claim no approval. |

## Additional integrity checks

| # | Check | Result | Evidence location |
|---|---|---|---|
| 11 | The Session 23G and Session 23H deliverables are byte-identical to their recorded hashes | **PASS** | 16 predecessor files re-hashed: 15/15 comparable recorded digests in `reports/session23h_hash_ledger.json` (`deliverables` and `preserved_artifacts`) matched, and the 16th (`reports/session23h_hash_ledger.json` itself) is the 23H ledger's self-hash sentinel, which is not comparable by design — 0 mismatches. Matching entries include `paper/session23g_c1nn_consistency_audit.md` (`59ea1f60…`), `paper/session23g_candidate_manuscript.md` (`579d52b5…`), `paper/session23g_candidate_claim_matrix.json` (`805cc5a8…`), and `reports/session23h_execution_report.md` (`a209e41f…`). |
| 12 | The frozen verdict bundle and adjudication outputs are unaltered | **PASS** | `reports/adjudication_v2/` digests recomputed and unchanged: `h2_analysis.json` `ca857d1f…`, `hypothesis_detail.json` `bc4a9675…`, `hypothesis_verdicts.json` `ca11da81…`, `rq_verdicts.json` `469e0f34…`, `seed_level_tests.json` `7e458684…`, `seed_resolution.json` `a3aabe77…`. No adjudication was re-run. |
| 13 | No tracked file was modified and no staged change was introduced | **PASS** | `git diff --name-only` = 0 files; `git diff --cached --name-only` = 0 files; HEAD and branch unchanged; 0 Git write commands run. |
| 14 | The only new files are the five Session 23I deliverables | **PASS** | All five target paths were confirmed absent individually and by a repository-wide `*session23i*` search before creation; the exit untracked set is the 42 entry-state files plus exactly these five (47 total). |
| 15 | No test, experiment, training, inference, adjudication, benchmark, figure generation, or held-out-label access occurred | **PASS** | No test runner was invoked. Every value in the new sidecar and the new manuscript paragraph is reproduced from a committed artifact; nothing was recomputed by executing project code. The one computation performed was an arithmetic check over an already-committed CSV (`reports/prospective_v2/concept_quality.csv`) and a byte comparison of two already-committed checkpoint archives (`experiments/prospective_v2/checkpoints/C1.npz`, `C3.npz`) — file inspection, not inference. See `reports/session23i_execution_report.md` §6. |

## New finding raised by this session

| ID | Severity | Finding | Status |
|---|---|---|---|
| **F-23I-01** | MEDIUM (documentation) | The Session 23A R2 `restatement` (`reports/session23a_claim_corrections.json`, R2) and the claim-matrix C014 `permitted_wording` (`paper/session23g_candidate_claim_matrix.json`) both contain the clause "Pruning removed the four **highest-accuracy** concepts". That clause is **not supported** by `reports/prospective_v2/concept_quality.csv`. The four removed concepts are `vascular_structures` 0.9125, `regression_structures` 0.8, `pigmentation` 0.7625 and `streaks` 0.725, while the **retained** set includes `blue_whitish_veil` at 0.85 — so the removed set is *not* C1's four highest-accuracy concepts, by accuracy or by `f1_macro`. What **is** true, and what the identity rests on, is that the removed **set mean** (0.800000) exceeds the retained **set mean** (0.675000); the removed set is neither the top four by accuracy nor by `f1_macro`. The R2 identity (`0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714`) and the paired-zero estimand are **unaffected** and fully verified. | **Open.** The §7.5 paragraph in the Session 23I candidate uses the evidence-supported formulation ("the removed set's mean accuracy exceeds the retained set's") and does **not** reproduce the unsupported clause. `paper/session23g_candidate_claim_matrix.json` is **preserved byte-identically** per the no-edit restriction; reconciling C014's `permitted_wording` with the artifact is an A06 item and is escalated as a new author decision (D7) in `reports/session23i_execution_report.md` §8. |

## Items explicitly **not** closed by this session

| Gate | Status | Note |
|---|---|---|
| A03 | Open | No written DermLIP clarification; no approved exclusion plan. Author-owned; not contacted. |
| A06 | Open | 25 `READY` living-document corrections unapplied; hash pins not re-issued. **Not started in this session.** |
| A07 | Open | Suite not re-run; current state not revalidated. **No test was run here.** |
| A08 | Open | No root `LICENSE`; stale sign-off rows; F6–F10 not rendered. |
| A12 | Open | Remediation documents remain untracked; stale `PASS` rows live on `origin/main`. |
| F-23H-09 | Open | The frozen run-1 adjudication's own 10/30 is still disclosed only in the manuscript front matter, not adjacent to the verdict tables that cite it. A05/A06 item; **not** applied here. |

**Submission: NOT CLEARED. Artifact release: NOT CLEARED.**
