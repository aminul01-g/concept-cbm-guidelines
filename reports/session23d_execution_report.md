# Session 23D — Execution Report

Correction session applying the Session 23C independent audit's findings (F-23C-01…F-23C-10) to
produce a corrected manuscript package at new paths. **No experiments were run, no test suite was
re-executed, no agent calls were made, no held-out test labels were touched, no figure was
generated or regenerated, no existing file was modified, and no git mutation occurred.** Writes
were limited to the six new deliverable paths listed in §2.

- **Session:** 23D
- **Date:** 2026-10-19
- **Mode:** document correction (read-only relative to evidence; writes only the six new deliverables)
- **Outcome:** correction package complete. The artifact release gate remains **UNRESOLVED** (§5/B1);
  citations were not expanded; the manuscript remains a non-submission-ready research draft.

## 1. Entry and exit state

- **Entry state:** branch `main`, HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (expected value
  for this session), worktree clean except the five untracked Session 23C files
  (`paper/session23c_claim_audit.json`, `paper/session23c_independent_audit.md`,
  `paper/session23c_publication_blockers.md`, `reports/session23c_execution_report.md`,
  `reports/session23c_hash_ledger.json`). All six target paths were free of pre-existing files.
- **Delta vs the Session 23C entry HEAD:** one commit — "gathering the evidence" (2026-10-18
  22:33:56 +0600, parent `54f2a254`; 18 files changed, 4115 insertions, 28 deletions; committed
  the 23A sidecars and 23B package; modified `scripts/{build_adjudication,render_experiment_report,run_grouped_sensitivity,run_intervention_audit}.py`).
  The frozen evidence base is unchanged between the two commits.
- **23B/23C preservation:** all 11 Session 23B and Session 23C artifacts were hashed at entry and
  re-hashed at exit: **byte-identical, both runs** (comparison in `reports/session23d_hash_ledger.json`).
- **Exit state (at ledger write time):** same HEAD and branch; no tracked file modified, staged,
  or deleted; the six new deliverables are the only untracked additions beyond the preserved
  Session 23C set.

## 2. Deliverables written this session

| # | Path | Content |
|---|---|---|
| D1 | `paper/session23d_manuscript_corrected.md` | corrected manuscript (full 23B draft + F-23C corrections; A.4 per-finding correction record) |
| D2 | `paper/session23d_claim_evidence_matrix.json` | 50 claims + 12 unsupported/unresolved entries preserved; 9 entries carry `corrections_23d` blocks |
| D3 | `paper/session23d_unresolved_items.md` | five-category register: applied corrections, blocked corrections, citations, test/environment items, never-performed analyses |
| D4 | `paper/session23d_figure_table_plan.md` | figure/table mapping with 23D caption rules; superseded-PNG ban; no regeneration |
| D5 | `reports/session23d_execution_report.md` | this report |
| D6 | `reports/session23d_hash_ledger.json` | hash ledger, schema `session23d_hash_ledger/v1`: entry/exit state, deliverable SHA-256 values, preserved-original comparison, source-artifact hashes, external evidence (license retrieval) |

## 3. Sources read (read-only)

`paper/session23c_independent_audit.md`, `paper/session23c_claim_audit.json`,
`paper/session23c_publication_blockers.md`, `reports/session23c_execution_report.md`,
`reports/session23c_hash_ledger.json`; `paper/session23b_manuscript_draft.md`,
`paper/session23b_claim_evidence_matrix.json`, `paper/session23b_unresolved_items.md`,
`paper/session23b_figure_table_plan.md`, `reports/session23b_execution_report.md`,
`reports/session23b_hash_ledger.json`; `reports/session23a_claim_corrections.json`,
`reports/session23a_issue_remediation.md`, `reports/session23a_execution_report.md`;
`reports/citation_verification.json`; `reports/dataset_audit.md`; `reports/novelty_search.md`;
`data/manifests/{primary_splits.csv,split_summary.json}`; `concepts/` (edit/call logs);
`reports/prospective_v2/figures/index.json`; `scripts/render_figures.py`.

## 4. Verification performed

1. **Preflight:** HEAD/branch as expected; untracked inventory matched the delivered 23C state;
   target paths free; 23B/23C entry hashes captured (11 files).
2. **Prefix recompute (read-only):** `data/manifests/primary_splits.csv` (534 rows, sha256
   `5bfae41ba0e96…`) yields **34 distinct directory prefixes, 10 single-class** (A2l, A3l, Adl,
   FCl, Gbl, Gdl, NAL, NCL, NDL, NEL) and **80/80** test cases sharing a prefix with train —
   independently reproduces the Session 23C recomputation.
3. **Path sweep:** at 23B, 40 matrix-referenced paths contained exactly one missing path
   (`concepts/provenance/edits_v2.jsonl` — the F-23C-06 defect); the corrected matrix has 42
   referenced paths, **all resolving**. Manuscript sweep: every path-like token resolves or is an
   intentional non-path (`redlessone/DermLIP_ViT-B-16` HF id; `paper/session23b_*` /
   `reports/session23b_*` globs for the superseded set; this report and the ledger, which exist
   at exit).
4. **JSON validation:** both new JSON files pass `python3 -m json.tool`; the matrix preserves all
   50 claims and 12 unsupported entries with only the 9 intended entries changed
   (C025, C028, C033, C034, C042, C044, C046, U008, U010), each carrying a `corrections_23d`
   block with original wording, corrected wording, source artifact, exact evidence, check status,
   remaining limitations, and permitted/prohibited interpretations.
5. **Stale-string scan of the corrected manuscript:** zero occurrences of `concept selection
   strategies`, `concepts/provenance/edits_v2`, `eight living`, `Multitask Deep Neural`,
   `35 distinct`, `9/35`; `29 of 223` appears only inside explicitly historical-scope sentences
   (§5 and Appendix A.2); `Multitask Multimodal` and `nine living documents` present;
   `[CITATION NEEDED]` markers consistent with the reference table (refs 12/13/14 plus §3 notes
   and two intentional status lines).
6. **Live license re-retrieval (external, 2026-10-19):** `https://huggingface.co/redlessone/DermLIP_ViT-B-16`
   observed verbatim — YAML `License: cc-by-nc-4.0`; model-details body `license: cc-by-nc-nd-4.0`;
   gated access terms "DermLIP is released under CC BY-NC-ND 4.0 for non-commercial academic
   research", conditions must be accepted (approval automatic). Recorded in the ledger's
   `external_evidence` block and marked as external; this is an observation, not a legal
   resolution.
7. **Original preservation:** entry-vs-exit sha256 comparison over all 11 Session 23B/23C files —
   byte-identical.
8. **Self-check correction during drafting:** the A.4 correction row for F-23C-02 was reworded to
   avoid leaving a residual quote of the defective "eight living documents" string in the
   corrected manuscript (recorded here for transparency).

## 5. Session 23C findings: disposition in this package

| Finding / blocker | Status | Where addressed |
|---|---|---|
| F-23C-01 (prefix counts) | **Addressed** | matrix C028 corrected to 34/10; planning-era 35/9 recorded; manuscript already used executed values; A.2 wording updated |
| F-23C-02 (eight/nine living documents) | **Addressed** | matrix C044 limitations and U010 reason; manuscript scan clean; A.4 record |
| F-23C-03 (primary-pool profile figures) | **Addressed** | manuscript §5 executed values (28/220, 12.73%, 143 images, 23.48%, ceiling 0.9294); A.2 bullet; matrix C042 |
| F-23C-04 / B1 (DermLIP license gate) | **Partially addressed** | §12 and C033 upgraded to three-source record + gated terms + UNRESOLVED release gate + external evidence. The release/redistribution status itself remains **UNRESOLVED** and requires author/legal clarification — it is not resolvable in this session |
| F-23C-05 (§6.2 cluster count) | **Addressed** | §6.2 now "25 lesion-prefix clusters (primary C3; C1/C4 carry 26)" |
| F-23C-06 (C025 dead path) | **Addressed** | C025 source path corrected to `concepts/edits_v2.jsonl` (737 lines verified) |
| F-23C-07 / B4 (incomplete not-executed register) | **Addressed** | §11.10 completed (data-scale arm + §4.7/§10.1 cross-reference); matrix C046 completed to the nine-item enumeration |
| F-23C-08 / B5 (citation characterizations) | **Addressed** | §1 grouping split; §3 Thapa corrected; §14 ref 4 title restored; C034/U008 metadata; ref 12 remains `[CITATION NEEDED]` |
| F-23C-09 (entry-HEAD provenance) | **Addressed** | header Evidence state records 54f2a254 (drafting) and 3eefeed (correction), one commit apart |
| F-23C-10 (external attempts, no adoption) | **Addressed as recorded-not-adopted** | citation-status note in §14; C034; no reference added, altered, or verified |
| B2 (claim-matrix strings) | **Addressed** | C025/C028/C042/C044/U010 corrected; C033 upgraded; U008 refreshed |
| B3 (§5 figure scope) | **Addressed** | §5 executed values used; historical figures scoped; A.2 records the drift |
| B4 (§6.2 count; §11.10; §6.2/§11.10 completeness; appendix/matrix check) | **Addressed** | §6.2 corrected; §11.10 completed; A.2/A.3 reviewed; matrix C046 completed |

## 6. Bookkeeping reconciliation (Session 23C artifact count)

Session 23C's narrative and its §1 deliverable table state **five deliverables**; the ledger's
`session_summary.new_files: 5` and `exit_state.new_untracked_files` list exactly five paths
(3 under `paper/`: `session23c_claim_audit.json`, `session23c_independent_audit.md`,
`session23c_publication_blockers.md`; 2 under `reports/`: `session23c_execution_report.md`,
`session23c_hash_ledger.json`). Two 23C strings miscount the `paper/` share:

- `paper/session23c_claim_audit.json` `exit_state`: "expected: four new paper/ files and this
  JSON's companion set as untracked additions only" (actual `paper/` files: **three**).
- `reports/session23c_execution_report.md` §6: "expected four new untracked files under `paper/`
  and two under `reports/`" (actual: **three** + two = **five**).

The authoritative record — the ledger's own path list and the filesystem — agrees on **five
deliverables (3 `paper/` + 2 `reports/`)**; the "four" strings are label/count slips, most
consistently read as counting the four non-23A companion artifacts or double-counting the claim
audit JSON as both "the JSON" and part of its "companion set". The Session 23C artifacts are
**preserved byte-identically and not edited**; this reconciliation is recorded here and in
`reports/session23d_hash_ledger.json` only.

## 7. Failures and deviations

- **No experiment failures** (no experiments were run). **No test suite was re-executed**, so no
  test result is claimed; the reported 788-passed/2-failed status remains the Session 23A/23C
  attribution to the frozen HEAD.
- **No deviations from the approved plan.** One drafting self-check fix is recorded in §4.8.
- **Known limitations of this session:** corrections are document-level only; the DermLIP release
  gate remains UNRESOLVED; citations were not expanded or newly verified; in-place edits to the
  nine living documents remain deferred (sidecar-only decision); the corrected manuscript does
  not cease to be a draft.

## 8. Constraint compliance

No git mutations (no add/commit/checkout/stash/tag); no experiment reruns; no agent calls; no
held-out test-label access; no test-suite execution; no figure generation or regeneration; writes
limited to the six new deliverable paths; every pre-existing file unmodified (23B/23C hashes
byte-identical at exit; nothing outside the new paths changed in `git status`).

## 9. Final state

The corrected package is complete and self-describing: the manuscript (`D1`) applies all
document-level corrections; the matrix (`D2`) carries the corrected strings with full audit
provenance; the unresolved register (`D3`) separates applied, blocked, unverified, unexecuted, and
unreproduced items. The manuscript **remains not submission-ready**: unverified references,
never-executed analyses, deferred living-document corrections, the unresolved DermLIP release
gate, and open reproducibility items. Final HEAD, branch, git status, deliverable hashes,
preserved-original comparison, and the external-evidence record are in
`reports/session23d_hash_ledger.json`.
