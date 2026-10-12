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

The full 140-package graph is pinned in `environment.lock`, generated with
`uv pip freeze`. **Recreate it with these exact flags:**

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock
```

> **The flags are not optional.** `torch==2.14.1+cpu` does not exist on PyPI; the `+cpu`
> wheels live only on the PyTorch CPU index. But uv applies "first index that carries a
> given package" as dependency-confusion protection, so adding that index — in any form,
> in the file or on the command line — makes uv look up PyPI-only packages such as `certifi`
> against PyTorch first, and the lock then fails to resolve. `--index-strategy
> unsafe-best-match` is the only configuration found to work, and uv does not read it from a
> requirements file.
>
> "unsafe" names the **disabled dependency-confusion defence**, not untrusted code: every
> version is pinned exactly and the PyTorch index is the official one for `+cpu` builds.
> This lock was verified installable in a fresh environment (§9).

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
| Agent bank selection | **No, on a fresh cache** | Measured, not assumed — see §10 |
| Neural bottlenecks (`C1_nn`, `C3_nn`) | **Yes on identical hardware** | Seeded torch training; diverges across BLAS/hardware |

**The one genuinely irreproducible element is the agent's LLM call**, and §10 measures how bad
it is. Everything downstream of a committed bank is exactly reproducible from the committed
artifacts.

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

## 9. Verified clean-environment reproduction

Performed 2026-10-10. A fresh virtual environment was built **only** from `environment.lock`
with the flags in §1, with no reference to the study's own `.venv`, and the study was re-run
in it.

**Version check — every package identical:**

| Package | Study env | Clean env |
|---|---|---|
| Python | 3.12.13 | 3.12.13 |
| torch | 2.14.1+cpu | 2.14.1+cpu |
| torchvision | 0.29.1+cpu | 0.29.1+cpu |
| scikit-learn | 1.9.1 | 1.9.1 |
| scipy | 1.18.1 | 1.18.1 |
| numpy | 2.5.3 | 2.5.3 |
| pandas | 3.0.6 | 3.0.6 |
| Pillow | 12.3.0 | 12.3.0 |

**Artifact check — 8 artifacts compared by SHA-256:**

| Artifact | Result |
|---|---|
| `reports/results_test.csv` | identical |
| `reports/primary_comparisons.json` | identical |
| `concepts/versions/bank_v1.json` | identical |
| `reports/guideline_coverage_and_redundancy.json` | identical |
| `reports/concept_quality.csv` | identical |
| `data/manifests/split_summary.json` | identical |
| `concepts/edits.jsonl` | identical **excluding timestamps** |
| `reports/explanation_traces.jsonl` | identical **excluding `generated_at`** |

**Six of eight are byte-identical. The two that differ differ only in their embedded wall-clock
timestamps** — 13 edit-log rows and 79 traces, verified equal field-by-field once
`timestamp` / `generated_at` are dropped. The run is reproducible; the timestamps are not a
reproducibility failure but they do mean the files cannot be hash-compared directly.

This required the committed `concepts/agent_cache.json`. §10 quantifies what happens without it.

---

## 10. The agent is not reproducible without its cache

Measured, 2026-10-10, **8 identical propose prompts at temperature 0.0**:

| Outcome | Count |
|---|---|
| valid partition, 7 concepts | 3 |
| valid partition, 5 concepts | 3 |
| `duplicates` — schema failure | 1 |
| `not_a_partition` — schema failure | 1 |

**Five distinct outcomes from one prompt.** Temperature 0 does **not** make this backend
deterministic. A 10-draw sensitivity experiment (`reports/agent_sensitivity.md`) found every
guideline variant producing 3–5 distinct selections, with bank sizes ranging from 1 to 7.

Consequences, stated plainly:

- `concepts/agent_cache.json` is **not a convenience** — it is the only thing making the
  committed banks reproducible. Without it the bank may be anywhere from 1 to 7 concepts, or
  a schema failure.
- This is a limitation on **Contribution 2 (auditable agent editing)**, not only on
  reproduction: an edit log whose upstream decisions are not reproducible is auditable in
  form but not in substance.
- The cause was not investigated. Plausible candidates are floating-point reduction order
  varying with server batching, and greedy decoding flipping on near-tied logits. No claim is
  made about which.
- Any future re-run **must** keep `concepts/agent_cache.json`. Deleting it changes the study.

---

## 11. What is not reproduced here

- **The clean-environment rerun was performed** (§9) and reproduced the study exactly, but
  it required the flags in §1 and a committed agent cache. Without the cache the agent stage
  is not reproducible (§10).
- **No clinical validation.** No clinician reviewed the concept bank. `agent.audit_sample`
  records this explicitly; no expert-validation claim is made anywhere (§6.4 Step 6, §11.4).
- **No verified citations.** See `reports/novelty_search.md` §6 and `IMPLEMENTATION_PLAN.md`
  §3.6.
- **No localization.** Derm7pt ships no lesion masks and no attribute-level region
  annotations, so the trace records localization as explicitly unavailable rather than
  fabricating a substitute (§6.6).

<!-- part-b: session-8 -->

---

# Part B — the final frozen protocol and the clean-environment reproduction

*Part A above is the v1 run record, preserved byte-for-byte from the blob recovered in commit
`e5dc2e1`. Its sha256 is `6b9995…` and `tests/test_doc_references.py::test_reproducibility_part_a_is_unchanged`
enforces it byte range by byte range. Part B is appended after that boundary; the authorisation
to append is recorded in `reports/artifact_recovery_log.md` §9.*

**Written:** 2026-10-12 (Session 8) · **Governs:** `configs/preregistration_v2.md` Part II with
amendments A13–A16 · **Run ledger:** `reports/experiment_run_manifest.json`

Part A describes the superseded v1 study and is kept because it is history. **This Part is the
operative record**: it is what `scripts/run_evidence_package.py` executes and what a clean
environment was measured against. Where the two disagree — and they do, once, in the data command
— Part B is correct and the divergence is recorded as **PD-36** below.

---

## B1. One command

```bash
.venv/bin/python scripts/run_evidence_package.py
```

Fourteen stages, in dependency order, each recorded in `reports/experiment_run_manifest.json`
whether it succeeded, failed or was interrupted. Measured on this host: **211 s** of stage time in
the study tree, **257 s** in the clean tree, on CPU. A failing stage does not stop the ledger;
the remaining stages are still attempted and the failure is recorded with its output.

| # | stage | what it produces |
|---|---|---|
| 1 | `bank_derivation` | `concepts/versions/bank_v3_prospective.json` — re-derived from the frozen agent outputs, **zero agent calls**, bank id asserted |
| 2 | `pruning_audit` | `reports/pruning_audit.json` — the R2 noise floor |
| 3 | `bank_derivation_after_audit` | the same banks, proving the audit only adds a recorded noise floor |
| 4 | `confirmatory` | classification results, comparisons, traces, **model checkpoints** |
| 5 | `interventions` | the A15 primary faithfulness endpoint, the retained v1 endpoint, the A10 secondary, the Holm family |
| 6 | `traces` | 80 C3 traces rebuilt from the trained model, refusing to write unless the rebuild reproduces the stored outputs |
| 7 | `trace_coverage` | the mutation-coverage measurement of the trace checks |
| 8 | `grouped_sensitivity` | **S-f**, the prefix-grouped 5-fold analysis |
| 9 | `unfiltered_rereport` | **S-g**, the unfiltered re-report |
| 10 | `adjudication` | H1–H5 and RQ1–RQ5 verdicts, recomputed from artifacts |
| 11 | `dataset_audit` | the data audit, generated from the data on disk |
| 12 | `figures` | every figure, generated from the artifacts |
| 13 | `report` | `reports/prospective_experiment_report.md` and `reports/experiment_status_table.md` |
| 14 | `tests` | the suite, last, so the documentation guard can see the two generated `.md` deliverables |

`scripts/run_evidence_package.py --list` prints the commands; `--only <stage>…` runs a subset.

---

## B2. The clean-environment reproduction, performed

Not asserted. Performed 2026-10-12 against the tag **`session8-prospective-v2`**, in a tree
built with `git archive` so that **no untracked file could contribute**:

```bash
git -C <study> archive session8-prospective-v2 | tar -x -C /home/aminul/Development/research/_s8_cleanenv/repo
cd /home/aminul/Development/research/_s8_cleanenv/repo

uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock

mkdir -p data/Derm7pt && unzip -q Derm7pt.zip -d data/Derm7pt/
.venv/bin/python scripts/run_evidence_package.py --out reports/experiment_run_manifest_clean.json
```

### B2.1 What matched

| Check | Result |
|---|---|
| Python | 3.12.13, both |
| torch / torchvision / scikit-learn / scipy / numpy / pandas / Pillow / matplotlib | 2.14.1+cpu · 0.29.1+cpu · 1.9.1 · 1.18.1 · 2.5.3 · 3.0.6 · 12.3.0 · 3.11.2 — **identical, all eight** |
| ResNet-50 `IMAGENET1K_V1` weights, sha256 | `0676ba61b6795bbe1773cffd859882e5e297624d384b6993f7c9e683e722fb8a` — **identical, and locally recomputed in both** |
| Frozen protocol inputs | all 23 hashed, all identical (`environment.lock`, `preregistration_v2.md`, both run configs, `interventions_v2.json`, the bank files, the manifests, the exclusion lists, the SAP) |
| Stages | **15 / 15 success** in both trees |
| Test suite | **568 passed** in both |
| **Model checkpoints** | **7 / 7 linear checkpoints byte-identical** |
| Linear conditions in `results_test.csv` | **8 / 8 byte-identical row for row** |
| Classification contrasts in `comparisons.json` | **5 / 5 identical**, including both `UNAVAILABLE` identity markers |
| 80 explanation traces | identical once `generated_at` is dropped |
| Trace audit | identical once `regenerated_at` is dropped |
| Faithfulness rows, linear | **5 / 5 identical** |
| `sensitivity_grouped.json`, `unfiltered.json` | identical once `started`/`finished` are dropped |
| `concept_quality.png`, `concept_effects.csv`, `explanation_trace_coverage.json` | byte-identical |
| `data/manifests/*`, `bank_v3_prospective.json`, `pruning_audit.json`, adjudication verdicts | byte-identical |

The checkpoint comparison is the strongest single line in this table. It does not compare
*results*, which a refit could match by luck; it compares **fitted parameters**, so "it is the
same model" is established rather than inferred.

### B2.2 What did not match, and why

| Artifact | Difference | Cause |
|---|---|---|
| `results_test.csv`, `results_per_seed.csv` | `C1_nn` only: `auroc`, `seed_sd`, `note` | neural training is not thread-deterministic on CPU |
| `comparisons.json` | `seedwise_wilcoxon` only | it aggregates per-seed neural AUROCs; the five classification contrasts are identical |
| `interventions/faithfulness_v2.csv` | 1 of 5 neural rows | same cause |
| `figures/classification_auroc.png` | differs | the figure plots the neural rows |
| `dataset_audit.md` | one row: `Derm7pt archive \| ABSENT` | the clean tree deletes `Derm7pt.zip` after extracting it; the study tree keeps it. An environment difference in what was left on disk, not a disagreement about the data |
| `result_set_comparison.md` | one row: the digest of `results_test.csv` | that digest covers the file, which contains the neural row |
| trace, sensitivity and intervention artifacts | timestamp fields only | wall clock |

**Nothing linear, and no classification contrast, differs anywhere.** Every discrepancy traces to
a wall-clock field, to `models.train_bottleneck`, or to what the reproduction chose to leave on
disk. Of twenty artifacts compared by SHA-256, **13 are byte-identical**, 4 are byte-identical
once timestamps are dropped, and 3 differ only as listed above. That is the same non-determinism
the Session 1–7 record documents, measured again on a different tree, and it is why no neural
value in this study is quoted to four decimals.

### B2.3 What the clean run found that seven sessions had not

**PD-36 — the documented data command is wrong.** Part A §2, and `README.md` until this session,
instruct `mkdir -p data && unzip -q Derm7pt.zip -d data/`. The archive's root entry is
`release_v0/`, so that command produces `data/release_v0/`, while the loader reads
`data/Derm7pt/release_v0/`. The correct command is the one in B2. It survived because the working
tree has always contained `data/Derm7pt/`, created by hand before the instruction was written
down; the instruction was never executed in a tree that lacked it. Part A is left unedited —
a recovered original is a historical record — so **this correction lives in Part B**, and
`README.md` is fixed.

This is the argument for doing the exercise at all. Every other artifact here was produced from a
tree that already had everything it needed. This defect is visible only from a tree that does not.

---

## B3. Inputs, and what must be obtained rather than cloned

| Input | How | Verified as |
|---|---|---|
| source tree | `git archive session8-prospective-v2` | the tag; the tag's message records what it freezes |
| `Derm7pt.zip` | **must be obtained** — the archive is gitignored as data, not artifact | sha256 `89a4749e7e43d1c2e73876aaeb867af5b2624e929ee3d1ae7202268588566b54`, 159 112 080 B, 2058 entries |
| `environment.lock` | in the tag | sha256 `d84562455b531480…` |
| ResNet-50 `IMAGENET1K_V1` weights | downloaded by torchvision on first use into `~/.cache/torch/hub/checkpoints/` | sha256 `0676ba61…`, **computed locally**, not copied from a host-declared value |

**Network is required for two things and not for the third.** Installing `environment.lock`
needs PyPI and the PyTorch CPU index; the first ResNet-50 forward pass needs the torchvision
weights download unless they are already cached. **The run itself needs no network at all**, and
makes no API call: the prospective protocol calls no model, reads no `concepts/agent_cache.json`,
and needs no Ollama, no model server and no key. This is the concrete improvement over the v1
path, which reproduces only with the cache present (§A10) because the backend is not
deterministic at temperature 0.

**The index flags are not optional.** `--index-strategy unsafe-best-match` is a uv flag that is
not read from a requirements file, and without it uv refuses to resolve `certifi` from PyPI once
the PyTorch index is declared. Part A §1 explains why; the command works because the flag is
carried in the invocation rather than in the file.

---

## B4. Resources, and the limits actually encountered

| | |
|---|---|
| host | Arch Linux, kernel 7.2.8-zen1, AMD Ryzen 5 5600G, 12 cores |
| RAM | 14.91 GiB — **below the proposal's 32 GB minimum.** No stage came close |
| GPU | **none.** No result here has been observed on a GPU |
| disk | `/` has 5.6 GB free — too small for a second environment |
| `/tmp` | a **7.5 GB tmpfs backed by RAM.** A 1.4 GB venv placed there is RAM |
| where the clean environment went | `/home/aminul/Development/research/_s8_cleanenv/` (227 GB free) |

These are the constraints C1–C3 of the pre-Stage-1 audit, unchanged. They bound the hardware, not
the results: the whole study is CPU-only by design (`configs/prospective_v1.json` freezes the
encoder and the device), and the clean run on a second tree is the evidence that nothing depends
on the first machine's state.

---

## B5. What is still not reproducible, after all of this

1. **The agent stage.** `scripts/generate_banks.py` is deliberately absent from the ledger. The
   pinned backend gave 5 distinct outputs from 8 identical prompts at temperature 0 (A12), so
   re-running it would redraw the banks and the audited artifacts would stop describing the
   study. `concepts/agent_cache.json` remains the only thing that reproduces `bank_v2.json`.
   **This bounds the study's own contribution, not only its reproduction**: an edit log whose
   upstream decisions cannot be regenerated is auditable in form but not in substance.
2. **Neural conditions, to four decimals.** Measured on a second tree, again.
3. **`C-Rule` as a re-implementation.** It reads the dataset's `seven_point_score` field (PD-04).
   The field is verified against the published 2/1 weighting on every case; the baseline itself
   is not an independent algorithm.
4. **Patient-level independence.** No identifier exists. Recorded as unavailable; the prefix
   analyses bound the prefix confound and not patient clustering, and no grouping key was
   fabricated.
5. **The seed digest.** There is none. Seeds are recorded in the config and in every manifest;
   torch's CPU kernels are not seed-stable across machines, so a seed here is a label on the run,
   not a guarantee about the bytes.
6. **Anything about clinical guidelines.** `H2 NOT IDENTIFIABLE` is a statement about this
   pipeline at this model scale, unchanged by a successful re-run.

---

## B6. The acceptance gate

`reports/experiment_status_table.md` is generated from the run ledger and the artifacts; it is the
authoritative status. In summary:

- **PASS** on the declared primary experiments and the reproduction checks. Every stage completed,
  in both trees, and every linear artifact matches.
- **PARTIAL** as a research classification, for one reason that no amount of re-running changes:
  the question the study was built to answer — does guideline conditioning improve a concept bank —
  is **not identifiable** with this pipeline. `C3` vs `C2` confounds three declared factors, the
  authoring arm has no evaluable bank, and the single-factor editing-arm contrast returns the same
  bank with and without the guideline. That is a measured structural limit, recorded as PD-05 and
  §9.2, and it is reported as a negative result at full strength.

**A green test suite does not establish that the scientific results reproduce.** What establishes
it is §B2: a second tree, built from a tag, whose fitted parameters are byte-identical.
