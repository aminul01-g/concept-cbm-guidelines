# Session 20 — Preregistration (DRAFT, NOT EXECUTED): Preregistered Guideline-Conditioned Agent-Editing Experiment

**Status: DRAFT — NOT EXECUTED. The Stage-0 gate failed on 2 of 7 items (S0-3 and S0-5);
one environmental precondition (verified reproducible model) also fails. Per the Session 20
brief, no experiment was started. This document is the preregistration draft required in that
case: it is complete enough to bind a future run, but its unresolved decisions are marked
`DECISION REQUIRED` and no agent edit, draw, or test read was produced under it.**

| | |
|---|---|
| Session | 20 |
| Created | 2026-10-18 |
| Repository state | branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008`, dirty tree (staged finalization workstream elsewhere; untouched) |
| Gate assessment | `reports/session20_gate_assessment.md` and `reports/session20_gate_assessment.json` |
| Prior audit | `reports/session19_methodology_contribution_audit.md` (read-only) |
| Executions under this document | **none** (zero agent calls, zero edits generated, zero test reads) |

---

## 1. Research question and falsifiable hypotheses

### 1.1 Question

Does conditioning a concept-editing agent on an explicit, versioned domain guideline change the
concept banks it produces — in a way that is separable from sampling noise, prompt shape, and the
agent's own priors — and, separately, does the resulting bank improve model behavior under the
frozen evaluation architecture?

### 1.2 Hypotheses

| ID | Hypothesis | Status |
|---|---|---|
| **H20-0** | Guideline-conditioned agent editing produces a measurable improvement in model behavior (downstream AUROC / concept accuracy) over the unconditioned editing arm | **NOT TESTABLE on the frozen architecture — see §1.3** |
| **H20-1** | The distribution of edit decisions under the real guideline differs from the no-guideline variant | Testable **only if** DS-1 and DS-2 are resolved (§6, §13) |
| **H20-2** | The distribution under the real guideline differs from a same-shape distractor guideline of identical structure about a different clinical task (content, not shape) | Same conditionality |
| **H20-3** | The distribution under the real guideline differs from its own rotated/permuted variant (content, not item order) | Same conditionality |
| **H20-4** | Within-variant spread is small enough that any H20-1..3 separation exceeds it (the §9.3-4 honesty gate) | Same conditionality |

Historical prior (v1 diagnostic, `reports/agent_sensitivity.md`, `reports/agent_sensitivity.json`):
with `local/qwen2.5:3b` at temperature 0, P(real == none) = 0.0 but P(real == distractor) = 0.4,
P(real == permuted) = 0.1; conclusion "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT";
`deterministic: false`; H2 NOT IDENTIFIABLE. H20-1..4 restate the §9.3 lift conditions for a v2
run; the prior is a reason to expect a null on H20-2..4, not a license to skip them.

### 1.3 H20-0 is not testable — structural reason (registered)

Two independent structural facts already on disk close the model-behavior endpoint:

1. **Definition revisions are inert.** The edit stage's `revise` action replaces definition
   *text*. No model or metric consumes definition text: the evaluation pipeline
   (`src/concept_cbm/pipeline.py`) trains on annotated levels and bank concept IDs only; it
   contains no `revisions`/`definition` consumption path, while `src/concept_cbm/conditions.py`
   logs revision text as a research record. `concepts/versions/bank_v2.json` stores banks as
   concept-ID lists. Only bank *membership* can move model behavior.
2. **Bank membership cannot move it beyond resolution.** All 127 non-empty subsets of the seven
   annotated concepts were enumerated (`reports/encoder_diagnostic.json`): the best subset gain
   over the shipped pruned bank is **+0.033562**, below the resolvable margin **0.079845** at
   n = 80 test cases (`ceiling_below_resolution: true`). Any edit procedure whose output is a
   subset of the seven concepts is inside this ceiling.

Consequently, no run under this document may claim a model-behavior improvement, and H20-0 stays
NOT TESTABLE unless the evaluation architecture or dataset changes (a different study).
The conditional study in §2–§13 therefore has an **agent-output endpoint only** (edit-decision
distributions), and every report must say so.

---

## 2. Experimental unit and sample-size rationale

- **Unit:** one *draw* — one complete invocation of the edit stage over the seven annotated
  concepts under one guideline variant, returning a full decision set (accept / revise / reject
  per concept) and a schema status.
- **Draws per variant:** K = 10 minimum, per `configs/preregistration_v2.md` §9.3-2 ("K ≥ 10
  draws per variant, reporting the full distribution of selections **and** of schema-validation
  statuses").
- **Rationale:** the pinned backend is nondeterministic at temperature 0 (see §5). A single draw
  per variant cannot separate a guideline effect from sampling noise; this was the v1 lesson
  (A11 withdrawn after A12). With K = 10 independent draws and paired-by-index comparison, the
  exact floor of a one-sided sign/wilcoxon-style test is 2 × 0.5^10 = 0.001953125; the study
  registers against that floor, not against an asymptotic approximation.
- **Budget:** K × variants × 1 edit-stage call per draw, with a pre-declared retry ceiling
  (§12). No multivariate search over K after seeing results.

## 3. Data splits and permitted access

- **Permitted:** the frozen train (374) and validation (80) splits
  (`data/manifests/primary_splits.csv`) for any deterministic preprocessing; annotated concept
  levels; schema files; frozen features and checkpoints for reference only.
- **Prohibited:** any read of the frozen test split (80 cases) or its labels at any stage of this
  experiment, including in exploratory code. **Target and budget: `test_read_count = 0`.**
  The endpoint is agent-output; no test-set quantity is required to compute it.
- **Leakage definition:** an edit decision that is computed from, or its acceptance criterion
  tuned against, any test-split quantity. The mechanical guard: no test path is opened; the
  ledger records the read count.

## 4. Guideline source, version, scope, extraction process — `DECISION REQUIRED` (DS-1)

**Current on-disk state (verified):** `configs/guidelines/derm7pt_seven_point.md` is
byte-identical to `agent.GUIDELINE_TEXT.strip() + "\n"` (SHA-256
`4690ba6564bdc4c7f101d05cb3cf459b1dba7c0dc681152fc47628760e4945d8`, MD5 `c4a9c272a1506aa5`);
it is a **16-line machine-written summary**, contains criterion **names only** — no published
definitions — and carries the stale string `CITATION UNVERIFIED`. `agent.load_guideline`
*writes* the file from the code literal on every run, so hand edits are silently reverted
(PD-03, found Session 2, status OPEN; `reports/guideline_provenance_audit.md`). The remediation
(G-3/G-4) — promote the file to a structured extract with per-criterion published name,
major/minor, points, published definition, dataset column, observed vocabulary, and operational
definition with provenance (`guideline` vs `dataset-derived`); make it the single source of truth
that `load_guideline` reads rather than writes — is declared **"yes for any external claim about
the independent variable"** and is **unimplemented**.

**Therefore the conditioning variable cannot be registered as authoritative.** Options:

- **DS-1-A (unblock for a documented run):** a citable source is supplied/approved by the
  researcher; a structured extract is **transcribed** from it (quotes, never LLM-fabricated),
  each field mapped to the source, hashed and committed as a read-only file; `load_guideline`
  must be changed to read it (code change, separate review).
- **DS-1-B (scoped run):** the committed summary is used as the declared independent variable,
  with every report stating "the conditioning text is a disclosed 16-line machine-written
  summary, not a clinical guideline"; conditioning claims remain scoped, G-3/G-4 stay open.
- **DS-1-C (current default):** unresolved — **the conditioning experiment cannot be
  executed**, and H20-1..4 remain unregistered as runnable.

**Registered under the current default: DS-1-C. No conditioning claim is permitted.**

## 5. Agent, model, prompt, sampling, context

- **Model:** `DECISION REQUIRED` (DS-2). Candidates and measured facts:

| Candidate | Measured behavior | Meets §9.3-1 (8/8 identical)? |
|---|---|---|
| `local/qwen2.5:3b` (pinned) | schema-valid 3/3 selection probes at ~5 s/call (`reports/reproducibility.md`); nondeterministic at temperature 0: 8 identical prompts produced five distinct outcomes; committed v2 draws: 2–4 distinct outcomes per condition, `determinism_claim_permitted: false` for all six conditions | **No** |
| `ornith-1.5:9b` | 0/3 schema-valid, timed out every attempt (2026-10-10) | No (fails earlier: validity) |
| hosted endpoint | declined for this study (not free/pinned/deterministic); no key present | n/a |

- **Prompt/context:** the committed v2 edit-stage prompt (hash pinned at run time), bank
  context = the seven annotated concepts with their operational definitions from
  `concepts/schema/concept_schema_v1.0.0.json`, the variant guideline text, and the fixed
  response schema. No chain-of-thought harvesting; raw response text recorded.
- **Sampling:** temperature 0 **as a requested value only** — recorded as a request, never as a
  determinism guarantee. Each draw bypasses the committed `concepts/agent_cache.json`; a
  session-local raw-response record replaces it (`experiments/session20_agent_editing/`).
- **Screen (registered):** before the harvest, run 8 identical edit-stage prompts; record the
  outcome distribution; `determinism_claim_permitted` is true only on 8/8 identical. The screen
  outcome is recorded regardless and does **not** authorize stopping at K = 8 for the harvest.

## 6. Allowed and prohibited edits

**Allowed (exactly the v2 edit procedure, `src/concept_cbm/agent.py:1613`):** one decision per
concept over the seven annotated concepts — `accept`, `reject`, or `revise` with replacement
definition text; definitions may be rewritten; membership of the output bank may shrink.
Levels, criterion IDs, and the annotated level columns are fixed and must not change
(`edit_bank` prompt: "allowed levels are fixed by the dataset annotation and must NOT change").

**Prohibited:** adding concepts not annotated in the dataset (schema rejects unmatched names);
changing concept levels or criterion IDs; editing any file outside
`experiments/session20_agent_editing/`; reading the test split; hand-inserting, hand-removing,
or force-matching any concept; using outcome-dependent selection of draws.

**Validity (reused mechanically, no repair):** `parse_edits` (strict partition, malformed
responses refused) and `validate_edited_bank` (schema, source-reference, duplicate-definition,
no-op-revision downgrade). An invalid response is a recorded outcome, never silently repaired.

## 7. Baselines and controls

Declared variants, one factor each relative to `real-edit`:

| Arm | Guideline text | Purpose |
|---|---|---|
| `real` | the DS-1 registered conditioning text | treatment |
| `none` | empty/no guideline | "does any guideline change the bank?" |
| `distractor` | same-shape checklist about a different clinical task (the committed `DISTRACTOR_GUIDELINE`) | content vs shape |
| `permuted` | real checklist items rotated/permuted | content vs order |
| `criteria_only` | names-only list, no structure | minimal-input control |

Reference point (not an arm of this study): the unedited fixed bank (`concepts/versions/bank_v2.json`,
C1) and the historical X1-vs-C3 null: identical banks 10/10 draws
(`reports/agent_workflow_audit.md`, `reports/concept_bank_comparison.md`) — the empirical reason a
distributional design replaces the single-draw contrast.

## 8. Primary and secondary endpoints

- **Primary (agent output):** the per-variant distribution of edit decisions — the
  decision-vector multiset over K draws, with (a) schema status per draw, (b) acceptance/revision
  counts, (c) the induced output bank per draw.
- **Secondary (agent output):** revision-text change rate (revisions must differ from the text
  in force), rejection reasons, and within-variant entropy of decision vectors.
- **Explicitly not an endpoint:** model behavior (H20-0, §1.3); any clinical-validity, safety, or
  accuracy claim about the definitions; any claim about guidelines in general.
- **Derived, descriptive only:** the pruned bank under the pre-declared rules R1–R3, reported
  with its pre-existing AUROC context from `reports/prospective_v2/results_test.csv` as a
  *historical* comparator — computed without reading the test split.

## 9. Scoring, uncertainty, pre-specified tests

Pre-specified, in this order (no other primary test may be added post hoc):

1. `P(real == none)` — paired by draw index (agreement = identical decision set at the same
   index), exact.
2. `P(real == distractor)` — same machinery.
3. `P(real == permuted)` — same machinery.
4. Within-variant entropy of decision distributions; variance ratio between arms.
5. H20-4 gate: a separation counts only if it exceeds the within-variant spread (no overlap of
   the relevant distributions). If not, the registered conclusion is "sampling noise dominates
   at this model scale" — a stronger finding than "the banks coincided" (§9.3-4).

Uncertainty: exact permutation/sign floors for K = 10 (floor 0.001953125 one-sided); bootstrap
only as a descriptive supplement, never as the primary test. No p-value smoothing; report raw
distributions.

## 10. Handling of failed, invalid, and rejected edits

- Schema-invalid draws are **outcomes**, recorded with their raw response; they are not replaced
  and do not change K (the §9.3-2 requirement: report the schema-status distribution).
- `reject` decisions are recorded with reason and validation stage; no hand repair.
- A revision identical to the definition in force is downgraded to accept
  (`no_op_revisions` machinery) and reported as such.
- If a variant cannot reach K = 10 valid draws within the retry ceiling (§12), the run stops
  futility-reporting; no imputation.

## 11. Multiplicity policy

One primary family: tests 1–3 above, within the agent-output endpoint. Holm–Bonferroni across
the three, α = 0.05 family-wise. Secondary endpoints are descriptive; any inferential use is
exploratory and labelled. H20-0 is not in any family (not testable).

## 12. Stopping rules and futility

- **Before harvest:** the DS-2 model screen must produce a recorded outcome. If no candidate
  meets 8/8, the harvest may still run **only** as a distributional study (H20-1..4), explicitly
  not lifting the §9.2 binding label.
- **During harvest:** per-variant retry ceiling = 2 × K attempts to reach K valid draws; if
  fewer, stop that variant, report the schema-failure rate, and keep no partial inferential
  claim.
- **Futility:** if within-variant spread swallows every between-variant difference (H20-4
  false), the registered conclusion is "not separable at this scale", published as such.
- **No peeking:** no variant may be dropped, K changed, or tests swapped after the first
  harvested draw.

## 13. Reproducibility, hashing, artifact namespace

- **Namespace:** everything written under `experiments/session20_agent_editing/` only. The
  Session 17 E3 conventions are the template (`experiments/session17_e3/hash_ledger.json`):
  immutable per-draw records, hash ledger, protocol hash pinned.
- **Per-draw artifacts:** one JSONL row per draw per variant: model ID and digest, prompt hash,
  variant ID, guideline digest, raw response, parse verdict, decision set, validation detail,
  timestamp. Rows are append-once; a re-run writes new files, never overwrites.
- **Cache isolation:** `concepts/agent_cache.json` and `concepts/sensitivity_cache.json` are
  neither read nor written (the v2 sensitivity script's isolation rule).
- **Scripts:** a new driver `scripts/session20_agent_editing.py` (to be written only if
  authorized) reuses `agent.edit_bank` / `agent.build_perturbation_variants`; it must not reuse
  `scripts/generate_banks.py` (which writes fixed committed paths including
  `concepts/versions/bank_v2.json` and `configs/guidelines/derm7pt_seven_point.md`).
- **Ledger:** SHA-256 of protocol, script, inputs, and every artifact; git HEAD and branch
  recorded; living-document as-found hashes recorded.
- **Test reads:** instrument and report `test_read_count`; target 0 (no test quantity in the
  endpoint).

## 14. Prohibition on test-driven tuning

No result of this experiment may be used to modify its own design after the first harvested
draw. Any change — prompt, variant, K, tests, thresholds — is a protocol deviation, recorded in
`reports/protocol_deviation_register.md` with a new PD id, and the run is reported under both
the original and the amended registration. The test split stays unread for the entire
experiment (`test_read_count = 0`); the hypothesis register starts and ends at §1.

---

## Appendix A — Stage-0 gate status (from `reports/session20_gate_assessment.md`)

| Item | Status |
|---|---|
| S0-1 allowed edits | established |
| S0-2 valid edit | established |
| S0-3 authoritative guideline source | **NOT ESTABLISHED (PD-03)** |
| S0-4 held fixed | established |
| S0-5 primary endpoint | **NOT ESTABLISHED (structural, §1.3)** |
| S0-6 baselines | established with limit (X1 ≡ C3 historically) |
| S0-7 test-leakage prevention | established (mechanism); budget 0 reads |

## Appendix B — Decisions required to make this document executable

| ID | Decision | Blocks |
|---|---|---|
| DS-1 | guideline source (A/B/C options in §4) | §4 registration, H20-1..4 runnability |
| DS-2 | model meeting the 8/8 screen (or explicit authorization of a distributional-only run under a failing model) | §5, execution |
| DS-3 | execution authorization and call budget (K, retry ceiling) | any run |

## Appendix C — Cross-references

- Gate and blockers: `reports/session20_gate_assessment.md`, `reports/session20_gate_assessment.json`
- Prior audit and H2 label: `reports/session19_methodology_contribution_audit.md`,
  `configs/preregistration_v2.md` §9.1–§9.3
- Provenance/open deviations: `reports/guideline_provenance_audit.md`,
  `reports/protocol_deviation_register.md` PD-03, PD-05
- Historical null and diagnostics: `reports/agent_sensitivity.md`,
  `reports/agent_workflow_audit.md`, `reports/concept_bank_comparison.md`
- Structural ceiling: `reports/encoder_diagnostic.json`
