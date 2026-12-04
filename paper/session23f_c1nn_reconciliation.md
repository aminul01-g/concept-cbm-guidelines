# Session 23F — C1_nn Reconciliation

Session: 23F (P1 reconciliation sidecar) — 2026-10-19
Status: **RESOLVED_FROM_EXISTING_EVIDENCE** for the canonical-run choice: run 2 (A16-consistent) is canonical, giving **9/30** Holm-significant comparisons. Remediation is **PATCH_READY**, not applied; the frozen adjudication artifact still encodes run 1 and must be re-pointed before submission.
Scope: reconcile the two committed prospective-v2 intervention payloads, identify the root cause of the divergence, choose the canonical run, and provide exact patch proposals for C009, T7, and the manuscript. No new experiment, retraining, or adjudication run is performed.

## 1. Decision

The canonical run is **run 2**, the A16-consistent prospective-v2 payload:

- `experiments/prospective_v2/interventions/manifest.json`
- `reports/prospective_v2/interventions/faithfulness_v2.json`
- `reports/prospective_v2/interventions/faithfulness_v2.csv`

Run 1 remains a committed historical/sensitivity payload:

- `experiments/interventions_v2/manifest.json`
- `reports/interventions_v2/faithfulness_v2.json`
- `reports/interventions_v2/faithfulness_v2.csv`

Under run 2, the Holm-corrected secondary family leaves **9 of 30** comparisons significant. Under run 1 it left **10 of 30**. The difference is confined to the neural C1 variant (`C1_nn`); the H3 core result is unchanged.

## 2. The two runs

| Field | Run 1 | Run 2 |
|---|---|---|
| Payload | `reports/interventions_v2/faithfulness_v2.json` + CSV | `reports/prospective_v2/interventions/faithfulness_v2.json` + CSV |
| Manifest | `experiments/interventions_v2/manifest.json` | `experiments/prospective_v2/interventions/manifest.json` |
| Prospective config | `configs/prospective_v1.json` | `configs/prospective_v2.json` |
| Config SHA-256 | `8d9531bb63bc66c5b39744d719916f1cb26b99b1b618fc4b32c6a181b5249246` | `df83379bd5af70476aa5229c7327375ccb576edc12710813ab1fb2426226004b` |
| Intervention config SHA-256 | `06acd4612f64ec3d41b811ea24534bfa9ceb0adca182f6d82ed8c879e44f1332` | same |
| Log timestamp | 2026-10-12T19:24:28–19:24:49 | 2026-10-12T23:44:45–23:45:06 |
| `C1_nn` representative seed | 5 | 8 |
| `C1_nn` primary symmetry | 0.0867, CI [0.0469, 0.1283], n=72 | 0.0624, CI [0.0270, 0.0992], n=73 |
| `C1_nn` displacement-matched | 0.0744, CI [0.0339, 0.1157], p_raw 0.001, p_holm 0.024, significant | 0.0494, CI [0.0146, 0.0853], p_raw 0.007, p_holm 0.147, not significant |
| Holm family significant | 10/30 | 9/30 |
| Other neural seeds in confirmatory log | run-1 log not used for this comparison | `C1_nn` 8, `C3_nn` 8, `C4_nn` 1, `X2_nn` 7 |
| H3 core (C3/C1/C4/X1/X2) | unchanged | unchanged |

Run-2 H3 core values, unchanged from run 1: C3 `+0.2816`, 95% CI `[+0.1622, +0.4042]`, n=55/80 eligible, zero excluded in 10/10 conditions, δmin resolved in 1/10 conditions (`C4_nn`, MDE 0.0453). The `C1_nn` condition is not part of the H3 primary C3 contrast; its Holm status is what changes.

## 3. Root cause

The A16 adjudication command targeted run 2, but the adjudication code read run 1:

- `src/concept_cbm/adjudication.py:551-552` hardcodes:
  - `"v2_manifest": experiments / "interventions_v2" / "manifest.json"`
  - `"v2_faithfulness": reports / "interventions_v2" / "faithfulness_v2.csv"`
- `scripts/build_adjudication.py:1143` overrides only `v2_faithfulness` with `INTERVENTION_INPUT`. It never overrides `v2_manifest`.
- H3 consumes `inputs["v2_manifest"]` at `scripts/build_adjudication.py:419` and the Holm family at `scripts/build_adjudication.py:1095`.
- `experiments/prospective_v2/logs/adjudication.log` records the invocation against `reports/prospective_v2/interventions/faithfulness_v2.csv` at 23:46, but the manifest remained `experiments/interventions_v2/manifest.json`.
- Therefore `reports/adjudication_v2/hypothesis_detail.json` and `reports/adjudication_v2/hypothesis_verdicts.json` embed run-1 H3 values (`C1_nn` seed 5, 10/30), even though the run-2 payload was the intended A16 target.

New finding: **F-23F-02 — adjudication input-path defect.** The run-2/A16 adjudication consumed the run-1 manifest because only the CSV input was overridden. The defect is in the input wiring, not in the experimental protocol.

New finding: **F-23F-03 — misleading commit provenance.** Commit `21d444e` is titled “fix(report): the S-g primary column and the trace model-reproduction line read the wrong keys,” but it is a full prospective-v2 rerun that changed 34 files, including the intervention manifest, the faithfulness CSV/JSON, per-seed results, comparisons, traces, and figures. `git show 21d444e^:reports/prospective_v2/interventions/faithfulness_v2.json` still contains run-1 values (`C1_nn` seed 5, 0.0867, n=72), so the rerun overwrote the prospective-v2 copy. The commit message does not disclose the full rerun or the C1_nn change.

## 4. Why run 2 is canonical

1. It is the payload produced by the A16 prospective-v2 rerun and matches `experiments/prospective_v2/logs/confirmatory.log` (C1_nn seed 8, chosen by median validation AUROC; the run-1 seed 5 record is not present in that log).
2. `configs/prospective_v2.json` records that all protocol values are carried from v1 unchanged; the two runs are the same protocol executed twice. Run 2 is the later, A16-designated execution.
3. The adjudication command explicitly selected `reports/prospective_v2/interventions/faithfulness_v2.csv`; the run-1 manifest was read only because of the input-path defect.
4. The H3 core result is invariant across the two runs; the only consequence is the Holm count for `C1_nn` (10 vs 9) and the `C1_nn` seed/eligibility.
5. Neural-condition nondeterminism is documented (`reports/interventions_v2/reproducibility.json`: linear paths bitwise reproducible; neural paths not reliably reproducible), so the divergence is expected to be confined to neural conditions. Run 1 is retained as the historical sensitivity payload, not deleted.

## 5. Patch proposals

### 5.1 C009 (`paper/session23d_claim_evidence_matrix.json`)

Current statistics include:

> `"holm_significant": 10`

Proposed replacement/addition:

> `"holm_significant": 9`,
> `"holm_significant_run1": 10`,
> `"canonical_run": 2`,
> `"canonical_payload": "reports/prospective_v2/interventions/faithfulness_v2.json"`,
> `"run_dependence_disclosure": "The C1_nn displacement-matched comparison is significant under run 1 (10/30) and not significant under the A16-consistent run 2 (9/30); the H3 core C3 contrast is unchanged."`

`source_artifacts` proposal:

> `reports/prospective_v2/interventions/faithfulness_v2.json`;
> `reports/prospective_v2/interventions/faithfulness_v2.csv`;
> `paper/session23f_c1nn_reconciliation.md`;
> keep `reports/adjudication_v2/hypothesis_detail.json` and `hypothesis_verdicts.json` only as historical run-1 sources, labelled as superseded for the count.

### 5.2 T7 (`paper/session23d_figure_table_plan.md:85`)

Current:

> `reports/prospective_v2/interventions/faithfulness_v2.json`; `reports/adjudication_v2/hypothesis_detail.json`

Proposed:

> `reports/prospective_v2/interventions/faithfulness_v2.json`; `reports/prospective_v2/interventions/faithfulness_v2.csv`; `paper/session23f_c1nn_reconciliation.md`; `reports/adjudication_v2/hypothesis_detail.json` marked superseded (run 1, 10/30).

### 5.3 Manuscript (§7.3, line 538)

Current:

> Multiplicity: Holm across the 30-test secondary family leaves 10 significant

Proposed:

> Multiplicity: Holm across the 30-test secondary family leaves 9 significant under the A16-consistent run-2 payload; the superseded run-1 adjudication left 10 significant because the `C1_nn` displacement-matched comparison crossed the threshold in that run. The H3 core contrast and the 10/10 zero-exclusion result are unchanged. The run dependence is disclosed.

Do not change the separate “Zero is excluded in 10/10 conditions” statement (line 528): it is true under both runs and refers to the primary symmetry endpoint, not the Holm count.

### 5.4 Adjudication artifact re-pointing (future authorized action)

Before submission, either:

1. Re-run `scripts/build_adjudication.py` with a corrected input wiring that overrides `v2_manifest` to `experiments/prospective_v2/interventions/manifest.json` and writes to a new namespace (for example `reports/adjudication_v2_recheck`); or
2. Explicitly record in the release package that `reports/adjudication_v2` is the historical run-1 adjudication and that the count of record is the run-2 reconciliation in this file.

Option 1 is recommended because it restores agreement between the manuscript count, C009 sources, and a machine-readable adjudication artifact. No model retraining is required; the intervention features are cached.

## 6. What is resolved and what is not

**Resolved from existing evidence:** the canonical run is run 2; the count of record is 9/30; the divergence is explained by a code input-path defect plus documented neural nondeterminism; the H3 core result is unaffected.

**Not done in 23F:** the frozen adjudication was not re-run; C009/T7/manuscript patches were not applied; `reports/adjudication_v2` still embeds run 1.

**Submission impact:** the manuscript count and C009 sources do not yet agree with a re-pointed adjudication artifact. Submission remains blocked until the patches are applied and the re-pointing is either executed or explicitly disclosed. A05 is `RESOLVED_FROM_EXISTING_EVIDENCE` for the canonical choice and `PATCH_READY` for remediation.
