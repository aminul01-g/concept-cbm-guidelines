# Proposal Compliance Audit

**Audited:** 2026-10-10
**Auditor:** automated review of `src/concept_cbm/` against `Final_Research_Proposal_Guideline_Conditioned_CBM.md`
**Scope:** Aim (§2.1), Objectives O1–O7 (§2.2), Research Questions RQ1–RQ5 (§2.3), Hypotheses H1–H5 (§2.4), and the mandatory pre-registration gates (§5.4, §6.8 E, §12).
**Code state audited:** `experiments/manifest.json` created `2026-10-10T14:24:13`, Python 3.12.13, torch 2.14.1+cpu.

> **Scope note.** This audit assesses *compliance and internal validity only*. It does not
> re-run the study and does not constitute an independent replication. Every quantitative
> claim below was either read from a committed artifact or reproduced directly from
> `data/manifests/primary_splits.csv` and `data/Derm7pt/release_v0/meta/meta.csv`; the
> reproduction commands are given in §12.

---

## 1. Headline verdict

**The procedural machinery is real and well-built, and the central negative result holds. The
study is nonetheless incomplete on the question it was written to answer.**

Roughly 70% of the proposal's process obligations are satisfied, and several of them are
satisfied better than typical — leakage control, negative-result reporting, and refusal to
fabricate unavailable artifacts are all handled with unusual discipline.

One **mandatory** pre-registration gate (§5.4) was never executed, and three High-severity
findings leave the agent-edited bank's comparative value untested:

| # | Severity | Finding |
|---|---|---|
| F2 | **Critical** | §5.4 inconsistency strategy A–D never chosen or applied (§3) |
| F3 | **High** | H2 never tested as written; coverage metric does not measure banks (§4) |
| F4 | **High** | `revise` action in the edit log records a decision that never happened (§6) |
| F5 | **High** | Random-intervention control is one-directionally confounded (§7) |
| F1 | Medium | Concept schema and encoder disagree with the dataset's vascular semantics (§5) |
| F6 | Medium | Wilcoxon + Holm implemented but never executed; `n_resamples` misreported (§8) |
| F7 | Medium | Pruning rule R3 deletes both members of a duplicate pair (§9) |
| F8 | Low | Documentation contradictions; missing artifacts (§10) |

**The practical consequence:** the study currently reports *an incomplete result, not a wrong
one*. The central negative finding — that the published seven-point rule outranks every learned
bottleneck — **survives every check performed here**, including a corrected encoding (F1).
What is missing is the other half of the claim: H2 was never tested, so the study cannot yet
say whether the agent-edited bank is better or worse than the alternatives on the dimensions
it was designed to improve.

---

## 2. Compliance scorecard

### 2.1 Aim (§2.1)

> *"develop and evaluate a reproducible framework in which an LLM agent edits a
> clinical-guideline-grounded concept bank ... and to determine whether the resulting model
> improves concept quality, guideline coverage, and measured faithfulness without
> unacceptable loss of classification performance."*

**Status: Partially met.**

The *framework* half is delivered: a logged seven-stage agent, a multi-bank comparison, and an
intervention protocol with matched controls all exist and run end to end
(`pipeline.run_study()`).

The *determination* half is compromised:
- "concept quality" → H2 not tested as written (F3)
- "guideline coverage" → metric computed against the full schema, not the banks (F3)
- "measured faithfulness" → endpoint includes cases the proposal requires be excluded (F2)
- "classification performance" → measured against the published rule; the encoding defect (F1) is real but accounts for only ~0.009 of the 0.137 gap, so this comparison holds

### 2.2 Objectives (§2.2)

| Objective | Status | Evidence |
|---|---|---|
| **O1** Structured guideline-referenced schema | **Met** | `schema.py:144-232`; ten fields; `ConceptRecord.validate()` enforces §6.2 (unannotated concepts may not declare supervised accuracy) |
| **O2** Logged agent workflow: propose/accept/**revise**/reject/prune | **Partial** | All five actions declared (`agent.py:39`); `revise` is fabricated — no LLM call, no content change (F4) |
| **O3** Train C1/C2/C3/C4 banks | **Met** | `experiments.py`; all four plus `C0`, plus added `C-Rule` and `oracle` |
| **O4** Evaluate using only available annotations | **Met** | `data.assert_no_missing_concepts` (`:79`) raises on missing labels before encoding, satisfying §6.3's prohibition on silent negatives |
| **O5** Masking + correction vs matched random controls | **Partial** | All three implemented; the control arm is confounded (F5) |
| **O6** Explanation trace with 7 elements | **Met** | `explain.py:80-157`; items 4 and 7 present; unavailable items explicitly `available: False` with reasons |
| **O7** Release code, configs, banks, logs, manifests | **Partial** | All present except `reports/reproducibility.md` (§12 structure) and a clean-environment rerun (§12) |

### 2.3 Research Questions (§2.3)

| RQ | Question | Answered | Result |
|---|---|---|---|
| **RQ1** | C3 AUROC close to black-box? | Yes | −0.117 AUROC, 95% CI [−0.233, +0.002] — not distinguishable from zero at n=91 |
| **RQ2** | Does agent-edited bank improve concept quality / coverage / redundancy? | **No** | Coverage never computed per bank; concept-level difference never tested (F3) |
| **RQ3** | Correction beats matched random interventions? | Yes | Null. Every condition's CI spans zero (C1 +0.028 [−0.026, +0.079]; C3 +0.012 [−0.021, +0.047]) |
| **RQ4** | Does pruning improve compactness without performance loss? | Yes | Bank 7→3→2; C3−C4 = −0.022 [−0.061, +0.013] |
| **RQ5** | Reproducible trace without unsupported narrative claims? | Yes | 20/20 automated consistency checks pass; no narrative generated, so no unsupported claim is possible |

### 2.4 Hypotheses (§2.4)

| H | Statement | Status | Finding |
|---|---|---|---|
| **H1** | C3 within 0.02 AUROC of C0 | **Withdrawn** | Justified: measured paired-bootstrap SE 0.0285 > 0.02 margin (`preregistration.md` §5). Reported descriptively. **Legitimate withdrawal** — §7.1 requires the margin be justified, and it was withdrawn on evidence rather than convenience. |
| **H2** | Agent bank beats unconstrained bank on concept-level performance *or* coverage | **Not tested** | Test run was classification AUROC, not concept-level (F3) |
| **H3** | Correction improves prediction more than random interventions | **Tested — null** | Reported honestly; CI spans zero in all conditions |
| **H4** | Pruning reduces bank size while holding performance within tolerance | **Tested — supported** | 7→2 concepts; performance delta within the measured 0.0503 tolerance |
| **H5** | Every displayed claim traces to a stored output or defined computation | **Met** | `explain.check_trace_consistency` recomputes probability, logit, and per-concept contributions from the trained head; 20/20 pass |

---

## 3. F2 — CRITICAL: §5.4 mandatory gate never executed

### 3.1 What the proposal requires

The proposal states this requirement three times, twice in bold:

> **§5.4:** *"Month 1 Derm7pt inconsistency decision (required before any training). One of the
> following strategies must be chosen, recorded in `reports/dataset_audit.md`, and reflected
> in the pre-registration summary."*

> **§5.4 (go/no-go, §9):** *"(ii) a Derm7pt inconsistency strategy (options A–D in §5.4) has been
> chosen and documented, and (iii) concept metrics and the primary faithfulness endpoint are
> defined only over eligible, consistent annotations."*

> **§7.2:** *"...excluding inconsistent concept profiles from the primary analysis unless option
> A (soft concepts) is chosen and the inconsistency rate is disclosed."*

The four options are: **A** raw data + soft concepts, **B** symmetric `Derm7pt+` (≈705 images),
**C** asymmetric `Derm7pt+` (≈841 images), **D** dual reporting.

### 3.2 What the codebase does

**Nothing.** Searching `src/`, `tests/`, `scripts/`, and `reports/` for
`inconsist|ceiling|92.1|Derm7pt+` returns zero hits in code. `reports/dataset_audit.md` contains
five sections (annotation completeness, splits, candidate archives, label definition, known
limitations); the inconsistency decision is not among them. `configs/preregistration.md` §12
lists six deviations and does not mention it.

### 3.3 Independent reproduction of the underlying constraint

Using the raw categorical annotations in `meta.csv`:

```
RAW categorical (7 fields)   unique=305  inconsistent=50 (16.4%)  images=306 (30.3%)
```

This matches §5.1's citation of Nápoles, Grau & Salgueiro (*Scientific Reports* 16, 26545)
exactly: 305 unique profiles, 50 (16.4%) inconsistent, 306 images (30.3%), ~92.1% accuracy
ceiling for a hard bottleneck.

**The proposal's citation is accurate. The codebase ignored it.**

For context, under the encoding the study actually ships (§5), the constraint is *worse*:

```
CODE 3-level encoding        unique=214  inconsistent=53 (24.8%)  images=383 (37.9%)
```

### 3.4 Consequence for the primary endpoint

`faithfulness.py:297` defines the primary endpoint's eligibility as:

```python
eligible = targeted.applied      # = rows where >=1 concept was predicted wrong
```

There is no profile-consistency filter. Measured on the primary test split:

| Metric | Value |
|---|---|
| Test cases | 91 |
| Cases on inconsistent concept profiles | **7 (7.7%)** |
| Inconsistent profiles on test | 3 |

Seven cases that §5.4 ¶2 requires be *"excluded from the primary faithfulness endpoint"* are
inside it. The proposal's §11.4 risk table anticipates this precisely: *"do not treat
interventions on inconsistent profiles as primary evidence of faithfulness."*

### 3.5 Interaction with F1

F1 (§5) and F2 interact, though not as tightly as an early draft of this audit claimed. The
encoding defect changes the `vascular_structures` level of 53 cases (5.2%), which can move a
concept profile between the consistent and inconsistent sets. The §5.4 decision must therefore be
made **after** the encoder fix, or the eligibility filter will be defined against a concept
representation that no longer exists. The inconsistency rate itself is dominated by the raw
categorical vocabulary (21.2% under the shipped encoding, §3.3) and is not primarily an artifact
of the encoding.

---

## 4. F3 — HIGH: H2 not tested as written

### 4.1 What H2 claims

> **§2.4 H2:** *"The guideline-conditioned agent-edited bank will outperform the unconstrained
> LLM-generated bank **on concept-level performance** for concepts with suitable ground-truth
> annotations, **or improve guideline coverage** without materially increasing redundancy."*

Two distinct estimands: concept-level performance, and guideline coverage.

### 4.2 What was actually computed

`pipeline.py:210`:

```python
h2 = metrics.paired_difference(y_test, conditions["C3"].test_proba,
                                        conditions["C2"].test_proba, n=boot_n)
```

This is a **classification AUROC** difference — RQ1's estimand applied to a different model
pair. Neither of H2's stated estimands was tested.

### 4.3 Concept-level comparison: exists, untested, and unfavourable

`reports/concept_quality.csv` contains the data but no test:

| Condition | Concept accuracy | Concept F1 (macro) |
|---|---|---|
| C1 (fixed, 7) | 0.706 | 0.548 |
| C2 (unconstrained, 5) | 0.664 | 0.572 |
| **C3 (agent, 2)** | **0.577** | 0.549 |

C3 — the study's proposed method — is *worse* on both metrics. Per-concept, C3 retains
`pigment_network` and `dots_and_globules`, and on both it underperforms the identical
prediction from C2. No confidence interval or test statistic was computed on this.

### 4.4 Coverage: computed against the wrong object

`report.py:280-281`:

```python
criteria = [r.guideline_source.criterion_id for r in records.values()]
coverage = guideline_coverage(records, list(dict.fromkeys(criteria)))
```

`records` is always the **full 7-concept schema**, and `guideline_coverage`
(`schema.py:292`) filters on `r.status == "accepted"` — which is true for all seven seed
records. The metric is therefore a constant property of the schema and is **identical for
every condition**. The committed value `coverage: 1.0` in
`reports/guideline_coverage_and_redundancy.json` describes the schema, not any bank.

Computed correctly, per bank:

| Condition | Bank size | Criteria covered | Coverage |
|---|---|---|---|
| C1 | 7 | 7 / 7 | 1.000 |
| C2 | 5 | 5 / 7 | 0.714 |
| C4 | 3 | 3 / 7 | 0.429 |
| **C3** | **2** | **2 / 7** | **0.286** |

The study's proposed method covers **2 of 7 guideline criteria**. The published figure of 1.0
is not wrong arithmetically — it is answering a different question than the one RQ2 asks.

---

## 5. F1 — MEDIUM: concept schema and encoder disagree with the dataset

### 5.1 The disagreement

`schema.py:222` defines the `vascular_structures` concept as:

> *"Presence and atypia of vascular structures: 0 absent, 1 present, **2 atypical (atypical
> patterns such as arborizing, dotted** or linear irregular)."*

`data.py:63-67` implements the encoding by substring match:

```python
if "irregular" in text or "atypical" in text: return 2
return 1
```

Measured behaviour on the actual dataset vocabulary:

| Raw value | n | Schema specifies | Encoder produces | Dataset credits |
|---|---|---|---|---|
| `absent` | 823 | 0 | 0 ✓ | +0 ✓ |
| `dotted` | 53 | **2 (atypical)** | **1** ✗ | **+2** |
| `within regression` | 46 | — | 1 | +0 |
| `arborizing` | 31 | **2 (atypical)** | **1** | +0 |
| `comma` | 23 | — | 1 | +0 |
| `linear irregular` | 18 | 2 | 2 ✓ | +2 ✓ |
| `hairpin` | 15 | — | 1 | +0 |
| `wreath` | 2 | — | 1 | +0 |

**Two distinct errors, in opposite directions:**

1. **Encoder under-counts `dotted`.** The dataset credits +2 points for a dotted vascular
   pattern; `encode_level` maps `dotted` to level 1 and the derived rule awards 0. This is a
   genuine encoding bug affecting 53 / 1011 cases (5.2%).
2. **Schema over-claims `arborizing`.** The schema names arborizing vessels as level-2
   (atypical), but the dataset never credits them. A reader trusting the schema definition
   would encode arborizing differently and diverge from the dataset in the other direction.

Ground truth, established by reconstructing `seven_point_score` from each concept independently
and taking the residual:

```
vascular_structures   residual score
absent                        0
dotted                        2      <- encoder gives 0
linear irregular              2      <- encoder gives 2  (correct)
arborizing / comma / hairpin / wreath / within regression    0
```

The encoder reproduces the dataset's score on **958 / 1011 cases (94.8%)**; all 53 failures are
the `dotted` cases, each off by exactly +2.

### 5.2 Downstream effect: real, but small

`pipeline.py:126-128` builds the `C-Rule` baseline from the dataset's score field, bypassing the
encoder, while every model is forced through it. Re-running both arms with a corrected encoding
(`dotted` → atypical, everything else unchanged):

| Encoding | oracle AUROC (test) | derived-rule AUROC (test) |
|---|---|---|
| **Shipped** | 0.9532 | 0.9470 |
| **Corrected** (`dotted` → atypical) | 0.9555 | 0.9562 |
| Dataset `seven_point_score` field (C-Rule) | — | 0.9562 |

The corrected derived rule reproduces the dataset field **exactly** (0.9562), confirming the
mapping is right. The defect costs the concept-side arms about **0.009 AUROC** — real, and worth
fixing for correctness, but small.

### 5.3 The headline finding survives

The gate compares the best bottleneck (C1_nn, 0.819) against C-Rule (0.956) — a gap of **0.137
AUROC**. The encoding defect accounts for roughly **0.009** of that, about 7%.

With the corrected encoding, C-Rule still sits at 0.956 and the best bottleneck at 0.819. The
gate would still fire `BOTTLENECK UNDERPERFORMS PUBLISHED RULE`.

> **Correction to an earlier draft of this audit.** A first pass concluded that the encoding
> defect "explains the 0.13 AUROC margin" and that the headline was "substantially an artifact."
> **That was wrong**, and the error was in the audit's own verification harness, not in the
> codebase: the corrected-encoding variant had initially been applied to all seven concepts
> rather than to `vascular_structures` alone, producing a spuriously low 0.853. The figures
> above supersede it. The negative result stands; only the encoding needs correcting.

### 5.4 Why the dataset audit missed it

`reports/dataset_audit.md:78` addresses a different risk:

> *"`seven_point_score` is present in the metadata and is used only by `C-Rule`; the concepts are
> never derived from it, so it is not circular to report it as a baseline."*

The audit checked circularity correctly and did not check **encoding fidelity**. A one-line
cross-validation — reconstruct `seven_point_score` from the encoded levels and compare against
the dataset field — would have surfaced this immediately. It currently disagrees on 5.2% of
cases, all of them `dotted`.

---

## 6. F4 — HIGH: the `revise` action records a decision that never happened

### 6.1 What is required

**O2 (§2.2):** *"Implement a logged LLM-agent workflow that proposes, accepts, **revises**,
rejects, and prunes concepts using explicit rules."*

**§6.4 Step 3:** invalid proposals are *"rejected or sent for revision."*

### 6.2 What the code does

`ACTIONS` (`agent.py:39`) declares `"revise"` as a valid action, and `edits.jsonl` contains two
such rows. They are generated at `agent.py:723-728`:

```python
if cid in result.flagged and cid not in result.pruned:
    log.add(**_row_for(
        record, ..., action="revise",
        reason=f"stage 4 flagged but rules did not prune: {result.flagged[cid]}", ...))
```

**No LLM call is made. No definition, criterion mapping, or allowed-value set is changed.**
The action is emitted because a concept was flagged at stage 4 and the deterministic pruning
rules declined to remove it.

### 6.3 Why this matters beyond bookkeeping

`concepts/edits.jsonl` is the study's headline artifact and the sole evidence for
**Contribution 2 (Auditable agent editing, §4)**. Its contract (§12, Appendix B) is that an
independent reader can inspect how the bank was built. A reviewer reading `action: revise`
will reasonably infer the concept's content was revised. In these two rows it was not.

Observed actions in the committed log:

| Action | Count |
|---|---|
| propose | 3 |
| accept | 2 |
| **revise** | **2** |
| reject | 4 |
| prune | 1 |

The 2 `revise` rows are the entire basis of any claim that the agent performed revision.

---

## 7. F5 — HIGH: the random-intervention control is confounded

### 7.1 What the proposal requires

**§6.8 C:** *"Repeat the intervention with randomly selected concepts **matched by intervention
count and, where practical, concept type or prevalence**. Random interventions are a control,
not a perfect causal baseline; their limitations will be discussed."*

### 7.2 The asymmetry

The two arms are not exchangeable:

| Arm | Selection rule | `faithfulness.py` |
|---|---|---|
| **Targeted** | Concepts the model predicted **incorrectly** only | `correct_wrong_concepts` (`:80`) |
| **Random** | `k` concepts drawn **uniformly from all concepts** | `random_subset_masks` (`:104`) |

With ~35% of concepts predicted wrong, roughly **two-thirds of every random draw are no-ops** —
the concept was already correct, so writing its annotated value back changes little. The
targeted arm is 100% genuine wrong→right corrections.

Because the control is diluted with near-neutral interventions, `(targeted − random)` is
**biased upward in favour of H3**. The comparison answers "is correcting *the concepts I got
wrong* better than correcting *some concepts*?" rather than the intended "is correcting the
*relevant* concepts better than correcting *irrelevant* ones?"

### 7.3 The docstring describes behaviour that does not exist

`faithfulness.py:11-12` states the control is:

> *"matched by intervention count and **weighted toward comparable prevalence**"*

No weighting is implemented. `rng.choice(n_concepts, size=k, replace=False)` is uniform with
no argument for prevalence or type. The inline function docstring at `:110-114` is accurate;
the module-level claim is not.

### 7.4 Mitigation

H3 came out **null** in every condition, so the bias did not manufacture a false positive in
this run. But the design would not survive a positive result — a biased-toward-H3 control
combined with a favourable draw would produce exactly the kind of overstated faithfulness
§11.3 warns against. Fixing F5 is a precondition for any future re-analysis.

---

## 8. F6 — MEDIUM: statistical plan partially implemented

### 8.1 Declared but never executed

§7.1 and `preregistration.md` §10 both require:

> *"Wilcoxon signed-rank across seeds for paired conditions; **Holm correction across secondary
> comparisons**, α = 0.05."*

Both are implemented and unit-tested:

- `metrics.holm_correction` (`metrics.py:263`)
- `metrics.wilcoxon_paired` (`metrics.py:281`)
- `metrics.multiple_comparison_table` (`metrics.py:298`)

**Neither is called by `pipeline.py`.** No p-value appears in
`reports/primary_comparisons.json`, `results_test.csv`, or any other committed artifact. The
code is correct and dead — a reviewer checking §7.1 compliance against behaviour rather than
against source would conclude the correction was not applied.

### 8.2 `n_resamples` misreports the resample count

`metrics.py:181`:

```python
n_resamples=int(observed.size),
```

`observed` is the per-case difference restricted to eligible cases, so this field reports the
**eligible-case count**, not the number of bootstrap replicates. Verified:

```
paired_mean_difference(a, b, eligible=20 cases, boot_n=2000)
  -> n_resamples reported: 20      (should be 2000)
```

`paired_difference` (`:132`) reports correctly. Only the primary faithfulness endpoint —
`§7.2`'s headline number — carries the wrong field. The reported mean, SE, and CI are
unaffected; the provenance metadata is not.

---

## 9. F7 — MEDIUM: pruning rule R3 deletes both members of a pair

`agent.py:430`:

```python
if stats["max_correlation"] >= rules["R3_duplicate_definition"]:
    pruned[cid] = f"R3_duplicate_definition: training correlation {stats['max_correlation']:.3f} ..."
```

Correlation is symmetric, so if concepts *a* and *c* are near-duplicates, **both** satisfy
`max_correlation ≥ 0.90` and **both are pruned**. A rule intended to *remove* redundancy
instead deletes the entire duplicated pair. Reproduced:

```
correlation(a,c) = 1.000   correlation(b,c) = 0.127
-> pruned: a -> R3_duplicate_definition: training correlation 1.000 ...
-> pruned: c -> R3_duplicate_definition: training correlation 1.000 ...
```

**Not triggered in the committed run** — the maximum observed pairwise correlation is 0.212,
far below the 0.90 threshold. No committed result is affected. This is a latent defect that
would fire on any dataset with genuinely duplicated concepts.

### 9.1 R2 pruned a concept that was actually predictive

`concepts/edits.jsonl` records:

```
prune | regression_structures | R2_no_validation_contribution: validation concept accuracy
exceeds the majority baseline by -0.0860
```

But `reports/concept_quality.csv` shows, under C1 on the test split:

```
regression_structures: accuracy 0.7802  vs  majority 0.7473   (+0.033)
```

The rule fired on a negative validation gain at n=93; the concept is in fact mildly predictive.
This is a variance problem, not a logic error, but it directly produced C3's 7→2 reduction and
is worth reporting alongside H4.

---

## 10. F8 — LOW: documentation and artifact gaps

| # | Finding | Evidence |
|---|---|---|
| **10.1** | **`IMPLEMENTATION_PLAN.md` does not exist** but is cited 7× as the authority for locked decisions D1/D2/D5 and the gap analysis | `README.md:10,116`; `data.py:3`; `config.py:49`; `schema.py:40`; `reports/novelty_search.md:107` |
| **10.2** | **Two contradictory novelty files.** Root `novelty_search.md` = 221 lines, "Executed", full reference table. `reports/novelty_search.md` = 108 lines, **"NOT COMPLETED. Protocol recorded; results pending."** Different MD5 | `4bfd00aa…` vs `23e9e295…`. The proposal (§1.3, §3.6) cites `reports/novelty_search.md` — the empty one — while claiming the search "was completed" |
| **10.3** | **Pipeline docstring makes a false structural claim.** *"enforced structurally here — `primary["test"]` is not read until after the bank is written."* Test features are extracted at `pipeline.py:54-62` and projected at `:67`, both before curation at `:81` | `pipeline.py:6-9`. **No leakage results** — pruning uses train/valid only (`agent.py:732-759`) — but the guarantee as written does not exist |
| **10.4** | **`C2` is the unpruned proposal, contradicting the preregistration.** `pipeline.py:88` uses `unconstrained.proposed` (5 concepts), not `.kept` (3). Pre-registration §12 describes C2 as *"pruning without guideline text."* The code does not prune C2 | `manifest.json` shows `unconstrained.kept = [dots_and_globules, pigment_network, streaks]` was computed and discarded |
| **10.5** | **No `reports/reproducibility.md`**, required by §12's repository structure and O7 | `reports/` contains no such file |
| **10.6** | **F1 → C3 vs C4 confound.** C4 = `constrained.proposed` (3), C3 = `constrained.kept` (2). Both share the same encoding, so H4's −0.022 is an estimate of pruning alone *given a fixed encoding* — the F1 defect cancels out of this comparison, but both arms inherit it | `pipeline.py:90-91` |
| **10.7** | **Citations are unverified.** `reports/novelty_search.md` states plainly that no citation was added by an automated process and that fabricating one *"would corrupt exactly the claim this document exists to support."* The proposal nonetheless carries 15 references with specific DOIs | `reports/novelty_search.md:7-11`; proposal §References |

---

## 11. Positive findings

Stated plainly because several are better than typical and should be preserved through any
remediation:

1. **The negative result is reported honestly.** §8 pre-authorizes it; the gate fires *against*
   the method; the README leads with the failure rather than burying it.
2. **`H1` was withdrawn on evidence, not convenience.** The 0.02 margin was retired because the
   measured paired-bootstrap SE is 0.0285 — i.e. the study could not have resolved its own
   primary hypothesis, and said so. §7.1 requires exactly this.
3. **The gate tolerance is measured per run, never configured** (`report.measure_noise_floor`).
   A configurable tolerance would have been trivially tuned to produce "PROCEED".
4. **Leakage discipline is real.** Pruning consumes train/valid only; splits asserted disjoint
   at construction and re-tested; manifests written before modelling; the fact that the official
   test split was executed ~5× during debugging is **disclosed** rather than hidden, and the
   primary split re-derived as a result.
5. **132 tests pass** in 7.3s, covering split disjointness, schema validity, LLM partition
   parsing, intervention algebra, and Holm/Wilcoxon arithmetic.
6. **Unavailable things are declared unavailable** — no lesion masks → no localization claim;
   no clinician → no expert-validation claim; no narrative → no unsupported-prose risk. Each is
   recorded with an explicit reason rather than quietly omitted.
7. **The guideline text carries an inline `CITATION UNVERIFIED` marker** (`agent.py:55`), and
   `schema.py:40` flags the Argenziano weights the same way.

---

## 12. Reproduction of this audit's quantitative claims

```bash
# F2 — inconsistency rates (§5.1 citation vs shipped encoding)
python3 - <<'PY'
import pandas as pd, collections, numpy as np
meta = pd.read_csv('data/Derm7pt/release_v0/meta/meta.csv')
cols = ['pigment_network','streaks','pigmentation','regression_structures',
        'dots_and_globules','blue_whitish_veil','vascular_structures']
arr  = np.array([[str(v).lower() for v in r] for r in meta[cols].to_numpy()])
y    = np.array([1 if 'melanoma' in str(v).lower() else 0 for v in meta['diagnosis']])
def report(tag, prof):
    d, c = collections.defaultdict(set), collections.Counter()
    for p, t in zip(prof, y): d[p].add(t); c[p] += 1
    bad = [p for p in d if len(d[p]) > 1]
    print(f'{tag}: unique={len(d)} inconsistent={len(bad)} '
          f'({100*len(bad)/len(d):.1f}%) images={sum(c[p] for p in bad)} '
          f'({100*sum(c[p] for p in bad)/len(y):.1f}%)')
report('raw     ', [tuple(r) for r in arr])
enc = lambda v: 0 if 'absent' in v else (2 if ('irregular' in v or 'atypical' in v) else 1)
report('shipped ', [tuple(enc(v) for v in r) for r in arr])
PY

# F1a — which vascular subtypes does the DATASET credit? (residual analysis)
python3 - <<'PY'
import pandas as pd, numpy as np
full = pd.read_csv('data/Derm7pt/release_v0/meta/meta.csv')
cols = ['pigment_network','streaks','pigmentation','regression_structures',
        'dots_and_globules','blue_whitish_veil','vascular_structures']
low  = {c: np.array([str(v).lower() for v in full[c]]) for c in cols}
s    = pd.to_numeric(full['seven_point_score'], errors='coerce').to_numpy()
base = (2*pd.Series(low['pigment_network']).str.contains('atypical').astype(int).to_numpy()
      + 2*pd.Series(low['blue_whitish_veil']).str.contains('present').astype(int).to_numpy()
      + pd.Series(low['streaks']).str.contains('irregular').astype(int).to_numpy()
      + pd.Series(low['pigmentation']).str.contains('irregular').astype(int).to_numpy()
      + pd.Series(low['dots_and_globules']).str.contains('irregular').astype(int).to_numpy()
      + pd.Series(low['regression_structures']).str.contains('absent').eq(False).astype(int).to_numpy())
resid = s - base
for v in np.unique(low['vascular_structures']):
    m = low['vascular_structures'] == v
    print('  %-20s n=%4d residual=%s' % (v, m.sum(), dict(zip(*np.unique(resid[m], return_counts=True)))))
# -> only 'dotted' and 'linear irregular' carry residual 2.
#    encode_level maps 'dotted' to level 1, so those cases are under-counted by 2.
PY

# F1 — encoder vs dataset score field, and the impact of correcting `dotted`
python3 - <<'PY'
import pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss

m    = pd.read_csv('data/manifests/primary_splits.csv')
full = pd.read_csv('data/Derm7pt/release_v0/meta/meta.csv')
cols = ['pigment_network','streaks','pigmentation','regression_structures',
        'dots_and_globules','blue_whitish_veil','vascular_structures']
raw  = dict(zip(pd.to_numeric(full['case_num'], errors='coerce').astype(int),
                [[str(v).lower() for v in r] for r in full[cols].to_numpy()]))
R    = np.array([raw[int(c)] for c in m['case_num']])
y    = m['y'].to_numpy()
tr, va, te = [(m['split'] == s).to_numpy() for s in ('train','valid','test')]

def enc_ship(v):            # current encode_level
    return 0 if 'absent' in v else (2 if ('irregular' in v or 'atypical' in v) else 1)
def row_ship(r):            # shipped everywhere
    return [enc_ship(v) for v in r]
def row_fix(r):             # shipped everywhere EXCEPT vascular, which credits 'dotted'
    return [enc_ship(v) for v in r[:6]] + [
        0 if 'absent' in r[6] else (2 if r[6] in ('dotted','linear irregular') else 1)]

def onehot(L):
    n, K = L.shape; O = np.zeros((n, K * 3))
    for j in range(K): O[np.arange(n), 3*j + L[:,j]] = 1
    return O

for tag, fn in [('SHIPPED', row_ship), ('CORRECTED', row_fix)]:
    L = np.array([fn(r) for r in R]); X = onehot(L)
    best = None
    for C in [0.01, 0.1, 1.0, 10.0]:
        lr = LogisticRegression(C=C, max_iter=5000).fit(X[tr], y[tr])
        ll = log_loss(y[va], lr.predict_proba(X[va])[:, 1])
        if best is None or ll < best[0]: best = (ll, C)
    lr = LogisticRegression(C=best[1], max_iter=5000).fit(X[tr], y[tr])
    # seven-point score. NOTE regression_structures is >0, dots_and_globules is ==2
    sc = (2*(L[:,0]==2) + (L[:,1]==2) + (L[:,2]==2) + (L[:,3]>0)
          + (L[:,4]==2) + 2*(L[:,5]==1) + 2*(L[:,6]==2))
    print('%-10s oracle=%.4f  derived-rule=%.4f'
          % (tag, roc_auc_score(y[te], lr.predict_proba(X[te])[:, 1]),
                    roc_auc_score(y[te], sc[te])))
# -> SHIPPED   oracle=0.9532  derived-rule=0.9470
# -> CORRECTED oracle=0.9555  derived-rule=0.9562   (== dataset field, confirming the mapping)
PY

# F3 — coverage per bank (the committed report only gives the schema-level 1.0)
python3 - <<'PY'
import json, sys; sys.path.insert(0, 'src')
from concept_cbm.schema import load_schema, guideline_coverage
recs  = load_schema()
banks = json.load(open('concepts/versions/bank_v1.json'))
crit  = list(dict.fromkeys(r.guideline_source.criterion_id for r in recs.values()))
for name in ['C1', 'C2', 'C3', 'C4']:
    sub = {cid: recs[cid] for cid in banks[name]}
    print(name, 'bank=%d' % len(banks[name]),
          'coverage=%.3f' % guideline_coverage(sub, crit)['coverage'])
PY

# F7 — R3 pruning both members of a duplicate pair
python3 - <<'PY'
import sys, numpy as np; sys.path.insert(0, 'src')
from concept_cbm.agent import compute_pruning_inputs, apply_pruning_rules
lv = np.random.default_rng(0).integers(0, 3, size=(200, 3)); lv[:, 2] = lv[:, 0]
inp = compute_pruning_inputs(lv, lv, ['a', 'b', 'c'],
        validation_accuracy_gain={'a': .5, 'b': .5, 'c': .5})
print(list(apply_pruning_rules(inp,
        {'R1_near_zero_variance': .02, 'R2_no_validation_contribution': .01,
         'R3_duplicate_definition': .90})))   # -> ['a', 'c']  both members pruned
PY

# §10.1 — referenced but absent
ls IMPLEMENTATION_PLAN.md   # -> No such file or directory
```

Test suite state at audit time: **132 passed** (`.venv/bin/python -m pytest tests/ -q`, 7.26s).

---

## 13. Recommended remediation order

### Blocking — required before any write-up

1. **Execute the §5.4 decision.** Compute profile consistency, choose A/B/C/D, record it in
   `reports/dataset_audit.md`, add it to `preregistration.md` §13 as an amendment, and apply the
   eligibility filter inside `faithfulness_test` so the 7 affected test cases are excluded (or
   retained under option A with the inconsistency rate disclosed).
   *(F2 — `faithfulness.py:297`)*
2. **Compute coverage per bank and test H2 as written** — on concept-level accuracy and
   guideline coverage, not classification AUROC. The untested comparison currently favours
   the baselines (C3 concept accuracy 0.577 vs C1 0.706, C2 0.664).
   *(F3 — `report.py:281`, `pipeline.py:210`)*

These two are what stand between the current draft and a defensible answer to RQ2/RQ3.

### High

3. **Fix the `vascular_structures` encoding** — add `dotted` to the atypical level, and correct
   the schema's over-claim that `arborizing` is atypical. Add a regression test asserting the
   encoded levels reconstruct `seven_point_score` (currently 94.8%). Expected effect is small
   (~0.009 AUROC) and will not change the gate, but the encoding is currently wrong.
   *(F1 — `data.py:53`, `schema.py:222`)*
4. **Remove or genuinely implement the `revise` action.** If no revision occurs, log the
   stage-4 flag as `flag`, not `revise`; extend `ACTIONS` only when a real revision is performed.
   *(F4 — `agent.py:723`)*
5. **Rebalance the random control** so both arms act on the same concept pool — either draw
   from the model's incorrect concepts, or apply the prevalence weighting the docstring already
   promises. *(F5 — `faithfulness.py:104`, `:11`)*

### Medium

6. **Wire `wilcoxon_paired` and `holm_correction` into `pipeline.py`**, or remove the §7.1
   claim that they were applied. Fix `n_resamples` to report the replicate count.
   *(F6 — `metrics.py:181`)*
7. **Make R3 prune the lower-priority member of a duplicate pair**, not both. *(F7 — `agent.py:430`)*

### Low

8. Write or delete `IMPLEMENTATION_PLAN.md`; reconcile the two novelty files against each other
   and against §3.6; correct the pipeline docstring to describe what actually happens; decide
   whether C2 is pruned and align `preregistration.md` §12 with the code; add
   `reports/reproducibility.md`. *(F8 — §10)*

---

## 14. Bottom line

The agent curation workflow, versioned edit log, multi-bank experimental design, and
intervention protocol are **genuinely implemented, honestly documented, and well tested**. That
is a substantial fraction of the proposal's methodological contribution and it should not be
discounted.

The central negative result is **sound**. The published seven-point rule (AUROC 0.956) outranks
every learned bottleneck (best 0.819) by a margin far outside the measured 0.050 tolerance.
That conclusion survives a corrected concept encoding, the Nápoles inconsistency constraint, and
the noise-floor analysis. The README's framing of it is appropriate, and the refusal to spin a
negative result is the strongest methodological feature of this work.

What is missing is the **other half of the claim**:

- **H2 was never tested as written.** The proxy that was run (classification AUROC) is a
  different estimand, and the data that *would* answer H2 favours the baselines: C3 scores
  0.577 concept accuracy against C1's 0.706 and C2's 0.664.
- **The §5.4 pre-registration gate was skipped**, so the primary faithfulness endpoint includes
  7 test cases the proposal explicitly requires be excluded.
- **Guideline coverage is reported as 1.0**, which describes the schema, not the banks. The
  proposed method covers **2 of 7** criteria — a fact that materially changes how the curation
  result should be read, and which is currently invisible in the committed reports.
- **The edit log records two `revise` actions that never occurred**, weakening the audit trail
  that is Contribution 2 in its entirety.

**So: the study has established that the bottleneck underperforms the rule, but has not yet
established anything about whether the agent-edited bank is better than the alternatives** —
which is the question the proposal was actually written to ask. Items 1–2 of §13 close that gap
and are a few hours of work. Item 3 is a correctness fix worth making regardless.

---

*Audit produced 2026-10-10 against run `2026-10-10T14:24:13`. No code, configuration, or
result artifact was modified in producing it.*

---

## 15. Remediation closure — 2026-10-10

This section records what happened when `reports/remediation_plan.md` was executed. It does
**not** rewrite the findings above; they stand as written against the baseline run
`2026-10-10T14:24:13`, whose artifact hashes are preserved in
`reports/pre_remediation_hashes.txt`.

**Re-run:** `2026-10-10T22:21:36`. **Tests:** 206 passed. **Splits:** train 369 / valid 79 /
test 79 (melanoma 106 / 23 / 22), after the §5.4 filter.

### 15.1 Closure status

| # | Severity | Finding | Status | Evidence |
|---|---|---|---|---|
| F2 | Critical | §5.4 gate never executed | **Closed** | Strategy C applied inside `build_primary_splits`; `data/manifests/excluded_inconsistent_cases.csv`; `reports/dataset_audit.md` §3; `preregistration.md` §13 A1 |
| F3 | High | H2 never tested as written | **Closed, but not answerable this run** | `report.bank_coverage`; `metrics.paired_concept_accuracy`; AUROC proxy relabelled `H2_classification` |
| F4 | High | `revise` records a decision that never happened | **Closed** | `revise` removed from `ACTIONS`; `edits.jsonl` now holds 0 `revise` rows and 1 `flag` |
| F5 | High | Random control one-directionally confounded | **Partially closed — the obvious fix is degenerate** | See §15.3 |
| F1 | Medium | Vascular encoding disagrees with the dataset | **Closed** | Encoded levels reconstruct `seven_point_score` on 1010/1010 cases (was 958/1011) |
| F6 | Medium | Wilcoxon + Holm never executed; `n_resamples` misreported | **Closed** | `primary_comparisons.json` → `statistics`; replicate count now correct |
| F7 | Medium | R3 prunes both members of a pair | **Closed** | Audit reproduction now yields 1 prune instead of 2 |
| F8 | Low | Documentation contradictions | **Closed** | `IMPLEMENTATION_PLAN.md`, `reports/reproducibility.md`, novelty files reconciled, `C2` aligned, pipeline docstring corrected |

### 15.2 The headline survived, and got stronger

| | Baseline run | Re-run |
|---|---|---|
| `C-Rule` AUROC | 0.956 | **0.973** |
| Best bottleneck | 0.819 (`C1_nn`) | **0.784** (`C1_nn`) |
| Gap | 0.137 | **0.189** |
| Measured tolerance | 0.0503 | 0.0604 |
| Gate branch | `BOTTLENECK UNDERPERFORMS PUBLISHED RULE` | unchanged |

The encoding fix (§5.3 of the audit predicted ~0.009 AUROC) and the §5.4 filter both moved in
the same direction: correcting `dotted` raises the derived rule's agreement with the
published score, and removing inconsistent profiles removes the annotation ceiling. The
negative result is not an artifact of either.

### 15.3 F5 is not fully closable as originally framed

The audit proposed restricting the random control to the concepts the model predicted
incorrectly. That was implemented and **it is degenerate**. The targeted arm corrects *every*
wrong concept, so its per-row count equals the size of the wrong-concept pool; a count-matched
draw from a pool of that size returns the identical set with probability 1. Every faithfulness
endpoint came back as `0.0000` with CI `[0.0000, 0.0000]` — a tautology, not a measurement.

**Exchangeability and matched count are mutually exclusive for a saturating treatment.** No
non-degenerate exchangeable control exists unless the treatment is changed to correct a fixed
*subset* of wrong concepts, which §6.8 B does not specify and which would be a protocol change
made after seeing results.

The primary endpoint therefore returns to §6.8 C's literal count-matched full-bank draw, and
the residual no-op rate is measured and reported per condition in `control_design` rather than
hidden. The endpoints are now real measurements: C1 +0.039 [−0.024, +0.104], C3 +0.017
[−0.041, +0.070], C1_nn +0.009 [−0.029, +0.044] — **all null**, as in the baseline run.

This is a partial closure and is labelled as one. The residual bias is a known limitation of
the protocol, stated in `README.md` and in `faithfulness.py`.

### 15.4 H2 could not be answered, and saying so is the result

`C2` and `C3` came out as the **same set of two concepts**. The guideline-conditioned and
unconstrained agents proposed the same five concepts; pruning reduced both arms to the same
two. The first post-remediation run printed `H2 concept accuracy C3-C2 = +0.0000`, which reads
as "no effect found" and is worse than useless — it is a statement about the design.

`evaluate_h2` now detects identical banks structurally and reports `NOT IDENTIFIABLE` with the
reason. **H2 remains untested, for a different reason than before**: not because the estimand
was wrong, but because this run cannot identify the effect.

Guideline coverage, which *is* identified, is now computed per bank and is unambiguous:

| Condition | Bank | Criteria covered | Coverage |
|---|---|---|---|
| `C1` | 7 | 7 / 7 | 1.000 |
| `C4` | 5 | 5 / 7 | 0.714 |
| `C2` | 2 | 2 / 7 | 0.286 |
| `C3` | 2 | 2 / 7 | 0.286 |

**The proposed method covers 2 of 7 guideline criteria.** The committed `coverage: 1.0` that
the audit called a constant of the schema is now labelled as such and no longer presented as a
condition metric.

### 15.5 What the corrected study says about the method

Read directly, the re-run is more negative than the baseline:

- concept accuracy **0.676 → 0.563** as curation prunes 7 concepts to 2;
- guideline coverage **7/7 → 2/7**;
- AUROC **0.770 → 0.719** (`C1` → `C3`), 0.784 → 0.725 for the neural variants;
- the best bottleneck is still far below the published rule (0.784 vs 0.973).

Nothing in this run supports the claim that guideline-conditioned agent curation improves
concept quality, coverage, or faithfulness. The proposal's §8 pre-authorizes reporting that.

### 15.6 A defect found by writing the fix

The §5.4 implementation's first version summed the forced-misclassification count once per
*case* instead of once per *profile*, which understated the hard-bottleneck ceiling at **0.405**
rather than 0.922. The measured value now reproduces the ~92% figure the proposal cites from
Nápoles, Grau & Salgueiro (0.9218 on the full dataset). It is worth recording that the gate
that was supposed to catch a miscount only caught it because a test asserted the published
figure rather than a self-consistent one.

### 15.7 Residual open items — closure status

Four items were open at the end of the first remediation pass. All four have now been worked;
two are closed, two are closed as **bounded negatives** with a measured basis rather than as
fixes.

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | **F5** — control-arm confound | **Bounded, not eliminated** | Secondary endpoint added under pre-registration A10 |
| 2 | **H2** — not identifiable | **Bounded negative, measured** | `reports/agent_sensitivity.md`; pre-registration A11/A12 |
| 3 | **No clean-environment rerun** | **Closed** | `reports/reproducibility.md` §9 |
| 4 | **No verified citation** | **10 of 14 verified; 4 need a human** | `reports/citation_verification.json` |

**1. F5 — bounded.** The confound is real and is now quantified rather than argued. A
secondary endpoint was added in which both arms correct exactly one wrong concept, so
intervention count is matched *and* every intervention is a genuine correction — impossible
for the saturating primary treatment, which is why the pre-registered endpoint was left in
place. For `C3` the confound-free estimate **flips sign** relative to the biased primary
(+0.0167 → −0.0476), which is direct evidence the bias is a real property of the design; the
interval is far too wide to support either sign. Eligibility is 72% for `C1` and 16% for
`C3`, matching the pre-committed estimates. The primary retains its upward bias, and that
remains a stated limitation. **Not closable without a protocol change to the treatment
definition.**

**2. H2 — bounded negative.** The diagnosis changed during this work and the first diagnosis
was wrong. `C2` and `C3` were attributed to a guideline-insensitive 3B model; the real cause
is that **the backend is not deterministic at temperature 0**. Eight identical prompts produce
five distinct outcomes including two schema failures, and across 10 draws every guideline
variant yields 3–5 different selections with bank sizes from 1 to 7. The guideline variants'
distributions overlap: P(real = none) = 1.00, P(real = distractor) = 0.70.

H2 is therefore **not identifiable for a measured reason** — the agent's output is dominated
by sampling noise, so the two arms cannot be separated for any reason attributable to
guidance. No claim about the value of guideline conditioning is supported by this pipeline.
This bounds *this* pipeline at *this* model scale and is not evidence about guidelines in
general. Pre-registration A11 asserted determinism; that premise was falsified, recorded in
A12, and the experiment was redesigned with the interpretation fixed before re-running.

**3. Clean-environment rerun — closed.** The documented reproduce command could not work:
`environment.lock` pinned `torch==2.14.1+cpu`, which does not exist on PyPI, and uv's
index-priority rule meant no in-file index directive could fix it. A fresh venv built from the
corrected lock alone reproduces the study: all versions identical, and **6 of 8 artifacts
byte-identical**, the other 2 (edit log, traces) identical once their embedded timestamps are
excluded. See `reports/reproducibility.md` §9.

**4. Citations — 10 of 14 verified.** Verified by exact identifier only, requiring title, first
author and year to agree. Bibliographic *search* was rejected after it returned a 2026 SSRN
paper for Koh (2020), a 2022 follow-up for Adebayo (2018), and a laser-physics paper for a
guessed arXiv id. Four references remain unverified and need a human: **Argenziano 1998**,
which determines the `MAJOR_CRITERIA` weighting in `schema.py` and therefore keeps its
`CITATION UNVERIFIED` marker; Oikarinen's venue; and two retired tracks (BI-RADS, ISIC).
Verification establishes that the works *exist*; it does **not** verify the
characterisations written about them, which came from search output rather than full texts.

**A consequence worth recording.** The nondeterminism finding (item 2) narrows a claim this
audit's §11 praised. Contribution 2 is "auditable agent editing", and the edit log's upstream
decisions are **not reproducible without `concepts/agent_cache.json`**. The log is auditable
in form but not in substance. That was disclosed qualitatively; it is now measured.

