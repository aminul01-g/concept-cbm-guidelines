# Demonstration and execution guide

**Project:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models
**Audience:** the candidate, examiners, and anyone reproducing the result
**Last verified:** 5 December 2026

This guide has three routes. For a **defence demonstration**, use Route A and then Route B. Route
C is the full scientific reproduction and is expensive; it is not required to demonstrate the
result.

| Route | Time | What it proves | Needs |
|---|---|---|---|
| **A. Verify the evidence** | 2–3 min | Every reader-facing number is re-derived from frozen artifacts; 788 tests pass, 2 skip by design | Python environment |
| **B. Rebuild the outputs** | 1–2 min | Figures, manuscript PDF, and defence deck are generated from committed artifacts | Python environment + Chromium |
| **C. Re-run the study** | Hours | The pipeline reproduces the prospective run from raw data | Derm7pt data, CPU/GPU, optionally Ollama |

---

## 0. One-time environment setup

```bash
cd concept-cbm-guidelines

# Python 3.12 virtual environment
uv venv --python 3.12 .venv

# CPU-only PyTorch wheels (the lock file header has the exact command)
uv pip install --python .venv/bin/python \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  -r <(grep -v '^#' environment.lock)

# If the process-substitution form is not available in your shell, materialise the file:
grep -v '^#' environment.lock > /tmp/requirements.txt
uv pip install --python .venv/bin/python \
  --extra-index-url https://download.pytorch.org/whl/cpu -r /tmp/requirements.txt
```

Check the environment:

```bash
.venv/bin/python - <<'PY'
import sys, torch, sklearn, numpy, matplotlib
print(sys.version)
print("torch", torch.__version__, "sklearn", sklearn.__version__,
      "numpy", numpy.__version__, "matplotlib", matplotlib.__version__)
PY
```

Expected: Python 3.12, `torch 2.14.1+cpu`, `sklearn 1.9.1`, `numpy 2.5.3`,
`matplotlib 3.11.2`.

### If you need to rebuild the PDF or deck

- **Chromium** is required for `scripts/build_pdf.py` (`/usr/bin/chromium` or
  `google-chrome`).
- `python-pptx` is required for `scripts/build_defence_deck.py`; it is included in the
  environment if you installed from `environment.lock`. If not:
  `uv pip install --python .venv/bin/python python-pptx`.

---

## Route A — Verify the evidence (recommended for the defence)

### A1. Full test suite

```bash
.venv/bin/python -m pytest tests/ -q
```

Expected tail:

```
788 passed, 2 skipped in ~110s
```

The two skips are the Session-8 dirty-tree comparison tests (`test_session8_evidence_package.py`):
on a clean checkout there is nothing to compare against. On a dirty tree the same suite reports
790 passed, 0 skipped.

The suite includes read-only verifiers that recompute the evidence from frozen artifacts. They
write nothing and read no held-out labels. The important ones:

| Verifier | What it checks |
|---|---|
| `scripts/session18_consolidation_verify.py` | E3 evidence chain, anchors, per-case recomputation, decision cell, p-floor, environment lock |
| `scripts/session21_faithfulness_verify.py` | Faithfulness endpoints and access counters |
| `scripts/session22_audit_verify.py` | Robustness, statistics, leakage, reproducibility |
| `scripts/session23a_remediation_verify.py` | R1–R7 corrections, including the R2 paired-zero re-derivation |

### A2. Headline numbers, re-derived in one command

```bash
.venv/bin/python - <<'PY'
import json, csv
r = {row["condition"]: row for row in csv.DictReader(open("reports/prospective_v2/results_test.csv"))}
c = json.load(open("reports/prospective_v2/comparisons.json"))["comparisons"]
e = json.load(open("reports/session17_e3_results.json"))
f = json.load(open("reports/prospective_v2/interventions/faithfulness_v2.json"))

print("C3 AUROC           ", r["C3"]["auroc"])
print("C0 AUROC           ", r["C0"]["auroc"])
print("C3 - C0            ", c["H1 C3 vs C0 (classification, descriptive)"])
print("E3 primary         ", e["primary"]["observed_diff"], e["primary"]["bootstrap"]["ci_low"], e["primary"]["bootstrap"]["ci_high"])
print("H3/RQ3 C3          ", f["primary"]["C3"]["v2_primary_symmetry"]["paired_difference"])
print("C2 evaluable?      ", r["C2"]["status"], "-", r["C2"]["note"][:80])
PY
```

Expected: C3 0.6972, C0 0.7452, C3−C0 −0.0477 [−0.119, +0.0107], E3 +0.104167
[+0.054167, +0.162500], H3 +0.2816 [0.1622, 0.4042], C2 `unevaluable`.

### A3. What to say while it runs

> "The tests are not a smoke test. They re-derive every linear endpoint from the frozen
> artifacts, check the checkpoint identities, and verify that the faithfulness audit read one
> test feature file and zero test label files. The negative result is reproducible, not just
> reported."

---

## Route B — Rebuild the figures, manuscript, and deck

```bash
.venv/bin/python scripts/render_final_figures.py   # -> paper/figures/*.png + SOURCES.md
.venv/bin/python scripts/build_manuscript.py      # -> paper/manuscript.md
.venv/bin/python scripts/build_pdf.py             # -> paper/manuscript.html + manuscript.pdf
.venv/bin/python scripts/build_defence_deck.py    # -> docs/defence/...pptx
```

Expected outputs:

| Output | Size / check |
|---|---|
| `paper/figures/fig01…fig10.png` | 10 PNGs, 200+ dpi |
| `paper/manuscript.pdf` | 30 A4 pages, 10 embedded figures |
| `docs/defence/Concept_CBM_Defence_Presentation.pptx` | 27 slides, speaker notes |
| `paper/figures/SOURCES.md` | figure-to-artifact mapping |

The figure script reads only committed CSV/JSON. If an input is missing, it fails loudly rather
than drawing a placeholder.

### B1. Open the manuscript

```bash
xdg-open paper/manuscript.pdf        # Linux
open paper/manuscript.pdf            # macOS
```

### B2. Open the deck

```bash
libreoffice --impress docs/defence/Concept_CBM_Defence_Presentation.pptx
# or open it in PowerPoint / Google Slides
```

The speaker notes contain the spoken script for each slide.

---

## Route C — Re-run the study from raw data

This route is for a full reproduction, not a defence demo. It needs the Derm7pt release and,
for bank generation, a local Ollama model.

### C1. Obtain the data

Place `Derm7pt.zip` in the repository root and extract it **into** `data/Derm7pt` (the archive's
root entry is `release_v0/`):

```bash
mkdir -p data/Derm7pt
unzip -q Derm7pt.zip -d data/Derm7pt/
test -f data/Derm7pt/release_v0/meta.csv && echo "data OK"
```

Raw data are git-ignored by design.

### C2. Re-derive the frozen banks (no agent calls)

```bash
.venv/bin/python scripts/derive_prospective_banks.py
```

This applies the pre-declared R1/R2/R3 pruning rules to the recorded unpruned agent outputs. It
asserts the expected bank id
`d99493a887b8f189a8aca7239659fd491d90005c2499b71a4ff4bbea232b6576`; a mismatch voids the run.

### C3. Run the prospective evaluation

```bash
.venv/bin/python scripts/run_confirmatory.py --config configs/prospective_v2.json
```

This fits the linear and neural conditions, writes `reports/prospective_v2/`, and exports
checkpoints. Linear conditions are bitwise deterministic; neural conditions are not
thread-deterministic on CPU, so quote a range for `C1_nn`.

### C4. Run the faithfulness audit (optional, read-only)

```bash
.venv/bin/python scripts/session21_faithfulness.py --dry-run   # gate only, writes nothing
.venv/bin/python scripts/session21_faithfulness.py             # full audit
```

The audit reads frozen checkpoints and the stored trace. It records access counters: 1 test
feature read, 0 test label reads, 0 test concept reads.

### C5. Optional: regenerate the agent banks

Only needed if you want to re-execute the LLM agent. Requires Ollama and `qwen2.5:3b`:

```bash
ollama pull qwen2.5:3b
.venv/bin/python scripts/generate_banks.py --conditions C1 C2 C3 C4 --draws 10
```

The frozen bank used by the study is committed, so this step is **not** required to reproduce
the reported results. The agent is declared non-deterministic at temperature 0.0; the cache
anchors the reported run to one execution history.

---

## Defence demonstration: a 6-minute flow

| Minute | Action | What to say |
|---|---|---|
| 0:00 | Open `paper/manuscript.pdf` at the title page | "This is the final manuscript; the evidence base is frozen." |
| 0:30 | Open `reports/prospective_v2/results_test.csv` | "C3 is 0.6972, C0 is 0.7452, and C2 is unevaluable because its bank is empty." |
| 1:30 | Run the Route A2 snippet | "These are the numbers the manuscript reports; here they are re-derived." |
| 2:30 | Run `pytest tests/ -q` (or show a saved run) | "788 tests pass and 2 skip by design; the verifiers are read-only." |
| 4:00 | Show `paper/figures/fig04_verdict_matrix.png` | "Every hypothesis has a verdict; none was tested and rejected." |
| 5:00 | Show `docs/defence/...pptx` slide 19 | "The trace is arithmetically exact but rank-inconsistent — the key caution." |
| 6:00 | Stop | "The contribution is the negative result and the audit method." |

Keep a terminal at the repository root with the environment activated. Do **not** run a full
retrain during the defence.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: pptx` | deck builder dependencies not installed | `uv pip install --python .venv/bin/python python-pptx` |
| `build_pdf.py` raises `FileNotFoundError` | Chromium not found | install Chromium or set the `chrome` path in `scripts/build_pdf.py` |
| `Page load failed: net::ERR_FILE_NOT_FOUND` | wrong browser binary or path | use `/usr/bin/chromium`, not a sandboxed wrapper |
| `Derm7pt` loader cannot find `meta.csv` | archive extracted to `data/release_v0` | move `release_v0` into `data/Derm7pt/` |
| `feature cache` mismatch | data or encoding changed | delete the stale cache under `data/features/` and re-extract |
| `agent: model not pulled` | Ollama model absent | `ollama pull qwen2.5:3b`, or use the frozen banks |
| tests fail on `session18` HEAD pin | repository history moved | the verifier accepts descendants; if it fails, run `git log --oneline -1` and check the pin |
| `PermissionError` on `experiments/` | read-only checkout | run from a writable clone |
| PDF has no images | HTML built from a different working directory | run `build_pdf.py` from the repository root |

---

## Expected outputs at a glance

```
paper/
  manuscript.md
  manuscript.html
  manuscript.pdf          # 30 pages
  figures/
    fig01_pipeline.png
    fig02_case_flow.png
    ...
    fig10_guideline_effect.png
    SOURCES.md
docs/defence/
  Concept_CBM_Defence_Presentation.pptx
  viva_preparation_guide.md
  research_explanation_guide.md
  defence_speaking_script.md
```

## Environment notes

- The environment is CPU-only by default. The neural conditions are small; a GPU is not needed.
- `torch==2.14.1+cpu` is installed from the PyTorch CPU index, not PyPI.
- The DermLIP weight blob (~599 MB) is **not** tracked. E3 feature files and linear-probe
  checkpoints are tracked; see `NOTICE.md` for the unresolved licence question.
- The faithfulness audit is read-only by construction; it does not overwrite frozen artifacts.
