# Session 23H — Execution Report

**Session:** 23H (independent author review, evidence reconciliation, and living-document remediation
planning)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only audit and planning session.
**Decision:** `AUDIT_COMPLETE_WITH_BLOCKERS`.

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |

---

## 1. Scope and authorization

Session 23H was authorised to establish the verified current state, audit the Session 23G candidate
package against the frozen evidence, identify and map the nine A06 living documents, prepare an
implementation-ready remediation plan, and reconcile the C1_nn, citation, licensing, and
reproducibility records. It was **not** authorised to submit the paper, publish the repository,
redistribute model-derived artifacts, contact external parties, or run new scientific experiments.

**Constraints observed, and how each was honoured:**

| Constraint | How it was honoured |
|---|---|
| No commit, tag, push, reset, rebase, clean, or Git history mutation | No Git write command was run. `git status`, `git diff`, `git log`, `git ls-files`, `git show`, `git ls-tree`, `git cat-file -s`, `git ls-remote` (read-only) only. HEAD, branch, and ref state are unchanged. |
| No file deletion; no prior deliverate overwritten | Nothing was deleted or overwritten. The eight new files were created only after each target path was confirmed absent. |
| No modification of the proposal, preregistration, frozen adjudication outputs, historical experiment records, or Sessions 23B–23G | All were read-only. Verified by hash (§7). |
| No experiment, training, inference, adjudication, benchmark, test, or held-out-label access | **No test was run and no experiment, adjudication, training, inference, or benchmark was executed.** The adjudication was read, never re-run. |
| No access to, loading, copying, uploading, or redistribution of the restricted DermLIP weight blob | The blob was **never opened, read, copied, or hashed.** Only `ls -la` filesystem metadata and `git cat-file -s` / `git ls-tree -rl` object metadata were used. |
| No change to repository visibility; no artifact published | No visibility change. No artifact published. No push. |
| No email, permission request, or external communication | **None sent.** The drafted six-question request in `paper/session23f_author_permission_request.md` was read, not sent. |
| No legal conclusion about licensing | Licensing remains `UNRESOLVED`. No legal view is offered anywhere in the package. |
| No claim of passing tests unless an authorised run occurred | **No test run occurred.** The package states in every deliverable that the current suite state is **not revalidated in Session 23H**. |
| All existing untracked files and their contents preserved | All 34 entry-state untracked files verified byte-identical (§7). |
| No silent resolution of disagreement between historical evidence and candidate documents | Every disagreement is recorded as a numbered finding or author decision. Nothing was silently reconciled. |
| All changes are new, clearly named Session 23H documentation-only files | Exactly eight new files were created. Nothing else in the repository was written. |

## 2. Entry state

- HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, branch `main` — **matches the expected HEAD**.
- `git status --porcelain` showed untracked entries only: **0 tracked modifications, 0 staged
  changes, 34 untracked files** (26 under `paper/`, 8 under `reports/`).
- All eight Session 23H target paths were confirmed **free** before creation; a repository-wide
  search for `*session23h*` returned nothing.
- The 23G hash ledger verified: **7/7** non-ledger deliverables and **9/9** source records matched
  on recomputed SHA-256.
- The 23F hash ledger verified: **7/7** non-ledger deliverables and **24/24** preserved artifacts
  matched on recomputed SHA-256.
- `environment.lock` confirmed present, tracked, and pinning `open-clip-torch==3.3.0` at line 116.
- No root `LICENSE` and no tracked licence file of any name.
- The restricted weight blob confirmed: 598,516,980 bytes, untracked, gitignored at
  `.gitignore:34`, absent from `origin` (live `git ls-remote` returned only `HEAD` and
  `refs/heads/main` at `3eefeed`), and reachable in local history only from the local branch
  `backup/pre-weight-purge` (`18b6fc1`).

## 3. Actions performed

1. **Repository inspection.** Confirmed path, branch, HEAD, tracked/staged/untracked state, tags,
   remotes, and the local-vs-origin ref set. No write operation.
2. **Session 23G deliverable review.** Read all seven non-ledger 23G deliverables and the 23G
   hash ledger; recomputed all seven deliverable hashes and all nine recorded source hashes.
3. **Session 23F and 23E document review.** Read the 23F P0 remediation report, license
   discrepancy register, C1_nn reconciliation, citation remediation, author permission request,
   artifact quarantine plan, and the 23E action register, publication-readiness report, and
   license release gate.
4. **A06 living-document identification.** Located the nine documents from the Session 23A
   deferral table and the 23D unresolved-items companion, and independently confirmed the union
   arithmetic (R1 carriers 6; R2 2; R3 2; R4 2; R5 2; R6 3; R7a 1 → union of exactly nine, with
   R1 rendering in six at seven locations). Every R1–R7 locator was confirmed by reading the
   target line.
5. **C1_nn reconciliation.** Re-derived the five-execution inventory from the committed payloads
   (including via `git show` at `174e0b0`, `12d68c8`, `bca0ca3`, `21d444e`), separated the primary
   symmetry endpoint from the secondary displacement-matched Holm family member, and identified
   the estimand conflation in the 23G sidecar table. Read the adjudication input wiring at
   `src/concept_cbm/adjudication.py:545-560` and `scripts/build_adjudication.py:64-65, 1135-1150`.
6. **Citation audit.** Extracted the 14 references and all 15 in-text marker spans from the
   candidate manuscript; verified the 14/12/2/0 count arithmetic and the 0 `[CITATION NEEDED]`
   markers; confirmed the three specific corrections (23F reference 12; 23D Thapa
   characterisation; 23D Kawahara "Multimodal") were applied verbatim; checked each
   citation-to-claim characterisation against the local evidence only.
7. **Claim audit.** Enumerated all 50 claim IDs and 12 unresolved-item IDs in the candidate
   matrix, compared every row field-by-field against the 23D source matrix, and built a 62-row
   disposition table. No verification status was upgraded.
8. **Manuscript scientific audit.** Checked the agent-editing objective, oracle framing,
   patient-level independence, clinical-validity and generalisation claims, the corrected split and
   seven-point baseline, all ten hypothesis/RQ dispositions, the headline statistics against the
   committed artifacts, the limitations section, internal cross-references, and the 23G preface
   and Appendix A.4.
9. **Licensing and artifact inventory.** Independently re-derived the 14 tracked DermLIP/Derm1M
   files by directory-scoped enumeration of the tracked tree and recomputed all 14 SHA-256
   values, matching `paper/session23f_license_discrepancy_register.md` §3 exactly. Audited the
   three licence records, searched for any written permission or approved exclusion plan, and
   inventoried every redistribution statement in the repository. **The weight blob was not
   opened or hashed.**
10. **Test and reproducibility audit.** Located the historical test records, identified the two
    failing tests and their mechanisms, established that no raw pytest log supports the
    788/2 result, verified the environment lock, and inventoried the reproducibility and
    nondeterminism documentation. **No test was run.**
11. **Deliverable authoring.** Created the eight Session 23H documentation files, none of which
    modifies any existing artifact.

## 4. Findings

15 findings, recorded in full in `paper/session23h_candidate_audit_report.md` §3 and in the
`findings` array of `paper/session23h_citation_and_claim_audit.json`.

| Severity | Count | IDs |
|---|---:|---|
| HIGH | 2 | F-23H-01 (C1_nn sidecar estimand conflation), F-23H-02 (R2 declared applied but absent from the body) |
| MEDIUM | 12 | F-23H-03 … F-23H-13, F-23H-15 |
| LOW | 1 | F-23H-14 |

**Verified as correct and requiring no change:** the central negative result and its framing; the
oracle framing; the patient-level-independence framing; the clinical-validity disclaimers; the
corrected split and split counts; the seven-point baseline value; all ten hypothesis/RQ
dispositions; the H3 core values; the pruning estimate and CI; the S-f aligned value and the
withdrawal of the stability prose; the 9/30 canonical and 10/30 historical counts; the five
execution timestamps and three config hashes; the 14-file license inventory and all 14 of its
hashes; the weight blob's untracked/local-only status; the 0 marker count; the three specific
citation corrections; the 50/12 ID preservation; and the absence of any status upgrade.

## 5. Deliverables created

| # | Path | Status |
|---|---|---|
| 1 | `paper/session23h_candidate_audit_report.md` | Created |
| 2 | `paper/session23h_living_document_patch_plan.md` | Created |
| 3 | `paper/session23h_c1nn_reconciliation.md` | Created |
| 4 | `paper/session23h_citation_and_claim_audit.json` | Created; JSON valid |
| 5 | `paper/session23h_release_gate_register.md` | Created |
| 6 | `paper/session23h_author_decision_log.md` | Created |
| 7 | `reports/session23h_execution_report.md` | This file |
| 8 | `reports/session23h_hash_ledger.json` | Created after this report; self-hash sentinel |

Byte counts and SHA-256 values for all eight are recorded in
`reports/session23h_hash_ledger.json`, which is the authoritative size record; this table omits
sizes so that the two documents cannot disagree. The ledger records the seven non-ledger deliverables; its
own final hash is reported at session close-out after writing and is **not** embedded in itself.

## 6. Validation performed

| Check | Result |
|---|---|
| `paper/session23h_citation_and_claim_audit.json` parses as JSON | **PASS** |
| `reports/session23h_hash_ledger.json` parses as JSON | **PASS** |
| Exactly 8 new Session 23H files exist | **PASS** |
| All 8 target paths were absent before creation | **PASS** (confirmed individually before writing; a repository-wide `*session23h*` search returned nothing at entry) |
| All 50 claim IDs present in the audit JSON | **PASS** (C001–C050, 50 rows) |
| All 12 unresolved-item IDs present | **PASS** (U001–U012, 12 rows) |
| No verification status upgraded | **PASS** (`status_upgraded_in_23h: false` on all 62 rows; `summary.statuses_upgraded: 0`) |
| Every C1_nn reference distinguishes 9/30 canonical from 10/30 historical | **PASS** |
| No document states that the adjudication was re-run | **PASS** (the package states the opposite) |
| Licensing state is `UNRESOLVED` | **PASS** (all seven non-ledger deliverables record it) |
| RQ2 disposition is `not_identifiable` and unchanged | **PASS** |
| No `[CITATION NEEDED]` marker or reference-count discrepancy reintroduced in the audit | **PASS** (candidate manuscript confirmed at 0 markers and 14/12/2/0; the audit records the two attribution defects rather than hiding them) |
| All source and predecessor files unchanged | **PASS** (§7) |
| No tracked or staged modification | **PASS** (0 and 0) |
| No Git history mutation | **PASS** (HEAD and branch unchanged; no write command run) |
| No non-Session-23H file created or altered | **PASS** (§7) |
| Restricted weight blob not accessed | **PASS** (never opened, read, copied, or hashed) |

## 7. Preserved-file status

**All 34 entry-state untracked files are byte-identical to their entry state.** Each was re-hashed
in Session 23H and matched against the Session 23F and Session 23G ledger records:

| Set | Checked | Matched | Mismatched |
|---|---:|---:|---:|
| Session 23F ledger — non-ledger deliverables | 7 | 7 | 0 |
| Session 23F ledger — preserved artifacts | 24 | 24 | 0 |
| Session 23G ledger — non-ledger deliverables and sources | 15 | 15 | 0 |
| Session 23G ledger — own file | 1 | n/a | 0 (self-hash sentinel `self_hash_omitted`, as designed) |

All 34 files additionally carry mtimes between `2026-10-19 10:49:05` and `2026-10-19 19:36:26`,
all strictly earlier than the earliest Session 23H write (`2026-10-19 23:38:14`), confirming
that none was touched during this session.

**Tracked files.** `git diff --name-only` returns 0 files and `git diff --cached --name-only`
returns 0 files. No tracked file was modified, and no tracked file was added or removed.

**The nine A06 living documents were read only.** Their current SHA-256 values are recorded in
`reports/session23h_hash_ledger.json` → `preserved_artifacts` and are unchanged from entry.

**The frozen adjudication bundle was read only.**
`reports/adjudication_v2/h2_analysis.json` and `reports/adjudication_v2/rq_verdicts.json` retain
their recorded digests.

## 8. Validation NOT performed, and why

| Not performed | Reason |
|---|---|
| **Test suite execution** | No test execution is authorized in this session. **The current test state is not revalidated.** No test result is claimed. |
| Adjudication re-run / verdict regeneration | Out of scope and would create a new analysis artifact. The frozen adjudication is the historical run-1 bundle and is labelled as such. |
| Any experiment, training, inference, benchmark, figure generation | Not authorized. |
| Held-out label access | Not authorized and not performed. |
| Hashing or reading the restricted DermLIP weight blob | Prohibited. Only filesystem and git object **metadata** were used (`ls -la`, `git cat-file -s`, `git ls-tree -rl`). |
| Re-verifying the weight blob's content SHA-256 (`727b2253…`) against disk | Requires hashing the restricted blob. The recorded value is carried forward unverified. |
| Live Hugging Face licence retrieval | No external retrieval was performed; the manuscript's licence wording was checked against the recorded external-evidence block in `reports/session23d_hash_ledger.json`. |
| External literature verification of the 14 references | No external query was performed and no new reference was added. Dispositions were checked only against the local record. |
| Independent probing of GitHub repository visibility | Not possible in this environment. The record is owner-asserted; an anonymous 404 is consistent with a private repository but is not conclusive. |
| Re-verification of the `790 collected` suite count | The tree now contains 26 test modules against 24 at the Session 23A entry state. |
| Re-verification of the `1,010 released cases` encoding-fidelity figure at 1,011 rows | Requires re-running the encoding regression. Carried at its recorded status. |
| Reproduction of the δmin `2/10` rerun figure and the C1_nn seed-level rerun p of 0.01953125 | Not reproducible from the committed artifacts. Both are reported as unresolved, not corrected. |
| Adjudication of the 127-fit versus 127-subset enumeration semantics | Not decidable from the artifacts; flagged for the author. |
| Occurrence-by-occurrence re-verification of Session 23G's 18 asserted manuscript replacements | The resulting outcomes were confirmed instead; the per-replacement counts were not re-derived. |
| Applying any R1–R7 correction to any living document | Expressly deferred. **No living document was edited.** |
| Re-issuing any hash pin, ledger, or verifier constant | Requires a commit and a separate authorisation. None was made. |
| Commit, tag, push, reset, rebase, clean, visibility change, external communication | Prohibited. None was performed. |

## 9. Exit state

| Property | Entry | Exit |
|---|---|---|
| HEAD | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (unchanged) |
| Branch | `main` | `main` (unchanged) |
| Tracked files modified | 0 | **0** |
| Staged changes | 0 | **0** |
| Untracked files | 34 | **42** (34 preserved + 8 new Session 23H files) |
| Git history mutations | — | **0** |
| Visibility | private | private (unchanged) |
| Predecessor files altered | — | **0** (34/34 byte-identical; 46/46 ledger cross-checks matched) |
| Restricted blob accessed | — | **No** |

## 10. Blockers and handoff

**Open blockers carried forward, with the decision owner recorded in
`paper/session23h_author_decision_log.md`:**

| Gate | Blocker | Owner |
|---|---|---|
| A03 | No written DermLIP clarification; no approved exclusion plan | Author (D3) |
| A06 | 25 `READY` corrections unapplied; hash pins not re-issued; frozen-bundle limb unresolved | Author (D2) + an authorised apply session |
| A07 | Suite not re-run; current state not revalidated; nondeterminism bounds not recorded as a dedicated statement | Author (D4, then authorise a test session) |
| A08 | No root LICENSE; stale sign-off rows; F6–F10 not rendered | Author |
| A09 | C1_nn sidecar conflates two estimands | Author (D1) |
| A10 | R2 declared applied but absent from the body | Author (D5) |
| A11 | A07's premise is false; the 788/2 attribution is mis-stated | Author (D4) |
| A12 | Remediation documents untracked; stale PASS rows live on `origin/main` | Author (D6) |

**Ordered handoff to the next session:**

1. **A09 and A10** — two editorial corrections to the candidate package. No new analysis, no
   test, no experiment. Lowest cost; they clear two submission blockers.
2. **A06** — after D2 and D5 are decided, apply the 25 `READY` corrections and re-issue the
   Session 18–22 hash pins in the same pass, then run the superseded-wording scan.
3. **A03** — the author sends the drafted request or authorises the removal fallback. Only the
   author can do this; Session 23H did not send it.
4. **A07** — after A11 re-scopes it, in a separately authorised test session.
5. **A08 and A12** — packaging, licensing, the remediation-set commit, and F6–F10 rendering.

**Submission: NOT CLEARED. Artifact release: NOT CLEARED.**
