# Session 23A — Execution Report

- **Session:** 23A (remediation of audit findings R1–R7 and final evidence reconciliation)
- **Entry state:** `main` @ `54f2a254b2a779192dee8e50b5dc1182698e9f31`, clean tree
- **Companion artifacts:** `reports/session23a_issue_remediation.md`, `reports/session23a_claim_corrections.json`, `reports/session23a_hash_ledger.json`, `reports/session23a_sensitivity_grouped_aligned.json`
- **Verification:** `scripts/session23a_remediation_verify.py` (13/13 checks) + `tests/test_session23a_remediation.py` (2 tests)
- **No git mutations** were made (no commit, amend, tag, branch, stage, stash, reset, clean).

## 1. Entry-state preflight

| Command | Result |
|---|---|
| `git rev-parse HEAD` / `git status --porcelain` | `54f2a254b2a7…`, clean |
| sha256 of the six pinned living files (verdict, status table, environment.lock, README, session20/21 JSONs) | all match the Session-22 `ENTRY_HASHES` (re-asserted by verifier check `entry_hashes_unchanged`) |
| `.venv/bin/python -m pytest tests/ -q --collect-only` | **790 tests collected** (788 at entry + the 2 Session 23A verifier tests) |
| Full suite at entry | 788 collected; **2 pre-existing failures** (see §4) — commit-induced, independent of Session 23A |

## 2. Remediation steps (commands and actual results)

| Step | Command | Actual result |
|---|---|---|
| R1 patch | edit `scripts/build_adjudication.py` (derived `b3_finding(rows)`) + `ast.parse` syntax check | OK; probe render: "…redundancy rises from 0.0334 to 0.1338. **That is above the full seven-concept bank's 0.1095**, so the guideline bank is more redundant than both the unconstrained bank and the complete checklist." Synthetic below-case still renders "Both are below…" |
| R4 patch | edit `scripts/render_experiment_report.py` (objectives block, narrative row) + acceptance render to `/tmp/opencode/s23a/` | vs committed table: only the timestamp (line 3), the +`report`/+`tests` stage rows, and the 13/13→15/15 note differ; §1–§7 content byte-identical |
| R6 patch | edit `scripts/run_grouped_sensitivity.py:224` + aligned re-run `… --out reports/session23a_sensitivity_grouped_aligned.json` | `[s-f] C3 - C0 = +0.0228 [-0.0081, +0.0546]`, pooled C0=0.7682 / C3=0.7907; artifact diff vs frozen: only the `comparison` key differs, `folds` and `pooled_out_of_fold_auroc` identical; frozen sha `206896665a9eedfa…` unchanged |
| R7c patch | edit `scripts/run_intervention_audit.py:45` default → `configs/prospective_v2.json` | orchestrator (`run_evidence_package.py`) already passes `--prospective-config` explicitly; bare invocations now target the executed config |
| R2 re-derivation | `/tmp/opencode/s23a/r2_rederive.py` (frozen caches + checkpoints + repo estimator) | shared heads identical; per-case discrete predictions bit-identical on all 80 test cases; `paired_concept_accuracy` = **0.0 (se 0.0, CI [0.0, 0.0], p = 1.0)**; C1/C3 per-concept accuracies match `concept_quality.csv`; composition identity `0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714` |
| Verifier bring-up | `scripts/session23a_remediation_verify.py`, three iterations | run 1: 8/13 (3 artifact-not-yet-written failures + 2 verifier bugs, §4); run 2: 10/13; run 3: 12/13 (only the two unwritten documents missing); final: **13/13** |
| Test file | `tests/test_session23a_remediation.py` | 2 tests, both green against the final artifacts |
| Session-22 verifier | `.venv/bin/python scripts/session22_audit_verify.py` | **15/15 passed**, exit 0 — defect-condition checks (R1 values `:171`, `mean_diff == -0.0304` `:187`) intact |
| Final full suite | `.venv/bin/python -m pytest tests/ -q` | **788 passed / 2 failed** in ~2 min; both failures pre-existing (§4); 0 failures attributable to Session 23A |

## 3. Deliverables

| Artifact | sha256 (ledger carries all) |
|---|---|
| `reports/session23a_issue_remediation.md` | in `session23a_hash_ledger.json` |
| `reports/session23a_claim_corrections.json` | " |
| `reports/session23a_execution_report.md` | (this file; excluded from self-hash by convention) |
| `reports/session23a_hash_ledger.json` | (ledger does not hash itself) |
| `reports/session23a_sensitivity_grouped_aligned.json` | `cc3adb63aad69622db43d3b7c5d78929ac6d748f6bc9bba87b16c429b98ab29e` |
| `scripts/session23a_remediation_verify.py` | `f3618855b26ef2f2378d049c71a7d2d63da460eb7a634b0f3eeed9ab012ebb92` |
| `tests/test_session23a_remediation.py` | `7c1b28295dbe324146ba07041da3de4e0adf2772cdc956bd658fcecf7e8706ad` |
| modified: `scripts/build_adjudication.py` | `1013df048c6e3d49d6e313a814265fec3456b8266098dc5d46a60738b333850b` |
| modified: `scripts/render_experiment_report.py` | `358b48b0a3bd5880769df8ef46572628e7522d12d3f51d6b90cb9d51da8281a4` |
| modified: `scripts/run_grouped_sensitivity.py` | `228a689848fc8df5b551a52088d1f91c099bf82f050bc714bf1bcd4df6ed66da` |
| modified: `scripts/run_intervention_audit.py` | `3be5dcb717604c0b2996f6068800c8c489272c69bef75e1e7d1bd2f57b87f7b9` |

## 4. Failures encountered and preserved

1. **R2 prototype broadcasting bug (caught and fixed).** The first re-derivation compared `(80,)` predictions against an `(80,1)` truth slice, producing inflated agreement (e.g., 0.3862 instead of 0.625 for `pigment_network`). Caught by cross-checking against `concept_quality.csv`; fixed; the corrected script reproduces every CSV accuracy and the paired 0.0 exactly.
2. **Verifier bring-up bug — wrong JSON path (caught and fixed).** `check_r1_frozen_defect_recorded` used `payload["coverage_and_redundancy"]`; the actual key is `B3_coverage_redundancy`, with rows under `.rows` and the clause under `.finding`. Fixed; check now passes.
3. **Verifier bring-up bug — exact-comparison tolerance (caught and fixed).** `abs(macro_c1 − 0.7464) < 1e-9` failed because the table's value is rounded (5.225/7 = 0.746428…). Fixed to 4-decimal comparison; identity re-verified at 4 dp.
4. **Interim suite run (bring-up, recorded).** First full-suite run: 785 passed / 5 failed. Three failures were Session 23A artefacts not yet written (two forward references in `tests/test_doc_references.py` to the then-missing `session23a_execution_report.md` and `session23a_hash_ledger.json`, and the new verifier test itself); all three resolved once the documents were written. The other two are the pre-existing failures below.
5. **Pre-existing failures (not caused by Session 23A; reproduction-verified).**
   - `tests/test_session18_consolidation.py::test_verifier_reproduces_the_consolidated_evidence` — `scripts/session18_consolidation_verify.py` pins `EXPECTED_HEAD = 21d444e53e61efef712be9ecb38cc0cb3335c008`; the working tree HEAD is `54f2a254b2a779192dee8e50b5dc1182698e9f31` (the sessions 18–22 consolidation commit), so `git HEAD unchanged` and `ledger git_head matches HEAD` fail. The verifier reads only tracked pins and `git HEAD`; no Session 23A file is involved.
   - `tests/test_session20_gate.py::test_no_run_artifacts_and_additions_only_footprint` — the test requires the session-20 additions to appear in `git status` as untracked (`DECLARED_UNTRACKED`); after the consolidation commit they are tracked, the status filter reports nothing, and the footprint comparison fails. No Session 23A path matches the test's session20/summary20 filter.
   - Re-pinning those two suites is intentionally deferred: the session-18 ledger hashes its verifier script, so re-pinning must accompany a future commit together with that ledger's re-issue, not a silent edit in this session.

## 5. Notes and deviations

- **Sidecar-only corrections** per decision: frozen artifacts preserved byte-identically; the nine living documents carrying the R1 clause and the R2/R3/R6/R7a prose are untouched, with replacement text recorded in `reports/session23a_claim_corrections.json` for the next revision.
- **Accepted re-render differences** on `experiment_status_table.md`: timestamp line 3, the +`report`/+`tests` stage rows, and the 13/13→15/15 note (all out of the corrected scope; documented).
- **Register untouched**; PD-57 (S-f misalignment) and PD-58 (D1 composition headline) proposed as sidecar text in the companion.
- Scratch evidence lives under `/tmp/opencode/s23a/` (acceptance render, re-derivation scripts, session-22 verifier output capture).
- The `/tmp/opencode/s22/` scratch tree from Session 22 no longer exists; all Session-23A re-derivations were performed in-session from frozen artifacts, as recorded above.
