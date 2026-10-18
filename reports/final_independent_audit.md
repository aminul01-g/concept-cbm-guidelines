# Final Independent Audit

> ## Remediation status — 2026-10-13, later the same session
>
> **The verdict below is the point-in-time record and is deliberately not rewritten.** All four
> release blockers and all six majors have been remediated; §4 remains the evidence that they
> existed. Current state:
>
> | Was | Defect | Status |
> |---|---|---|
> | B1 / D1 | `README.md:50` quoted `prospective_v1` | **fixed** — row now `0.7346 / 0.0128 / 0.6089`, with the three observed value-sets recorded |
> | B2 / D2, D3 | `comparability_audit.md` stale row + retracted `+0.0000` | **fixed** — row corrected, contrast `UNAVAILABLE`, dated correction notes, header labelled LIVE-with-corrections |
> | B3 / D7 | Session-9 layer untracked | **fixed** — six files staged |
> | B4 / D16 | `make_dataset_audit.py` reverted a correction | **fixed in the generator** — verified idempotent over three regenerations |
> | D4 | ten dead anchors behind "all resolving" | **fixed by making them resolve** (ten explicit anchors), not by deleting the fragments — see the note below |
> | D5 | five stale bundle references | **fixed** — all repointed to `adjudication_v2` |
> | D6 | builder defaults pointed at the broken bundle | **fixed** — now `adjudication_v2` |
> | D8 | register bound stale | **fixed** — now PD-01 – PD-56 |
> | D14 | doc guard's two blind spots | **fixed** — guard widened; both new tests mutation-tested |
> | D9 | `p_value: 0.0` in the bundle | **fixed** — see the root cause below |
> | D12 | ledger `dirty_paths[0]` truncated | **fixed — and the root cause was worse than recorded** |
> | D10, D11, D13, D15, D17, D18, D19 | minors | **fixed** |
> | PD-37, PD-38, PD-42, PD-43, PD-48 | pre-existing open items | **still open** — carried forward, not closed by this audit |
>
> **Three findings worth stating plainly, because they were not what D12/D4/D9 appeared to be:**
>
> - **D12 was structural, not a typo.** The recorded `"xperiments/..."` came from `.strip()` on
>   git's whole porcelain output, which ate the status prefix of the *first* line only, and the
>   path was then sliced at index 3. It also risked flipping `source_dirty` to `False` — the field
>   that distinguishes "outputs uncommitted" from "**source** uncommitted". Registered as PD-56.
> - **D9 was a second, unguarded serialisation path.** `PairedDifference.as_dict` skipped rounding
>   at the p-value floor; `Verdict.as_dict` did not, so `verdicts.csv` carried `1e-12` while the
>   JSON carried `0.0` for the same quantity. `validate_verdicts` could not catch it — it checks
>   the in-memory value, and the rounding happened later, in the serialiser.
> - **D4 was fixed by making the pointers resolve, not by deleting them.** The approved plan was
>   Option A (drop the `#fragment`). That was **deviated from**: dropping them would have forced
>   a bundle regeneration to stay consistent with the generator, which re-randomises `C1_nn`.
>   Adding ten `<a id="…">` anchors fixes all twenty pointer occurrences with **zero** artifact
>   churn, and `reports/adjudication_v2/` remains byte-identical to its pre-remediation digests.
>
> **Tests: 568 → 574.** Six added, each mutation-tested by reintroducing its defect and confirming
> the guard fails. **No measurement changed**; the two regenerated values are the two `p_value`
> lines only.
>
> The release recommendation in §1 is superseded by
> `reports/release_checklist.md`, which carries the post-remediation sign-off table.

**Auditor role:** independent reviewer. Not the engineer who built the pipeline.
**Date:** 2026-10-13
**Subject commit:** `21d444e53e61efef712be9ecb38cc0cb3335c008` (`main`, 13 commits ahead of `origin/main`)
**Reproduction environment:** `/tmp/opencode/audit/cbm-repro`, an isolated copy of the working tree
with the venv, `data/Derm7pt` and `data/features` reused read-only and `data/features` copied so all
writes were contained.
**Evidence base:** direct measurement. Every number below was produced by a command recorded in
§2. Nothing is quoted from the project's own reports without re-derivation.

---

## 1. Verdict

> ## PARTIAL
>
> The evidence trail is **followable and verified** from proposal requirement, to code, to
> experiment, to metric, to final claim — for every primary result. Nothing found touches the
> measurement. The splits are frozen and digest-pinned, the pruning rules read train/valid only,
> the representative neural seed is nominated on validation, no preregistration or result artifact
> has been rewritten, and the entire 15-stage pipeline reproduced end to end from an isolated tree.
>
> It is **not PASS**, on three grounds an independent reviewer hits before reaching the science:
>
> 1. **The headline corrected-result table in `README.md` carries one row of superseded numbers**
>    (D1), and a second live document carries the same row *and* a reading the project itself
>    retracted (D2, D3). Neither file is labelled superseded.
> 2. **The entire Session-9 layer is untracked** (D7). README's "Start here for the result" points
>    at four files that no clone, tag, or `git archive` export will contain.
> 3. **One Session-9 correction cannot survive regeneration** (D16). `reports/dataset_audit.md`
>    was hand-corrected in the working tree; the generator that overwrites it still emits the broken
>    text. Running the pipeline — the documented single command — silently reverts the fix.
>
> It is **not BLOCKED**, because the defects are in reporting surface, packaging and generator
> robustness. Every primary number reproduced, and the one number that moved moved in a way the
> project had already disclosed and correctly attributed.

**Release recommendation: do not release.** Three blockers are individually sufficient
(B1–B3 in `reports/release_checklist.md`). None requires re-running an experiment.

---

## 2. Commands executed

Every verification below is one of these. Nothing else was trusted.

```bash
# baseline
git rev-parse HEAD
git ls-files -z | xargs -0 sha256sum > /tmp/opencode/audit/baseline_tracked.sha256

# full test suite, in place
.venv/bin/python -m pytest tests/ -q

# isolated reproduction
tar --exclude='./.git' --exclude='./.venv' --exclude='__pycache__' \
    --exclude='./data/Derm7pt' --exclude='./data/features' -cf - . \
  | (cd /tmp/opencode/audit/cbm-repro && tar -xf -)
ln -s <repo>/.venv           /tmp/opencode/audit/cbm-repro/.venv
ln -s <repo>/data/Derm7pt    /tmp/opencode/audit/cbm-repro/data/Derm7pt
cp -a <repo>/data/features   /tmp/opencode/audit/cbm-repro/data/features   # copy, not link: contains writes
cd /tmp/opencode/audit/cbm-repro && .venv/bin/python scripts/run_evidence_package.py

# differential comparison
sha256sum -c /tmp/opencode/audit/baseline_tracked.sha256          # original tree: unchanged
cmp -s <committed> <regenerated>                                   # per artifact
diff  <committed> <regenerated>
```

The original repository was **not modified** by the reproduction. Post-run `git status` and a full
`sha256sum -c` of the 232-file baseline were byte-identical to the pre-run state.

---

## 3. What reproduced

### 3.1 Primary table — `reports/prospective_v2/results_test.csv`

**14 of 15 condition rows byte-identical.** The single exception is `C1_nn`.

| | committed | regenerated | verdict |
|---|---|---|---|
| `C-Rule` 0.9443 · `oracle` 0.9416 · `C0` 0.7452 | ✓ | ✓ | identical |
| `C1` 0.7002 · `C3` 0.6972 · `C4` 0.7002 · `X1` 0.6972 · `X2` 0.6972 | ✓ | ✓ | identical (8/8 linear) |
| `C2` `unevaluable` (empty bank, no substitute) | ✓ | ✓ | identical |
| `C3_nn` 0.7231 (SD 0.0297) · `C4_nn` 0.7391 (SD 0.0123) · `X1_nn` 0.7231 · `X2_nn` 0.7292 | ✓ | ✓ | **identical** |
| **`C1_nn`** | 0.7346, SD 0.0128, concept acc 0.6089, seed 8 | **0.7368, SD 0.0101, concept acc 0.6214, seed 5** | **moved on 9 fields** |

`C1_nn` differs on `auroc`, `seed_sd`, `note`, `concept_accuracy`, `mask_drop_loss`,
`faithfulness_paired`, `faithfulness_ci`, `faithfulness_exch_secondary`,
`faithfulness_exch_eligibility`.

Three value-sets now exist for one condition across three runs:

| run | AUROC | seed SD | concept acc | representative seed |
|---|---|---|---|---|
| `prospective_v1` (2026-10-11) | 0.7391 | 0.0136 | 0.6214 | 5 |
| `prospective_v2` committed (2026-10-12) | 0.7346 | 0.0128 | 0.6089 | 8 |
| independent rerun (2026-10-13) | 0.7368 | 0.0101 | 0.6214 | 5 |

This **confirms** the claim in `README.md:58-63` that `C1_nn` and `C4_nn` — trained on the same
seven-concept bank — do not agree run to run, and that neural AUROC is not a measurement to four
decimals. The instability is real, correctly attributed to `models.train_bottleneck`, and correctly
excluded from every linear claim. **The finding is sound; only the traceability of the quoted row
is broken (D1).**

### 3.2 Fitted checkpoints — 7/7 byte-identical

Verified against `experiments/prospective_v2/checkpoints/index.json`, which marks exactly seven
conditions `exported: true` with fitted parameters: `C0`, `C1`, `C3`, `C4`, `X1`, `X2`, `oracle`.
All seven are byte-identical between the committed tree and the rerun. **README's "7 / 7 fitted
model checkpoints byte-identical" is verified as written.**

Note that the *other* five `.npz` files in that directory are not checkpoints — see **D15**.

### 3.3 Everything else

| Artifact | Result |
|---|---|
| 15/15 pipeline stages | `success`, 207.9 s vs 204 s recorded |
| Test suite | **568 passed**, 0 failed, 23.00 s — matches every live claim |
| 23 frozen protocol inputs | digest-pinned and verified byte-identical |
| `comparisons.json` — 5 classification contrasts | 5/5 identical |
| `comparisons.json` — seed-level Wilcoxon | differs (§4, D18) |
| `sensitivity_grouped.json` (S-f) | differs by **2 wall-clock fields only** |
| `unfiltered.json` (S-g) | differs by 2 wall-clock fields + `C1_nn` concept accuracy |
| `explanation_traces.jsonl` | **80/80 traces identical except `generated_at`** |
| `faithfulness_v2.json` (2049 leaves) | 132 differ, **117 under `C1_nn`**, 15 Holm entries keyed on `C1_nn`/`X1`/`X2` |
| `faithfulness_v2.csv` | differs on 22 columns, **all in the `C1_nn` row** |
| `concept_quality.csv` | 7 rows differ, all `C1_nn` |
| `concept_effects.csv` | 8 rows differ, all `C1_nn` |
| `seed_level_tests.json` | 5 leaves differ, all in `comparisons[0]` (`C1_nn vs C3_nn`) |
| Figures | 2/5 byte-identical (`grouped_sensitivity`, `unfiltered_concept_accuracy`); 3 differ |
| 13 stage logs | differ by timestamps, absolute paths, and the `C1_nn` row |

**Every substantive difference in the entire reproduction traces to `C1_nn`, or to a test that
depends on `C1_nn`.** There is no unexplained divergence.

### 3.4 Protocol integrity — no test-set-driven selection found

| Check | Method | Result |
|---|---|---|
| Splits frozen pre-modelling | `data/manifests/*` are in the 23 frozen inputs; `split_summary.json` records PD-02 index convention and PD-06 exclusion with the 9 excluded `case_id`s | verified |
| Corrected case set | train/valid/test = 374/80/80, melanoma 104/22/23; pool 616 → 609 → 534 | reproduced identically |
| Pruning reads no test split | `scripts/derive_prospective_banks.py:34` prints *"test split will not be read"*; `:39` loads `("train", "valid")` only | verified by inspection |
| Pruning statistic | `src/concept_cbm/conditions.py:349` — *"Train/valid statistics only; never delegated to the model"* | verified |
| Representative seed | `src/concept_cbm/confirmatory.py:277-280` — median **validation** AUROC, ties to lowest seed index | verified; the v1 path's median-**test** rule (`experiments.py:185`) is documented as superseded |
| Empty bank handling | `C2` and `C2_nn` reported `unevaluable`; the v1 `bank or concept_ids` fallback is gone | verified |
| Identity contrasts | `X1 vs C3` recorded `available: false, identical_banks: true` with the shared 3-concept bank named | verified |
| Agent calls | `agent_calls_made: 0` in the rerun ledger | verified |

### 3.5 History integrity — verified, not asserted

`reports/deviation_and_limitation_register.md` §7.1 claims thirteen `git diff --stat` probes are
empty. All thirteen were re-run and all thirteen are empty:

```
EMPTY  configs/                                  EMPTY  reports/prospective_v1/
EMPTY  concepts/                                 EMPTY  reports/prospective_v2/
EMPTY  reports/results_test.csv                  EMPTY  reports/interventions_v2/
EMPTY  reports/primary_comparisons.json          EMPTY  reports/adjudication/
EMPTY  reports/feasibility_gate.json             EMPTY  reports/adjudication_v2/
EMPTY  reports/proposal_compliance_audit.md      EMPTY  reports/research_recovery_baseline.md
EMPTY  reports/experiment_run_manifest.json
```

No preregistration, configuration, concept bank, split manifest, result artifact, or adjudication
bundle was modified. Only prose. **No historical record was rewritten to conceal anything.**

### 3.6 Secret, data-licence and model-weight scan

| Check | Result |
|---|---|
| API keys / tokens / private keys in tracked files | **none.** The only matches are synthetic redaction fixtures in `tests/test_agent_provenance.py:30-34,75` and `tests/test_condition_registry.py:202`, which exist to prove the redactor strips them |
| `.env`, `*.pem`, `id_rsa*`, `*.key`, `credentials*` on disk | **none found** |
| Backend credentials | referenced by *name only* — `GEMINI_API_KEY`, `HF_TOKEN` read from environment at `src/concept_cbm/agent.py:277,345,347`; no value anywhere |
| Raw dataset | `Derm7pt.zip` (152 MB), `data/Derm7pt/` (177 MB) — both `git check-ignore`d, untracked |
| Feature cache | `data/features/` — gitignored, untracked |
| Tracked binaries | 20 `.npz` only: 8 frozen ResNet-50 feature caches, 12 in `checkpoints/` |
| Model weights | **none.** Zero `.pt`, `.pth`, `.ckpt`, `.safetensors`, `.onnx`, `.pkl`, `.joblib`. No pretrained encoder weights are vendored; ResNet-50 is fetched from the public torch hub at first use |
| Restricted datasets | none. Derm7pt is a public release; BUSI / CBIS-DDSM / ISIC were retired and are not present |

**Clean.** Nothing in this tree should be blocked on release-handling grounds.

### 3.7 Registry integrity checks

| Check | Result |
|---|---|
| 23 frozen inputs vs ledger digests | 23/23 byte-identical, 0 missing |
| Ledger final snapshot vs disk | 118 paths; 108 identical; the 10 that differ are exactly the Session-9 prose edits plus the self-referential ledger |
| Key result artifacts vs ledger | `results_test.csv`, `comparisons.json`, `concept_effects.csv`, `concept_quality.csv`, `sensitivity_grouped.json`, `unfiltered.json`, `explanation_traces.jsonl`, `faithfulness_v2.json`, `figures/index.json`, `adjudication_v2/*`, `bank_v3_prospective.json`, `pruning_audit.json`, `feasibility_gate.json`, `primary_comparisons.json` — **all byte-identical** |
| `reports/session8/baseline_artifact_hashes.txt` | 22/22 identical, **zero drift** |
| Test inventory | `pytest --collect-only` = 568 |

### 3.8 C1–C4 against their documented generation procedures

`configs/conditions/*.json` version `2.0.0`, registry `index.json`, matched against the code:

| Condition | `generation_mode` | `guideline_supplied` | `seed_bank` | `prune` | `arm_group` | Verdict |
|---|---|---|---|---|---|---|
| `C1` | `fixed` | false | none | false | FIXED | matches — bank **is** the schema, no LLM |
| `C2` | `author` | false | none | true | AUTHOR_NO_GUIDELINE | matches — free-form, no criterion names supplied |
| `C3` | `edit` | true | all_annotated | true | EDIT_GUIDELINE | matches |
| `C4` | `edit` | true | all_annotated | **false** | EDIT_GUIDELINE | matches — **same draws as `C3`**, so `C3`/`C4` differ by pruning alone |
| `X1` | `edit` | false | all_annotated | true | EDIT_NO_GUIDELINE | matches — single-factor guideline contrast on the editing side |
| `X2` | `author` | true | none | true | AUTHOR_GUIDELINE | matches — single-factor guideline contrast on the authoring side |

All six specs declare `backend: ollama`, `model_id: local/qwen2.5:3b`, `temperature: 0.0`,
`draws: 10`, `attempts: 3`, `target_range: [3, 9]`. The declared factor contrasts are computed by
`conditions.contrast` from the specs before any result is read. **The generation procedures match
their documentation.**

---

## 4. Defect register

Severity: **BLOCKER** = must be fixed before release · **MAJOR** = misleading as written ·
**MINOR** = should be fixed · **INFO** = observation, no action required.

Fifteen defects are new — none appears in `reports/deviation_and_limitation_register.md` (which
runs PD-01…PD-48).

---

### D1 — BLOCKER — `README.md:50` quotes `prospective_v1` inside the corrected-result table

`README.md:37-43` introduces the table as *"**The tables below are the corrected, prospective
result**"* and states that *"**every number in the v1 tables further down is superseded**"*.

| | README:50 | `prospective_v2/results_test.csv` | `prospective_v1/results_test.csv` |
|---|---|---|---|
| AUROC | `0.7391` | **0.7346** | 0.7391 |
| Seed SD | `0.0136` | **0.0128** | 0.0136 |
| Concept acc. | `0.6214` | **0.6089** | 0.6214 |

Every other row of that table matches `prospective_v2` exactly. One row does not, and the three
values it carries are `prospective_v1`'s. The footnote immediately below (`README.md:58-63`) is
about the run-to-run instability of *exactly this condition*, so a reader has no signal that the
row is traceable to the wrong run.

**Effect:** the project's single most-read document reports a superseded number as current. The
row is also wrong twice over against a fresh run (§3.1).
**Fix:** replace the three cells with `0.7346`, `0.0128`, `0.6089`.

---

### D2 — BLOCKER — `reports/comparability_audit.md:58,66` repeats D1 and asserts the artifact is correct

```
| `C1_nn` | 7 | 1.000 | 0.7391 | 0.0136 |
```
```
> 0.7391, SD 0.0136). The artifact value is correct.
```

The note names `reports/prospective_v1/results_test.csv` as its source. Against the operative
`prospective_v2` bundle the artifact value is **not** correct.

`comparability_audit.md` is **not declared superseded anywhere in the tree** — a search for
`supersed|histor|frozen|operative` against that filename returns nothing. It presents itself with
a live `**Verdict: PASS**` on the corrected case set, so a reviewer will read it as current.

Its note also asserts that `C1_nn` and `C4_nn` *"are not expected to differ"* — a Session-6
premise that the v2 run contradicts (0.7346 vs 0.7391) and that the non-determinism caveat
supersedes.

**Effect:** the comparability audit, which is the document a reviewer consults to decide whether
the conditions are comparable at all, carries a stale row and an explicit false assurance.
**Fix:** re-point to `prospective_v2/results_test.csv`, correct the row, drop the
"not expected to differ" clause, and add a supersession label.

---

### D3 — BLOCKER — `reports/comparability_audit.md:77` still reports the retracted `+0.0000`

```
| **RQ2′** `X1` vs `C3` | `guideline_supplied` only | **+0.0000** | the effect of the guideline, editing arm |
```

PD-39 retracted exactly this reading. `README.md:68-76` now reports it `UNAVAILABLE` and calls it
*"an identity, not a result"*. `reports/prospective_v2/comparisons.json` records
`"available": false, "identical_banks": true` with the shared bank named. This table carries no
correction note.

**Effect:** the retracted claim is still live in a document that is not marked superseded — a
second, independent instance of the PD-39 defect class, and the one that survived the correction.
**Fix:** replace with `UNAVAILABLE` and add the dated correction note.

---

### D4 — MAJOR — "10 pointers, all resolving" is false; every anchor fragment is dead

Asserted twice: `README.md:376` and `reports/final_research_verdict.md:321`.

The ten `analysis` values in `reports/adjudication_v2/*` are
`reports/hypothesis_adjudication.md#h1`…`#h5` and `reports/rq_adjudication.md#rq1`…`#rq5`.
The **files** resolve. The **anchors do not exist**. The actual headings are:

```
## H1 — `not_testable_under_the_original_protocol`
## RQ1 — `inconclusive_due_to_insufficient_precision`
```

GitHub slugifies those to `h1--not_testable_under_the_original_protocol` and
`rq1--inconclusive_due_to_insufficient_precision`. `#h1` and `#rq1` match nothing.

PD-41 repointed the *directory*; the anchors were never validated and the resolution claim was
written as if they had been. The wrong values are hard-coded at
`scripts/build_adjudication.py:610, 640, 673, 698, 721, 764, 790, 816, 840, 861`.

**Effect:** a reader following any verdict to its stated analysis lands on the top of the file.
The claim "all resolving" is the sort of assurance an auditor is entitled to rely on.
**Fix:** either emit real anchors, or drop the `#fragment` and correct the two claims to
"all ten files resolve".

---

### D5 — MAJOR — four live documents still cite the superseded, broken bundle

| File:line | Declares as its machine-readable source |
|---|---|
| `reports/statistical_analysis_report.md:4` | `` `reports/adjudication/` `` · `experiments/adjudication/manifest.json` |
| `reports/hypothesis_adjudication.md:4` | `reports/adjudication/hypothesis_verdicts.json`, `hypothesis_detail.json` |
| `reports/hypothesis_adjudication.md:71` | `reports/adjudication/hypothesis_detail.json` → `H1` |
| `reports/rq_adjudication.md:4` | `reports/adjudication/rq_verdicts.json` |
| `reports/original_results_reproduction.md:4` | `reports/adjudication/reproduction.csv` |
| `scripts/build_adjudication.py:15` | docstring: *"writes into `reports/adjudication/`"* |

Session 9 corrected `README.md` and `final_research_verdict.md` and left these five prose
documents pointing at the bundle whose ten pointers are the very defect PD-41 documents.
`README.md:112` directs readers to `adjudication_v2/` while the per-element reasoning documents
direct them to `adjudication/`.

**Effect:** a reviewer following `rq_verdication.md` for the reasoning behind RQ3 lands in a
bundle whose pointers dangle.
**Fix:** repoint all five to `adjudication_v2/`; correct the `build_adjudication.py` docstring.

---

### D6 — MAJOR — bare invocation of the adjudication builder regenerates the broken bundle

```python
# scripts/build_adjudication.py:51-52
REPORT_DIR     = cfgmod.REPORTS / "adjudication"
EXPERIMENT_DIR = cfgmod.EXPERIMENTS / "adjudication"
```

The package runner overrides both (`run_evidence_package.py:150-151` →
`--out reports/adjudication_v2 --experiment-out experiments/adjudication_v2`), but the
**defaults point at the broken bundle**, and the command advertised in the script's own docstring
at line 6 is the bare form:

```bash
.venv/bin/python scripts/build_adjudication.py
```

**Effect:** the documented single-script invocation silently regenerates the superseded bundle and
leaves the operative one stale. Any reviewer who re-derives the verdicts this way will conclude
the operative bundle is out of date.
**Fix:** flip the defaults to `adjudication_v2`.

---

### D7 — BLOCKER — the entire Session-9 layer is untracked

```
?? reports/deviation_and_limitation_register.md
?? reports/final_proposal_compliance_matrix.md
?? reports/final_research_report.md
?? reports/final_research_verdict.md
```

Tracked files reference them: `README.md` ×3 (its "Start here for the result" block),
`reports/protocol_deviation_register.md` ×5. `git ls-files reports/ | grep -E 'final_|deviation_and'`
returns nothing.

**Effect:** `git clone`, `git archive`, or any tag yields a tree in which README's opening
instruction points at four missing files, and the deviation register that documents PD-01…PD-48
is absent. Seventeen compliance verdicts, the verdict document and the manuscript draft are all
invisible. This is the single largest gap between what the project *is* and what the repository
*contains*.
**Fix:** `git add` the four files. Nothing else is required.

---

### D8 — MAJOR — `README.md:519` gives the register's bound as PD-46; it is PD-48

```
**Complete register: `reports/deviation_and_limitation_register.md`** (PD-01 – PD-46, including
```

The register contains twelve Session-9 entries, **PD-37 through PD-48**. README's summary table
(lines 522-533) lists PD-37…PD-46 and **omits PD-47 and PD-48 entirely**, so PD-47's status
("RESOLVED") and PD-48's (`OPEN — cosmetic`) are invisible from the README.
**Effect:** an OPEN deviation is invisible from the document a reader is told is complete. Same
pattern as D5: fix the README, not the register.
**Fix:** update the bound to PD-48 and add rows for PD-47 and PD-48.

---

### D9 — MINOR — the operative bundle reports `p = 0.0` for H3/RQ3

| File | Value |
|---|---|
| `reports/adjudication_v2/verdicts.csv` (H3, RQ3) | `1e-12` |
| `reports/adjudication_v2/hypothesis_detail.json` (10×) | `"v2_p_value": 1e-12` |
| `reports/adjudication_v2/hypothesis_verdicts.json:192` | `"p_value": 0.0` |
| `reports/adjudication_v2/rq_verdicts.json` (RQ3) | `"p_value": 0.0` |

`reports/statistical_analysis_report.md` §2 is emphatic that a p-value of exactly `0.0` *"is what
broke the correction in the first place, so it cannot be reintroduced by rounding"*, and that
`validate_verdicts` rejects any emitted `p_value ≤ 0`. The top-level field of the operative
verdict bundle nevertheless carries `0.0`.
**Effect:** a JSON consumer reads a physically impossible exact-zero p-value. `verdicts.csv` and
the JSON disagree about the same quantity in the same directory.
**Fix:** apply `P_VALUE_FLOOR` on this path, as `PairedDifference.as_dict` already does elsewhere.

---

### D10 — MINOR — `final_research_verdict.md` §1.1 is not verbatim from the bundle it cites

The section is headed *"Canonical strings as emitted by `reports/adjudication_v2/verdicts.csv`.
Nothing below is a rephrasing."* For `H1`, `verdicts.csv` has `effect`, `ci_low`, `ci_high`,
`p_value` and `n` **all empty**. The verdict table supplies `−0.0477 [−0.1190, +0.0107] … 80` —
these are **RQ1's** numbers.

The substitution is correctly labelled *"(descriptive; no NI test was run)"* and §6 restates it
properly, so this is not a wrong claim. It is a verbatim claim that is not verbatim.
**Fix:** mark the H1 row as sourced from RQ1, or leave the cells empty and footnote.

---

### D11 — MINOR — compliance-matrix verdict vocabulary diverges from the bundle with no mapping

`reports/final_proposal_compliance_matrix.md` §0.2 declares `inconclusive_precision` and
`not_testable_original_protocol`; the operative bundle uses
`inconclusive_due_to_insufficient_precision` and `not_testable_under_the_original_protocol`.
The local vocabulary is declared, which is good practice, but no table maps it to the canonical
strings, so a reader joining the two by string finds no match.
**Fix:** add the two canonical strings to the §0.2 table.

---

### D12 — MINOR — typo inside the integrity ledger

`reports/experiment_run_manifest.json` → `git.dirty_paths[0]` is
`"xperiments/adjudication_v2/manifest.json"` — leading `e` dropped. The ledger that exists to
record tree state mis-records one path in it.

---

### D13 — MINOR — two unreconciled counts of the same thing

`reports/statistical_analysis_report.md:254` — *"Two hypotheses were confirmed, three were not."*
`reports/final_research_verdict.md:51` and the compliance matrix §0.4 — *"Four of ten hypotheses
and research questions are confirmed."*

Both are correct on their own denominators (hypotheses only vs. hypotheses + questions; 2 + 3 = 5
and 4 + 3 + 2 + 1 = 10). Nothing tells the reader they are different denominators.
**Fix:** state the denominator in the statistical report.

---

### D14 — MAJOR — the documentation guard has exactly the two blind spots where D3–D5 live

`tests/test_doc_references.py::test_report_references_resolve` scans `.md`, `.py`, `.lock`,
`.txt`, `.ipynb` for `reports/(?:[a-z]+/)*[name].md` and asserts the path exists. Two limits:

1. it matches **only `.md` targets**, so the five live bundle pointers in D5 (all `.json`/`.csv`)
   are invisible to it;
2. it tests only the **path portion**, never the `#fragment`, so no anchor — D4's dead `#h1`…`#rq5`
   — can ever be caught.

The module's own comment at lines 65-68 shows it was *widened once* for exactly this reason (to
handle `reports/adjudication/<name>.md`) and stops there.
**Effect:** 568 green tests certify documentation integrity while three live documentation defects
sit in the two gaps. This is why the defects survived.
**Fix:** extend `REPORT_REF` to `.json`/`.csv` and add an anchor-existence assertion.

---

### D15 — MINOR — five orphaned `.npz` files sit in the checkpoints directory

`experiments/prospective_v2/checkpoints/` holds twelve `.npz` files. `index.json` marks exactly
seven `exported: true`. The other five — `C1_nn`, `C3_nn`, `C4_nn`, `X1_nn`, `X2_nn` — are marked
`exported: false` with the reason *"a neural condition averages ten seeded models, so there is no
single parameter set to check."*

They contain only `label_c` and `concept_c`, both shape `(1,)` — the tuned regularisation
constants. **Nothing in the tree writes them.** `export_checkpoints` returns early for `*_nn`
(`confirmatory.py:541-549`), and the only two `np.savez` calls in the codebase are
`features.py:145` and `confirmatory.py:577`. No `.py`, `.md` or `.json` references them.

Proof from the rerun: the seven real checkpoints carry mtime `2026-10-13T10:32`; the five orphans
retain `2026-10-12T22:05`, copied and never rewritten. They were added in `174e0b0` and are stale
byproducts of a superseded code version.

**Effect:** a reviewer auditing *"which models were shipped?"* counts twelve files and reasonably
reads all twelve as checkpoints; the index says seven. They also give a false reproducibility
signal — they are byte-identical across runs only because nothing regenerates them.
**Fix:** remove them, or move them to a directory whose name does not claim they are checkpoints.

---

### D16 — BLOCKER — a Session-9 correction cannot survive regeneration

`reports/dataset_audit.md:162` is currently, in the **working tree**:

```
`tests/test_splits_and_encoding.py::TestEncoding::test_encoded_levels_reconstruct_the_published_seven_point_score`;
```

The actual pytest node id is class-qualified (`tests/test_splits_and_encoding.py:80`, inside
`class TestEncoding`) — verified with `pytest --collect-only`.

The **generator** emits the unqualified form:

```python
# scripts/make_dataset_audit.py:362
add("`tests/test_splits_and_encoding.py::test_encoded_levels_reconstruct_the_published_"
    "seven_point_score`;")
```

`scripts/make_dataset_audit.py` is **unmodified since HEAD**, and `git show HEAD:reports/dataset_audit.md`
contains the *broken* form. The working tree was hand-corrected after the Session-8 run.

**Effect:** stage 11 of the documented single command overwrites this file and **silently reverts
the fix**. The correction exists only as an uncommitted hand-edit to an output, with the defect
still live in the source that generates it. This is the identical pattern the register itself
flags for PD-47 (*"table corrected; generator needs the same fix"*).
**Fix:** correct `make_dataset_audit.py:362`, not the output.

---

### D17 — MAJOR — "resolved in only 1 of 10 conditions" is run-dependent

`reports/final_research_verdict.md:127` and §4:

> *The pre-registered minimum important effect (0.05 target-class log-loss per eligible case) is
> resolved in only **1 of 10** conditions.*

The `v2_resolves_delta_min` flag in `reports/prospective_v2/interventions/faithfulness_v2.csv`:

| | conditions resolving `delta_min` |
|---|---|
| committed | 1 — `C4_nn` |
| rerun | **2 — `C1_nn`, `C4_nn`** |

A qualitative boolean flips on rerun, changing a stated count in the verdict document. This is a
consequence of `C1_nn`'s non-determinism, so it is disclosed in kind — but the specific number is
quoted as if stable, and unlike D1 it carries **no** footnote warning the reader.
**Fix:** restate as a range, or restrict the count to the eight deterministic linear conditions.

---

### D18 — MINOR — the seed-level p-value quoted in two places is run-dependent

`README.md:486-487` and `reports/final_research_verdict.md:264`:

> *Wilcoxon **p = 0.0371** against a sign test of **p = 0.109***

| | `p_signed_rank` | statistic |
|---|---|---|
| committed | 0.037109375 | 7.0 |
| rerun | **0.01953125** | 5.0 |

The surrounding finding survives — both runs are below α = 0.05 for Wilcoxon while the sign test
stays above, so *"the two tests disagree"* still holds. The quoted number does not.
**Fix:** quote both observed values, or report the test as unstable.

---

### D19 — MINOR — dead default in the report generator

`scripts/render_experiment_report.py:578`:

```python
f"`git archive {ledger.get('git', {}).get('describe', 'the tagged tree')}`, so no "
```

The default `'the tagged tree'` never fires when `describe` is **present with value `null`** —
`.get(key, default)` returns `None`, not the default. The rerun rendered
`` `git archive None` ``. (This particular trigger is an artifact of my reproduction tree having
no `.git`; the defect is that the fallback is unreachable, not that the field can be null.)
**Fix:** `... .get('describe') or 'the tagged tree'`.

---

### D20 — INFO — no defect: the `379 passed` in `reproducibility_prospective.md`

`reports/reproducibility_prospective.md:29` records `379 passed`. This is **not** a stale counter.
That file is the Session-4 run record for `prospective_v1`, is explicitly marked *"Superseded in
part (Session 8) … Nothing below was rewritten: a run record is history"*, and 379 was the true
suite size on 2026-10-11. The current size is 568, as PD-46 records for `README.md`.

Recorded here because a naive consistency sweep flags it. **Do not "fix" it.**

---

## 5. Judgements confirmed by the reproduction

These are the project's own substantive claims. Each was checked rather than accepted.

| Claim | Where | Audit result |
|---|---|---|
| "**7 / 7 fitted model checkpoints byte-identical**" | `README.md:276` | **verified** — all 7 `exported: true` checkpoints byte-identical |
| "**8 / 8 linear conditions byte-identical**" | `README.md:276` | **verified** — all 8 linear rows byte-identical |
| "**5 / 5 classification contrasts identical**" | `README.md:276` | **verified** |
| "**all 23 frozen protocol inputs identical**" | `README.md:275` | **verified** |
| "**All 15 stages succeeded**" | `README.md:275` | **verified** — 15/15, 207.9 s |
| "568 tests pass" | `README.md:256,413` | **verified** — 568 passed, 0 failed |
| Neural AUROC not reproducible run-to-run | `README.md:58-63` | **confirmed and extended** — a third value-set observed |
| No v1 number deleted, suppressed or relabelled | `README.md:447` | **verified** — `prospective_v1/` intact and byte-identical to its recorded digests |
| `C2` reported unevaluable, no substitute bank | `README.md:556` | **verified** |
| `X1 vs C3` is an identity, not a result | `README.md:68-76` | **verified in the bundle**; **still violated in `comparability_audit.md`** (D3) |
| Pruning reads no test split | — | **verified by inspection** |
| Guideline effect on what the agent authors: +6.0 concepts/draw, 10/10 draws, p = 0.00195 | `README.md:103` | not re-derived (requires the agent backend); consistent across every artifact read |

---

## 6. Residual risks

Carried forward regardless of the defect register.

1. **n = 80, 23 melanoma.** The precision limits on RQ1, RQ4 and H1 follow from this and no
   analysis closes them. The smallest attainable H1 margin at n = 80 is 0.10.
2. **Patient independence unestablished.** `case_id` is populated for 27 of 1011 rows and parses as
   image numbers. 79 of 79 primary test cases share a directory prefix with train (PD-08). No split
   respects the grouping variable.
3. **The §5.4 filter induces a selection effect** by making the retained set consistent by
   construction, raising measured concept quality partly by selection.
4. **The pinned LLM backend is non-deterministic at temperature 0** — 8 identical prompts, 5
   outcomes. `concepts/agent_cache.json` is the sole anchor for the committed banks. Contribution 2
   is therefore not independently regenerable.
5. **Seed-level inference is not generalisation inference.** Seeds resample the training procedure.
6. **No verifiable clinical guideline behind the conditioning variable** (PD-03). The agent reads
   criterion *names* only, from a code literal, omitting the atypical-vascular rule. Every
   guideline-conditioning claim must be scoped accordingly — which `final_research_report.md` §4.6
   does, correctly.
7. **`models.train_bottleneck` is not thread-deterministic on CPU.** This is the direct cause of
   D1, D17 and D18. It is disclosed; its blast radius into prose was not fully assessed.
8. **One dataset.** Nothing generalises beyond Derm7pt. BUSI, CBIS-DDSM and ISIC were retired.

---

## 7. Acceptance gate

> **PASS only if an independent reviewer can follow the evidence trail from proposal requirement to
> code, to experiment, to metric, to final claim.**

| Link in the trail | Followable? |
|---|---|
| Proposal requirement → pre-registered decision | **yes** — `configs/preregistration*.md`, unamended, amendments A1–A16 recorded prospectively |
| Requirement → condition definition | **yes** — `configs/conditions/*.json`, factor contrasts computed from specs |
| Condition → code | **yes** — `src/concept_cbm/{conditions,confirmatory,experiments}.py` |
| Code → experiment | **yes** — 15-stage ledger, every stage recorded with command, rc, duration, digests |
| Experiment → metric | **yes, with one exception** — every primary metric byte-reproduced except `C1_nn` (D1) |
| Metric → verdict | **yes** — `reports/adjudication_v2/`, 10/10 verdicts, 6 categories, validated |
| Verdict → final claim | **partially** — D1, D2, D3 put a superseded number and a retracted reading on the live claim surface; D4–D6 break the verdict→analysis trail |

> ## PARTIAL
>
> Seven of eight links hold. The two that fail are the last one — verdict to final claim — and the
> packaging of the record, not the science. Every primary number was reproduced from an isolated
> tree; the one that moved is the one the project had already documented as unstable and had
> already excluded from its linear claims.
>
> **Exact unresolved issues:** D1, D2, D3, D7, D16 are release blockers.
> D4, D5, D6, D8, D14, D17 are majors. D9–D13, D15, D18, D19 are minors.
> Fix queue and per-item remediation: `reports/release_checklist.md`.
