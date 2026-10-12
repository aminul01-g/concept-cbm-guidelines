# Reproducibility — prospective run (`prospective_v1`)

**Written:** 2026-10-11 (Session 4)
**Governs:** `scripts/audit_pruning.py`, `scripts/derive_prospective_banks.py`,
`scripts/run_confirmatory.py`
**Companion:** `reports/reproducibility.md` — Part A is this run's v1-era record, preserved
byte-for-byte; **Part B (Session 8) is the operative clean-environment record** and supersedes
this document on everything about how a rerun is executed and verified.

The corrected case set invalidates every v1 number: PD-02 moved 438 of 527 primary cases and PD-06
removed nine clinical photographs. The v1 artifacts are retained unmodified; this document records
how the corrected run is executed and what about it is deterministic.

---

> **Superseded in part (Session 8).** This document records how the Sessions 4–7
> `prospective_v1` run was executed and what was deterministic *at that time*. It remains the
> record of that run. For the rerun, for the two declared analyses that had never been executed
> when this file was written (S-f, S-g), and for the clean-environment verification, read
> `reports/reproducibility.md` Part B and `reports/prospective_experiment_report.md`. Nothing
> below was rewritten: a run record is history.

## 1. Order matters

```bash
.venv/bin/python scripts/audit_pruning.py             # -> reports/pruning_audit.json
.venv/bin/python scripts/derive_prospective_banks.py  # -> concepts/versions/bank_v3_prospective.json
.venv/bin/python scripts/run_confirmatory.py           # -> reports/prospective_v1/, experiments/prospective_v1/
.venv/bin/python -m pytest tests/ -q                   # 379 passed
```

`derive_prospective_banks.py` reads `reports/pruning_audit.json` when present, purely to carry each
pruned concept's bootstrap SD into the bank record. It is not a dependency: run it first or last and
the banks are identical either way.

---

## 2. What is deterministic, and what is not

| Stage | Deterministic? | Why |
|---|---|---|
| Data loading, splits, manifests | **yes** | fixed seed `20261010`, fixed index convention, fixed exclusion list |
| Feature extraction | **yes** | frozen encoder, no augmentation, `torch.no_grad`; the `.npz` cache is keyed on split membership **and** encoding digest |
| `audit_pruning.py` | **yes** | bootstrap seed `20261011` fixed in the script |
| `derive_prospective_banks.py` | **yes** | deterministic rules over a committed artifact; **zero agent calls** |
| `run_confirmatory.py` | **yes** | ten fixed seeds `0…9`; the linear conditions are closed-form |

Re-running all three scripts reproduces every reported number. Verified in this session by
executing `run_confirmatory.py` twice and diffing `reports/prospective_v1/results_test.csv`.

**The agent stage is the only nondeterministic component, and this run does not invoke it.** The
unpruned agent outputs are frozen in `concepts/versions/bank_v2.json`; only the deterministic
R1/R2/R3 rules are re-applied, on statistics measured on the corrected case set. The backend is not
deterministic at temperature 0 (8 identical prompts produced 5 distinct outcomes — preregistration
A12), so re-running the agent would redraw the banks and the audited artifacts would no longer
describe the study. `concepts/agent_cache.json` is therefore still required to reproduce
`bank_v2.json`, and **not** required to reproduce the prospective run.

---

## 3. Feature caches

The corrected splits have new membership digests, so every cache key changed and every `.npz` was
re-extracted. The superseded caches are preserved under `concepts/historical/features_v1/`
alongside the superseded manifests. Deleting them loses nothing.

---

## 4. Cost

The whole run — 15 conditions, 10 seeds, 2000-resample bootstraps, 100 random controls per
intervention family, 80 explanation traces — completes on CPU in well under two minutes. The
dominant cost is the one-time ResNet-50 feature extraction (~90 s), cached thereafter.

---

## 5. Environment

Unchanged from `reports/reproducibility.md` §1–§9, including the required index flags:

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock
```

No agent backend is required for the prospective run. `concepts/agent_cache.json` is not read.

---

## 6. What this does not reproduce

Nothing about guideline conditioning. `H2` remains **NOT IDENTIFIABLE**
(`configs/preregistration_v2.md` §9.2):

- the C3-vs-C2 contrast confounds three declared factors (`guideline_supplied`, `generation_mode`,
  `seed_bank`);
- the authoring arm `C2` has no evaluable bank — its one authored concept is pruned to nothing;
- the single-factor editing-arm contrast `X1` vs `C3` returns the same bank with and without the
  guideline.

Reproducing this run reproduces that negative result. It does not produce evidence about clinical
guidelines, and no re-run of this pipeline would. What would: a backend whose repeat distribution
is a point mass, or annotations outside the seven-point checklist so the unconstrained arm is not a
subset of the guideline's own criteria. Neither is available on this dataset.