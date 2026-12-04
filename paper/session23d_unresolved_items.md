# Session 23D — Unresolved Items and Open Defects

Companion to `paper/session23d_manuscript_corrected.md`; machine-readable claims and permitted
wording live in `paper/session23d_claim_evidence_matrix.json`. This file supersedes
`paper/session23b_unresolved_items.md` (preserved byte-identically) and keeps a strict five-way
separation: (1) corrections completed in this session; (2) corrections still blocked because they
require author, legal, or external clarification; (3) citations that still require verification;
(4) test-suite or environment problems that were not re-executed; (5) analyses that were never
performed and must not be described as completed.

- **Session:** 23D (correction pass applying the Session 23C independent audit
  (`paper/session23c_independent_audit.md`); no new experiments)
- **Entry state:** branch `main`, HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`
- **Created:** 2026-10-19
- **Provenance rule:** frozen artifacts are authoritative for what was executed and are preserved
  byte-identically; defects inside them are recorded, not rewritten. The corrected manuscript is a
  new document; the Session 23B draft and all Session 23C artifacts are preserved byte-identically.
  In-place edits to hash-pinned living documents remain deferred under the Session-23A sidecar-only
  decision (`reports/session23a_issue_remediation.md` §7); replacement text lives in
  `reports/session23a_claim_corrections.json`.

---

## 1. Corrections completed in this session

### 1.1 Applied in Session 23D (Session 23C audit findings F-23C-01…F-23C-10)

| Finding | Correction applied | Where |
|---|---|---|
| F-23C-01 | Prefix counts: executed 34 prefixes / 10 single-class used in the matrix; planning-era 35/9 retained as a documented discrepancy | claim matrix C028; manuscript §5/§11.3 re-verified; Appendix A.2 wording updated |
| F-23C-02 | Living-document count: nine (C044 limitation string and U010 reason corrected; no residual "eight" strings in the corrected manuscript) | claim matrix C044/U010; string scan recorded |
| F-23C-03 | Profile figures: executed 28 of 220 (12.73%; 143 images, 23.48%), ceiling 0.9294 used; 29/223 (13.0%, 0.9286) kept as pre-PD-06 historical | manuscript §5; Appendix A.2 bullet; claim matrix C042 |
| F-23C-04 | License: gated access and CC BY-NC-ND 4.0 terms recorded verbatim; release/redistribution status UNRESOLVED; research-use scope; external evidence separated | manuscript §12; claim matrix C033; `reports/session23d_hash_ledger.json` external_evidence |
| F-23C-05 | §6.2: 25 lesion-prefix clusters (primary C3; C1/C4 carry 26) | manuscript §6.2 |
| F-23C-06 | Source path corrected to `concepts/edits_v2.jsonl` (737 lines; `concepts/provenance/` holds only `calls_v2.jsonl`, 53 lines) | claim matrix C025 |
| F-23C-07 | Not-completed register completed to nine items: data-scale arm (H4/E2 counterpart, unresolved item 5.8) added; Session 20 cross-referenced to §4.7/§10.1 | manuscript §11.10; claim matrix C046 |
| F-23C-08 | Thapa characterization corrected to concept intervention for debugging; reference-4 title restored ("Multitask Multimodal Neural Nets") | manuscript §1/§3/§14; claim matrix C034; U008 metadata |
| F-23C-09 | Evidence state: correction produced at HEAD `3eefeed…` (one commit past the drafting HEAD `54f2a254…`, commit "gathering the evidence", 18 files, 4115 insertions, four scripts modified); frozen evidence unchanged | manuscript header |
| F-23C-10 | External re-verification attempt recorded, not adopted; reference 12 remains `[CITATION NEEDED]` | manuscript §14; §3 below; claim matrix C034 |

### 1.2 Carried from Session 23B: R1–R7 dispositions (applied since drafting; unchanged)

Statuses and replacement text are from `reports/session23a_claim_corrections.json`; **none of
R1–R7 changed a measured number or a primary verdict** (`reports/session23a_issue_remediation.md`
§8).

| ID | Defect | Resolution status | Where the corrected draft applies it | What remains open |
|---|---|---|---|---|
| R1 | B3 redundancy clause "both below 0.1095" false (C3 = 0.1338 > 0.1095) | generator fixed; comparison now derived from computed rows; frozen clause preserved as the historical record | §7.5 states the corrected reading (guideline bank more redundant than both the unconstrained bank and the full checklist) | clause still rendered in the frozen v2 bundle and six living documents (§2) |
| R2 | "Agent worse by 0.0714" on concept accuracy presented as paired evidence | reproduced from frozen artifacts: shared-concept paired difference exactly 0.0 (se 0.0; CI [0.0, 0.0]; p 1.0; bit-identical predictions on all 80 cases) | §7.3/§7.5: paired 0.0 beside the composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) | living-doc restatement deferred; PD-58 proposed but unregistered |
| R3 | Coverage deficit "worse by 0.571" stated without the bank-size identity | verified (coverage = bank_size/7 for all six banks) | §7.5 states the identity explicitly | disclosure sentence still missing beside the verdict/report claims (§2) |
| R4 | PD-47 regeneration regression (corrected status table not producible by the generator) | generator fixed; fresh render reproduces the committed §1 block and §6 narrative row byte-for-byte | no living document edited; the status table remains hash-pinned and unchanged | register PD-47 closing note and release-checklist B4 line deferred |
| R5 | Release-checklist test counts stale (568/786 vs the suite) | recorded drift: 790 collected at Session-23A end; final run 788 passed / 2 failed, both attributed to consolidation commit `54f2a25` | §9.4 reports counts, attribution, and the not-re-run caveat | checklist §4 and verdict "568 tests" text deferred; re-pinning deferred (§4) |
| R6 | S-f paired contrast misaligned (shipped sign wrong; stability prose propagates it) | call site fixed; aligned sidecar +0.0228 [−0.0081, +0.0546]; frozen artifact preserved | §6.4/§9.3 use the aligned value; "stable under re-partitioning" withdrawn | three prose locations still carry the stability claim; PD-57 proposed but unregistered |
| R7a–d | SE/SD label; p-floor display rounding; latent config default; seed-noise disclosures | R7c fixed in code (`run_intervention_audit.py` default v1→v2); others recorded | §7.3 uses per-case SD 0.449 / SE ≈ 0.0605; 1e-12 labelled a floor; C1_nn run-dependence disclosed | compliance-matrix "SE 0.449" label deferred (R7a); R7b convention unchanged; R7d already disclosed |

---

## 2. Corrections still blocked (author/legal/external clarification required)

- **DermLIP artifact release/redistribution status — UNRESOLVED.** Live retrieval of
  `https://huggingface.co/redlessone/DermLIP_ViT-B-16` on 2026-10-19 (recorded in
  `reports/session23d_hash_ledger.json`, external_evidence) confirms three disagreeing elements:
  HF license tag `cc-by-nc-4.0`; model-card body `license: cc-by-nc-nd-4.0`; gated access terms
  "DermLIP is released under CC BY-NC-ND 4.0 for non-commercial academic research" with
  conditions that must be accepted (approval automatic). The gate terms are stricter than the
  tag; the artifact remains gated. **Resolution requires author/legal clarification and was not
  attempted in this session.** The study's use is non-commercial research on the frozen encoder;
  it redistributes neither weights nor derivatives; no legal interpretation is offered.
- **In-place edits to the nine living documents — deferred (sidecar-only decision).** Corrections
  are carried in (a) the patched generators and (b) the sidecar records; entry-state documents
  are hash-pinned by test suites (`tests/test_session19_audit.py`, `tests/test_session20_gate.py`,
  plus Session 21/22 verifiers and ledgers) and referenced by historical ledgers, so an in-place
  rewrite would invalidate those pins mid-flight. Editors apply the recorded replacement strings
  at the next full-document revision, when pins and ledgers are re-issued together.
  - **R1 clause** — frozen `reports/adjudication_v2/{h2_analysis,hypothesis_verdicts,rq_verdicts}.json`
    preserve the false clause verbatim (sha256 unchanged; recorded evidence). Living documents
    still rendering it: `reports/hypothesis_adjudication.md`, `reports/rq_adjudication.md`,
    `reports/final_proposal_compliance_matrix.md` (two occurrences),
    `reports/final_research_report.md:315`, `reports/final_research_verdict.md:165`,
    `reports/deviation_and_limitation_register.md:135`.
  - **R2 restatement** — `reports/final_research_verdict.md:85–86, :97–99` and
    `reports/final_research_report.md:252–255` still present the 0.0714 as paired evidence; the
    C-1 withdrawal is recorded in `reports/scientific_failure_analysis.md`; PD-58 text prepared.
  - **R3 disclosure** — missing beside `reports/final_research_verdict.md:86` and
    `reports/final_research_report.md:253`.
  - **R4 closure** — `reports/deviation_and_limitation_register.md` PD-47 closing note and
    `reports/release_checklist.md` "Corrections survive regeneration: FAIL — B4" line.
  - **R5 text** — `reports/release_checklist.md` §4 step 6 ("568 tests") and the 15/15 stage
    summary; `reports/final_research_verdict.md` ("568 tests pass").
  - **R6 prose** — `reports/prospective_experiment_report.md:106`,
    `reports/final_research_report.md:385–387`, `reports/protocol_deviation_register.md:606`;
    PD-57 text prepared.
  - **R7a label** — `reports/final_proposal_compliance_matrix.md:207, :279` ("SE 0.449"; it is
    the per-case SD; SE of the mean ≈ 0.0605).
  - **Registration status** — PD-57 (S-f misalignment) and PD-58 (0.0714 composition headline)
    are proposed in `reports/session23a_claim_corrections.json` (`new_pd_entries_proposed`) but
    are **not** in the deviation register (PD-01…PD-56); formal registration is deferred with
    the next revision. Nine living documents carry deferred correction prose overall; R1's
    clause is in six of them.
- **`reports/dataset_audit.md` drift — recorded, not edited.** §3.1 retains the pre-PD-06
  primary-pool figures (29 of 223, 13.0%, ceiling 0.9286; and §3.2–§3.3 carry pre-execution
  option-C projections). The executed frozen records (PD-06 first: 616→609, 7 excluded incl. 2
  melanoma, melanoma 151→149; then option C: 609→534, 75 removed, melanoma retained;
  profile inconsistency 28/220, 143 images, ceiling 0.9294) govern and are used in the corrected
  manuscript (§5) and claim matrix (C042); the discrepancy is recorded in Appendix A.2 of the
  corrected manuscript and here. In-place edit deferred with the other living-document
  corrections.
- **Working-tree constraint.** The four generator fixes (`scripts/build_adjudication.py`,
  `scripts/render_experiment_report.py`, `scripts/run_grouped_sensitivity.py`,
  `scripts/run_intervention_audit.py`), the Session-23A verifier, and the verifier test are
  committed together in `3eefeed` ("gathering the evidence") with the Session-23B artifacts;
  the Session-23C artifacts remain uncommitted untracked additions. Committing the 23C files or
  future edits changes HEAD and requires re-issuing the pinned Session-18/20/21/22 ledgers in
  the same pass (the Session-18 ledger hashes its verifier script). Session 23D made no commits
  and no edits to existing files.

---

## 3. Citations that still require verification

**From `reports/citation_verification.json`; 11 of 14 verified by exact identifier.** No new
citation was adopted or verified in Session 23D; the only citation-level changes are the two
characterization corrections of F-23C-08, which rest on titles already in the verification
record.

| Ref | Status | Consequence |
|---|---|---|
| Oikarinen et al. (draft ref 12) | UNVERIFIED — venue and year unresolved; the Session 23C external attempt showed arXiv:2304.06129 is "Label-Free Concept Bottleneck Models" (Oikarinen et al., ICLR 2023) — a different work from the proposal's "explainable AI for medical imaging" characterization — and was **not adopted**; the intended work must be re-identified from the proposal text | draft ref 12 carries `[CITATION NEEDED]`; the related-work characterization is unverified |
| BI-RADS atlas (draft ref 13) | UNVERIFIED — print atlas, not a journal article; breast track retired (preregistration §12) | no claim depends on it; draft ref 13 marked |
| ISIC 2018 (draft ref 14) | UNVERIFIED — dataset release; retired arm; the Session 23C external attempt located a candidate (Codella et al., arXiv:1902.03368) but did **not** adopt it into the record | no citation claim is made; draft ref 14 marked |

- **Verification-method limit.** Resolution was exact-identifier only (CrossRef, arXiv, PMLR);
  title, first author, and year must all agree. Bibliographic search was rejected after it
  returned wrong-year and wrong-topic items. Characterizations of cited works (§3 of the
  corrected manuscript) rest on titles/abstracts only; full-text claims were never verified.
- **Characterization corrections applied in 23D (F-23C-08).** Thapa et al. now described per its
  verified title ("Beyond Explanation: Debugging Medical Imaging Models via Concept
  Intervention"); the Kawahara title restored to "…Multitask Multimodal Neural Nets." U008
  ("all referenced literature is accurately characterized") stays open because three references
  remain unverified.
- **Novelty search limit.** `reports/novelty_search.md` states its characterizations were written
  from search output, not full text, and its closing checklist does **not** claim "no overlapping
  work found"; full overlap is not the case either. Novelty remains unconfirmed (§5, item 9).

**Methodological details.**

- **Guideline variable (PD-03, open).** The conditioned text is a machine-written summary
  generated from an in-code literal, with no criterion definitions; "guideline conditioning" in
  this study means criterion names and weights visible to the prompt, nothing more. Any stronger
  reading is unsupported.
- **Encoder artifact license (F-23C-04).** See §2 above; the release/redistribution status is
  UNRESOLVED and the gated CC BY-NC-ND 4.0 terms govern access to the model files.

---

## 4. Test-suite and environment problems not re-executed

1. **Two pre-existing suite failures at the entry tree**, attributed by Session 23A to the
   consolidation commit `54f2a25` (reported attribution; **not re-run in Session 23D**):
   `tests/test_session18_consolidation.py::test_verifier_reproduces_the_consolidated_evidence`
   (its verifier pins `EXPECTED_HEAD = 21d444e5…`; HEAD is now `3eefeed…`) and
   `tests/test_session20_gate.py::test_no_run_artifacts_and_additions_only_footprint` (the
   Session-20 additions are now tracked, so the untracked-footprint assertion fails). Neither
   test reads Session 23B–23D files; zero failures are attributable to them.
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

## 5. Analyses never performed (must not be described as completed)

These are outcomes of the process, not defects to be re-framed (Appendix A.3). None was executed
in Session 23D; the corrected manuscript's §11.10 now enumerates all nine across §11.10 and
§4.7/§10.1 (the Session 20 entry is covered at §4.7/§10.1).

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
   human-validation gate remains a deferred follow-up (added to the corrected manuscript's
   §11.10 register per F-23C-07).
9. **Systematic novelty confirmation — not performed.** Full-text verification of related-work
   characterizations was not done; "no overlapping work found" is explicitly not claimed, and
   novelty remains unconfirmed beyond exact-identifier existence (§3).

---

**Primary sources for this file:** `reports/session23a_claim_corrections.json`,
`reports/session23a_issue_remediation.md`, `reports/session23a_execution_report.md`,
`reports/session22_issue_register.json`, `reports/session22_final_robustness_reproducibility_audit.md`,
`reports/citation_verification.json`, `reports/novelty_search.md`, `reports/dataset_audit.md`,
`data/manifests/split_summary.json`, `data/manifests/primary_splits.csv`,
`experiments/session20_agent_editing/preregistration.md`, `reports/explanation_trace_audit.md`,
`reports/adjudication_v2/hypothesis_verdicts.json`, `reports/session16_concept_sufficiency_results.json`,
`paper/session23c_independent_audit.md`, `paper/session23c_claim_audit.json`,
`paper/session23c_publication_blockers.md`; live external retrieval of
`https://huggingface.co/redlessone/DermLIP_ViT-B-16` (2026-10-19; recorded in
`reports/session23d_hash_ledger.json`).
