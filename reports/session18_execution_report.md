# Session 18 — Execution Report: Final Research Verdict and Experiment-Status Consolidation

**Date:** 2026-10-18
**Git state:** branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` — unchanged before,
during, and after this session. No commit, amend, tag, branch, reset, stash, or revert was
performed. No pre-existing artifact was edited, moved, or overwritten.
**Session type:** read-only consolidation. No experiment was run; no model was fit; the frozen
E3 test split was not re-read.

---

## 1. Objective

Consolidate the project's research verdict and experiment-status records (Sessions 1–17) into new
sidecar documents that reflect the completed E3 result, without touching the two living
documents (`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) that carry
staged edits under the finalization workstream. Deliverables:

1. `reports/session18_final_research_verdict_consolidation.md`
2. `reports/session18_experiment_status_consolidation.md`
3. `scripts/session18_consolidation_verify.py`
4. `tests/test_session18_consolidation.py`
5. `reports/session18_consolidation_hash_ledger.json`
6. this report

---

## 2. Constraints honored

- **Sidecar-only:** the two living documents remain staged exactly as found (`A ` and `M ` in
  `git status --porcelain`); their hashes as found are recorded in the Session 18 hash ledger.
- **No git mutation:** HEAD and branch fixed; no index or refs touched; new files left untracked.
- **No held-out access beyond the frozen record:** every recomputation reads stored per-case
  predictions and frozen caches; nothing re-scores the test split.
- **No unverified claims:** every number in the two consolidation documents was re-derived by the
  verifier before the documents were finalized.

## 3. What was done, in order

1. **Reconnaissance (read-only).** Verified the dirty-tree state, the staged finalization edits,
   and the absence of `index.lock`. Inventoried reports and experiments; located the artifacts
   that self-declare their session labels.
2. **Notation resolution.** The user-supplied Session 18 brief labeled C1 as the control and C2
   as DermLIP; the frozen E3 protocol and `scripts/session17_e3_execution.py` define the
   opposite. By explicit decision (2026-10-18, "use protocol definitions"), C1 = DermLIP and
   C2 = fresh ResNet-50 control, with the inversion recorded in §2 of the verdict consolidation
   and a warning about the third collision (adjudication_v2 "C1" = fixed LLM bank).
3. **Independent verification.** Built `scripts/session18_consolidation_verify.py` — 47 checks,
   all passed — and ran it repeatedly while writing the consolidation. It recomputes: 15/15
   ledger output hashes, 10/10 input digests, all five anchors, C1/C2 accuracies and AUROCs from
   the per-case CSV, the observed and bootstrap log-loss differences, the decision cell, the
   p-value floor, the environment lock (134/134 pins), and the frozen-cache identity against
   `data/features/`.
4. **Test evidence.** Focused suite `tests/test_session17_e3.py`: **63 passed**. Guards
   `tests/test_doc_references.py` + `tests/test_adjudication.py`: **52 passed**. Full suite
   before Session 18 additions: **751 passed** (88.80s). Full suite after additions:
   **757 passed** — the two intermediate red rows were the new tests' intended dependencies on
   this report and the hash ledger, resolved when both landed.
5. **Document authoring.** Wrote the verdict consolidation (§1–§10) and the status consolidation
   (S1–S17 table with V1/V2/V3 verification levels), then the hash ledger, then this report.

## 4. Verification results that back the consolidated documents

| Claim in the consolidation | Verification |
|---|---|
| C1 0.779167 (187/240) vs C2 0.675000 (162/240) | Recomputed case-by-case from `experiments/session17_e3/per_case_predictions.csv` (sha `5b99adaa…`) |
| +0.104167, CI [+0.054167, +0.162500], decision `supported` | Recomputed observed diff; CI and rule checked against `reports/session17_e3_results.json` |
| AUROC 0.905416 / 0.697178 | Recomputed with sklearn from stored label probabilities |
| log-loss −0.346430 observed / −0.345104 bootstrap mean | Recomputed: the recorded "mean" is the boostrap-resample mean; the exact observed paired mean is −0.346430; both CI bounds bracket the observed value |
| p = 1e-12 | Equals `P_VALUE_FLOOR` (`src/concept_cbm/metrics.py`); floor, not measurement |
| Anchors 0.745233 / 0.697178 / 0.700229 / 0.913806 / 0.941648 | Recomputed within 5e-7; each also located in `reports/session16_concept_sufficiency_results.json` (sha `09a89e98…`) |
| C2 reproduction is bit-identical | Fresh C2 caches in `experiments/session17_e3/features/` byte-identical to frozen `data/features/` caches |
| Environment pins resolve | 134/134 lock pins match installed distributions; the five open-clip additions are direct requirements of open-clip-torch |

A correction surfaced during verification and is carried into the consolidation: the S17
execution report's "paired log-loss difference mean −0.345104" is the **bootstrap resample
mean**; the exact observed paired mean from the stored per-case data is **−0.346430**. The
consolidated verdict reports both, labelled.

## 5. Findings recorded in the consolidation

1. **E3 supported** — the preregistered primary endpoint favors the domain-pretrained encoder
   (+0.104167, CI excludes zero and exceeds the +0.05 minimum meaningful effect). Per the frozen
   protocol §7, the narrative re-scopes around representation choice; bank findings (H3) stand.
2. **Notation resolved** — C1 = DermLIP, C2 = fresh ResNet-50 control; inversion documented with
   a translation table (§2 of the verdict consolidation).
3. **p-value is a floor** — 1e-12 is the smallest resolvable value at B=2000, not a measured
   probability.
4. **Session-label gaps documented** — no artifact self-declares "Session 5"; no "Session 11"
   exists at all. The status table carries explicit rows for both so the gaps cannot be silently
   filled later.
5. **Minor discrepancy documented** — `summary17.md` reports porcelain 79→84 while the results
   JSON recorded 79→80; both are listings at different moments; no evidence depends on it.
6. **E1/E2 provenance** — post-hoc declared, audited in `reports/encoder_experiment_evidence_dossier.md`
   and `reports/encoder_metric_verification.json` (E2 reproduced with 238/238 substantive fields
   identical; only wall-clock differs). Not re-executed in Session 18; no need, and the record
   says so.

## 6. Deliverables and hashes

Artifact hashes are recorded in `reports/session18_consolidation_hash_ledger.json`
(this ledger and this report are bookkeeping files, not self-hashed):

| File | SHA-256 (per ledger) |
|---|---|
| `reports/session18_final_research_verdict_consolidation.md` | `f1cb700765e0…` (full value in the ledger) |
| `reports/session18_experiment_status_consolidation.md` | `174c69dea270…` (full value in the ledger) |
| `scripts/session18_consolidation_verify.py` | `a28fd7c33d44…` (full value in the ledger) |
| `tests/test_session18_consolidation.py` | `d4e01d371bb3…` (full value in the ledger) |

The ledger also records: the three living-document facts (paths, staged status codes, hashes as
found), the 47-check verification summary, and the test-suite evidence.

## 7. Final repository state (as left)

- HEAD `21d444e5…`, branch `main`; no new commit, tag, or ref.
- The two living documents still staged (`A ` / `M `) with hashes identical to the
  "as found" values in the ledger.
- Six new untracked files — the Session 18 additions — touched nothing else: a
  `git status --porcelain` comparison against the session start shows additions only.
- `scripts/session18_consolidation_verify.py` exits 0 on the final tree; the Session 18 test
  module is green inside the 757-passing suite.

## 8. Limitations of this session's own record

- The verifier re-derives evidence; it cannot re-attribute unverifiable history (S5/S11 gaps,
  stale dates in early artifacts) and does not try.
- E1/E2 were not re-executed (GPU-cost without scientific need; the 2026-10-15 dossier already
  reproduced E2 bit-exactly).
- The consolidation is a sidecar by design: the finalization workstream still owns the living
  documents, and any reconciliation of the two records is theirs to make, with this sidecar as
  input.
