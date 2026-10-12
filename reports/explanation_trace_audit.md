# Explanation trace audit — O6, RQ5, H5

**Date:** 2026-10-12
**Scope:** `src/concept_cbm/explain.py`; artifacts under `reports/prospective_v1/`
**Artifacts:** `explanation_traces.jsonl` (80), `explanation_trace_audit.json`,
`explanation_trace_coverage.json`, `explanation_examples.json`
**Regenerate:** `.venv/bin/python scripts/regenerate_traces.py`

---

## 1. What this audit did

It took the existing structured explanation record apart and asked, of every value a reader
can see: *what computed this, and can that computation be re-run?* Where the answer was
"nothing", the field was removed. Where a check existed but could not fail, the check was
replaced with one that can.

The headline finding is about the checks, not the traces. **The pre-audit trace harness could
not detect a wrong explanation.** Twelve checks, a reported 20/20 pass rate, and a trace whose
concept levels, confidences, per-concept contributions and guideline citations had all been
altered still passed.

---

## 2. Sample and coverage

| | |
|---|---|
| Traces written | **80 / 80** — the full test split, not a sample |
| Condition | C3, the preregistered bottleneck condition |
| Bank | `pigment_network`, `dots_and_globules`, `blue_whitish_veil` |
| Test split | n = 80 (23 melanoma), after the §5.4 filter and the PD-06 exclusion |
| Class balance in traces | 68 predicted benign, 12 predicted melanoma |
| Concept displays audited | 240 (80 × 3) |
| Consistency checks per trace | **40** (was 12) |
| Narrative checks per trace | **6** |
| Total check instances executed | 80 × 40 + 80 × 6 = **3 680** |

Every case is audited. The previous run audited 20 of 79 traces, so 59 cases were never
examined at all.

---

## 3. Model reproduction — the traces describe the model they name

Before changing the schema, the C3 bottleneck was refitted from the cached features and the
rebuild compared against the stored traces field by field:

```
[traces] model reproduction: 80/80 cases reproduce the stored model outputs exactly
```

Reproduced bit-for-bit at every numeric field: class probability, target-class logit, each
concept's predicted level and confidence, each concept's annotated level, every per-concept
contribution, the contribution total, the post-correction probability, and both target-class
losses. Guideline reference bodies were unchanged.

This matters because it separates two claims that are easy to conflate. The corrected traces
are **the same model's** outputs as the originals; only the presentation was wrong. Had the
rebuild drifted, the originals would not have been traceable to any model and nothing else in
this report would have been worth reading.

The script aborts before writing if reproduction fails, or if any field outside the
documented corrections changes.

---

## 4. Defects found

### 4.1 The checks could not fail — 88.5 % of displayed-field mutations went undetected

A mutation suite was applied to 20 traces: 19 mutation types, one edit each, every one a
change a reader would have been misled by. Both check suites were run over the identical
mutation set against the identical head.

| suite | checks | mutations caught | rate | mutation types missed |
|---|---|---|---|---|
| pre-audit | 12 | 40 / 349 | **11.5 %** | **17 of 19** |
| post-audit | 40 | 349 / 349 | **100 %** | 0 |

Mutation types the pre-audit suite could not detect at all:

- `concepts[].predicted_level`, `.predicted_value`, `.confidence`, `.name`,
  `.annotated_level`, `.agrees_with_annotation`
- `guideline_references[].criterion_name`, `.source_section`, `.score_weight`,
  `.source_verified`
- `contribution_to_logit.per_concept` (swapping two concepts' contributions)
- `correction.probability_after_correction`, `correction.corrections`
- `prediction.class_name` contradicting its own class index
- `limitations` emptied
- `localization` unavailability reason deleted
- the displayed ground-truth diagnosis replaced

The cause is legible in the old code. `check_trace_consistency` read
`trace["prediction"]["probability_of_melanoma"]` and `trace["concepts"]` — the latter only to
call `len()` on it. It never opened a concept entry. `correction_distinguished` tested
`"note" in trace["correction"]`, i.e. that a dictionary had a key. `contribution_keys_match_bank`
compared key *sets*, so swapping two values passed.

Full per-mutation results: `reports/prospective_v1/explanation_trace_coverage.json`.

**This is what "20/20" was worth.** Not that the traces were correct, but that nothing had
looked at them.

> The pre-audit traces were untracked in git and have been overwritten by the regeneration.
> The comparison therefore uses a *reconstruction* of the pre-audit record shape, produced by
> inverting each documented correction and labelled as a reconstruction throughout. The
> 11.5 % figure is a property of the check functions, which are reproduced verbatim in
> `scripts/audit_trace_coverage.py`, not of a recovered artifact. Model reproduction (section 3)
> is what establishes the traces, and that was done against the real stored file first.

### 4.2 Binary concepts were displayed with the wrong vocabulary

`explain.py` applied one global three-level vocabulary — `absent` / `typical_or_regular` /
`atypical_or_irregular` — to every concept. But `blue_whitish_veil` and `regression_structures`
are `absent` / `present` in the schema.

**16 of 240 displayed concept values** in the C3 run said `typical_or_regular` where the
schema defines that level as `present`. A displayed value contradicting its own source
definition — precisely what the acceptance gate forbids.

Fixed by reading `record.allowed_values[level]` instead. The schema vocabulary *is* the
level-indexed vocabulary for both arities, so this is data-driven and total. Out-of-range
levels return a diagnostic `level_N` rather than being misnamed.

A binary concept's head can only ever argmax to a level the data contains, because
`models.predict_concepts` zero-fills unobserved classes; so `level_N` does not occur in real
traces, and a test asserts the behaviour is retained for malformed input.

### 4.3 Three fields were vacuous

| field | why it was vacuous |
|---|---|
| `correction.corrections[].annotated_value_is_correct` | `bool(true_levels[j] == int(true_levels[j]))` — always `True`. Present and `True` for all 78 corrections. It looked like a validation result. |
| `contribution_to_logit.residual` | `abs(logit − total)` is zero by construction: the intercept is split as `bias/n_concepts` across exactly `n_concepts` terms. Displayed as `0.0`, implying verification. |
| `contribution_sums_to_logit` (check) | The same identity, as a check. Could not fail. |

All three removed. The decomposition's exactness is a mathematical property of the linear
head, not a finding; it does not need a field or a check to assert it.

What replaced them: `per_concept_contributions_recompute` (each concept's contribution
recomputed individually) and `contribution_method_declares_intercept_convention` (the method
string must state that the per-concept share of the intercept is an attribution convention,
not identified by the model).

### 4.4 Ground truth was displayed as if it were a model output

`prediction.diagnosis_text` held the `meta.csv` diagnosis column — verified to match it for
**80/80** cases — sitting unlabelled inside the prediction block beside the model's own
probability and logit. `prediction.true_label` was similarly mixed in.

A reader could reasonably take either for something the model produced. They are now in a
separate `ground_truth` block carrying the note *"Dataset annotation, not a model output.
Shown for comparison only."*, with `label`, `label_name` and `diagnosis`, and two checks
(`ground_truth_separate_from_prediction`, `ground_truth_declares_provenance`) that fail if the
separation is undone or the provenance note is stripped.

### 4.5 Localization was a single undifferentiated refusal

The pre-audit field was one `available: False` with a reason string mentioning both lesion and
attribute annotation. That does not implement §6.6's distinction — it asserts it in prose
while presenting one undifferentiated claim.

Now two independent blocks, `lesion_level` and `attribute_level`, each with its own
`available`, `evidence` and `reason`, plus an explicit `distinction_note`. Each is checked
separately; claiming either one fails its own check. See
`reports/localization_evaluation.md`.

---

## 5. What is genuinely sound

Stated plainly, because an audit that finds only faults is not a balanced audit.

**The contribution calculation is correct and appropriate for the trained head.** Both head
families are linear in the flattened concept distribution, so
`c_j = W[:, block_j] · p_j + b/n_concepts` is exact rather than an approximation. Measured on
the C3 head over all 80 test cases: `max |sum(contributions) − logit| = 4.44e-16`, and the
stored `total` agrees to the same bound. `NeuralHead` correctly uses the *difference* of the two
output rows as the binary logit, which is what makes it exact rather than off by an arbitrary
offset.

**Guideline references are real and verified.** All three `criterion_id`s resolve to criteria
present in `configs/guidelines/derm7pt_seven_point.md`, with correct major/minor weights
(2/1/2). `source_verified=True` is backed by a CrossRef exact-identifier lookup of
`10.1001/archderm.134.12.1563` with title, first author and year all agreeing
(`reports/citation_verification.json`).

**Correction results are properly separated from the original prediction.** The intervention
probability lives in its own block, carries the note *"These values are the result of an
intervention and are not the model's original output"*, and is now recomputed from the head
rather than trusted.

**Localization was refused rather than faked** — the correct call, and it was made before this
audit. See the companion report for what remains incomplete.

---

## 6. Narrative layer

Implemented as a **deterministic template renderer** (`explain.render_narrative`). No LLM is
involved, so the renderer has no capacity to introduce a clinical observation.

Every sentence is a template whose only variables are fields of the trace. Two independent
validations (`explain.validate_narrative`):

1. **Re-derivation** — rendering the trace again must reproduce the narrative exactly. Text
   that is neither a stored field value nor a fixed template literal cannot survive this.
2. **Numeric containment** — every number in the prose must already be stored somewhere in
   the trace. This holds the prose to figures the record contains even if re-derivation is
   bypassed.

Adversarial tests confirm an invented clinical observation, an invented probability, and an
invented conclusion are each rejected. 80/80 traces pass all 6 narrative checks.

This **partially reverses locked decision D5** ("no narrative rendering"), which was adopted
because emitting the structured record alone removed the risk of an unsupported prose claim.
That reasoning still holds against an LLM narrative, whose backend is documented as
non-deterministic at temperature 0 (preregistration A12). A deterministic renderer has no such
risk, so D5's premise no longer excludes it. `configs/preregistration.md` §12 and deviation
PD-20 require amendment; **this report does not make that amendment** — see section 8.

Each narrative carries the §6.7 scope note: *"This is a research artifact describing a model's
computation. It is not a clinical recommendation."*

---

## 7. Coverage and limitations

### What the 80/80 now means

Every audited trace is internally consistent with the head and schema that produced it, under
40 recomputation checks and 6 narrative checks, and survives a 349-case mutation suite at 100 %
detection.

### What it does not mean

- **Not clinical accuracy.** Every check compares a trace against the model that made it. A
  confidently wrong model satisfies all 40 checks. "Accurate" and "faithful" are different
  properties; only faithfulness is measured.
- **Not criterion-to-concept semantic validity.** That every displayed concept genuinely maps
  to the criterion it cites is a human judgement. No automated check answers it. The 78 concept
  disagreements in this run are a reminder that the concepts are frequently wrong in level.
- **Not narrative adequacy.** The renderer guarantees the prose says nothing the record does
  not say. It does not guarantee the record says anything worth reading — in case 14 above, a
  melanoma prediction is driven by two concepts the dataset annotates as *absent*.
- **Not byte-reproducibility.** Traces carry `generated_at`; two runs produce equal content and
  different files.
- **One condition.** C3 only. The 68/12 class imbalance means the melanoma side of the trace
  is thin.

### Failure categories observed

None in the regenerated artifacts — 0 check failures, 0 narrative failures. The categories the
audit *instruments* for are in `tests/test_trace_validation.py`, organised by failure mode:
displayed-field mutation, binary-concept vocabulary, missing/absent provenance, uncertain
predictions (near-tie argmax, saturated and collapsed confidence), inconsistent records
(reordered bank, wrong-order truth, cross-case contamination), narrative invention, and
localization refusal.

---

## 8. Open items — not actioned here

1. **D5 amendment.** Implementing a narrative partially reverses a locked decision. The
   preregistration and PD-20 need a written amendment before any RQ5/H5 claim references the
   narrative. Not written here without authorisation.
2. **`reports/annotation_eligibility.md:35`** states the `location` column has *12* body sites.
   `meta.csv` has **9** (`back` 281, `lower limbs` 200, `abdomen` 125, `upper limbs` 122,
   `chest` 100, `head neck` 92, `acral` 62, `buttocks` 21, `genital areas` 8). A factual error,
   flagged rather than silently edited.
3. **`reports/proposal_compliance_audit.md`** grades O6 as Met (line 78), RQ5 as Yes (line 89)
   and H5 as Met (line 99), citing `explain.py:80-157` and "20/20 automated consistency
   checks". All three are now stale — O6 should be Partial with item 4 incomplete, RQ5
   not confirmed, H5 met on its first clause only.
   **This file is a hash-pinned recovered original and was deliberately not edited.** An
   earlier attempt to correct these rows failed `tests/test_doc_references.py::
   test_recovered_reports_match_recorded_hashes`, which is the guard working as designed: a
   recovered audit is a historical record. The divergences are instead recorded in
   `reports/artifact_recovery_log.md` §1.1, the mechanism the log already defines for exactly
   this case. If the compliance verdict is to be restated, that is a new audit, not an edit.
4. **`reports/rq_adjudication.md`** and **`reports/hypothesis_adjudication.md`** cited
   "20/20 automated checks". Both now carry a marked Session 7 supersession note giving the
   11.5 % figure. Both already said the manual accuracy question is unexamined; that verdict
   stands unchanged.
5. **The v1 trace set** (`reports/explanation_traces.jsonl`, 79 traces, 2 concepts) was not
   regenerated: it comes from the superseded case set and every reference in it carries
   `source_verified: false`. It should be marked superseded rather than left alongside.
6. **No manual audit.** The 30-trace stratified manual procedure with inter-rater kappa remains
   unexecuted and still requires a domain reviewer. It is the only route to H5's second clause.

---

## 9. Reproducing this

```bash
.venv/bin/python scripts/regenerate_traces.py        # rebuild, verify, write
.venv/bin/python scripts/audit_trace_coverage.py     # A/B mutation measurement
.venv/bin/python -m pytest tests/test_trace_validation.py -q
```

`regenerate_traces.py` refuses to write if model reproduction fails or if any field outside the
documented corrections changes.