# Session 23E — Execution Report

Session: 23E (publication readiness and reproducibility gate)
Date: 2026-10-19 (started ~11:05 +06, deliverables finalized ~14:50 +06)
Mode: read-only audit. Writes limited to the seven declared deliverable paths. No experiments, no test
suite, no agent calls, no held-out labels, no figure generation, no git mutations.

## 1. Objective

Audit the Session 23D corrected package for publication readiness across Gates A–F (claims,
reproducibility, citations, DermLIP license, publication decision, minimum changes) and produce the
seven `session23e_*` deliverables. User-approved decisions carried into the session: live read-only
citation re-verification of all previously verified references; full escalation of license findings;
target status `NOT_READY_MULTIPLE_BLOCKERS` subject to the audit.

## 2. Entry state and read-only compliance

- Entry HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` on `main`; zero tracked modifications; the
  11 untracked Session 23B/23C/23D files present as expected; the six 23E target paths free.
- `git ls-remote origin`: only `HEAD` and `refs/heads/main` (3eefeed) exposed on the remote.
- No file outside the seven deliverable paths was written; no git state was mutated; the worktree was
  not cleaned.
- 17 preserved artifacts re-hashed at entry and exit: all unchanged (16 hashes verified against the
  Session 23D ledger; the 23D ledger by entry-prefix match 13f5670273 as it cannot reference itself); configs and manifests (`prospective_v2.json`, `preregistration_v2.md`,
  `primary_splits.csv`, `split_summary.json`) match the 23D ledger.

## 3. Method

- Gate A: deep reads of the Session 23D matrix (50 claims + 12 unresolved), full text of the
  high-risk entries (C024, C025, C033, C041, C042, C046), and numeric reconciliation of every
  headline statistic against frozen artifacts (checks E-01…E-18).
- Gate B: hash verification, origin verification, artifact-tree inspection (`git ls-files`,
  `git check-ignore`), blob provenance (`git log --find-object`), and cross-copy comparison of the
  prospective-v2 intervention payload (discovering F-23E-05).
- Gate C: live read-only re-verification of all 11 previously verified references on 2026-10-19
  (DOI resolution, arXiv API, PMLR page) plus bounded probes for the unresolved references; marker
  sweep of the manuscript.
- Gate D: license evidence re-fetch (HF model card, 2026-10-19), repository inventory reconciliation,
  contradiction analysis against C033 and the Session 23C `license_audit`, permission-question
  drafting.
- Gate E/F: decision synthesis and minimum-change action register.
- All deliverables were generated from the frozen files programmatically where verbatim preservation
  was required (claim text/statistics copied, never re-typed); the claim audit and the ledger were
  written by scripts reading the audited files.

## 4. Outputs (7 new files)

| Path | Role |
|------|------|
| `paper/session23e_publication_readiness_report.md` | Gate E decision and gate summaries |
| `paper/session23e_claim_audit.json` | 50 claims + 12 unresolved with 23E verdicts, checks, findings |
| `paper/session23e_action_register.md` | Minimum change set A01–A12 |
| `paper/session23e_citation_audit.json` | Frozen record + live re-check results, markers, numbering |
| `paper/session23e_license_release_gate.md` | License evidence, decision matrix, permission questions |
| `reports/session23e_execution_report.md` | This report |
| `reports/session23e_hash_ledger.json` | Hashes, preserved-file comparisons, external evidence |

## 5. Findings

- F-23E-01 (high): tracked DermLIP-derived features (3 `.npz`) and encoder-snapshot files (7, incl.
  the gated model-card copy) contradict the C033/"no derivatives redistributed" clause.
- F-23E-02 (high): weights blob (598,516,980 bytes) remains reachable from local-only branch
  `backup/pre-weight-purge` (commit `18b6fc1`); not on origin.
- F-23E-03 (medium): no root LICENSE; release checklist has no license handling.
- F-23E-04 (medium): remote visibility unconfirmed (anonymous 404s vs successful `ls-remote`).
- F-23E-05 (high, new): cross-copy C1_nn divergence flips the Holm-significant count 10/30 (run 1,
  consumed by the adjudication) vs 9/30 (run 2, cited by C009 and the figure plan T7).

## 6. Verification performed

- `python3 -m json.tool` passes for `session23e_claim_audit.json` and `session23e_citation_audit.json`
  (and the ledger at write time); claim IDs and claim text preserved exactly (verified by scripted
  copy).
- Manuscript correction sweep: R1–R7 renderings present; stale-string checks pass.
- Citation live checks: 11/11 re-resolved with agreement; 3 unresolved; 9 `[CITATION NEEDED]` markers.
- Exit state: HEAD/branch unchanged; expected untracked set = prior 11 + seven 23E files.

## 7. Limitations

- Read-only constraint means the C1_nn run divergence (F-23E-05) cannot be adjudicated by re-execution;
  a canonical-run decision is an author action (A05).
- License questions are not answerable from the repository; no legal conclusion is made.
- GitHub visibility cannot be fully confirmed unauthenticated.

## 8. Handoff

Proceed with the action register (P0 first). Recommended next session: apply A01–A04 decisions and
re-audit after A05/A06 (status-consistency pass across manuscript, matrix, figure plan, artifacts).
