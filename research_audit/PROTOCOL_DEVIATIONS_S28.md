# Protocol deviations — Session 28

**Applies to:** `research_audit/PROTOCOL_ADDENDUM_S28.md` (unchanged; its pre-execution sha256 is
recorded in `reports/session28_architectural_baselines/results_*.json` as
`ledger.protocol_sha256`).
**Date:** 2026-12-05, recorded **after** the S28-H1 integrity check ran and **before** any
architecture-contrast number was inspected.

---

## S28-D1 — S28-H1 asked for bit-exactness that no rerun can deliver

**What the protocol said.** PASS iff recomputing `BB` and `C1L` reproduces
`reports/session24_powered/oof_predictions_*.npz` with max |Δ| = 0.0.

**What happened.** The check failed: max |Δ| = 3.26e-4 (`BB`) and 5.54e-4 (`C1L`) on ResNet-50.

**Diagnosis (run before any result was looked at).** The fault is not in this harness:

1. Session 24's **own** function, `session24_powered_eval.run_cv(..., repeats=1)`, re-run in this
   environment, reproduces its own stored artifact to exactly the same margin — max |Δ| = 3.263e-4
   on `BB__r0`. The stored file is not bit-reproducible by the code that wrote it.
2. The per-fold model selections in the ledger are **identical** to the recomputation on all five
   folds of repeat 0 (and, see the artifact, on all 50 folds): `BB.C_label = 0.01` in every fold,
   `n_pca = 128` in every fold, and the C1L concept/label `C` values match. These are discrete,
   data-driven decisions; a different fold assignment would not leave them unchanged.
3. The residual is floating-point reduction order in L-BFGS. Re-running the same code at
   `OMP/MKL/OPENBLAS_NUM_THREADS ∈ {1, 2, 6}` gives max |Δ| = 3.19e-4, 4.26e-4, 3.20e-4 — three
   different answers, none equal to the stored file. `LogisticRegression` stops on a gradient
   tolerance (1e-4), so the stopping point, not the data, differs.
4. The effect is **encoder-specific, not harness-specific**: the DermLIP arm of the same harness
   reproduces its stored artifact to max |Δ| = 2.3e-13 (`BB`) and 2.7e-12 (`C1L`) — bit-exact for
   practical purposes. The ResNet-50 arm is the ill-conditioned one (2048 → 128 PCA features). So
   the defect is the R50 artifact's conditioning, and it does not generalise to "the pipeline is
   irreproducible".

**Materiality (measured, not asserted).** On repeat 0 the recomputation changes AUROC by
**1.7e-5** for `BB` (0.781801 → 0.781783) and 1.7e-5 for `C1L` (0.779134 → 0.779116), and leaves the
`C1L − BB` contrast unchanged at −0.002667. Median |Δp| = 5.5e-6; 65/534 cases exceed 1e-4; none
exceeds 1e-3. The largest declared Session-24 interval half-width is ≈ 0.02, i.e. **100× larger**
than the perturbation.

**Substituted gate (reported in the artifact as `h1_gate`).**

- `structural.all_match` — every per-fold `BB.C_label`, `BB.n_pca`, `C1L.C_label`, `C1L.C_concept`
  equals the Session-24 ledger entry for the same (repeat, fold), across all 50 folds. This is the
  property H1 exists to protect: the baselines must land on the same folds.
- `BB/C1L max_abs_diff < 1e-3` and `max_abs_contrast_shift < 1e-3` — a magnitude bound.
- `exact` is still recorded for transparency, and is expected to be `False`.

**Why this is a deviation and not a repair.** Tightening the optimiser (e.g. `tol=1e-8`) would make
this harness *different from* Session 24, which is the opposite of the goal; and it would still not
reproduce the stored file, which was produced at the default tolerance under an unknown thread
count.

**Consequence beyond S28.** Any claim in this repository that the **R50** Session-24 artifact is
bit-reproducible is false at the 1e-4 level; the DermLIP artifact is bit-reproducible. No Session-24
verdict is affected (the R50 perturbation is two orders of magnitude below every interval used), but
the reproducibility statement in `research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md` and
`reports/reproducibility.md` must say "reproducible to the optimiser's tolerance (R50: max |Δp| ≈
3e-4, max |ΔAUROC| ≈ 2e-5; DermLIP: bit-exact)" rather than "bit-exact" for both. Recorded as
correction entry `S28-C1` in `reports/session24_corrections.json`.

---

## S28-D2 — `C1HYB7` is reported but excluded from every family

Recorded here because the protocol already declares it (S28-H4) and this file is the place where
non-family conditions are accounted for: the hybrid side channel enters no Holm family and supports
no concept-mediated claim. No deviation from the protocol text; no action needed.
