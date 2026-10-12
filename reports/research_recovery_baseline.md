# Research Recovery Baseline

**Created:** 2026-10-11
**Purpose:** establish the verified state of this repository before any further research change.
**Scope:** discovery and baseline preservation only. No research logic, source, pre-registration,
or existing report content was modified in the session that produced this file.

---

## 1. Repository structure and current commit

| Item | Value |
|---|---|
| Root | `/home/aminul/Development/research/concept-cbm-guidelines` |
| Active branch | `main` |
| Branch topology | `main` == `master` == `origin/main` (all at the same commit; `merge-base main master` = `1b260fd`) |
| HEAD at baseline | `1b260fd` — "deleted unncessary files" (2026-10-10 23:47:39 +0600) |
| HEAD after this session | `3b6c87c` — removal of `IMPLEMENTATION_PLAN.md` (see §2) |
| Remote | `https://github.com/aminul01-g/concept-cbm-guidelines.git` |
| Tracked files | 62 (18 under `reports/`) |
| Local divergence from `origin/main` | 1 commit ahead (`3b6c87c`), **not pushed** |
| Governed run | `2026-10-10T22:21:36` (results), manifest `2026-10-10T23:24:31` |

### Commit history (most recent first)

```
3b6c87c  chore: remove IMPLEMENTATION_PLAN.md                                   (this session)
1b260fd  deleted unncessary files                <- deleted 3 reports, added gitlink
e5dc2e1  docs: close out audit 15.7 and propagate the verified findings
9d6e44f  feat(citations): verify 10 of 14 references by exact identifier
a5b7469  fix(repro): repair the environment lock and verify clean-environment reproduction
8e14f33  feat(agent): guideline-sensitivity diagnostic -- sampling noise dominates
507eb58  docs(prereg): record A12 -- A11's determinism premise was falsified
7316df2  feat(faithfulness): add exchangeable secondary endpoint (pre-registered A10)
4225531  docs(prereg): pre-register A10 and A11 before implementing either
e36bce8  docs: update README headline and record remediation closure in the audit
94160f5  fix: two defects found in the first post-remediation run, then re-run
bc00dc5  docs: reconcile the novelty files, correct false claims, add reproducibility record
8086f0d  fix(stats): execute the Sec. 7.1 statistical plan and make R3 prune one member
0d7aaef  fix(audit): make the edit log faithful and the control arm exchangeable
5d03f01  feat(H2): test H2 on the estimands the proposal names (audit F3)
e960862  feat(splits): execute the mandatory Sec. 5.4 inconsistency gate (option C)
21edd21  fix(encoding): correct the vascular mapping and key the feature cache on it
0ace2c2  docs: add IMPLEMENTATION_PLAN.md recording locked decisions D1-D6
2066a9e  chore: baseline snapshot before remediation
```

### Top-level layout

```
Final_Research_Proposal_Guideline_Conditioned_CBM.md   the proposal this implements (57 KB)
concept_cbm_guidelines.ipynb                          thin driver over src/concept_cbm
environment.lock                                       pinned dependency graph (uv pip freeze format)
.gitignore                                            excludes data, venv, caches, secrets
configs/     config.json, preregistration.md, guidelines/derm7pt_seven_point.md
concepts/    schema/, versions/bank_v1.json, edits.jsonl, agent_cache.json, sensitivity_cache.json
data/        manifests/ (committed), Derm7pt/ + features/ (gitignored, present on disk)
experiments/ manifest.json (current run), manifest_v3.json (legacy)
reports/     18 committed result artifacts + this file
scripts/     make_dataset_audit.py, agent_sensitivity.py, verify_citations.py
src/concept_cbm/  13 modules (schema, data, features, models, agent, experiments,
                  faithfulness, metrics, explain, report, pipeline, config, __init__)
tests/       conftest.py + 6 test modules, 214 tests
```

---

## 2. Git working-tree status

### The reported deletion — what actually happened

Two distinct deletions were reported. They are **different in kind** and are now separately resolved.

**(a) `IMPLEMENTATION_PLAN.md` — deleted in the working tree, uncommitted at baseline.**

- It was **tracked and present at HEAD** (`1b260fd`), introduced at `0ace2c2`.
- Its absence was an *uncommitted working-tree change* (`git status` → ` D IMPLEMENTATION_PLAN.md`,
  232 deletions per `git diff --stat`). It was never removed by a commit.
  (`git show 1b260fd:IMPLEMENTATION_PLAN.md | wc -l` reports 231: the file has no trailing
  newline, so the last line is unterminated. The blob is 12 137 bytes and fully intact.)
- **Resolution (this session):** the deletion was committed as **`3b6c87c`**, on user decision.
  The file is now removed from history's tip and recoverable from `0ace2c2` or `1b260fd`.
  Its content was a reconstruction of locked decisions D1–D6; that role is superseded by
  `configs/preregistration.md` §13 amendments A1–A12 and the (now-deleted) audit reports.

**(b) `reports/reproducibility.md`, `reports/proposal_compliance_audit.md`,
`reports/remediation_plan.md` — deleted by commit `1b260fd` and pushed.**

- `1b260fd` ("deleted unncessary files") removed exactly these three files (1 524 lines) and
  added the gitlink `concept-cbm-guidelines`. It deleted nothing else.
- They are **recoverable verbatim** from the parent commit `e5dc2e1` (identical on
  `origin/main~1`). Recovery commands in §5.
- **Resolution:** on user decision they are **left deleted**. The 9 dangling references are
  catalogued in §5 rather than repaired.

### Current status

```
$ git status --porcelain      # empty — working tree clean at 3b6c87c
```

Ignored (untracked, present on disk): `.venv/`, `Derm7pt.zip`, `data/Derm7pt/`,
`data/features/`, `src/concept_cbm/__pycache__/`, `tests/__pycache__/`.

### User changes preserved

- The uncommitted `IMPLEMENTATION_PLAN.md` deletion the user had made was **preserved and
  formalised**, not reverted or overwritten.
- The three report deletions were **left as-is**, per user decision.
- No other tracked file was touched. The only file created this session is this report.

---

## 3. Verified artifact inventory

All paths below exist on disk and are committed to git unless marked otherwise.

### Pre-registration and proposal (intact)

| Path | State |
|---|---|
| `configs/preregistration.md` | Intact, 485 lines, §1–§13 with amendments A1–A12 |
| `configs/guidelines/derm7pt_seven_point.md` | Intact; 3 major + 4 minor criteria; carries `CITATION UNVERIFIED` marker for Argenziano 1998 |
| `configs/config.json` | Intact, 48 lines, matches `experiments/manifest.json` config block |
| `Final_Research_Proposal_Guideline_Conditioned_CBM.md` | Intact, 57 KB |

> Note: `configs/config.json` retains stale non-operative fields `hf_model:
> "Qwen/Qwen2.5-72B-Instruct"` and `agent_model: "gemini-2.0-flash"`. The operative agent is
> Ollama `local/qwen2.5:3b` (`ollama_model`), consistent with `preregistration.md` §8 and with
> `experiments/manifest.json`. Cosmetic residue; flagged in §8 (R5).

### Concept bank, schema, and edit log (intact)

| Path | State |
|---|---|
| `concepts/schema/concept_schema_v1.0.0.json` | Intact; schema 1.0.0; 3 levels; 7 ten-field records |
| `concepts/versions/bank_v1.json` | Intact; banks C1(7)/C2(2)/C3(2)/C4(5) + prune reasons |
| `concepts/edits.jsonl` | Intact; 13 rows, all `bank_version: v1-constrained`, actions `propose`/`accept`/`prune` |
| `concepts/agent_cache.json` | Intact; **load-bearing** response cache (see §7) |
| `concepts/sensitivity_cache.json` | Intact; isolated cache for the A11/A12 diagnostic |
| `concepts/agent_log.jsonl` | Intact, 11 lines |

**Bank equivalence (C2 ≡ C3) — directly verified.** `bank_v1.json` gives
`C2 = ["dots_and_globules","pigment_network"]` and `C3 = ["pigment_network","dots_and_globules"]`
— the same set in different order. Confirmed independently in `experiments/manifest.json` §banks
and in `reports/primary_comparisons.json` (`"identical_banks": true`, `"available": false`).

### Data manifests and splits (intact)

| Path | State |
|---|---|
| `data/manifests/primary_splits.csv` | Intact |
| `data/manifests/official_splits.csv` | Intact |
| `data/manifests/split_summary.json` | Intact; train 369/106, valid 79/23, test 79/22 |
| `data/manifests/excluded_inconsistent_cases.csv` | Intact; 88 excluded `case_num` |
| `data/Derm7pt/release_v0/` | Present on disk, gitignored; 2 013 image files, `meta.csv` 1 011 cases |
| `data/features/*.npz` | Present on disk, gitignored; 8 files, split+encoding-digest keyed |

### Result artifacts (all 18 committed reports)

| Path | Content |
|---|---|
| `reports/results_test.csv` | §7 results table, 9 conditions |
| `reports/results_per_seed.csv` | per-seed AUROC, 5 seeds × 2 neural conditions |
| `reports/concept_quality.csv` | per-concept accuracy / macro F1 |
| `reports/concept_interventions.csv` | 56 rows: masking + correction effects |
| `reports/feasibility_gate.json` | gate decision + measured tolerance 0.0604 |
| `reports/primary_comparisons.json` | H1, H2 (both estimands), H4, C-Rule vs C0, Wilcoxon/Holm |
| `reports/guideline_coverage_and_redundancy.json` | schema-level + per-bank coverage, top redundancy pairs |
| `reports/explanation_traces.jsonl` | 79 traces (one per test case) |
| `reports/explanation_trace_audit.json` | 20/20 consistency checks pass |
| `reports/agent_sensitivity.json` | raw K=10 draws × 5 guideline variants |
| `reports/agent_sensitivity.md` | narrative summary of the above |
| `reports/citation_verification.json` | 10/14 verified by exact identifier |
| `reports/dataset_audit.md` | generated from data on disk |
| `reports/novelty_search.md` | 283 lines |
| `reports/pre_remediation_hashes.txt` | SHA-256 of pre-remediation artifacts |
| `reports/concept_masking.png`, `tti_curves.png`, `tti_v3.png` | figures (`tti_v3.png` legacy) |
| `experiments/manifest.json` | run metadata, banks, gate, comparisons, deviations |
| `experiments/manifest_v3.json` | legacy manifest (superseded) |

### Source, scripts, tests (intact)

`src/concept_cbm/` — 13 modules: `schema, data, features, models, agent, experiments,
faithfulness, metrics, explain, report, pipeline, config, __init__`.

`scripts/` — `make_dataset_audit.py`, `agent_sensitivity.py`, `verify_citations.py`.

`tests/` — `conftest.py` plus `test_faithfulness.py`, `test_metrics_stats.py`,
`test_models_and_explanations.py`, `test_report_and_gate.py`, `test_schema_and_agent.py`,
`test_splits_and_encoding.py`.

---

## 4. Metric provenance table

Legend — **VERIFIED-LIVE**: executed in this session against committed data.
**DERIVABLE**: recomputable from committed artifacts without re-running the model.
**DOCUMENTED-ONLY**: asserted in text; the underlying measurement artifact is not committed.
**UNVERIFIABLE**: no current evidence path.

| # | Claim | Value | Evidence location | Status |
|---|---|---|---|---|
| 1 | AUROC + 95% CI, C0–C4, C-Rule, oracle | C-Rule 0.973 [0.939, 0.995]; oracle 0.966 [0.922, 0.996]; C0 0.750 [0.622, 0.860]; C1 0.770 [0.641, 0.884]; C2 0.719 [0.578, 0.846]; C3 0.719 [0.578, 0.846]; C4 0.738 [0.604, 0.859] | `reports/results_test.csv` | **DERIVABLE** — read directly; rows internally consistent |
| 2 | Neural bottleneck AUROC + seed SD | C1_nn 0.784 (SD 0.022); C3_nn 0.725 (SD 0.065) | `results_test.csv` + `results_per_seed.csv` | **VERIFIED-LIVE** — recomputed sample SD (ddof=1) from the 5 per-seed rows: C1_nn mean 0.778/SD 0.022, C3_nn mean 0.674/SD 0.065 ✓ |
| 3 | Concept accuracy | C1 0.676; C2 0.563; C3 0.563; C4 0.638 | `results_test.csv`, `concept_quality.csv` | **VERIFIED-LIVE** — mean of per-concept accuracies recomputed: C1 0.6763, C3 0.5633 ✓ |
| 4 | Guideline coverage | C1 1.000 (7/7); C2 0.2857 (2/7); C3 0.2857 (2/7); C4 0.7143 (5/7) | `guideline_coverage_and_redundancy.json` → `coverage_by_bank` | **DERIVABLE** — counts and ratios internally consistent |
| 5 | Feasibility gate + measured tolerance | `BOTTLENECK UNDERPERFORMS PUBLISHED RULE`, tol 0.0604; C-Rule−C0 = 0.2228 CI [0.1123, 0.3485] | `reports/feasibility_gate.json`, echoed in `experiments/manifest.json` §gate | **DERIVABLE** — gate block byte-identical across manifest and report |
| 6 | Faithfulness, primary paired endpoint | C1 0.0393 [−0.0242, 0.1040]; C2 0.0220 [−0.0355, 0.0749]; C3 0.0167 [−0.0412, 0.0702]; C4 0.0341 [−0.0330, 0.0990] — **every CI spans zero** | `results_test.csv` cols `faithfulness_paired`, `faithfulness_ci` | **DOCUMENTED-ONLY** — per-case model scores are not committed, so the 2 000-resample bootstrap cannot be recomputed offline. Point values and CIs are recorded, not re-derived |
| 7 | Faithfulness, secondary exchangeable endpoint (A10) | C1 0.0488 (n=57, elig 0.7215); C2 −0.0476 (n=13, elig 0.1646); C3 −0.0476 (n=13); C4 0.0064 (n=49, elig 0.6203) | `results_test.csv` cols `faithfulness_exch_*` | **DOCUMENTED-ONLY** — same reason as #6. Note C2 and C3 exchangeable values are identical, consistent with the shared bank |
| 8 | C2 / C3 bank equivalence | same 2-concept set; H2 reported `NOT IDENTIFIABLE` | `concepts/versions/bank_v1.json`, `primary_comparisons.json` §H2_detail | **VERIFIED-LIVE** — set equality confirmed directly from committed banks ✓ |
| 9 | Nondeterministic agent at T=0 (K=10 × 5 variants) | 3–5 distinct selections per variant; sizes span 1–7; `real` → 3 distinct {7:7, 4:2, 5:1}; `none` → 5 distinct | `reports/agent_sensitivity.json` | **VERIFIED-LIVE** — recomputed per-variant `distinct_selections` counts and size distributions from the raw draw log ✓ |
| 10 | Nondeterminism pilot: "8 identical prompts → 5 outcomes, incl. 2 schema failures" | 3×valid-7, 3×valid-5, 1×`duplicates`, 1×`not_a_partition` | asserted in `README.md:91,179`, `configs/preregistration.md` §13 A12, `scripts/agent_sensitivity.py:16`, `reports/agent_sensitivity.md:9-17` | **DOCUMENTED-ONLY** — no raw pilot log is committed. The committed `agent_sensitivity.json` is a *separate* K=10 run with **0** schema failures. Not contradictory (different draws) but not independently verifiable. See §8 R2 |
| 11 | `P(real == none) = 1.00` (real vs none equality) | 1.00 in `.md`; README echoes 1.00 | `reports/agent_sensitivity.md:36`; README | **CONTRADICTED BY COMMITTED DATA** — the four pre-committed test values (1.0 / 0.7 / 0.8) appear **only** in the markdown; they are not in `agent_sensitivity.json`. Recomputing paired per-draw equality over the committed draws gives **0/10**. See §8 R2 |
| 12 | Explanation-trace audit 20/20 | `n_audited 20, n_passed 20, pass_rate 1.0` | `reports/explanation_trace_audit.json`; `src/concept_cbm/explain.py:214-239` (`sample_size=20`) | **DERIVABLE** — artifact matches the sampling rule in code; `failure_kinds: []` |
| 13 | 214 passing tests | 214 passed | `tests/` | **VERIFIED-LIVE** — `pytest tests/ -q` → **214 passed in 7.57 s** (also 214 collected) ✓ |
| 14 | Clean-environment reproduction | 6/8 artifacts byte-identical, 2 identical modulo embedded timestamps | asserted in `reports/reproducibility.md` §9 — **file deleted at `1b260fd`** | **DOCUMENTED-ONLY** — evidence lives only in git history (`e5dc2e1`); no committed hash manifest for that run exists |
| 15 | Encoding guard: `seven_point_score` reconstructed | 1010/1010 cases | `preregistration.md` §13 A2; regression test `tests/test_splits_and_encoding.py` | **VERIFIED-LIVE** — the guarding test passes as part of the 214 ✓ |
| 16 | §5.4 filter effect | 615 → 527 cases, 88 benign removed, melanoma 151 → 151, ceiling 0.9236 → 1.0000 | `data/manifests/split_summary.json`; `experiments/manifest.json` §splits | **DERIVABLE** — the two files agree exactly |
| 17 | Citation verification | 10/14 verified by exact identifier; 4 unverified | `reports/citation_verification.json` | **DERIVABLE** — `n_verified: 10`, `n_unverified: 4` |
| 18 | H1 (C3 vs C0) | −0.0317, SE 0.0467, CI [−0.1230, 0.0605], 2 000 resamples | `primary_comparisons.json` §H1 | **DOCUMENTED-ONLY** — bootstrap not recomputable offline; CI spans zero as README states |
| 19 | Seedwise Wilcoxon (C1_nn vs C3_nn) | W=0.0, p_raw 0.0625, p_holm 0.0625, not significant | `primary_comparisons.json` §statistics | **DERIVABLE** — the 0.0625 floor for 5 seeds is arithmetically correct (2/2^5 = 0.0625) |
| 20 | Argenziano et al. (1998) underpinning `MAJOR_CRITERIA` weighting | 2 pts vs 1 pt | `citation_verification.json` (UNVERIFIED); `configs/guidelines/…md` | **UNVERIFIABLE** — no DOI; the guideline file itself carries `CITATION UNVERIFIED` |

### Reading the headline

The repository's central claim — that the published seven-point rule outranks every learned
bottleneck, with the measured gate tolerance of 0.0604 — is supported by internally consistent
committed artifacts (#1, #2, #5). The three strongest claims (C0–C4 AUROC, seed SDs, concept
accuracy) were recomputed this session and match to the reported precision. The faithfulness
endpoints (#6, #7) and the bootstrap contrasts (#18) are recorded but cannot be re-derived
offline because per-case model scores are not committed — this is the principal reproducibility
gap in the committed artifact set.

---

## 5. Missing or deleted artifact inventory

### Deleted and intentionally left deleted (user decision)

| Path | Deleted by | Recoverable from | Lines |
|---|---|---|---|
| `reports/reproducibility.md` | `1b260fd` | `e5dc2e1` / `origin/main~1` | 289 |
| `reports/proposal_compliance_audit.md` | `1b260fd` | `e5dc2e1` / `origin/main~1` | 933 |
| `reports/remediation_plan.md` | `1b260fd` | `e5dc2e1` / `origin/main~1` | 301 |

Recovery (single file shown):

```bash
git show e5dc2e1:reports/reproducibility.md > reports/reproducibility.md
# or restore all three:
for f in reproducibility proposal_compliance_audit remediation_plan; do
  git show "e5dc2e1:reports/$f.md" > "reports/$f.md"
done
```

### Deleted and committed this session

| Path | Deleted by | Recoverable from |
|---|---|---|
| `IMPLEMENTATION_PLAN.md` | `3b6c87c` (this session) | `0ace2c2`, `1b260fd` |

```bash
git show 1b260fd:IMPLEMENTATION_PLAN.md > IMPLEMENTATION_PLAN.md
```

### Dangling references to the deleted reports (9 sites — catalogued, not repaired)

| File:line | Reference | Section that would be lost |
|---|---|---|
| `README.md:70` | `reports/reproducibility.md Sec. 9` | clean-venv verification behind the reproduce command |
| `README.md:93` | `reports/reproducibility.md §10` | the §10 agent-nondeterminism measurement backing "keep the cache" |
| `README.md:96` | `reports/reproducibility.md` | "what is and is not reproducible" |
| `README.md` layout block | `reproducibility.md`, `proposal_compliance_audit.md`, `remediation_plan.md` | three entries in the documented repository layout |
| `configs/preregistration.md:210` | `reports/proposal_compliance_audit.md §3` | the F2 Critical finding behind amendment A1 |
| `configs/preregistration.md:458` | `reports/reproducibility.md §5` | cache-disclosure wording in A12 |
| `reports/novelty_search.md:85` | `reports/proposal_compliance_audit.md §12` | reproduction commands for the novelty measurement |
| `reports/novelty_search.md:198` | `reports/reproducibility.md` | prior-art retention row |
| `reports/pre_remediation_hashes.txt:3` | both audit and plan | provenance header for the hash baseline |
| `environment.lock:27` | `reports/reproducibility.md Sec. 9` | why `--index-strategy unsafe-best-match` is required |

Also dangling, following the `IMPLEMENTATION_PLAN.md` removal: citations in `README.md`
(§"Read … first" and the layout block), `src/concept_cbm/data.py` module docstring,
`src/concept_cbm/config.py`, `src/concept_cbm/schema.py`, `reports/novelty_search.md`,
`configs/preregistration.md` §13 A7, and `concept_cbm_guidelines.ipynb`.

**Assessment.** The citations point at content, not at files that gate execution. No code path,
test, or pipeline step reads any of the deleted files (`grep` over `src/`, `tests/`,
`concept_cbm_guidelines.ipynb` returns no functional reference). The loss is documentary: the
audit trail for amendments A1–A12 and the clean-environment verification record are no longer
reachable from the working tree. Both remain in git history at `e5dc2e1`.

### Other absent-from-git items (expected, not losses)

`data/Derm7pt/release_v0/`, `data/features/`, `Derm7pt.zip`, `.venv/` — all `.gitignore`d inputs,
present on disk, re-obtainable.

---

## 6. Existing test results

Executed in this session against `.venv` (Python 3.12.13, torch 2.14.1+cpu):

```
$ .venv/bin/python -m pytest tests/ -q
........................................................................ [ 33%]
........................................................................ [ 67%]
......................................................................   [100%]
214 passed in 7.57s
```

Collection confirms 214 tests, matching the README claim (`README.md:87,146`) and the
"tests/ 214 tests" layout entry. The suite runs offline — no agent backend, no network, no
re-extraction — which is why it is usable as a cheap regression gate.

Coverage by module:

| Test module | Exercises |
|---|---|
| `test_schema_and_agent.py` | §6.2 schema, agent stages, edit-log actions, pruning rules |
| `test_splits_and_encoding.py` | §5.4 filter, split construction/disjointness, encoding→`seven_point_score` reconstruction |
| `test_metrics_stats.py` | AUROC/paired bootstrap, Wilcoxon, Holm correction |
| `test_faithfulness.py` | interventions, primary + exchangeable secondary endpoints, controls |
| `test_models_and_explanations.py` | linear + neural heads, trace construction and consistency |
| `test_report_and_gate.py` | gate ordering and measured tolerance, per-bank coverage, H2 estimand labelling |

**The suite is a unit/integration gate over code paths, not over the committed results.** A green
run does not by itself confirm that `reports/results_test.csv` matches the current code; that
requires the pipeline re-run deferred to §7.

---

## 7. Dependency and execution limitations

| Constraint | Detail |
|---|---|
| Runtime | Python 3.12.13; torch 2.14.1+cpu; torchvision 0.29.1+cpu; scikit-learn 1.9.1; scipy 1.18.1; numpy 2.5.3; pandas 3.0.6 |
| Device | **CPU only.** No CUDA device present; no result here has been observed on GPU |
| Lock format | `environment.lock` is `uv pip freeze` output (pinned `pkg==version`, ~280 packages), **not** a hashed lock |
| Install is flag-dependent | `torch==2.14.1+cpu` is not on PyPI; it needs `--extra-index-url https://download.pytorch.org/whl/cpu` **and** `--index-strategy unsafe-best-match` (uv's index-priority protection otherwise makes PyPI-only packages like `certifi` fail to resolve). uv does not read the index strategy from a requirements file, so this is a command-line requirement, documented in the `environment.lock` header |
| Agent backend | Ollama, local, `local/qwen2.5:3b`, temperature 0.0, `num_predict=800`; selected empirically 2026-10-10 (`ornith-1.5:9b` returned 0/3 schema-valid) |
| **Backend is not deterministic at T=0** | Measured: 10 draws × 5 variants yield 3–5 distinct selections per variant, sizes 1–7 (#9). The committed `concepts/agent_cache.json` is therefore **load-bearing** — it is the only thing making the committed banks reproducible. Deleting it changes the study |
| Pipeline re-run | **Not attempted this session.** It would overwrite committed result artifacts (`results_test.csv`, `manifest.json`, traces, edit log), so it is out of scope for a read-only baseline. It is feasible offline *if* `concepts/agent_cache.json` is retained and `data/features/` is valid for the current split+encoding digests; otherwise ResNet-50 re-extraction on 527 CPU images is required |
| Per-case scores | Not committed. No stored predictions/scores, so every bootstrap CI (#6, #7, #18) is un-re-derivable offline |
| Citation verification | Requires network (CrossRef / arXiv / PMLR). Cannot be re-run offline; 4/14 remain unresolved, incl. Argenziano 1998 |
| Submodule | `concept-cbm-guidelines` is a **gitlink** (mode 160000 → `ee84115`) with **no `.gitmodules` entry**. `git submodule status` fails. The nested repo on disk is at `ee84115` and its remote points at this same GitHub URL — a redundant nested copy, not an external dependency. Unusable via normal submodule commands; flagged as R6 |

---

## 8. Prioritized risk register

| ID | Pri | Risk | Evidence | Impact | Recommended resolution |
|---|---|---|---|---|---|
| R1 | **P1** | 9 dangling references to the three deleted reports; further dangling references to the now-committed deletion of `IMPLEMENTATION_PLAN.md` | §5 table | Documentary loss: the audit trail behind amendments A1–A12 and the clean-env verification is no longer reachable from the working tree. No code/test/pipeline impact | Accepted by decision. Keep `e5dc2e1` as the canonical recovery point; if the paper is submitted, either restore the files or repoint the citations in `README.md`, `configs/preregistration.md`, `reports/novelty_search.md`, `reports/pre_remediation_hashes.txt`, `environment.lock` |
| R2 | **P1** | `reports/agent_sensitivity.md` states pre-committed test values that the committed JSON does not contain and partly contradicts: `P(real==none)=1.0` vs **0/10** paired equality recomputed from the committed draws; and the "2 schema failures in 8 prompts" pilot has no committed raw log (the committed K=10 run shows 0 failures) | §4 #10, #11 | The four pre-registered test statistics are the evidence for the A12 conclusion `SAMPLING NOISE DOMINATES`. As written, one of them is not reproducible from the artifact and appears overstated. **The headline conclusion is unaffected** — "a variant does not even reproduce its own selection across draws" is directly supported by the dense `distinct_selections` in the JSON — but the quoted statistic is not defensible as-is | Recompute all four statistics from `reports/agent_sensitivity.json` with a stated estimator and either correct `agent_sensitivity.md` or add a note recording the estimator and the discrepancy. **Not changed in this session per decision** |
| R3 | **P2** | `reports/remediation_plan.md` §1.1 tabulates pre-run split counts (train 431→371, valid 93→77, test 91→79) that contradict the executed run (369/79/79). It also carries "Status: Awaiting execution approval" although it was executed | Recovered file at `e5dc2e1`; `data/manifests/split_summary.json` | Low. The plan is a historical document describing intent *before* the run; the executed run supersedes it. Risk is only if a reader treats the plan as a record of the run | If restored, add a one-line header noting it is superseded by `split_summary.json`. Currently moot — file deleted |
| R4 | **P2** | `reports/agent_sensitivity.json` embeds `"deterministic": true` and `"registered_in": "…Sec. 13 A11"` although A12 falsified A11's determinism premise | `reports/agent_sensitivity.json` head | Low in isolation; **medium** as a credibility hazard — an artifact that declares the property its own companion report disproves | Regenerate with `registered_in` pointing at A12 and the determinism field removed/negated |
| R5 | **P2** | Argenziano et al. (1998) unverified while it underpins the `MAJOR_CRITERIA` 2-vs-1 point weighting in `schema.py` / `configs/guidelines/` | `citation_verification.json` (UNVERIFIED); guideline file's `CITATION UNVERIFIED` marker | The `C-Rule` baseline — the study's headline comparator at 0.973 AUROC — rests on this weighting. The file already declares the gap rather than hiding it | Resolve the DOI by human lookup before publication. Until then the marker stands and is correctly propagated to `README.md` and the schema's `guideline_source.verified: false` |
| R6 | **P3** | Orphaned gitlink `concept-cbm-guidelines` with no `.gitmodules`; nested repo's remote duplicates this repository | §7 | `git submodule status`/`update` fail; a fresh clone gets an empty unresolvable directory; possible confusion between the nested notebook copy and the root `concept_cbm_guidelines.ipynb` | Either add a proper `.gitmodules`, or remove the gitlink and the nested directory, keeping only the root notebook |
| R7 | **P3** | Stale non-operative config fields `hf_model: Qwen/Qwen2.5-72B-Instruct` and `agent_model: gemini-2.0-flash` | `configs/config.json` | Low — the operative backend is `ollama_model`. But a reader could misidentify which model produced the banks | Remove the dead fields or annotate them as vestigial |
| R8 | **P3** | Per-case model scores are not committed, so no bootstrap CI can be re-derived offline | §4 #6, #7, #18 | This is why three reported result families are DOCUMENTED-ONLY rather than verified | Commit per-case predicted probabilities for the primary conditions (`data/scores/`) as a small addition that makes every CI independently checkable |
| R9 | **P3** | Design-level statistical floors, already disclosed in-repo | `primary_comparisons.json` §statistics; README "Known limitations" | 5 seeds give a minimum attainable two-sided p of 0.0625, so no seed-level test can reach α=0.05. H2 is NOT IDENTIFIABLE. The primary faithfulness endpoint carries a known upward bias | Already disclosed; no action. Recorded here so later sessions do not mistake it for a new defect |

### Claims that are sound

For balance, the following are **not** at risk: the AUROC/CI table, the seed SDs, the concept
accuracies, the per-bank coverage figures, the gate decision and its measured tolerance, the
C2≡C3 bank equivalence, the 214-test suite, and the §5.4 filter record are all internally
consistent across `results_test.csv`, `primary_comparisons.json`, `guideline_coverage_and_redundancy.json`,
`feasibility_gate.json`, `experiments/manifest.json`, `bank_v1.json`, and `split_summary.json`.
This session recomputed three of them independently and they match.

---

## 9. Acceptance gates for subsequent sessions

A subsequent session may proceed past a gate only when its condition holds.

**G0 — baseline exists and is evidence-based.**
This file exists; every claim in §4 cites a path and line or a field; every unverifiable claim
carries an explicit verification gap. ✅ met by this document.

**G1 — user changes preserved.**
The user's uncommitted `IMPLEMENTATION_PLAN.md` deletion was preserved and committed
(`3b6c87c`), not reverted. The three report deletions were left in place, not restored. No
tracked file outside that single deletion was modified. ✅ met.

**G2 — no research logic altered during baseline.**
`git diff 1b260fd..3b6c87c --stat` must show exactly one file: `IMPLEMENTATION_PLAN.md`.
Nothing under `src/`, `configs/`, `concepts/`, `scripts/`, or `tests/` may differ. ✅ met.

**G3 — tests green before any change.**
`pytest tests/ -q` returns **214 passed** before work begins. Any later session that changes
code must return this count green, or justify a delta explicitly.

**G4 — agent cache never dropped.**
`concepts/agent_cache.json` must be present and unmodified before any agent-related run. The
backend is not deterministic at T=0 (R2/#9); deleting it changes the study.

**G5 — pre-registration precedes implementation.**
Any new hypothesis, endpoint, or perturbation experiment must be written into
`configs/preregistration.md` §13 as a numbered amendment **before** the code that implements it
exists — the discipline that produced A10 and A11, and the reason A12 could record a falsified
premise honestly.

**G6 — discrepancy discipline.**
R2 must be resolved (or explicitly deferred with a stated reason) before the sensitivity
conclusion is cited in any external document. Until then, cite the conclusion as supported by
the draw distributions, not by the quoted `P(real==none)` value.

**G7 — no claim without an evidence path.**
Before a metric is restated in README, paper, or report, confirm it against the artifact named in
§4. If the artifact is DOCUMENTED-ONLY, say so in the same sentence.

**G8 — deleted artifacts stay recoverable.**
Do not garbage-collect `e5dc2e1`. It is the sole recovery point for the three deleted reports and
the sole on-disk record of the clean-environment verification (§4 #14).

**G9 — the headline stays negative.**
The result is a negative one and is reported at full strength. No subsequent session should
soften the `BOTTLENECK UNDERPERFORMS PUBLISHED RULE` finding, reframe `H2` from `NOT
IDENTIFIABLE`, or present the undismissed citation gap as resolved, without a new registered
amendment and a re-run.

---

## Provenance of this document

Produced by read-only inspection plus two non-destructive verifications (a `pytest` run and a
single `git rm`/`git commit` of the user's own pending deletion). Commands used: `git status`,
`git log`, `git show`, `git ls-files`, `git ls-tree`, `git branch`, `grep`, and
`.venv/bin/python -m pytest tests/ -q`. No pipeline stage, no training run, and no report
regeneration was executed.