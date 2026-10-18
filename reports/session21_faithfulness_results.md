# Session 21 — Faithfulness Evaluation of the Committed C3 Explanations

**Date:** 2026-10-18
**Git state:** branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` — unchanged
before, during, and after this session. No commit, amend, tag, branch, reset, stash, or revert
was performed. No pre-existing artifact was edited, moved, or overwritten.
**Session type:** executed measurement. The protocol was frozen in
`experiments/session21_faithfulness/preregistration.md` (sha256 `3cb26bbf…`) before any endpoint
was computed; all endpoints below are produced by `scripts/session21_faithfulness.py` and
re-derived by `scripts/session21_faithfulness_verify.py` (60/60) and
`tests/test_session21_faithfulness.py` (11/11).
**Access discipline:** the test split contributed its feature matrix once (`X` key only).
Zero test outcome labels, zero test concept annotations, and zero split-manifest reads from disk.
Test annotations used in interventions come from the shipped trace artifact itself.

---

## 1. Objective

Measure whether the concept-bottleneck explanations the project ships — the committed C3 trace
artifact `reports/prospective_v2/explanation_traces.jsonl` — are faithful to its own model: do
its displayed per-concept values and contributions describe what the trained network actually
computes? This is a faithfulness question, not plausibility (no human study exists); no new
outcome labels are read, and no claim about clinical validity is made or implied.

Deliverables produced (all new files): this report; `experiments/session21_faithfulness/`
(preregistration, gate, endpoints, seven CSVs); `reports/session21_faithfulness_results.json`;
`scripts/session21_faithfulness.py`; `scripts/session21_faithfulness_verify.py`;
`tests/test_session21_faithfulness.py`; `reports/session21_hash_ledger.json`; `summary21.md`.

## 2. Audited artifact and model provenance

- **Artifact:** 80 C3 explanation traces (test split), sha256 `b04c78f1…`, committed during the
  prospective-v2 run.
- **Model:** the traces were produced by condition C3 (`bank_v3_prospective`: pigment_network,
  dots_and_globules, blue_whitish_veil). No fit for C3 exists besides its checkpoint
  (`experiments/prospective_v2/checkpoints/C3.npz`, sha256 `a788536d…`), so the audit rebuilds
  it with the production fitting path — `experiments.run_linear_cbm` — from the cached feature
  matrices: train/valid arrays for fitting, the test feature matrix for scoring, placeholder
  zeros for test labels/levels that the path must not read. The gate (Section 5) proves the
  rebuild is bit-level faithful to the checkpoint and the traces before any endpoint is
  reported; if it were not, the session aborts with no endpoint.
- **Second arm:** C4 (`bank_v4_unedited`, checkout `bad45aed…`), the unedited seven-concept twin
  of C3, for the shared-concept comparison (Section 10).

## 3. Preregistered protocol (frozen)

- **P1 — mechanism closure (primary):** for every case × concept × schema-valid level, the
  claimed logit change `Δℓ = w_j[ℓ] + b/K − c_ij` (the trace's own per-concept contribution
  convention) must equal the measured change from writing that one-hot block into the tensor.
  Families: 640 substitution pairs, 240 mask-to-neutral pairs (ℓ=1), 80 trace-correction
  counterfactuals. Tolerance 1e-12.
- **P2 — display sufficiency (primary):** reconstruct the tensor from displayed fields alone —
  R1 one-hot at the displayed level, R2 confidence-scaled — and report Δlogit, Δprob, class
  flips, per-concept display loss. A measurement by design: no pass/fail threshold.
- **S1 — rank agreement (labelled presentational):** displayed contribution ranks vs mask
  effects and vs display effects; 1000 within-case relabelings as null, seed 7. Presentational
  property, not a mechanism endpoint.
- **S2 — necessity and no-leakage (secondary):** 100 cross-case concept permutations (seed 7);
  all-neutral collapse; label-head input width must equal 3K.
- **S3 — unedited-bank twin (secondary):** C4 vs C3 shared-concept displays and the exact
  decomposition `Δlogit = Σ_shared(c4_j − c3_j) + Σ_pruned c4_j`. The C4 correction
  counterfactual is declared out of scope (annotations of pruned concepts exist only in files
  carrying test labels).
- **Falsification fixtures:** the harness must be able to fail — permuted, zeroed, negated
  claims and two block-blind stubs must each exceed 1e-3 residual, or no endpoint is reported.
- Seeds/tolerances: bootstrap 2000 (seed 0); permutation 100 draws / 1000 null draws (seed 7);
  gate 1e-12. Planning-phase calibration probes are disclosed in preregistration §12; nothing
  was amended after execution began.

## 4. Access counters

| Counter | Value |
|---|---|
| test feature-matrix reads | 1 (`X` key only) |
| test outcome-label reads | 0 |
| test concept-annotation reads | 0 |
| split-manifest / meta reads | 0 |

Prior test reads remain as declared in the E3 ledger; this session adds exactly one feature-matrix
read and no new label exposure.

## 5. Gate (must pass before any endpoint)

| Check | Result |
|---|---|
| Trace reproduction: levels/classes/correction flags | all exact |
| max\|Δ confidence\| / \|Δ contribution\| | 0.0 / 0.0 |
| max\|Δ logit\| / \|Δ probability\| / \|Δ corrected probability\| | 8.88e-16 / 1.11e-16 / 1.11e-16 |
| Refit vs checkpoint (C3, C4), all arrays | 0.0 each (bit-exact) |
| X1 sha equals C3 sha | true |
| X2 concept heads equal / label permuted (max) | 0.0 / 1.44e-15 (≤ 1e-12) |
| Falsification fixtures (floor 1e-3) | 1.879, 1.096, 2.193, 2.107, 2.107 — all pass |

The rebuilt model **is** the model that wrote the traces, and the harness demonstrably fails on
false claims. Everything below is therefore a statement about the shipped artifact, not a
re-fit.

## 6. P1 — mechanism closure (primary)

| Family | Pairs | Max residual | Median | Over tolerance |
|---|---|---|---|---|
| Substitution (displayed level) | 640 | 6.66e-16 | 1.11e-16 | 0 |
| Mask to neutral (ℓ=1) | 240 | 7.77e-16 | 1.11e-16 | 0 |
| Trace-correction counterfactual | 80 | 5.55e-16 | 1.11e-16 | 0 |

Within-pipeline identity (recomputed contributions instead of stored): 7.77e-16. The stored
per-concept claims close **exactly** under tensor intervention — the explanation arithmetic is
the trained computation, as claimed in the trace's own `method` note.

## 7. P2 — display sufficiency (primary)

| Statistic | R1 (one-hot at displayed level) | R2 (confidence-scaled) |
|---|---|---|
| Δlogit median [IQR] | −0.247 [−0.673, −0.049] | −0.045 [−0.153, +0.084] |
| Δlogit mean / mean \|Δ\| [95% CI] | −0.289 / 0.489 [0.411, 0.567] | −0.039 / 0.162 [0.136, 0.190] |
| Δprob median / mean \|Δp\| [95% CI] | −0.025 / 0.071 [0.059, 0.083] | −0.005 / 0.025 [0.020, 0.031] |
| Class flips (of 80) | 4 (cases 122, 644, 679, 757) | 2 (cases 644, 757) |
| Mean L1 displacement from original tensor | 1.319 | 0.406 |

Per-concept display loss (mean Δlogit from writing only that concept): pigment_network −0.108,
dots_and_globules −0.070, blue_whitish_veil −0.112. R1 shifts the logit downward in 62/80 cases
(mean −0.289) — comparable to about half the between-case logit spread (SD 1.04). The displayed
fields alone are therefore **not** a faithful standalone reconstruction of the model output:
re-deriving the tensor from what a reader sees changes the logit by ~0.49 on average and flips
4/80 classifications. Confidence-scaled reconstruction (R2) is ~3× closer but still nonzero
(2/80 flips). The displacement profile records why interventions sit off-manifold: mean max
concept probability 0.780, only 8.75% of blocks above 0.99; interventions write hard one-hots
into soft blocks by construction.

## 8. S1 — rank agreement (presentational diagnostic)

| Comparison | Top-1 agreement | Mean Kendall τ | Null means (1000 relabelings) |
|---|---|---|---|
| Displayed contributions vs mask effects (m) | 0.025 (2/80) | −0.533 | 0.329 / −0.011 |
| Displayed contributions vs display effects (d) | 0.375 (30/80) | −0.033 | 0.329 / −0.011 |

The displayed contribution **values** do not order concepts by either intervention effect — the
intercept convention `b/K` and the neutral reference both move ranks, and the values are not a
sign-and-rank-consistent decomposition of display effects. This is recorded as a presentational
property, not a mechanism violation: the aggregate identities (P1, P2) are what the trace
actually claims, and they hold. Practically: these numbers should not be used to tell a reader
which concept "matters most" in the displayed ranking; they are not a ranking device.

## 9. S2 — necessity and no-leakage (secondary)

- Cross-case concept permutation (100 draws): per-draw mean |Δlogit| median 1.147
  [0.970, 1.343] — above the between-case logit SD (1.04); per-case flip rate 0.254
  [0.201, 0.315]. The output genuinely depends on the case-specific concept values.
- All-neutral collapse: mean Δlogit +0.007 (≈0), but median +0.314 and 12/80 class flips (15%).
  The mean hides an asymmetric, case-dependent shift; the `b/K` intercept convention plus the
  neutral reference is not a case-invariant baseline.
- Structural no-leakage: label head input width exactly 3K = 9, concept-tensor-only — the
  bottleneck is real.

## 10. S3 — unedited-bank twin (C4)

- Shared concepts (pigment_network, dots_and_globules, blue_whitish_veil): level agreement
  100% per concept; shared blocks **bit-identical** (max probability difference 0.0).
- Decomposition: Δlogit = shared-head divergence + pruned-block contribution holds to
  8.88e-16. Shared-head divergence mean +0.577 (median +0.624); pruned blocks mean −0.685
  (median −0.817); net logit divergence mean −0.108; 1/80 class flips (case 765).
- Reading: the four pruned concepts carry a substantial negative average contribution that the
  C3 head's differing shared weights largely offset, leaving near-identical model behavior —
  consistent with the earlier E3/A15 context (sensitivity), which is not a faithfulness claim.
- Scope: C4 correction counterfactual not computed (would require reading files that carry test
  labels); declared, not approximated.

## 11. Identity controls

- **X1 ≡ C3:** byte-identical checkpoint (same sha256) — the "real" conditioning variant was a
  no-op historical control, unchanged here.
- **X2 (order control):** concept heads exactly equal to C3's; label head equals C3's label
  head under the registered block permutation to 1.44e-15 (intercept 1.89e-15) — permutation
  accounting is exact, so the S3/C3 comparisons are not order artifacts.

## 12. What this establishes (and what it does not)

**Establishes:** (i) the shipped C3 explanation arithmetic closes exactly under intervention —
its per-concept contribution claims are the model's trained computation (P1, 80 cases, three
families, bit-level); (ii) the displayed fields alone underdetermine the output — reconstruction
error is material and systematic, with a small but nonzero flip count (P2); (iii) the output
depends on case-specific concept values and the label head sees only the concept tensor (S2);
(iv) the unedited seven-concept bank produces near-identical behavior with bit-identical shared
blocks (S3); (v) the rebuild is the exact model, via checkpoint equality, not an approximation.

**Does not establish:** plausibility or clinical validity (no human study; no image-level
evidence — all interventions are tensor-level); anything about neural conditions (no single
checkpoint, training not thread-deterministic — excluded by design and recorded); anything about
prefix-cluster sensitivity (not computable without reading label-bearing files; declared); any
ranking interpretation of contribution values (S1 shows they do not carry one).

## 13. Verification

| Check | Result |
|---|---|
| `scripts/session21_faithfulness_verify.py` (read-only) | **60/60 passed** |
| `tests/test_session21_faithfulness.py` | **11 passed** |
| Full test suite | **786 passed** (775 before this session's 11 new tests) |
| Input hashes re-verified at run time and re-derived by the verifier | all match |
| Results JSON in `reports/` | byte-identical to `endpoints.json` |

The verifier recomputes every aggregate from the raw CSVs and re-hashes the frozen inputs; it
opens no file for writing.

## 14. Deliverables and hashes

| File | SHA-256 (short) |
|---|---|
| `scripts/session21_faithfulness.py` | `8c3465e7c874…` |
| `scripts/session21_faithfulness_verify.py` | `043e5762495f…` |
| `tests/test_session21_faithfulness.py` | `eeace41f2ba6…` |
| `experiments/session21_faithfulness/preregistration.md` | `3cb26bbf716d…` |
| `experiments/session21_faithfulness/gate.json` | `a1407b3f5347…` |
| `experiments/session21_faithfulness/endpoints.json` | `604848682b8b…` |
| `experiments/session21_faithfulness/closure_pairs.csv` | `3e02f1bc3e60…` |
| `experiments/session21_faithfulness/mask_pairs.csv` | `519a8c6c49cc…` |
| `experiments/session21_faithfulness/correction_pairs.csv` | `ab90b90a8302…` |
| `experiments/session21_faithfulness/display_reconstruction.csv` | `d0350f44c8ad…` |
| `experiments/session21_faithfulness/rank_agreement.csv` | `a998ab6a4a8e…` |
| `experiments/session21_faithfulness/necessity.csv` | `4b978157a29c…` |
| `experiments/session21_faithfulness/c4_comparison.csv` | `3e9c9e55b612…` |
| `reports/session21_faithfulness_results.json` | `604848682b8b…` (same bytes as endpoints) |
| `reports/session21_hash_ledger.json` | bookkeeping (not self-hashed) |
| `reports/session21_faithfulness_results.md` | bookkeeping (this file) |
| `summary21.md` | bookkeeping |

## 15. Limitations

- All results are conditional on the frozen C3/C4 artifacts; a different fit or trace revision
  would require a new session (the gate exists to make this checkable, not to license reuse).
- Interventions are tensor-level; no claim is made about pixels or clinical equivalence.
- S1's null is a within-case relabeling, matching the three-concept bank; it does not generalize
  to rank claims the traces do not make.
- The C4 arm covers model-output fields only; its correction counterfactual is deliberately not
  computed (label-bearing files).
- The all-neutral asymmetry (mean ≈ 0 vs median +0.31, 15% flips) is reported as measured; the
  preregistration makes no threshold claim about it.

## 16. Final repository state (as left)

`git status --porcelain` gained exactly the declared Session 21 additions; the staged
finalization workstream (`reports/final_research_verdict.md`, `reports/experiment_status_table.md`)
is byte-for-byte as found. The pre-existing unstaged `environment.lock` modification is
untouched. No git state was mutated.
