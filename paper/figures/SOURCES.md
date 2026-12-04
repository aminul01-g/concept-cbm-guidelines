# Figure sources

Every panel is a re-plot of committed evidence; no experiment was run to make these figures.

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
