# Guideline-Conditioned Concept Bottleneck Models — Derm7pt

Implementation of the study described in
`Final_Research_Proposal_Guideline_Conditioned_CBM.md`.

A guideline-grounded concept bank is curated by a logged LLM agent, used to train concept
bottleneck models on dermoscopic lesions, and audited with intervention-based faithfulness
tests against matched random controls.

> **Read `IMPLEMENTATION_PLAN.md` first.** It records the verified gap analysis, the six
> locked decisions, the measured evidence behind them, and the honest expected result.

---

## Headline result

Run `2026-10-10`, primary test split n = 91 (22 melanoma):

| Condition | Bank | AUROC | 95% CI |
|---|---|---|---|
| `C-Rule` — published seven-point score, no learning | – | **0.956** | [0.913, 0.987] |
| `oracle` — true ground-truth concepts | 7 | 0.953 | [0.909, 0.985] |
| `C0` — black-box probe | – | 0.854 | [0.742, 0.951] |
| `C1_nn` — neural bottleneck, fixed bank | 7 | 0.819 | seed SD 0.012 |
| `C1` — fixed guideline bank | 7 | 0.788 | [0.661, 0.900] |
| `C2` — unconstrained LLM bank | 5 | 0.769 | [0.642, 0.883] |
| `C4` — agent bank, pruning omitted | 3 | 0.758 | [0.627, 0.871] |
| `C3` — agent bank, pruned | 2 | 0.735 | [0.606, 0.855] |
| `C3_nn` — neural bottleneck, pruned | 2 | 0.696 | seed SD 0.098 |

The gate emits **`BOTTLENECK UNDERPERFORMS PUBLISHED RULE`**. A clinician applying the
published checklist directly beats every concept bottleneck model by a wide margin, and the
gap is far outside the measured tolerance.

The agent's curation *reduced* bank size (7 → 2) but also reduced accuracy monotonically:
fewer concepts, worse model. `H1` (C3 vs C0) is −0.117 AUROC with a 95% CI of
[−0.233, +0.002] — not distinguishable from zero at this sample size. No faithfulness endpoint
reached significance.

**This is a negative result and is reported as one.** The proposal's Sec. 8 pre-authorises it.

---

## Reproduce

```bash
# 1. environment
uv venv --python 3.12
uv pip install --python .venv/bin/python -r environment.lock

# 2. agent backend (local, pinned; see configs/preregistration.md Sec. 8)
ollama pull local/qwen2.5:3b

# 3. data — place Derm7pt.zip in the repository root
mkdir -p data && unzip -q Derm7pt.zip -d data/

# 4. run the study
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); from concept_cbm import pipeline; pipeline.run_study()"

# 5. tests
.venv/bin/python -m pytest tests/ -q
```

Or run `concept_cbm_guidelines.ipynb`, which is a thin driver over the same package.

---

## Layout

```
configs/
  config.json              run configuration, written with the results
  guidelines/              the guideline text the agent receives
  preregistration.md       written BEFORE the governed run; amendments in Sec. 13
concepts/
  schema/                  Sec. 6.2 ten-field concept records
  versions/                versioned concept banks
  edits.jsonl              Appendix B agent edit log, one row per concept decision
  agent_cache.json         response cache keyed by backend + model + prompt hash
data/
  manifests/               split manifests, written BEFORE modelling (Sec. 5.5)
  features/                frozen features, cached by split identity
reports/
  results_test.csv         Sec. 7 results table
  results_per_seed.csv     per-seed detail for stochastic conditions
  concept_quality.csv      per-concept accuracy and macro F1
  feasibility_gate.json    gate decision + the measured tolerance
  primary_comparisons.json H1/H2/H4 paired differences
  explanation_traces.jsonl Sec. 6.7 structured traces, one JSON object per case
  explanation_trace_audit.json  automated consistency checks (H5)
  dataset_audit.md         generated from the data actually on disk
  novelty_search.md        protocol recorded; RESULTS PENDING (see the file)
src/concept_cbm/
  schema.py                Sec. 6.2 concept schema
  data.py                  loading, encoding, splits, manifests
  features.py              frozen encoder, split-identity cache
  models.py                linear heads + neural softmax bottleneck
  agent.py                 Sec. 6.4 seven-stage curation workflow
  experiments.py           Sec. 6.5 conditions C0-C4, C-Rule, oracle
  faithfulness.py          Sec. 6.8 interventions and the primary endpoint
  metrics.py               Sec. 7 metrics and the Sec. 7.1 statistical plan
  explain.py               Sec. 6.7 traces and consistency checks
  report.py                tables, measured gate tolerance
  pipeline.py              end-to-end runner
tests/                     132 tests
environment.lock           pinned dependencies
```

---

## Two things that will surprise you

**1. The published rule beats every bottleneck.** `C-Rule` is not in the proposal's Sec. 6.5
condition list. It was added because a guideline-driven method must beat the guideline it is
derived from, and the proposal's condition set was blind to that comparison. See
`IMPLEMENTATION_PLAN.md` Sec. 3.3.

**2. `H1` has no non-inferiority test.** The provisional 0.02 AUROC margin is withdrawn. The
measured paired-bootstrap SE was 0.0285 against a margin of 0.02 — below the noise floor at
every available split size. `H1` is reported descriptively with the measurement that
justifies it. The gate tolerance is measured per run, never configured. See
`configs/preregistration.md` Sec. 5.

---

## Deviations from the proposal

Recorded in full in `configs/preregistration.md` Sec. 12 and the run manifest. In brief:

- Frozen **ResNet-50**, not a vision-language encoder (Sec. 6.3).
- Official test split **reporting-only**; it was executed ~5× during debugging and is not
  claimed to be untouched.
- `C2` cannot contain invented concepts (no annotations exist), so it is implemented as
  pruning without guideline text.
- BUSI, CBIS-DDSM and ISIC 2018 **retired**; no two-domain contribution is claimed.
- No narrative rendering, no localization — both unavailable, both recorded as such rather
  than faked.

---

## Citation status

**No citation in this repository has been verified.** The proposal's reference list carries 12
unverified entries and `reports/novelty_search.md` contains a protocol with empty result
tables. Nothing here was auto-generated to fill those gaps.
