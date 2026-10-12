# Guideline-Conditioned Concept Bottleneck Models — Derm7pt

Implementation of the study described in
`Final_Research_Proposal_Guideline_Conditioned_CBM.md`.

A guideline-grounded concept bank is curated by a logged LLM agent, used to train concept
bottleneck models on dermoscopic lesions, and audited with intervention-based faithfulness
tests against matched random controls.

> **Read `configs/preregistration.md` first.** It records the locked decisions D1–D6 and their
> amendments (A1–A12), the evidence behind each, and the cost each incurred. The companion
> document `IMPLEMENTATION_PLAN.md`, which carried the same decisions, was deleted in commit
> `3b6c87c`; its provenance and recovery command are in `reports/artifact_recovery_log.md`.

---

## Prospective result — corrected case set (Session 4, 2026-10-11)

> **The tables below are the corrected, prospective result.** Two data-handling defects found in
> earlier sessions were fixed before this run, so **every number in the v1 tables further down is
> superseded** — they describe a different case set, not a marginally different one. The v1
> artifacts are retained unmodified under `concepts/historical/` and `concepts/versions/bank_v1.json`.

Run `prospective_v1`, primary test split n = 80 (23 melanoma), after the §5.4 filter and the PD-06
exclusion:

| Condition | Bank | AUROC | Seed SD | Concept acc. | Coverage |
|---|---|---|---|---|---|
| `C-Rule` — dataset's seven-point score | – | 0.9443 | – | – | – |
| `oracle` — true ground-truth concepts | 7 | 0.9416 | – | – | 1.000 |
| `C4_nn` — neural, pruning omitted | 7 | 0.7391 | 0.0123 | 0.6232 | 1.000 |
| `C1_nn` — neural, fixed bank | 7 | 0.7391 † | 0.0136 | 0.6214 | 1.000 |
| `X2_nn` — neural, authored + guideline | 3 | 0.7292 | 0.0089 | 0.6042 | 0.429 |
| **`C0` — black-box probe** | – | **0.7452** | – | – | – |
| `C1` — fixed guideline bank | 7 | 0.7002 | – | 0.7464 | 1.000 |
| `C4` — agent bank, pruning omitted | 7 | 0.7002 | – | 0.7464 | 1.000 |
| `C3` / `X1` — agent bank, pruned | 3 | 0.6972 | – | 0.6750 | 0.429 |
| `C2` — unconstrained authoring | 0 | **UNEVALUABLE** | – | – | 0.000 |

† **Neural AUROC is not reproducible run-to-run.** `models.train_bottleneck` is not
thread-deterministic on CPU: `experiments/interventions_v2/reproducibility.json` measures 91–110
differing fields across repeated runs, all in neural conditions and none in linear ones. `C1_nn`
and `C4_nn` are trained on the *same* seven-concept bank and their values differ between runs.
Read these rows as a range for the procedure, not as a measurement. Linear conditions — every
non-`_nn` row — are bitwise deterministic and reproduce exactly.

| Contrast | Factors differing | Estimate | Identifiable as |
|---|---|---|---|
| **H4** `C3` vs `C4` | `prune` only | **−0.0034** [−0.049, +0.038] | the effect of pruning |
| **RQ2′** `X1` vs `C3` | guideline only | **UNAVAILABLE** | **an identity, not a result** |
| **RQ2′** `X2` vs `C2` | guideline only | **NOT AVAILABLE** | `C2` has no evaluable bank |
| **H1** `C3` vs `C0` | bank vs none | −0.0477 [−0.119, +0.011] | descriptive (H1 withdrawn) |

`X1` vs `C3` was previously reported as `+0.0000`. That was wrong. The two conditions hold the
**same three concepts**, concept heads are fitted per concept, and the label head consumes a
fixed concatenation — so the predictions are bitwise identical and any difference is zero *by
construction*. `+0.0000` read as a measured null for the guideline. It is now reported
`unavailable`, with the shared bank named.

### What this run establishes

1. **Pruning removes 4 of 7 concepts at no detectable classification cost** (−0.0034 AUROC,
   CI [−0.049, +0.038]). The interval spans zero — that is **not** evidence of equivalence, and
   the interval is wider than the smallest difference this split can resolve. Guideline coverage
   falls 1.000 → 0.429, a real cost that the AUROC alone does not show.
2. **The bottleneck trails the black-box probe** by −0.048, an interval containing zero. On 80
   cases the two are not statistically distinguished; they are also not shown to match.
3. **The dataset's own seven-point score beats every bottleneck** by 0.205 AUROC (0.9443 vs
   0.7391). This holds across all four runs and no correction has ever reversed it.

### The guideline effect: established, and previously misread

`H2` as written remains **not identifiable** — `C2` has no bank that can be trained, so the
concept-level-performance comparison cannot be evaluated. But the previous reading that *no
guideline effect exists* was wrong, and was wrong because it conflated two different things.

Comparing the only single-factor guideline contrast (`X2` vs `C2`: identical authoring
procedure, guideline text the only difference), on the annotated concepts authored per draw:

| arm | per-draw counts | mean |
|---|---|---|
| **with** guideline | 7, 7, 7, 5, 3, 7, 6, 7, 7, 7 | **6.30** |
| **without** guideline | 0, 0, 0, 1, 0, 0, 1, 1, 0, 0 | **0.30** |

**10 of 10 paired draws favour the guideline. Wilcoxon p = 0.00195, sign test p = 0.00195.**

`C2`'s bank is empty not because the guideline does nothing but because **66 of 69 authored
concepts had no annotated counterpart** in Derm7pt and cannot be supervised at all, and the 3
that resolved all failed the R2 pruning rule. That is a property of the dataset's seven-column
vocabulary, not of the guideline.

Full adjudication: **`reports/hypothesis_adjudication.md`**, **`reports/rq_adjudication.md`**,
**`reports/statistical_analysis_report.md`**, machine-readable results in
`reports/adjudication/`.

Two findings that qualify the run without blocking it, both stated at full strength in
`reports/comparability_audit.md`:

- **The −0.01 R2 pruning threshold is not statistically justified.** The bootstrap SD of the gain
  statistic is ~0.058, six times the threshold; **5 of 7** pruning decisions flip under resampling
  of the validation cases. The rules were predeclared and applied uniformly, and H4 measures their
  consequence as negligible, but any given pruned bank's composition is closer to a coin flip than
  its size suggests.
- **`regression_structures` was an artifact, not a finding.** The earlier "pruned but mildly
  predictive on test" contradiction came from the mis-derived split. On the corrected case set the
  concept is clearly *not* predictive (validation gain −0.150, CI [−0.250, −0.050], P(fires)=1.000).

---

## Headline result — v1 run (SUPERSEDED)

Run `2026-10-10T22:21:36`, primary test split n = 79 (22 melanoma), after the §5.4 filter.
**These numbers were computed on the mis-derived case set (PD-02) and are retained for the record
only.**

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
| RQ5 — are traces reproducible? | **Not confirmed.** Traces regenerate from the trained head (80/80) and pass 40 recomputation checks, but the *pre-audit* harness detected only 11.5 % of displayed-field mutations, so the earlier "20/20" was not evidence of accuracy. Manual accuracy audit still unperformed. See `reports/explanation_trace_audit.md`. |
| **H2 — is the agent bank better than the unconstrained bank?** | **Not identifiable in this run.** Both arms converged on the *same two concepts*. See below. |

**H2 could not be answered, and that is the run's most informative negative.** The
guideline-conditioned and unconstrained agents proposed the same five concepts, and pruning
reduced both to the same two, so the contrast carries no information. It is reported as
`NOT IDENTIFIABLE`, not as a difference of 0.0000 — which would read as "no effect found" and
would be a statement about the design rather than about the method.

A dedicated diagnostic then established *why*, and the answer was not the obvious one: the
agent is not guideline-insensitive because of the guideline, it is unstable because of the
**sampler**. See `reports/agent_sensitivity.md`.

> **Update (2026-10-11).** The `H2` result above stands as a *historical result*, but the
> `C2` procedure that produced it was wrong about what it measured. Withholding the guideline
> text left the guideline's own criteria in the candidate list, in the instruction and in the
> worked example, so the "unconstrained" arm was guideline-derived by construction. The
> procedures have since been replaced with a genuinely unconstrained authoring stage, the
> banks regenerated under versioned specs, and **RQ2 revised to RQ2′** — the guideline effect
> is now estimated *within* a fixed procedure (`X1` vs `C3`, `X2` vs `C2`), because across two
> procedures it is not attributable.
>
> The two tables on this page describe the **v1** run and are labelled as such. The repaired
> run's banks, its full generation history, and the measured answer to RQ2′ are in
> `reports/agent_workflow_audit.md`, `reports/concept_bank_comparison.md` and
> `concepts/versions/bank_v2.json`. Measured answer to RQ2′: **no detectable guideline
> effect** — the editing arm returns the same bank with and without the guideline.

**Curation made the bank worse, not better.** Shrinking 7 concepts to 2 cost 0.051 AUROC
and 0.113 concept accuracy, and cut guideline coverage from 7/7 criteria to 2/7. Nothing in
this run supports the claim that guideline-conditioned agent curation helps.

---

## Reproduce

**The whole frozen protocol is one command:**

```bash
.venv/bin/python scripts/run_evidence_package.py
```

Fourteen stages in dependency order — bank re-derivation, the classification endpoint, the
faithfulness endpoints, traces, the two declared sensitivity analyses, the adjudication, the
figures, the report and the test suite — each recorded in
`reports/experiment_run_manifest.json` whether it succeeded, failed or was interrupted. A failing
stage does not stop the ledger. Measured at **204 s** of stage time on CPU.

Set it up first:

```bash
# 1. environment
#    The flags are required: torch==2.14.1+cpu is not on PyPI, and uv's index-priority
#    rule means the PyTorch index must be declared with --index-strategy to resolve.
#    Verified in a clean tree built from a tag; see reports/reproducibility.md Part B.
uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock

# 2. data — place Derm7pt.zip in the repository root, then:
#    The archive's root entry is release_v0/, so it must be unpacked INTO data/Derm7pt.
#    The previously documented `unzip -d data/` produced data/release_v0/, which the loader
#    does not read; it went unnoticed for seven sessions because every working tree already
#    had the directory. Recorded as PD-36.
mkdir -p data/Derm7pt && unzip -q Derm7pt.zip -d data/Derm7pt/

# 3. run
.venv/bin/python scripts/run_evidence_package.py

# 4. tests (also stage 14)
.venv/bin/python -m pytest tests/ -q     # 565 passed
```

**No model server, no API key and no network at run time.** The prospective protocol makes zero
agent calls and does not read `concepts/agent_cache.json`. Network is needed only to install the
lock and, on first use, to fetch the frozen ResNet-50 weights.

The superseded v1 path is retained unchanged and needs more than the above: it calls the agent,
and therefore needs `ollama pull local/qwen2.5:3b` and the committed `concepts/agent_cache.json`.
The pinned backend is **not deterministic** at temperature 0 — 8 identical prompts produced 5
different outcomes — so the cache is the only thing that reproduces the v1 banks.

Or run `concept_cbm_guidelines.ipynb`, a thin driver over the same package.
Full detail, including what is and is not reproducible, in `reports/reproducibility.md`
(Part A = the v1 record, byte-preserved; Part B = the operative record).

### Verified in a clean environment

Built from the tag with `git archive`, so no untracked file could contribute, and re-run end to
end. **All 14 stages succeeded. All eight package versions identical. All 23 frozen protocol
inputs identical. 7 / 7 fitted model checkpoints byte-identical. 8 / 8 linear conditions
byte-identical. 5 / 5 classification contrasts identical.** Every artifact that differs does so
either through a wall-clock field or through `models.train_bottleneck`, which is not
thread-deterministic on CPU — and which is why no neural value here is quoted to four decimals.
Full table: `reports/reproducibility.md` §B2.

### The v1 path, retained

`pipeline.run_study` reproduces the superseded v1 banks. The Sessions 4–7 prospective run is the
same three scripts as below, and both are preserved: the rerun writes to its own namespace.

```bash
.venv/bin/python scripts/audit_pruning.py             # R2 noise floor  -> reports/pruning_audit.json
.venv/bin/python scripts/derive_prospective_banks.py  # re-prune banks  -> concepts/versions/bank_v3_prospective.json
.venv/bin/python scripts/run_confirmatory.py          # evaluate        -> reports/prospective_v1/
```

`derive_prospective_banks.py` makes **zero agent calls**: the agent's unpruned outputs are frozen
in `bank_v2.json`, and only the deterministic R1/R2/R3 rules are re-run, on statistics measured on
the corrected case set. `run_confirmatory.py` is parameterised entirely by a config written before
the run; `configs/prospective_v1.json` is registered as amendment **A14** and
`configs/prospective_v2.json` as **A16** in `configs/preregistration_v2.md` §10.2.

---

## The two deliverables this session added

- **`reports/prospective_experiment_report.md`** — the experiment report, **generated** from the
  artifacts so that no number in it is hand-typed.
- **`reports/experiment_status_table.md`** — every objective, question, hypothesis, endpoint and
  declared-unavailable item, with status *derived from whether the artifact exists*.

Both are written by `scripts/render_experiment_report.py` from
`reports/experiment_run_manifest.json`. Read
`reports/prospective_experiment_report.md` §6 before quoting S-f or S-g: **neither behaved the way
the protocol anticipated**, and the report says so rather than reinterpreting the result.

---

## Layout

```
configs/
  config.json              run configuration, written with the results
  guidelines/              the guideline text the agent receives
  preregistration.md       written BEFORE the governed run; locked decisions D1-D6
                           and amendments in Sec. 13
  preregistration_v2.md    confirmatory protocol; v2 amendments in Sec. 10.2 (A13, A14)
  conditions/              versioned C1-C4 + attribution-arm generation specs
  prospective_v1.json      the prospective run's fixed parameters (written before it ran)
reports/
  model_architecture_audit.md   encoder, features, labels, heads, bypass verification
  comparability_audit.md        splits, budget, pruning justification, leakage, seeds
  pruning_audit.json             R2 noise floor, decision stability, regression_structures
  prospective_v1/               prospective results (results_test.csv, per-seed, traces)
  artifact_recovery_log.md      provenance of recovered / deleted documentation
concepts/
  schema/                  Sec. 6.2 ten-field concept records
  versions/                versioned banks (bank_v1 and bank_v2 historical,
                           bank_v3_prospective current)
  historical/              v1 banks, edit log, agent log, cache and superseded feature
                           caches, unchanged, with hashes
  edits.jsonl              v1 Appendix B agent edit log (superseded by edits_v2.jsonl)
  edits_v2.jsonl           Appendix B v2 agent edit log, one row per decision
  provenance/calls_v2.jsonl  every LLM call: prompt hash, config, raw response, verdict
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
  agent_workflow_audit.md  the C1-C4 generation trace, the v1 defects, the RQ2 revision
  concept_bank_comparison.md  v1 vs v2 banks, generated from the artifacts
  bank_generation_v2.json  full v2 generation record: draws, matches, contrasts, audit
  citation_verification.json  10/14 references verified by exact identifier
  novelty_search.md        search record + citation verification status
  proposal_compliance_audit.md    the audit this repository was remediated against
  remediation_plan.md              the plan that remediation followed
scripts/
  make_dataset_audit.py    regenerates reports/dataset_audit.md from the data
  agent_sensitivity.py     agent guideline-sensitivity diagnostic (A11/A12)
  generate_banks.py        runs the versioned C1-C4 generation procedures (v2)
  compare_banks.py         regenerates reports/concept_bank_comparison.md
  verify_citations.py      citation verification, exact identifier only
src/concept_cbm/
  schema.py                Sec. 6.2 concept schema + the fixed annotation-matching aliases
  data.py                  loading, encoding, Sec. 5.4 filter, splits, manifests
  features.py              frozen encoder, split+encoding-identity cache
  models.py                linear heads + neural softmax bottleneck
  agent.py                 Sec. 6.4 curation: v1 selection pipeline + v2 authoring/editing
  provenance.py            call records, redaction, bank versioning, nondeterminism
  conditions.py            versioned condition specs, factor contrasts, generation driver
  experiments.py           Sec. 6.5 conditions C0-C4, C-Rule, oracle
  faithfulness.py          Sec. 6.8 interventions and the primary endpoint
  metrics.py               Sec. 7 metrics and the Sec. 7.1 statistical plan
  explain.py               Sec. 6.7 traces and consistency checks
  report.py                tables, measured gate tolerance, per-bank coverage
  pipeline.py              end-to-end runner
tests/                     379 tests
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
- **`C2`–`C3` cannot isolate the guideline.** They differ on three declared factors — the
  guideline text, the generation mode and the presence of a seed bank — so their contrast
  estimates the joint effect. `conditions.contrast` computes this from the specs before any
  result is read. Two attribution arms (`X1`, `X2`) isolate the guideline within a fixed
  procedure; `configs/preregistration_v2.md` §10.2 A13 records the resulting RQ2 revision to
  RQ2′, and `reports/agent_workflow_audit.md` §10 states why the stronger claim is not
  available on this dataset.
- **The unconstrained arm is bounded by the guideline's own criteria.** Derm7pt's only concept
  annotations *are* the seven-point checklist columns, and a concept head cannot be trained
  without labels. An unconstrained agent can name concepts freely but cannot evaluate them, so
  "unconstrained" can mean unconstrained in its *selection*, never in its *vocabulary*.
- **The agent's banks are not reproducible without the committed cache.** Given the
  nondeterminism above, `concepts/agent_cache.json` is load-bearing rather than convenient.
  This is a limitation on Contribution 2 itself: the edit log is auditable in form, but its
  upstream decisions cannot be regenerated.
- **Guideline coverage for the proposed method is 3 of 7 criteria** under the corrected case set
  (was 2 of 7 under the superseded v1 run). This is the clearest single statement of what
  curation achieved here.
- **Ten seeds still do not reach α = 0.05 for the seed-level tests.** The prospective run raised
  the count from five to ten, which lifts the two-sided Wilcoxon floor from 0.0625 to a value the
  data can actually take; the observed p for `C1_nn` vs `C3_nn` is 0.0645, so the comparison is
  still not significant. Seed-level tests remain consistency checks, not significance tests.
- **The −0.01 pruning threshold is not statistically justified.** The bootstrap SD of the R2 gain
  statistic is ~0.058 against a threshold of 0.01, and 5 of 7 pruning decisions flip under
  resampling of the validation cases. The rules were predeclared and applied uniformly, and H4
  measures their consequence as negligible (0.003 AUROC), but a pruned bank's composition is
  closer to a coin flip than its size suggests. `reports/comparability_audit.md` §4.
- **The §5.4 filter introduces a selection effect.** Removing conflicting benign cases makes
  the retained set consistent by construction, raising measured concept quality partly by
  selection rather than method. Quantified in `reports/dataset_audit.md` §3.5.
- **The agent run is not bit-reproducible.** With the response cache committed it is; on a
  fresh cache it is not. The prospective bank re-derivation makes zero agent calls, so it is
  deterministic by construction given `bank_v2.json`.
- **No clinical validation, no localization, no verified citations.** Each is declared as
  unavailable rather than approximated.

---

## Deviations from the proposal

Recorded in full in `configs/preregistration.md` §12 and §13, `configs/preregistration_v2.md`
§10.2, and the run manifest:

- Frozen **ResNet-50**, not a vision-language encoder (§6.3).
- Official test split **reporting-only**; executed ~5× during debugging, not claimed untouched.
- **§5.4 option C** (asymmetric `Derm7pt+`) applied inside split construction — the
  pre-registration gate the baseline run never executed.
- **The `C2` procedure was replaced and RQ2 was revised** (`configs/preregistration_v2.md`
  §10.2 A13, POST-HOC). The v1 unconstrained arm withheld the guideline *text* while still
  supplying the guideline's criteria as a closed candidate list and still asking the model to
  cover "the guideline's criteria", so it was guideline-derived by construction. It is replaced
  by a free-form authoring stage, and the guideline effect is now estimated within a fixed
  procedure. See `reports/agent_workflow_audit.md` §4 and §10.
- **PD-02 corrected and the nine non-dermoscopic cases excluded** (`configs/preregistration_v2.md`
  §4.1–§4.2, §10.2 A14). The loader read the official index files with the wrong key, so ~438 of
  527 primary cases sat in the wrong split and one melanoma was dropped; the case set is now
  derived from the row-offset reading the upstream package uses. Primary splits are 374 / 80 / 80.
- **The representative seed is nominated on validation, not test** (A14). The v1 pipeline chose
  which seed produced the reported concept metrics by median test AUROC.
- **Empty banks are reported unevaluable, never substituted** (A14). The v1 fallback
  `bank or concept_ids` would have turned the empty `C2` bank into a seven-concept bank.
- BUSI, CBIS-DDSM and ISIC 2018 **retired**; no two-domain contribution is claimed.
- No narrative rendering, no localization — both unavailable, both recorded as such.

---

## Citation status

**11 of 14 references are verified** by exact-identifier resolution
(`scripts/verify_citations.py` → `reports/citation_verification.json`): title, first author
and year must all agree with the publisher record. **No citation was invented and no
identifier was guessed** — searches return plausible near-misses, including a laser-physics
paper for a guessed arXiv id, which is why verification uses exact identifiers only.

**Argenziano et al. (1998) is now resolved** (2026-10-11) to
**DOI `10.1001/archderm.134.12.1563`, PMID 9875194** — *Arch Dermatol* 1998;134(12):1563–1570.
It determines the `MAJOR_CRITERIA` 2-vs-1 point weighting in `schema.py`, and that weighting
is now confirmed by three independent sources: the publication, the dataset's own
`seven_point_score` (residual exactly +2 for `dotted` and `linear irregular`, 0 for every other
vascular subtype), and the upstream `derm7pt/dataset.py` scoring tables. **The `C-Rule` baseline
does not need to be re-run.** Full audit: `reports/guideline_provenance_audit.md`.

**Three remain unverified** (`Oikarinen` venue/year; `BI-RADS Atlas`, a print atlas; `ISIC`,
a dataset). The latter two belong to tracks already retired, so no live claim rests on them.

One stale marker survives deliberately. `agent.GUIDELINE_TEXT` still contains a
`CITATION UNVERIFIED` line, because it is the agent's *conditioning input*: deleting it changes
the propose-prompt hash and invalidates `concepts/agent_cache.json`, which per preregistration
A12 is the only thing making the committed banks reproducible. The marker's removal is a coupled
change, scheduled in `configs/preregistration_v2.md` §4.4. See `agent.CITATION_STATE`.

Verification confirms these works *exist* with these titles and venues. It does **not**
confirm the characterisations written about them, which came from search output rather than
full texts.

Separately, and independently of citation checking: the repository **reproduced the
substantive content** of Nápoles et al.'s Derm7pt inconsistency result from `meta.csv`
(`reports/novelty_search.md` §2) — 305 profiles, 49 inconsistent, ceiling 0.9218. That
constraint is what §5.4 turns on.