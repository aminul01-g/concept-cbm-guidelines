# Session 15 — test results

**Module:** `tests/test_session15_oracle_gap_audit.py`
**Tree state:** run artifact present (`reports/session15_oracle_gap_results.json`, `experiments/session15_oracle_gap_audit/`)

## What the module guards

1. **The input-integrity gates** (`TestInputHashGatingTable`,
   `TestOutputsAreNeverOverwritten`): every recorded input is a hard gate with a full
   SHA-256 or is explicitly `unrecorded`; C3 and the Session 14 refit gate are pinned to
   the *same* digest (the byte-identity claim); the diagnostic inputs are first-record;
   output paths are the preregistered names; the refuse-to-overwrite guard raises on an
   existing target and passes on a missing one.
2. **The per-case log-loss helper equals `sklearn.metrics.log_loss`** to <= 1e-12
   (`TestPerCaseLogLossMatchesSklearn`), including structural zeros of two-level
   concepts, the PREREG-CLIP constant (`np.finfo(float64).eps`, no renormalisation), and
   the positional mapping of the `indices` list to level columns.
3. **The reimplemented concept block equals `confirmatory.apply_checkpoint`** to <= 1e-12
   for multinomial and two-class (sigmoid) head shapes, with the missing level at exactly
   zero (`TestConceptMatrixMatchesApplyCheckpoint`) — the PD-35 failure mode.
4. **The frozen-head oracle is a pure forward pass** (`TestFrozenHeadOracle`): it equals
   `apply_checkpoint(..., input_space="onehot_true_concepts")` exactly and depends on no
   fitting or labels.
5. **The refit-oracle reproduction follows Session 13's procedure**
   (`TestTunedOracleProcedure`): the selected C is the grid argmin with the recorded
   validation losses, the head equals a manual train-only fit, test labels never enter
   the fit, and the grid-scan/`models.tune_c` disagreement guard fires when the two
   diverge.
6. **The repaired-arm reconstruction uses train/validation only**
   (`TestFitConditionReconstruction`): replacing the test features and levels leaves
   every coefficient, validation curve and selected hyperparameter unchanged; the rule
   path uses the predeclared selection; the fitted arrays round-trip through
   `load_checkpoint`/`apply_checkpoint`.
7. **The paired endpoints re-derive from an independent percentile bootstrap**
   (`TestIndependentBootstrapReDerivation`): a naive case-level reimplementation with
   seed 0 reproduces the mean, SE, percentile interval, replicate count and p-value of
   `metrics.paired_difference` and `metrics.paired_mean_difference` exactly, and the
   wrappers record the conventions (n = 2000, seed 0, case unit, direction).
8. **The anchor table is internally consistent** (`TestAnchorTableConsistency`): the
   tolerance constants, the five condition names, the four comparison names, intervals
   bracketing their point estimates, and Session 13's 4-dp rows carrying the wider
   tolerance.
9. **The run artifact is self-consistent, if present** (`TestRunArtifact`,
   `TestHashLedger`, `TestPerCasePredictionsCsv`): status agrees with the recorded
   checks; an existing artifact implies the hash/alignment gates passed; anchors match
   the script's table; every condition AUROC and every paired interval recomputes
   bit-exactly from the stored per-case probabilities; split digests recompute from the
   manifest; the results/CSV/ledger hashes agree with the files on disk; the per-case
   CSV header, case order, labels, C3 levels and probability columns match the artifact.

## Focused module result

```
46 passed in 46.23s
```

Before the run executed, the 15 run-artifact tests skipped (`31 passed, 15 skipped`);
after the run they executed on the real artifact.

## Full suite result

Run after the experiment and after this file and the analysis report existed (both are
referenced by the preregistration, so the suite's documentation-reference guards require
them on disk):

```
641 passed in 65.31s
```

Includes the 46 Session-15 tests, the Session-14 tests, the Session-8 evidence-package
guards, `test_doc_references.py` (all `reports/*.md` references resolve), and every
historical provenance check. No test was skipped at the top level and no test failed.
