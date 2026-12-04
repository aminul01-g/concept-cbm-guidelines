# Guideline-Conditioned Concept Bottleneck Models with Faithfulness Audits

**Final-year research project — defence edition**
**Candidate:** Aminul · **Date:** 5 December 2026

A preregistered study of whether clinical-guideline conditioning plus LLM-agent editing
improves a concept bottleneck model (CBM) for dermoscopic melanoma triage, and whether the
resulting explanation traces are mechanistically faithful.

> **The short answer.** The central premise is **not supported**. The guideline-conditioned,
> agent-edited bank did not show a supported advantage over simpler alternatives: the primary
> hypothesis is not identifiable, classification is not distinguishable from a black-box probe,
> and the agent responds to *some* guideline rather than to its *content*. Three scoped findings
> survived preregistration: a domain-pretrained encoder effect, an intervention-faithfulness
> effect, and a pruning/compactness effect. The study's durable contribution is the method —
> preregistration, frozen evidence, access counters, and an independent audit whose corrections
> remain visible.

This README is the entry point for the **final, organised repository**. The full research
narrative is in [`paper/manuscript.pdf`](paper/manuscript.pdf); the defence materials are in
[`docs/defence/`](docs/defence/); the reproduction guide is
[`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md). The previous long-form engineering
log is preserved at [`docs/HISTORICAL_README.md`](docs/HISTORICAL_README.md).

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

## 2. Headline findings

| Element | Verdict | Evidence |
|---|---|---|
| H1: CBM non-inferior to black box | **Not testable** — margin withdrawn before testing | descriptive C3−C0 = −0.0477 [−0.119, +0.0107] |
| H2: guideline agent editing improves the bank | **Not identifiable** — three factors confounded; C2's bank is empty | §7.2 of the manuscript |
| H3 / RQ3: ground-truth concept corrections beat matched decoys | **Confirmed** | +0.2816 [+0.1622, +0.4042], n = 55 |
| H4 / RQ4: validation-driven pruning preserves performance within tolerance | **Confirmed as a reduction, not equivalence** | −0.0034 [−0.0489, +0.0377]; coverage 1.000 → 0.429 |
| H5: every displayed element traces to a stored output | **Inconclusive** — the manual half was never defined | arithmetic half confirmed |
| RQ1: edited bank approaches black-box AUROC | **Inconclusive (precision)** | C3 0.6972 vs C0 0.7452 |
| RQ2: edited bank beats fixed and unconstrained banks | **Not identifiable** | C2 empty; C3 vs C2 confounded |
| RQ5: trace is reproducible and faithful | **Not confirmed** | computational half 80/80; manual audit undefined |

**Scoped positives.**

- **Encoder follow-up (E3).** A frozen domain-pretrained DermLIP ViT-B/16 improved mean
  per-concept accuracy by **+0.104167** (95% CI [+0.054167, +0.162500]) against a bit-exact
  ResNet-50 control. One encoder, one dataset, no fine-tuning.
- **Intervention faithfulness (H3/RQ3).** Corrective ground-truth concept interventions beat
  count-matched decoys by **+0.2816** log-loss improvement under an exact null. The mechanism is
  confirmed; the preregistered practical threshold is resolved in only 1 of 10 conditions.
- **Pruning compactness (H4/RQ4).** Seven concepts to three changed AUROC by **−0.0034**; the
  interval is too wide for an equivalence claim, and guideline coverage falls from 1.000 to 0.429.

**The most robust negative fact.** Every learned bottleneck trails the dataset's own seven-point
rule by about **0.205 AUROC** (0.9443 vs ≈0.70–0.74). The shortfall is upstream, in concept
prediction and representation, not in bank composition.

## 3. What is in this repository

| Path | Contents |
|---|---|
| [`paper/manuscript.pdf`](paper/manuscript.pdf) | Final defence manuscript (30 pages, 10 figures, full references) |
| [`paper/manuscript.md`](paper/manuscript.md) | Editable manuscript source |
| [`paper/figures/`](paper/figures/) | Figures F1–F10, each mapped to its source artifact in `SOURCES.md` |
| [`paper/claim_evidence_matrix.json`](paper/claim_evidence_matrix.json) | Claim-by-claim evidence status and permitted wording |
| [`docs/defence/`](docs/defence/) | Presentation (PPTX), viva guide, explanation guide, speaking script |
| [`docs/DEMONSTRATION_GUIDE.md`](docs/DEMONSTRATION_GUIDE.md) | Install, reproduce, demonstrate, troubleshoot |
| [`docs/FINAL_COMPLETION_REPORT.md`](docs/FINAL_COMPLETION_REPORT.md) | What was completed, what changed, and what remains |
| [`docs/LIMITATIONS_AND_DEFENCE_RISKS.md`](docs/LIMITATIONS_AND_DEFENCE_RISKS.md) | Limitations and the questions they invite |
| [`src/concept_cbm/`](src/concept_cbm/) | Pipeline: data, features, agent, models, metrics, confirmatory evaluation, faithfulness, reporting |
| [`scripts/`](scripts/) | Reproduction, audits, figure rendering, manuscript and deck builders |
| [`configs/`](configs/) | Preregistration, conditions, guidelines, prospective configuration |
| [`reports/`](reports/) | Frozen evidence base, adjudication, audits, deviation register |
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

### 4.4 Reproduce the study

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
  title  = {Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with
            Faithfulness Audits for Explainable Lesion Triage},
  author = {Aminul},
  year   = {2026},
  note   = {Final-year research project, defence edition},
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
