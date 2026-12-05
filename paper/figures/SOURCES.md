# Figure sources

Every panel is a re-plot of committed evidence; no experiment was run to make these figures.

## v1.0 figures (unchanged)

| Figure | Source of record |
|---|---|
| `fig01_pipeline.png` | Conceptual diagram assembled from configs/prospective_v2.json, reports/model_architecture_audit.md, and the manuscript Sec. 4.1-4.5. |
| `fig02_case_flow.png` | data/manifests/split_summary.json (counts and exclusions). |
| `fig03_condition_matrix.png` | reports/prospective_v2/results_test.csv; configs/conditions/*.json; manuscript Sec. 4.2. |
| `fig04_verdict_matrix.png` | reports/adjudication_v2/hypothesis_verdicts.json; reports/adjudication_v2/rq_verdicts.json. |
| `fig05_auroc_ladder.png` | reports/prospective_v2/results_test.csv (auroc, status, condition). |
| `fig06_e3_encoder.png` | reports/session17_e3_results.json (primary; secondary.per_concept_c3). |
| `fig07_intervention.png` | reports/prospective_v2/interventions/faithfulness_v2.json (primary.v2_primary_symmetry). |
| `fig08_pruning_coverage.png` | reports/adjudication_v2/h2_analysis.json (B3_coverage_redundancy.rows); reports/prospective_v2/results_test.csv; reports/prospective_v2/comparisons.json. |
| `fig09_faithfulness.png` | reports/session21_faithfulness_results.json (p1_mechanism_closure, s1_rank_agreement, p2_display_sufficiency). |
| `fig10_guideline_effect.png` | reports/adjudication_v2/h2_analysis.json (B1_guideline_effect); reports/agent_sensitivity.md (five guideline variants, 10 repeats). |

Rendered by `scripts/render_final_figures.py` (matplotlib).
Superseded v1 figures (`reports/tti_curves.png`, `reports/tti_v3.png`, `reports/concept_masking.png`) are not used.

## Revision-2 figures (added for the powered and corrected evidence)

Rendered by `scripts/build_v2_figures.py`, which reads the JSON below directly — a changed number
changes the picture. Rebuild with `make figures-v2`.

| Figure | Panel | Source of record |
|---|---|---|
| `fig11_contrast_forest.png` | every declared contrast, both encoders, against the δ = 0.02/0.05 margins | `reports/session24_powered/analysis_r50.json`, `analysis_dermlip.json` → `contrasts` |
| `fig12_auroc_by_condition.png` | condition ladder by encoder | same → `conditions.*.auroc.on_averaged` |
| `fig13_encoding_ceiling.png` | hard accuracy ceiling under three encodings; measured accuracy vs the 3-level bound | `reports/session27_consistency_bound/consistency_bound.json` → `S27_H2_H3_pool.censuses`, `S27_H4_achievable_ceiling.measured` |
| `fig14_encoder_transfer.png` | dumbbell of every condition under both encoders, with the DiD of the mediation cost | `analysis_*.json`; `cross_encoder.json` → `cost_of_concept_mediation` |
| `fig15_attribution_orientation.png` | top-1 agreement under four conventions; minimal sufficient subset distribution | `reports/session25_attribution/attribution_results.json` → `key_agreements`, `decision_faithfulness` |

Figures 11, 12, 14, 13 and 15 appear in manuscript §6.3, §6.1, §6.3, §6.8 and §8.2 respectively.
