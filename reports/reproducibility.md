# Reproducibility

**Required by:** §12 of the proposal and objective O7.
**Scope:** how to obtain the environment, the data, the agent backend, and every artifact,
and what is *not* reproduced here.

---

## 1. Environment

Recorded from the environment this run executed in.

| Component | Version |
|---|---|
| Python | 3.12.13 |
| torch | 2.14.1+cpu |
| torchvision | 0.29.1+cpu |
| scikit-learn | 1.9.1 |
| scipy | 1.18.1 |
| numpy | 2.5.3 |
| pandas | 3.0.6 |
| Device | `cpu` |

The full 138-package graph is pinned in `environment.lock`, generated with
`uv pip freeze`. Recreate it with:

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python -r environment.lock
```

**CPU-only.** No CUDA device was present, so no result here has been observed on a GPU. A
re-run on different hardware will not produce bit-identical numbers; §6 states which
quantities are exactly reproducible and which are not.

---

## 2. Data

```bash
mkdir -p data && unzip -q Derm7pt.zip -d data/
```

Produces `data/Derm7pt/release_v0/` with `meta/meta.csv`, `meta/{train,valid,test}_indexes.csv`,
and `images/`. The archive contains 2058 entries.

Neither the archive nor the extracted tree is committed (see `.gitignore`): both are inputs,
re-obtained by the command above, not artifacts of this work.

**Integrity checks that run before anything is encoded** (`concept_cbm.data`):

- `assert_no_missing_concepts` — raises on any missing checklist cell. A missing label
  encodes as "absent", which would silently treat absence as a negative label; §6.3 forbids
  that, so the guard is a hard error. Verified: 0 missing cells in all seven columns.
- `assert_splits_disjoint` — raises if any case appears in two splits. Called at construction
  **and** again at the pipeline call site.

---

## 3. Agent backend

```bash
ollama pull local/qwen2.5:3b
```

Pinned in `configs/preregistration.md` §8. The model was selected empirically on 2026-10-10:
`local/qwen2.5:3b` returned schema-valid partitions 3/3 at ~5 s per call; `ornith-1.5:9b`
returned 0/3 and timed out on every attempt.

**Response caching.** Every LLM response is cached in `concepts/agent_cache.json`, keyed by a
SHA-256 of `backend + model + prompt`. Re-running with the cache present reproduces the
committed banks exactly, with **no network access**. Delete the file to force fresh calls.

The prompt embeds training-set concept prevalence, so a change to the split filter changes
the prompt and fires fresh calls. That is why the bank may differ between runs.

---

## 4. Running the study

```bash
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); from concept_cbm import pipeline; pipeline.run_study()"
```

`concept_cbm_guidelines.ipynb` is a thin driver over the same package.

Regenerate the dataset audit (measured from the data on disk, never hand-edited):

```bash
.venv/bin/python scripts/make_dataset_audit.py
```

Run the tests:

```bash
.venv/bin/python -m pytest tests/ -q
```

---

## 5. What determinism means here

| Quantity | Reproducible? | Why |
|---|---|---|
| Split assignment | **Exactly** | Stratified shuffle from a fixed seed (`CFG["split_seed"]`), over a case list fixed by the §5.4 filter |
| Feature extraction | **Exactly** | Frozen ResNet-50 weights, `eval()` mode, deterministic transform; cached by split digest + encoding digest |
| §5.4 filter and excluded IDs | **Exactly** | A deterministic function of the metadata |
| Linear CBM conditions (C0–C4, `oracle`, `C-Rule`) | **Exactly** | Closed-form fits on cached features |
| Agent bank selection | **Exactly, given the cache** | Responses are cached by prompt hash |
| Agent bank selection | **No, on a fresh cache** | A local LLM is not bit-reproducible across versions even at temperature 0 |
| Neural bottlenecks (`C1_nn`, `C3_nn`) | **Yes on identical hardware** | Seeded torch training; diverges across BLAS/hardware |

**The one genuinely irreproducible element is the agent's LLM call.** Everything downstream of
a committed bank is exactly reproducible from the committed artifacts.

---

## 6. Feature cache and why it is keyed the way it is

`data/features/{split}_{digest}_{backbone}_lvl{n}_enc{encoding_digest}.npz`

- `digest` — SHA-256 of the split's **case identifiers**. Re-splitting invalidates the cache.
- `enc{...}` — SHA-256 of the **encoding table** (`data.ENCODING_TABLE`).

The encoding digest exists because `concept_levels` is always 3 and therefore carries no
information about what a level *means*. Correcting `encode_level` — as this run did, mapping
`dotted` to level 2 — changes the meaning of level 2 without changing `n_levels`. Without the
encoding digest the pipeline silently reuses concept arrays built under the old mapping and
re-runs the whole study on stale labels while appearing to succeed. Six orphaned pre-digest
`.npz` files from an earlier run were found and removed.

To force re-extraction, delete `data/features/` and re-run.

---

## 7. Artifacts

Produced by `run_study()`:

| Path | Contents |
|---|---|
| `data/manifests/primary_splits.csv` | every case, its split, its official split, its encoded levels |
| `data/manifests/official_splits.csv` | the full official split assignment |
| `data/manifests/split_summary.json` | split rule, seed, counts, **and the full §5.4 record** |
| `data/manifests/excluded_inconsistent_cases.csv` | every excluded `case_num` (§5.4 item 4) |
| `concepts/schema/concept_schema_v1.0.0.json` | the ten-field §6.2 records |
| `concepts/edits.jsonl` | Appendix B edit log, one row per concept decision |
| `concepts/versions/bank_v1.json` | the four banks plus the prune reasons |
| `concepts/agent_cache.json` | LLM response cache |
| `configs/config.json` | the full run configuration |
| `experiments/manifest.json` | run metadata, banks, gate, comparisons, deviations |
| `reports/results_test.csv` | the §7 results table |
| `reports/results_per_seed.csv` | per-seed AUROC for stochastic conditions |
| `reports/concept_quality.csv` | per-concept accuracy and macro F1 |
| `reports/concept_interventions.csv` | masking and correction effects |
| `reports/feasibility_gate.json` | gate decision and the **measured** tolerance |
| `reports/primary_comparisons.json` | H1, H2 on both estimands, H4, Wilcoxon/Holm |
| `reports/guideline_coverage_and_redundancy.json` | coverage per bank + schema-level figure |
| `reports/explanation_traces.jsonl` | one §6.7 trace per test case |
| `reports/explanation_trace_audit.json` | automated recomputation checks (H5) |
| `reports/dataset_audit.md` | generated from the data on disk, incl. the §5.4 record |
| `reports/pre_remediation_hashes.txt` | hashes of the pre-remediation artifacts |

---

## 8. Verifying a re-run

```bash
# 1. split assignment is exact
.venv/bin/python -c "
import sys; sys.path.insert(0,'src')
import pandas as pd
print(pd.read_csv('data/manifests/primary_splits.csv').groupby('split').size())"

# 2. the encoding reproduces the published score (F1 regression guard)
.venv/bin/python -m pytest tests/test_splits_and_encoding.py -q -k seven_point

# 3. the full suite
.venv/bin/python -m pytest tests/ -q

# 4. diff this run's artifacts against the recorded hashes
sha256sum -c <(grep -v '^#' reports/pre_remediation_hashes.txt) 2>&1 | grep -v ': OK'
```

Step 4 is expected to report differences for every result artifact: this run follows a
corrected encoding, a §5.4 filter, and four code fixes. `reports/pre_remediation_hashes.txt`
records the pre-remediation state precisely so the difference is auditable rather than
ambiguous.

---

## 9. What is not reproduced here

- **No clean-environment rerun has been performed.** The run executed in the environment
  described in §1; the environment has not been rebuilt from `environment.lock` in a fresh
  container and compared. That step remains open.
- **No clinical validation.** No clinician reviewed the concept bank. `agent.audit_sample`
  records this explicitly; no expert-validation claim is made anywhere (§6.4 Step 6, §11.4).
- **No verified citations.** See `reports/novelty_search.md` §6 and `IMPLEMENTATION_PLAN.md`
  §3.6.
- **No localization.** Derm7pt ships no lesion masks and no attribute-level region
  annotations, so the trace records localization as explicitly unavailable rather than
  fabricating a substitute (§6.6).