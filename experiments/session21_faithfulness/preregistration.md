# Session 21 preregistration — Faithfulness of the committed C3 concept-bottleneck explanations

Status: **frozen before execution.** This document was written before any Session 21 endpoint was
computed. The two planning-phase probes described in §12 were run to calibrate instrument
tolerances only; no endpoint value was read before this file was written.

Condition under audit: **C3** (primary), **C4** (secondary, unedited-bank twin). The audited
artifact is the *shipped* explanation file `reports/prospective_v2/explanation_traces.jsonl`
(80/80 test-split traces, sha256 `b04c78f1a236d0754ee0f2671f556fca0d9aefa749c1e600ba3f847dba2f68d8`).

This session is **not** a rerun of existing results:

* the Session-7 trace audit established *internal/replay consistency* (each displayed field
  recomputes from the stored model outputs, 80/80, 40 checks + 6 narrative checks, 349-case
  mutation suite);
* H3/A15 established *sensitivity* (the head's output responds to concept-vector edits).

Neither establishes that the displayed per-concept contributions and the displayed prediction
predict the *measured* effect of concept-level interventions, nor whether the displayed fields
are *sufficient* to reconstruct the prediction. That is what this session measures.

---

## 1. Scope and claims under audit

The trace claims audited here, field by field:

| # | claimed in trace | fields | new test in this session |
|---|---|---|---|
| 1 | predicted class, melanoma probability, logit | `prediction.*` | recompute from frozen model (gate) and reconstruct from displayed fields only (P2) |
| 2 | concept level + confidence | `concepts[].predicted_level/confidence` | reproduce exactly (gate); sufficiency of these fields (P2) |
| 3 | per-concept contributions to the logit | `contribution_to_logit.per_concept` (intercept split `b/K` stated in `method`) | predict measured delta-logit under controlled substitution (P1) |
| 4 | correction counterfactual | `correction.*` | recompute exactly; predict from stored contributions (P1) |
| 5 | guideline references, localization refusal, limitations, narrative | `guideline_references`, `localization`, `limitations`, `narrative` | not re-measured here: covered by the Session-7 checks (hash-cited), and they contain no quantitative mechanism claim beyond the fields above |

Definitions:

* **Performance** = classification accuracy/AUROC. Prior sessions.
* **Concept accuracy** = concept-level hit rates. Prior sessions.
* **Plausibility** = whether a human finds explanations persuasive. **Not measured in this
  session; no human study exists.**
* **Completeness** = whether the claimed explanation covers the mechanism that produced the
  output. This session measures a falsifiable version: prediction is a function of the bank
  concepts only (S2), no off-bottleneck path exists (structural check, S2).
* **Sensitivity** = output response to edits. Measured by A15; reused only as context.
* **Faithfulness** (this session) = layered:
  * **A — mechanism closure:** every quantitative claim the trace makes about the prediction
    is recomputable from the frozen model and the stored inputs, and the *stored* per-concept
    contributions predict the *measured* change in the logit when a concept block is replaced
    by a controlled substitute.
  * **B — display sufficiency:** the fields a reader actually sees (predicted level and
    confidence per concept) reconstruct the prediction to a quantified gap.
  * **C — necessity/completeness and edit traceability** (secondary): prediction is a function
    of the displayed concept representation only (S2); the C4→C3 bank edit is visible in the
    explanation outputs (S3).

## 2. Audited mechanism and exact inputs

Mechanism (deterministic; `configs/prospective_v2.json`): frozen ResNet-50
(IMAGENET1K_V1) → train-only 128-component scaler+PCA projection → one multinomial logistic
head per concept (3-level for `pigment_network`, `dots_and_globules`; 2-level for
`blue_whitish_veil`) → soft (K,3) probabilities → logistic label head on the flattened (9,)
tensor. Hard bottleneck: the label head consumes only concept probabilities.

Inputs (sha256 recorded in the ledger):

| input | path | sha256 (first 12) |
|---|---|---|
| shipped traces (audited artifact) | `reports/prospective_v2/explanation_traces.jsonl` | `b04c78f1a236` |
| test features (X only) | `data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz` | `423656d8213c` |
| train features | `data/features/train_b26986b30912_resnet50_lvl3_af9820c4.npz` | `98a38530901c` |
| valid features | `data/features/valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz` | `7dd19e23ed12` |
| C3 checkpoint | `experiments/prospective_v2/checkpoints/C3.npz` | `a788536d38a3` |
| C4 checkpoint | `experiments/prospective_v2/checkpoints/C4.npz` | `bad45aedf5e0` |
| X1 checkpoint (= C3) | `experiments/prospective_v2/checkpoints/X1.npz` | `a788536d38a3` |
| X2 checkpoint (order control) | `experiments/prospective_v2/checkpoints/X2.npz` | `68924d25a87b` |
| bank set | `concepts/versions/bank_v3_prospective.json` | `59c316c11593` |
| run config | `configs/prospective_v2.json` | `df83379bd5af` |
| governing protocol | `configs/preregistration_v2.md` | `f24b53319fad` |

Model reconstruction path: the *production* fitting code
(`experiments.run_linear_cbm`, the code path that generated the shipped traces), applied to
cached arrays: fit projection on train X; tune C and fit concept heads on train levels with
validation levels; tune label C and fit the label head on the train concept tensor. Test
levels and test labels are **not** supplied (unused placeholder arrays); the test split
contributes its `X` feature matrix only.

## 3. Data-access declaration

* **New test outcome-label reads: 0.** No file containing test `y` is opened; `meta.csv`,
  `primary_splits.csv`, and `data.load_metadata` are not read by any Session-21 script.
* **New test concept-annotation reads: 0.** Annotations used (P1 correction check) are read
  from the `concepts[].annotated_level` fields of the already-shipped trace artifact.
* **Test feature reads: 1** (`X` array of the test feature cache, at execution).
* Test split was read in prior sessions (E3 confirmatory evaluation and the Sessions 8+
  pipeline; `test_read_count: 1` in `experiments/session17_e3/hash_ledger.json`). Session 21
  adds no label read.
* Train and validation labels are read for fitting/tuning; this is not held-out access
  (validation-only model selection is the frozen protocol).

## 4. Primary endpoint family (fixed in advance; no multiplicity correction within the family)

### P1 — mechanism closure (verification with falsification fixtures)

For every case *i*, concept *j*, and every schema-valid level *ℓ* of concept *j*:

    claimed Δlogit(i,j,ℓ)   = w_j[ℓ] + b/K − c_ij
    measured Δlogit(i,j,ℓ)  = logit(p after one-hot block j → ℓ) − logit(p)

where `c_ij` is the **stored** per-concept contribution from the trace, `w_j[ℓ]` and `b` are
the frozen label head's weights and intercept, and `K` is the bank size. The same formula is
evaluated for (a) mask-to-neutral (ℓ = neutral level 1, the A15 anchor), and (b) the trace's
own correction counterfactual (`Σ over wrong j of (w_j[annotated] + b/K − c_ij)`).

Closure holds iff `|measured − claimed| ≤ 1e-12` for every pair. **Expected exact** (the
contributions are a linear decomposition and both sides are evaluated in the identical
reproduced pipeline). The scientific value of P1 is not the expectation but the falsification
fixtures (§6): a harness that cannot fail carries no information, so the fixtures must fail it.

### P2 — display sufficiency (measurement; no threshold)

Reconstruct the concept tensor from displayed fields only, then both rules:

* **R1 (primary):** `p̂_j =` one-hot at the displayed level; remainder zero.
* **R2 (secondary):** `p̂_j[displayed] = displayed confidence`; remaining mass `1 − conf`
  spread uniformly over the other schema-valid levels.

Report per case: `Δlogit = logit(p̂) − logit(p)`, `Δprob = σ(logit(p̂)) − σ(logit(p))`,
class flip, and the per-concept display loss (R1 with only block *j* rewritten). Aggregate as
median [IQR], min, max, mean, mean |·|, and flip counts. Also report the on/off-manifold
displacement profile (existing `faithfulness.displacement_profile`). No pass/fail threshold
exists for P2; every outcome (including a null gap) is reported.

## 5. Secondary endpoints

* **S1 — rank agreement (presentational diagnostic).** For each case: displayed contributions
  `c_j` vs mask-to-neutral effects `m_j = logit(mask_j) − logit(p)`; top-1 agreement with
  deterministic `argmax` (first index on ties) and Kendall τ (3 items). Permutation null:
  1000 within-case relabelings of the concept vector (seed 7), empirical p for top-1
  agreement and mean τ. Also reported against the display-reconstruction effects
  `d_j = w_j[ℓ̂_j] + b/K − c_ij`. Labelled: a presentational property, **not** a mechanism
  violation (the intercept convention `b/K` and the neutral reference both move ranks).
* **S2 — necessity/completeness.** 100 cross-case permutations (seed 7) of the concept tensor:
  class-flip rate and Δlogit distribution per draw; all-neutral collapse; and the structural
  no-leakage verification (label head input width is exactly `3K`; only per-concept heads and
  the label head exist; nothing consumes image features at inference).
* **S3 — C4 arm (unedited bank, edit traceability).** Refit C4 (7 concepts) test-free; verify
  checkpoint equality. Compare C3 vs C4 on the 3 shared concepts: predicted-level agreement,
  probability differences; prediction divergence `Δlogit = logit_C4 − logit_C3` decomposed
  exactly into *shared-head divergence* `Σ_shared (c4_j − c3_j)` and *pruned-block
  contribution* `Σ_pruned c4_j`; class-flip counts. C4's correction counterfactual is **out
  of scope and declared as such**: it requires annotations of the four pruned concepts, which
  exist only in files that also carry test labels.
* **S4 — coverage pointer.** The narrative layer and structural fields are already audited
  (80/80, `reports/prospective_v2/explanation_trace_audit.json`); cited, not re-run.

## 6. Controls and falsification fixtures (must fail the harness)

Run in-session before the real endpoints; each fixture must produce a maximum P1 violation
`> 1e-3` (true pipeline errors are order 1e-1..1; the closure tolerance is 1e-12):

1. permuted stored claims: `c_ij` replaced by the next case's contribution for the same concept;
2. zeroed stored claim for one concept;
3. sign-flipped stored claim;
4. alternative heads: a concept-ignoring stub (output independent of the tensor — the exact
   null of a faithful mechanism), and a block-constant (level-invariant) stub.

If any fixture is *not* detected, the harness is declared unable to fail and the session
reports this rather than a pass.

## 7. Uncertainty, multiplicity, resampling unit

Deterministic model: P1/closure and reproduction carry no sampling uncertainty (reported
exact). Distributional summaries of P2/S1/S2 carry bootstrap-over-cases intervals
(2000 resamples, seed 0; percentile method from `metrics.bootstrap_mean_ci`). Multiplicity:
the primary family has two endpoints, both reported with no correction; secondary endpoints
are Holm-corrected only where a permutation p-value exists (S1). Resampling unit = case
(one image); Derm7pt has no patient identifier, so **no patient-level claims are made**.
Prefix-cluster sensitivity is **not computable under §3** (the grouping variable lives only in
files that also carry test labels); this is declared, not approximated.

## 8. Exclusions and failure handling

* No case may be excluded to improve a result. The only exclusion rule is the frozen split
  itself (already reflected in the shipped traces).
* Gate failure (any reproduction mismatch beyond §9 tolerance, any checkpoint-coefficient
  mismatch, or any undetected fixture) **aborts the study**; nothing is reported as a result.
* If endpoints disagree with their own internal identities beyond tolerance, both the value and
  the contradiction are reported.

## 9. Reproduction gate (bit-for-bit) and tolerances

The refit must reproduce every stored trace field: predicted levels exact (240/240);
`confidence`, `prediction.target_class_logit`, `prediction.probability_of_melanoma`,
`contribution_to_logit.per_concept`, `correction.probability_after_correction` all `≤ 1e-12`;
class flags and correction counts exact. Refit coefficients must equal the C3 checkpoint
arrays and the C4 refit must equal the C4 checkpoint arrays (both `≤ 1e-12`). The X2
order-control identity (X2 label head = C3 label head under the recorded bank permutation,
concept heads exactly equal) must hold `≤ 1e-12`.

Tolerances were calibrated by planning-phase pilot probes (§12) at the reported operating
scale: status is PASS/FAIL at these numbers.

## 10. Deliverables

* `experiments/session21_faithfulness/preregistration.md` (this file; hashed into the ledger)
* `experiments/session21_faithfulness/gate.json` — reproduction + fixture results
* `experiments/session21_faithfulness/closure_pairs.csv` — P1 per (case, concept, level)
* `experiments/session21_faithfulness/display_reconstruction.csv` — P2 per case
* `experiments/session21_faithfulness/rank_agreement.csv` — S1 per case
* `experiments/session21_faithfulness/necessity.csv` — S2 per draw × case
* `experiments/session21_faithfulness/c4_comparison.csv` — S3 per case
* `experiments/session21_faithfulness/endpoints.json` — all aggregates, seeds, definitions
* `scripts/session21_faithfulness.py` (execution; `--dry-run` = gate only)
* `scripts/session21_faithfulness_verify.py` (independent re-derivation, read-only)
* `tests/test_session21_faithfulness.py`
* `reports/session21_faithfulness_results.json`, `reports/session21_faithfulness_results.md`
  (16-section report), `reports/session21_hash_ledger.json`, `summary21.md`

## 11. Integrity rules

Additions only. No `git add/commit/stash/reset/checkout/restore`; no file deleted or renamed.
`reports/final_research_verdict.md` and `reports/experiment_status_table.md` (staged mid-edit)
and every existing artifact stay byte-for-byte unchanged; the pre-existing dirty tree is
preserved and re-checked after execution. All new artifacts are hashed into the ledger with
the exact commands run and the tests actually executed. Test-access counters (§3) are recorded
in the ledger and the results JSON.

## 12. Planning-phase disclosure (instrument calibration)

Two probes were run during planning, before this file was written: (i) the refit path
reproduced the shipped traces to ≤ 1.1e-16 on all model fields; (ii) falsification fixtures
deviate from claims by ≥ 1e-3; (iii) C4 refit equals its checkpoint exactly. These calibrated
§9/§6 thresholds only. No P2/S1/S2/S3 endpoint value was inspected before this file.

## 13. Amendment rule

Once execution begins, nothing in this file changes. Any post-execution change requires a new
appended amendment document stating what changed and why; results are reported only against
the frozen version, whose sha256 is recorded in the ledger.
