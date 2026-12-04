# Session 23H — Candidate Audit Report

**Session:** 23H (independent audit of the Session 23G candidate package)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only audit. **No experiment, adjudication, test, training, inference,
figure, Git mutation, weight-blob access, or external communication was performed.**
**Decision:** `AUDIT_COMPLETE_WITH_BLOCKERS`.

| | |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |
| **Repository visibility** | PRIVATE (owner-asserted, not independently probed) |
| **Licensing state** | **UNRESOLVED** |
| **RQ2 disposition** | **`not_identifiable`** (unchanged) |
| **C1_nn canonical count** | **9/30** (final committed A16 `21d444e`) |
| **Frozen adjudication input** | **run 1 (10/30)** — historical, not re-run |
| **Test suite state** | **NOT REVALIDATED IN SESSION 23H** — no test was run |

## 1. Overall audit result

The Session 23G candidate package is **scientifically honest on the questions that carry the
paper's conclusions**, and it is **not submission-ready**.

What the package gets right, each independently re-verified against the committed artifacts in
Session 23H:

- **The central agent-editing objective is not presented as successful.** The manuscript states
  the core premise is "not supported" (`:53-56`), that the primary comparison was not identifiable
  (`:53-56`), that the planned LLM model-editing experiment "was blocked before execution by its
  own gate; it produced zero agent calls and zero edits" (`:69-71`), and that "No model-editing
  benefit claim exists in this study" (`:329`). This matches
  `reports/session20_gate_assessment.md:3-8` ("**Verdict: BLOCKED. Do not begin the experiment.**
  … No agent call was made, no edit was generated, no test split was read") and
  `reports/session20_execution_report.md:8-9`. The historical agent-bank comparisons are reported
  as the negative results they are.
- **Oracle results are not presented as deployable performance.** Every oracle mention is labelled
  "not a deployable model" (`:200`) or "not deployable" (`:589`), and the oracle figures are used
  as a *gap* reference (`:491-494`, `:591-595`).
- **Patient-level independence is not claimed.** The manuscript states that no patient identifier
  exists, that lesion-level and image-level resampling coincide, and that "patient-level
  independence is *unavailable*, not established" (`:337-341`), repeated at `:379-381`, `:499-500`,
  `:780-781`, `:796-797` and `:835-836`. This matches `reports/dataset_audit.md:251-258`,
  `reports/reproducibility.md:477-479` and `reports/session22_final_robustness_reproducibility_audit.md:55-57`.
- **Clinical validity, human-validated plausibility, and generalisation beyond the tested setting
  are not claimed.** All 33 occurrences of the relevant terms are either disclaimers or neutral
  background uses; §10.4 (`:780-785`) and the Ethics section (`:851-853`) disclaim them explicitly.
- **The corrected split and the dataset's own seven-point baseline are represented accurately.**
  The pool is 616 → 609 → 534, splits 374/80/80, melanoma 104/22/23, reporting-only official test
  393 (`:368-372`) — matching `data/manifests/split_summary.json` and
  `reports/dataset_audit.md:227-229`. The seven-point figure 0.9443 matches
  `reports/prospective_v2/results_test.csv:2`. (One labelling gap: see F-23H-08.)
- **The hypothesis dispositions are faithful.** All ten frozen dispositions are reproduced exactly
  and none is stated more strongly than adjudicated: H1 not testable under the original protocol
  (`:154`), H2 not identifiable (`:155`), H3 confirmed (`:156`), H4 confirmed as reduction but not
  as equivalence (`:157`), H5 inconclusive due to insufficient precision (`:158`); RQ1 inconclusive
  (`:172`), RQ2 not identifiable (`:173`), RQ3 confirmed (`:174`), RQ4 confirmed (`:175`), RQ5 not
  confirmed (`:176`).
- **The claim matrix preserves all 50 claim IDs and all 12 unresolved-item IDs**, and no claim was
  upgraded merely because its wording was edited. The four patched claims (C009, C031, C033, C034)
  and U008 keep or correctly restate their evidence status. The full 62-row disposition is in
  `paper/session23h_citation_and_claim_audit.json`.
- **The citation disposition holds.** 14 references, 12 verified, 2 retired, 0 unverified, and 0
  `[CITATION NEEDED]` markers. The three specific corrections are confirmed applied verbatim.
  (Two attribution/characterisation defects: F-23H-06, F-23H-07.)

Where the package fails is **presentation integrity, not scientific integrity**: two HIGH findings
in which the candidate's own documents assert things that the artifacts do not support, and one
structural finding that the corrected material is not on `origin/main` at all.

**Summary of findings.**

| Severity | Count | IDs |
|---|---:|---|
| HIGH | 2 | F-23H-01, F-23H-02 |
| MEDIUM | 12 | F-23H-03 … F-23H-13, F-23H-15 |
| LOW | 1 | F-23H-14 |

**What is not wrong.** No finding in this report challenges the study's central negative result, the
H3 confirmation, the H4 reduction-not-equivalence result, the RQ2 `not_identifiable` disposition,
the 9/30 canonical C1_nn count, the 14-file license inventory, or the `UNRESOLVED` release status.
Every finding is a presentation, attribution, provenance, or packaging defect.

## 2. The two HIGH findings

### F-23H-01 — C1_nn estimand conflation in the Session 23G consistency-audit table

**Severity: HIGH**

The Session 23G C1_nn consistency-audit table (paper/session23g_c1nn_consistency_audit.md:31-37) places the primary-symmetry estimate, CI and n in the same columns as the secondary displacement-matched Holm p-values. For the final committed A16 execution 21d444e the table reads: mean 0.0624, 95% CI [0.0270, 0.0992], n eligible 73, p_raw 0.007, p_holm 0.147. In the committed payload those are two different estimands. The primary-symmetry endpoint (primary.C1_nn.v2_primary_symmetry) gives mean_diff 0.0624, CI [0.0270, 0.0992], n_eligible 73, p_value 1e-12, and is not a member of the Holm secondary family. The Holm family member C1_nn:displacement_matched has statistic 0.0494, CI [0.0146, 0.0853], p_raw 0.007, p_holm 0.147. The same conflation is present for every row: run 1 and the seed-5 A16 executions report 0.0867 / [0.0469, 0.1283] / 72 with p_raw 0.001 / p_holm 0.024, where the p-values belong to 0.0744; and 174e0b0 reports 0.0633 / [0.0344, 0.0926] / 74 with p_holm 0.0, where the p-values belong to 0.0695. The sentence at lines 48-50, that the point estimate remains positive and the 95% CI excludes zero while the Holm-adjusted result is not significant, therefore mixes a CI that belongs to one estimand with a p-value that belongs to another. The candidate manuscript does NOT carry this defect: at lines 551-553 it names the run-dependent C1_nn displacement-matched comparison explicitly.

**Recommended action.** Gate A09. Correct the sidecar table so that the primary-symmetry estimate, CI and n and the secondary displacement-matched statistic, CI, p_raw and p_holm are separate columns. Do not change the canonical 9/30 or the historical 10/30 values; they are correct.

### F-23H-02 — The R2 correction is declared applied in the manuscript ledger but is absent from the body

**Severity: HIGH**

The candidate manuscript Section 9.2 R2 row (paper/session23g_candidate_manuscript.md:693) asserts that Sections 7.3 and 7.5 present the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases) and that 0.0714 is stated only as the composition identity 0.7464 - 0.6750 = (4/7)(0.8000 - 0.6750). Verified: the string 0.0714 occurs in the manuscript only at lines 693, 701 and 721, all of which are inside the Section 9.2 correction ledger, the PD-57/PD-58 note and the Section 9.3 withdrawal list. Sections 7.3 and 7.5 contain no paired 0.0, no se 0.0, no CI [0,0], no p 1.0, no bit-identical-predictions statement and no composition identity. The reader-facing body reports the bare magnitudes 0.746429 (C1) against 0.675000 (C3) at lines 461-462, 595, 615 and 806 with no composition explanation. The authoritative source of the R2 restatement and identity is reports/session23a_claim_corrections.json (R2 correction.restatement and correction.identity), which records that the three shared concept heads are the same fitted objects, that per-case discrete predictions are bit-identical on all 80 test cases, and that metrics.paired_concept_accuracy returns exactly 0.0. The claim matrix itself records the treatment as implicit (C014 manuscript_section: 7.5 (implicit via R2 treatment)), which contradicts the manuscript ledger. This is the correction that exists specifically to stop a reader concluding that the agent's bank is worse on concept accuracy, and it is the one correction the body does not carry.

**Recommended action.** Gate A10. Either insert the Session 23A R2 restatement and identity into Section 7.5 of the candidate manuscript, or correct the Section 9.2 R2 cell to state that the treatment is implicit, as the claim matrix already records it. Do not leave the current wording.

### F-23H-03 — Broken internal cross-references in the candidate manuscript

**Severity: MEDIUM**

Seven internal cross-references in paper/session23g_candidate_manuscript.md do not resolve. Section 4.7 does not exist; the highest Section 4 subsection is 4.6. Section 7.3 is titled RQ3: the intervention endpoint, whereas the H2/RQ1 discussion the references point at is in Section 7.2. Broken: line 141-142 (Section 20 preregistration cross-referenced to Section 4.7), line 828 (Section 20 gate failure cross-referenced to Section 4.7), line 121 (RQ1 inconclusive cross-referenced to Section 7.3), line 173 (C2 empty bank cross-referenced to Section 7.3), line 205 (X1 vs C3 unavailability cross-referenced to Section 7.3), lines 295-296 (agent role in the primary question cross-referenced to Section 7.3), lines 412-413 (the withdrawn 0.02 margin cross-referenced to Section 7.3). The error was introduced in the Session 23D pass at paper/session23d_unresolved_items.md:36 and carried into the Session 23G candidate unchanged.

**Recommended action.** Fix the seven cross-references and add a cross-reference integrity check to the drafting verifier so the error cannot recur.

### F-23H-04 — Self-contradictory CI half-width in the pruning result

**Severity: MEDIUM**

The candidate manuscript states, in one sentence, a 95% CI of [-0.0489, +0.0377] and an interval half-width of 0.0489 (paper/session23h_candidate_manuscript.md:562-563). The half-width of that interval is 0.0433 and its width is 0.0866. reports/statistical_analysis_report.md:149 records the correct width: the interval is 0.0866 wide against a margin of 0.02. The field interval_half_width: 0.0489 in reports/adjudication_v2/hypothesis_verdicts.json (H4.detail.equivalence_check) is the outlier source. The estimate and CI are correct against reports/prospective_v2/comparisons.json:14-23 and the verdict inconclusive_interval_too_wide is unaffected; only the stated half-width is wrong, and it is visibly wrong to any reader who adds the two endpoints.

**Recommended action.** Replace the half-width statement with interval width 0.0866 (half-width 0.0433) against a 0.02 resolution floor, and record the conflict between the two source documents in the discrepancy appendix.

### F-23H-05 — Selectively reported significance test on the neural seed-level contrast

**Severity: MEDIUM**

The candidate manuscript reports the neural-condition seed-level test as a Wilcoxon statistic 7.0 with raw p 0.0371 (paper/session23g_candidate_manuscript.md:520-522). The sign test on the same 10 seeds gives p 0.109375, which is not significant at alpha 0.05, and the artifact records the disagreement explicitly: reports/adjudication_v2/seed_level_tests.json:13-15 and :23 record p_signed_rank 0.037109375, p_sign_test 0.109375, tests_agree_at_alpha_0_05 false, and the interpretation that the signed-rank test and the sign test disagree about the same data. reports/statistical_analysis_report.md:99-110 states that a verdict that depends on which test is chosen is not robust, so both are reported and the disagreement is stated. The candidate manuscript makes exactly that disclosure for the B1 authoring test at lines 301-302 but omits it here.

**Recommended action.** Add the sign test result and the recorded test disagreement to the seed-level paragraph, and report the seed-level contrast as non-robust.

### F-23H-06 — Citation-count source mis-attribution in the candidate manuscript

**Severity: MEDIUM**

The candidate manuscript attributes the 12-of-14-verified / 2-retired / 0-unverified disposition to reports/citation_verification.json (paper/session23g_candidate_manuscript.md:228-229, and again in the Section 14 preamble at lines 885-887, and in the status line at line 921). That file is frozen and unchanged (sha256 10a47c57c8c225bd1fd45df317b44c5e12cc903f84c0b083239649c76f018276, matching paper/session23e_citation_audit.json:9) and records n_total 14, n_verified 11, n_unverified 3 at lines 10-12, and lists the Oikarinen entry with status UNVERIFIED at lines 465-468. The 12/2/0 disposition originates in paper/session23f_citation_remediation.json and paper/session23g_citation_change_log.md. A reader who follows the primary pointer finds a contradiction. The Session 23D manuscript attributed the same sentence correctly (paper/session23d_manuscript_corrected.md:218-219); the Session 23G rewrite changed the number but kept the source pointer. The Section 14 preamble is additionally over-broad, because reference 12 carries no resolution in reports/citation_verification.json at all.

**Recommended action.** Re-attribute the 12/2/0 count to the Session 23F and 23G remediation files, state that reports/citation_verification.json still records the 2026-10-13 state (11 verified, 3 unverified) because it is a frozen artifact, and narrow the Section 14 preamble so it does not claim to cover reference 12.

### F-23H-07 — Reference characterizations beyond the stated evidentiary boundary

**Severity: MEDIUM**

The candidate manuscript characterises references 5 and 9 as using LLM-generated candidate concepts (paper/session23g_candidate_manuscript.md:219-221) and as having begun to automate concept selection and concept naming with vision-language models and LLMs (lines 90-91). Neither clause appears in the verified titles (reports/citation_verification.json:33, :59, :159, :239), nor in the proposal's own framing of these three works (Final_Research_Proposal_Guideline_Conditioned_CBM.md:53-54, :118), nor in the bounded novelty scan (reports/novelty_search.md:111-124, :164, :287-290). The manuscript constrains itself to titles and abstracts at lines 224-227: no claim about these works beyond their existence and stated topic is made. The LLM-generated-candidate-concepts clause is therefore outside the manuscript's own stated evidentiary boundary.

**Recommended action.** Replace the two clauses with characterizations supported by the verified titles, or attribute them to a source that establishes them. Do not add new references and do not perform external verification without separate authorization.

### F-23H-08 — The dataset's own seven-point baseline is presented without its annotation-field disclosure

**Severity: MEDIUM**

The candidate manuscript reports the dataset's own seven-point rule at 0.9443 (paper/session23g_candidate_manuscript.md:519-520 and :589-590) under a heading that labels the oracle quantities as not deployable, but never states that C-Rule is a re-implementation that reads the dataset's seven_point_score field (PD-04) and is therefore not an independent algorithm. reports/reproducibility.md:474-476 records that the field is verified against the published 2/1 weighting on every case and that the baseline itself is not an independent algorithm; reports/prospective_experiment_report.md:151 and reports/prospective_v2/results_test.csv:2 record the same, and the latter gives C-Rule balanced accuracy 0.7719, sensitivity 1.0 and specificity 0.5439. A reader can take 0.9443 as the published checklist's achievable performance, which is a materially stronger operating point than the balanced accuracy shows.

**Recommended action.** In Sections 7.6 and 2.2, state that C-Rule 0.9443 is the dataset's own seven_point_score field, annotation-derived and not a re-implementation of the published rule applied by a human reader, and give its balanced accuracy and specificity alongside the AUROC.

### F-23H-09 — The frozen adjudication's run-1 count is not disclosed adjacent to the verdict tables

**Severity: MEDIUM**

The frozen adjudication records holm_after_correction: 10 for H3 (reports/adjudication_v2/hypothesis_verdicts.json, H3 detail). The candidate manuscript reports 9 comparisons significant in the final committed A16 execution in Sections 6.2 and 7.3 (paper/session23g_candidate_manuscript.md:430-433, :551-553) and attributes the verdict tables to reports/adjudication_v2/hypothesis_verdicts.json at line 150, but discloses that the adjudication encodes run 1 only in the front-matter status block at lines 31-32. A reader who opens the cited JSON finds 10 where the text says 9, with the reconciliation roughly thirty lines above the abstract. The disclosure is required because the manuscript's own cited evidence disagrees with the manuscript's own reported count.

**Recommended action.** Add one sentence to Section 2.1 or Section 6.2 and to Section 11.5 stating that the frozen adjudication encodes the original run-1 A16 execution (10/30), that 9/30 is the canonical committed A16 payload, and that no adjudication was re-run.

### F-23H-10 — C2's empty committed bank is mis-attributed to the agent

**Severity: MEDIUM**

The candidate manuscript explains C2's empty committed bank as the unconstrained agent having authored no concept with an annotated counterpart in enough draws to form an evaluable bank (paper/session23g_candidate_manuscript.md:526-528). The frozen artifact records a different mechanism: reports/adjudication_v2/h2_analysis.json:125 states that the agent stage is not empty and that R2 removed every concept it produced, because both matched concepts have negative validation gain and neither beats the majority baseline; :102 records that 7 of 10 draws produced an empty bank and :126 records that 66 of 69 authored concepts had no annotated counterpart. The manuscript's phrasing transfers the cause from the declared, outcome-independent R2 pruning rule to the agent, in the one place where it explains why the confirmatory contrast is unidentifiable.

**Recommended action.** Restate the mechanism: the agent authored two annotated concepts, both removed by rule R2 on negative validation gain, so the committed bank is empty; separately, 66 of 69 authored concepts had no annotated counterpart (PD-24).

### F-23H-11 — The A07 premise is factually false: the environment lock already exists

**Severity: MEDIUM**

The A07 action row states that the work is to fix the two failing tests and add an environment lock including open_clip==3.3.0 (paper/session23e_action_register.md:27), and the publication-readiness report states that there is no environment lock (paper/session23e_publication_readiness_report.md:97). Both are false at the current HEAD: environment.lock exists, is tracked, and pins open-clip-torch==3.3.0 at line 116, with the dependency tree added by commit 54f2a25 itself. The residual true gaps are that the lock was never exercised in a clean environment for the open_clip tree, that no dedicated known-nondeterminism section exists anywhere in the repository, and that no PYTHONHASHSEED, thread-count, torch deterministic-algorithm, --runslow or flaky-test handling is present. reports/session22_final_robustness_reproducibility_audit.md:73-75 also records that the committed lock predates the open_clip tree, which is now outdated.

**Recommended action.** Gate A11. Re-scope A07 to the three true residual gaps: fix the two HEAD-pin test failures, exercise the existing lock in a clean environment for the open_clip tree, and add a dedicated known-nondeterminism statement. Remove the false lock-addition wording.

### F-23H-12 — The 788-passed / 2-failed result is self-reported with no raw log, and the attribution wording mis-states the cause

**Severity: MEDIUM**

The 788-passed / 2-failed result is recorded only in prose and JSON sidecars written by the session that ran it: reports/session23a_execution_report.md:30, reports/session23a_hash_ledger.json:106-113 and reports/session23a_claim_corrections.json:153-164. No raw pytest stdout, exit code or per-test failure text for that run exists in the repository. The only raw capture is experiments/prospective_v2/logs/tests.log, which records 568 passed and was last committed in 21d444e, before the consolidation commit. No test run is recorded at commit 54f2a25. The attribution wording is also misleading: in this corpus pre-existing means pre-existing relative to Session 23A's own changes, not pre-existing before 54f2a25; reports/session23a_claim_corrections.json:179 records that the failures were created by the consolidation commit 54f2a25, which changed HEAD and the tracked/untracked split against pins recorded during Sessions 18 to 22. The mechanism is independently verifiable from source and git: scripts/session18_consolidation_verify.py:41 pins EXPECTED_HEAD 21d444e53e61efef712be9ecb38cc0cb3335c008, whose parent commit is 54f2a25, and the ledger check at :140-141 fails by construction; tests/test_session20_gate.py:167 requires the session-20 additions to appear in git status as untracked, and git show --name-status 54f2a25 shows exactly those eight paths added. The counts are not independently confirmable without a test run, which is not authorized in this session.

**Recommended action.** Gate A11. State the current test state as not revalidated in Session 23H, describe the two failures by mechanism rather than by count, and replace the wording pre-existing from commit 54f2a25 with caused by commit 54f2a25, recorded by Session 23A and not re-executed since.

### F-23H-13 — All Session 23C-23G remediation documents are untracked while stale sign-off rows remain live on origin/main

**Severity: MEDIUM**

All 30 Session 23C, 23D, 23E, 23F and 23G documents are untracked working-tree files. Only four files under paper/ are tracked, and all four are the pre-remediation Session 23B generation. The consequences are structural: the corrected 14-file DermLIP inventory, the UNRESOLVED release status, the corrected C033 clause and every A01 to A08 status live only in untracked files and are not on origin/main. Meanwhile the tracked and pushed state still carries the stale sign-off rows at reports/release_checklist.md:406 (568 tests pass | PASS) and :413 (No credentials, restricted data, or model weights | PASS), a stale tracked count at reports/final_independent_audit.md:225 (20 .npz only, against 33 tracked .npz at HEAD), and the pre-remediation C033 wording at paper/session23b_claim_evidence_matrix.json:698. The false redistribution statements are mostly untracked, but the false PASS rows are not.

**Recommended action.** Gate A12. Before any release, commit the Session 23C-23G remediation set, and correct the stale tracked sign-off rows in reports/release_checklist.md:405-414 and the stale tracked count in reports/final_independent_audit.md:225. Until the set is committed, no release claim can rest on it.

### F-23H-15 — The A06 second limb contradicts the frozen-artifact provenance rule

**Severity: MEDIUM**

The A06 action row instructs the session to apply the Session 23A corrections R1 to R7 in place to the nine living documents and additionally correct the frozen RQ2 coverage_disjunct_on_distinct_banks clause that still reads Both are below the full seven-concept bank's 0.1095 (paper/session23e_action_register.md:26). The second limb conflicts with the governing provenance rule: frozen artifacts are authoritative for what was executed and are preserved byte-identically, and defects inside them are recorded, not rewritten (reports/session23a_claim_corrections.json:8, reinforced by :9 and :29, reports/session23a_issue_remediation.md:108, and paper/session23d_unresolved_items.md:15-17). The frozen clause in question is reports/adjudication_v2/rq_verdicts.json:65, and the same sentence also renders at reports/adjudication_v2/h2_analysis.json:164 and reports/adjudication_v2/hypothesis_verdicts.json:177, and in the superseded reports/adjudication/ mirror. The actionable limb of A06, the nine living documents, is consistent with the rule; the frozen-bundle limb is not.

**Recommended action.** Gate A12 and author decision D2. Reword the second limb to require recording the frozen RQ2 clause as a known defect in a new non-frozen artifact and, if a truthful rendering is needed, re-rendering the corrected clause into a new namespace with the old artifact left intact and cross-labelled as superseded. Do not edit reports/adjudication_v2/* in place.

### F-23H-14 — The weight-blob identifier is a git blob object id, not a content SHA-256

**Severity: LOW**

The prefix 98e374d8... used to identify the 598,516,980-byte DermLIP weight blob is a SHA-1 git blob object id, not a content SHA-256: the repository uses the sha1 object format (git rev-parse --show-object-format returns sha1), and the recorded value is the 40-hex blob OID. A separate content SHA-256, 727b22532b30d027447563d775cbc9b46188ad952c79b0e117eb970efa6bfbfb, is recorded in four tracked files: experiments/session17_e3/encoder_audit.json:52, experiments/session17_e3/hash_ledger.json:136, reports/session17_e3_results.json:184 and reports/session17_e3_execution_report.md:45. The content SHA-256 was not re-verified against the file on disk in this session because that requires hashing the restricted blob. A second methodological note for any future audit: the find idiom -size -600M -size +590M silently misses this file, because GNU find rounds up and its M suffix is MiB, and the blob is 570 MiB; -size -600M -size +500M is required.

**Recommended action.** Label 98e374d8... as a git blob object id wherever it appears and cite 727b2253... as the content SHA-256. Do not re-verify the content hash without explicit authorization to hash the restricted blob.


## 4. Scientific limitations and claim risks

These are the limitations the audit considers material for a reader, beyond the discrete defects
above. They are recorded so that the author can decide which to disclose rather than repair.

| # | Limitation | Where it lives | Risk if not addressed |
|---|---|---|---|
| L1 | The candidate's own correction ledger is not a reliable index of what the body contains (F-23H-02). A reader who trusts the ledger will believe R2 is in the body. | `paper/session23g_candidate_manuscript.md:693` | A reviewer checking the body against the ledger finds the gap and stops trusting the document. |
| L2 | The manuscript reports the canonical 9/30 in tables sourced to a file whose own H3 record says the run-1 10/30 (F-23H-09). | `:150`, `:430-433`, `:551-553` | Appears as an unreconciled inconsistency between the text and its own cited evidence. |
| L3 | The reported difference between the Wilcoxon and sign tests on the same 10 seeds is omitted (F-23H-05), while the analogous omission is explicitly disclosed for the B1 test. | `:520-522` vs `:301-302` | Selective disclosure of inferential strength. A reviewer who finds the artifact will read the manuscript as cherry-picking. |
| L4 | The C-Rule 0.9443 baseline is the dataset's own annotation field, not an independent algorithm, and is not disclosed as such (F-23H-08). | `:519-520`, `:589-590` | The reader takes 0.9443 as the published checklist's achievable performance; its balanced accuracy is 0.7719 and its specificity 0.5439. |
| L5 | The diagnostic-only figures 0.785660 / 0.784897 are reported under a "Robust" classification without the artifact's own warning that `predicted_concepts_plus_features` "deliberately leaks image evidence past the bottleneck; it is not an experimental condition and must never be reported as one" (`reports/encoder_diagnostic.json`), and without the note that the two labelling conventions are not interchangeable (`reports/encoder_metric_verification.json:8`). | `:593-595`, `:707-708` | A diagnostic upper bound is presented as a robustness result. |
| L6 | The δmin-resolution count is also run-dependent (1/10 committed; 2/10 in one rerun record) and this is not flagged. | `:545-548` vs `paper/session23d_unresolved_items.md:176-179` | The manuscript discloses C1_nn run-dependence generically but not that a second reported count moved with it. |
| L7 | The B1 seed/case caveat — "Seeds resample the training procedure, not the case set" — is not carried into the candidate manuscript, although the frozen artifact attaches it to the same finding. | `:299-303`, `:530-531` vs `reports/adjudication_v2/h2_analysis.json:88` | A seed-level finding is read as a case-level result. |
| L8 | The C2 empty-bank mechanism is mis-attributed to the agent (F-23H-10). | `:526-528` | Blames the method for an outcome the declared pruning rule produced. |
| L9 | The manuscript carries 1,011 rows and "1,010 released dermoscopic cases" without reconciling them; the encoding-fidelity figure predates the PD-02 correction. | `:337-338`, `:375-376` | An internal count inconsistency in the dataset section. |
| L10 | The manuscript's §3 wording ("The clinical guideline text used for conditioning **is** the Argenziano et al. dermoscopic seven-point checklist") is loose until §4.3 corrects it to a machine-written summary. | `:234-236` vs `:287`, `:812-814` | Reads as claiming the published text was the conditioning input. |
| L11 | The title's "for Explainable Lesion Triage" is not qualified in the title or abstract; the disclaimer lives in §10.4. | `:1` vs `:75`, `:785` | A title-only reader takes a deployment framing. |
| L12 | The document self-describes as the "Session 23D corrected draft" and refers to "Session 23B drafting" inside a file named `session23g_candidate_manuscript.md`. | `:4`, `:732`, `:946-947` | Cosmetic, but it is a provenance label in a package whose whole point is provenance. |

### Confirmed-correct areas (no action)

The audit verified and found no defect in: the 50/12 ID preservation; the four patched claim rows;
the C1_nn count values and their provenance; the five-execution inventory and all five intervention
timestamps; all three config sha256 values; the H3 core values (0.2816, CI, n, 10/10, 1/10); the
pruning estimate and CI; the S-f aligned value and the withdrawal of the stability prose; the
corrected split and split counts; the 14-file DermLIP inventory and every one of its 14 SHA-256
values; the weight blob's untracked/gitignored/not-on-origin/local-only-retention status; the
absence of written permission; the absence of a root LICENSE; the 0 marker count; and the
correct application of the Session 23F and 23D citation corrections.

## 5. Gate-by-gate status

Full detail is in `paper/session23h_release_gate_register.md`.

| Gate | Status | Blocks manuscript | Blocks release |
|---|---|---|---|
| A03 | `BLOCKED_PENDING_WRITTEN_RESPONSE` | No | **Yes** |
| A06 | `OPEN` | **Yes** | No |
| A07 | `OPEN` (premise corrected by A11) | **Yes** | No |
| A08 | `OPEN` | No | **Yes** |
| A09 | `OPEN` (new) | **Yes** | No |
| A10 | `OPEN` (new) | **Yes** | No |
| A11 | `OPEN` (new) | No directly | No |
| A12 | `OPEN` (new) | No | **Yes** |

**Manuscript submission: NOT CLEARED.** Blockers: A06, A07, A09, A10, and the manuscript-side
defects F-23H-03 through F-23H-10.

**Public artifact release: NOT CLEARED.** Blockers: A03, A08, A12.

**These two clearances are separate, and the separation matters.** A03 blocks artifact release, not
the manuscript: the license question is a *rights* question about the 14 tracked DermLIP/Derm1M
files, and it is not evidence that the scientific manuscript is invalid. Conversely, the scientific
accuracy of the manuscript grants no redistribution rights over model-derived artifacts. A license
problem affecting artifacts must not be described as proof that the manuscript is wrong, and a
correct manuscript must not be described as license clearance.

**A gate is not marked complete because a remediation proposal exists.** A06 is `OPEN` even though
`paper/session23h_living_document_patch_plan.md` is implementation-ready, because the plan has not
been applied, the hash pins have not been re-issued, and D2/D5 are undecided. A07 is `OPEN` even
though the mechanism of both failures is understood, because the suite has not been re-run.

## 6. Explicit submission and release status

| Decision | Status | Reason |
|---|---|---|
| **Manuscript submission** | **NOT CLEARED** | A06 (nine living documents carry superseded clauses; the RQ2 disjunct label is unsupported), A07 (two suite failures; the current suite state is not revalidated; nondeterminism bounds are not recorded as a dedicated statement), A09 (the C1_nn sidecar mis-describes the payload), A10 (the manuscript's own correction ledger asserts a body correction that is absent), plus the manuscript-side defects F-23H-03 to F-23H-10. |
| **Public artifact release** | **NOT CLEARED** | A03 (no written DermLIP clarification; the request is drafted and unsent), A08 (no root LICENSE; release packaging incomplete; F6-F10 not rendered), A12 (all Session 23C-23G remediation documents are untracked while the stale PASS rows are live on `origin/main`). |
| **Repository visibility** | Remains private | No visibility change is authorized. `backup/pre-weight-purge` must not be pushed. |
| **Restricted weight blob** | Local-only, not redistributed | Untracked, gitignored at `.gitignore:34`, absent from origin, reachable in local history only from `backup/pre-weight-purge` (`18b6fc1`). Not opened, read, or hashed in Session 23H. |

**Not authorised and not performed:** submission, publication, repository visibility change,
redistribution of any model-derived artifact, external communication, and any new experiment.

## 7. Checks not performed in Session 23H

- **No test suite was executed.** No test result is claimed and the current suite state is **not
  revalidated**.
- **No experiment, adjudication, training, inference, or benchmark was run.** **No adjudication was
  re-run** and no verdict was regenerated.
- **No model was loaded** and no feature, metric, or artifact was recomputed. Every number was read
  from committed artifacts.
- **The restricted DermLIP weight blob was never opened, read, copied, or hashed.** Only filesystem
  and git object metadata were used.
- **The recorded content SHA-256 of the weight blob was not re-verified**, because that requires
  hashing the restricted blob.
- **No live Hugging Face licence retrieval** and **no external literature query** were performed.
- **Repository privacy was not independently probed**; the record is owner-asserted.
- The `790 collected` suite count, the `1,010 released cases` encoding-fidelity figure at 1,011
  rows, the δmin 2/10 rerun figure, and the 127-fit versus 127-subset enumeration semantics were
  **not re-verified**.
- **Session 23G's 18 asserted single-occurrence manuscript replacements were not re-verified
  occurrence by occurrence**; the resulting outcomes were confirmed instead.

## 8. Annex — gate to finding crosswalk

Which finding touches which gate, and what evidence closes it. This is the crosswalk requested for
this deliverable; it is reproduced in `paper/session23h_release_gate_register.md` §6.

| Gate | Gate subject | Findings touching it | Evidence that would close it | Owner |
|---|---|---|---|---|
| **A03** | Written DermLIP permission, or an approved exclusion plan | F-23H-13 (remediation docs untracked) | A written answer from the DermLIP authors recorded in the repository, **or** an executed removal of every DermLIP-derived tracked file from the public artifact. The drafted request in `paper/session23f_author_permission_request.md` is DRAFT — NOT SENT, and the response is not received. No legal conclusion is offered. | Author |
| **A06** | Nine living-document corrections and the RQ2 coverage clause | F-23H-10, F-23H-15; R1-R7 in the patch plan | All 25 `READY` corrections applied and verified, the hash pins re-issued in the same pass (Session 18-22 ledgers), the superseded-wording scan returning zero, and the frozen bundle's digests unchanged. D2 decided. | Author (D2) + an authorised apply session |
| **A07** | Test failures and nondeterminism documentation | F-23H-11, F-23H-12 | An authorised test session that re-runs the suite under `environment.lock`, confirms the two failures' mechanism against the current HEAD, and a dedicated known-nondeterminism statement added to the reproducibility record. A07's own premise (add an environment lock) must be withdrawn, because the lock exists. | Author (authorise a test session) |
| **A08** | Root `LICENSE`, release packaging, F6-F10 rendering | F-23H-13 | A root LICENSE or an explicit no-license notice added; `reports/release_checklist.md:405-414` updated with the corrected counts and the correct FAIL/UNRESOLVED status for the model-derived row; F6-F10 rendered under the corrected captions in `paper/session23g_candidate_figure_table_plan.md` (F8's caption must carry the corrected R1 clause; F9's must carry the R3 identity). | Author |
| **A09** | C1_nn sidecar estimand conflation (new) | F-23H-01 | `paper/session23g_c1nn_consistency_audit.md:31-37` split into primary-symmetry and secondary-displacement-matched column groups, and the derived sentence at `:48-50` rewritten so each inference stays attached to its own estimand. The canonical 9/30 and the historical 10/30 values do not change. | Author (accept A09) |
| **A10** | R2 declared applied but absent from the body (new) | F-23H-02 | Either the Session 23A R2 restatement and identity inserted into §7.5 of the candidate manuscript, or the §9.2 R2 cell corrected to state the treatment is implicit, as C014 already records. | Author (D5) |
| **A11** | A07's false premise (new) | F-23H-11, F-23H-12 | A07 re-scoped in `paper/session23e_action_register.md:27` to remove the environment-lock clause, and the attribution wording corrected from "pre-existing from commit 54f2a25" to "caused by commit 54f2a25", with the absence of a raw pytest log disclosed. | Author |
| **A12** | Remediation documents untracked; stale PASS rows live (new) | F-23H-13, F-23H-15 | The Session 23C-23G document set committed; `reports/release_checklist.md:406` and `:413` corrected; `reports/final_independent_audit.md:225` corrected; A06's frozen-bundle limb reworded. | Author (release) |
| **A01** | Citation remediation | F-23H-06, F-23H-07 | The 12/2/0 count re-attributed to the 23F/23G remediation files; the two unsupported characterisations replaced or attributed; the Section 14 preamble narrowed. No new reference may be added without separate authorisation. | Author |
| **A05** | C1_nn reconciliation | F-23H-01, F-23H-09 | A09 closed, and the frozen run-1 adjudication's own 10/30 disclosed adjacent to the verdict tables. D1 accepted: dual disclosure, no re-adjudication. | Author (D1) |

**Note on A01 and A05.** These are not among the four gates the Session 23H brief enumerated, but
both are open in the Session 23E register and both are touched by Session 23H findings. They are
carried in the register so that no open gate is dropped between sessions.
