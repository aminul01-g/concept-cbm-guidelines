# Session 23F — P0 Remediation Report

Session: 23F (P0 remediation sidecars) — 2026-10-19
Entry HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
Mode: patch-only remediation sidecars; no candidate manuscript; no predecessor edits; no experiments, tests, agent calls, held-out-label reads, figures, or Git mutations.

## Decision

**Manuscript submission: NOT CLEARED.**
**Public artifact release: NOT CLEARED.**

A01 and A02 are patch-ready but not applied; A03 remains blocked pending a written answer from the DermLIP authors; A04 is recorded with the repository owner-confirmed private and the weights retained local-only; A05’s canonical run is selected as run 2, but the frozen adjudication still encodes run 1 and the patch is not applied. The repository must remain private and no DermLIP-derived artifact may be publicly released.

## Status summary

| ID | Status | What is done | What remains |
|---|---|---|---|
| A01 | `PARTIAL_PATCH_READY` | All nine markers have exact replacement text; ref 12 is verified as Oikarinen et al., ICLR 2023, arXiv:2304.06129; refs 13/14 have retirement notes | Apply the patches; re-scan for zero markers |
| A02 | `PARTIAL_BLOCKED_LICENSE` | Corrected 14-file inventory; 23E checkpoint error found; exact wording patches for §12, C033, 23C, and the release checklist | Apply the patches; obtain A03; release stays `UNRESOLVED` |
| A03 | `BLOCKED_PENDING_WRITTEN_RESPONSE` | Draft six-question request to the DermLIP authors prepared | Send/answer; or execute the removal fallback |
| A04 | `COMPLETE_RECORDED` | Owner-confirmed private; `backup/pre-weight-purge` unpushed; local blob inventoried; retain-local-only decision recorded | No 23F action; future purge/visibility change requires separate authorization |
| A05 | `RESOLVED_FROM_EXISTING_EVIDENCE` / `PATCH_READY` | Run 2 selected as A16-consistent canonical; root cause of the 10-vs-9 divergence identified; C009/T7/manuscript patch proposals prepared | Apply patches; re-point the stale adjudication or disclose it before submission |

## A01 — Citation remediation

- Ref 12 verified: Oikarinen, Das, Nguyen, Weng, “Label-Free Concept Bottleneck Models,” ICLR 2023, arXiv:2304.06129 (arXiv v2, 2023-06-05; arXiv comment “Published at ICLR 2023”).
- The manuscript’s “explainable AI for medical imaging” characterization is unsupported; the sentence is replaced with a label-free CBM description.
- All nine marker lines have exact replacements: 9, 205, 232, 857, 895, 897, 899, 906, 967.
- Refs 13 (BI-RADS) and 14 (ISIC 2018) become explicit retired sources; refs 10/11 remain verified with retired dataset arms.
- Expected post-patch status: 12 of 14 verified, 2 retired, 0 unverified, 0 markers.
- Sidecar: `paper/session23f_citation_remediation.json`.

## A02 — License discrepancy

- Corrected inventory: **14** tracked DermLIP/Derm1M-related files, not the 10 counted by Session 23E:
  - 3 DermLIP-derived feature archives;
  - 2 DermLIP-trained linear-probe checkpoints (the files 23E said did not exist);
  - 9 model-card/snapshot files (2 byte-identical copies of the DermLIP model card, 1 Derm1M dataset card under CC BY-NC 4.0, 6 other snapshot files).
- Local-only weight blob: 598,516,980 bytes, `98e374d8…`, not tracked, not on origin, reachable from `backup/pre-weight-purge` (`18b6fc1`) and local reflogs.
- DermLIP records remain contradictory: YAML `cc-by-nc-4.0`; body `cc-by-nc-nd-4.0`; gate CC BY-NC-ND 4.0 non-commercial academic research with a no-weight-redistribution checkbox.
- Contradicted wording identified in manuscript §12 (lines 830–834), C033, the Session 23C `license_audit.impact_on_study`, the 23C independent audit F-23C-04, the 23C publication blockers B1, and the release-checklist “model weights PASS” row.
- Exact replacement wording is provided in `paper/session23f_license_discrepancy_register.md`.
- **No legal conclusion; release status remains `UNRESOLVED`.**

## A03 — Author permission

- Draft prepared in `paper/session23f_author_permission_request.md`; not sent.
- Recipient: Siyuan Yan, `siyuan.yan@monash.edu`.
- The six questions cover weights redistribution, frozen embeddings as derivatives, linear-probe heads, tokenizer/config/model-card inclusion, which record governs, and intended use.
- Fallback if no written answer: remove DermLIP-derived files from any public release and keep the repository private.

## A04 — Repository hygiene and visibility

- The repository owner confirmed the GitHub repository is **private** on 2026-10-19; independent probing was unavailable in this environment and is recorded as such.
- `git ls-remote origin` exposes only `HEAD` and `refs/heads/main` at `3eefeed`; `backup/pre-weight-purge` is local-only.
- Decision: retain the weight blob local-only; do not push the backup branch; do not purge in 23F. Any purge or visibility change requires separate explicit authorization.
- A future public release requires A03 plus A08 and either a clean export without DermLIP-derived files or written permission.

## A05 — C1_nn reconciliation

- Canonical run selected: **run 2**, the A16-consistent prospective-v2 payload; count of record **9/30** Holm-significant.
- Run 1 remains committed as the historical 10/30 sensitivity payload.
- Root cause: `src/concept_cbm/adjudication.py:551-552` hardcodes the run-1 manifest/CSV; `scripts/build_adjudication.py:1143` overrides only the CSV; H3 reads `inputs["v2_manifest"]` at `scripts/build_adjudication.py:419` and `:1095`. The 23:46 A16 adjudication therefore consumed run 1.
- New findings: **F-23F-02** (adjudication input-path defect) and **F-23F-03** (`21d444e` is a full rerun with a report-only commit message; `21d444e^` still held run-1 `C1_nn` seed 5).
- H3 core result is unchanged: C3 `+0.2816` [0.1622, 0.4042], n=55; zero excluded in 10/10 conditions; δmin resolved in 1/10.
- Patch proposals for C009 (`holm_significant` 10 → 9, run-1 retained as disclosure), T7 (cite run 2 + this reconciliation; mark the frozen adjudication superseded), and manuscript line 538.
- Before submission: re-point the adjudication from the frozen run-2 manifest (no retraining) into a new namespace, or explicitly disclose that `reports/adjudication_v2` is the historical run-1 artifact.
- Sidecar: `paper/session23f_c1nn_reconciliation.md`.

## New findings

| ID | Finding |
|---|---|
| F-23F-01 | Session 23E’s license inventory counted 10 files and stated `checkpoints/` does not exist. Two DermLIP linear-probe checkpoints are tracked and pushed; the corrected total is 14 DermLIP/Derm1M-related files. |
| F-23F-02 | The adjudication input path is hardcoded to the run-1 manifest and only the CSV is overridden, so the A16 run-2 adjudication consumed run 1. This is the root cause of the 10/30 versus 9/30 count discrepancy. |
| F-23F-03 | Commit `21d444e` is a full prospective-v2 rerun despite a report-keyfix commit message; it overwrote the prospective-v2 `C1_nn` payload from seed 5/0.0867 to seed 8/0.0624 without disclosing the rerun. |

## Minimum next actions

1. Apply the A01/A02 patch proposals to a new candidate manuscript/claim-matrix edit (requires authorization; 23F is patch-only).
2. Send the A03 request or execute the removal fallback.
3. Apply the C009/T7/manuscript-count patches and re-point the adjudication to the run-2 manifest, or disclose the run-1 adjudication as historical.
4. Keep the repository private and never push `backup/pre-weight-purge`.
5. Re-audit status consistency across manuscript, matrix, figure plan, and released artifacts after A05/A06.

## Verification statement

- Entry and exit HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`; branch `main`.
- No predecessor file modified; no Git mutation; no experiment, test, agent call, held-out-label read, or figure generated.
- External reads only: arXiv API, Hugging Face API/model card (public metadata), and repository file reads under the project root.
- No legal interpretation; no permission claimed; no release cleared.
- Deliverable hashes are recorded in `reports/session23f_hash_ledger.json`.
