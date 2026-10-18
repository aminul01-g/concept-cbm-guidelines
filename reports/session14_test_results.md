# Session 14 — test results

**Module:** `tests/test_session14_concept_head_regularization.py`
**Tree state:** run artifact present (`reports/session14_concept_head_regularization_results.json`, `experiments/session14_concept_head_regularization/`)

## What the module guards

1. **The lattice rule** (`TestLatticeRule`): the shipped grid equals the pipeline's
   configured `CFG["C_grid"]`; the extended lattice only adds finer values below the old
   edge; the C3 indices map to the deployed bank; strict argmin; larger-C tie-break only
   within the predeclared 1e-12 float-tie tolerance; a wider gap is not a tie.
2. **The per-case log-loss helper equals `sklearn.metrics.log_loss`** to <= 1e-12
   (`TestPerCaseLogLossMatchesSklearn`), including structural zeros, plus a guard that
   the clip constant is the installed sklearn's `np.finfo(float64).eps`. This group
   caught the preregistration's `1e-15`-clip description during development; the
   correction is recorded as deviation `PREREG-CLIP` in the run audit.
3. **The reimplemented concept block equals `confirmatory.apply_checkpoint`** to <= 1e-12
   for multinomial and both two-class (sigmoid) head shapes, with the missing level at
   exactly zero (`TestConceptMatrixMatchesApplyCheckpoint`).
4. **The refit gate is the shipped pipeline, not a variant**
   (`TestRefitGateReproducesTheShippedPipeline`): `_fit_condition(selection="tune")` on
   the shipped grid reproduces `experiments.run_linear_cbm` -- selected concept C, label
   C, concept matrices, test probabilities and every head coefficient; the rule path
   applies the predeclared selection to the same validation curve.
5. **The artefact layout round-trips** through
   `confirmatory.load_checkpoint`/`apply_checkpoint`
   (`TestFittedArtifactsRoundTrip`).
6. **Outputs are never overwritten** (`TestOutputsAreNeverOverwritten`).
7. **The run artefact is self-consistent, if present** (`TestRunArtifact`): status
   agrees with the recorded checks; an existing artefact implies inputs/splits matched;
   every input hash row matched; anchors are Session 13's audited values within 5e-7.

## Focused module result

```
21 passed in 3.28s
```

Before the run executed, the four `TestRunArtifact` tests skipped (`4 skipped`) and the
other 17 passed; after the run they executed on the real artefact, and the module is
green end-to-end.

## Full suite result

Run after the experiment and after this file and the analysis report existed (both are
referenced by the preregistration, so the suite's documentation-reference guards
require them on disk):

```
595 passed in 22.20s
```

Includes the 21 Session-14 tests, the Session-8 evidence-package guards,
`test_doc_references.py` (all `reports/*.md`, `reports/*.json` and verdict-anchor
references resolve), and every historical provenance check. No test was skipped at the
top level and no test failed.
