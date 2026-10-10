# Guideline-Conditioned Concept Bottleneck Models — Derm7pt

Implementation of the study described in
`Final_Research_Proposal_Guideline_Conditioned_CBM.md`.

A guideline-grounded concept bank is curated by a logged LLM agent, used to train concept
bottleneck models on dermoscopic lesions, and audited with intervention-based faithfulness
tests against matched random controls.

> **Read `IMPLEMENTATION_PLAN.md` first.** It records the locked decisions D1–D6, the evidence
> behind each, and the cost each incurred.

---

## Headline result

Run `2026-10-10T22:21:36`, primary test split n = 79 (22 melanoma), after the §5.4 filter:

| Condition | Bank | AUROC | 95% CI | Concept acc. | Guideline coverage |
|---|---|---|---|---|---|
| `C-Rule` — published seven-point score, no learning | – | **0.973** | [0.939, 0.995] | – | – |
| `oracle` — true ground-truth concepts | 7 | 0.966 | [0.922, 0.996] | – | 1.000 |
| `C1_nn` — neural bottleneck, fixed bank | 7 | 0.784 | seed SD 0.022 | 0.582 | – |
| `C1` — fixed guideline bank | 7 | 0.770 | [0.641, 0.884] | **0.676** | 1.000 |
| `C4` — agent bank, pruning omitted | 5 | 0.738 | [0.604, 0.859] | 0.638 | 0.714 |
| `C3_nn` — neural bottleneck, pruned | 2 | 0.725 | seed SD 0.065 | 0.525 | – |
| `C2` — unconstrained LLM bank | 2 | 0.719 | [0.578, 0.846] | 0.563 | 0.286 |
| `C3` — agent bank, pruned | 2 | 0.719 | [0.578, 0.846] | 0.563 | 0.286 |
| `C0` — black-box probe | – | 0.750 | [0.622, 0.860] | – | – |

The gate emits **`BOTTLENECK UNDERPERFORMS PUBLISHED RULE`** at a measured tolerance of
**0.0604**. A clinician applying the published checklist directly beats every concept
bottleneck model by a wide margin.

**This is a negative result and is reported as one.** The proposal's §8 pre-authorises it.

### What the run does and does not establish

| Question | Answer |
|---|---|
| RQ1 — is C3 close to the black box? | −0.032 AUROC, CI [−0.123, +0.061]. Not distinguishable from zero. |
| RQ2 — does the agent-edited bank improve concept quality or coverage? | **No.** The agent-edited bank covers **2 of 7** guideline criteria and has the *lowest* concept accuracy (0.563 vs C1's 0.676). |
| RQ3 — does correction beat random controls? | Null. Every condition's CI spans zero. |
| RQ4 — does pruning cut size without performance loss? | 7 → 2 concepts; AUROC delta within tolerance. |
| RQ5 — are traces reproducible? | 20/20 consistency checks pass, recomputed from the trained head. |
| **H2 — is the agent bank better than the unconstrained bank?** | **Not identifiable in this run.** Both arms converged on the *same two concepts*. See below. |

**H2 could not be answered, and that is the run's most informative negative.** The
guideline-conditioned and unconstrained agents proposed the same five concepts, and pruning
reduced both to the same two, so the contrast carries no information. It is reported as
`NOT IDENTIFIABLE`, not as a difference of 0.0000 — which would read as "no effect found" and
would be a statement about the design rather than about the method.

A dedicated diagnostic then established *why*, and the answer was not the obvious one: the
agent is not guideline-insensitive because of the guideline, it is unstable because of the
**sampler**. See `reports/agent_sensitivity.md`.

**Curation made the bank worse, not better.** Shrinking 7 concepts to 2 cost 0.051 AUROC
and 0.113 concept accuracy, and cut guideline coverage from 7/7 criteria to 2/7. Nothing in
this run supports the claim that guideline-conditioned agent curation helps.

---

## Reproduce

```bash
# 1. environment
#    The flags are required: torch==2.14.1+cpu is not on PyPI, and uv's index-priority
#    rule means the PyTorch index must be declared with --index-strategy to resolve.
#    Verified in a clean venv; see reports/reproducibility.md Sec. 9.
uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock

# 2. agent backend (local, pinned; see configs/preregistration.md Sec. 8)
ollama pull local/qwen2.5:3b

# 3. data — place Derm7pt.zip in the repository root
mkdir -p data && unzip -q Derm7pt.zip -d data/

# 4. run the study
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); from concept_cbm import pipeline; pipeline.run_study()"

# 5. tests
.venv/bin/python -m pytest tests/ -q     # 214 passed
```

**Keep `concepts/agent_cache.json`.** The pinned backend is **not deterministic** at
temperature 0 — 8 identical prompts produced 5 different outcomes, including two schema
failures, and bank sizes ranged from 1 to 7 concepts. The cache is the only thing making the
committed banks reproducible. See `reports/reproducibility.md` §10.

Or run `concept_cbm_guidelines.ipynb`, a thin driver over the same package.
Full detail, including what is and is not reproducible, in `reports/reproducibility.md`.

---

## Layout

```
IMPLEMENTATION_PLAN.md   locked decisions D1-D6, with evidence and cost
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
    excluded_inconsistent_cases.csv   every image removed by the Sec. 5.4 filter
  features/                frozen features, cached by split digest + encoding digest
reports/
  results_test.csv         Sec. 7 results table
  results_per_seed.csv     per-seed detail for stochastic conditions
  concept_quality.csv      per-concept accuracy and macro F1
  feasibility_gate.json    gate decision + the measured tolerance
  primary_comparisons.json H1, H2 on both estimands, H4, Wilcoxon/Holm
  dataset_audit.md         generated from the data on disk, incl. the Sec. 5.4 record
  reproducibility.md       environment, data, backend, verified clean-env rerun
  agent_sensitivity.md     why H2 is not identifiable (A11/A12)
  citation_verification.json  10/14 references verified by exact identifier
  novelty_search.md        search record + citation verification status
  proposal_compliance_audit.md    the audit this repository was remediated against
  remediation_plan.md              the plan that remediation followed
scripts/
  make_dataset_audit.py    regenerates reports/dataset_audit.md from the data
  agent_sensitivity.py     agent guideline-sensitivity diagnostic (A11/A12)
  verify_citations.py      citation verification, exact identifier only
src/concept_cbm/
  schema.py                Sec. 6.2 concept schema
  data.py                  loading, encoding, Sec. 5.4 filter, splits, manifests
  features.py              frozen encoder, split+encoding-identity cache
  models.py                linear heads + neural softmax bottleneck
  agent.py                 Sec. 6.4 seven-stage curation workflow
  experiments.py           Sec. 6.5 conditions C0-C4, C-Rule, oracle
  faithfulness.py          Sec. 6.8 interventions and the primary endpoint
  metrics.py               Sec. 7 metrics and the Sec. 7.1 statistical plan
  explain.py               Sec. 6.7 traces and consistency checks
  report.py                tables, measured gate tolerance, per-bank coverage
  pipeline.py              end-to-end runner
tests/                     214 tests
environment.lock           pinned dependencies
```

---

## Three things that will surprise you

**1. The published rule beats every bottleneck.** `C-Rule` is not in the proposal's §6.5
condition list. It was added because a guideline-driven method must beat the guideline it is
derived from, and the proposal's condition set was blind to that comparison.

**2. `H1` has no non-inferiority test.** The provisional 0.02 AUROC margin is withdrawn
because the measured paired-bootstrap SE exceeded it. `H1` is reported descriptively. The
gate tolerance is measured per run, never configured. See `configs/preregistration.md` §5.

**3. The agent's curation made things worse.** Bank size fell 7 → 2, but concept accuracy
fell 0.676 → 0.563, guideline coverage fell 7/7 → 2/7, and AUROC fell with it. The agent
did not usefully curate this concept set. The negative result is reported at full strength.

---

## Known limitations

Stated here rather than deferred to a limitations section nobody reads:

- **The primary endpoint has a residual confound.** The random control draws concepts at
  random from the whole bank, so a draw landing on an already-correct concept is a near-no-op.
  This biases `targeted − random` upward. It cannot be removed: an exchangeable, count-matched
  control is provably impossible for a treatment that corrects *every* mistake, because the
  draw then reproduces the treatment exactly. The no-op rate is measured and reported in each
  condition's `control_design` block. See `faithfulness.py` and §7.4 below.
- **`H2` is not identifiable**, and the reason is measured, not incidental. The pinned backend
  is **not deterministic at temperature 0**: 8 identical prompts give 5 distinct outcomes,
  and across 10 draws every guideline variant yields 3–5 different selections with bank sizes
  from 1 to 7. The variants' distributions overlap (P(real = none) = 1.00), so no guideline
  effect is detectable. See `reports/agent_sensitivity.md`.
- **The agent's banks are not reproducible without the committed cache.** Given the
  nondeterminism above, `concepts/agent_cache.json` is load-bearing rather than convenient.
  This is a limitation on Contribution 2 itself: the edit log is auditable in form, but its
  upstream decisions cannot be regenerated.
- **Guideline coverage for the proposed method is 2 of 7 criteria.** This is the clearest
  single statement of what curation achieved here.
- **Five seeds cannot reach α = 0.05.** The smallest attainable two-sided Wilcoxon p-value is
  0.0625, so the seed-level tests are consistency checks, not significance tests.
- **The §5.4 filter introduces a selection effect.** Removing conflicting benign cases makes
  the retained set consistent by construction, raising measured concept quality partly by
  selection rather than method. Quantified in `reports/dataset_audit.md` §3.5.
- **The agent run is not bit-reproducible.** With the response cache committed it is; on a
  fresh cache it is not.
- **No clinical validation, no localization, no verified citations.** Each is declared as
  unavailable rather than approximated.

---

## Deviations from the proposal

Recorded in full in `configs/preregistration.md` §12 and §13, and in the run manifest:

- Frozen **ResNet-50**, not a vision-language encoder (§6.3).
- Official test split **reporting-only**; executed ~5× during debugging, not claimed untouched.
- **§5.4 option C** (asymmetric `Derm7pt+`) applied inside split construction — the
  pre-registration gate the baseline run never executed.
- `C2` cannot contain invented concepts (no annotations exist), so it is implemented as
  pruning without guideline text.
- BUSI, CBIS-DDSM and ISIC 2018 **retired**; no two-domain contribution is claimed.
- No narrative rendering, no localization — both unavailable, both recorded as such.

---

## Citation status

**10 of 14 references are verified** by exact-identifier resolution
(`scripts/verify_citations.py` → `reports/citation_verification.json`): title, first author
and year must all agree with the publisher record. **No citation was invented and no
identifier was guessed** — searches return plausible near-misses, including a laser-physics
paper for a guessed arXiv id, which is why verification uses exact identifiers only.

**Four remain unverified and need a human.** The important one is **Argenziano et al. (1998)**,
which determines the `MAJOR_CRITERIA` 2-vs-1 point weighting in `schema.py`. Until it is
resolved, that weighting is an unverified claim and the `CITATION UNVERIFIED` markers stand.

Verification confirms these works *exist* with these titles and venues. It does **not**
confirm the characterisations written about them, which came from search output rather than
full texts.

Separately, and independently of citation checking: the repository **reproduced the
substantive content** of Nápoles et al.'s Derm7pt inconsistency result from `meta.csv`
(`reports/novelty_search.md` §2) — 305 profiles, 49 inconsistent, ceiling 0.9218. That
constraint is what §5.4 turns on.