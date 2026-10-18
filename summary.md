# Session 16 Summary — Concept Sufficiency, Error Attribution, and the E3 Decision

**Session outcome: `PASS`.** A zero-fitting audit of concept sufficiency, error attribution, and
annotation evidence was executed against frozen artifacts, reported, and tested. HEAD
`21d444e53e61efef712be9ecb38cc0cb3335c008`; the dirty-tree baseline was preserved — Session 16
added new files only (68 → 76 porcelain entries, all additions; no tracked file modified, no
commit).

## The five deliverables

| File | Role |
|---|---|
| `reports/session16_concept_sufficiency_protocol.md` | Preregistration: phases A–D, anchors, gates, stop rules, estimators, outputs (frozen before execution; SHA `cf10ad6c…`) |
| `reports/session16_concept_sufficiency_results.json` | Machine-readable results, schema `session16_concept_sufficiency/v1`, strict JSON, status `PASS`, 86 anchors (SHA `09a89e98…`) |
| `reports/session16_concept_sufficiency_analysis.md` | The substantive analysis: verified items, metrics, hypothesis table, deviations, artifact hashes, limitations |
| `reports/session16_next_experiment_protocol.md` | Preregistered **E3**: domain-pretrained encoder test (shortlist, eligibility rule, endpoints, futility stop, leakage safeguards) |
| `reports/session16_test_results.md` | Test evidence: 47 focused tests, repo guards, full suite, defects caught pre-publication |

Supporting artifacts: `scripts/session16_concept_sufficiency.py` (zero `.fit(`, refuses overwrite,
SHA `989680a6…`), `tests/test_session16_concept_sufficiency.py`,
`experiments/session16_concept_sufficiency/{hash_ledger.json, per_case_concept_errors.csv,
concept_label_association.csv}` (ledger SHA `60135b44…`).

## What was done

1. **Phase A (provenance):** 20 inputs re-hashed against recorded sources; the concept/label replay
   chain reproduces the S14/S15 per-case probabilities bit-exactly (0.0, repaired arms ≤ 1.56e-7);
   per-case log-loss equals `sklearn.metrics.log_loss` exactly; the seven-point reconstruction
   formula agrees with the published score for **1011/1011** rows (the live loader yields 1011
   rows — the "1010" in older documents is stale).
2. **Phase B (concept sufficiency):** predicted-C1 0.700229 vs oracle-all7 0.941648 (gap
   **0.241419**, prediction share **0.888879**). Bank composition ruled out at this test size
   (best-subset ceiling 0.033562 < resolvable margin 0.079845; all-seven minus C3-refit
   **+0.027841 [−0.0059, +0.0633]** includes zero).
3. **Phase C (error attribution):** repaired heads sharpen probability quality on
   `pigment_network` (−0.2322 [−0.4567, −0.0439]) and `dots_and_globules`
   (−0.2407 [−0.4199, −0.0839]) without moving 80-case argmax accuracy; errors are diffuse
   (top decile 29% / quartile 55% / half 80% of total concept loss; 19/80 cases ≥ 2 concepts
   wrong); concept-vs-label error correlation ρ = 0.44 [0.22, 0.63]; prefix-clustered sensitivity
   widens intervals but keeps conclusions (C3 −0.1654 [−0.2622, −0.0806]).
4. **Phase D (annotation evidence):** 0 missing concept cells, difficulty 385/372/254, 27
   `case_id`, 9 `notes`; single annotation pass, no annotator IDs, no repeats, no patient
   identifier; concept–label association table on the corrected test split; prefix-only majority
   0.7625 train-derived (docs' in-sample convention 0.8210 reproduced exactly).
5. **Hypotheses:** H1 **supported** (binding limit is image-to-concept representation), H3
   **unsupported** (bank composition), H2/H4/H5 unresolved, H6 partially_supported.
6. **Decision:** the decisive next step is preregistered E3 — domain-pretrained encoder through
   the unchanged pipeline, primary endpoint C3 per-concept accuracy (paired C1−C2, B=2000 seed 0),
   eligibility-only encoder selection (first eligible of four; skip-on-doubt; none → `BLOCKED`),
   single gated test read.

## Verification

- Focused suite: `47 passed` (`.venv/bin/python -m pytest tests/test_session16_concept_sufficiency.py -q`).
- Full suite: **688 passed** (baseline 641; +47 new tests), including doc-reference and strict-JSON
  guards; ledger re-verified after all report writes.
- Strict JSON independently scanned: no `NaN`/`Infinity` tokens, no non-finite floats.
- Session 16 artifacts (never overwritten): results `09a89e98…`, per-case CSV `76ef034f…`,
  association `37f7776f…`, ledger `60135b44…`, protocol `cf10ad6c…`, script `989680a6…` (full
  hashes in `reports/session16_concept_sufficiency_analysis.md` §9).

## Deviations recorded

Stale loader-row anchor corrected against the live loader (1010 → 1011; no preregistered anchor
changed), concentration share denominator fixed pre-publication (shares now sum to 1.0, pinned by
test), and the in-sample prefix-majority convention added to H5's evidence with the preregistered
rule applied unchanged.

## Next action

Execute E3 per `reports/session16_next_experiment_protocol.md`: start with the Derm1M source-list
audit for Derm7pt overlap, then pin the selected encoder revision and extract the 534 features.
Commit/tag only when requested.
