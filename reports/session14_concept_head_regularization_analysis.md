# Session 14 — Concept-head regularization-lattice repair: analysis

**Run status:** `PASS` (preregistered gates, anchors, matrix and sklearn-consistency checks all passed)
**Run generated:** 2026-10-16T10:34:08+06:00
**Artifacts:** `reports/session14_concept_head_regularization_results.json`; `experiments/session14_concept_head_regularization/` (index + three checkpoints)
**Preregistration:** `reports/session14_concept_prediction_protocol.md`, sha256 `cef715d3…` (hash recorded in the run audit)
**Script:** `scripts/session14_concept_head_regularization.py`, sha256 `553fb474…` (hash recorded in the run audit)

This report is an interpretation of the artifact. Every number is either read from
`session14_concept_head_regularization_results.json` or is arithmetic stated on its face.

---

## 1. Question and intervention

Session 12's defect **D-2**: every linear concept bottleneck selected its shared
`C_concept` at the *edge* of the tuning grid, `0.01`, with the validation log-loss
surface monotone toward the edge -- so the tuning step never found an interior
optimum (the shipped grids' values for C3 were 0.9661 / 1.7471 / 4.2297 / 7.2980
across `0.01 / 0.1 / 1 / 10`).

The approved intervention extends the concept-head lattice to
`[1e-6, 1e-5, 1e-4, 1e-3, 0.01, 0.1, 1.0, 10.0]` and re-selects the shared `C` by the
same validation criterion, for the deployed C3 bank (primary) and all seven concepts
(exploratory C1). The label-head procedure is unchanged: same criterion
(`models.tune_c`), same shipped grid. Everything else -- splits, projection,
features, test cases -- is frozen and SHA-256-verified.

## 2. Preregistration deviation (recorded, one)

`audit.deviations` carries `PREREG-CLIP`. The protocol text defined the per-case
log-loss with the clip `[1e-15, 1−1e-15]` and per-row renormalisation, "exactly as
`sklearn.metrics.log_loss` does internally". The installed sklearn (1.9.1, pinned)
instead clips at `np.finfo(float64).eps = 2.220446049250313e-16` and does **not**
renormalise after clipping; the `1e-15`/renormalise description matches pre-1.8
versions. A unit test comparing the helper's mean against `sklearn.metrics.log_loss`
caught the divergence (0.85 nats on a synthetic structural-zero block). The helper now
replicates the installed arithmetic, and the preregistered binding check -- mean
equality to within 1e-12 -- holds exactly: all 20 consistency rows (4 probability
matrices x 5/3 concepts) recorded `max_abs_diff = 0.0` on the real data.

Impact: only probability blocks with structural zeros (two-level concepts) or
saturated probabilities are affected. Both arms of every paired comparison share the
same structural zeros, so paired differences are invariant to the clip constant; no
selection, endpoint or decision in this session is affected by the correction.

## 3. What the repaired lattice selected

C3 concept-head validation curve (mean per-concept log-loss, validation split only):

| C | 1e-6 | 1e-5 | 1e-4 | **1e-3** | 0.01 | 0.1 | 1.0 | 10.0 |
|---|------|------|------|---------|------|-----|-----|------|
| mean LL | 0.8902 | 0.8691 | 0.7925 | **0.7577** | 0.9661 | 1.7471 | 4.2297 | 7.2980 |

The repaired rule selects **C = 0.001**: an *interior* optimum -- neither the new edge
(`1e-6`) nor the old edge (`0.01`). The old edge is 0.2084 nats worse on validation
than the interior optimum. This is direct evidence that D-2's edge selection was
binding, not benign. The predeclared larger-C tie-break was not needed
(`rule_tie_break_applied = false`), and no concept head became constant
(`constant_heads = []`), so the repair is not a degenerate collapse.

Exploratory C1 (all seven concepts) shows the same shape and also selects 0.001
(curve: 0.8036 / 0.7875 / 0.7248 / **0.6942** / 0.8590 / 1.5180 / 3.5625 / 6.4957).

Label heads, unchanged procedure: the shipped/gate arm selects label `C = 0.1`; both
repaired arms select label `C = 1.0`. The label criterion is the same; it responds to
the different concept-probability input. This is a consequence of the single
intervention, not a second one, and is recorded in each checkpoint's metadata.

## 4. Primary endpoints (C3, the deployed bottleneck)

**Co-primary 1 -- concept-probability quality (mean per-case per-concept log-loss).**
Repaired **0.737709** vs shipped **0.903151**; paired difference
**−0.165442**, 95% percentile bootstrap CI **[−0.265622, −0.077780]**, n = 2000,
seed 0; percentile-bootstrap p at the 1e-12 floor (0/2000 draws crossed zero).
The CI excludes zero in the preregistered direction: the repaired lattice produces
strictly better-calibrated concept probabilities on the frozen test cases.

**Co-primary 2 -- downstream test AUROC.** Repaired **0.703280** vs shipped
**0.697178**; observed difference **+0.006102**; bootstrap mean +0.005081
(SE 0.024180); 95% CI **[−0.040555, +0.053827]**; p = 0.847. The interval includes
zero: per the preregistered rules, **no downstream improvement is claimed**, and the
non-significant result is **not** evidence of equivalence.

Per-concept descriptive deltas (C3):

| concept | log-loss ship → rep | accuracy ship → rep | ovr macro AUROC ship → rep |
|---|---|---|---|
| pigment_network | 1.1289 → 0.8967 | 0.6250 → 0.6250 | 0.7324 → 0.7546 |
| dots_and_globules | 1.1865 → 0.9458 | 0.5500 → 0.5500 | 0.6804 → 0.7000 |
| blue_whitish_veil | 0.3941 → 0.3706 | 0.8500 → 0.8750 | 0.7708 → 0.7525 |

Reading: the boundary-selected heads were effectively over-shrunk; log-loss improves
sharply while argmax accuracy barely moves (mean over the three concepts 0.6750 →
0.6833). The repair is primarily a calibration fix on the concept endpoint, which is
the endpoint the tuning procedure actually optimises.

## 5. Exploratory C1 (never confirmatory)

Concept log-loss: 0.615585 vs 0.724840; paired difference **−0.109256**,
CI **[−0.170086, −0.050199]**, p at floor. Downstream AUROC: 0.699466 vs 0.700229;
difference −0.000763, CI [−0.040602, +0.036340], p = 0.929. The same qualitative
pattern: concept probabilities improve, downstream AUROC is flat within noise. These
results support no confirmatory claim.

## 6. Integrity checks (all passed; status PASS)

* **Anchors** recomputed: shipped C3 replay 0.697178 (|diff| 2.7e-7), shipped C1
  0.700229 (1.7e-7), tolerance 5e-7.
* **Refit gates**: the shipped procedure rerun from scratch reproduces the stored
  checkpoints. Concept and label coefficient arrays identical to max_abs_diff 0.0;
  test-probability max abs diff 2.0e-7 (C3) and 1.4e-7 (C1) <= 5e-7; AUROC diff 0.0.
  `experiments/session14_concept_head_regularization/refit_gate_C3.npz` is
  **byte-identical** (sha256 `a788536d…`) to the shipped
  `experiments/prospective_v2/checkpoints/C3.npz`.
* **Replay/matrix consistency**: `_concept_matrix` vs `confirmatory.apply_checkpoint`
  max abs diff 0.0 for both banks.
* **sklearn log-loss consistency**: 20/20 rows `max_abs_diff = 0.0` (see Sec. 2).
* **Inputs**: feature caches, both checkpoints and the split manifest hashed and
  matched; split digests and in-order label/concept alignment verified before any
  computation.

## 7. Decision-rule mapping (protocol Sec. 6)

* **H-lattice -- supported**: the extended lattice finds an interior optimum
  (0.001), and the concept-probability endpoint improves with a CI excluding zero.
* **H-null (D-2 benign at the edge) -- not supported**: the validation surface has a
  strict interior minimum; the monotone-at-the-edge behaviour was a property of the
  truncated grid, not of the optimum.
* **H-deployed (downstream gain) -- not supported**: downstream AUROC CI includes
  zero; point estimate +0.0061 with SE 0.0242.
* **H-degenerate -- not triggered**: no constant heads; tie-break unused.

Summary claim: *repairing the concept-head regularization lattice materially improves
the deployed C3 bottleneck's concept-probability quality on the frozen test set; it
does not show a downstream AUROC improvement at this sample size.*

## 8. Limitations (as recorded in the artifact)

* The paired intervals capture test-sampling variance only; the lattice choice is
  data-dependent and no nested/CV scheme exists, so intervals condition on the
  selected model.
* A CI containing zero is not evidence of equivalence.
* Derm7pt has no patient identifier; case-level resampling may understate uncertainty
  (lesion clustering, PD-07).
* The M11 prefix confound applies equally to every arm and is neither removed nor
  modelled.
* The repaired arm carries no ceiling interpretation; 0.913806 remains Session 13's
  diagnostic oracle context only.
* Exploratory C1 never supports confirmatory claims; no clinician review of any
  concept exists (inherited).

## 9. Reproduction

```
.venv/bin/python scripts/session14_concept_head_regularization.py
```

Environment recorded in the audit: Python 3.12.13, numpy 2.5.3, pandas 3.0.6,
scikit-learn 1.9.1, scipy 1.18.1; git HEAD `21d444e5…`, dirty tree (mid-session, 57
entries). The script refuses to overwrite any output; re-running requires a fresh
namespace. Unit tests: `tests/test_session14_concept_head_regularization.py`; the
test-run record is in `reports/session14_test_results.md`.

## 10. Post-run audit (Phase 5)

* **OVERWRITE GUARD**: re-running the script aborts at
  `refusing to overwrite existing output(s)` listing all five outputs; exit nonzero,
  nothing written. Verified after the run.
* **INPUT INTEGRITY**: every input row in `audit.inputs` records
  `expected == actual` and `match = true` (three feature caches, both checkpoints, the
  split manifest); splits verified by digest-in-cache-name and in-order label/concept
  alignment. No stop condition (protocol Sec. 9) triggered.
* **GATES**: both refit gates passed; `refit_gate_C3.npz` is byte-identical to the
  shipped `C3.npz` (sha256 `a788536d…`).
* **ARTEFACT HASH LEDGER** (sha256 at close of session):

| artefact | sha256 |
|---|---|
| `reports/session14_concept_prediction_protocol.md` | `cef715d35acb7c85973563367b1eb71b6d5a7eda0db8263eacb67b5a2fe58a1d` |
| `scripts/session14_concept_head_regularization.py` | `553fb474921589bfef81bfd505571aea2d06a20d980bbeea4de37055407949cb` |
| `reports/session14_concept_head_regularization_results.json` | `330f3727f4ca8c0cf371a4c1e3aa6993dae261027e8230828d4b773c9cc3978f` |
| `experiments/session14_concept_head_regularization/index.json` | `4c9b50f48001e73b99db356a38e4f1f3010a8502252fdb2c5da123335125f3d6` |
| `…/refit_gate_C3.npz` | `a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc` |
| `…/repaired_C3.npz` | `bcd37d655320cee52b3627eae76e0d09cb6b525931a20fb8ae825b8b24788fd3` |
| `…/repaired_C1.npz` | `7bac77082002b6ef021b31d80e23beb216f7ff0bb3e219b0fe21f5fc5ca34a75` |
| `tests/test_session14_concept_head_regularization.py` | `c44f14a4eb837f5fb9f8950cb1da43953f5ca4141eeb78031fbc3747ad1721b1` |

* **TREE**: `git status --porcelain` shows Session 14 only as new untracked entries
  (the protocol, script, results, experiment directory, analysis, test record and test
  module). No tracked file was modified, renamed or deleted by this session; the
  pre-existing mid-session dirt (Sessions 8-13) is unchanged.
* **TESTS**: full suite `595 passed` (includes 21 Session-14 tests).
* **STATUS**: `PASS` -- all preregistered checks passed and none of the Sec. 9 stop
  conditions occurred.
