# Session 23J — Execution Report

**Session:** 23J (author decision resolution and A06 readiness)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only decision preparation. **No correction was applied.**
**Decision:** `COMPLETE_WITH_BLOCKERS`.

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |
| **D2** | **AWAITING AUTHOR APPROVAL** — recommended default recorded, not decided |
| **D7** | **AWAITING AUTHOR APPROVAL** — recommended replacement recorded, not applied |
| **A06** | **OPEN** — scope reconciled; not applied |

> **No test, experiment, training, inference, adjudication, benchmark, figure generation, or
> held-out-label read occurred in this session.** The frozen adjudication bundle was read and
> re-hashed, never re-run. No restricted artifact was opened, read, copied, or hashed. No
> external communication was sent. No Git history was mutated.

---

## 1. Scope and authorization

Session 23J was authorized to prepare a decision-ready authorization package for the author
decisions blocking the A06 living-document correction pass, and to create exactly three new
documentation files. It was **not** authorized to apply any correction to a tracked living
document, edit any predecessor, alter the frozen adjudication or verdict bundle, run a test,
experiment, training, inference, benchmark, adjudication, or figure generation, read held-out
labels, access the restricted DermLIP weight blob, commit, tag, push, reset, rebase, clean,
mutate Git history, change repository visibility, publish an artifact, contact any external
party, offer a licensing conclusion, or claim submission or artifact-release clearance.

**Constraints observed, and how each was honoured:**

| Constraint | How it was honoured |
|---|---|
| No modification of tracked living documents | All nine A06 target documents were read only. Their digests were recomputed and match the pre-apply baseline in `reports/session23h_hash_ledger.json`. |
| No modification of any Session 23A-23I predecessor | Read only. The three discrepancies found are recorded in new files, not fixed in place. |
| No change to the frozen adjudication or verdict bundle | Read and re-hashed only. All six digests in `reports/adjudication_v2/` match the values recorded in `reports/session23h_hash_ledger.json` and `paper/session23i_consistency_checklist.md` check 12. No adjudication was re-run. |
| No test, experiment, training, inference, adjudication, benchmark, figure, or held-out-label access | **None occurred.** The only measurements performed were read-only string-occurrence counts and SHA-256 digests over already-committed files, plus one arithmetic check over an already-committed CSV. |
| No access to, loading, copying, uploading, or redistribution of the restricted DermLIP weight blob | The blob was **never opened, read, copied, or hashed.** Only filesystem metadata was used. |
| No commit, tag, push, reset, rebase, clean, or Git history mutation | No Git write command was run. `git rev-parse`, `git status`, `git diff`, `git log`, `git ls-files`, `git ls-tree` and `git branch` (read-only) only. HEAD, branch, and ref state are unchanged. |
| No change to repository visibility; no artifact published; no external communication | None. |
| No legal conclusion about licensing | Licensing remains `UNRESOLVED`. No licence view is offered anywhere in the package. |
| No claim of passing tests unless an authorized run occurred | **No test run occurred.** The current suite state is **not revalidated in Session 23J**. |
| No silent resolution of disagreement between historical evidence and candidate documents | Every disagreement found is recorded as a numbered finding in the new files. Nothing was reconciled in place. |
| Exactly three new files, each created only after its target path was confirmed absent | Confirmed individually and by a repository-wide `*session23j*` search that returned nothing. |

---

## 2. Entry state

- Path `/home/aminul/Development/research/concept-cbm-guidelines`, branch `main`, HEAD
  `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` — **matches the expected HEAD**.
- `git status --porcelain` showed untracked entries only: **0 tracked modifications, 0 staged
  changes, 47 untracked files** (42 under `paper/`, 5 under `reports/`).
- `origin/main` was at the same commit; `git rev-list --left-right --count origin/main...HEAD`
  returned `0  0`. The local branch `backup/pre-weight-purge` is at `18b6fc1` and was not
  touched. `master` is at `1b260fd` and was not touched. The stash list was empty.
- All three Session 23J target paths were confirmed **free** before creation, individually and
  by a repository-wide `*session23j*` search that returned nothing.
- No root `LICENSE` and no tracked licence file of any name.
- The restricted weight blob was not accessed. Only `ls -la` filesystem metadata was used.

**Cross-check against the reported state.** The Session 23I report recorded entry/exit HEAD
`3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, branch `main`, 0 tracked modifications, 0 staged
changes, and 47 untracked files at its exit. **All of these matched.** The working tree was
re-inspected independently rather than assumed, per the brief.

---

## 3. Actions performed

1. **Repository inspection.** Path, branch, HEAD, tracked/staged/untracked state, ref state,
   stash state, and the untracked inventory. No write operation.
2. **Predecessor review.** Read `paper/session23h_author_decision_log.md`,
   `paper/session23h_release_gate_register.md`, `paper/session23h_living_document_patch_plan.md`,
   `paper/session23i_consistency_checklist.md`, `reports/session23i_execution_report.md`,
   `reports/session23h_execution_report.md` (structure), and the relevant sections of
   `paper/session23h_candidate_audit_report.md` (F-23H-09, F-23H-11, F-23H-12, the L1-L12
   ledger) and `paper/session23h_c1nn_reconciliation.md`.
3. **D7 evidence re-derivation.** Read the C014 row and the R2 issue out of
   `paper/session23g_candidate_claim_matrix.json` and `reports/session23a_claim_corrections.json`
   by structured key lookup; read `reports/prospective_v2/concept_quality.csv`; re-derived the
   C1 seven-concept macro (0.746429), the C3 three-concept macro (0.675000), the removed-set
   mean (0.800000) and the retained-set mean (0.675000) from that CSV; and confirmed
   `0.746429 - 0.675000 = 0.071429` and `(4/7)(0.800000 - 0.675000) = 0.071429`.
4. **D7 propagation sweep.** A repository-wide search for `highest-accuracy` / `highest accuracy`
   across `*.md` and `*.json`, excluding `.git` and `.venv`, returning **15 occurrences across
   12 files**. Each occurrence was classified as an affirmative assertion (12) or a
   defect-characterising quotation (3), and each file was classified as tracked or untracked.
5. **D2 evidence re-verification.** Read the RQ2 `coverage_disjunct_on_distinct_banks` object at
   `reports/adjudication_v2/rq_verdicts.json:63-66`; re-verified the three redundancy values
   from `reports/adjudication_v2/h2_analysis.json` -> `B3_coverage_redundancy.rows` (C2_unpruned
   0.0334, C3 0.1338, C1 0.1095); confirmed the RQ2 verdict string is `not_identifiable` and
   that the two independent grounds (three-factor confound; empty C2 bank) do not involve the
   redundancy clause; and searched `configs/`, `reports/`, `src/` and `scripts/` for
   "materially", confirming it appears **only as an ordinary adverb and never with a number**,
   and that the nearest preregistered redundancy quantities are R3 = 0.90 and the observed
   maximum 0.255 (`configs/preregistration_v2.md:291`).
6. **Frozen-bundle digest re-verification.** Recomputed SHA-256 over the six files in
   `reports/adjudication_v2/` and over the three frozen artifacts in the Session 23H ledger's
   `frozen_bundle` block. All matched.
7. **A06 pre-apply gate execution (read-only).** Extracted the 24 `find`/`replace` pairs from
   `paper/session23h_living_document_patch_plan.md` §5 and counted each `find` string in its
   target file as it exists now. **19 PASS, 5 MISMATCH, 24 total.** The five mismatches were
   each inspected verbatim in the target file to determine whether the target wording exists.
8. **A06 mapping-table tally audit.** Re-read the per-row status labels of the 28 rows in
   §4 and counted them programmatically. Result: **21 READY + 5 BLOCKED + 2
   NEEDS_AUTHOR_DECISION**, against the plan's stated "25 READY; 1 BLOCKED; 2
   NEEDS_AUTHOR_DECISION".
9. **Hash-pin audit.** Recomputed SHA-256 for the six `ENTRY_HASHES` targets in both
   `scripts/session22_audit_verify.py` and `scripts/session23a_remediation_verify.py`; all six
   match the pinned values and the files on disk. Confirmed that all four
   `living_documents_as_found` blocks (Session 18, 19, 20, 21) carry the same two entries with
   the same two digests. Confirmed the assertion sites in `tests/test_session19_audit.py:157-162`,
   `tests/test_session20_gate.py:200-205`, `tests/test_session22_audit.py:48-52`,
   `tests/test_session23a_remediation_test.py:47-51`, `scripts/session19_audit_verify.py:332-336`,
   `scripts/session20_gate_verify.py:381-385`, and
   `scripts/session18_consolidation_verify.py:41` (`EXPECTED_HEAD = 21d444e53e61efef712be9ecb38cc0cb3335c008`).
10. **Other-gate evidence check.** Confirmed the absence of a root `LICENSE`; confirmed
    `reports/release_checklist.md:406` and `:413` still carry the stale `PASS` rows; counted 33
    tracked `.npz` files against the "20 `.npz` only" claim at
    `reports/final_independent_audit.md:225`; confirmed `environment.lock` is tracked and pins
    `open-clip-torch==3.3.0` at line 116; and confirmed `reports/prospective_v2/figures/` holds
    exactly five PNGs plus `index.json` (F1-F5 rendered, F6-F10 not).
11. **Deliverable authoring.** Created the three Session 23J documentation files. Nothing else in
    the repository was written.

---

## 4. Files read (read-only; no write)

`paper/session23h_author_decision_log.md`; `paper/session23h_release_gate_register.md`;
`paper/session23h_living_document_patch_plan.md`; `paper/session23i_consistency_checklist.md`;
`paper/session23i_candidate_manuscript.md` (sections 2.1, 2.2, 6.2, 7.5, 9.2, 11, Appendix A.4);
`paper/session23g_candidate_claim_matrix.json` (C014 and the C009/C031 context);
`paper/session23h_c1nn_reconciliation.md`; `paper/session23h_candidate_audit_report.md`
(F-23H-09, F-23H-10, F-23H-11, F-23H-12, the L1-L12 ledger, the gate-to-finding crosswalk);
`paper/session23e_action_register.md`; `paper/session23e_claim_audit.json` (C014);
`paper/session23d_claim_evidence_matrix.json` (C014); `paper/session23b_claim_evidence_matrix.json`
(C014); `reports/session23i_execution_report.md`; `reports/session23a_claim_corrections.json`
(R2, R5, the `conventions` block, `new_pd_entries_proposed`);
`reports/session23a_issue_remediation.md`; `reports/session23a_execution_report.md`;
`reports/session23h_hash_ledger.json`; `reports/session23i_hash_ledger.json`;
`reports/session18_consolidation_hash_ledger.json`; `reports/session19_hash_ledger.json`;
`reports/session20_hash_ledger.json`; `reports/session21_hash_ledger.json`;
`reports/session22_issue_register.json`; `reports/scientific_failure_analysis.md`;
`reports/adjudication_v2/rq_verdicts.json`; `reports/adjudication_v2/h2_analysis.json`;
`reports/adjudication_v2/hypothesis_verdicts.json`; `reports/adjudication_v2/verdicts.csv`;
`reports/prospective_v2/concept_quality.csv`; `reports/prospective_v2/figures/`;
`reports/release_checklist.md`; `reports/final_independent_audit.md`;
`reports/final_research_verdict.md`; `reports/final_research_report.md`;
`reports/hypothesis_adjudication.md`; `reports/rq_adjudication.md`;
`reports/final_proposal_compliance_matrix.md`; `reports/deviation_and_limitation_register.md`;
`reports/protocol_deviation_register.md`; `reports/prospective_experiment_report.md`;
`scripts/session18_consolidation_verify.py`; `scripts/session19_audit_verify.py`;
`scripts/session20_gate_verify.py`; `scripts/session22_audit_verify.py`;
`scripts/session23a_remediation_verify.py`; `tests/test_session19_audit.py`;
`tests/test_session20_gate.py`; `tests/test_session22_audit.py`;
`tests/test_session23a_remediation.py`; `tests/test_session23a_remediation_test.py`;
`environment.lock`; `configs/preregistration_v2.md`.

### Created (exactly three; all new)

| # | Path | Bytes | SHA-256 |
|---|---|---:|---|
| 1 | `paper/session23j_author_decision_packet.md` | 29688 | `d1d38eda6f7be986956cda4e453ad26a4586acd6a0b708544210e1361bf09036` |
| 2 | `paper/session23j_a06_apply_scope.md` | 45163 | `5e3abef7fdf6b6c96b9be615e547701003bd66ec3b18e967df3fb75a6cb099fe` |
| 3 | `reports/session23j_execution_report.md` | this file | `self_hash_omitted` (sentinel, not a digest) |

**Self-hash protocol.** A file cannot contain its own SHA-256. The digest and byte size of
deliverable 3 are computed after it is written and are reported at session close-out, in the
same manner as `reports/session23i_execution_report.md` §4 and the `self_hash_omitted` sentinel
in `reports/session23h_hash_ledger.json` and `reports/session23i_hash_ledger.json`. **No fourth
file (a separate hash ledger) was created**; the approved file scope is exactly three files, and
the brief's instruction is to request authorisation rather than exceed that scope. The
close-out values for deliverable 3 are therefore the only digests not embedded here, and they
are provided in the session report.

---

## 5. D7 — decision status

**Status: AWAITING AUTHOR APPROVAL. Nothing was applied.**

**Current wording, located.** `paper/session23g_candidate_claim_matrix.json` C014
`permitted_wording` (line 482) and `reports/session23a_claim_corrections.json` R2
`correction.restatement` (line 70) both carry the clause "Pruning removed the four
highest-accuracy concepts".

**Evidence.** `reports/prospective_v2/concept_quality.csv` shows the removed set
(`vascular_structures` 0.9125, `regression_structures` 0.8, `pigmentation` 0.7625, `streaks`
0.725) is **not** C1's four highest-accuracy concepts, because the second-most-accurate concept
`blue_whitish_veil` (0.85) was **retained** while the fifth-most-accurate `streaks` (0.725) was
**removed**; and it is not C1's four highest-`f1_macro` concepts either, because
`vascular_structures` has the *lowest* `f1_macro` in C1 (0.50815) and was removed.

**What the record does support.** The removed set's **mean** per-concept accuracy (0.8000)
exceeds the retained set's **mean** (0.6750). That is the comparison the composition identity
rests on, and it is arithmetically sufficient for the "mechanically guaranteed" conclusion.

**Preserved without exception.** The R2 paired estimand (exactly 0.0; se 0.0; CI [0.0, 0.0];
p = 1.0; per-case discrete predictions bit-identical on all 80 test cases) and the composition
identity `0.7464 - 0.6750 = (4/7) x (0.8000 - 0.6750) = 0.0714`. The full preservation list is
in `paper/session23j_author_decision_packet.md` §2.3.

**Recommended replacement.** Recorded verbatim in `paper/session23j_author_decision_packet.md`
§2.4 for both artifacts. It changes one clause in one field. It changes no number, no interval,
no p-value, no sample size, no identity, and no verdict.

**Scope.** The decision packet §2.5 inventories the clause's full footprint: 15 occurrences
across 12 files, of which 12 are affirmative assertions and 3 are defect-characterising
quotations that must not be edited. Twelve of the 12 affirmative occurrences sit in 11 files,
**six of them tracked at HEAD**. The packet presents the narrow scope (D7-a, the two named
artifacts) and the extended scope (D7-b, all 12) as a separate, explicit sub-decision, and
records that the record does not choose between them.

**Coupling to A06.** The `R2_RESTATEMENT` constant at
`paper/session23h_living_document_patch_plan.md:162` is the `replace` payload for patch
`P-R2-02` (row 9, `reports/final_research_verdict.md:97-99`). Row 9 must not be applied until
that constant agrees with the corrected wording, or the apply pass would write the defective
clause into a tracked living document.

**Not done.** `paper/session23g_candidate_claim_matrix.json` was not modified and remains
byte-identical to its recorded digest `805cc5a8…`. `reports/session23a_claim_corrections.json`
was not modified. No occurrence of the clause was modified anywhere.

---

## 6. D2 — decision status

**Status: AWAITING AUTHOR APPROVAL. Nothing was applied. The frozen bundle was not edited.**

**Evidence re-verified.** The false clause is at `reports/adjudication_v2/rq_verdicts.json:65`
(the label `"finding": "supported"` is at `:64`). The three redundancy values in
`reports/adjudication_v2/h2_analysis.json` -> `B3_coverage_redundancy.rows` are C2_unpruned
0.0334, C3 **0.1338**, C1 **0.1095** — so the clause's comparison "Both are below the full
seven-concept bank's 0.1095" is false, while the coverage half (2/7 -> 3/7) is arithmetically
correct. RQ2 = `not_identifiable` rests on the three-factor confound and the empty C2 bank, not
on this clause (`reports/session23a_claim_corrections.json:40`). The term "materially" appears
in `configs/`, `reports/`, `src/` and `scripts/` only as an ordinary adverb and **never with a
number**; the nearest preregistered redundancy quantities are R3 = 0.90 and the observed
maximum 0.255, neither an H2 decision threshold.

**The choice presented.** Four options are set out in
`paper/session23j_author_decision_packet.md` §3.4: (A) edit the frozen bundle in place —
violates the governing provenance rule, destroys the bundle's authority as the record of what
was executed, invalidates the six recorded digests, and is **not recommended and not proposed**;
(B) defect record + optional separately-authorised new-namespace re-render + the split label in
the six living documents + rewording A06's second limb; (C) defect record only, label left
alone; (D) wholesale downgrade of the coverage disjunct, which overstates the loss.

**Recommended default.** Option B, with the split label

> coverage gain supported on distinct banks; the "without materially increasing redundancy"
> half is not established (no preregistered threshold for "materially"; the observed rise is
> 0.0334 -> 0.1338, above the full bank's 0.1095)

and with the RQ2 verdict string left at `not_identifiable`. This is the Session 23H
recommendation, recorded as a **recommendation that has not been approved**.

**Why it is not a decision.** `paper/session23h_author_decision_log.md:6-9` states that every
entry in that log is a recommendation and that nothing in it has been approved by the author,
applied to any artifact, or acted on. Session 23I re-recorded D1 and D5 as still open and
adopted D5's recommended default only under the separate A10 authorisation. **No authorisation
covering D2 appears in any session read during Session 23J**, so D2 is presented explicitly as
awaiting author approval and is not inferred from a prior recommendation.

**The frozen-adjudication constraint.** Under every option, `reports/adjudication_v2/*` and the
superseded `reports/adjudication/` mirror remain byte-identical. A corrected clause may be
*rendered* into a new namespace; it may not be *written over* the frozen bytes. The six frozen
digests were recomputed in this session and match the recorded values.

---

## 7. A06 scope and outstanding dependencies

The full decision-ready inventory is in `paper/session23j_a06_apply_scope.md`. Summary:

| Item | Count | Class | Dependency | Status |
|---|---:|---|---|---|
| Mapping-table rows | 28 | — | — | 21 READY + 5 BLOCKED + 2 NEEDS_AUTHOR_DECISION |
| Machine-applicable `find`/`replace` pairs | 24 | [DOC] | 5 require `find` re-derivation | **19 PASS / 5 MISMATCH** at the pre-apply gate |
| Rows blocked only by the hash pin | 5 (rows 6, 8, 9, 11, 20) | [DOC] + [PIN] | Session 18-22 pin re-issue | BLOCKED |
| Rows additionally dependent on D7 | 2 (rows 9, 10) | [DOC] | D7 wording | BLOCKED on D7 |
| Rows dependent on D2-b (the split label) | 6 (rows 1, 2, 3, 4, 7 and the label assertion on 5) | [DOC] | D2-b | BLOCKED on D2-b |
| Row dependent on D2-a (frozen clause) | 1 (row 27) | [FROZEN] + [ANALYSIS] | D2-a | NEEDS_AUTHOR_DECISION |
| Rows dependent on the `find` re-derivation | 5 (rows 9, 13, 17, 21, 22) | [DOC] | predecessor-edit authorisation | Ready once re-derived |
| Session 18-22 hash-pin re-issue | 4 ledgers + 2 `ENTRY_HASHES` maps + 1 Session-18 self-hash | [PIN] | same pass as the edits | BLOCKED until the edits land |
| F-23H-09 run-1 disclosure adjacent to the verdict tables | 1 | [DOC] | D1 | Open |
| D7 / C014 wording reconciliation | 2 (D7-a) or 12 (D7-b) locations | [DOC] (+ [AUTH] under D7-b) | D7 | Open |
| A06's own second-limb rewording | 1 | [DOC] + [AUTH] | D2-a | Open |

**Mutability classes in use:** [DOC] documentation correctable in place; [FROZEN] frozen
scientific artifact, immutable; [PIN] hash pin to be recomputed after the authorised change;
[TEST] needs a separately authorised test session; [ANALYSIS] needs a separately authorised new
analysis artifact; [DEC] needs an author decision; [AUTH] needs a separate session
authorisation.

**Outstanding dependencies:** D2-a, D2-b, D7 (plus the D1 that F-23H-09 depends on), an
authorisation for a separate apply session, an authorisation to edit predecessors (required for
the five `find` re-derivations, the A06 second-limb rewording, and D7-b), and a separate test
session for the four affected test modules.

---

## 8. Other release blockers, reassessed

### A03 — licensing clarification

**Status: `BLOCKED_PENDING_WRITTEN_RESPONSE`. Author-only. Unchanged.**

- `paper/session23f_author_permission_request.md:3` "Status: **DRAFT — NOT SENT**"; `:42`
  "**Sent:** no"; `:43` "**Response received:** no"; `:44` "**Permission claimed:** no".
- `paper/session23f_artifact_quarantine_plan.md:56` records a *retain local-only* decision
  ("Do not purge. Do not push"), and `:65` lists all four removal options as requiring separate
  explicit authorisation that has not been given. **There is no approved exclusion plan.**
- The 14 tracked DermLIP/Derm1M files sit under an unresolved CC BY-NC-ND question. The
  598,516,980-byte weight blob is untracked, gitignored at `.gitignore:34`, absent from
  `origin`, and reachable in local history only from `backup/pre-weight-purge` (`18b6fc1`).
- **No written permission exists and no exclusion plan is approved. The licensing state remains
  `UNRESOLVED`. No legal conclusion is offered, and none may be recorded in a research session.**
  Session 23J sent nothing, contacted no one, and made no licensing claim.
- A03 gates artifact release only. It does not gate the manuscript.

### A07 — suite failures and the nondeterminism record

**Status: `OPEN`. Unchanged. No test result is claimed.**

- The A07 action's own premise is false: `environment.lock` exists, is tracked, and pins
  `open-clip-torch==3.3.0` at line 116 (verified in this session).
- The 788-pass / 2-fail result is recorded in `reports/session23a_execution_report.md:30` and
  `reports/session23a_claim_corrections.json` R5 `full_run_result`. **There is no raw pytest log
  for it.** The only raw capture is `experiments/prospective_v2/logs/tests.log` (568 passed,
  last committed in `21d444e`). No test run is recorded at `54f2a25`.
- The attribution wording needs the documented correction: the record states the failures were
  **created by** `54f2a25`, not "pre-existing from" it. The mechanism is verifiable —
  `scripts/session18_consolidation_verify.py:41` pins `EXPECTED_HEAD = 21d444e…` (the parent of
  `54f2a25`), and `tests/test_session20_gate.py:167` requires the Session-20 additions to appear
  in `git status` as untracked, which they no longer do. Both would now report `HEAD=3eefeed…`.
- **The current suite state is not revalidated in Session 23J. No test was run. No test PASS is
  claimed.** Closing A07 requires a **separately authorised test session**.

### A11 — the A07 premise and the 788/2 attribution

**Status: `OPEN`. Unchanged.**

- `paper/session23e_action_register.md:27` says to "add an environment lock including
  `open_clip==3.3.0`"; `paper/session23e_publication_readiness_report.md:97` says "no
  environment lock". Both are false against the tracked `environment.lock`.
- The attribution wording is mis-stated wherever it is carried, and the absence of a raw pytest
  log for the 788/2 result is not disclosed. A11 is a **documented-correction** task plus a
  dependency on A07's re-scoping; it needs no experiment of its own, but it cannot be closed
  before the re-scoping wording is agreed.

### A08 — root licence, packaging, F6-F10

**Status: `OPEN`. Unchanged.**

- **No root `LICENSE` exists at HEAD and no licence file of any name is tracked.** Verified in
  this session.
- `reports/release_checklist.md:405-414` still carries the stale sign-off rows, including `:406`
  "| 568 tests pass | **PASS** |" and `:413` "| No credentials, restricted data, or model weights
  | **PASS** |". The second row asserts a clean bill of health for restricted data and model
  weights that the unresolved A03 question contradicts.
- F1-F5 are rendered in `reports/prospective_v2/figures/` — exactly five PNGs
  (`classification_auroc.png`, `concept_quality.png`, `faithfulness_endpoints.png`,
  `grouped_sensitivity.png`, `unfiltered_concept_accuracy.png`) plus `index.json`. **F6-F10 are
  not rendered.** Rendering them is figure generation and needs separate authorisation.
- A08 requires: a root LICENSE or an explicit "no license granted" notice; the checklist
  updated with the corrected counts and the correct FAIL/UNRESOLVED status for the
  model-derived row; and F6-F10 rendered with the captions specified in
  `paper/session23g_candidate_figure_table_plan.md` (F8 must carry the corrected R1 clause; F9
  must carry the R3 identity).

### A12 — untracked remediation set and reconciliation with `origin/main`

**Status: `OPEN`. Unchanged.**

- All Session 23C-23I remediation documents are **untracked**. The untracked set grew from 42
  files at Session 23I exit to **50** at Session 23J exit: 42 preserved, 5 Session 23I
  deliverables, and 3 Session 23J deliverables. Only the four Session 23B files under `paper/`
  are tracked.
- The stale state is still live on `origin/main`: `reports/release_checklist.md:406` and `:413`
  as PASS, `reports/final_independent_audit.md:225` ("20 `.npz` only", against **33** tracked
  `.npz` files at HEAD — verified in this session), and the pre-remediation C033 wording at
  `paper/session23b_claim_evidence_matrix.json:698`.
- `origin/main` is at the same commit as HEAD (`3eefeed…`); `git rev-list --left-right --count
  origin/main...HEAD` returned `0  0`. **There is no divergence to reconcile at the ref level.**
  The reconciliation that A12 requires is of *content*: the three stale tracked locations above,
  plus committing the untracked set, plus rewording A06's frozen-bundle limb so the register
  stops instructing a prohibited in-place edit.
- Committing requires a separate authorisation (D6). **No commit, tag, push, reset, rebase, or
  clean was performed in this session, and the repository remains private.**

---

## 9. Evidence discrepancies discovered

Three discrepancies were found. **None of them contradicts the reported repository state; all
three are additions to the record.** None was fixed in place, because each fix would require
editing a predecessor that Session 23J is not authorised to edit.

### F-23J-01 (LOW, documentation) — the A06 mapping-table tally is misstated

`paper/session23h_living_document_patch_plan.md:123` states "**Tally:** 25 rows `READY`; 1 row
`BLOCKED`; 2 rows `NEEDS_AUTHOR_DECISION`". The table's own per-row status labels yield
**21 `READY` + 5 `BLOCKED` + 2 `NEEDS_AUTHOR_DECISION` = 28**. The five hash-pinned `BLOCKED`
rows are 6, 8, 9, 11 and 20, all targeting `reports/final_research_verdict.md`. The total
matches; the READY/BLOCKED split does not.

**Consequence.** The work content is unchanged (26 mechanically applicable rows either way),
but "the 25 `READY` corrections" overstates the immediately-applicable set by four and
understates the hash-gated set by four. It propagated into
`paper/session23h_release_gate_register.md:27`, `:104` and `:119`,
`reports/session23i_execution_report.md` §12 and §13, and
`paper/session23i_consistency_checklist.md:59`. Recorded in
`paper/session23j_a06_apply_scope.md` §5.

### F-23J-02 (MEDIUM, documentation) — five of the 24 patch `find` strings do not match their targets

The 23H patch plan §5 states that "every `find` string above must occur exactly the stated
number of times in the file *at the time of the apply*. If any count differs, the patch must be
re-derived, not forced." Executing that gate read-only against the current on-disk contents
gives **19 PASS / 5 MISMATCH**:

| Patch | Target | Plan's `find` | The file actually contains |
|---|---|---|---|
| P-R2-02 | `reports/final_research_verdict.md:97-99` | one line | wraps across three lines (`:97` "…These are" / `:98` "   measured, direct, … 4 of 7" / `:99` "   criteria.") |
| P-R4-01 | `reports/deviation_and_limitation_register.md:481` | `**RESOLVED** (…` | `` `RESOLVED` (… `` (backticks) |
| P-R5-02 | `reports/release_checklist.md:269` | `# expect: **568 passed**` | `# expect: 568 passed   (568 + any tests added in step 9)` |
| P-R6-01 | `reports/prospective_experiment_report.md:106` | `**…both.**` | no bold markers; the clause is mid-paragraph |
| P-R6-02 | `reports/protocol_deviation_register.md:606-607` | one line | wraps across two lines; begins mid-line with `absent**. ` |

**Consequence.** These are serialisation defects in the plan's `find` strings, **not** defects
in the underlying corrections and not defects in the target documents — the target wording
exists in all five cases, confirmed by inspection. The re-derivation is a mandatory pre-apply
work item for rows 9, 13, 17, 21 and 22, and it requires authorisation to edit a Session 23H
predecessor (or must be carried in the apply session's own record). The plan's claim that its
counts "were measured against the entry state of Session 23H" holds for 19 of 24 rows only.
Recorded in `paper/session23j_a06_apply_scope.md` §11.

### F-23J-03 (MEDIUM, documentation) — the D7 defect's footprint is wider than the decision names

The clause under D7 review occurs at **15 places across 12 files**, not the 2 named in D7. Three
of the 15 are defect-characterising quotations in the Session 23I finding text and must not be
changed. The remaining **12 affirmative occurrences span 11 files, six of them tracked at
HEAD**, including `reports/scientific_failure_analysis.md` — which is one of the two
`source_artifacts` C014 itself names, and which carries the Session 23A C-1 withdrawal that the
record says "stands". The `R2_RESTATEMENT` constant in the 23H patch plan is the `replace`
payload for row 9, so the apply pass would write the defective clause into a tracked living
document unless the constant is corrected first.

**Consequence.** D7 is escalated as a scope sub-decision (D7-a narrow / D7-b extended) in
`paper/session23j_author_decision_packet.md` §2.6, with the consequences and the authorisation
implications of each stated. The record does not choose between them.

---

## 10. Validation performed

| Check | Result |
|---|---|
| Repository path, branch and HEAD confirmed | **PASS** — `main` @ `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, matching the expected HEAD |
| `origin/main` reconciled against HEAD | **PASS** — identical commit; `git rev-list --left-right --count origin/main...HEAD` = `0  0` |
| Tracked files modified at entry | **PASS** — 0 tracked modifications, 0 staged changes |
| Untracked entry count | **PASS** — 47 at entry (42 under `paper/`, 5 under `reports/`), matching the Session 23I exit count |
| Stash, reflog and alternate-branch state | **PASS** — stash list empty; `backup/pre-weight-purge` @ `18b6fc1` and `master` @ `1b260fd` untouched |
| All three target paths absent before creation | **PASS** — confirmed individually and by a repository-wide `*session23j*` search returning nothing |
| Frozen verdict bundle unaltered | **PASS** — 6/6 digests in `reports/adjudication_v2/` recomputed and unchanged (`ca857d1f…`, `bc4a9675…`, `ca11da81…`, `469e0f34…`, `7e458684…`, `a3aabe77…`) |
| The three frozen artifacts in the 23H ledger | **PASS** — `reports/adjudication_v2/h2_analysis.json`, `reports/adjudication_v2/rq_verdicts.json`, `reports/citation_verification.json` all unchanged |
| Six `ENTRY_HASHES` pins in both verifier scripts | **PASS** — all six match the pinned values and the files on disk |
| Four `living_documents_as_found` blocks (Session 18-22) | **PASS** — all carry the same two entries with the same two digests, matching the files on disk |
| Nine A06 living documents unchanged | **PASS** — all nine digests match the pre-apply baseline in `reports/session23h_hash_ledger.json` |
| D7 evidence re-derived from the committed CSV | **PASS** — C1 macro 0.746429; C3 macro 0.675000; removed-set mean 0.800000; retained-set mean 0.675000; 0.746429 - 0.675000 = 0.071429; (4/7)(0.800000 - 0.675000) = 0.071429 |
| D7 clause footprint enumerated | **PASS** — 15 occurrences across 12 files; 12 affirmative, 3 defect-characterising |
| D2 redundancy values re-verified | **PASS** — C2_unpruned 0.0334, C3 0.1338, C1 0.1095; the clause's comparison is false |
| D2 "no preregistered materiality threshold" claim re-verified | **PASS** — "materially" appears in `configs/`, `reports/`, `src/`, `scripts/` only as an ordinary adverb, never with a number; R3 = 0.90 and max 0.255 are not H2 decision thresholds |
| RQ2 and H2 verdicts unchanged | **PASS** — both `not_identifiable`, as recorded |
| A06 pre-apply gate executed read-only | **PASS** — 19/24 `find` strings match as written; 5 mismatches characterised and recorded (F-23J-02) |
| A06 mapping-table tally re-counted | **PASS** — 21 READY + 5 BLOCKED + 2 NEEDS_AUTHOR_DECISION = 28 (F-23J-01) |
| Root `LICENSE` absent; no tracked licence file | **PASS** — confirmed |
| `environment.lock` tracked and pins `open-clip-torch==3.3.0` | **PASS** — line 116 |
| Tracked `.npz` count | **PASS** — 33, against the "20 `.npz` only" claim at `reports/final_independent_audit.md:225` |
| F1-F5 rendered; F6-F10 not | **PASS** — exactly 5 PNGs plus `index.json` in `reports/prospective_v2/figures/` |
| Stale release-checklist rows still present | **PASS** — `:406` and `:413` still carry `PASS` |
| No test, experiment, training, inference, adjudication, benchmark, figure, or held-out-label access | **PASS** — none occurred |
| Restricted weight blob not accessed | **PASS** — never opened, read, copied, or hashed |
| No Git history mutation | **PASS** — HEAD and branch unchanged; no Git write command run |
| The only new files are the three Session 23J deliverables | **PASS** — exit untracked set = 42 preserved + 5 Session 23I + 3 Session 23J = 50 |
| Licensing state is `UNRESOLVED` | **PASS** |
| Submission and artifact-release status are `NOT CLEARED` | **PASS** |
| No licensing claim, no permission request, no external contact | **PASS** — none made |

## 11. Validation NOT performed, and why

| Not performed | Reason |
|---|---|
| **Test suite execution** | No test execution is authorized in this session. **The current test state is not revalidated.** No test result is claimed. |
| Re-running the four affected test modules | Requires the pin re-issue to have landed first, and a separately authorised test session. |
| The R4 status-table re-render | Executes project code; requires a separately authorised test/experiment session. |
| Adjudication re-run / verdict regeneration | Out of scope; would create a new analysis artifact. The frozen adjudication is the historical run-1 bundle and is labelled as such. |
| Any experiment, training, inference, benchmark, figure generation | Not authorized. |
| Held-out label access | Not authorized and not performed. |
| Re-derivation of the R2 paired estimand by executing the Session 23A heavy verifier | Re-runs a refit from frozen caches — an experiment. Its recorded result (`r2_shared_concept_identity`, `passed`) was relied on, and the underlying head identity was independently corroborated in Session 23I by a read-only byte comparison of the two committed checkpoint archives. |
| Hashing or reading the restricted DermLIP weight blob | Prohibited. Only filesystem metadata was used. |
| Live external licence or literature retrieval | No external retrieval was performed; no reference was added and no licence view is offered. |
| Applying any R1-R7 correction to any living document | Expressly deferred to an authorised A06 apply session. **No living document was edited.** |
| Editing `paper/session23g_candidate_claim_matrix.json` C014 or `reports/session23a_claim_corrections.json` R2 | D7 is unapproved. Both are byte-identical to their recorded state. |
| Editing the frozen `reports/adjudication_v2/*` bundle | Prohibited by the governing provenance rule and by D2's non-negotiable constraint. |
| Editing any Session 23A-23I predecessor, including the 23H patch plan and the 23E action register | Expressly prohibited. The three discrepancies are recorded, not fixed. |
| Re-issuing any hash pin, ledger, or verifier constant | Requires an authorised apply session. None was made. |
| Commit, tag, push, reset, rebase, clean, visibility change, external communication | Prohibited. None was performed. |

---

## 12. Exit state

| Property | Entry | Exit |
|---|---|---|
| HEAD | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (unchanged) |
| Branch | `main` | `main` (unchanged) |
| `origin/main` | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` | identical (unchanged) |
| Tracked files modified | 0 | **0** |
| Staged changes | 0 | **0** |
| Untracked files | 47 | **50** (42 preserved + 5 Session 23I + 3 Session 23J) |
| Git history mutations | — | **0** |
| Visibility | private | private (unchanged) |
| Predecessor files altered | — | **0** |
| Frozen adjudication altered | — | **0** (6/6 digests unchanged) |
| Living documents altered | — | **0** (9/9 digests unchanged) |
| Hash pins re-issued | — | **0** |
| Tests / experiments run | — | **0** |
| Restricted blob accessed | — | **No** |
| External communications | — | **0** |

---

## 13. Remaining blockers

| Gate | Blocker | Owner |
|---|---|---|
| A03 | No written DermLIP clarification; no approved exclusion plan | Author (D3) |
| A06 | 21 READY + 5 hash-pinned corrections unapplied; the 5 `find` strings to be re-derived; the hash pins not re-issued; D2 and D7 undecided | Author (D2, D7) + an authorised apply session |
| A07 | Suite not re-run; the current state is not revalidated; no dedicated known-nondeterminism statement | Author (D4, then authorise a test session) |
| A08 | No root LICENSE; stale sign-off rows; F6-F10 not rendered | Author |
| A11 | A07's premise is false; the 788/2 attribution is mis-stated | Author (D4) |
| A12 | Remediation documents untracked; stale PASS rows live on `origin/main` | Author (D6) |
| F-23H-09 | The frozen run-1 adjudication's own 10/30 is still disclosed only in the manuscript front matter, not adjacent to the verdict tables that cite it | Author (D1) + an authorised apply session |
| F-23I-01 | The Session 23A R2 restatement and C014 `permitted_wording` contain a clause the frozen artifact contradicts; the clause's footprint is 12 affirmative locations in 11 files | Author (D7) |
| F-23J-01 | The A06 mapping-table tally is misstated (25/1 vs 21/5) and propagated into four later documents | Author |
| F-23J-02 | 5 of 24 patch `find` strings do not match their targets and must be re-derived before the apply | Author + an authorised apply session |
| F-23J-03 | The D7 defect's footprint is wider than the decision names; a scope sub-decision is required | Author (D7) |

---

## 14. Recommended next session

**An authorised A06 apply session, after D2 and D7 are decided.** The scope is fully inventoried
in `paper/session23j_a06_apply_scope.md`; the corrections, the pin re-issue, the F-23H-09
disclosure, the D7/C014 reconciliation and the D2-dependent frozen-bundle limb are all
specified with their evidence, dependencies and validation. The apply session must also carry
the five `find` re-derivations and must not leave the tree with stale pins.

Sequence that follows: A07 in a separately authorised test session, after A11 re-scopes it; A03
in parallel but author-only; A08 and A12 as packaging and commit work. D6's commit should
follow the A06 corrections so the committed set contains the corrected material rather than the
uncorrected versions.

**Submission: NOT CLEARED. Artifact release: NOT CLEARED.**
