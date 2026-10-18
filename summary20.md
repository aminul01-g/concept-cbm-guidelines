# Summary 20 — Gate Assessment and Preregistration Draft (Session 20)

**Session outcome: the experiment was not started — the Stage-0 gate failed on 2 of 7 items and
the reproducibility precondition failed.** The brief's failing-gate rule was followed exactly: a
blocker report, a machine-readable gate assessment, and a preregistration draft that registers
what a future run would require. **No agent call was made, no edit was generated, the test split
was not read (`test_read_count = 0`), and no pre-existing file was touched.** HEAD
`21d444e53e61efef712be9ecb38cc0cb3335c008` and branch `main` are unchanged; no commit, amend,
tag, branch, reset, stash, or revert was performed. The two living documents
(`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) remain staged
mid-edit under the finalization workstream — byte-for-byte as found, hashes pinned in the
ledger. Additions only.

## Source artifacts for this summary

| File | Role | SHA-256 (short) |
|---|---|---|
| `reports/session20_execution_report.md` | Full execution record (order of work, constraints, verification table, hashes) | bookkeeping |
| `reports/session20_gate_assessment.json` | Machine-readable mirror, schema `session20_gate_assessment/v1` | `90c940f02ec1…` |
| `reports/session20_gate_assessment.md` | Blocker report — the verdict, gate matrix, and why the endpoint is closed | `9aeb1d8442d3…` |
| `reports/session20_hash_ledger.json` | Ledger, schema `session20_hash_ledger/v1` — artifact/evidence/living-doc hashes | bookkeeping |
| this `summary20.md` | Narrative summary (bookkeeping; same convention as `summary17.md`–`summary19.md`) | — |

## The gate verdict (from the blocker report and its JSON mirror)

| ID | Gate question | Status |
|---|---|---|
| S0-1 | What may the agent edit | `established` |
| S0-2 | What counts as a valid edit | `established` |
| **S0-3** | **Authoritative guideline source** | **`not_established` — the conditioning variable is a 16-line machine-written summary (names only), byte-identical to the `agent.py` string literal (SHA-256 `4690ba65…`, MD5 `c4a9c272a1506aa5`); `load_guideline` writes rather than reads it; PD-03 open; G-3/G-4 remediation blocking and unimplemented** |
| S0-4 | What is held fixed | `established` |
| **S0-5** | **Primary endpoint** | **`not_established` — structural: revision text is inert; bank membership is bounded by the 127-subset ceiling +0.033562 < margin 0.079845 at n = 80; no non-circular explanation-quality ground truth** |
| S0-6 | Baselines isolating guideline conditioning | `established_with_limit` — arms exist; historical null (X1 ≡ C3, 10/10 draws; P(real==none) = 0.0 vs P(real==distractor) = 0.4; 53 calls / 737 decisions / 6 banks exported) |
| S0-7 | Test-leakage prevention | `established` — mechanism only; budget 0 test reads |

Status tally: **4 established · 1 established_with_limit · 2 not_established.**

Preconditions: **P0-1 failed** (`local/qwen2.5:3b` — 8 identical prompts gave five distinct
outcomes; `determinism_claim_permitted: false` for all six committed conditions), **P0-2 failed**
(`ornith-1.5:9b` 0/3 schema-valid and timed out; hosted endpoint declined, no key). Execution
counters, as recorded in the JSON mirror: agent calls 0 · edits generated 0 · harvest started
false · test reads 0 · files modified 0 · git mutations 0.

## The preregistration draft (the other content artifact)

`experiments/session20_agent_editing/preregistration.md` — `4e02760a851c…` — **DRAFT, NOT
EXECUTED**: all 14 required sections; H20-0 registered **NOT TESTABLE** with its structural
reason; H20-1..H20-4 registered conditionally; exact K = 10 test floors; `DECISION REQUIRED`
markers on the guideline source (DS-1); session-20 namespace and hashing plan; zero-test-read
budget. The session directory holds only this file — no run artifacts exist.

## Supporting files and verification

| File | Role | SHA-256 (short) |
|---|---|---|
| `scripts/session20_gate_verify.py` | Read-only 46-check re-derivation, groups A–G | `f18e72445895…` |
| `tests/test_session20_gate.py` | Pins verifier, gate md/json, preregistration structure, additions-only footprint, ledger integrity | `f8bcc5a56262…` |

| Check | Result |
|---|---|
| `scripts/session20_gate_verify.py` | **46/46 checks passed** (read-only by construction) |
| `tests/test_session20_gate.py` | **9 passed** |
| Full test suite | **775 passed** (766 before this session's nine new tests) |
| Ledger artifact hashes | 5/5 recompute on disk |
| Ledger evidence-input digests | 18/18 recompute on disk |
| Living documents as found | hashes unchanged (`final_research_verdict.md` `35049392653d…`, `experiment_status_table.md` `fcea126f103c…`) |
| Session-20 repository footprint | untracked additions only, exactly the eight declared files |

## Headline findings

- **The gate stopped the experiment before any edit existed.** Two items cannot be established
  from the repository: the conditioning variable is not an authoritative clinical document
  (PD-03), and no model-behavior endpoint can resolve a bank-membership or definition change
  (structural non-identifiability, +0.033562 < 0.079845).
- **H20-0 is registered NOT TESTABLE on the frozen architecture**, for both reasons at once:
  definition revisions are inert, and membership edits live inside the enumeration ceiling.
- **The constructible study is preregistered but deliberately unexecuted**: distributional
  edit decisions across real / none / distractor / permuted / criteria-only variants, K ≥ 10
  draws, exact paired tests, zero test reads — blocked on DS-1 (guideline source, default C:
  unresolved) and DS-2 (a model meeting the 8/8 bar); DS-3 (execution authorization and budget)
  not requested.
- **Nothing was manufactured:** no substitute endpoint, no proxy metric, no run under a failing
  model to "see what happens".

## Next actions

1. **If the experiment is to proceed:** resolve DS-1 (approve a citable guideline source or
   accept the scoped-summary option) and DS-2 (obtain a model passing the 8/8 screen), then
   execute the preregistration as written; H20-0 remains untestable regardless.
2. **If the paper is the goal:** use the claim guidance in
   `reports/session19_methodology_contribution_audit.md`; the conditioning-contribution section
   stays bounded by PD-03/PD-05 until DS-1/DS-2 are resolved.
3. **Do not** run the experiment under the current backend and cite it as a conditioning test;
   the v1 diagnostic already bounds that claim (sampling noise dominates).
