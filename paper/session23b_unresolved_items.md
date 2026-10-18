# Session 23B — Unresolved Items and Open Defects

Companion to `paper/session23b_manuscript_draft.md`; machine-readable claims and permitted
wording live in `paper/session23b_claim_evidence_matrix.json`.

- **Session:** 23B (drafting and reconciliation; no new experiments)
- **Entry state:** branch `main`, HEAD `54f2a254b2a779192dee8e50b5dc1182698e9f31`, pre-existing
  dirty tree only
- **Created:** 2026-10-18
- **Provenance rule:** frozen artifacts are authoritative for what was executed and are preserved
  byte-identically; defects inside them are recorded, not rewritten. In-place edits to
  hash-pinned living documents are deferred under the Session-23A sidecar-only decision
  (`reports/session23a_issue_remediation.md` §7); replacement text lives in
  `reports/session23a_claim_corrections.json`.

The items below are kept in five separated categories so that no reader can mistake a deferred
correction for an applied one, or an unexecuted analysis for a negative result: (1) corrections
already incorporated in the draft; (2) deferred document corrections that remain live in
historical documents; (3) missing citations and methodological details; (4) reproducibility
issues known open; (5) analyses not completed.

---

## 1. Corrections incorporated in this draft (R1–R7)

Statuses and replacement text are from `reports/session23a_claim_corrections.json`; **none of
R1–R7 changed a measured number or a primary verdict** (`reports/session23a_issue_remediation.md`
§8).

| ID | Defect | Resolution status | Where the draft applies it | What remains open |
|---|---|---|---|---|
| R1 | B3 redundancy clause "both below 0.1095" false (C3 = 0.1338 > 0.1095) | generator fixed; comparison now derived from computed rows; frozen clause preserved as the historical record | §7.5 states the corrected reading (guideline bank more redundant than both the unconstrained bank and the full checklist) | clause still rendered in the frozen v2 bundle and six living documents (§2) |
| R2 | "Agent worse by 0.0714" on concept accuracy presented as paired evidence | reproduced from frozen artifacts: shared-concept paired difference exactly 0.0 (se 0.0; CI [0.0, 0.0]; p 1.0; bit-identical predictions on all 80 cases) | §7.3/§7.5: paired 0.0 beside the composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) | living-doc restatement deferred; PD-58 proposed but unregistered |
| R3 | Coverage deficit "worse by 0.571" stated without the bank-size identity | verified (coverage = bank_size/7 for all six banks) | §7.5 states the identity explicitly | disclosure sentence still missing beside the verdict/report claims (§2) |
| R4 | PD-47 regeneration regression (corrected status table not producible by the generator) | generator fixed; fresh render reproduces the committed §1 block and §6 narrative row byte-for-byte | no living document edited; the status table remains hash-pinned and unchanged | register PD-47 closing note and release-checklist B4 line deferred |
| R5 | Release-checklist test counts stale (568/786 vs the suite) | recorded drift: 790 collected at Session-23A end; final run 788 passed / 2 failed, both attributed to consolidation commit `54f2a25` | §9.4 reports counts, attribution, and the not-re-run caveat | checklist §4 and verdict "568 tests" text deferred; re-pinning deferred (§4) |
| R6 | S-f paired contrast misaligned (shipped sign wrong; stability prose propagates it) | call site fixed; aligned sidecar +0.0228 [−0.0081, +0.0546]; frozen artifact preserved | §6.4/§9.3 use the aligned value; "stable under re-partitioning" withdrawn | three prose locations still carry the stability claim; PD-57 proposed but unregistered |
| R7a–d | SE/SD label; p-floor display rounding; latent config default; seed-noise disclosures | R7c fixed in code (`run_intervention_audit.py` default v1→v2); others recorded | §7.3 uses per-case SD 0.449 / SE ≈ 0.0605; 1e-12 labelled a floor; C1_nn run-dependence disclosed | compliance-matrix "SE 0.449" label deferred (R7a); R7b convention unchanged; R7d already disclosed |

---

## 2. Deferred document corrections (sidecar-only decision)

**Decision and rationale.** Corrections are carried in (a) the patched generators, so any
re-render is truthful, and (b) the sidecar records; in-place edits to the entry-state documents
were deferred because those documents are hash-pinned by three test suites
(`tests/test_session19_audit.py`, `tests/test_session20_gate.py`, plus Session 21/22 verifiers and
their ledgers) and referenced by historical ledgers — an in-place rewrite would invalidate those
pins mid-flight. Editors apply the recorded replacement strings at the next full-document
revision, when pins and ledgers are re-issued together.

- **R1 clause** — frozen `reports/adjudication_v2/{h2_analysis,hypothesis_verdicts,rq_verdicts}.json`
  preserve the false clause verbatim (their sha256 values are unchanged and are the recorded
  evidence). Living documents still rendering it: `reports/hypothesis_adjudication.md`,
  `reports/rq_adjudication.md`, `reports/final_proposal_compliance_matrix.md` (two occurrences),
  `reports/final_research_report.md:315`, `reports/final_research_verdict.md:165`,
  `reports/deviation_and_limitation_register.md:135`.
- **R2 restatement** — `reports/final_research_verdict.md:85–86, :97–99` and
  `reports/final_research_report.md:252–255` still present the 0.0714 as paired evidence; the
  C-1 withdrawal is already recorded in `reports/scientific_failure_analysis.md`; PD-58 text is
  prepared.
- **R3 disclosure** — missing beside `reports/final_research_verdict.md:86` and
  `reports/final_research_report.md:253`.
- **R4 closure** — `reports/deviation_and_limitation_register.md` PD-47 closing note and
  `reports/release_checklist.md` "Corrections survive regeneration: FAIL — B4" line. Accepted
  re-render differences on `reports/experiment_status_table.md` (timestamp line 3, +report/+tests
  stage rows, 13/13→15/15 note) are documented.
- **R5 text** — `reports/release_checklist.md` §4 step 6 ("568 tests") and the 15/15 stage
  summary; `reports/final_research_verdict.md` ("568 tests pass").
- **R6 prose** — `reports/prospective_experiment_report.md:106`,
  `reports/final_research_report.md:385–387`, `reports/protocol_deviation_register.md:606`;
  PD-57 text is prepared. The frozen artifact's self-contradiction (pooled C3 ahead with a
  negative paired contrast) is the recorded evidence of the defect.
- **R7a label** — `reports/final_proposal_compliance_matrix.md:207, :279` ("SE 0.449"; it is the
  per-case SD; SE of the mean ≈ 0.0605).
- **Registration status** — PD-57 (S-f misalignment) and PD-58 (0.0714 composition headline) are
  proposed in `reports/session23a_claim_corrections.json` (`new_pd_entries_proposed`) but are
  **not** in the deviation register (PD-01…PD-56); formal registration is deferred with the next
  revision. Nine living documents carry deferred correction prose overall; R1's clause is in six
  of them.
- **Working-tree constraint** — the four generator fixes, the verifier, and the verifier test are
  uncommitted working-tree changes from Session 23A. Committing them changes HEAD and requires
  re-issuing the pinned Session-18/20/21/22 ledgers in the same pass (the Session-18 ledger
  hashes its verifier script). Session 23B made no commits and no edits to these files.

---

## 3. Missing citations and methodological details

**Citations (from `reports/citation_verification.json`; 11 of 14 verified by exact identifier).**

| Ref | Status | Consequence |
|---|---|---|
| Oikarinen et al. | UNVERIFIED — venue and year unresolved; a search returns arXiv:2304.06129 (2023) but the proposal implies an earlier venue; not guessed | draft ref 12 carries `[CITATION NEEDED]`; the related-work characterization is unverified |
| BI-RADS atlas | UNVERIFIED — print atlas, not a journal article; breast track retired (preregistration §12) | no claim depends on it; draft ref 13 marked |
| ISIC 2018 | UNVERIFIED — dataset release; retired arm | no citation claim is made; draft ref 14 marked |

- **Verification method limit.** Resolution was exact-identifier only (CrossRef, arXiv, PMLR);
  title, first author, and year must all agree. Bibliographic search was rejected after it
  returned wrong-year and wrong-topic items. Characterizations of cited works (§3 of the draft)
  rest on titles/abstracts only; full-text claims were never verified.
- **Novelty search limit.** `reports/novelty_search.md` states its characterizations were written
  from search output, not full text, and its closing checklist does **not** claim "no overlapping
  work found"; full overlap is not the case either. Novelty remains unconfirmed (see §5.9).

**Methodological details.**

- **Guideline variable (PD-03, open).** The conditioned text is a machine-written summary
  generated from an in-code literal, with no criterion definitions; "guideline conditioning" in
  this study means criterion names and weights visible to the prompt, nothing more. Any stronger
  reading is unsupported.
- **Encoder artifact license.** `redlessone/DermLIP_ViT-B-16` (revision
  `2509ca14a9971bdee4a1e35d8c107754fd158631`) carries a model-card inconsistency (YAML
  `cc-by-nc-4.0` vs card text CC BY-NC-ND 4.0), recorded verbatim in
  `reports/session17_e3_execution_report.md` and §12 of the draft; non-commercial constraints bar
  clinical/commercial deployment of that artifact, which the study does not propose.
- **Dataset documentation drift.** `reports/dataset_audit.md` §3.2–§3.3 carries pre-execution
  option-C projections (pool 539; 77 removed, all benign; melanoma 151→151), while the executed
  frozen records are: PD-06 first (616→609; 7 excluded, including 2 melanoma; melanoma 151→149),
  then option C (609→534; 75 removed; melanoma retained). The audit's later sections were updated
  ("616 → 609 → 534") but §3.2–§3.3 and the §9.3 prefix table were not; in-place edits deferred.
- **Prefix-convention discrepancy (recorded, not reconciled).** The executed manifest
  (`data/manifests/primary_splits.csv`, 534 rows) yields **34 distinct prefixes and 10
  single-class** (re-verified read-only during drafting); the evidence dossier and the S-f
  deviation record use 34 prefixes. Planning-era documents (`reports/statistical_analysis_plan.md`
  §6.2, `reports/statistical_analysis_report.md`, `reports/comparability_audit.md`,
  `reports/protocol_deviation_register.md:295`, `reports/dataset_audit.md` §9.3) state 35
  prefixes / 9 single-class and 0.8218/0.8210 under a pre-PD-06 convention. Prefix-majority
  accuracies in the record span 0.821 (full-dataset in-sample; `reports/session16_concept_sufficiency_results.json`),
  0.8625 (in-sample, per the Session 22 audit; **its source computation is not identified in the
  record**), and 0.7625 (train-derived out-of-sample over 28 clusters; Session 16 H5).

---

## 4. Reproducibility issues (known open)

1. **Two pre-existing suite failures at the entry tree**, attributed by Session 23A to the
   consolidation commit `54f2a25` (reported attribution; **not re-run in Session 23B**):
   `tests/test_session18_consolidation.py::test_verifier_reproduces_the_consolidated_evidence`
   (its verifier pins `EXPECTED_HEAD = 21d444e5…`; HEAD is now `54f2a254…`) and
   `tests/test_session20_gate.py::test_no_run_artifacts_and_additions_only_footprint` (the
   Session-20 additions are now tracked, so the untracked-footprint assertion fails). Neither
   test reads Session 23A/23B files; zero failures are attributable to them.
2. **Isolated-recipe `.git` dependency.** Nine git-dependent tests fail in a tree without `.git`
   (777 passed; stage summary 14/15). An artifact of the documented isolation recipe, not of the
   suite.
3. **Re-pinning deferred.** Re-pinning the Session-18/20 suites to the post-commit HEAD is
   deferred because the Session-18 ledger hashes its verifier script; re-issuing must accompany a
   future commit together with that ledger.
4. **`ENV-OPENCLIP` delta.** The frozen package manifest is byte-identical on 22 of 23 inputs
   plus one recorded environment delta: `open_clip_torch` 3.3.0 in the executed tree; the
   committed lock predates it. `environment.lock` matches the installed environment on all other
   134 pins.
5. **`C1_nn` run-to-run variation.** The only condition whose artifacts vary run-to-run:
   seed-level Wilcoxon p 0.0371 (committed) vs 0.01953125 (rerun); δmin resolved 1/10 vs 2/10.
   Affected artifacts are allowlisted/explained; neural conditions are excluded from the
   mechanistic audit (no single checkpoint).
6. **Statistical floors and last-bit arithmetic.** p = 1e-12 is a floor; bootstrap B = 2000
   resolves non-zero p only to 0.001; H1's p is 0.126 committed vs 0.129 under independent
   recomputation (same draws, identical CIs); the E3 oracle contrast is +0.216811
   [+0.092718, +0.344583] in the artifact vs +0.216629 under Session 22's rounded-anchor
   recompute — the artifact governs. R7b: p-floor entries round to 0.0 at 6 decimals in the
   frozen Holm table (display convention only).
7. **Agent backend nondeterminism.** Declared non-deterministic at temperature 0.0; LLM caching
   anchors the frozen banks to one execution history. Not resolvable retrospectively without
   re-execution.
8. **R4 status-table regeneration history.** The generator is fixed and a fresh render is
   byte-stable for §1/§6, but the historical regression and the deferred register/checklist
   closure remain on record.

---

## 5. Analyses not completed

These are outcomes of the process, not defects to be re-framed (draft Appendix A.3).

1. **Session 20 model-editing experiment — never executed.** Stage-0 gate failed on 2 of 7 items
   (S0-3, S0-5) plus one environmental precondition (verified reproducible model). Counters
   remained at zero: zero agent calls, zero edits generated, zero test reads. The preregistration
   is a DRAFT–NOT EXECUTED (`experiments/session20_agent_editing/preregistration.md`). No
   agent-benefit claim is made anywhere in the draft.
2. **Manual trace-provenance/accuracy audit — not defined.** The 30-trace stratified manual
   procedure with inter-rater kappa was never defined or executed; `human_review.status =
   not_performed`. The Session 21 trace audit is computational only (20/20 automated checks);
   H5's manual clause is unexamined — not refuted.
3. **Human plausibility / source-criterion review — not commissioned.** No human study, no
   domain reviewer; the RQ5/H5 human clause remains unclosed.
4. **Second encoder — not run.** E3 tested one domain-pretrained arm (DermLIP) against one
   bit-exact control, without fine-tuning; no generality claim beyond that arm.
5. **127-subset enumeration — excluded by design.** The exhaustive best-subset re-enumeration
   (127 fits) was excluded; the recorded ceiling (+0.033562 vs margin 0.079845) stands as the
   recorded value and was not re-executed.
6. **Image-level interventions — not run.** The Session 21 audit covers concept/mask-level
   behavior and explicitly does not establish plausibility or clinical validity.
7. **Patient-level analyses — unavailable.** Derm7pt carries no patient identifier (`case_id`
   maps 1:1 to `case_num`, populated for 27/1011 rows); all intervals are lesion/image-level.
8. **Data-scale arm implied by Session-16 H4/E2 — not run.** The named alternative to the
   human-validation gate remains a deferred follow-up.
9. **Systematic novelty confirmation — not performed.** Full-text verification of related-work
   characterizations was not done; "no overlapping work found" is explicitly not claimed, and
   novelty remains unconfirmed beyond exact-identifier existence (see §3).

---

**Primary sources for this file:** `reports/session23a_claim_corrections.json`,
`reports/session23a_issue_remediation.md`, `reports/session23a_execution_report.md`,
`reports/session22_issue_register.json`, `reports/session22_final_robustness_reproducibility_audit.md`,
`reports/citation_verification.json`, `reports/novelty_search.md`, `reports/dataset_audit.md`,
`data/manifests/split_summary.json`, `data/manifests/primary_splits.csv`,
`experiments/session20_agent_editing/preregistration.md`, `reports/explanation_trace_audit.md`,
`reports/adjudication_v2/hypothesis_verdicts.json`, `reports/session16_concept_sufficiency_results.json`.
