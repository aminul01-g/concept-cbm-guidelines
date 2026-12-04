# Session 23G — Execution Report

**Session:** 23G (candidate application of the Session 23F remediation)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only candidate; no experiment, adjudication, test, training, figure,
agent call, held-out-label read, email, or Git mutation.
**Decision:** **Option A** — final committed A16 execution is canonical for C1_nn (9/30), with the
original run and earlier A16 executions (10/30) disclosed.

## 1. Scope and authorization

The author approved Option A and authorized creation of eight Session 23G candidate deliverables.
The package applies the Session 23F patch proposals to new files; it does not edit any Session
23B–23F predecessor. The package is for author review only. It is **not** a submission or public
release approval.

Hard constraints observed: no Git commits/tags/pushes/resets; no artifact deletion; no visibility
change; no experiments or tests; no predecessor edits; no DermLIP weight access; no external
communications.

## 2. Entry state

- HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, branch `main`.
- No tracked modifications and no staged changes.
- 26 expected untracked 23C–23F files before this session.
- All eight 23G target paths were free.
- 23F hash ledger verification: all 7 non-ledger 23F deliverables and 24 preserved 23B–23E
  artifacts matched; only the ledger self-hash sentinel was expected.
- DermLIP inventory re-verified: 14/14 tracked files, hashes match; weight blob local-only.

## 3. Deliverables

| Deliverable | Status | sha256 |
|---|---|---|
| `paper/session23g_candidate_manuscript.md` | Created | `579d52b5ef7411039fb42b9b4c5b1bcfe4ff1846e215f883e0f8e1b1a8c98bfa` |
| `paper/session23g_candidate_claim_matrix.json` | Created; JSON valid | `805cc5a8f273cb886fc9c863682797ef64d8b4e6900c17bf3a48555a6754f9ad` |
| `paper/session23g_candidate_figure_table_plan.md` | Created | `4bebe28c6d2888b9281d947330a03c163235408c258c7672e64c3a21bc426f55` |
| `paper/session23g_citation_change_log.md` | Created | `b3785728807542033a17a73bfd69ce016070dc68e3f436e1b46d39635115ae17` |
| `paper/session23g_c1nn_consistency_audit.md` | Created | `59ea1f60ec43a36cebbee5a19e2a6ba94598efc60a5cc4a857cb07e10c882a4b` |
| `paper/session23g_candidate_release_checklist.md` | Created | `8326db80f904408af48d0bd0562726dcab90b88bfa24eecbc5168aa225d226db` |
| `reports/session23g_execution_report.md` | This file | Recorded in ledger |
| `reports/session23g_hash_ledger.json` | Created after this report | Self-hash sentinel |

## 4. Patch application map

### 4.1 Manuscript

`paper/session23g_candidate_manuscript.md` is a copy of the 23D manuscript with **18 asserted,
single-occurrence replacements** plus two wrapping edits:

- **Nine citation markers** at 23D lines 9, 205, 232, 857, 895, 897, 899, 906, 967 resolved with
  the exact Session 23F proposals.
- **Five stale citation-count locations** patched: manuscript lines 217 and 901, matrix C034,
  matrix U008, figure/table plan T15. Final disposition: 12 verified / 2 retired / 0 unverified.
- **License §12** replaced with the exact Session 23F clause: 14 tracked files (3 feature
  archives, 2 linear-probe checkpoints, 9 card/snapshot files); 598,516,980-byte blob local-only;
  release status `UNRESOLVED`.
- **Two C1_nn locations** patched: §6.2 at 23D line 419 and §7.3 at 23D line 538. Both pair the
  final committed A16 9/30 count with the original/earlier 10/30 count and name C1_nn as the sole
  difference.
- **Three current-status pointers** moved to the candidate matrix: 23D lines 103, 836, 952.
  Historical provenance references remain historical.
- **23G preface** added after the evidence-state paragraph; **A.4 23G row** added after F-23C-10.
- Citation-status text now says 12 verified / 2 retired / 0 unverified; reference 12 is Oikarinen
  et al., ICLR 2023, arXiv:2304.06129.

### 4.2 Matrix

`paper/session23g_candidate_claim_matrix.json` preserves all **50 claims** and **12 unresolved
entries**. Patches:

- **C009:** `holm_significant` 9; original/earlier A16 10; canonical payload named; C1_nn
  run-dependence recorded; adjudication labelled historical; no status upgrade.
- **C031:** C1_nn run-dependence expanded; verification status remains
  `reported_not_independently_reverified`.
- **C033:** 14 tracked files, 3/2/9 breakdown, 598,516,980-byte local-only blob, A03 blocked,
  release `UNRESOLVED`; the “redistributes neither weights nor derivatives” clause removed.
- **C034:** 12 verified / 2 retired / 0 unverified; reference 12 added to verified keys.
- **U008:** status remains `unresolved`; reason changed to the full-text-characterization
  limitation because no unverified references remain.

### 4.3 Figure/table plan

T7 now carries the 9/30 canonical and 10/30 original/earlier counts in one row. T15 now reports
12 verified / 2 retired / 0 unverified. A C1_nn pairing rule was added. No figure was generated or
regenerated.

### 4.4 Sidecars

The citation change log records all nine markers and five count patches. The C1_nn audit records
the five-execution inventory, the H3 control, the adjudication wiring, and the correction to
23F. The release checklist records the 14-file inventory, unresolved release status, stale
predecessor PASS rows, and open A03/A06/A07/A08 gates.

## 5. C1_nn adjudication

The final committed A16 execution `21d444e` is canonical: **9/30** Holm-significant, C1_nn seed 8,
mean 0.0624, 95% CI [0.0270, 0.0992], p_raw 0.007, p_holm 0.147. The original run and earlier A16
executions left **10/30**; C1_nn is the only differing comparison. The H3 core result is unchanged
(C3 0.2816, CI 0.1622–0.4042, n=55/80, zero excluded 10/10, δmin resolved 1/10).

The frozen adjudication still encodes run 1 because `src/concept_cbm/adjudication.py:551-552`
hardcodes the run-1 manifest/CSV and `scripts/build_adjudication.py:1143` overrides only the
faithfulness CSV. No adjudication was re-run. The 23F inference from `21d444e^` is corrected: that
parent is `bca0ca3`, a seed-5 A16 execution, not the original run-1 artifact.

## 6. Citation and license disposition

Citations: 12 of 14 verified by exact identifier; 2 retired (BI-RADS, ISIC 2018); 0 unverified.
Reference 12 is verified as Oikarinen, Das, Nguyen, Weng, “Label-Free Concept Bottleneck Models,”
ICLR 2023, arXiv:2304.06129. No new external verification was performed in 23G.

License: 14 tracked DermLIP/Derm1M files (3 feature archives, 2 linear-probe checkpoints, 9
model-card/snapshot files); the 598,516,980-byte weight blob is untracked and local-only. The YAML,
card-body, and gate records remain contradictory. Release status is `UNRESOLVED`; A03 written
clarification remains unanswered. No legal conclusion is offered.

## 7. Validation

- Candidate manuscript citation markers: **0** (source: 9).
- Stale strings absent from the candidate manuscript: “11 of 14 references verified”, “3 marked
  unverified”, “10 comparisons are significant”, “leaves 10 significant”, “redistributes neither
  weights nor derivatives”.
- Matrix: valid JSON; **50 claims**; **12 unresolved entries**; C009/C031/C033/C034/U008 values
  match the audit.
- Figure/table plan: T7/T15 patched; no render.
- Release checklist: release `UNRESOLVED`; 14-file inventory; root `LICENSE` absent; no test PASS
  claimed.
- Source hashes remained unchanged (see ledger).
- No predecessor file was edited; no experiment, adjudication, test, or figure was executed.
- `environment.lock` exists and pins `open-clip-torch==3.3.0`; no clean-environment run was claimed.

## 8. Git and repository integrity

- HEAD remains `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`; branch `main`.
- No tracked modifications, no staged changes, no commit/tag/push/reset.
- Untracked count was 26 at entry, 32 after the first six deliverables, and is expected to be 34
  after the execution report and hash ledger are added. All additions are Session 23G files.
- Repository remains private; no visibility change and no DermLIP weight access.

## 9. Open blockers and handoff

- **A03:** written DermLIP permission remains blocked. Public release is not cleared; fallback is
  removal of DermLIP-derived files from any public artifact.
- **A06:** the nine living documents still need the R1–R7 in-place corrections; the RQ2 coverage
  clause remains open.
- **A07:** two pre-existing suite failures remain; no suite was run in 23G. The environment lock
  exists; nondeterminism documentation still requires review.
- **A08:** no root `LICENSE`; release packaging and F6–F10 rendering are not done.
- **Author decision:** accept or revise Option A’s 9/30 canonical disclosure, the 14-file license
  inventory, and the candidate status language. Do not submit or release this package.
