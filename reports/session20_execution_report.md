# Session 20 — Execution Report: Gate Assessment and Preregistration Draft

**Date:** 2026-10-18
**Git state:** branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` — unchanged before,
during, and after this session. No commit, amend, tag, branch, reset, stash, or revert was
performed. No pre-existing artifact was edited, moved, or overwritten.
**Session type:** read-only gate assessment plus the brief's failing-gate fallback. **No
experiment was run; no agent call was made; no edit was generated; the test split was not read**
(`test_read_count = 0`).

---

## 1. Objective

Assess whether the preregistered guideline-conditioned agent-editing experiment can be run:
check the seven Stage-0 gate items and the reproducibility precondition; if any item fails, do
not begin the experiment and deliver a blocker report plus a preregistration draft explaining
exactly what is missing and what decisions are required.

Deliverables produced (all new files):

1. `reports/session20_gate_assessment.md`
2. `reports/session20_gate_assessment.json`
3. `experiments/session20_agent_editing/preregistration.md`
4. `scripts/session20_gate_verify.py`
5. `tests/test_session20_gate.py`
6. `reports/session20_hash_ledger.json`
7. `summary20.md`
8. this report

## 2. Constraints honored

- **Additions only:** every Session 20 file is new; no pre-existing artifact was edited; the
  living documents under the finalization workstream
  (`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) were read but not
  touched; their as-found hashes are in the Session 20 ledger.
- **No git mutation:** HEAD and branch fixed; nothing staged, committed, or ref'd.
- **No experiment:** zero agent calls; zero edits; the session-20 namespace holds only the
  preregistration draft.
- **No held-out access:** no test-split path was opened; the registered endpoint of the draft is
  agent-output only.
- **No unverified claims:** every figure in the blocker report was re-derived by the verifier
  before the report was finalized.

## 3. What was done, in order

1. **Read-only reconnaissance** of the gate-relevant artifacts: `src/concept_cbm/agent.py`
   (guideline text, `load_guideline`, `edit_bank`, `parse_edits`, `validate_edited_bank`,
   `build_perturbation_variants`), `src/concept_cbm/conditions.py`, `pipeline.py`, all six
   `configs/conditions/*.json`, `configs/preregistration_v2.md` §9.1–§9.3, the committed
   guideline file, `concepts/versions/bank_v2.json`, `concepts/edits_v2.jsonl`,
   `reports/bank_generation_v2.json`, `reports/agent_sensitivity.json`/`.md`,
   `reports/agent_workflow_audit.md`, `reports/concept_bank_comparison.md`,
   `reports/guideline_provenance_audit.md`, `reports/protocol_deviation_register.md`,
   `reports/encoder_diagnostic.json`, `reports/reproducibility.md`,
   `reports/research_recovery_baseline.md`, and the Session 19 deliverables as the convention
   templates.
2. **Gate adjudication:** seven Stage-0 items; S0-3 (authoritative guideline source) and S0-5
   (primary endpoint) cannot be established; preconditions P0-1/P0-2 fail. Verdict: blocked.
3. **Preregistration draft** (`experiments/session20_agent_editing/preregistration.md`): the 14
   required sections, H20-0 registered NOT TESTABLE with its structural reason, H20-1..H20-4
   registered conditionally, and DS-1/DS-2/DS-3 decision markers. Deliberately not executed.
4. **Blocker report** in markdown and machine-readable form, with a pointer for every claim.
5. **Read-only verifier** (`scripts/session20_gate_verify.py`, groups A–G) and a pinning test
   module (`tests/test_session20_gate.py`).
6. **Hash ledger** (`reports/session20_hash_ledger.json`) after the content artifacts were final.

## 4. Verification results

| Check | Result |
|---|---|
| `scripts/session20_gate_verify.py` | **46/46 checks passed** (read-only by construction) |
| `tests/test_session20_gate.py` | **9 passed** |
| Full test suite | **775 passed** (766 before this session's nine new tests) |
| Ledger artifact hashes | 5/5 recompute on disk |
| Ledger evidence-input digests | 18/18 recompute on disk |
| Living documents as found | hashes unchanged (`final_research_verdict.md` `35049392653d…`, `experiment_status_table.md` `fcea126f103c…`) |
| Session-20 repository footprint | untracked additions only, exactly the eight declared files |

## 5. Findings recorded

- **Gate verdict blocked:** S0-3 `not_established` (the conditioning variable is a 16-line
  machine-written summary byte-identical to the `agent.py` string literal; definition-less;
  PD-03 open; G-3/G-4 remediation declared blocking and unimplemented), S0-5 `not_established`
  (structural: revision text is inert; bank membership is bounded by the 127-subset ceiling
  +0.033562 < margin 0.079845; no non-circular explanation-quality ground truth).
- **Preconditions failed:** no model meets the 8/8 reproducibility bar (`local/qwen2.5:3b`
  nondeterministic; `ornith-1.5:9b` 0/3 schema-valid).
- **Historical null recorded:** X1 ≡ C3 (identical banks 10/10 draws); P(real==none) = 0.0 vs
  P(real==distractor) = 0.4 — "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT".
- **Consequence:** the headline question (reproducible improvement in model behavior) is not
  testable on the frozen architecture; the constructible agent-output study is preregistered but
  blocked on DS-1 (guideline source) and DS-2 (model).

## 6. Deliverables and hashes

| File | SHA-256 (short) |
|---|---|
| `scripts/session20_gate_verify.py` | `f18e72445895…` |
| `reports/session20_gate_assessment.md` | `9aeb1d8442d3…` |
| `reports/session20_gate_assessment.json` | `90c940f02ec1…` |
| `experiments/session20_agent_editing/preregistration.md` | `4e02760a851c…` |
| `tests/test_session20_gate.py` | `f8bcc5a56262…` |
| `reports/session20_hash_ledger.json` | bookkeeping (not self-hashed) |
| `reports/session20_execution_report.md` | bookkeeping (this file) |
| `summary20.md` | bookkeeping |

## 7. Final repository state (as left)

`git status --porcelain` shows the eight session files as untracked additions and changes
nothing else; the staged finalization workstream is byte-for-byte as found. No run artifacts were
created in `experiments/session20_agent_editing/` — the only file there is the draft
preregistration.

## 8. Limitations of this session's own record

- The gate assessment adjudicates readiness against frozen artifacts; it makes no claim about
  guideline conditioning itself.
- The structural ceiling and the nondeterminism findings bound this pipeline and this dataset;
  they are not general statements about guideline-conditioned concept curation.
- The preregistration draft is a plan. It has no executed results and must not be cited as if it
  did; the three decision markers gate any future run.
