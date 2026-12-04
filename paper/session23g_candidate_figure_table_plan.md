# Session 23G — Candidate Figure and Table Plan

Plan for the figures and tables of `paper/session23g_candidate_manuscript.md`. **No figures were
generated, regenerated, or modified in Session 23D**; this document is a mapping and a rule set.
It supersedes `paper/session23b_figure_table_plan.md` (preserved byte-identically) and carries the
figure/table consequences of the Session 23C audit corrections (F-23C-01…F-23C-10), with the
Session 23F remediation proposals and Session 23G candidate patches applied.

- **Entry state:** branch `main`, HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`
- **Created:** 2026-10-19
- **Candidate status:** review candidate only; no figure or table was generated or regenerated.
- **C1_nn rule:** every table or caption carrying the Holm count states the final committed A16
  count (9/30) and discloses the original/earlier A16 count (10/30), confined to C1_nn.
- **Provenance rule:** every figure and every table maps to a frozen artifact or a sidecar
  correction; no quantity may appear in a figure or table unless it also appears in
  `paper/session23d_claim_evidence_matrix.json`. Frozen artifacts are never rewritten.

---

## 1. Rules for any figure or table in this manuscript

1. **Source of record.** Figures are rendered only from machine-readable frozen artifacts
   (`reports/prospective_v2/`, `reports/adjudication_v2/`, `reports/session1*–session21_*`),
   never from prose.
2. **Generator + hashes.** Any render that enters the manuscript records the generator script,
   its sha256, and the sha256 of every input, in a ledger alongside the deliverable.
3. **Corrections visible.** R1–R7 corrections and the Session 23C corrections must be visible in
   captions or direct annotations where the underlying quantity was involved: composition vs
   paired framing (R2), the redundancy ordering (R1), the bank-size identity (R3), the aligned
   S-f values (R6), the SD-not-SE label (R7a), the 25-cluster H3 sensitivity (F-23C-05), and the
   executed profile figures 28 of 220 / 12.73% / ceiling 0.9294 wherever a primary-pool profile
   count appears (F-23C-03; the pre-PD-06 29/223 figures are historical and must not be presented
   as executed).
4. **Superseded artifacts are not reused.** `reports/tti_curves.png`, `reports/tti_v3.png`, and
   `reports/concept_masking.png` are v1-run history with no in-tree generator and a superseded
   case set (`reports/prospective_v2/figures/index.json`); they must never appear in the
   manuscript.
5. **No fabrication, no placeholders.** Unexecuted analyses (§6) get prose statements, not
   stand-in figures.
6. **Interaction with frozen evidence.** Rendering reads artifacts only; it must not overwrite
   any artifact outside `reports/prospective_v2/figures/`, and any regeneration needs explicit
   approval because it writes files.
7. **Run-dependent counts stay paired.** A table or caption must not present 9/30 or 10/30 alone;
   the canonical final committed A16 count and the original/earlier A16 count travel together,
   explicitly confined to C1_nn. The adjudication artifact remains run 1 and is labelled historical.

## 2. Existing rendered figures (inventory)

Rendered 2026-10-12 (pre-Session-23A) by `scripts/render_figures.py` (matplotlib 3.11.2, pinned);
index and per-figure source mappings in `reports/prospective_v2/figures/index.json`. Verified
read-only during drafting: **none of the five figures displays a quantity identified as defective
by R1–R7 or by the Session 23C audit** — in particular, the S-f figure plots folds and pooled
AUROCs, which Session 23A verified identical between the frozen artifact and the aligned sidecar,
and no figure displays the profile-inconsistency rates or prefix counts touched by F-23C-01/03.
Session 23D re-checked this mapping read-only; all five figures remain reusable as-is, subject to
the caption rules in §1.3.

| ID | File | Content | Derived from | Draft location (intended) |
|---|---|---|---|---|
| F1 | `classification_auroc.png` | test AUROC per condition; unevaluable conditions shown, not dropped; grey = neural, blue = linear | `reports/prospective_v2/results_test.csv` (`auroc, status, condition`) | §7.2 / §7.6 |
| F2 | `concept_quality.png` | per-concept accuracy vs majority baseline, primary test split | `reports/prospective_v2/concept_quality.csv` | §7.1 / §7.5 |
| F3 | `faithfulness_endpoints.png` | A15 primary (corrective vs decoy) and retained v1 endpoint, with intervals; caption states the 25 lesion-prefix clusters of the primary C3 configuration (F-23C-05) | `reports/prospective_v2/interventions/faithfulness_v2.csv` | §7.3 / §8 |
| F4 | `grouped_sensitivity.png` | S-f prefix-grouped 5-fold per fold + pooled, against the primary split | `reports/prospective_v2/sensitivity_grouped.json` (`folds`, `pooled_out_of_fold_auroc`); `results_test.csv` (`auroc`) | §6.4 / §7.4 |
| F5 | `unfiltered_concept_accuracy.png` | S-g concept accuracy on the 75 recovered cases vs primary split and baseline; caption keeps the strategy-C scope note (filtered vs unfiltered, never pooled) | `reports/prospective_v2/unfiltered.json`; `concept_quality.csv` | §7.8 |

## 3. Planned additional figures (to be generated only if the manuscript advances)

Not generated in Session 23B or Session 23D. Each is a pure re-plot of existing frozen numbers;
generation requires the §1.2 ledger entry and the §1.3 captions.

| ID | Content | Source of record | Draft location | Notes |
|---|---|---|---|---|
| F6 | E3 encoder follow-up: per-concept accuracies (DermLIP arm vs R50 control) and label AUROC panel | `reports/session17_e3_results.json` | §7.1 | The manuscript's headline positive; caption must state one encoder, one dataset, no fine-tuning |
| F7 | Oracle-ceiling ladder: C0 / C3 / C1 / oracle C3 refit / oracle all-seven AUROC | `reports/session17_e3_results.json`; `reports/prospective_v2/results_test.csv` | §7.6 | Caption must record the artifact-vs-rounded recompute difference for the oracle-vs-control contrast (+0.216811 vs +0.216629) |
| F8 | R1 redundancy ordering: mean absolute pairwise redundancy per bank (C2_unpruned 0.0334, C3 0.1338, C1 0.1095) | `reports/adjudication_v2/h2_analysis.json` (`B3_coverage_redundancy.rows`) | §7.5 | Caption must carry the corrected clause (C3 above the full bank, not below) |
| F9 | Bank size and coverage identity: bank size vs coverage = bank_size/7 for all six banks | `reports/prospective_v2/comparisons.json` (`coverage_by_bank`) | §7.4 / §7.5 | Caption must state the identity (R3) so the figure is not read as curation quality |
| F10 | Trace audit: displayed-vs-mechanical rank agreement and arithmetic-closure residuals | `reports/prospective_v2/explanation_trace_audit.json`; `experiments/session21_faithfulness/rank_agreement.csv` | §8 | Caption must pair top-1 agreement 0.025 with residuals ≤ 7.77×10⁻¹⁶; the juxtaposition is the finding |

## 4. Manuscript tables (inline, by section)

All inline tables already exist in the draft; each is sourced as below. None contains a value
absent from `paper/session23g_candidate_claim_matrix.json`.

| Table | Section | Content | Source of record |
|---|---|---|---|
| T1 | §2.4 | Notation / protocol mapping (C-condition ↔ protocol arm) | `reports/session18_execution_report.md`; `reports/session19_methodology_contribution_audit.md` |
| T2 | §4.2 | Conditions and bank construction (banks, sizes, roles) | `reports/prospective_v2/comparisons.json`; `concepts/versions/bank_v3_prospective.json` |
| T3 | §5 | Case set and splits (616→609→534; 374/80/80; official test 393/100, post-PD-06 scoping — 395/101 before the two exclusions) | `data/manifests/split_summary.json` |
| T4 | §6.2 | Endpoints and rules as frozen (incl. margin withdrawals; H3 cluster sensitivity = 25 lesion-prefix clusters, primary C3; C1/C4 carry 26) | `reports/adjudication_v2/hypothesis_verdicts.json`; `reports/statistical_analysis_plan.md` |
| T5 | §7.1 | E3 primary and secondary results | `reports/session17_e3_results.json`; `experiments/session17_e3/validation_freeze.json` |
| T6 | §7.2 | Confirmatory bundle (H1–H5, RQ1–RQ5) verdicts | `reports/adjudication_v2/{hypothesis_verdicts,rq_verdicts}.json` |
| T7 | §7.3 | RQ3/H3 intervention endpoint (+0.2816, clusters, Holm 9/30 final committed A16; original/earlier A16 10/30, C1_nn only) | `reports/prospective_v2/interventions/faithfulness_v2.json`; `reports/interventions_v2/faithfulness_v2.json`; `reports/adjudication_v2/hypothesis_detail.json`; `paper/session23g_c1nn_consistency_audit.md` |
| T8 | §7.4 | H4/RQ4 pruning (−0.0034; coverage 1.000→0.429) | `reports/prospective_v2/comparisons.json` |
| T9 | §7.5 | Redundancy (R1 corrected) and coverage identity (R3) | `reports/adjudication_v2/h2_analysis.json`; `reports/prospective_v2/comparisons.json` |
| T10 | §7.6 | Oracle ceiling and deployability gap | `reports/session17_e3_results.json` |
| T11 | §7.8 | S-g unfiltered re-report | `reports/prospective_v2/unfiltered.json` |
| T12 | §8 | Session 21 endpoints (gate, P1/P2, S1–S3) | `reports/session21_faithfulness_results.json` |
| T13 | §9.2 | R1–R7 dispositions | `reports/session23a_claim_corrections.json` |
| T14 | §9.4 | Test-suite counts (568/786/788/790; 788/2 attributed) | `reports/session23a_claim_corrections.json` (R5); `reports/session22_final_robustness_reproducibility_audit.md` |
| T15 | §14 | Reference status (12 verified / 2 retired / 0 unverified; two §3 characterization corrections applied in 23D; reference 12 verified in 23F) | `reports/citation_verification.json`; `paper/session23f_citation_remediation.json`; `paper/session23g_citation_change_log.md` |

**23G amendments.** T7 and T15 are updated only. T7 pairs the canonical 9/30 count with the
original/earlier 10/30 count and names C1_nn as the sole differing comparison; T15 reports
12 verified / 2 retired / 0 unverified while retaining the full-text-characterization limitation.
No figure was regenerated, and the frozen `reports/prospective_v2/figures/` set remains unchanged.

## 5. Regeneration procedure (when approved)

1. Use `scripts/render_figures.py --config configs/prospective_v2.json` from the repository root;
   it writes `reports/prospective_v2/figures/*.png` + `index.json` from the frozen CSVs/JSONs
   listed in §2. It does not touch any other artifact.
2. For figures that add the Session-23A readings (F8, and any caption annotation), generate to a
   **new path** (e.g., `reports/session23d_figures/`) so the pre-23A figure set remains
   byte-identical history; record generator + input hashes per §1.2.
3. If the paragraph data ever changes, the figure must be regenerated from the new artifact —
   the pipeline is value-coupled by design (`scripts/render_figures.py` header).
4. Never re-render over the superseded v1 PNGs, and never attribute them to the current run.
5. Regeneration was **not approved and not executed in Session 23D**; this section describes the
   procedure only.

## 6. What must not be figured (from `paper/session23d_unresolved_items.md` §5)

The Session 20 model-editing experiment (never executed), the manual trace-provenance audit
(never defined), the human plausibility study, the second encoder, the 127-subset enumeration,
image-level interventions, patient-level analyses, the data-scale arm, and systematic novelty
confirmation. These receive prose statements of non-execution; a figure would fabricate evidence.

---

**Sources:** `reports/prospective_v2/figures/index.json`; `scripts/render_figures.py`;
`reports/prospective_v2/` frozen artifacts; `reports/session23a_claim_corrections.json`;
`paper/session23d_claim_evidence_matrix.json`; `paper/session23d_unresolved_items.md`;
`paper/session23c_independent_audit.md`;
`data/manifests/split_summary.json`.
