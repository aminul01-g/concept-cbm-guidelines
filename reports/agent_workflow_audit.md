# Agent Workflow Audit

**Scope.** The LLM-agent concept-curation workflow that produces conditions `C1`–`C4`, traced
from raw inputs through every transformation stage, with the defects that made the v1 contrast
uninterpretable, the repairs applied, and what remains unidentifiable and why.

**Status.** Repaired. The v1 artifacts are preserved unchanged as historical results in
`concepts/historical/` with hashes (`concepts/historical/MANIFEST.json`); the repaired pipeline
writes to `*_v2` paths only.

**Acceptance gate.** See §9. The gate passes on *auditability and provenance*. It does **not**
pass on RQ2 identification, and the report says so rather than declaring victory.

---

## 1. Summary

| # | Finding | Status |
|---|---|---|
| F-A1 | `C2` and `C3` are the same two concepts in the committed v1 run | diagnosed; v1 preserved |
| F-A2 | The v1 "unconstrained" arm was not unconstrained: the candidate list, the instruction and the worked example all carried the guideline | fixed by a new authoring stage |
| F-A3 | The edit-log's `prompt_or_config_hash` is the guideline file's hash, identical on every row | fixed; v2 hashes the prompt |
| F-A4 | No log rows exist for the `C2` arm at all | fixed; both arms log to one schema |
| F-A5 | `concepts/agent_log.jsonl` is stale and describes a different model under a superseded schema | quarantined as historical |
| F-A6 | A schema failure deleted the offending raw response from the cache | fixed; failures are recorded |
| F-A7 | `revise` recorded decisions that never happened (audit F4) | fixed with a real revision path |
| F-A8 | Determinism was implied by `temperature=0` | fixed; measured over repeats, claim gated at ≥8 |
| F-A9 | The v1 `C2` label was wrong about what it measured | fixed; renamed and re-specified |
| F-A10 | Pruning rules, not the agent, determine most of the reported bank | measured; reported, not worked around |

---

## 2. What the data actually is

Every later constraint follows from this, so it is stated first.

`data/Derm7pt/release_v0/meta/meta.csv` has exactly **seven concept columns**, and they are the
**seven-point checklist criteria**: `pigment_network`, `streaks`, `pigmentation`,
`regression_structures`, `dots_and_globules`, `blue_whitish_veil`, `vascular_structures`.
Zero empty cells across 7 × 1011.

**There are no other concept annotations on this dataset.** `reports/annotation_eligibility.md`
§2 confirms all seven are "Available — fully supervised" and none is missing.

The consequence is structural and it bounds every result below:

> A concept bottleneck trains one concept head per concept from ground truth. On Derm7pt the
> only ground truth that exists is the guideline's own criteria. An agent can therefore *name*
> concepts freely, but it cannot *supervise* them. **Every evaluable bank on this dataset is a
> subset of the guideline's criteria**, whatever the agent is told.

This is not a limitation of the implementation. It is a property of the annotation resource.

---

## 3. Trace: how `C1`–`C4` were produced in the committed v1 run

Reproduced by recomputing each prompt and looking up its response in
`concepts/historical/agent_cache_v1.json`.

### C1 — fixed, verified guideline-written bank

| Step | Input | Transformation | Output |
|---|---|---|---|
| Source | `meta.csv` columns | `data.encode_frame` → levels 0/1/2 | 7 concept columns |
| Schema | the seven criteria | `schema.py` `_DERM7PT_SCHEMA` (hand-written) | 7 `ConceptRecord`, all `status="accepted"` |
| Bank | `concept_ids(records)` | **none — no agent call** | all 7 |

`C1` is the concept schema itself. `pipeline.py` assigns `"C1": concept_ids` directly.

### C2 — the v1 "unconstrained" arm

| Stage | What happened | Result |
|---|---|---|
| 2 propose | prompt built with `guideline=None`; prompt sha256 `5afba9c57cb55b73`; cache hit | select = `{dots_and_globules, pigmentation, streaks, pigment_network, regression_structures}` |
| 3 schema validation | `validate_candidates` | 5 accepted, 0 rejected |
| 4 redundancy review | prompt built with `guideline=None` | review over the 5 selected |
| 5 pruning | R1/R2/R3 on train+valid | R2 removed `streaks`, `pigmentation`, `regression_structures` |
| — | | **kept = `{pigment_network, dots_and_globules}`** |

### C3 — the v1 guideline-conditioned arm

| Stage | What happened | Result |
|---|---|---|
| 2 propose | prompt built with the guideline; prompt sha256 `c097461ee11e9f32`; cache hit | select = `{pigment_network, streaks, pigmentation, regression_structures, dots_and_globules}` |
| 3 schema validation | `validate_candidates` | 5 accepted, 0 rejected |
| 4 redundancy review | prompt built with the guideline | review over the 5 selected |
| 5 pruning | R1/R2/R3 | R2 removed `streaks`, `pigmentation`, `regression_structures` |
| — | | **kept = `{pigment_network, dots_and_globules}`** |

### C4 — guideline-conditioned, pruning omitted

`C4 = constrained.proposed` — the stage-2 output, before stage 5:
`{pigment_network, streaks, pigmentation, regression_structures, dots_and_globules}`, 5 concepts.

### The comparison

```
C2 propose ─► {DG, PG, ST, PN, RS}
C3 propose ─► {PN, ST, PG, RS, DG}      ← same set, different order
                     │
              both pruned by R2: ST, PG, RS
                     ▼
C2 = C3 = {PN, DG}
```

**The collapse happened at stage 2, not at stage 5.** Both arms proposed the same five concepts
in a different order; pruning then removed the same three from both. Anyone reading only the
final banks would conclude that pruning caused the collision, and would be wrong about the
cause and right about the consequence.

---

## 4. Why the v1 `C2` was not an unconstrained bank

The v1 prompt for the "unconstrained" arm, in full, is reproduced in
`reports/agent_workflow_audit_prompt_v1.txt`. Three things in it are guideline-derived:

**(i) The candidate list is the guideline.** The seven "Candidate concepts, each annotated in
the dataset" are precisely the seven-point checklist criteria. Withholding the guideline's
*prose* while supplying the guideline's *content* withholds the description of the answer.

**(ii) The instruction still asks for the guideline.** Verbatim, with `guideline=None`:

> Select the concepts that belong in the bank, aiming for the SMALLEST set that still covers
> **the guideline's criteria**.

The model is told no guideline is supplied and then told to cover the guideline.

**(iii) The worked example is the answer key.** The prompt ends with a worked example listing
all seven names as the expected output.

**Verdict: `C2` was a guideline-derived bank with a guideline-derived instruction.** It was not
pruned or annotated into that shape — it was constructed into it. The label was wrong, not the
code, which is why relabelling would not have fixed anything.

---

## 5. The second, independent cause: the backend is nondeterministic

Pre-registration A12 falsified the determinism premise. Measured on this backend
(`local/qwen2.5:3b`, temperature 0, no seed reaching the backend):

- **v1 diagnostic** — 8 identical propose prompts produced **5 distinct outcomes**, including
  two schema failures.
- **v1 sensitivity sweep** — across 10 draws, every guideline variant produced **3–5 distinct
  selections**, bank sizes 1–7; `P(real == none) = 1.00`, `P(real = distractor) = 0.70`,
  `P(real = permuted) = 0.80` (`reports/agent_sensitivity.json`).
- **v2 generation run** (`reports/bank_generation_v2.json`) — over 10 independent draws per
  arm, with the cache bypassed: `C2` 3 distinct outputs, `C3` 3, `C4` 3, `X1` 2, `X2` 4.
  **No arm met the reproducibility bar.** One earlier session did return 10/10 identical
  selections for the editing prompt; the next session, same prompt, same registry, did not.
  The backend's repeat distribution is not stable across sessions either.

So even with a perfectly clean contrast, a single draw per arm cannot separate a guideline
effect from sampling noise. **The v1 result was over-determined**: the arms coincided *because*
the inputs leaked the guideline *and* because the sampler varies more than the treatment does.

`provenance.characterise_nondeterminism` now makes this mechanical: a determinism claim
requires **≥ 8 independent repeats of the identical request with the cache bypassed, all
returning the identical outcome**. Below that the verdict is an observation, and the field
`determinism_claim_permitted` is `false`. Temperature is recorded as a *requested* value and is
never sufficient on its own. `tests/test_agent_provenance.py` asserts exactly this.

---

## 6. Logging defects, and what replaces them

### 6.1 The v1 edit log (`concepts/historical/edits_v1.jsonl`)

| Field | What it claimed | What it held |
|---|---|---|
| `prompt_or_config_hash` | the prompt's hash | `sha256(guidelines/derm7pt_seven_point.md)[:16]` = `4690ba6564bdc4c7` — **identical on all 13 rows** |
| `model_version` | the model version | `ollama:local/qwen2.5:3b` — a tag, not a version; no digest |
| `bank_version` | the bank version | `v1-constrained` on every row |
| `definition` | the concept as decided | the schema's definition — byte-identical on every row for a concept, so it carries no decision information |
| — | — | **no condition field**; no rows exist for `C2` |
| — | — | no seed, no decoding configuration, no input-bank version |
| — | — | nothing links a row to the call that produced it |

Two distinct prompts were used in that run (propose and review) and one hash covers both, so
the field cannot distinguish them. It also cannot distinguish the guideline-conditioned prompt
from the unconditioned one — the exact distinction the experiment turns on.

### 6.2 `concepts/agent_log.jsonl` is stale

It records `ornith-1.5:9b` (an abandoned model) under a superseded `{"keep": [...], "prune":
[...]}` schema from 2026-10-10, while `edits.jsonl` records `local/qwen2.5:3b` under the v1
schema. Neither describes a run whose banks are in `bank_v1.json`. It is preserved as
`concepts/historical/agent_log_v1.jsonl` and is not read by any code path.

### 6.3 Schema failures destroyed their own evidence

`invoke_validated` handled a malformed response by popping its cache entry and rewriting the
cache. The raw response that failed validation was therefore deleted. A stage that needed three
requests to produce a valid partition looked identical to one that needed one.

### 6.4 The v2 edit-log schema

`EDIT_LOG_FIELDS_V2` (`agent.py`), one row per decision:

```
timestamp, condition, decision_id, action, decided_by, concept_id, concept_name,
before, after, reason, criterion_id, source_section, rule_id,
input_bank_version, output_bank_version, model_id, model_version,
prompt_hash, config_hash, seed, proposal_call_id, is_research_artifact
```

Four properties are enforced in `AuditLogV2.add`, not merely documented:

| Rule | Refusal |
|---|---|
| An `agent` decision must name the call that proposed it | `proposal_call_id` required |
| A `revise` row must record a real change | `before != after`, else the row is refused |
| A `human` decision must name its reviewer | checked in `reason` |
| `decided_by ∈ {agent, rule, human}` | anything else is refused |

`provenance.audit_provenance` then re-checks the whole log, including that no agent decision
cites a call absent from `concepts/provenance/calls_v2.jsonl`.

**Agent proposals are separated from accepted research artifacts** by `is_research_artifact`,
which is true only for concepts that entered the final bank. A rejected proposal is a
proposal, and the flag says so.

**Raw responses and validation errors** are stored per call in
`concepts/provenance/calls_v2.jsonl` — prompt SHA-256, prompt length, decoding configuration
and its hash, seed where the backend accepts one, input-bank version, the redacted response,
its SHA-256, the parser's verdict and its specific rejection reason, the attempt number, the
model id, the model version and the model's content digest from `ollama /api/tags`. Secrets are
scrubbed by `provenance.redact` before anything reaches disk; `tests/test_agent_provenance.py`
covers prefixed keys, `AIza…`, `AKIA…`, JWTs, `Bearer`, PEM blocks and `key=value` pairs, and
pins the deliberate non-redaction of the bare word "token" in prose.

---

## 7. The repaired workflow

Two procedures, both declared in `configs/conditions/*.json` and enforced by
`conditions.ConditionSpec`.

### Stage 2A — authoring (unconstrained arms)

The agent receives `UNCONSTRAINED_TASK_DESCRIPTION` and nothing else: no guideline, no
candidate list, no criterion names, no worked example containing concepts. It returns free-form
concepts with descriptions, level sets and rationales. `tests/test_condition_generation.py`
asserts that no schema concept id, concept name, or the words *checklist / criterion /
criteria / score / seven-point* appear in the prompt.

The output budget is a **range** (3–9), not a number: naming the exact count a guideline
happens to contain would hand the arm the answer.

A fixed, predeclared matcher (`schema.CONCEPT_MATCH_ALIASES`, threshold 0.5 Jaccard, longest
alias first, ties by schema order, each concept claimable once) then projects the authored
concepts onto the annotated pool. **Unmatched concepts are rejected with a logged reason and
never force-matched** — widening the matcher until everything matches would be inserting
concepts by hand, which is what the task forbids.

### Stage 2B — editing (guideline-conditioned arms)

The agent receives the conditioning text and the full annotated bank, and returns exactly one
decision per concept: `accept`, `reject`, or `revise` with replacement definition text. This
is what makes `revise` a real action rather than a relabelling.

Three checks run on the edited bank, each rejecting rather than repairing:

| Check | Failure |
|---|---|
| **schema** | `ConceptRecord.validate` — e.g. an empty required field |
| **source reference** | a criterion that is missing or unverified cannot enter the bank |
| **duplicate** | two survivors resolving to the same definition (schema cannot catch this) |
| *no-op revision* | a `revise` identical to the definition in force is recorded as a **proposal** and applied as an accept |

The no-op case is a real one: it fired on this backend, and without it the run aborts on the
`revise` invariant in §6.4 rather than recording a revision that changed nothing.

### Stage 5 — pruning

Unchanged: R1/R2/R3 on train and valid only. `scripts/generate_banks.py` reads the cached
train/valid features under the same cache key `pipeline.run_study` uses, and prints
`test split not read`.

### Determinism and selection

Each agent arm draws **K = 10 times independently, with the cache bypassed** (a shared cache
would turn K draws into K reads of one response, which is the error A12 exists to prevent).
The reported draw is chosen by a rule fixed in advance —
`modal_agent_output_bank_over_valid_draws_ties_to_lowest_draw_index` — and the selection
detail, including every draw's bank, is written into the bank version record.

The rule selects on the **agent's output, before pruning**, because on this dataset R2 removes
four of seven concepts and would otherwise let a deterministic stage choose which of the
agent's draws is reported.

`C3` and `C4` are generated from the **same draws** (shared `arm_group`), so they differ by
pruning and by nothing else — including sampling noise, which separate runs would have
introduced.

---

## 8. Validation failures, and how they surface

| Failure | Where it surfaces |
|---|---|
| Authoring response is not a valid partition of 3–9 concepts | `CallRecord.validation_status` ∈ `json_decode_error, bad_structure, bad_items, missing_name, duplicates, count_out_of_range`; the draw fails; if every draw fails, **the condition is marked `failed`** |
| Edit response is not a strict partition of the bank | `not_a_partition, duplicates, unknown_concept, bad_action, missing_definition`; same handling |
| A concept fails schema validation | `reject` row, `decided_by="rule"`, reason carries the `ValueError` |
| A concept has an unverified criterion | `reject` row, `source_reference_check_failed` |
| Two concepts share a definition | `reject` row, `duplicate_definition_check_failed` |
| Authored concept has no annotated counterpart | `reject` row citing Sec. 6.2, `is_research_artifact=False` |
| No draw produced a valid bank | condition status `failed`; **no substitute bank is used** |

The last row matters. v1 wrote `banks = {name: (bank or concept_ids) ...}`, so an empty result
silently became the full seven-concept bank. That fallback is removed: an unevaluable condition
is reported as unevaluable.

---

## 9. Acceptance gate

The task's gate is: *PASS when every bank has a documented generation history and C2/C3
represent distinct, valid experimental conditions.*

| Criterion | Verdict | Evidence |
|---|---|---|
| Every bank has a documented generation history | **PASS** | `concepts/historical/MANIFEST.json`; `concepts/versions/bank_v2.json` with per-condition lineage; `concepts/provenance/calls_v2.jsonl` (53 calls); `concepts/edits_v2.jsonl` (737 decisions) |
| C2 and C3 have independently defined inputs and decision procedures | **PASS** | `configs/conditions/C2_*.json` vs `C3_*.json`; different code paths (`author_concepts` vs `edit_bank`); asserted in `test_the_prompt_carries_no_guideline_vocabulary` and `test_the_unguided_prompt_never_asks_for_guideline_coverage` |
| C2 and C3 produce distinct banks | **PASS** | `C2` = ∅ (no evaluable bank), `C3` = `{PN, DG, BV}`; agent outputs `{PG}` vs all 7 |
| Differences arise from declared procedures, not from inserted concepts | **PASS** | no concept is added to any bank by hand; `test_an_unmatched_concept_is_never_force_matched`; 66 of 69 authored concepts recorded as unmatched and rejected |
| Every agent action is auditable | **PASS** | `provenance_audit.passed = true` on the committed run; 52 revisions, each with a differing before/after; all five actions exercised except `prune` on the unpruned arm by construction |
| Agent proposals separated from accepted artifacts | **PASS** | `is_research_artifact`; `tests/test_condition_generation.py` |
| Human decisions distinguishable from agent decisions | **PASS** | `decided_by ∈ {agent, rule, human}`; a `human` row is refused without a named reviewer; no reviewer was available and that is recorded |
| Determinism not claimed from `temperature=0` | **PASS** | `characterise_nondeterminism`; no arm met the bar in the committed run (§5) |
| Raw responses and validation errors recorded, secrets excluded | **PASS** | `calls_v2.jsonl`; 3 validation failures (`bad_items` 1, `duplicates` 2) and 3 retries are on record; `test_agent_provenance.py` |
| Explicit validation failures for schema, source-reference and duplicates | **PASS** | §8; `validate_edited_bank` |
| v1 banks and logs preserved | **PASS** | `concepts/historical/` with SHA-256 in `MANIFEST.json`, hash-checked by `test_condition_registry.py` |
| **C2/C3 contrast identifies a guideline effect** | **FAIL** | §10 |

**Overall: PASS on workflow auditability, FAIL on RQ2 identification.** These are different
claims and reporting them as one verdict would be the error this audit exists to prevent.

---

## 10. Why RQ2 is still not identifiable, and what RQ2 should become

The repaired workflow makes `C2` and `C3` genuinely different procedures with different inputs.
That was necessary and is done. It is **not sufficient**, for three measured reasons.

**(1) The `C2`–`C3` contrast confounds the guideline with the procedure.** They differ on
three declared factors — `guideline_supplied`, `generation_mode` and `seed_bank`. `C3` is an
*editing* condition; `C2` is an *authoring* condition. Any difference between their banks is the
joint effect of being given a guideline and being handed a bank to edit. `conditions.contrast`
computes this from the declared factors before any result is read. The two attribution arms
`X1` (edit, no guideline) and `X2` (author, guideline) isolate the guideline within each
procedure; both were run and are reported alongside.

**(2) The unconstrained arm is bounded by the guideline's own criteria.** §2. Even when the
guideline is withheld entirely, the only concepts that can be evaluated are the guideline's.
`C2`'s bank is therefore a subset of `C1` by construction, and "unconstrained" can only mean
"unconstrained in its *selection*", never in its *vocabulary*. No amount of prompt engineering
changes this; only a dataset with annotations outside the checklist would, and none is
available.

**(3) At this model scale the agent's edits are close to identity, and the guideline changes
nothing it acts on.** Measured over 10 draws (`reports/concept_bank_comparison.md` §3, §8.1):

| Contrast | Factors differing | Guideline absent | Guideline present | Equal? |
|---|---|---|---|---|
| `C3` vs `X1` | `guideline_supplied` only | `{PN, ST, PG, RS, DG, BV, VS}` | `{PN, ST, PG, RS, DG, BV, VS}` | **yes** |
| `C3` vs `C2` | `guideline_supplied`, `generation_mode`, `seed_bank` | `{PG}` | all 7 | no |

The single-factor guideline contrast inside the editing arm returns **the same bank with and
without the guideline**, in both the agent output (before pruning) and the pruned bank. The
editing stage accepted the whole seed bank whether or not it could see the guideline. If the
arm barely edits, there is almost no headroom in which a guideline could act.

Meanwhile `C2` and `C3` — which differ in *procedure*, not in the guideline's merits — differ
sharply: the unconstrained authoring arm's evaluable content is a single concept, and R2 prunes
it to nothing. The procedure difference is large; the guideline difference is zero.

### The revised research question

**RQ2 as originally posed** — *does guideline conditioning improve the concept bank?* — is not
answerable on this dataset, because the manipulation cannot be separated from the annotation
vocabulary it is supposed to act on, and because the arm it manipulates is nearly a no-op at
this model scale. Claiming otherwise on the grounds that the code now writes different files
would be precisely the error the acceptance gate warns against.

**RQ2 as revised (RQ2′):**

> **RQ2′.** *Given a dataset whose only concept annotations are a clinical guideline's criteria,
> and an LLM curator whose edit stage is close to identity at the pinned model scale, does
> conditioning the curator on the guideline change what it keeps, relative to an unconditioned
> curator performing the identical procedure?*

This is answerable with what exists, because:

- it holds the procedure fixed and varies only `guideline_supplied` (`X1` vs `C3`, `X2` vs `C2`);
- it is reported as a **distribution over draws**, not a point estimate, because the backend is
  nondeterministic and a single draw cannot support the claim either way;
- its answer is permitted to be "the distributions overlap", which is a finding about this
  pipeline at this scale rather than about guidelines in general.

**The measured answer to RQ2′ in this run is: no detectable effect.** The editing arm returns
the same bank with and without the guideline; the authoring arm's distributions overlap and its
unconstrained member has a single evaluable concept. That is a result about this pipeline at
this model scale, and it is reported as such.

**What would lift the stronger claim**, stated so it is not re-litigated:

1. Annotations outside the seven-point checklist, so the unconstrained arm is not a subset of
   the guideline's criteria. Not available on Derm7pt; would require a new annotation effort.
2. A backend whose repeat distribution is a point mass, so a bank is a property of the
   procedure rather than of the draw.
3. A curator with enough capability that the editing arm is not near-identity, which is what
   gives the manipulation something to act on.

None of the three is available here. The revised question is what this dataset and this
pipeline can actually answer.

---

## 11. Artifacts

| Path | What it is |
|---|---|
| `concepts/historical/` | v1 banks, edit log, agent log and response cache, unchanged, with SHA-256 in `MANIFEST.json` |
| `reports/agent_workflow_audit_prompt_v1.txt` | the v1 "unconstrained" prompt, verbatim — the evidence for F-A2 |
| `configs/conditions/*.json` | versioned C1–C4 plus attribution arms `X1`, `X2`, and `index.json` binding them |
| `concepts/versions/bank_v2.json` | v2 banks, per-condition lineage and selection detail |
| `concepts/provenance/calls_v2.jsonl` | every LLM call: model, prompt hash, config hash, seed, input bank, raw response, validation verdict |
| `concepts/edits_v2.jsonl` | every decision, Appendix B v2 schema |
| `reports/bank_generation_v2.json` | full generation record: draws, match evidence, contrasts, provenance audit |
| `reports/concept_bank_comparison.md` | v1 vs v2 bank comparison, generated by `scripts/compare_banks.py` |
| `src/concept_cbm/provenance.py` | call records, redaction, bank versioning, nondeterminism accounting |
| `src/concept_cbm/conditions.py` | condition specs, factor contrasts, generation driver |
| `tests/test_agent_provenance.py` | redaction, call provenance, determinism claims, log audit |
| `tests/test_condition_generation.py` | schemas, validation failures, decision transitions, bank provenance |
