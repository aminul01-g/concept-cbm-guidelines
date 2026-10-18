# Session 23B — Execution Report

Drafting session for the Session 23B deliverable set. **No experiments were run, no agent calls
were made, no held-out test labels were touched, no historical artifact was modified, and no test
suite was re-run.** Governing plan and constraints as approved with "execute".

- **Entry state:** branch `main`, HEAD `54f2a254b2a779192dee8e50b5dc1182698e9f31` (delivered by
  Session 23A, 2026-10-18).
- **Exit state (at write time; re-verified in the final gate recorded in
  `reports/session23b_hash_ledger.json`):** same HEAD and branch; same pre-existing dirty tree
  (`M scripts/{build_adjudication,render_experiment_report,run_grouped_sensitivity,run_intervention_audit}.py`;
  untracked Session 23A files `reports/session23a_*`, `scripts/session23a_remediation_verify.py`,
  `tests/test_session23a_remediation.py`, `summary23a.md`) plus the new untracked `paper/` directory
  and this report. Nothing was staged or committed.

## 1. Deliverables written this session

| # | Path | Content |
|---|---|---|
| D1 | `paper/session23b_manuscript_draft.md` | complete manuscript draft (17 parts + Appendix A), status-bannered as not submission-ready; corrections applied per R1–R7 with discrepancies recorded |
| D2 | `paper/session23b_claim_evidence_matrix.json` | 50 claims (C001–C050) + 12 unsupported/unresolved entries (U001–U012), each with source artifacts, permitted/prohibited wording, verification status |
| D3 | `paper/session23b_unresolved_items.md` | five categories: R1–R7 dispositions; deferred document corrections; citations and methodological gaps; eight reproducibility items; nine never-executed analyses |
| D4 | `paper/session23b_figure_table_plan.md` | figure/table plan: five existing rendered figures mapped to frozen artifacts; ten candidate figures; fifteen table rows; superseded-PNG ban; regeneration and caption rules |
| D5 | `reports/session23b_execution_report.md` | this report |
| D6 | `reports/session23b_hash_ledger.json` | hash ledger, schema `session23b_hash_ledger/v1`: HEAD, pinned docs as-found, source artifacts, deliverable SHA-256 values, checks run |

## 2. Sources read (read-only)

Session 23A artifacts (`session23a_claim_corrections.json`, `session23a_issue_remediation.md`,
`session23a_execution_report.md`, `session23a_sensitivity_grouped_aligned.json`,
`summary23a.md`); `reports/adjudication_v2/{hypothesis_verdicts,rq_verdicts,hypothesis_detail,h2_analysis}.json`;
`reports/prospective_v2/{comparisons,sensitivity_grouped,unfiltered,explanation_trace_audit}.json`,
`reports/prospective_v2/interventions/faithfulness_v2.json`,
`reports/prospective_v2/figures/index.json`, frozen CSVs;
`reports/session16_concept_sufficiency_{results.json,analysis.md}`;
`reports/session17_e3_results.json`, `experiments/session17_e3/validation_freeze.json`,
`reports/session17_e3_execution_report.md`; `reports/session18_execution_report.md`;
`reports/session19_methodology_contribution_audit.md`, `reports/session19_traceability_matrix.json`,
`reports/session19_execution_report.md`,
`reports/session20_gate_assessment.json`, `experiments/session20_agent_editing/preregistration.md`;
`reports/session21_faithfulness_results.json`, `experiments/session21_faithfulness/rank_agreement.csv`;
`reports/session22_issue_register.json`, `reports/session22_final_robustness_reproducibility_audit.md`,
`reports/session22_hash_ledger.json`; `reports/explanation_trace_audit.md`; `reports/dataset_audit.md`;
`reports/citation_verification.json`; `reports/novelty_search.md`; `reports/statistical_analysis_plan.md`;
`reports/statistical_analysis_report.md`; `data/manifests/{split_summary.json,primary_splits.csv,official_splits.csv,excluded_inconsistent_cases.csv,excluded_non_dermoscopic_cases.csv}`;
`concepts/versions/bank_v3_prospective.json`; `scripts/render_figures.py`;
`reports/prospective_v2/figures/` (5 PNGs + index).

## 3. Verification performed

1. **Preflight:** HEAD/branch as pinned; dirty-tree inventory matched the delivered state
   (4 modified scripts + Session 23A untracked files); the six pinned living documents were
   re-hashed (sha256) and byte-identical; all six target paths were free of pre-existing files.
2. **Read-only numeric spot-check pass**, every value re-read against its frozen artifact:
   - *E3 primary:* C1 0.779167 (187/240) vs C2 0.675000 (162/240); +0.104167 [+0.054167,
     +0.162500]; p at the 1e-12 floor; futility 0.070833 ≥ 0.02. *Anchors:* C0 0.745233,
     C3 0.697178, C1 0.700229, oracle C3 refit 0.913806, oracle all-seven 0.941648.
     *Secondaries:* AUROC +0.208220 [+0.086820, +0.347829]; log-loss −0.345104 [−0.494819,
     −0.208542]; oracle all-seven +0.062447 [+0.026741, +0.098214] p 0.001; oracle−C1 +0.008590
     [−0.071653, +0.097664] p 0.879; oracle−C2 +0.216811 [+0.092718, +0.344583] (23A rounded
     recompute +0.216629, both recorded).
   - *RQ1/H1:* −0.0477 [−0.119, +0.0107] p 0.126 (recompute 0.129); margin 0.2052; n = 1354
     (0.02) / 217 (0.05).
   - *RQ3/H3:* +0.2816 [+0.1622, +0.4042], n = 55, cluster interval [0.16, 0.4091] over 25
     clusters; per-case SD 0.449, SE ≈ 0.0605, MDE 0.169626, δmin 1/10 (C4_nn MDE 0.045306);
     Holm 30/10.
   - *H4/RQ4:* −0.0034 [−0.0489, +0.0377] p 0.895; concepts 7→3; coverage 1.000→0.429.
   - *Redundancy/coverage (h2_analysis):* R1 means 0.0334 / 0.1338 / 0.1095 (2/6/42 pairs);
     R2 0.0714 = (4/7)(0.8000−0.6750) with paired difference exactly 0.0 (bit-identical 80/80);
     R3 coverage ≡ bank_size/7.
   - *Agent record:* B1 +6.0 edits/draw (X2 mean 6.3 vs C2 0.3; p 0.001953125); sensitivity
     p_none 0.0 / p_distractor 0.4; 53 calls, 737 decisions, 6 banks.
   - *S16:* gap 0.241419; share 0.888879; best-subset +0.033562 < margin 0.079845; 127-subset
     enumeration excluded by design.
   - *S21:* P1 640/240/80 pairs, max residuals 6.66e-16 / 7.77e-16 / 5.55e-16; P2 R1 0.4886
     [0.4110, 0.5671] 4 flips, R2 0.1618 [0.1359, 0.1903] 2 flips; S1 top-1 0.025 vs null 0.329,
     τ −0.5333 vs −0.0110; S2 median 1.1470 [0.9700, 1.3426], flip 0.254 [0.2010, 0.3145];
     S3 +0.5768 / −0.6846 / net −0.1079.
   - *Trace audit:* 80/80 checks (40 + 6 groups); manual audit deferral
     (`reports/explanation_trace_audit.md:289`); `human_review.status = not_performed`.
   - *S-f:* aligned +0.0228 [−0.0081, +0.0546] n = 534 vs frozen −0.0304 [−0.065, +0.0043];
     folds and pooled AUROCs identical between frozen and aligned artifacts.
   - *S-g:* 609 re-evaluated / 75 recovered; 0.638095 / 0.520000 vs primary 0.746429 / 0.675000.
   - *Data:* 616→609 (7 excluded incl. 2 melanoma) →534 (75 removed, all benign); splits
     374/80/80 (104/22/23); official test 393/100.
   - *Encoding/citations/verifiers:* 100% of 1010 encoded; 11/14 citations verified; verifier
     suites 47/47, 86/86, 46/46, 60/60.
   - *Reproducibility:* two pre-existing test failures attributed to the frozen HEAD (not
     re-run); isolated rerun 14/15 (9 git tests; 777 passed); 134/134 environment pins with the
     documented ENV-OPENCLIP delta (open_clip_torch 3.3.0); DermLIP revision
     `2509ca14a9971bdee4a1e35d8c107754fd158631`, license `cc-by-nc-4.0` against a CC BY-NC-ND
     4.0 model card.
3. **Draft self-checks:** D1/D2 count statements reconciled against primary sources; the two
   inconsistencies found were corrected (below). D2 JSON validated (`python -m json.tool`):
   valid, 50 claims. D4 source references checked to resolve (one stale reference corrected).

## 4. Corrections made during the session

1. **Living-document counts (D1 §9.2 R1 row, D1 Appendix A.2 bullet, D2 R1 limitation string):**
   "eight living documents" corrected to nine documents carrying deferred R1–R7 prose overall,
   with the R1 clause itself rendering in the frozen v2 bundle plus six living documents.
2. **Prefix facts (D1 §5, §11.3, Appendix A.2 bullets):** the executed 534-case manifest carries
   34 distinct prefixes (10 single-class); prefix-majority accuracies recorded as 0.821
   (full-dataset in-sample, Session 16 H5), 0.8625 (in-sample, Session 22 audit — source
   computation not identified in the record), 0.7625 (train-derived out-of-sample over 28
   clusters); the planning-era 35/9 figures are retained only as a documented discrepancy.
3. **D4:** stale source reference for the endpoints table replaced with
   `reports/statistical_analysis_plan.md`.

## 5. Failures and deviations

- **No experiment failures** (no experiments were run). **No test suite was re-run**, so no test
  result is claimed: the 788-passed/2-failed status is reported attribution to the frozen HEAD per
  Session 23A R5.
- **No deviations from the approved plan.** Two drafting defects were found by the in-session
  self-check and fixed in place before later deliverables were written (recorded above).
- **Unresolved items are not defects of this session:** they are catalogued in
  `paper/session23b_unresolved_items.md` and reflected in the D1 status banner.

## 6. Constraint compliance

No git mutations (no add/commit/checkout/stash); no experiment reruns; no editing-agent calls; no
held-out test-label access; writes limited to new paths (`paper/session23b_*`,
`reports/session23b_execution_report.md`, `reports/session23b_hash_ledger.json`); tests untouched;
the six pinned living documents byte-identical (final re-check recorded in
`reports/session23b_hash_ledger.json`); the pre-existing dirty tree preserved exactly.

## 7. Final state

The draft is **not submission-ready**: unverified citations remain marked `[CITATION NEEDED]`,
nine analyses were never executed, and reproducibility items (re-pinning, ENV-OPENCLIP delta,
C1_nn run-to-run variance, agent nondeterminism) remain open. Final HEAD, branch, git status, and
all hashes are recorded in `reports/session23b_hash_ledger.json`.
