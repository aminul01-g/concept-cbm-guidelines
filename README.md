# What Does a Concept Bottleneck Cost?

**Guideline-conditioned concept bottlenecks — research repository, revision 2.2**
**Candidate:** Aminul · **Date:** 5 December 2026

A preregistered study of whether clinical-guideline conditioning plus LLM-agent editing
improves a concept bottleneck model (CBM) for dermoscopic melanoma triage, and whether the
resulting explanation traces are mechanistically faithful.

> **The short answer (revision 2.2).** Measured properly, a concept bottleneck is **not** materially
> worse than a black box on this dataset: every bottleneck is *equivalent* to a black-box probe at a
> 0.05 AUROC margin on 534 cases with repeated nested cross-validation — including under a Concept
> Embedding Model, a nonlinear concept-to-label head and a distilled head, which all close ≤10% of
> the true-concept gap. Out of cohort (PH², 200 cases) the same contrast is **−0.026 [−0.052, −0.005]**
> and the true-concept gap disappears, so the equivalence verdict is cohort-scoped and concept
> prediction binds only while the encoding retains label information. The factor that dominates is
> the **encoder** (+0.087 to +0.109 AUROC, on every condition including the black box). A two-parameter
> monotone head that encodes the published seven-point rule matches a 52-parameter learned head with no
> AUROC loss and better calibration on a soft bottleneck. And the project's own "unfaithful
> explanation" result was a **sign convention in its audit**: corrected, the display agrees with
> mechanism at 0.74 top-1, not 0.025. The LLM-agent component is a scoped negative — a 3B model
> responds to some guideline, not to its content.
>
> **Revision 2.1 adds a hard bound.** A rough-set analysis (replicated exactly against Nápoles et al.,
> *Sci Rep* 2026) shows the analysed pool contains **no** raw-concept inconsistency, and that the
> three-level **encoding** the models consume caps any concept-only classifier at **97.38% accuracy**
> (14 cases that cannot be classified correctly by any such model); a binary collapse would cap it at
> 85.96%. The true-concept reference reaches 90.88%, i.e. 6.5 points *below* the bound, so the oracle
> gap is estimation error rather than annotation noise. `OR7` is therefore a reference, not a ceiling.

> **What changed and why.** An independent audit found the v1.0 conclusion rested on an 80-case
> hold-out although 534 labelled cases were available, plus two errors in the project's own auditing.
> Revision 2.0 re-asks the question at power, corrects the record, and keeps every frozen artifact.
> Start with [`paper/manuscript_v2.pdf`](paper/manuscript_v2.pdf) and
> [`research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md`](research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md).

This README is the entry point for the repository. The **current** research narrative is
[`paper/manuscript_v2.pdf`](paper/manuscript_v2.pdf) (editable source
[`paper/manuscript_v2.md`](paper/manuscript_v2.md)); the v1.0 defence manuscript
[`paper/manuscript.pdf`](paper/manuscript.pdf) is preserved unchanged as the examination record for
the original hypotheses, and readers must treat its superseded claims as superseded
(`reports/session24_corrections.json`). The independent audit that motivated revision 2.0 is
[`research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md`](research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md).
Defence materials are in [`docs/defence/`](docs/defence/) — use
[`Revision2_Defence_Deck.pptx`](docs/defence/Revision2_Defence_Deck.pptx) for the current claims.
The reproduction guide is [`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md); the
long-form engineering log is [`docs/HISTORICAL_README.md`](docs/HISTORICAL_README.md).

---

## 1. Research question

Concept bottleneck models predict human-readable concepts first and the label from those
concepts, so the explanation is structurally part of the model. In dermoscopy the concepts are
not invented: the seven-point checklist is a published clinical rule (Argenziano et al.,
*Arch Dermatol* 1998; doi:10.1001/archderm.134.12.1563). The open question is
whether **guideline-conditioned LLM-agent curation** produces a *better* concept bank — better
concept quality, better guideline coverage, better classification — and whether the resulting
trace is faithful to the model's computation.

The study separates three questions that are often conflated:

1. **Does it help?** Concept quality, coverage, redundancy, and classification.
2. **Is the explanation faithful?** Arithmetic closure, display sufficiency, rank agreement,
   necessity.
3. **Is the evidence credible?** Frozen artifacts, preregistered rules, access counters, and
   independent re-derivation.

## 2. Headline findings (revision 2.1)

| Finding | Value | Evidence |
|---|---|---|
| Cost of concept mediation, ResNet-50 | **+0.0037** AUROC [−0.0212, +0.0295]; **equivalent at 0.05**, unresolved at 0.02 | `reports/session24_powered/analysis_r50.json` |
| Cost of concept mediation, DermLIP | **+0.0040** [−0.0115, +0.0204]; equivalent at 0.05 | `reports/session24_powered/analysis_dermlip.json` |
| Encoder swap (ResNet-50 → DermLIP) | **+0.087 to +0.109** AUROC on every condition; mediation-cost DiD ≈ 0 | `reports/session24_powered/cross_encoder.json` |
| Bank 7 → 3 concepts | −0.0097 [−0.0192, +0.0007]; equivalent at 0.02 | H-B1 |
| Head family (linear → soft) | +0.005; within tolerance | S-8 |
| Rule head (2 params) vs free head (28–52) | −0.0046 / −0.0015; equivalent at 0.02; log-loss −0.081 to −0.097 on a soft bottleneck | H-C1, S-3 |
| Weight-permuted rule head | equivalent to the real rule — the weights, not the form, are undetectable | H-C3 |
| True-concept reference vs learned model | 0.9578 AUROC vs 0.8081 (R50) / 0.8958 (DermLIP) | `condition_metrics_*.csv` |
| Architecture (CEM / nonlinear / distilled vs linear), identical folds | −0.004 to +0.010 AUROC; **all equivalent at 0.02–0.05**, smallest Holm p = 0.13, design resolves 0.018–0.025 | `reports/session28_architectural_baselines/` |
| Share of the true-concept gap closed by architecture | **3.2%** (R50) / **10.3%** (DermLIP) — the gap is upstream of the label head | same (`h3`) |
| Hybrid side channel vs black box | +0.0007 AUROC — the concept pathway is not losing recoverable information | same (X-1) |
| External cohort (PH²): mediation cost | **−0.0264** [−0.0524, −0.0052] hard, −0.0127 soft; inside the 0.05 margin but **not zero** | `reports/session29_external_replication/` |
| External cohort: rule head vs free head | −0.0025 [−0.0119, +0.0065] — the rule-form result travels | same |
| External cohort: true-concept gap and encoding ceiling | **+0.0005** (vs +0.150 on Derm7pt); five-concept encoding = 21 profiles, **93.50%** ceiling | same (`census`) |
| Raw-concept consistency of the analysed pool | **0** inconsistent profiles, ceiling 1.000 (v2.0 said 12.7%, which is the *pre-filter* rate) | `reports/session27_consistency_bound/` |
| Encoding bound (3-level, shipped) | **97.38%** accuracy ceiling, 14 forced errors; binary collapse 85.96%, 75 forced errors | same |
| True-concept reference vs that bound | 90.88% accuracy → **6.5 points below** the bound, so the oracle gap is estimation error | same |
| Equivalence on the consistency-filtered subset | `C1L−BB` +0.0041, `C3S−BB` +0.0094; all δ = 0.05 verdicts unchanged | same |
| Attribution agreement (corrected) | top-1 **0.7375**, mean Kendall τ **+0.533** (frozen record said 0.025 / −0.533) | `reports/session25_attribution/` |
| Decision sufficiency | the displayed top-1 concept preserves the predicted class in 85–92.5% of cases; one concept suffices in 85–100% | same |
| Label-permutation control | max AUROC 0.587 (R50) / 0.579 (DermLIP) over 55 null fits per encoder | `permutation_control_*.json` |
| Agent guideline effect | +6.0 annotated concepts per draw, 10/10 draws, p = 0.00195 | frozen `concepts/edits_v2.jsonl` |
| Agent content insensitivity | real vs matched-distractor guideline p = 0.4 | frozen `reports/agent_sensitivity.md` |

**Still true from v1.0 and untouched:** the intervention endpoint (+0.2816 log-loss improvement over
matched decoys, n = 55), exact arithmetic closure of the trace (residuals ≤ 7.77×10⁻¹⁶), the H2/RQ2
non-identifiability, and the blocked model-editing experiment (zero calls).

**Corrections so far:** nineteen, registered in [`reports/session24_corrections.json`](reports/session24_corrections.json)
— including one to this project's own audit (S24-C7), one about the delivered working tree (S24-C8),
five from revision 2.1 (S27-C1…C5: a wrong population for the inconsistency rate, `OR7` mislabelled
as a ceiling, an arithmetic slip in the permutation count, a void pre-registered comparator, and a
state-dependent test count), and five from revision 2.2: `S28-C1` (the ResNet-50 artifacts are
reproducible to 3e-4, **not** bit-exact — the DermLIP arm is), `S29-C1` (the equivalence verdict is
cohort-scoped), `S29-C2` (the concept-prediction attribution is scoped to fine encodings) and
`S29-C3` (a decision rule that does not fit a positive-gap claim, kept as executed).

## 3. What is in this repository

| Path | Contents |
|---|---|
| [`paper/manuscript_v2.pdf`](paper/manuscript_v2.pdf) | **Current** manuscript, revision 2.1 (powered decomposition, corrected audit, consistency bound) |
| [`paper/manuscript_v2.md`](paper/manuscript_v2.md) | Editable source of revision 2.1 |
| [`paper/manuscript.pdf`](paper/manuscript.pdf) | v1.0 defence manuscript (preserved; superseded claims) |
| [`research_audit/`](research_audit/) | Independent audit, literature matrix, protocol, peer review, publication readiness, evaluation plan |
| [`paper/figures/`](paper/figures/) | Figures F1–F15, each mapped to its source artifact in `SOURCES.md` |
| [`paper/claim_evidence_matrix.json`](paper/claim_evidence_matrix.json) | Claim-by-claim evidence status and permitted wording |
| [`docs/defence/`](docs/defence/) | Revision-2 deck, v1.0 presentation, viva guide, explanation guide, speaking script, revision-2 update note |
| [`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md) | Install, reproduce, demonstrate, troubleshoot |
| [`docs/FINAL_COMPLETION_REPORT.md`](docs/FINAL_COMPLETION_REPORT.md) | What was completed, what changed, and what remains |
| [`docs/LIMITATIONS_AND_DEFENCE_RISKS.md`](docs/LIMITATIONS_AND_DEFENCE_RISKS.md) | Limitations and the questions they invite |
| [`src/concept_cbm/`](src/concept_cbm/) | Pipeline: data, features, agent, models, metrics, confirmatory evaluation, faithfulness, reporting |
| [`scripts/`](scripts/) | Reproduction, audits, figure rendering, manuscript and deck builders |
| [`configs/`](configs/) | Preregistration, conditions, guidelines, prospective configuration |
| [`reports/`](reports/) | Frozen evidence base, adjudication, audits, deviation register |
| [`reports/session24_powered/`](reports/session24_powered/) | Powered re-evaluation: out-of-fold predictions, contrasts, power, controls, `FINDINGS.md` |
| [`reports/session25_attribution/`](reports/session25_attribution/) | Attribution-convention analysis on the frozen C3 checkpoint |
| [`reports/session26_metadata/`](reports/session26_metadata/) | Metadata audit of the Derm7pt directory prefix |
| [`reports/session27_consistency_bound/`](reports/session27_consistency_bound/) | Rough-set replication, encoding ceilings, achievable-vs-measured accuracy, subset robustness, `FINDINGS.md` |
| [`reports/session28_architectural_baselines/`](reports/session28_architectural_baselines/) | CEM, nonlinear, distilled and hybrid baselines on the identical folds; contrasts, gap closure, integrity gate |
| [`reports/session29_external_replication/`](reports/session29_external_replication/) | PH² consistency check: provenance gate, contrasts, census, `FINDINGS.md` |
| [`experiments/`](experiments/) | Fitted checkpoints and per-run outputs (large artifacts are selectively tracked) |
| [`concepts/`](concepts/) | Concept banks, versioned agent logs, provenance |
| [`tests/`](tests/) | 790 tests (788 passed, 2 skipped on a clean tree), including read-only evidence verifiers |

The repository preserves the **audit trail** rather than flattening it. Historical artifacts are
byte-identical; corrections are recorded in the manuscript, in the correction register, and in
`docs/FINAL_COMPLETION_REPORT.md`. Where a frozen artifact contains a defect, the defect is
recorded rather than silently rewritten — that is a deliberate provenance choice.

## 4. Quick start

### 4.1 Environment

```bash
cd concept-cbm-guidelines
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r <(grep -v '^#' environment.lock)
```

`environment.lock` contains 134 pins, including `torch==2.14.1+cpu`,
`scikit-learn==1.9.1`, and `matplotlib==3.11.2`. The CPU-only PyTorch wheels require the
PyTorch extra index; see the header of `environment.lock` for the exact command.

### 4.2 Verify the evidence without re-running experiments

```bash
.venv/bin/python -m pytest tests/ -q
```

Expected: **788 passed, 2 skipped, 0 failed**. The two skips are Session-8 dirty-tree
comparison tests that skip by design on a clean checkout; on a dirty tree the same suite reports
790 passed. The suite includes read-only verifiers that re-derive the reader-facing endpoints from
frozen artifacts (`scripts/session18_consolidation_verify.py`,
`scripts/session21_faithfulness_verify.py`, `scripts/session22_audit_verify.py`,
`scripts/session23a_remediation_verify.py`).

### 4.3 Rebuild the manuscript and presentation

```bash
# or simply: make all
.venv/bin/python scripts/render_final_figures.py
.venv/bin/python scripts/build_manuscript.py
.venv/bin/python scripts/build_pdf.py
.venv/bin/python scripts/build_defence_deck.py
```

Outputs: `paper/figures/*.png`, `paper/manuscript.md`, `paper/manuscript.pdf`,
`docs/defence/Concept_CBM_Defence_Presentation.pptx`.

### 4.4 Re-run the revision-2 evidence (fast, CPU-only)

```bash
make session24        # powered re-evaluation, both encoders (~8 min total), plus analysis + controls
make session24-controls
make session25        # attribution-convention analysis on the frozen checkpoint
make session26        # metadata audit of the directory prefix
make pdf-v2           # rebuild paper/manuscript_v2.pdf
```

These write only into `reports/session24_powered/`, `reports/session25_attribution/` and
`reports/session26_metadata/`; the frozen v2 namespaces are never touched. DermLIP features are
cached under `data/features/derivatives/` and are git-ignored (licence unresolved).

### 4.5 Reproduce the study

The study is expensive to re-run (feature extraction, 10 seeds, neural conditions, agent calls).
The full recipe, the frozen-artifact checks, and the expected outputs are in
[`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md). For a defence demonstration, the
recommended route is the **verification route** (4.2) followed by the figure and manuscript
builders (4.3), not a full retrain.

## 5. Evidence and reproducibility

- **Frozen evidence base.** `reports/adjudication_v2/`, `reports/prospective_v2/`, and
  `experiments/prospective_v2/` are authoritative for what was executed. Six frozen digests are
  recorded in the audit ledgers.
- **Independent re-derivation.** Every linear endpoint, checkpoint identity, freeze ordering, and
  access counter was re-derived from frozen artifacts. Session verifiers: 47/47, 86/86, 46/46,
  60/60, 15/15, 13/13.
- **Clean-environment reproduction.** A 15-stage isolated rerun reproduced every non-neural
  artifact byte-for-byte modulo clocks and paths; the tests stage needs a `.git` directory
  (9 git-dependent tests).
- **Access counters.** The faithfulness audit reads 1 test feature file, 0 test label files, and
  0 test concept files.
- **Known limits.** `C1_nn` varies run-to-run; the `ENV-OPENCLIP` lock delta is recorded; nine
  analyses were never executed; the DermLIP redistribution question is unresolved. All are
  disclosed in the manuscript and the completion report.

## 6. Documentation map

| Document | Purpose |
|---|---|
| [`paper/manuscript.pdf`](paper/manuscript.pdf) | Final manuscript for faculty examination |
| [`docs/defence/Concept_CBM_Defence_Presentation.pptx`](docs/defence/Concept_CBM_Defence_Presentation.pptx) | 27-slide defence deck with speaker notes |
| [`docs/defence/viva_preparation_guide.md`](docs/defence/viva_preparation_guide.md) | Comprehensive Q&A, from fundamentals to hostile questions |
| [`docs/defence/research_explanation_guide.md`](docs/defence/research_explanation_guide.md) | How to explain the project in 2 minutes and in depth |
| [`docs/defence/defence_speaking_script.md`](docs/defence/defence_speaking_script.md) | Slide-by-slide spoken script |
| [`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md) | Setup, execution, expected outputs, troubleshooting |
| [`docs/LIMITATIONS_AND_DEFENCE_RISKS.md`](docs/LIMITATIONS_AND_DEFENCE_RISKS.md) | Honest limitations and how to answer them |
| [`docs/REPOSITORY_MAP.md`](docs/REPOSITORY_MAP.md) | What every directory contains |
| [`docs/FINAL_COMPLETION_REPORT.md`](docs/FINAL_COMPLETION_REPORT.md) | Deliverable register and residual issues |
| [`docs/HISTORICAL_README.md`](docs/HISTORICAL_README.md) | Preserved engineering log (not the current overview) |

## 7. Citation

```bibtex
@misc{aminul2026conceptcbm,
  title  = {What Does a Concept Bottleneck Cost? A Powered Decomposition on Dermoscopic Data,
            a Corrected Audit of CBM Attributions, and a Scoped Negative Result for
            Guideline-Conditioned LLM Concept Curation},
  author = {Aminul},
  year   = {2026},
  note   = {Revision 2.0. Supersedes the v1.0 guideline-conditioned CBM study for all claims},
  url    = {https://github.com/aminul01-g/concept-cbm-guidelines}
}
```

## 8. Licence and responsible use

Original code and documentation are released for **non-commercial academic research** under
CC BY-NC 4.0; see [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md). Third-party components
(Derm7pt, DermLIP/Derm1M, Qwen) retain their own licences. The DermLIP weights are **not**
tracked; whether the tracked DermLIP-derived features and linear-probe checkpoints are
"derivatives" under CC BY-NC-ND 4.0 is unresolved, and the repository makes no legal
interpretation.

**No clinical use.** Nothing in this repository supports diagnosis, triage, deployment, or
patient-level decision-making. "Triage" names the research question, not a validated use.

## 9. Contact

Candidate: Aminul · GitHub: [@aminul01-g](https://github.com/aminul01-g)
