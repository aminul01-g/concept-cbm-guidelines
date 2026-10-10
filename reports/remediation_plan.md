# Remediation Plan — `proposal_compliance_audit.md`

**Created:** 2026-10-10
**Status:** Awaiting execution approval
**Audit remediated:** `reports/proposal_compliance_audit.md`
**Proposal:** `Final_Research_Proposal_Guideline_Conditioned_CBM.md`
**Baseline run:** `2026-10-10T14:24:13` (hashed in Phase 0)

---

## 0. Locked decisions

Two decisions were taken before writing this plan and are treated as settled input:

| Decision | Choice | Rationale |
|---|---|---|
| **Scope** | **Full re-run (Phase 0–8)** | The §5.4 gate cannot be executed without one. A pre-registration that was never executed is not fixable retroactively. |
| **§5.4 strategy** | **Option C — asymmetric `Derm7pt+`** | Removes the hard-bottleneck ceiling while retaining **100% of melanoma cases in every split**. Option B, though the most symmetric, halves the melanoma count and inflates the AUROC standard error by ~37% on a study that already withdrew `H1` for insufficient power. |

### 1.1 Verified consequences of Option C

Measured directly from `data/manifests/primary_splits.csv` against the raw categorical vocabulary in `meta.csv`:

| Split | n before → after | Melanoma before → after | Prevalence before → after | Dropped |
|---|---|---|---|---|
| train | 431 → **371** | 106 → **106** (100% retained) | 24.6% → 28.6% | 60 |
| valid | 93 → **77** | 23 → **23** (100% retained) | 24.7% → 29.9% | 16 |
| test | 91 → **79** | 22 → **22** (100% retained) | 24.2% → 27.8% | 12 |
| **total** | 615 → **527** | 151 → **151** | — | 88 |

| Metric | Option A (raw) | Option B | **Option C (chosen)** |
|---|---|---|---|
| Test n | 91 | 68 | **79** |
| Test melanoma | 22 | 11 | **22** |
| Test prevalence | 24.2% | 16.2% | **27.8%** |
| Approx. AUROC SE | 0.069 | 0.095 | **0.070** |
| Hard-bottleneck ceiling | 92.4% | 100% | **100%** |

The 92.4% ceiling independently reproduces the proposal's cited figure of ~92.1%
(§5.1), which validates both the calculation and the citation.

---

## 2. Two constraints discovered during planning

These were **not** in the audit. Both change how the work must be sequenced.

### 2.1 The feature cache will not invalidate on an encoding change — CRITICAL

`features.cache_path` (`features.py:69`) builds the cache key as:

```
{split}_{digest}_{backbone}_lvl{n_levels}.npz
```

- `digest` is a hash of **split membership only** (`split_digest`, `features.py:63`).
- `n_levels` is `CFG["concept_levels"]`, which is always `3`.

The `.npz` files store the encoded concept array `c`. **Changing the semantics of
`encode_level` therefore does not change the cache key**, so Phase 2 would silently reuse
stale concept labels and the entire study would re-run on old data while appearing to
succeed.

Six orphaned pre-digest `.npz` files from an earlier run are already present in
`data/features/`, confirming cache-key churn has happened before without cleanup.

**Consequence:** Phase 1 must complete before Phase 2. This is not optional ordering
preference.

### 2.2 The agent cache *will* invalidate — expected and correct

`agent._cache_key` (`agent.py:568`) hashes backend + model + **prompt**. The proposal prompt
embeds training-set prevalence (`build_propose_prompt`, `agent.py:168-170`), which depends on
the encoding. A corrected encoder therefore produces different prompts and fires fresh LLM
calls.

Confirmed available: `local/qwen2.5:3b` **is pulled** and the Ollama server responds on
`localhost:11434`, so the re-run is safe.

**Consequence:** the agent may select a **different bank**. C3 and C4 results will not be
comparable to the baseline run. This must be disclosed rather than presented as an effect of
the fixes.

---

## 3. Execution phases

### Phase 0 — Safety rails

*Runs before any code change. No source files modified.*

| # | Action | Artifact |
|---|---|---|
| 0.1 | SHA-256 the committed baseline results: `results_test.csv`, `primary_comparisons.json`, `edits.jsonl`, `manifest.json`, `bank_v1.json`, `explanation_traces.jsonl` | `reports/pre_remediation_hashes.txt` |
| 0.2 | `git init` + initial commit of the current state | git history |
| 0.3 | Write `IMPLEMENTATION_PLAN.md` recording decisions D1–D6 | `IMPLEMENTATION_PLAN.md` |

**Why 0.3 is here and not in Phase 7.** `IMPLEMENTATION_PLAN.md` is cited seven times across
`README.md`, `data.py:3`, `config.py:49`, `schema.py:40` and `reports/novelty_search.md:107`
as the authority for locked decisions, but the file does not exist. Writing it now resolves
F8.1 substantively; stripping the references would only remove a useful record.

---

### Phase 1 — Cache correctness gate

*Blocks Phases 2 and 8.*

| # | Change | File | Rationale |
|---|---|---|---|
| 1.1 | Add `encoding_version` to the feature cache key, derived from a hash of the encoding mapping table | `features.py:69` | §2.1 |
| 1.2 | Delete the six orphaned pre-digest `.npz` files | `data/features/` | §2.1 |
| 1.3 | Test: same split + different encoding version ⇒ different cache path | `tests/test_splits_and_encoding.py` | §2.1 |

---

### Phase 2 — F1: correct the vascular encoding

| # | Change | File |
|---|---|---|
| 2.1 | Replace substring matching with an explicit per-concept mapping table; `dotted` → level 2 | `data.py:53-67` |
| 2.2 | Correct the schema definition — remove the `arborizing` over-claim | `schema.py:222` |
| 2.3 | New test: encoded levels reconstruct `seven_point_score` on ≥99% of cases | `tests/test_splits_and_encoding.py` |
| 2.4 | Update the existing `("arborizing", 1)` parametrization | `test_splits_and_encoding.py:28` |

**Two errors in opposite directions**, both established by residual analysis against
`meta.csv`:

| Raw value | n | Dataset credits | Encoder produces |
|---|---|---|---|
| `dotted` | 53 | **+2** | **0** ✗ under-count |
| `linear irregular` | 18 | +2 | +2 ✓ |
| `arborizing` | 31 | +0 | +0 ✓ (but schema wrongly calls it atypical) |

**Verification target:** derived rule 0.9470 → **0.9562**, exactly reproducing the dataset's
`seven_point_score`. Expected effect on the gate is small (~0.009 AUROC against a 0.137 gap);
this is a correctness fix, not a result-changing one.

---

### Phase 3 — F2: execute the §5.4 gate

*The blocking item. Ends the Critical finding.*

| # | Change | File |
|---|---|---|
| 3.1 | `inconsistent_profiles()` — group cases by concept vector, flag groups with conflicting labels | `data.py` (new) |
| 3.2 | `CFG["inconsistency_strategy"] = "C"`, `CFG["inconsistency_filter"] = "asymmetric"` | `config.py` |
| 3.3 | Hard error unless the strategy ∈ {A,B,C,D} **and** matches the pre-registration | `data.py` (new) |
| 3.4 | Apply the filter inside `build_primary_splits` so the manifest records the **filtered** case list and the excluded image IDs | `data.py:182` |
| 3.5 | Keep all melanoma; re-assert split disjointness **after** filtering | `data.py:149` |
| 3.6 | Exclude inconsistent profiles from the faithfulness eligibility mask | `faithfulness.py:297` |
| 3.7 | Regenerate `dataset_audit.md` with the strategy, per-split counts, and the 92.4% → 100% ceiling | `scripts/make_dataset_audit.py` |
| 3.8 | Append the decision to `preregistration.md` **§13 Amendments** with date and rationale | `configs/preregistration.md` |

**Ordering note.** Phase 3 runs *after* Phase 2 deliberately. The inconsistency rate is
computed from encoded levels, so applying the §5.4 filter before the encoder fix would define
eligibility against a concept representation that no longer exists.

**Requirement 3.4 is not cosmetic.** §5.4 item 4 requires *"the chosen filter (or lack
thereof), the list of excluded image IDs, and the rationale"* to be released with the split
manifests. Filtering outside `build_primary_splits` would write a manifest describing cases the
study did not train on.

---

### Phase 4 — F3: test H2 as written

| # | Change | File |
|---|---|---|
| 4.1 | Compute guideline coverage **per bank**; return `{C1: 1.00, C2: 0.71, C3: 0.29, C4: 0.43}` | `report.py:278` |
| 4.2 | Add a paired bootstrap on **concept accuracy** (C3 vs C1, C3 vs C2) — the estimand H2 actually names | `metrics.py` |
| 4.3 | Rename the existing classification comparison to `H2_classification` so it cannot be read as H2 | `pipeline.py:210` |
| 4.4 | Tests: coverage is bank-dependent; remove the schema-only `coverage == 1.0` assertion | `tests/test_schema_and_agent.py:80` |

**The comparison that must be run.** H2 claims superiority on *concept-level performance* or
*guideline coverage*. On the committed run the untested data already favours the baselines:

| Condition | Bank | Concept accuracy | Concept F1 |
|---|---|---|---|
| C1 | 7 | 0.706 | 0.548 |
| C2 | 5 | 0.664 | 0.572 |
| **C3** | **2** | **0.577** | 0.549 |

This phase is expected to produce an unfavourable result for the proposed method. That is a
finding, not a failure of the phase.

---

### Phase 5 — F4 / F5: audit trail and control integrity

| # | Change | File |
|---|---|---|
| 5.1 | Remove `"revise"` from `ACTIONS`; emit stage-4 flags as a distinct `"flag"` action | `agent.py:39, 723` |
| 5.2 | Draw random-intervention controls from the model's **incorrect** concepts only, making both arms exchangeable | `faithfulness.py:104` |
| 5.3 | Correct the docstring that claims prevalence weighting, or implement it | `faithfulness.py:11` |
| 5.4 | Tests: no `revise` row is ever emitted; control arm draws only from incorrect concepts | `tests/test_faithfulness.py`, `test_schema_and_agent.py` |

**Why 5.1 matters beyond bookkeeping.** `concepts/edits.jsonl` is the sole evidence for
Contribution 2 (§4, "Auditable agent editing"). It currently contains two `revise` rows that
record a decision which never occurred — no LLM call, no content change. A reviewer reading
`action: revise` will infer content revision.

**Why 5.2 matters.** The targeted arm corrects only concepts the model got wrong; the random
arm draws uniformly from all concepts, so roughly two-thirds of each draw is a no-op. The
comparison is therefore biased toward H3. H3 came out null in the baseline run, so the bias
did not manufacture a false positive — but the design would not survive a positive result.

---

### Phase 6 — F6 / F7: statistics and pruning

| # | Change | File |
|---|---|---|
| 6.1 | Call `wilcoxon_paired` across the five seeds and `holm_correction` across secondary comparisons | `pipeline.py` |
| 6.2 | Fix `n_resamples` to report the bootstrap replicate count, not the eligible-case count | `metrics.py:181` |
| 6.3 | Make R3 prune only the **lower-priority** member of a duplicate pair | `agent.py:430` |
| 6.4 | Test: a duplicate pair yields exactly one prune, not two | `tests/test_schema_and_agent.py` |

**Note on 6.1.** Both functions are already implemented and unit-tested; they are simply never
called. Either call them or delete the §7.1 claim that the correction was applied. Calling them
is preferred.

---

### Phase 7 — F8: documentation

| # | Action | File |
|---|---|---|
| 7.1 | Reconcile the two `novelty_search.md` files and align them with §3.6's "search completed" claim | root + `reports/` |
| 7.2 | Correct the pipeline docstring: test-split features **are** extracted before curation | `pipeline.py:6-9` |
| 7.3 | Decide whether C2 is pruned or unpruned; align `preregistration.md` §12 with the code | `pipeline.py:88` |
| 7.4 | Add `reports/reproducibility.md` (required by §12 and O7) | `reports/` |
| 7.5 | Update the `README.md` headline with post-fix numbers | `README.md` |

---

### Phase 8 — Re-run and re-audit

| # | Action |
|---|---|
| 8.1 | `run_study()` — features re-extract under the new cache key; agent re-runs |
| 8.2 | `pytest tests/ -q` — expect 132+ passing, with several tests updated by Phases 2–6 |
| 8.3 | Re-run **every §12 reproduction command** from the audit against the new artifacts |
| 8.4 | Diff new results against the Phase 0.1 hashes; record what changed and why |
| 8.5 | Update `reports/proposal_compliance_audit.md`: severity table and per-finding closure evidence |

---

## 4. Expected outcomes

Stated in advance so that movement is attributable rather than surprising.

| Artifact | Expected | Reason |
|---|---|---|
| `C-Rule` AUROC | ~unchanged (0.956) | Read from the dataset score field, which the encoder fix reproduces exactly |
| Gate branch | likely unchanged | 0.009 encoding effect against a 0.137 gap |
| Splits | train 371 / valid 77 / test 79 | Option C |
| `oracle` | may shift | Depends on the corrected `dotted` encoding |
| **C3 / C4** | **not comparable to baseline** | Agent re-runs against changed prevalence; may select a different bank (§2.2) |
| C3 concept quality | expected worse than C1/C2 | Already 0.577 vs 0.706 / 0.664; previously untested (Phase 4) |
| C3 coverage | 0.286 → likely lower | Bank is 2 of 7 criteria (§4.1) |
| Faithfulness endpoint | wider CI | Test n falls 91 → 79 |

**Pre-committed interpretation.** The headline negative result — that the published seven-point
rule outranks every learned bottleneck — survived every check in the audit, including a
corrected encoding. It is expected to survive this remediation. What remediation should change
is the *completeness* of the answer: whether the agent-edited bank is better or worse than the
alternatives on concept quality and coverage, which has never been tested.

---

## 5. Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | The agent selects a different bank, so C3/C4 move for reasons unrelated to the fixes | Phase 0.1 hashes + §13 amendment record the cause; §4 states it in advance |
| R2 | Test n falls to 79; CIs widen and H2's concept-level test may be underpowered | Reported as a limitation, not retried. `H1` was already withdrawn for the same reason — repeating that pattern is consistency, not failure |
| R3 | Prevalence shifts 24.2% → 27.8%, changing every metric's class balance | All comparisons restricted to the new run; never mix with baseline numbers |
| R4 | Feature-cache staleness silently invalidates the entire run | Phase 1 gate; test 1.3 |
| R5 | Phase 4 produces an unfavourable result for the proposed method | Pre-committed in §4 as the expected outcome; §8 of the proposal pre-authorizes negative findings |
| R6 | Amending a pre-registration after seeing results is itself a validity threat | The §5.4 decision is protocol-driven, not result-driven; its rationale (92.4% ceiling) is independent of any model score. Recorded transparently in §13 with date |

---

## 6. Definition of done

- [ ] All eight findings (F1–F8) closed with evidence, or explicitly re-scoped with a reason
- [ ] §5.4 strategy recorded in both `reports/dataset_audit.md` and `preregistration.md` §13
- [ ] Excluded image IDs released with the split manifests (§5.4 item 4)
- [ ] H2 reported on concept-level accuracy **and** coverage, with CIs
- [ ] `concepts/edits.jsonl` contains no action that did not occur
- [ ] §7.1 statistical plan either executed or its claim removed
- [ ] Full test suite passing
- [ ] Every §12 reproduction command in the audit re-run against new artifacts
- [ ] `README.md` headline matches the re-run numbers

---

*Plan prepared 2026-10-10. No source file, configuration, or result artifact was modified in
producing it; the audit's severity table is unchanged by this document.*
