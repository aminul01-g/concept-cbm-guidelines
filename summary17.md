# Session 17 Summary — E3: Domain-Pretrained Encoder Test (Executed)

**Session outcome: `PASS` — the preregistered E3 hypothesis is supported.** The frozen DermLIP
ViT-B-16 encoder, run through the unchanged concept/label pipeline, lifted C3 per-concept accuracy
by +10.4 pp over the fresh ResNet-50 harness control (95% CI [+5.4, +16.3]). HEAD
`21d444e53e61efef712be9ecb38cc0cb3335c008`; the dirty-tree baseline was preserved — additions
only (79 → 84 porcelain entries) plus one deliberate tracked edit, `environment.lock` (five added
pins, no pin changed; recorded as ENV-OPENCLIP). No commit, no tag.

## The three deliverables

| File | Role |
|---|---|
| `reports/session17_e3_execution_report.md` | Execution report: eligibility/gate provenance, harness gate, futility stop, validation freeze and the single test read, primary and secondary results, interpretation, §6 H1/H4/H6 bookkeeping, deviations |
| `reports/session17_e3_results.json` | Machine-readable results, schema `session17_e3_results/v1`, strict JSON, status `PASS`; 10 matched input digests, 5 exact anchors, primary/secondary comparisons, per-case outputs, audit |
| `reports/session17_e3_test_results.md` | Test evidence: 63 focused tests, repo guards, full suite, defects caught before publication |

Supporting artifacts: `scripts/session17_e3_execution.py` (SHA `774ed326ad5bb557…`),
`tests/test_session17_e3.py`,
`experiments/session17_e3/{hash_ledger.json (15 outputs), encoder_audit.json, clarifications.json,
validation_freeze.json (SHA cb150245…), per_case_predictions.csv, features/, checkpoints/, encoder/}`,
and the `environment.lock` pin update.

## What was done

1. **Eligibility audit and pinning:** the frozen first-eligible rule selected
   `redlessone/DermLIP_ViT-B-16` (Derm1M source list documents no Derm7pt figures; residual
   web-sourced caveat recorded verbatim). Revision pinned at
   `2509ca14a9971bdee4a1e35d8c107754fd158631`; eight files fetched (598 MB safetensors) after the
   user cleared the HF gate as `aminul01-hg`; cards archived.
2. **Clarifications E3-C1..E3-C6** hashed (`4ca4f9d0…`) before any image was read: shipped tuning
   grid `[0.01, 0.1, 1.0, 10.0]`, raw 512-d embeddings with no L2 (E3-C2), futility/harness
   definitions, residual decision cell.
3. **Fresh extraction of all 534 images:** the ResNet-50 arm reproduced the frozen caches
   **bit-identically** (max abs diff 0.0); the DermLIP arm wrote 512-d raw embeddings (finite,
   norms 9.18–10.93) into the session-17 namespace only.
4. **Harness gate 6/6:** C2 arrays/projection bit-exact vs shipped checkpoints; validation
   concept probabilities 2.93e-07, log-loss 5.34e-09, label probabilities 1.15e-07 (tolerance
   5e-7). All five anchors exact (C0 0.745233, shipped C3 0.697178, shipped C1 0.700229,
   oracle_C3_refit 0.913806, oracle_all7 0.941648).
5. **Futility stop cleared:** validation C3 accuracy C1 0.708333 vs C2 0.637500 →
   **+0.070833 ≥ +0.02** → proceed.
6. **Validation freeze then one test read:** `validation_freeze.json` (SHA `cb150245…`) written
   before `y_test` was touched; ledger records `test_read_count = 1`, test read after freeze.
7. **Primary result (n = 80 / 23 positives):** C1 0.779167 (187/240) vs C2 0.675000 (162/240),
   observed **+0.104167**, bootstrap mean +0.104240, 95% CI **[+0.054167, +0.162500]**,
   p = 1e-12 → decision **`supported`**.
8. **Secondary (exploratory):** all-seven +0.062447 [+0.026741, +0.098214]; label AUROC C1
   **0.905416** vs C2 0.697178 (equal to shipped C3 replay, bit-identical arm); oracle_C3_refit −
   C1 = +0.008590 [−0.071653, +0.097664]; paired C3 log-loss difference −0.345104
   [−0.494819, −0.208542].
9. **Protocol §6 bookkeeping recorded** (in the execution report; no earlier artifact rewritten):
   H1 remains supported, now attributed in part to pretraining domain; H4 partially resolved
   (374 images + annotation granularity not the sole binding constraint; data-scale arm untested);
   H6's "beyond these features" caveat now evidenced. H3 unaffected; H2/H5 untouched.
10. **Deviations recorded:** `ENV-OPENCLIP` (open_clip tree added to the lock), `E3-EMBED` (raw
    embeddings), `E3-CLAR` (clarifications file). One production defect caught pre-run and fixed:
    the `_identity_vs_stored` harness comparator crashed on the `label_coef` key.

## Verification

- Focused suite: `63 passed` (`.venv/bin/python -m pytest tests/test_session17_e3.py -q`).
- Repo guards: `52 passed` (`tests/test_doc_references.py` + `tests/test_adjudication.py`).
- Full suite: **751 passed** (baseline 688; +63 new tests), including doc-reference and strict-JSON
  guards; the ledger re-verified (15/15 output hashes match files on disk).
- Strict JSON independently scanned: no `NaN`/`Infinity` tokens, no non-finite floats.
- `environment.lock` diffed against `uv pip freeze`: byte-identical package set after the edit.
- Session 17 artifacts (never overwritten; outputs refuse pre-existing paths): results
  `reports/session17_e3_results.json`, freeze `cb15024506e3bd52…`, clarifications `4ca4f9d0…`,
  script `774ed326ad5bb557…`, protocol `2ed8c1d5…`.

## Deviations recorded

ENV-OPENCLIP (lock +five pins, no pin changed), E3-EMBED (raw-embedding reading, clarified
pre-extraction), E3-CLAR (clarifications SHA); corrected pre-run: the harness comparator's
`label_coef` crash (caught by tests, fixed before execution so the gate could pass).

## Next action

Fold the E3 outcome into the project's living verdict documents (`reports/final_research_verdict.md`,
`reports/experiment_status_table.md`, …) — pending decision, not done here (those files are
mid-edit by the finalization workstream). Commit/tag only when requested.
