# Experiment Status Table

**Generated:** 2026-10-12T23:46:50 · **Session:** 8 · **Config:** `prospective_v2`

Status is derived, not asserted: an item is `complete` only when its artifact exists. Definitions: **complete** = artifact produced by a stage that succeeded in the run ledger; **partial** = a weaker form is available and the limitation is stated; **not executed** = declared in the protocol with no artifact; **unavailable** = the design cannot produce it, with the reason; **not identifiable** = measured as a structural limit.

## 1. Objectives (proposal §2.2)

> **Corrected — Session 9 (2026-10-13).** This table's objective numbering **did not match the
> proposal's**. It used a seven-item scheme of its own — "bank curated by agent", "bottleneck
> models trained", "comparison against fixed and unconstrained", "intervention faithfulness",
> "guideline coverage per bank", "traces", "pipeline" — while citing proposal §2.2 as its source.
> The proposal's §2.2 objectives are: **O1** schema, **O2** logged agent workflow, **O3** train
> comparable CBMs, **O4** evaluate using only available annotations, **O5** faithfulness via
> masking and correction vs matched random controls, **O6** explanation trace, **O7** release
> artifacts. The numbering below now follows the proposal. See
> `reports/deviation_and_limitation_register.md` PD-47.
>
> The renumbering mattered: under the old table "**O5** — guideline coverage per bank: complete"
> read as a claim about the proposal's O5, which is the faithfulness objective and carries a very
> different status. Coverage per bank is not one of the proposal's seven objectives; it is part of
> RQ2.

| objective (proposal §2.2) | artifact | status |
|---|---|---|
| **O1** — structured, guideline-referenced concept schema | `src/concept_cbm/schema.py`, `reports/dataset_audit.md` | **partial** — schema built and enforced, but the guideline file carries criterion names only, not definitions (PD-03) |
| **O2** — logged agent workflow: propose / accept / revise / reject / prune | `concepts/provenance/calls_v2.jsonl`, `concepts/edits_v2.jsonl` | **complete** — 60 of 60 declared draws reconciled; `revise` removed under A5 rather than left as a no-op |
| **O3** — comparable CBMs under fixed / unconstrained / agent-edited banks | `reports/prospective_v2/results_test.csv`, `comparisons.json` | **complete** — shared evaluation-order gate passed; C2 unevaluable (empty bank), disclosed |
| **O4** — evaluate using only available labels and annotations | `reports/annotation_eligibility.md` | **complete** — 7/7 criteria, 0 of 7077 cells missing; enforced before encoding |
| **O5** — faithfulness via masking and correction vs matched random controls | `reports/prospective_v2/interventions/faithfulness_v2.json` | **complete** — both endpoints computed and reported; primary redesigned pre-evaluation under A15 |
| **O6** — per-case explanation trace with consistency checks | `reports/prospective_v2/explanation_trace_audit.json` | **partial** — 80/80 × 40 checks pass and reproduce bit for bit, but **item 4 (localization) is INCOMPLETE**, as §6 below records. This row and §6 previously disagreed. |
| **O7** — reproducible pipeline, environment and artifacts | `reports/experiment_run_manifest.json` | **complete** — 15/15 stages; clean-environment byte-identical |

## 2. Research questions and hypotheses

### Hypotheses H1–H5

| item | verdict | effect | n | analysis |
|---|---|---|---|---|
| **H1** | `not_testable_under_the_original_protocol` | — | — | `reports/hypothesis_adjudication.md#h1` |
| **H2** | `not_identifiable` | — | — | `reports/hypothesis_adjudication.md#h2` |
| **H3** | `confirmed` | +0.2816 | 55 | `reports/hypothesis_adjudication.md#h3` |
| **H4** | `confirmed` | -0.0034 | 80 | `reports/hypothesis_adjudication.md#h4` |
| **H5** | `inconclusive_due_to_insufficient_precision` | — | — | `reports/hypothesis_adjudication.md#h5` |

### Questions RQ1–RQ5

| item | verdict | effect | n | analysis |
|---|---|---|---|---|
| **RQ1** | `inconclusive_due_to_insufficient_precision` | -0.0477 | 80 | `reports/rq_adjudication.md#rq1` |
| **RQ2** | `not_identifiable` | — | — | `reports/rq_adjudication.md#rq2` |
| **RQ3** | `confirmed` | +0.2816 | 55 | `reports/rq_adjudication.md#rq3` |
| **RQ4** | `confirmed` | -0.0034 | 80 | `reports/rq_adjudication.md#rq4` |
| **RQ5** | `not_confirmed` | — | — | `reports/rq_adjudication.md#rq5` |

## 3. Endpoints

| # | endpoint | status | artifact | note |
|---|---|---|---|---|
| primary-classification | AUROC C3 vs C0 | complete | `reports/prospective_v2/comparisons.json` | paired bootstrap, 2000 resamples, seed 0 |
| primary-faithfulness | corrective-vs-decoy symmetry (A15) | complete | `reports/prospective_v2/interventions/faithfulness_v2.json` | replaced §6.2 pre-evaluation |
| retained-historical | targeted − matched random (§6.2) | complete | `reports/prospective_v2/interventions/faithfulness_v2.json` | still reported, never deleted |
| S-a | exchangeable single-concept contrast (A10) | complete | `reports/prospective_v2/interventions/faithfulness_v2.csv` |  |
| S-b | per-concept accuracy and macro F1 with the majority baseline | complete | `reports/prospective_v2/concept_quality.csv` |  |
| S-c | guideline coverage per bank | complete | `reports/prospective_v2/comparisons.json` |  |
| S-d | training-set concept correlation against the R3 threshold | complete | `reports/pruning_audit.json` |  |
| S-e | per-concept masking and correction effects with n | complete | `reports/prospective_v2/concept_effects.csv` |  |
| S-f | prefix-grouped 5-fold AUROC | complete | `reports/prospective_v2/sensitivity_grouped.json` | pre-registered expectation did not hold; see the report §6.1 |
| S-g | unfiltered re-report of the headline metrics | complete | `reports/prospective_v2/unfiltered.json` | AUROC half **not evaluable**; concept-quality half complete |
| S-h | C-Rule, oracle and C0 references | complete | `reports/prospective_v2/results_test.csv` |  |
| S1 | prefix-clustered bootstrap (Session 6; distinct from S-f) | complete | `reports/statistical_analysis_report.md Sec. 6` |  |
| — | the half A10 cannot supply: whether the head ignores a concept or only ignores concepts that are already right | complete | `configs/interventions_v2.json corrective_vs_decoy arms` |  |

## 4. Protocol preconditions (preregistration §4)

| precondition | status | evidence |
|---|---|---|
| §4.1 index convention resolved explicitly | complete | `data/manifests/primary_splits.csv`; the loader asserts the three index files partition every released row exactly once |
| §4.2 nine clinical-image cases excluded | complete | `data/manifests/excluded_non_dermoscopic_cases.csv` |
| §4.3 encoding fidelity re-verified | complete | `tests/test_splits_and_encoding.py` |
| §4.4 conditioning text pinned by hash | **partial** | the manifest records the guideline digest, but the text is still machine-written by `agent.load_guideline` from a string literal (PD-03); it is pinned and byte-stable, not documented |

## 5. Deviations, defects and disclosures

The full register is `reports/protocol_deviation_register.md` (36 entries). Classes and status at a glance:

| class | entries | open |
|---|---|---|
| DEFECT | 16 | 3 |
| DEVIATION | 5 | 3 |
| POST-HOC | 7 | 0 |
| DISCLOSURE | 8 | 0 |
| carried from v1 Sec. 12 | 0 | 0 |

## 6. Declared unavailable

| item | status | reason | source |
|---|---|---|---|
| O6 item 4 -- lesion and attribute localization | unavailable | Derm7pt ships no lesion mask and no attribute-level region annotation, so there is nothing to localize against and no spatial tensor to attribute to. | `reports/localization_evaluation.md` |
| Clinical validation of any concept bank | unavailable | no clinician reviewed any bank; a kappa against a domain reviewer is the only route to H5's second clause and it was never performed | `reports/explanation_trace_audit.md Sec. 8 item 6` |
| Narrative rendering (Sec. 6.6 deviation D5) | **available** | **Corrected — Session 9 (2026-10-13).** This row previously read "unavailable", with the reason *"implementing a narrative partially reverses locked decision D5; the amendment that would authorise it was never written."* **That is no longer accurate: the rendering was implemented, in commit `164b10a`.** All **80 of 80** traces in `reports/prospective_v2/explanation_traces.jsonl` carry a populated `narrative` block — `renderer: deterministic_template_v1`, 16 sentences, a `provenance` block and a `scope_note`, with **every sentence carrying an explicit `fields` list** naming the structured record entries it draws from. 6 of the 40 per-trace checks validate narrative properties. The renderer is a deterministic template over validated records only, so it cannot assert anything the record does not contain. | `reports/prospective_v2/explanation_traces.jsonl`; `reports/deviation_and_limitation_register.md` PD-38 |
| Two-domain contribution (BUSI, CBIS-DDSM, ISIC 2018) | unavailable | retired: the archives carry no usable concept annotations and CBIS-DDSM ships no patient identifiers for the Sec. 5.5 leakage control | `reports/protocol_deviation_register.md PD-10` |
| Patient-level resampling | unavailable | Derm7pt carries no patient identifier; case_id is populated for 27 of 1011 rows and maps 1:1 to case_num. Absence of an identifier is recorded as unavailable, not as evidence of independence | `configs/preregistration_v2.md Sec. 5.3, PD-07` |

## 7. Standing structural limits

| limit | status | statement |
|---|---|---|
| H2 guideline conditioning | not identifiable | C3 and C2 differ on three declared factors (guideline_supplied, generation_mode, seed_bank), so the contrast estimates their joint effect. C2 additionally has no evaluable bank under the corrected case set: its single authored concept is pruned to nothing. |
| H1 non-inferiority | withdrawn before testing | the 0.02 AUROC margin was never tested, never met and never failed; the smallest margin attainable at n=80 is 0.10 |
| Seed-level inference | consistency check | ten seeds allow α=0.05 by Wilcoxon (floor 0.00195) but the sign test disagrees (0.109), so both are reported and the disagreement is stated |
| Overlapping intervals | not equivalence | every no-difference claim is bounded by a margin fixed in advance, never asserted |
| Neural reproducibility | not bitwise reproducible | 91–110 differing fields per run pair; linear conditions are exact |

## 8. Reproduction

| check | status | artifact |
|---|---|---|
| stage `bank_derivation` | **success** | `experiments/prospective_v2/logs/bank_derivation.log` |
| stage `pruning_audit` | **success** | `experiments/prospective_v2/logs/pruning_audit.log` |
| stage `bank_derivation_after_audit` | **success** | `experiments/prospective_v2/logs/bank_derivation_after_audit.log` |
| stage `confirmatory` | **success** | `experiments/prospective_v2/logs/confirmatory.log` |
| stage `interventions` | **success** | `experiments/prospective_v2/logs/interventions.log` |
| stage `traces` | **success** | `experiments/prospective_v2/logs/traces.log` |
| stage `trace_coverage` | **success** | `experiments/prospective_v2/logs/trace_coverage.log` |
| stage `grouped_sensitivity` | **success** | `experiments/prospective_v2/logs/grouped_sensitivity.log` |
| stage `unfiltered_rereport` | **success** | `experiments/prospective_v2/logs/unfiltered_rereport.log` |
| stage `adjudication` | **success** | `experiments/prospective_v2/logs/adjudication.log` |
| stage `dataset_audit` | **success** | `experiments/prospective_v2/logs/dataset_audit.log` |
| stage `figures` | **success** | `experiments/prospective_v2/logs/figures.log` |
| stage `result_set_comparison` | **success** | `experiments/prospective_v2/logs/result_set_comparison.log` |
| model checkpoints | complete | `experiments/prospective_v2/checkpoints/index.json` — 7 of 7 linear checkpoints re-digest identically |
| protected namespaces | verified unchanged | `reports/prospective_v1`, `experiments/prospective_v1`, `concepts/historical` |
| clean-environment rerun | see `reports/reproducibility.md` Part B | built from `git archive session8-prospective-v2-3-gbca0ca3`, so no untracked file can contribute; 13 of 13 stages completed at the moment this report was generated (the ledger records the rest; the report and test stages run after it by design), and 7/7 linear checkpoints reproduced byte-identically in a second tree |

