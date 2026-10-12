# Experiment Run Manifest

**Generated:** 2026-10-12T23:46:44 · **Session:** 8 -- full prospective rerun and clean-environment reproducibility
**Source of truth:** `reports/experiment_run_manifest.json` — this file is rendered from it.

## 1. Identity

| | |
|---|---|
| commit | `bca0ca3b218e8d26e29c6be6e9b4df285e269178` |
| describe | `session8-prospective-v2-3-gbca0ca3` |
| branch | `main` |
| working tree dirty at run time | **True** — 34 path(s) |
| — of which source | `scripts/render_experiment_report.py`, `scripts/run_unfiltered_rereport.py`
| **source** dirty | **True** — the run cannot be reproduced from its commit: uncommitted source: `scripts/render_experiment_report.py`, `scripts/run_unfiltered_rereport.py` |
| run config | `configs/prospective_v2.json` sha256 `df83379bd5af7047…` |
| registered as | configs/preregistration_v2.md Sec. 10.2 A16 |
| agent calls made | **0** — No stage in this ledger calls a model. scripts/generate_banks.py is deliberately absent: the pinned backend is not deterministic at temperature 0 (A12), so re-running it would redraw the banks the audited artifacts describe. |

## 2. Outcome

**{'success': 13}** · ledger is partial (written before the report stage)

- **Verdict:** primary experiments complete
- **Why:** every declared stage completed; the experimental question itself remains bounded by the standing H2 NOT IDENTIFIABLE label, which is a property of the pipeline and is not lifted by a successful re-run
- **Research classification:** PARTIAL. The classification and faithfulness endpoints, the declared secondary analyses and the reproduction checks are complete and reproducible. The question the study was built to answer -- whether guideline conditioning improves a concept bank -- is not answerable with this pipeline at this model scale, and no rerun of it would answer it.

## 3. Stages, in order

| # | stage | status | exit | seconds | log |
|---|---|---|---|---|---|
| 1 | `bank_derivation` | **success** | 0 | 5.0 | `experiments/prospective_v2/logs/bank_derivation.log` |
| 2 | `pruning_audit` | **success** | 0 | 5.596 | `experiments/prospective_v2/logs/pruning_audit.log` |
| 3 | `bank_derivation_after_audit` | **success** | 0 | 4.995 | `experiments/prospective_v2/logs/bank_derivation_after_audit.log` |
| 4 | `confirmatory` | **success** | 0 | 39.151 | `experiments/prospective_v2/logs/confirmatory.log` |
| 5 | `interventions` | **success** | 0 | 25.699 | `experiments/prospective_v2/logs/interventions.log` |
| 6 | `traces` | **success** | 0 | 5.394 | `experiments/prospective_v2/logs/traces.log` |
| 7 | `trace_coverage` | **success** | 0 | 5.506 | `experiments/prospective_v2/logs/trace_coverage.log` |
| 8 | `grouped_sensitivity` | **success** | 0 | 15.755 | `experiments/prospective_v2/logs/grouped_sensitivity.log` |
| 9 | `unfiltered_rereport` | **success** | 0 | 5.756 | `experiments/prospective_v2/logs/unfiltered_rereport.log` |
| 10 | `adjudication` | **success** | 0 | 51.336 | `experiments/prospective_v2/logs/adjudication.log` |
| 11 | `dataset_audit` | **success** | 0 | 3.981 | `experiments/prospective_v2/logs/dataset_audit.log` |
| 12 | `figures` | **success** | 0 | 4.965 | `experiments/prospective_v2/logs/figures.log` |
| 13 | `result_set_comparison` | **success** | 0 | 3.82 | `experiments/prospective_v2/logs/result_set_comparison.log` |

Every stage ran as a subprocess. A failing stage is recorded with its output and the run continues, so a ledger that lists only successes is indistinguishable from one where nothing failed.

| stage | why it exists |
|---|---|
| `bank_derivation` | re-derives the banks from the frozen agent outputs with zero agent calls and asserts the bank id, so the concept set under evaluation is the one the protocol names |
| `pruning_audit` | measures the R2 noise floor and the stability of every pruning decision |
| `bank_derivation_after_audit` | re-derivation is independent of whether the pruning audit ran; running it twice shows the banks are unchanged and that the audit only adds a recorded noise floor |
| `confirmatory` | the primary classification endpoint, the concept metrics, the comparisons and the exported checkpoints |
| `interventions` | the primary faithfulness endpoint (corrective-vs-decoy symmetry, A15), the retained v1 endpoint, the A10 secondary and the Holm-corrected secondary family |
| `traces` | regenerates the C3 traces from the trained model and refuses to write unless the rebuild reproduces the stored model outputs case by case |
| `trace_coverage` | measures what each generation of the trace checks actually detects, because a suite that cannot fail is evidence of nothing |
| `grouped_sensitivity` | S-f: the prefix-grouped 5-fold sensitivity analysis required by Sec. 5.3 |
| `unfiltered_rereport` | S-g: the unfiltered re-report required by Sec. 6.4, scored from the frozen checkpoints |
| `adjudication` | recomputes every quantity a verdict depends on and re-scores the published numbers |
| `dataset_audit` | regenerates the data audit from the data on disk rather than hand-editing it |
| `figures` | every figure in the evidence package, generated from machine-readable output |
| `result_set_comparison` | places the v1, prospective_v1 and prospective_v2 sets side by side without overwriting any of them, so the rerun can be compared with the historical result rather than replacing it |

## 4. Frozen protocol inputs

Hashed so a reader can tell whether the numbers in this manifest were produced under the protocol that is committed. A null means the path is absent, not that the digest was skipped.

| input | sha256 |
|---|---|
| `concepts/schema/concept_schema_v1.0.0.json` | `e4d3075f94018c35fcf66cfb…` |
| `concepts/versions/bank_v1.json` | `08a1ce51bfbb22d78823cd93…` |
| `concepts/versions/bank_v2.json` | `cc86342b56313ed20e4d3143…` |
| `configs/conditions/C1_fixed_guideline_bank_v2.0.0.json` | `c0c6e8f6a47f0149083cfcf4…` |
| `configs/conditions/C2_unconstrained_authoring_v2.0.0.json` | `04fe399e6d05ac831bf04df1…` |
| `configs/conditions/C3_guideline_conditioned_edit_v2.0.0.json` | `2c4cd1c6349d9e9009e361e5…` |
| `configs/conditions/C4_guideline_conditioned_edit_unpruned_v2.0.0.json` | `cc78e8404e18b8a033f7c7ac…` |
| `configs/conditions/X1_unconstrained_edit_v2.0.0.json` | `63b4d1d0def90152e6ba31b0…` |
| `configs/conditions/X2_guideline_conditioned_authoring_v2.0.0.json` | `c769ded0eaa4449598e6eafd…` |
| `configs/conditions/index.json` | `735249ade439407b23f712e8…` |
| `configs/guidelines/derm7pt_seven_point.md` | `4690ba6564bdc4c7f101d05c…` |
| `configs/interventions_v2.json` | `06acd4612f64ec3d41b811ea…` |
| `configs/preregistration.md` | `556674981a3ed41edbcfb089…` |
| `configs/preregistration_v2.md` | `f24b53319fad20d98bf66205…` |
| `configs/prospective_v1.json` | `8d9531bb63bc66c5b39744d7…` |
| `configs/prospective_v2.json` | `df83379bd5af70476aa5229c…` |
| `data/manifests/excluded_inconsistent_cases.csv` | `98075d67975b4947d89fa0dc…` |
| `data/manifests/excluded_non_dermoscopic_cases.csv` | `08900e8b0768750a84f65d8f…` |
| `data/manifests/official_splits.csv` | `fe158d168c8a8fc389f4a484…` |
| `data/manifests/primary_splits.csv` | `5bfae41ba0e96953ca97c7c7…` |
| `data/manifests/split_summary.json` | `a10d92a7cfe4b0ced65c90e6…` |
| `environment.lock` | `d84562455b531480c72df97e…` |
| `reports/statistical_analysis_plan.md` | `7da2d756fee11608983fa81f…` |

## 5. Environment

| | |
|---|---|
| python | 3.12.13 |
| platform | Linux 7.2.8-zen1-2-zen x86_64 |
| cpu cores | 12 |
| device | `cpu` — no CUDA device was present; no result here has been observed on a GPU |
| torch | 2.14.1+cpu |
| torchvision | 0.29.1+cpu |
| sklearn | 1.9.1 |
| scipy | 1.18.1 |
| numpy | 2.5.3 |
| pandas | 3.0.6 |
| PIL | 12.3.0 |
| matplotlib | 3.11.2 |
| `environment.lock` sha256 | `d84562455b531480c72df97e…` |
| ResNet-50 weights | sha256 `0676ba61b6795bbe1773cffd859882e5e297624d384b6993f7c9e683e722fb8a` |
| — bytes | 102530333 |
| — provenance | downloaded by torchvision on first use; the SHA-256 is computed here and is not a digest declared by the model host |
| network at run time | **False** — needed for: installing environment.lock, and torchvision fetching the ResNet-50 IMAGENET1K_V1 weights if they are not already cached |
| agent backend required | **False** — the prospective protocol makes zero agent calls; no model server, API key or concepts/agent_cache.json is read |

## 6. Model checkpoints

`experiments/prospective_v2/checkpoints/index.json` — **7 of 7** exported linear checkpoints re-digest to their recorded value.

| condition | exported | sha256 | matches | note |
|---|---|---|---|---|
| `C-Rule` | no | — | — | C-Rule reads the dataset's seven_point_score field and learns nothing (PD-04); there are no parameters to export. |
| `C0` | yes | `001e4b48ede65493…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `C1` | yes | `bad45aedf5e0e897…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `C1_nn` | no | — | — | a neural condition averages ten seeded models, so there is no single parameter set to check. models.train_bottleneck is additionally not thread-deterministic on CPU; see experiments/interventions_v2/reproducibility.json for the measured run-to-run variation. |
| `C2` | no | — | — | the condition is unevaluable; there is no model |
| `C2_nn` | no | — | — | the condition is unevaluable; there is no model |
| `C3` | yes | `a788536d38a3f345…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `C3_nn` | no | — | — | a neural condition averages ten seeded models, so there is no single parameter set to check. models.train_bottleneck is additionally not thread-deterministic on CPU; see experiments/interventions_v2/reproducibility.json for the measured run-to-run variation. |
| `C4` | yes | `bad45aedf5e0e897…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `C4_nn` | no | — | — | a neural condition averages ten seeded models, so there is no single parameter set to check. models.train_bottleneck is additionally not thread-deterministic on CPU; see experiments/interventions_v2/reproducibility.json for the measured run-to-run variation. |
| `X1` | yes | `a788536d38a3f345…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `X1_nn` | no | — | — | a neural condition averages ten seeded models, so there is no single parameter set to check. models.train_bottleneck is additionally not thread-deterministic on CPU; see experiments/interventions_v2/reproducibility.json for the measured run-to-run variation. |
| `X2` | yes | `68924d25a87b5922…` | **True** | linear coefficients; refitting must reproduce them exactly |
| `X2_nn` | no | — | — | a neural condition averages ten seeded models, so there is no single parameter set to check. models.train_bottleneck is additionally not thread-deterministic on CPU; see experiments/interventions_v2/reproducibility.json for the measured run-to-run variation. |
| `oracle` | yes | `24a9c583bb939ab3…` | **True** | linear coefficients; refitting must reproduce them exactly |

## 7. Protected namespaces

**Unchanged: True.** Digest before and after every writing stage; a stage that alters one is a failed stage.

| namespace | sha256 |
|---|---|
| `reports/prospective_v1` | `1818a7558aff38b13a1e56e8…` |
| `experiments/prospective_v1` | `8141fa49be7d18cdf7d1b0d6…` |
| `concepts/historical` | `922049bf4b245e547264d3cb…` |

C3 and C2 differ on three declared factors (guideline_supplied, generation_mode, seed_bank), so the contrast estimates their joint effect. C2 additionally has no evaluable bank under the corrected case set: its single authored concept is pruned to nothing.

