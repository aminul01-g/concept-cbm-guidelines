# Summary 23A — Audit-Finding Remediation and Evidence Reconciliation (Session 23A)

**Session outcome: every Session-22 finding (R1–R7) is resolved, reproduced, or explicitly
recorded — none remain open as unknowns.** The four generator fixes make future re-renders
truthful: the false redundancy clause is now derived from the computed rows (R1), the corrected
status table is reproducible byte-for-byte (R4), the S-f paired contrast is pool-order aligned
(R6), and the intervention-audit default targets the executed v2 config (R7c). The R2 paired
concept-accuracy estimand was re-derived end to end from the frozen feature caches and pinned
checkpoints — shared heads identical, per-case predictions bit-identical on all 80 test cases,
difference exactly 0.0 (se 0.0, CI [0.0, 0.0], p = 1.0) — confirming the 0.0714 headline is a
composition fact: `0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750)`. Corrections are carried in the
generators and in sidecar artifacts; frozen artifacts are preserved byte-identically and the
hash-pinned living documents are untouched (sidecar-only decision). HEAD
`54f2a254b2a779192dee8e50b5dc1182698e9f31` and branch `main` are unchanged; no commit, amend,
tag, branch, reset, stash, or revert was performed.

## Source artifacts for this summary

| File | Role | SHA-256 (short) |
|---|---|---|
| `reports/session23a_issue_remediation.md` | Full report (8 sections: R1–R7 disposition, corrected wording/values, propagation checklist, unresolved items, deferred changes, ranked blockers) | `4991616f9f72…` |
| `reports/session23a_claim_corrections.json` | Machine-readable companion, schema `session23a_claim_corrections/v1` — one entry per R1–R7 with affected claims, corrections, verification, dependencies; proposed PD-57/PD-58 | `ee99828a7924…` |
| `reports/session23a_execution_report.md` | Command-by-command execution record, including all bring-up failures and the pre-existing failures analysis | `c67542538b7e…` |
| `reports/session23a_hash_ledger.json` | Ledger, schema `session23a_hash_ledger/v1` — deliverables, modified files (old→new), evidence inputs, re-derivation outputs, verification runs | bookkeeping |
| `reports/session23a_sensitivity_grouped_aligned.json` | Aligned S-f sidecar: C3−C0 +0.0228 [−0.0081, +0.0546]; folds and pooled identical to the frozen −0.0304 artifact (preserved) | `cc3adb63aad6…` |
| `scripts/session23a_remediation_verify.py` | Read-only verifier; 13/13 checks, exit 0 (includes the heavy R2 re-derivation and a fresh-render equality check) | `942ecf9a0cfb…` |
| `tests/test_session23a_remediation.py` | Runs the verifier; pins the check set | `7c1b28295dbe…` |
| this `summary23a.md` | Narrative summary (same convention as `summary17.md`–`summary22.md`) | — |

## Headline dispositions

- **R1 (high, resolved):** B3 redundancy clause now derived in `b3_finding()` — "…rises from
  0.0334 to 0.1338. **That is above** the full seven-concept bank's 0.1095…". Frozen
  `h2_analysis.json` keeps the false clause as the historical record; propagation text recorded
  for the nine downstream documents.
- **R2 (high, reproduced):** paired concept-accuracy = exactly 0.0 on the shared concepts;
  0.0714 restated as composition (`0.7464 − 0.6750`), not a paired estimand.
- **R3 (medium, verified):** coverage = bank_size/7 identity confirmed for all six banks;
  0.571 = 4/7 is the bank-size deficit, not a curation-quality metric.
- **R4 (high, resolved):** fresh render reproduces the committed status table's §1 objectives
  block and §6 narrative row byte-for-byte (accepted diffs: timestamp, +report/+tests stage
  rows, 13/13→15/15 note); PD-47 regression closed at the root cause.
- **R5 (low, recorded):** suite collects 790 (568/786 historical, preserved); two
  **pre-existing** commit-induced failures documented (see below), zero from this session.
- **R6 (high, resolved):** shipped −0.0304 [−0.0650, +0.0043] was mis-paired; aligned
  +0.0228 [−0.0081, +0.0546]; both span zero so the S-f conclusion stands, the stability prose
  is withdrawn; PD-57 proposed.
- **R7 (info, recorded):** R7a SE label (0.449 is a per-case SD; SE of mean ≈ 0.0605) fix
  deferred; R7b display convention; R7c default fixed in code; R7d run-dependence already
  disclosed.

## Verification and integrity

- **Session 23A verifier: 13/13** — R1 derived/branch checks, frozen-value integrity, R2 heavy
  re-derivation, R3 identity, R4 fresh-render equality, R5 counts, R6 alignment, R7a SD
  arithmetic, R7c default/orchestrator, corrections schema.
- **Session 22 verifier: 15/15** — the defect-condition pins (R1 values `:171`,
  `mean_diff == −0.0304` `:187`) remain intact against the frozen artifacts.
- **Full suite: 788 passed / 2 failed in 115.59 s.** Both failures are pre-existing at entry and
  caused by the consolidation commit `54f2a25` (session18 verifier pins `EXPECTED_HEAD =
  21d444e5…`; session20 footprint requires its additions to be untracked). Neither test reads
  any Session 23A file; re-pinning is deferred to a future commit that also re-issues the
  session-18 ledger.
- **All ledger hashes re-verified** after the final runs; the working-tree diff is exactly the
  four modified scripts plus the added files, all left uncommitted.

## Deferred to the next revision cycle

Apply the recorded replacement text (R1 clause in nine documents; R2/R3/R6/R7a prose) when the
pins, ledgers and checklist are re-issued together; formalize PD-57/PD-58 (register untouched);
re-pin the Session-18/20 constants alongside a future commit.

## Integrity statement

HEAD and branch unchanged before/after (`54f2a254b2a7…`, `main`); the six entry-pinned living
documents byte-identical (`final_research_verdict.md` `35049392653d…`,
`experiment_status_table.md` `fcea126f103c…`, `environment.lock`, `README.md`, Session-20/21
JSONs); frozen artifacts preserved (`h2_analysis.json` `ca857d1fb9eb…`,
`sensitivity_grouped.json` `206896665a9e…`, `comparisons.json` `58bbdbb08084…`). No git
mutations; no agent calls; no held-out test-label access.
