# Release Checklist

> ## Status — all steps executed 2026-10-13
>
> Steps 1–11 are **done**. Steps 5–9 and the step-10 minors were applied in the follow-up pass;
> steps 1–4 in the first. Nothing was committed, pushed, published, or deleted. Nine new guard
> tests were added and every one was mutation-tested by reintroducing its defect.
>
> | | Item | Result |
> |---|---|---|
> | 1 | Stage the Session-9 layer | 6 files staged (4 deliverables + these 2 reports) |
> | 2 | `README.md:50` | `0.7346 / 0.0128 / 0.6089` + Session-10 note recording all three value-sets |
> | 3 | `comparability_audit.md` | row, assurance and `+0.0000` corrected; header labelled LIVE-with-corrections |
> | 4 | `make_dataset_audit.py` | generator emits `TestEncoding::`; 3× regeneration byte-identical |
> | 5 | Six stale bundle references | all repointed to `adjudication_v2` |
> | 6 | Builder defaults | flipped; `--experiment-out` help text corrected |
> | 7 | Ten dead anchors | **Option B taken instead of A** — ten explicit anchors added; all 20 pointer occurrences resolve; `adjudication_v2/` byte-identical |
> | 8 | Register bound | PD-01 – PD-56; PD-47/48 added; PD-49 – PD-56 registered |
> | 9 | Documentation guard | widened to `.json`/`.jsonl`/`.csv`; `test_analysis_pointers_resolve` added; both mutation-tested |
> | 10 | Minors | D9–D13, D15, D17–D19 all fixed |
> | 11 | Re-verify | **574 passed**; protected namespaces clean |
>
> **Deviations from this checklist, both deliberate and both recorded in the audit:**
>
> 1. **Step 7 took Option B, not Option A.** Dropping the `#fragment` pointers would have forced a
>    bundle regeneration to keep the generator consistent, which re-randomises `C1_nn`. Adding ten
>    `<a id="…">` anchors fixes all twenty occurrences with **zero** artifact churn, and
>    `reports/adjudication_v2/` remains byte-identical to its pre-remediation digests.
> 2. **Step 10's D12 was reclassified as a real defect, not a typo**, and became PD-56. The
>    `.strip()` in `_git_state` ate the status prefix of the first porcelain line, truncating
>    `dirty_paths[0]` *and* risking a false `source_dirty`. Now guarded by
>    `TestGitStateIsRecordedFaithfully`, which reproduces `EADME.md` if the bug returns.
>
> **Still open, carried forward, not closed by this work:** PD-37, PD-38, PD-42, PD-43, PD-48.
>
> The remaining release question is not a defect question. See §5.

---

**Prepared by:** independent audit, 2026-10-13
**Audit:** `reports/final_independent_audit.md`
**Subject commit at audit time:** `21d444e`
**Verdict at audit time:** **PARTIAL — not releasable**

> **This document commits, pushes, publishes and deletes nothing.** Every item states an action
> and a reversible command for a human to run. Nothing below has been executed. No file has been
> modified, staged, or removed as part of the audit.

---

## 0. Why the release was held (now cleared — see the status block above)

Three blockers. Each is independently sufficient. **None requires re-running an experiment** —
all are reporting surface, packaging, or generator robustness.

| ID | Blocker | Audit |
|---|---|---|
| **B1** | `README.md:50` reports `prospective_v1` numbers inside the table labelled *"the corrected, prospective result"* | D1 |
| **B2** | `comparability_audit.md` carries the same stale row **and** the retracted `X1 vs C3 = +0.0000`, with no supersession label | D2, D3 |
| **B3** | The entire Session-9 layer is untracked; a clone has none of it | D7 |

Plus one that only surfaces when someone follows the documented reproduce command:

| **B4** | `make_dataset_audit.py:362` still emits a broken pytest node id, so running the pipeline silently reverts a hand-applied correction | D16 |

**After B1–B4: re-run `pytest tests/ -q` and confirm 568 passed. Then re-run the full evidence
package in an isolated tree and confirm the only differences are `C1_nn` and wall-clock (§4).**

---

## 1. Sequence

Steps are ordered so that no step is invalidated by a later one. Do not batch.

### Step 1 — Stage the Session-9 layer *(B3 / D7)*

The four deliverable reports are untracked while `README.md` and
`reports/protocol_deviation_register.md` already reference them. Nothing is lost by staging.

```bash
git add reports/final_research_verdict.md \
        reports/final_proposal_compliance_matrix.md \
        reports/final_research_report.md \
        reports/deviation_and_limitation_register.md
git status --short          # expect 4 × 'A'
```

**Check:** `git ls-files reports/ | grep -E 'final_|deviation_and'` returns four paths.
**Undo:** `git reset reports/final_*.md reports/deviation_and_limitation_register.md`

---

### Step 2 — Fix `README.md:50` *(B1 / D1)*

Three cells, one row:

```diff
-| `C1_nn` — neural, fixed bank | 7 | 0.7391 † | 0.0136 | 0.6214 | 1.000 |
+| `C1_nn` — neural, fixed bank | 7 | 0.7346 † | 0.0128 | 0.6089 | 1.000 |
```

Source of truth: `reports/prospective_v2/results_test.csv`.
Independently confirmed against a third run (0.7368 / 0.0101 / 0.6214) — see audit §3.1.

**Check:** `grep 'C1_nn.*fixed bank' README.md` shows `0.7346`, `0.0128`, `0.6089`.
**Undo:** restore the three digits.

---

### Step 3 — Fix `comparability_audit.md` *(B2 / D2, D3)*

Three edits in one file.

**3a — correct the stale row (line 58)**
```diff
-| `C1_nn` | 7 | 1.000 | 0.7391 | 0.0136 |
+| `C1_nn` | 7 | 1.000 | 0.7346 | 0.0128 |
```

**3b — correct the assurance beneath it (lines 64-71).** It names
`reports/prospective_v1/results_test.csv` and says *"The artifact value is correct"*, and claims
`C1_nn` and `C4_nn` *"are not expected to differ"* — a premise the v2 run contradicts
(0.7346 vs 0.7391). Append a dated Session-10 note alongside, per the project's established
practice of leaving original text visible.

**3c — retract the identity presented as a result (line 77)**
```diff
-| **RQ2′** `X1` vs `C3` | `guideline_supplied` only | **+0.0000** | the effect of the guideline, editing arm |
+| **RQ2′** `X1` vs `C3` | `guideline_supplied` only | **UNAVAILABLE** | *an identity, not a result* — the banks are the same three concepts |
```
Append the correction note. The already-correct wording is at `README.md:68-76`.

**3d — add a supersession label to the file header**, or state which run it describes. It is not
labelled superseded anywhere today.

**Check:** `grep -n '0.7391\|+0.0000' reports/comparability_audit.md` returns nothing
outside a quoted historical note.
**Undo:** `git checkout reports/comparability_audit.md` *(only if it is not yet committed)*

---

### Step 4 — Fix the generator behind D16 *(B4)*

**Fix the source, not the output.** `scripts/make_dataset_audit.py:362`:

```diff
-    add("`tests/test_splits_and_encoding.py::test_encoded_levels_reconstruct_the_published_"
-        "seven_point_score`;")
+    add("`tests/test_splits_and_encoding.py::TestEncoding::test_encoded_levels_reconstruct_"
+        "the_published_seven_point_score`;")
```

**Check — the test that proves it.** Regenerate and confirm the output no longer reverts:

```bash
.venv/bin/python scripts/make_dataset_audit.py
git diff --stat -- reports/dataset_audit.md     # expect: no reversion of the TestEncoding fix
```

**Do not skip this.** If it is skipped, the next person who runs the documented single command
silently undoes the working-tree correction.

---

### Step 5 — Repoint the five stale bundle references *(D5)*

| File:line | Change |
|---|---|
| `reports/statistical_analysis_report.md:4` | `reports/adjudication/` → `reports/adjudication_v2/` |
| `reports/hypothesis_adjudication.md:4` | `reports/adjudication/` → `reports/adjudication_v2/` |
| `reports/hypothesis_adjudication.md:71` | `reports/adjudication/hypothesis_detail.json` → `…/adjudication_v2/…` |
| `reports/rq_adjudication.md:4` | `reports/adjudication/` → `reports/adjudication_v2/` |
| `reports/original_results_reproduction.md:4` | `reports/adjudication/reproduction.csv` → `…/adjudication_v2/…` |
| `scripts/build_adjudication.py:15` | docstring `reports/adjudication/` → `reports/adjudication_v2/` |

**Check:** `grep -rn 'reports/adjudication/' --include='*.md' reports/ | grep -v adjudication_v2`
returns only entries that *describe* the defect (PD-31, PD-41, and the README's correction note).

---

### Step 6 — Flip the adjudication builder's defaults *(D6)*

```python
# scripts/build_adjudication.py:51-52
REPORT_DIR     = cfgmod.REPORTS / "adjudication_v2"
EXPERIMENT_DIR = cfgmod.EXPERIMENTS / "adjudication_v2"
```

The runner already passes these flags explicitly (`run_evidence_package.py:150-151`); this makes
the bare invocation — the one the docstring at line 6 advertises — correct.

**Check:** `.venv/bin/python scripts/build_adjudication.py && git status --short reports/adjudication_v2`
shows the operative bundle refreshed, and `reports/adjudication/` untouched.
**Undo:** `git checkout reports/adjudication reports/adjudication_v2 experiments/adjudication experiments/adjudication_v2`

---

### Step 7 — Decide the anchor question *(D4)*

Two options. **Option A is recommended** — it is truthful and requires no code change.

**Option A — drop the fragments.** In `scripts/build_adjudication.py`, change the ten
`analysis=` values (lines 610, 640, 673, 698, 721, 764, 790, 816, 840, 861) from
`reports/rq_adjudication.md#rq1` to `reports/rq_adjudication.md`, then correct the two claims that
the pointers all resolve:

- `README.md:376` — *"(10 pointers, all resolving)"*
- `reports/final_research_verdict.md:321` — *"ten analysis pointers, all resolving"*

…to state that all ten **files** resolve. This is accurate.

**Option B — emit real anchors.** Add `## H1 {#h1}`-style explicit anchors, or compute the GitHub
slug from each heading. More work, and the anchors then depend on heading text that has already
been rewritten twice.

**Check (either option):** for each of the ten pointers, confirm the path exists *and*, if a
fragment is retained, that a heading slugifies to it.

---

### Step 8 — Correct the register bound *(D8)*

`README.md:519` says *(PD-01 – PD-46)*; the register runs to **PD-48**. Add rows for **PD-47**
(RESOLVED) and **PD-48** (OPEN — cosmetic) to the table at lines 522-533.

**Check:** `grep -c '^### PD-' reports/deviation_and_limitation_register.md` = 12 for the
Session-9 set, highest ID `PD-48`; README's bound matches.

---

### Step 9 — Extend the documentation guard *(D14)*

The guard has exactly the two blind spots where D3–D5 live. In
`tests/test_doc_references.py`:

1. widen `REPORT_REF` beyond `.md` to include `.json` and `.csv` (D5);
2. add an anchor check — parse `reports/….md#frag`, assert a heading slugifies to `frag` (D4).

This is what turns three documentation defects from "found by hand" into "caught by the suite".

---

### Step 10 — Minors, in one pass

| # | Change | Where |
|---|---|---|
| D9 | apply `P_VALUE_FLOOR` so H3/RQ3 report `1e-12`, not `0.0` | `hypothesis_verdicts.json:192`, `rq_verdicts.json` |
| D10 | mark the H1 row in the verdict §1.1 table as sourced from RQ1, or blank it | `final_research_verdict.md:40` |
| D11 | add the two canonical verdict strings to the vocabulary table | `final_proposal_compliance_matrix.md` §0.2 |
| D12 | fix the dropped leading `e` in a recorded dirty path | `experiment_run_manifest.json` → `git.dirty_paths[0]` |
| D13 | state the denominator ("two of five hypotheses") | `statistical_analysis_report.md:254` |
| D15 | remove the 5 orphaned `*_nn.npz`, or move them out of `checkpoints/` | `experiments/prospective_v2/checkpoints/` |
| D17 | restate "1 of 10" as a range, or restrict to the 8 linear conditions | `final_research_verdict.md:127` |
| D18 | quote both observed Wilcoxon values, or report as unstable | `README.md:487`, `final_research_verdict.md:264` |
| D19 | `… .get('describe') or 'the tagged tree'` | `render_experiment_report.py:578` |

**D15 caution.** Before deleting, confirm nothing references them:
`grep -rn '_nn\.npz' --include='*.py' --include='*.md' --include='*.json' .` must return nothing.
Audit §D15 confirms this today. They were added in `174e0b0` and are inert. **If in doubt, move
rather than delete** — the project's own practice, per `figures/index.json`'s `superseded_note`, is
to retain superseded artifacts and label them.

---

### Step 11 — Re-verify

```bash
.venv/bin/python -m pytest tests/ -q
# expect: 568 passed   (568 + any tests added in step 9)

# full isolated reproduction — see section 4
# expect: 15/15 success; every difference traceable to C1_nn or a wall-clock field
```

Then re-run the audit's §3.3 comparison table. **The acceptance test is that no *new* class of
difference appears.**

---

## 2. Do not do

| Action | Why |
|---|---|
| **Do not re-run any experiment.** | Every primary result reproduced. B1–B4 are text and packaging defects. |
| **Do not "fix" `reproducibility_prospective.md:29` (`379 passed`).** | Correct historical record. See audit D20. |
| **Do not touch `configs/preregistration*.md`.** | Amendments must stay prospective. Verified unamended. |
| **Do not touch `configs/prospective_v2.json` or `configs/interventions_v2.json`.** | In the 23 frozen inputs; any edit breaks the protocol. |
| **Do not regenerate `prospective_v1/`.** | Retained history, byte-identical to its recorded digests. |
| **Do not delete `reports/adjudication/`.** | Its broken pointers are the evidence for PD-31 and PD-41. Label it; do not erase it. |
| **Do not retune β, the pruning threshold, or the margin.** | All disclosed post-hoc (PD-44, comparability_audit §4). |
| **Do not push.** | `main` is 13 commits ahead of `origin/main`. Pushing is a human decision. |

---

## 3. Blocking items carried forward from the register

These are **already registered** and remain open. The audit did not close them and does not
propose closing them.

| ID | Status | Item |
|---|---|---|
| PD-37 | OPEN | The A15 control redesign had no register entry until Session 9 |
| PD-38 | OPEN | "No narrative rendering" was false; generators need regeneration |
| PD-42 | OPEN | Adjudicated H4 makes an equivalence claim its field name forbids |
| PD-43 | OPEN | Adjudicated H5 records `checks_per_trace: 12`, the superseded harness |
| PD-48 | OPEN | A section reference in the S-g artifact points at the wrong section |

**Note on PD-38:** the audit found the same class of defect independently and at larger scale —
a hand-corrected output whose generator was never fixed (D16). PD-38's "generators need
regeneration" may have the same latent instance.

---

## 4. Reproducibility command sequence

Copy-paste, from a clean tree. Each step lists the failure it avoids.

```bash
REPO=<path to concept-cbm-guidelines>
cd "$REPO"
```

**1 — Environment.** `--index-strategy` is required: `torch==2.14.1+cpu` is not on PyPI, and uv's
index-priority rule otherwise hides the PyTorch index behind a 404.
```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python \
    --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r environment.lock
```
*Verify:* `.venv/bin/python -c "import torch,sklearn,numpy,pandas;print(torch.__version__)"` →
`2.14.1+cpu`.

**2 — Data.** The archive's root entry is `release_v0/`, so it must be unpacked **into**
`data/Derm7pt`, not into `data/`. Getting this wrong produces `data/release_v0/`, which the loader
does not read (PD-36). It went unnoticed for seven sessions because every working tree already had
the directory.
```bash
cp /path/to/Derm7pt.zip .
mkdir -p data/Derm7pt && unzip -q Derm7pt.zip -d data/Derm7pt/
ls data/Derm7pt/release_v0/meta/meta.csv     # must exist
```

**3 — Pipeline.** Fifteen stages in dependency order. No model server, no API key, no network.
```bash
.venv/bin/python scripts/run_evidence_package.py
```
*Verify:* `stage_status_counts == {"success": 15}`. Expected wall time ≈ 205 s on CPU.

**4 — Tests.** Also stage 15; running separately is for a clean log.
```bash
.venv/bin/python -m pytest tests/ -q
```
*Verify:* **568 passed**.

**5 — Integrity check.**
```bash
.venv/bin/python - <<'EOF'
import json, hashlib, pathlib
m = json.load(open('reports/experiment_run_manifest.json'))
bad = []
for p, want in m['frozen_inputs'].items():
    got = hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
    if got != want: bad.append(p)
print(f"frozen inputs: {len(m['frozen_inputs'])}  mismatched: {len(bad)}")
for p in bad: print("  ", p)
print("stages:", m['stage_status_counts'])
print("agent calls:", m['agent_calls_made'])
EOF
```
*Verify:* `mismatched: 0`, `{'success': 15}`, `0`.

**6 — Isolated reproduction** (optional; this is what the audit ran).
```bash
DEST=/tmp/cbm-repro
mkdir -p "$DEST"
tar --exclude='./.git' --exclude='./.venv' --exclude='__pycache__' \
    --exclude='./data/Derm7pt' --exclude='./data/features' -cf - . | (cd "$DEST" && tar -xf -)
ln -s "$REPO/.venv"        "$DEST/.venv"
ln -s "$REPO/data/Derm7pt" "$DEST/data/Derm7pt"
cp -a "$REPO/data/features" "$DEST/data/features"   # copy, not link — the pipeline writes here
cd "$DEST" && .venv/bin/python scripts/run_evidence_package.py
```
*Notes:* the venv is a pure interpreter+deps container (`concept_cbm` is **not** installed into
`site-packages`; scripts set `sys.path` from `__file__` at `run_evidence_package.py:43`), so
symlinking it is safe and the clone's own `src/` is what imports. Copy `data/features` rather than
linking, or the run writes through the symlink into the real tree.

*Expected differences vs the committed tree — and only these:*
- `C1_nn` in `results_test.csv`, `comparisons.json`, `concept_quality.csv`, `concept_effects.csv`,
  `faithfulness_v2.{json,csv}`, and `seed_level_tests.json`
- wall-clock fields (`generated_at`, `started`, `finished`, log timestamps, `Generated:` headers)
- absolute paths in logs and `checkpoints/index.json`
- 3 of 5 figures (`classification_auroc`, `concept_quality`, `faithfulness_endpoints`)

**Everything else must be byte-identical.** A difference outside that list is a new finding.

---

## 5. Sign-off

| Criterion | Status |
|---|---|
| 15/15 stages reproduce from an isolated tree | **PASS** |
| 568 tests pass | **PASS** |
| 23/23 frozen protocol inputs verify | **PASS** |
| 7/7 fitted checkpoints byte-identical | **PASS** |
| 8/8 linear conditions byte-identical | **PASS** |
| 5/5 classification contrasts identical | **PASS** |
| 80/80 traces identical except `generated_at` | **PASS** |
| No preregistration, config, bank or result artifact modified | **PASS** |
| No credentials, restricted data, or model weights | **PASS** |
| No test-set-driven selection, pruning, or protocol change | **PASS** |
| Primary reporting surface free of superseded numbers | **FAIL** — B1, B2 |
| Retracted claims withdrawn everywhere | **FAIL** — B2 |
| Session-9 layer present in the repository | **FAIL** — B3 |
| Corrections survive regeneration | **FAIL** — B4 |

**Recommendation: PARTIAL. Do not release. Clear B1–B4, re-verify, re-audit.**
