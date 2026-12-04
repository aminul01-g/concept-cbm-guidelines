# Session 23C execution report

**Session:** 23C — independent audit of the Session 23B manuscript package, claim-evidence matrix,
unresolved-items list, statistics, citations, and the DermLIP license situation.
**Date:** 2026-10-19. **Mode:** read-only, audit-only. **Outcome:** audit complete; five deliverables
written; manuscript not certified submission-ready; ranked actions in
`paper/session23c_publication_blockers.md`.

---

## 1. Entry state

| Item | Value |
|---|---|
| Branch | `main` |
| Expected HEAD | `54f2a254b2a779192dee8e50b5dc1182698e9f31` |
| Actual HEAD | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` |
| Delta | one commit ("gathering the evidence", 2026-10-18 22:33:56 +0600, parent `54f2a254`; 18 files, 4115 insertions; committed the 23A sidecars + 23B package; modified four scripts) |
| Worktree | clean (empty `git status --porcelain`) |
| 23B artifact integrity | all five re-hashed; byte-identical to `reports/session23b_hash_ledger.json` |

## 2. Constraints honored

- No existing file was modified; no file outside the five Session 23C deliverables was created.
- No git mutation: no commit, amend, push, tag, branch, stage, stash, or reset.
- No test-suite execution; no experiment re-execution; no model fitting; no checkpoint loading.
- No held-out test-label access.
- No defect was repaired in place; all findings are recorded for a future correction pass.
- External verification (web search, live model-card retrieval) kept clearly separated from repository
  evidence and labelled as such.

## 3. Work performed (read-only)

1. Entry-state capture and 23B artifact re-hash (manuscript, matrix, unresolved items, figure plan,
   23B execution report, 23B ledger).
2. Re-verification of manuscript numbers against frozen artifacts: `session17_e3_results.json`
   (E3 primary + compliance + futility + oracle), `session21_faithfulness_results.json`
   (P1/P2/S1/S2/S3 + access counters + residuals), `explanation_trace_audit.json` (80/80 pass + schema
   corrections), `faithfulness_v2.json` (H3/H4 condition blocks + per-condition cluster counts),
   `h2_analysis.json`, `session23a_sensitivity_grouped_aligned.json`, `unfiltered.json`,
   the adjudication verdict files, and the 534-case result tables.
3. Read-only accounting: official splits (1,011 rows), PD-04/PD-06 pool deltas, case-identity sets for
   the 534/609/374/80/55/30 statuses, exclusion lists (827 melanoma / 834 melanosis from test),
   prefix recomputation from `primary_splits.csv` (34 / 10), and the 609-pool clean-vs-encoded
   vocabulary recomputation (180 / 13).
4. Cross-check of the claim matrix (C001–C050, U001–U012) against manuscript and artifacts; finding
   sweep (10 new items, F-23C-01 … F-23C-10).
5. Citation record review (11/14 verified; 2 characterization defects) and a separated external
   re-verification attempt (Oikarinen ref eliminated as a confusion; ISIC release candidate located;
   neither adopted).
6. Live DermLIP model-card retrieval for the license audit (tag vs body vs gate terms).
7. Deliverable writing, JSON validation, hashing, and ledger assembly (this file's hash is recorded in
   the ledger).

Commands used were read-only shell utilities (`git rev-parse`, `git status`, `git show --stat`,
`sha256sum`, `rg`, `python3 -m json.tool`) plus file reads. No scratch files were left behind.

## 4. Deliverables and hashes

| File | sha256 |
|---|---|
| `paper/session23c_claim_audit.json` | `c1f8cee2cb18be533363532aa12b1b53c1287318669dd4815d554fc96cd5cb3f` |
| `paper/session23c_independent_audit.md` | `67223f7c5c61e860833b09808d5cbbcff3a92fd0b27ad748ec7b54330f88bc40` |
| `paper/session23c_publication_blockers.md` | `cb40944259b8c5c13b0e0782cace8672f6c77a2e82c3bf84307c4d10cb0928cf` |
| `reports/session23c_execution_report.md` | (this file; hash recorded in the ledger) |

The ledger (`reports/session23c_hash_ledger.json`) records the four hashes above plus entry/exit git
state and the audit-time artifact hash snapshot, and follows the convention that a ledger does not
hash itself.

## 5. Result summary

- Claim audit: 18 claims re-verified exactly in 23C, 26 consistent with frozen records, 5 discrepancies
  (C025 path, C028 counts, C034 characterization, C042 profile figures, C044 eight/nine), 1 not
  independently verifiable without execution (C027). No measured number or verdict changes.
- Findings: F-23C-04 high (license gate terms); F-23C-01/02/03 medium (matrix + figure scoping);
  F-23C-05/06/07/08 low (internal count, path, list completeness, citation wording); F-23C-09/10 info.
- All 13 mandatory framing checks present and correct.
- Test suite: reported-not-reverified (execution prohibited); both deferred failure mechanisms
  confirmed by source inspection only.
- Independent execution verification performed by this session: none.

## 6. Exit state

Recorded at close of session in `reports/session23c_hash_ledger.json`: expected four new untracked
files under `paper/` and two under `reports/` (this report + the ledger), HEAD unchanged at
`3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, no tracked modification staged or unstaged.

## 7. Follow-ups (for the next session)

1. Apply the B2–B4 corrections (matrix strings, §5 figures, §6.2 count, §11.10 completeness).
2. Resolve B1 (license gate terms + author clarification before any encoder-derived release).
3. Fix B5 citation wording; keep ref 12 `[CITATION NEEDED]`.
4. Do not re-pin the test suite without a session that can execute it; the two pins remain deferred.
