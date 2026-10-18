# Session 15 — Repaired concept bottleneck and oracle-gap audit: analysis

**Run status:** `PASS` (all input-hash gates, alignment checks, reconstructions and 19/19 anchors passed)
**Run generated:** 2026-10-16T11:03:41+06:00
**Artifacts:** `reports/session15_oracle_gap_results.json`; `experiments/session15_oracle_gap_audit/` (hash ledger + per-case CSV)
**Preregistration:** `reports/session15_oracle_gap_protocol.md`, sha256 `99a1f7ba…` (hash recorded in the run audit)
**Script:** `scripts/session15_oracle_gap_audit.py`, sha256 `7e95dbed…` (hash recorded in the run audit)

This report is an interpretation of the artifact. Every number is either read from
`session15_oracle_gap_results.json` or is arithmetic stated on its face. The paired
intervals and all six condition AUROCs were additionally recomputed independently from the
per-case CSV with plain `sklearn.metrics.roc_auc_score` before this file was written; the
values agree exactly.

---

## 1. Question and scope

Session 13's headline diagnostic claimed a large oracle gap: a label head given **true**
C3 concept levels reaches AUROC **0.913806** while the shipped bottleneck reaches
**0.697178**, implying that concept-prediction error, not the downstream head, is the
binding constraint. Session 14 then repaired the concept-head regularization lattice
(C3 `C* = 0.001`, interior) and reproduced the same shipped/repaired contrast
(+0.006102 AUROC, CI containing zero; concept log-loss sharply improved).

This session is an **audit**, not a new model campaign. It (a) re-derives both results
from raw frozen artifacts with SHA-256-gated inputs, (b) reconstructs the two weight
objects that were never persisted (the Session 13 refit-oracle head; the Session 14
repaired arm) and verifies them against the recorded per-case values, and (c) adds one
new, clearly exploratory diagnostic — the **frozen-head oracle** — that applies the
*stored shipped C3 label head itself* to true concept one-hots, holding the downstream
function literally fixed so that only the concept input changes. No fitting, tuning,
splitting or selection differs from what Sessions 13/14 already executed.

## 2. What was re-derived (reproductions)

**Phase 3A — shipped vs repaired C3, both replayed from stored checkpoints.**

| quantity | recorded (S14) | recomputed | anchored |
|---|---|---|---|
| AUROC shipped_C3 | 0.697178 | 0.697178 | yes |
| AUROC repaired_C3 | 0.703280 | 0.703280 | yes |
| Δ_AUROC (repaired − shipped) | +0.006102 | +0.006102 | yes |
| 95% CI | [−0.040555, +0.053827] | identical | yes |
| mean concept log-loss | 0.903151 → 0.737709 | identical | yes |
| Δ_logloss | −0.165442 | −0.165442 | yes |
| 95% CI | [−0.265622, −0.077780] | identical | yes |

The Session 14 conclusion therefore stands unchanged under this audit: the repair
improves concept-probability quality with a CI excluding zero, and does **not** show a
downstream AUROC gain (CI includes zero; p = 0.847; not evidence of equivalence).
Per-concept accuracy is likewise unchanged (pigment_network 0.6250 → 0.6250,
dots_and_globules 0.5500 → 0.5500, blue_whitish_veil 0.8500 → 0.8750; mean
0.6750 → 0.6833).

**Secondary Session 13 anchors** reproduce from stored checkpoints: predicted_C1
0.700229, oracle_all7 0.941648, and oracle_all7 − predicted_C1 = +0.241419,
CI [+0.123792, +0.368166].

**Provenance reconstructions (both verified, none persisted).**

* *Repaired arm.* Re-running Session 14's exact fitting procedure on the frozen splits
  reproduces `repaired_C3.npz` with coefficient/intercept/class arrays **bit-identical**
  (max abs diff 0.0, all heads), `C_concept = 0.001` selected by the predeclared rule
  (no tie-break), label `C = 1.0`; test-probability max abs diff 1.56e-7 (tolerance
  5e-7) — the same diff Session 14 recorded, coming from `LogisticRegression.predict_proba`
  vs the stored-coefficient forward pass, not from the fit. The stored artifact is
  exactly what the stated procedure produces.
* *Refit-oracle head.* The Session 13 head was never persisted as a checkpoint; the
  deterministic reconstruction (train-only fit on true C3 one-hots, `C` tuned on
  validation) reproduces Session 13's recorded per-case probabilities with max abs diff
  **0.0** and selects `C = 1.0` again (validation losses by C: 0.4635 / 0.3310 /
  **0.3052** / 0.3066 over `[0.01, 0.1, 1, 10]`). `encoder_diagnostic.json`'s
  fixed-C=1.0 ceiling (0.913806) and bottleneck (0.6972) are confirmed by content check.

## 3. Oracle diagnostics

Six conditions on the same frozen 80 test cases (23 positive):

| condition | input space | head | AUROC |
|---|---|---|---|
| shipped_C3 | predicted concept probabilities | stored label head (C=0.1) | 0.697178 |
| repaired_C3 | predicted concept probabilities | refit label head (C=1.0) | 0.703280 |
| predicted_C1 | all-7 predicted probabilities | stored label head | 0.700229 |
| oracle_C3_refit | true C3 one-hots | refit on train, C tuned on valid (C=1.0) | 0.913806 |
| **oracle_C3_frozen** (new, exploratory) | true C3 one-hots | **stored shipped label head, no fitting** | **0.929825** |
| oracle_all7 | true all-7 one-hots | stored oracle-bank head | 0.941648 |

Paired percentile-bootstrap contrasts (n = 2000, seed 0, case level):

| contrast | diff | 95% CI | status |
|---|---|---|---|
| oracle_refit − shipped (S13 primary, reproduced) | +0.216629 | [+0.092718, +0.344583] | preregistered reproduction; anchor passed |
| oracle_frozen − shipped (new) | +0.232647 | [+0.116687, +0.357747] | exploratory |
| oracle_refit − oracle_frozen (new) | −0.016018 | [−0.041020, +0.000000] | exploratory; p = 0.095 |
| oracle_refit − repaired (new) | +0.210526 | [+0.088244, +0.348765] | exploratory |
| oracle_frozen − repaired (new) | +0.226545 | [+0.111579, +0.357887] | exploratory |
| oracle_all7 − predicted_C1 (S13 secondary, reproduced) | +0.241419 | [+0.123792, +0.368166] | preregistered reproduction; anchor passed |

Reading, within the stated contract:

* **The oracle gap is robust to the head convention.** The tightest possible construction
  — the shipped downstream head applied unchanged to true concepts — reaches
  **0.929825**, which is if anything *higher* than the refit construction (0.913806).
  The convention contrast is −0.016018 with an interval whose upper limit is 0.000000
  (p = 0.095): no difference between conventions is established, and the point estimate
  leans toward the frozen head. Session 13's 0.913806 is therefore a valid, mildly
  conservative ceiling; it is not an artifact of refitting the head on oracle inputs.
* **The residual gap of the current best deployable arm is large under every
  construction**: oracle − repaired spans +0.211 to +0.227 AUROC (exploratory, intervals
  excluding zero). Both residual-gap intervals are exploratory and carry no confirmatory
  weight; the preregistered claim remains the Session 13 primary contrast.
* **All oracle conditions are upper bounds, not systems.** They consume ground-truth
  annotations at inference and share their inputs with the annotation process that
  defines the ceiling (circularity). The frozen-head variant additionally applies a head
  fitted on soft probabilities to hard one-hots (out-of-distribution inputs); it is a
  diagnostic decomposition, not a model.

## 4. Preregistered versus exploratory

**Preregistered in this session and fully reproduced** (Section 5 of the protocol): the
Phase 3A estimand/targets, the S13 refit-oracle reproduction, both provenance
reconstructions, the anchor list, the hash gates and the status rules. All 19 anchor
rows pass at their stated tolerances (exact recomputation ≤5e-7; Session 13's 4-dp
intervals ≤1e-3; diagnostic content checks).

**Exploratory, by declaration:** the frozen-head oracle and all four residual-gap /
convention contrasts. No headline claim, selection or decision depends on them, and none
of their intervals is used to declare significance or equivalence.

## 5. Integrity checks (all passed; status PASS)

* **Input hashing:** all 17 pinned inputs match their Session 13/14 ledger digests
  (three feature caches, manifest, C1/C3/oracle checkpoints, `refit_gate_C3` pinned to
  the same digest as `C3`, Session 13/14 protocols, scripts, results, indices); the
  three first-record inputs (checkpoint index, `encoder_diagnostic` JSON and script)
  were anchored by content checks (index bank/shape; diagnostic values 0.913806 exact
  and 0.6972 within 5e-5) and split digests. The script aborts before writing on any
  mismatch; none occurred.
* **Split alignment:** per-split `n` (374/80/80), split digests
  (`b26986b30912` / `c3e788dd308c` / `c864f17f6f8d`), digest-in-cache-name, and in-order
  equality of `y` and all seven concept columns against the manifest; test `y` equal
  across the cache and both sessions' artifacts; 23/80 positive.
* **Replay/matrix consistency:** `_concept_matrix` vs `confirmatory.apply_checkpoint`
  max abs diff 0.0 for C3, repaired_C3 and C1 (includes the two-level
  blue_whitish_veil head — the PD-35 sigmoid case).
* **Log-loss implementation:** all 6 concept rows (3 concepts × 2 arms)
  `max_abs_diff = 0.0` against `sklearn.metrics.log_loss` under the pinned 1.9.1
  clip (`np.finfo(float64).eps`, no renormalisation).
* **Bank metadata:** both indices record the same C3 bank; Session 14's index stores
  `bank` under `metadata`, the prospective index at entry level — both read by the gate.

## 6. Limitations (as recorded in the artifact)

1. Oracle conditions consume ground-truth annotations at inference and are upper bounds;
   never system performance.
2. The oracle consumes the same annotations that define its ceiling; annotation quality
   cannot be adjudicated from these artifacts.
3. Phase 3A measures the **combined** Session 14 intervention (concept heads + refit
   label head), not concept-head regularization alone.
4. The frozen-head oracle is an out-of-distribution forward pass of a head fitted on
   soft probabilities; it is a diagnostic, not a model.
5. The paired intervals capture test-sampling variance only: not label-head tuning
   variance, not concept-head selection variance, not annotation noise, and not
   patient/lesion clustering (Derm7pt has no patient identifier; prefix confound PD-07
   unchanged).
6. A CI containing zero is not evidence of equivalence; no equivalence margin is claimed
   at n = 80.
7. Derm7pt-only evidence; no clinical-validity, deployment, or patient-level
   generalisation claim is supported.

## 7. Reproduction

```
.venv/bin/python scripts/session15_oracle_gap_audit.py
```

Environment recorded in the audit: Python 3.12.13, numpy 2.5.3, pandas 3.0.6,
scikit-learn 1.9.1, scipy 1.18.1; git HEAD `21d444e5…`, dirty tree (64 entries,
pre-existing Sessions 8-14 state). The script refuses to overwrite any output;
re-running requires a fresh namespace. Unit tests:
`tests/test_session15_oracle_gap_audit.py` (46 tests); the test-run record is in
`reports/session15_test_results.md`.

## 8. Post-run audit (Phase 6)

* **OVERWRITE GUARD**: re-running the script aborts at
  `refusing to overwrite existing output(s)` listing all three outputs; exit nonzero,
  nothing written. Verified after the run.
* **INDEPENDENT RECOMPUTATION**: all six condition AUROCs and all seven AUROC paired
  intervals were recomputed from the per-case CSV with plain `sklearn.metrics.roc_auc_score`
  and `np.random.default_rng(0)` bootstraps; every stored value matched exactly. The
  concept log-loss contrast was recomputed from the stored per-case arrays likewise.
* **GATES**: input-hash, split-alignment, cross-artifact `y_test`, bank-metadata,
  diagnostic-provenance, replay-matrix, sklearn-consistency, repaired-reconstruction
  and refit-oracle-reconstruction gates all passed; no stop condition triggered.
* **ARTEFACT HASH LEDGER** (sha256 at close of session):

| artefact | sha256 |
|---|---|
| `reports/session15_oracle_gap_protocol.md` | `99a1f7ba618f36e5d1b46e0e0b790a46aa58e2fa20961b0e8e7a9cbeac2498c0` |
| `scripts/session15_oracle_gap_audit.py` | `7e95dbed8ad000a824da25b1a7627f0d786091fe30ad0e6c8111b8b4d7dea9b7` |
| `reports/session15_oracle_gap_results.json` | `8b0633eef022492d18cabc7a2bcf767b366b435030bba03e0bc110c458c754fa` |
| `experiments/session15_oracle_gap_audit/per_case_predictions.csv` | `1ad3316b98d1ea035845c73d3d07c43610dced5950b49c979f1a0050af91b6dd` |
| `experiments/session15_oracle_gap_audit/hash_ledger.json` | `2d882d06ece282e3a43f8c72425394c62fb262e3679aec13d97e6b602587e430` |
| `tests/test_session15_oracle_gap_audit.py` | `227303f31d8e03d262d22e21b93d8edbc1f09cdbd45d1d0a8ba6a18de07debf5` |

* **TREE**: `git status --porcelain` shows Session 15 only as new untracked entries
  (protocol, script, results, experiment directory, analysis, test record, test module).
  No tracked file was modified, renamed or deleted by this session; the pre-existing
  mid-session dirt (Sessions 8-14) is unchanged. Reconstructing the run-time porcelain
  listing by removing the four artifacts created after the run reproduces the recorded
  64-entry listing at the recorded SHA-256 (`9c341b7e…`) exactly.
* **TESTS**: targeted module `46 passed`; full suite `641 passed`. Recorded in
  `reports/session15_test_results.md`.
* **STATUS**: `PASS` — all preregistered checks passed and none of the protocol Sec. 8
  stop conditions occurred.
