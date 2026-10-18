# Session 16 — Test Results

Environment: `.venv` (Python 3.12, numpy/pandas/scipy/scikit-learn as pinned by the repo),
run from the repository root on 2026-10-17.

## Focused suite

Command:

```
.venv/bin/python -m pytest tests/test_session16_concept_sufficiency.py -q
```

Result: **47 passed**, 0 failed, 0 skipped, 0 warnings (14.99 s).

The module loads `scripts/session16_concept_sufficiency.py` by path (not import) and pins the
production decisions the run makes:

| Section | What is pinned |
|---|---|
| 1. Input gates | every `RECORDED_INPUTS` row carries a full SHA-256; first-record rows exist; `_sha256` matches `hashlib`; output paths are the preregistered names; the baseline porcelain sha/count constants are well formed; `C3_INDICES` maps onto the expected concept bank |
| 2. Zero-fitting stance | source contains no `.fit(`; no `LogisticRegression`/`SVC`/`KNeighborsClassifier` in the module namespace; no `sklearn.linear_model`/`svm`/`neighbors` imports; `_refuse_existing` raises on existing targets and passes otherwise |
| 3. Positional contract | `_label_argmax_accuracy` / `_brier_multiclass` / `_macro_ovr_auroc` / `_concept_logloss_column` / `_per_case_wrong_counts` use matrix **position** for columns and schema **index** for truth (the empty-slice crash class from the first execution); a 7-concept schema with a 2-block arm matrix is the fixture |
| 4. Log-loss helpers | per-case concept log-loss mean equals `sklearn.metrics.log_loss` <= 1e-12; PREREG-CLIP at `np.finfo(float64).eps` without renormalisation; binary per-case log-loss equals sklearn |
| 5. Bootstraps | `_case_bootstrap` is seed-deterministic, brackets its point estimate, is reproduced by an independent same-stream rederivation, and skips degenerate resamples; `_paired_case_bootstrap` computes first-minus-second on identical resamples |
| 6. Association | Cramer's V is 1.0 under perfect association, near 0 under independence, records the fixed-category expected-count gate, and returns df 1 / v 0 for a constant column |
| 7. Anchor tables | exactly 8 AUROC anchors with the preregistered names; 14 Session-14 per-concept rows (7 concepts x 2 arms, 3 metrics each derived) covering the C3 bank; all 21 diagnostic anchors resolve inside the frozen `reports/encoder_diagnostic.json`; `_plain`/`_plain_dict` map non-finite values to `None` |
| 8. Run artifact | status recomputes from the recorded checks; all 86 anchors in the artifact match the script tables and passed; the eight AUROCs and all three oracle contrasts recompute from the stored per-case probabilities; per-concept concentration shares sum to 1; the H5 rule is applied as preregistered (0.7625 < 0.8 -> unresolved) with the in-sample convention recorded at 0.8210; annotation rows match the 1011-row loader view |
| 9. CSVs and ledger | per-case CSV is 80 rows x 54 columns with the exact preregistered header and its `*_pred`/`*_ll` columns recompute from the stored concept probabilities; the association CSV is 21 rows x 24 columns and agrees with the JSON rows; the hash ledger's output hashes match the files on disk, input rows record their gate results, and the ledger pins both the protocol and the script by SHA-256 |

## Repo guards

```
.venv/bin/python -m pytest tests/test_doc_references.py tests/test_adjudication.py -q
```

Result: **51 passed, 0 failed** (15.30 s combined with the focused file). In particular,
`tests/test_doc_references.py` resolves every `reports/*.md` citation made by this session's
protocol and reports, and `tests/test_adjudication.py` strict-parses
`reports/session16_concept_sufficiency_results.json` (it contains no `NaN`/`Infinity` tokens and no
non-finite floats — verified by an independent recursive scan).

## Full suite

```
.venv/bin/python -m pytest tests/ -q
```

Result: **688 passed, 0 failed** (baseline before Session 16: 641 passed; 47 new tests added).
Session 16 modified no existing test and no existing artifact.

## Defects caught by this suite before publication

1. **Positional/absolute column confusion** in the first execution (`argmax of an empty sequence`
   when a 3-wide C3 arm matrix was indexed with schema index 4): fixed in `_concept_logloss_column`,
   `_label_argmax_accuracy`, `_macro_ovr_auroc`, `_brier_multiclass`, and both call sites; pinned
   by the Section 3 tests.
2. **Concentration share denominator** (per-concept shares summed to 3.0 because the denominator was
   the sum of per-case means, not the concept total): fixed; pinned by the `sum == 1` artifact test.
3. **Stale loader row-count anchor** (1010 inherited from older documents vs the live loader's
   1011): replaced by loader-derived anchors (1011 / 252 / 413-203-395) checked against
   `concept_cbm.data.load_metadata`; pinned by the Section 8 tests.
