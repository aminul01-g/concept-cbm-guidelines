# Session 20 — Gate Assessment (Blocker Report)

**Verdict: BLOCKED. Do not begin the experiment.** Two of the seven Stage-0 gate items cannot
be established from the repository (S0-3, S0-5), and the environmental precondition for any
agent run (a model verified reproducible 8/8) fails. Per the Session 20 brief's Stage-0 rule,
the session delivered the blocker report and a preregistration draft
(`experiments/session20_agent_editing/preregistration.md`) instead of a run. **No agent call was
made, no edit was generated, no test split was read, and no pre-existing file was modified.**

| | |
|---|---|
| Session | 20 — preregistered guideline-conditioned agent-editing experiment |
| Verdict | **blocked** on S0-3 and S0-5; precondition P0-1 failed |
| Repository state | branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008`, dirty tree (staged finalization workstream elsewhere; untouched) |
| Machine-readable mirror | `reports/session20_gate_assessment.json` (`session20_gate_assessment/v1`) |
| Execution counters | agent calls 0 · edits generated 0 · test reads 0 · harvest started false |

---

## 1. Stage-0 gate matrix

The seven questions the brief requires before any edit is generated, each re-derived from frozen
artifacts (not from narrative documents):

| ID | Gate question | Status | Evidence |
|---|---|---|---|
| S0-1 | What may the agent edit? | `established` | `src/concept_cbm/agent.py` `edit_bank`: one decision per concept over the seven annotated concepts (`accept` / `reject` / `revise` with replacement definition text). Prompt: "allowed levels are fixed by the dataset annotation and must NOT change". |
| S0-2 | What counts as a valid edit? | `established` | `agent.parse_edits` (strict partition; malformed responses refused) + `agent.validate_edited_bank` (schema check, source-reference check, duplicate-definition check, no-op revision downgrade). Rejection, not repair. |
| S0-3 | Authoritative guideline source? | `not_established` | `configs/guidelines/derm7pt_seven_point.md` is byte-identical to `agent.GUIDELINE_TEXT.strip() + "\n"` (SHA-256 `4690ba6564bdc4c7f101d05cb3cf459b1dba7c0dc681152fc47628760e4945d8`; MD5 `c4a9c272a1506aa5`): a 16-line machine-written summary, names only, stale `CITATION UNVERIFIED` marker. `load_guideline` *writes* it. PD-03 OPEN; G-3/G-4 remediation ("yes for any external claim about the independent variable") unimplemented (`reports/guideline_provenance_audit.md`, `reports/protocol_deviation_register.md`). |
| S0-4 | What is held fixed? | `established` | Frozen encoder and features, primary splits 374/80/80 (`data/manifests/primary_splits.csv`), seven-column schema, pre-declared pruning rules R1–R3, the evaluation pipeline, and the committed checkpoints under `experiments/prospective_v2/`. |
| S0-5 | Primary endpoint for improvement? | `not_established` | Structural: definition revisions are inert (no model/metric consumes definition text; `src/concept_cbm/pipeline.py` has no `revisions`/`definition` path; `conditions.py` logs revision text only; `concepts/versions/bank_v2.json` stores ID lists). Bank membership maps onto 127 non-empty subsets: best gain **+0.033562** < resolvable margin **0.079845** at n = 80 → `ceiling_below_resolution: true` (`reports/encoder_diagnostic.json`). No non-circular explanation-quality ground truth exists (no human review; LLM-scored definitions would be circular). |
| S0-6 | Baselines isolating guideline conditioning? | `established_with_limit` | Declared one-factor arms exist: X1 vs C3 (guideline on/off within the edit procedure), distractor/permuted/criteria-only perturbations (`agent.build_perturbation_variants`; `reports/agent_sensitivity.md`). Limit: measured null — X1 and C3 pruned to identical banks 10/10 draws (`reports/concept_bank_comparison.md`, `reports/agent_workflow_audit.md`); v1: P(real==none) = 0.0, P(real==distractor) = 0.4, P(real==permuted) = 0.1; "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT". The committed edit log `concepts/edits_v2.jsonl` holds 737 decision rows; `reports/bank_generation_v2.json` records **53 calls / 737 decisions / 6 banks** with the provenance audit passed. |
| S0-7 | Test-leakage prevention? | `established` | Mechanism: agent stages accept no test path; E3 precedent `test_read_count = 1` under an explicit freeze (`experiments/session17_e3/hash_ledger.json`). Session-20 budget: **0 test reads** — the registered endpoint is agent-output only. |

Status tally: `established` 4 (S0-1, S0-2, S0-4, S0-7) · `established_with_limit` 1 (S0-6) ·
`not_established` 2 (S0-3, S0-5).

## 2. Environmental preconditions

| ID | Precondition | Status | Evidence |
|---|---|---|---|
| P0-1 | A model whose proposal/edit stage is verified reproducible — 8/8 identical outputs on repeated identical prompts (`configs/preregistration_v2.md` §9.3-1) | failed | Pinned `local/qwen2.5:3b`: 8 identical propose prompts produced five distinct outcomes (v1 diagnostic); committed v2 draws show 2–4 distinct outcomes per condition with `determinism_claim_permitted: false` for **all six** conditions (`reports/bank_generation_v2.json`). |
| P0-2 | A schema-valid alternative backend | failed | `ornith-1.5:9b` returned schema-valid partitions 0/3 and timed out on every attempt (`reports/research_recovery_baseline.md`, `reports/reproducibility.md`); the hosted endpoint was declined for this study and no key is present. |

## 3. Why the primary endpoint cannot be run on the frozen architecture

The Session 20 question includes "measurable, reproducible improvements in … model behavior".
Three facts, each re-derivable from disk, close that endpoint:

1. **Edits cannot reach the model.** The edit actions are `accept`/`reject`/`revise`; a revision
   replaces definition *text*. The trained pipeline consumes annotated levels and bank concept
   IDs; nowhere does it read definition text. Revisions are logged (with differing before/after
   enforced) as research record only.
2. **Membership is inside a resolution ceiling.** The encoder diagnostic enumerated all 127
   non-empty subsets of the seven concepts: the best possible subset change gains +0.033562,
   below the resolvable margin 0.079845 at the frozen n = 80 test split. Any bank any agent can
   produce by removing/reordering annotated concepts is bounded by this ceiling.
3. **No alternative ground truth exists.** Explanation quality cannot be scored without either a
   human-validation study or an LLM judge; the latter would score text against criteria that the
   guideline file itself does not contain (names only), and would be circular.

The preregistration therefore registers H20-0 as NOT TESTABLE and defines an agent-output
endpoint only (edit-decision distributions across guideline variants with K ≥ 10 draws), which
is the constructible study — itself gated on DS-1 (guideline source) and DS-2 (model).

## 4. What was NOT done (and why)

- **No edits generated, no agent calls, no list of candidate edits.** Stage 0 fails, and the
  brief is explicit: stop before the experiment.
- **No test reads.** `test_read_count = 0`; nothing in this session needs a test quantity.
- **No file overwritten, no git mutation.** HEAD `21d444e5`, branch `main`, staged finalization
  edits byte-for-byte as found (hashes in `reports/session20_hash_ledger.json`).

## 5. Decisions required to unblock (DS register)

| ID | Decision | Consequence of the current default |
|---|---|---|
| DS-1 | Guideline source: (A) supply/approve a citable source and commission a transcribed, hashed structured extract plus a `load_guideline` read-path change; (B) accept the committed summary with claims explicitly scoped and G-3/G-4 kept open; (C) leave unresolved | C is the current default: conditioning claims remain blocked; PD-03/PD-05 stand |
| DS-2 | Model: find/approve a backend passing the 8/8 determinism screen, or explicitly authorize a distributional-only study under a failing model | No harvest starts |
| DS-3 | Execution authorization and budget (K, per-variant retry ceiling; see preregistration §12) | No calls are spent |

## 6. What would change the verdict

1. DS-1-A or DS-1-B, plus DS-2, plus DS-3 → the preregistered distributional study (§2–§14 of
   the preregistration) becomes executable; H20-1..4 become reportable; H20-0 remains NOT
   TESTABLE until the architecture or dataset changes.
2. A new encoder/representation that raises the resolvable margin above the subset ceiling →
   H20-0 could become testable (different study; the ceiling is a property of the frozen
   architecture, not of the agent).
3. Independent human validation of definition quality → an explanation-quality endpoint could
   exist; still not a model-behavior claim.

## 7. Verification

Every figure in this report is re-derived read-only by `scripts/session20_gate_verify.py`
(exit non-zero on any mismatch; write-free by construction) and pinned by
`tests/test_session20_gate.py`. Artifact hashes: `reports/session20_hash_ledger.json`.
Execution record: `reports/session20_execution_report.md`.
