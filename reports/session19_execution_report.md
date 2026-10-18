# Session 19 — Execution Report: Methodology and Contribution Audit

**Date:** 2026-10-18
**Git state:** branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` — unchanged before,
during, and after this session. No commit, amend, tag, branch, reset, stash, or revert was
performed. No pre-existing artifact was edited, moved, or overwritten.
**Session type:** read-only audit. No experiment was run; no model was fit; no test label beyond
the stored per-case predictions was re-read.

---

## 1. Objective

Audit the project's methodology and contributions ahead of paper writing: trace every proposal
commitment (aim, O1–O7, RQ1–RQ5, H1–H5, P1–P5) and every post-hoc declared finding (E1–E3,
structural non-identifiability, Session-16 representation limit) from claim to evidence to
verdict, and state what can be claimed, what must be removed or narrowed, and what comes next.
Deliverables:

1. `reports/session19_traceability_matrix.json`
2. `reports/session19_methodology_contribution_audit.md`
3. `scripts/session19_audit_verify.py`
4. `tests/test_session19_audit.py`
5. `reports/session19_hash_ledger.json`
6. `summary19.md`
7. this report

---

## 2. Constraints honored

- **Additions only:** every Session 19 file is new; no pre-existing artifact was edited; the two
  living documents under the finalization workstream (`reports/final_research_verdict.md`,
  `reports/experiment_status_table.md`) were read but not touched; their as-found hashes are in
  the Session 19 ledger.
- **No git mutation:** HEAD and branch fixed; nothing staged, committed, or ref'd.
- **No held-out access beyond the frozen record:** every recomputation reads stored artifacts
  (per-case predictions, frozen ledgers, stored JSONs); nothing re-scores the test split.
- **No unverified claims:** every number in the audit and matrix was re-derived by the verifier
  before either document was finalized.
- **Scope decisions (user, this session):** full record including E3; full house-style artifact
  footprint (verifier, test module, hash ledger, execution report, summary).

## 3. What was done, in order

1. **Reconnaissance (read-only).** Verified the dirty-tree state and the staged finalization
   edits; inventoried `reports/` (92 files) and confirmed no Session 19 artifact pre-existed;
   read the proposal commitments, living documents, adjudication bundle, E3 artifacts, and the
   Session 13–16 encoder line.
2. **Matrix design.** Fixed the row set (28 rows: aim, O1–O7, RQ1–RQ5, H1–H5, P1–P5, five
   post-hoc findings), the provenance/verdict/usability/evidence-level enumerations, and the
   numbering-collision register (E3 encoder C1/C2 vs bank conditions; Session-16 H1–H6 vs
   proposal H1–H5; adjudication_v2 "C1").
3. **Independent verification.** Built `scripts/session19_audit_verify.py` — 86 checks in groups
   A–G — and iterated it to green while writing. It recomputes: all adjudication verdict strings
   and effects; v2 primary metrics; bank sets and the +6.0/draw guideline effect; the full E3
   chain (10/10 input digests, 15/15 output hashes, per-case accuracies, sklearn AUROCs, anchors,
   decision rule, single test read); the diagnostic enumeration (127 subsets, ceiling vs margin,
   decomposition, recoverability); Session-16 hypotheses and annotation completeness; E1/E2; the
   dataset/run ledgers; the Session 18 ledger; and the living-document as-found hashes.
4. **Document authoring.** Wrote the traceability matrix, then the audit report (§1–§9), then the
   test module (8 tests, including a matrix-vs-verdicts.csv cross-check and a ledger-integrity
   check), then the hash ledger, then this report and `summary19.md`.
5. **Test evidence.** `tests/test_session19_audit.py`: **9 passed**. Full suite: **766 passed**
   (91.73s; 757 before Session 19, the nine new tests included). Two intermediate red rows were
   the new tests' intended dependencies on this report and the hash ledger, resolved when both
   landed.

## 4. Verification results that back the audit

| Claim in the audit | Verification |
|---|---|
| Verdicts H1/H2/H3/H4/H5/RQ1–RQ5 and effects | Recomputed against `reports/adjudication_v2/verdicts.csv`; cross-checked again by the test module |
| v2 metrics C-Rule 0.9443 … C3 0.6972; C1 0.7464, C3 0.6750 | Re-read from `reports/prospective_v2/results_test.csv`; contrasts recomputed |
| Guideline effect +6.0/draw, 10/10, p = 0.001953125 | Recomputed from stored draw counts in `reports/bank_generation_v2.json` |
| E3 187/240 vs 162/240; AUROC 0.905416 vs 0.697178; +0.104167 [+0.054167, +0.162500] | Recomputed case-by-case and with sklearn from stored probabilities; 10/10 digests and 15/15 hashes recomputed from `experiments/session17_e3/hash_ledger.json` |
| E3 oracle−C1 +0.008590 (n.s.); anchors; futility; single test read | Recomputed and checked against `reports/session17_e3_results.json` and `validation_freeze.json` |
| 127 subsets; ceiling +0.033562 < margin 0.079845; 88.9% prediction share | Recomputed from `reports/encoder_diagnostic.json` |
| Session-16 H1 support; 7077 cells, 0 missing | Recomputed from `reports/session16_concept_sufficiency_results.json` |
| E1/E2 figures | Re-read from `reports/encoder_layer_ablation.json` and `reports/encoder_concept_adaptation.json` |
| Splits 374/80/80, 23 positives; 15/15 stages | Recomputed from `data/manifests/primary_splits.csv` and `reports/experiment_run_manifest.json` |
| Session 18 ledger integrity; living docs as found | All four artifact hashes recomputed; living-document hashes match the as-found values |

Corrections surfaced during verification and carried into the audit: the older "narrative
unavailable" reading is false (the deterministic template is implemented); the E3/DermLIP result
appears in **no living document** — the largest living-record gap, routed to §8② of the audit.

## 5. Findings recorded in the audit

1. **Verdict tally re-derived:** confirmed 2 (H3/RQ3, H4/RQ4), inconclusive 2 (RQ1, H5),
   not identifiable 2 (H2/RQ2), not confirmed 1 (RQ5), not testable 1 (H1). No hypothesis
   rejected; nothing claimed beyond the design.
2. **The aim is a robust negative result** with a supported procedural contribution: the
   guideline-conditioned agent bank is worse on coverage (3/7 vs 7/7) and concept accuracy
   (0.6750 vs 0.7464), classification indistinguishable (−0.0034), and the unconstrained
   comparator does not exist as an evaluable bank.
3. **Structural non-identifiability is a publishable methodological finding:** 127 subsets, best
   possible selection gain +0.033562 below the 0.079845 resolvable margin; 88.9% of the gap is
   concept prediction.
4. **E3 is the strongest positive follow-up** (+0.104167; AUROC 0.905416 vs 0.697178; oracle does
   not improve on DermLIP, +0.008590 n.s.) and must be labelled post-hoc relative to the
   proposal, pre-registered in its own right (protocol sha `2ed8c1d5…c636`).
5. **Usability split of the 28 rows:** 6 supported, 11 scoped, 3 methodological findings,
   3 negative results, 1 narrow, 4 not claimable.
6. **Living-record gap:** README, `final_research_report.md`, `final_proposal_compliance_matrix.md`,
   and `final_research_verdict.md` predate or omit E3; reconciliation inputs are the Session 18
   sidecars and this audit.

## 6. Deliverables and hashes

Artifact hashes are recorded in `reports/session19_hash_ledger.json` (this report and
`summary19.md` are bookkeeping files, not self-hashed):

| File | SHA-256 (per ledger) |
|---|---|
| `scripts/session19_audit_verify.py` | `826842805d02…` (full value in the ledger) |
| `reports/session19_traceability_matrix.json` | `c8d2f0c2a86f…` (full value in the ledger) |
| `reports/session19_methodology_contribution_audit.md` | `b113c884eb86…` (full value in the ledger) |
| `tests/test_session19_audit.py` | `38cf3f72ff2d…` (full value in the ledger) |

The ledger also records: the three bookkeeping files, the two living-document as-found facts
(paths, staged status codes, hashes), the 86-check verification summary, and the test evidence.

## 7. Final repository state (as left)

- HEAD `21d444e5…`, branch `main`; no new commit, tag, or ref.
- The staged finalization workstream is untouched; living-document hashes match the as-found
  values in the ledger.
- All Session 19 files are untracked additions; a `git status --porcelain` comparison against
  the session start shows additions only.
- `scripts/session19_audit_verify.py` exits 0 on the final tree; the Session 19 test module is
  green inside the full suite.

## 8. Limitations of this session's own record

- The audit re-derives evidence; it cannot re-attribute unverifiable history (S5/S11 session-label
  gaps, stale dates in early artifacts) and does not try.
- E1/E2 were not re-executed (CPU/GPU cost without scientific need; the 2026-10-15 dossier already
  reproduced E2 bit-exactly).
- The audit is a sidecar by design: the living documents remain owned by the finalization
  workstream, and the reconciliation in audit §8② is theirs to perform, with this audit as input.
