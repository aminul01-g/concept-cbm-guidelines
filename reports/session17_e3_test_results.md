# Session 17 — E3 Execution — Test Results

Environment: `.venv` (Python 3.12.13, numpy 2.5.3, pandas 3.0.6, scikit-learn 1.9.1, torch
2.14.1+cpu, torchvision 0.29.1+cpu, open_clip 3.3.0), run from the repository root on
2026-10-17. Machine-readable run: `reports/session17_e3_results.json`.

## Focused suite

Command:

```
.venv/bin/python -m pytest tests/test_session17_e3.py -q
```

Result: **63 passed**, 0 failed, 0 skipped (15.26 s). Before execution the same file reported
46 passed / 17 skipped: every artifact assertion is guarded by `skipif` until the run writes the
results JSON, ledger, freeze, encoder audit, clarifications, and per-case CSV.

The module loads `scripts/session17_e3_execution.py` by path (not import) and pins the production
decisions the run makes:

| Section | What is pinned |
|---|---|
| 1. Frozen-input gates | every hard-gate digest is a full SHA-256 and matches the file on disk (three caches, four checkpoints, manifest, protocol, S16 anchor source); `_sha256` matches `hashlib`; output paths are the preregistered names; the session-17 namespace never writes `data/features` (`featmod.extract` absent from the source); C3 bank/schema constants; `encoding_digest()` still equals the frozen `af9820c4`; grid `[0.01, 0.1, 1.0, 10.0]`, tolerance 5e-7, futility margin 0.02, minimum effect 0.05 |
| 2. Clarifications and audit | E3-C1..E3-C6 present in order with the recorded wording (raw-embedding reading, `< +0.02` futility, ≤5e-7 harness); the four-candidate audit is in frozen order with the recorded verdicts; selection is the first eligible candidate; the revision is a pinned 40-hex commit; SkinMap is `ineligible`; encoder files include the safetensors and exclude the `.bin`; feature names follow the frozen cache convention |
| 3. Leakage ordering | source order: clarifications write → encoder download (pinned `revision=SELECTED["revision"]`) → validation freeze → single test read; `test_read=False` and `test_read_count=1` markers; `_extract_clip` is a raw `encode_image` pass (no `normalize`, no `linalg.norm`); the ENV-OPENCLIP deviation is recorded |
| 4. Harness arithmetic | `_arrays_from_heads` round-trips through `confirmatory.apply_checkpoint` ≤1e-12; `_concept_matrix` reproduces `models.predict_concepts` and the softmax/sigmoid/constant head math; `_identity_vs_stored` passes on identical arrays, flags perturbed coefficients, and reports missing concept keys |
| 5. Pipeline identity | `_fit_bank` is deterministic and bit-agrees with `experiments.run_linear_cbm` on synthetic inputs (same concept C, label C, probabilities, test proba); choices stay on the shipped grid; per-case log-loss mean equals `sklearn.metrics.log_loss` ≤1e-12; `_quality_rows == _concept_quality` |
| 6. Decision machinery | `_decide` covers all four preregistered cells including the `positive_below_minimum_effect` residual and the boundary values (CI low exactly 0 → inconclusive; point exactly +0.05 → supported); `_is_futile` is strictly below +0.02; both bootstraps are seed-deterministic, case-level, first-minus-second, and reproduce an independent same-stream rederivation; `_paired_difference` equals `metrics.paired_difference` field-for-field; `_write_json` never emits bare `NaN`/`Infinity` |
| 7. Run artifact | status recomputes from its own checks; all five anchors recompute from the stored per-case probabilities and agree with their own pass flags; the primary decision cell recomputes from the stored interval; the label contrast equals a fresh `metrics.paired_difference`; the freeze hash recorded in the results equals the file on disk |
| 8. Ledger and tables | every ledger output hash matches the file on disk; all input rows matched and carry full digests; protocol and script hashes match; non-futile runs record exactly one post-freeze test read; the encoder audit records the selection, 512-d raw embedding spec, and load route; clarifications file matches the script constants; the per-case CSV is 80 rows × 27 columns with the exact preregistered header and reproduces the stored probabilities |

## Repo guards

```
.venv/bin/python -m pytest tests/test_doc_references.py tests/test_adjudication.py -q
```

Result: **52 passed, 0 failed** (2.87 s). `test_doc_references.py` resolves every `reports/*.md`
citation and `reports/*.{json,csv}` reference made by this session's script and reports;
`test_adjudication.py` strict-parses `reports/session17_e3_results.json` (no `NaN`/`Infinity`
tokens, no non-finite floats).

During the pre-run window the doc-reference guard reported exactly one expected failure: the new
script cites its own `reports/session17_e3_results.json`, which cannot exist before the first
execution (identical transient to Sessions 15/16). Every terminal status of the script — `PASS`,
`PARTIAL`, `FUTILE`, or `BLOCKED` — writes the results JSON, so the reference resolved on the
first run; the suite is green with no exemption added to `UNRESOLVED_BY_DESIGN`.

## Full suite

```
.venv/bin/python -m pytest tests/ -q
```

Result: **751 passed, 0 failed** (baseline before Session 17: 688 passed; 63 new tests added).
Session 17 modified no existing test. The environment lock gained the open_clip tree (five pins,
no pin changed; diffed byte-for-byte against `uv pip freeze` before committing the edit).

## Defects caught by this suite before publication

1. **`_identity_vs_stored` `label_coef` crash** — the harness-gate comparator iterated every key
   ending in `_coef`, which includes `label_coef`, and `int("coef")` raised `ValueError`. On the
   first execution this would have crashed the gate that the protocol requires to pass *before*
   any C1 fit. Caught by the Section 4 tests, fixed in the script (concept keys filtered; missing
   keys degrade to `concept_keys_equal = false` instead of a traceback) before the run; the run
   then recorded bit-exact harness comparisons.
2. **Two test-side key mismatches** after the run (`c3_bank` vs `C3_bank`; ledger input rows
   carry `actual`/`expected`, not `sha256`): fixed in the test module — the production artifact
   was correct and strict-JSON valid; only the assertions were wrong.
