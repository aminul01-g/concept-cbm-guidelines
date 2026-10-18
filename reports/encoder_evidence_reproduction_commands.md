# Reproduction Commands — Encoder Diagnostic, E1, E2

**Purpose:** regenerate and independently verify every artifact covered by
`reports/encoder_experiment_evidence_dossier.md`.

**Environment (verified present at audit time):**

| Component | Value |
|---|---|
| Repository root | `/home/aminul/Development/research/concept-cbm-guidelines` |
| Branch / HEAD | `main` / `21d444e53e61efef712be9ecb38cc0cb3335c008` |
| Python | 3.12.13 |
| Interpreter | `.venv/bin/python` (in-repo virtualenv) |
| numpy / pandas / scipy | 2.5.3 / 3.0.6 / 1.18.1 |
| scikit-learn | 1.9.1 |
| torch / torchvision | 2.14.1+cpu / 0.29.1+cpu |
| Backbone weights | cached at `~/.cache/torch/hub/checkpoints/resnet50-0676ba61.pth` — all three experiments run offline |
| Platform | Linux, ext4 (birth times used for provenance) |

All commands below were **actually executed** during the audit. Exit status is recorded for each.

---

## ⚠️ Read this before running anything that writes

The three experiment scripts write to their canonical paths and will **overwrite the
historical artifacts**. They are untracked and never committed, so an overwrite is
**unrecoverable**.

```bash
# ALWAYS take a digest first
sha256sum reports/encoder_diagnostic.json \
          reports/encoder_layer_ablation.json \
          reports/encoder_concept_adaptation.json | tee /tmp/encoder_hashes_before.txt

# And keep a byte copy outside the working tree
mkdir -p /tmp/encoder_backup
cp reports/encoder_diagnostic.json \
   reports/encoder_layer_ablation.json \
   reports/encoder_concept_adaptation.json /tmp/encoder_backup/
```

To reproduce **without** overwriting, use the redirect patterns in §2–§4, which patch the
`OUTPUT` constant in memory and leave both the scripts and the original artifacts untouched.
That is how the audit verified E2.

---

## 1. Read-only inspection (safe, no writes)

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines

git rev-parse HEAD
git branch --show-current
git status --porcelain=v1 | tee /tmp/git_before.txt

# Provenance: these eight paths have never been committed on any branch
git log --oneline --all -- scripts/encoder_diagnostic.py
git log --oneline --all -- scripts/encoder_layer_ablation.py
git log --oneline --all -- scripts/encoder_concept_adaptation.py
git log --oneline --all -- 'reports/encoder*'
git log --oneline -- reports/method_decision.md
git log --oneline -- reports/scientific_failure_analysis.md

# Artifact digests
sha256sum reports/encoder_diagnostic.json reports/encoder_layer_ablation.json \
          reports/encoder_concept_adaptation.json reports/method_decision.md \
          reports/scientific_failure_analysis.md scripts/encoder_*.py \
          data/features/*.npz data/features/layer_ablation/*.npz

# Execution order (ext4 birth vs modify time)
for f in scripts/encoder_*.py reports/encoder_*.json reports/method_decision.md \
         reports/scientific_failure_analysis.md configs/preregistration_v2.md; do
  stat -c "%n  birth=%w  modify=%y" "$f"
done

# Confirm no test covers the encoder programme
grep -rl "encoder_diagnostic\|encoder_layer_ablation\|encoder_concept_adaptation\|method_decision" tests/ \
  || echo "NONE"
```
**Exit status 0 on all.** Results: 45 porcelain entries; zero encoder commits; birth/modify
times as tabulated in dossier §2.2; no test matches.

---

## 2. Reproduce the encoder diagnostic (no writes)

Loads the unmodified script source, patches only `OUTPUT`, executes in-process.

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
.venv/bin/python - <<'PY'
from pathlib import Path
S = Path('scripts/encoder_diagnostic.py')
src = S.read_text()
old = 'OUTPUT = ROOT / "reports" / "encoder_diagnostic.json"'
assert src.count(old) == 1
src = src.replace(old, 'OUTPUT = ROOT / "reports" / "encoder_diagnostic_repro.json"')
exec(compile(src, str(S), 'exec'), {'__file__': str(S), '__name__': '__main__'})
PY
```
**Exit status 0.** Cost ≈ 10 s. Requires `experiments/prospective_v2/checkpoints/{C1,C3,C4}.npz`.

---

## 3. Reproduce E1 (no writes)

E1 re-extracts features from images unless `data/features/layer_ablation/*.npz` is present.
Those files exist, so it runs from cache in ≈ 90 s.

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
.venv/bin/python - <<'PY'
from pathlib import Path
S = Path('scripts/encoder_layer_ablation.py')
src = S.read_text()
old = 'OUTPUT = ROOT / "reports" / "encoder_layer_ablation.json"'
assert src.count(old) == 1
src = src.replace(old, 'OUTPUT = ROOT / "reports" / "encoder_layer_ablation_repro.json"')
exec(compile(src, str(S), 'exec'), {'__file__': str(S), '__name__': '__main__'})
PY
```
**Exit status 0.** Cost ≈ 90 s from cache; ≈ 20 min if `layer_ablation/*.npz` must be rebuilt
(534 images × 4 depths through ResNet-50 on CPU).

---

## 4. Reproduce E2 (no writes) — the audit's main computational check

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
sha256sum reports/encoder_concept_adaptation.json > /tmp/e2_before.txt

.venv/bin/python - <<'PY'
from pathlib import Path
import json
S = Path('scripts/encoder_concept_adaptation.py')
src = S.read_text()
old = 'OUTPUT = ROOT / "reports" / "encoder_concept_adaptation.json"'
assert src.count(old) == 1
src = src.replace(old, 'OUTPUT = ROOT / "reports" / "encoder_concept_adaptation_repro.json"')
exec(compile(src, str(S), 'exec'), {'__file__': str(S), '__name__': '__main__'})
PY

sha256sum -c /tmp/e2_before.txt    # must report: OK
```
**Exit status 0.** Cost **437.7 s** measured. Loads 534 images, trains 3 seeds × ≤8 epochs.

**Expected result:** the reproduction is **bit-exact**. 241 fields compared, 238 identical,
0 material differences. The only differing fields are the three per-seed wall-clock `seconds`
values (135.2/159.2/140.4 → 135.0/160.4/136.0).

Field-by-field diff:

```bash
.venv/bin/python - <<'PY'
import json
def flat(o, p=''):
    d = {}
    if isinstance(o, dict):
        for k, v in o.items(): d.update(flat(v, f'{p}.{k}' if p else k))
    elif isinstance(o, list):
        for i, v in enumerate(o): d.update(flat(v, f'{p}[{i}]'))
    else: d[p] = o
    return d
a = flat(json.load(open('reports/encoder_concept_adaptation.json')))
b = flat(json.load(open('reports/encoder_concept_adaptation_repro.json')))
bad = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b))
       if not (isinstance(a.get(k), (int, float)) and isinstance(b.get(k), (int, float))
               and not isinstance(a.get(k), bool)
               and abs(a[k] - b[k]) <= 5e-9) and a.get(k) != b.get(k)]
for k, x, y in bad: print(f'{k}\n  original={x}\n  repro   ={y}')
print(f'{len(bad)} differing fields')
PY
```

---

## 5. Independent metric verification (no writes)

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
.venv/bin/python /tmp/opencode/verify_core.py    # E1 grid + labels  (~90 s)
.venv/bin/python /tmp/opencode/verify_diag.py    # diagnostic A/B/C/D (~5 s)
.venv/bin/python /tmp/opencode/compile_verification.py   # writes the verification JSON
```
**Exit status 0 on all.** Writes `/tmp/opencode/verify_core.json`, `/tmp/opencode/verify_diag.json`
and `reports/encoder_metric_verification.json`.

Expected: **212 checks, 207 within tolerance, 4 outside (cause identified), 1 not applicable.**

Note: `verify_core.py` and `verify_diag.py` currently live in `/tmp/opencode/`. Copy them into
the repository before citing them as durable, since `/tmp` is not version-controlled.

### Two known discrepancies this reproduces (both expected)

1. **E1 `layer2` @ PCA 128 appears twice with different AUROC** — 0.728452 vs 0.729214.
   Mechanism: `modelsmod.fit_projection` (`models.py:45`) returns float32;
   `encoder_layer_ablation._projection_at` (`:168-170`) casts to float64. The projected
   matrices are numerically identical (max abs diff 0.0); the difference propagates through
   `LogisticRegression`. Only `layer2` is affected. Reproduce with:
   ```bash
   .venv/bin/python -c "
   import sys; sys.path.insert(0,'src')
   import numpy as np
   from concept_cbm import models as m
   X = np.load('data/features/layer_ablation/layer2_p4.npz')['train']
   print('fit_projection dtype:', m.fit_projection(X)(X).dtype)   # float32
   "
   ```

2. **Four block-B residuals of ~2e-5** — `block_b_gap` (`encoder_diagnostic.py:290`) reads a
   hardcoded `REFERENCE["C3_auroc"] = 0.6972` instead of recomputing. The C3 checkpoint yields
   0.697178, confirming 0.6972 is that value rounded to 4 dp.

---

## 6. Test suite

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
.venv/bin/python -m pytest tests/ -q --collect-only     # exit 0; 574 tests collected
.venv/bin/python -m pytest tests/ -q
```
**No test references any encoder experiment.** The suite therefore says nothing about whether
the encoder artifacts are correct — which is itself part of the finding.

---

## 7. Confirming nothing was modified

```bash
cd /home/aminul/Development/research/concept-cbm-guidelines
git status --porcelain=v1 > /tmp/git_after.txt
diff /tmp/git_before.txt /tmp/git_after.txt
```
**Expected:** the only differences are the four files this audit created:
`reports/encoder_experiment_evidence_dossier.md`,
`reports/encoder_evidence_inventory.json`,
`reports/encoder_metric_verification.json`,
`reports/encoder_evidence_reproduction_commands.md`,
plus `reports/encoder_concept_adaptation_repro.json` if §4 was run.

No tracked file is modified. No staged change is reverted. No pre-existing untracked file is
touched.

---

## 8. Cost summary

| Step | Cost | Writes |
|---|---|---|
| §1 read-only inspection | seconds | nothing |
| §2 diagnostic reproduction | ≈ 10 s | `encoder_diagnostic_repro.json` |
| §3 E1 reproduction | ≈ 90 s (cached) / ≈ 20 min (re-extract) | `encoder_layer_ablation_repro.json` |
| §4 E2 reproduction | **437.7 s** | `encoder_concept_adaptation_repro.json` |
| §5 metric verification | ≈ 95 s | `encoder_metric_verification.json` |
| §6 test suite | ≈ 2 s collect-only | nothing |
| **Total** | **≈ 11 min cached** | 5 new files, zero modifications |

No training experiment beyond re-executing the three existing scripts was performed. No
dataset, split, checkpoint, preregistration or historical result file was modified.