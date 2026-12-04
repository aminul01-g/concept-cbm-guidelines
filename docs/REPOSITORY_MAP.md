# Repository map

A guide to what every major directory contains and which files are authoritative.

---

## Top level

```
concept-cbm-guidelines/
├── README.md                 # final project overview (start here)
├── LICENSE                   # CC BY-NC 4.0 for original work
├── NOTICE.md                 # third-party components and responsible use
├── CITATION.cff              # citation metadata
├── environment.lock          # 134 pinned dependencies
├── .gitignore                # data, weights, caches, secrets
├── paper/                    # final manuscript and figures
├── docs/                     # defence, demonstration, completion materials
├── src/concept_cbm/          # pipeline source
├── scripts/                  # reproduction, audits, builders
├── configs/                  # preregistration and run configuration
├── concepts/                 # concept banks, agent logs, provenance
├── data/                     # manifests (raw data git-ignored)
├── experiments/              # checkpoints and per-run outputs
├── reports/                  # frozen evidence base and audits
└── tests/                    # 790 tests (788 pass, 2 skip on a clean tree)
```

---

## `paper/` — the manuscript

| File | Role |
|---|---|
| `manuscript.pdf` | **Authoritative** final defence manuscript, 30 pages |
| `manuscript.md` | Editable Markdown source |
| `manuscript.html` | Print-ready HTML used for the PDF |
| `figures/fig01…fig10.png` | Final figures, rendered from committed artifacts |
| `figures/SOURCES.md` | Figure-to-artifact mapping |
| `claim_evidence_matrix.json` | Claim-by-claim evidence status and permitted wording |
| `session23b…session23j_*` | Superseded manuscript drafts and audit packages; preserved history |

**Which file should I cite?** `paper/manuscript.pdf`. The dated `session23*` files are the audit
trail, not the final manuscript.

---

## `docs/` — defence and completion

| File | Role |
|---|---|
| `README.md` | Documentation index |
| `DEMONSTRATION_GUIDE.md` | Setup, verification, reproduction, demo flow, troubleshooting |
| `FINAL_COMPLETION_REPORT.md` | What was completed and what remains |
| `LIMITATIONS_AND_DEFENCE_RISKS.md` | Limitations and how to answer them |
| `REPOSITORY_MAP.md` | This file |
| `HISTORICAL_README.md` | The previous long-form engineering log |
| `defence/Concept_CBM_Defence_Presentation.pptx` | 27-slide defence deck with speaker notes |
| `defence/viva_preparation_guide.md` | Comprehensive Q&A |
| `defence/research_explanation_guide.md` | 2-minute pitch and 10-question framework |
| `defence/defence_speaking_script.md` | Slide-by-slide script |
| `defence/anticipated_questions_quick_reference.md` | One-page Q&A card |

**Which file should I use on the day?** The PPTX + the quick-reference card. The manuscript is the
evidence; the deck is the presentation.

---

## `src/concept_cbm/` — the pipeline

| Module | Responsibility |
|---|---|
| `data.py` | Derm7pt loading, official splits, encoding, exclusion manifests |
| `features.py` | Frozen ResNet-50, PCA, feature cache |
| `agent.py` | Guideline ingestion, authoring, editing, validation, pruning, logging |
| `models.py` | Linear and neural bottlenecks, logistic heads |
| `metrics.py` | AUROC, bootstrap, paired differences, p-value floor |
| `experiments.py` | Fit and evaluate conditions, export checkpoints |
| `confirmatory.py` | Prospective bundle, comparisons, shared-order assertions |
| `prospective.py` | Prospective run orchestration |
| `conditions.py` | Condition registry and bank construction |
| `faithfulness.py` | P1/P2/S1–S3 mechanistic audit |
| `adjudication.py` | Verdicts, Holm correction, decision rules |
| `report.py` | Tables, traces, status reports |
| `provenance.py` | Call records, redaction, audit logs |
| `schema.py` | Concept schema, validation, aliases |
| `explain.py` | Explanation trace generation |
| `pipeline.py` | End-to-end study orchestration |
| `config.py` | Configuration loading and paths |

**Entry point for the study:** `scripts/run_confirmatory.py` and `scripts/run_evidence_package.py`.
**Entry point for verification:** `pytest tests/`.

---

## `scripts/` — reproduction and audits

### Core execution

| Script | Purpose |
|---|---|
| `run_confirmatory.py` | Prospective evaluation under a config |
| `run_evidence_package.py` | End-to-end frozen protocol and run ledger |
| `derive_prospective_banks.py` | Re-derive banks without agent calls |
| `generate_banks.py` | Generate banks with the LLM agent (optional) |
| `session21_faithfulness.py` | Mechanistic faithfulness audit |
| `render_figures.py` | Original evidence figures |
| `render_final_figures.py` | Final manuscript/deck figures |

### Evidence verifiers (read-only)

| Script | Checks |
|---|---|
| `session18_consolidation_verify.py` | E3 chain, anchors, per-case recomputation |
| `session19_audit_verify.py` | Audit completeness and hash ledger |
| `session20_gate_verify.py` | Gate assessment and non-execution |
| `session21_faithfulness_verify.py` | Faithfulness endpoints |
| `session22_audit_verify.py` | Robustness, leakage, reproducibility |
| `session23a_remediation_verify.py` | R1–R7 corrections, R2 re-derivation |

### Builders (this finalisation)

| Script | Output |
|---|---|
| `build_manuscript.py` | `paper/manuscript.md` |
| `build_pdf.py` | `paper/manuscript.html`, `paper/manuscript.pdf` |
| `build_defence_deck.py` | `docs/defence/Concept_CBM_Defence_Presentation.pptx` |

### Session-specific analyses

`session13_oracle_bottleneck.py`, `session14_concept_head_regularization.py`,
`session15_oracle_gap_audit.py`, `session16_concept_sufficiency.py`,
`session17_e3_execution.py`, `encoder_*.py`, `agent_sensitivity.py`,
`run_grouped_sensitivity.py`, `run_unfiltered_rereport.py`, `run_intervention_audit.py`,
`compare_*.py`, `audit_*.py`, `make_dataset_audit.py`, `verify_citations.py`.

---

## `configs/` — protocol

| File | Role |
|---|---|
| `preregistration_v2.md` | **Authoritative** preregistration, amendments A13–A16 |
| `preregistration.md` | Original locked decisions D1–D6, amendments A1–A12 |
| `prospective_v2.json` | **Authoritative** prospective run configuration |
| `prospective_v1.json` | Superseded run; retained for history |
| `conditions/index.json` | Condition registry and contrasts |
| `conditions/C1…X2_*.json` | Per-condition bank, mode, pruning, seed |
| `interventions_v2.json` | H3 intervention protocol |
| `guidelines/derm7pt_seven_point.md` | Machine-readable guideline summary |
| `config.json` | Base paths and model settings |

---

## `concepts/` — banks and agent provenance

| Path | Role |
|---|---|
| `versions/bank_v3_prospective.json` | **Frozen bank used by the prospective run** |
| `versions/bank_v2.json` | Unpruned agent outputs |
| `versions/bank_v1.json` | Superseded v1 bank |
| `provenance/calls_v2.jsonl` | 53 agent calls with hashes |
| `edits_v2.jsonl` | 737 edit decisions |
| `agent_log.jsonl` | Agent log |
| `schema/concept_schema_v1.0.0.json` | Concept definitions and levels |
| `historical/` | v1 artifacts, feature caches, logs |

---

## `data/` — inputs and manifests

| Path | Role |
|---|---|
| `manifests/primary_splits.csv` | 534-case corrected pool and split membership |
| `manifests/official_splits.csv` | Official split membership |
| `manifests/split_summary.json` | **Authoritative** split counts and exclusions |
| `manifests/excluded_inconsistent_cases.csv` | 75 strategy-C exclusions |
| `manifests/excluded_non_dermoscopic_cases.csv` | 9 PD-06 exclusions |
| `features/` | Cached ResNet-50 features (git-ignored) |
| `Derm7pt/` | Raw dataset (git-ignored) |

---

## `experiments/` — fitted artifacts

| Path | Role |
|---|---|
| `prospective_v2/` | **Authoritative** prospective run: checkpoints, per-case predictions, traces |
| `prospective_v1/` | Superseded run |
| `adjudication_v2/` | **Authoritative** frozen verdict bundle |
| `adjudication/` | Superseded bundle |
| `session17_e3/` | E3 encoder features, checkpoints, freeze file |
| `session21_faithfulness/` | Faithfulness audit inputs |
| `session14…session16/` | Follow-up analyses |
| `session20_agent_editing/` | **DRAFT — NOT EXECUTED** gate assessment |

Large weight blobs (`*.safetensors`, `*.bin`, `*.pt`) are git-ignored.

---

## `reports/` — evidence base and audits

The `reports/` directory is the project's evidence memory. It contains 128 files. The most
important are:

| File | Role |
|---|---|
| `adjudication_v2/hypothesis_verdicts.json` | Frozen H1–H5 verdicts |
| `adjudication_v2/rq_verdicts.json` | Frozen RQ1–RQ5 verdicts |
| `adjudication_v2/h2_analysis.json` | H2 analysis, including B1/B2/B3 |
| `prospective_v2/results_test.csv` | Condition AUROCs and concept metrics |
| `prospective_v2/comparisons.json` | Prespecified contrasts |
| `prospective_v2/interventions/faithfulness_v2.json` | H3 estimates |
| `session17_e3_results.json` | E3 primary and secondary results |
| `session21_faithfulness_results.json` | P1/P2/S1–S3 audit |
| `final_research_verdict.md` | Session 9 verdict (historical; superseded by manuscript) |
| `deviation_and_limitation_register.md` | PD-01…PD-56 |
| `session22_final_robustness_reproducibility_audit.md` | Independent audit |
| `session23a_claim_corrections.json` | R1–R7 corrections |
| `citation_verification.json` | Exact-identifier verification |
| `prospective_v2/figures/` | Original evidence figures (superseded by `paper/figures/` for the manuscript) |

**Frozen artifacts are not edited.** Defects inside them are recorded in the manuscript and the
correction register.

---

## `tests/` — verification

The suite contains 790 tests: 788 pass and 2 skip by design on a clean tree. The most relevant to the defence:

| Test | What it protects |
|---|---|
| `test_confirmatory_evaluation.py` | Concept-only pathway, empty-bank policy, shared order |
| `test_metrics_stats.py` | AUROC, bootstrap, p-floor |
| `test_splits_and_encoding.py` | Split disjointness, encoding fidelity |
| `test_faithfulness.py` | P1/P2/S1–S3 invariants |
| `test_session17_e3.py` | E3 freeze, primary endpoint, anchors |
| `test_session18_consolidation.py` | E3 evidence verifier |
| `test_session19_audit.py` | Audit verifier |
| `test_session20_gate.py` | Non-execution and gate |
| `test_session21_faithfulness.py` | Faithfulness verifier |
| `test_session22_audit.py` | Robustness/reproducibility verifier |
| `test_session23a_remediation.py` | R1–R7 verifier |

---

## Which file is authoritative?

| Question | Authoritative file |
|---|---|
| What does the study claim? | `paper/manuscript.pdf` |
| What was executed? | `reports/adjudication_v2/`, `reports/prospective_v2/`, `experiments/prospective_v2/` |
| What was the protocol? | `configs/preregistration_v2.md`, `configs/prospective_v2.json` |
| What are the final numbers? | `paper/manuscript.pdf` §7 + the frozen artifacts it cites |
| What are the corrections? | `reports/session23a_claim_corrections.json`, manuscript §9.2 |
| What remains open? | `docs/FINAL_COMPLETION_REPORT.md`, manuscript §11 |
| How do I run it? | `docs/DEMONSTRATION_GUIDE.md` |
| How do I present it? | `docs/defence/` |

---

## Files that are deliberately **not** tracked

| Path | Why |
|---|---|
| `Derm7pt.zip`, `data/Derm7pt/` | Raw dataset, licence and size; re-obtained from source |
| `data/features/` | Regenerable feature caches |
| `*.safetensors`, `*.bin`, `*.pt`, `*.pth` | Model weights, including the ~599 MB DermLIP blob |
| `.venv/`, `__pycache__/`, `.pytest_cache/` | Environment and caches |
| `.env`, `*.pem`, `id_rsa*` | Secrets |

If a file is missing locally, the demonstration guide explains how to obtain or regenerate it.
