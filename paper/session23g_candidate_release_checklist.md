# Session 23G — Candidate Release Checklist

**Manuscript submission: NOT CLEARED.**
**Public artifact release: NOT CLEARED.**
**Repository visibility: remains private; no visibility change is authorized.**

This candidate applies the Session 23F patch proposals to a new 23G review package. It does not
edit, replace, or re-sign the predecessor `reports/release_checklist.md`; where the two disagree,
this checklist supersedes the predecessor's stale sign-off rows.

- Entry HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
- Candidate manuscript: `paper/session23g_candidate_manuscript.md`
- Candidate matrix: `paper/session23g_candidate_claim_matrix.json`
- No experiment, adjudication, test, training, figure, or Git operation was performed in 23G.

## 1. Decision summary

| Decision | Status | Reason |
|---|---|---|
| Manuscript submission | **NOT CLEARED** | A03 license clarification unanswered; A06 in-place corrections and A08 release packaging remain open; candidate is review-only. |
| Public artifact release | **NOT CLEARED** | Tracked DermLIP-derived files remain under an unresolved CC BY-NC-ND question; A03 and A08 are open. |
| Repository visibility | **PRIVATE** | Owner-confirmed private on 2026-10-19; no visibility change made or authorized. |
| C1_nn count | **CANDIDATE_APPLIED** | Final committed A16 execution 9/30 canonical; original/earlier A16 10/30 disclosed; adjudication remains historical run 1; no re-run. |
| Citation remediation | **CANDIDATE_APPLIED** | 12 verified / 2 retired / 0 unverified; 0 citation markers. |
| License wording | **CANDIDATE_APPLIED / RELEASE UNRESOLVED** | §12 and C033 inventory corrected; release status remains `UNRESOLVED`. |

## 2. P0 status after candidate application

| ID | 23F status | 23G candidate status | Remaining action |
|---|---|---|---|
| A01 | `PARTIAL_PATCH_READY` | Candidate patches applied; 0 markers; 12/2/0 disposition | Author review; independent re-scan if required |
| A02 | `PARTIAL_BLOCKED_LICENSE` | Candidate wording applied with 14-file inventory | A03 written clarification or removal fallback; release remains blocked |
| A03 | `BLOCKED_PENDING_WRITTEN_RESPONSE` | Unchanged | Send the six-question request or remove DermLIP-derived files from any public release |
| A04 | `COMPLETE_RECORDED` | Unchanged | Keep repository private; keep weight blob local-only; do not push `backup/pre-weight-purge` |
| A05 | `RESOLVED_FROM_EXISTING_EVIDENCE` / `PATCH_READY` | Candidate Option A applied: 9/30 canonical, 10/30 disclosed | Author acceptance; re-point adjudication or retain explicit historical disclosure before submission |
| A06 | Open | Open | Apply R1–R7 corrections in place to the nine living documents; fix RQ2 coverage clause |
| A07 | Open | Open | Two pre-existing suite failures remain; record nondeterminism bounds; suite not re-run in 23G |
| A08 | Open | Open | Add root `LICENSE` or explicit no-license notice; complete release packaging; render F6–F10 if approved |

## 3. DermLIP license inventory

The repository tracks **14** DermLIP/Derm1M-related files at the entry HEAD and on `origin/main`:

- **3** DermLIP-derived feature archives;
- **2** DermLIP-trained linear-probe checkpoints (`dermlip_all7.npz`, `dermlip_c3.npz`);
- **9** model-card/snapshot files: two byte-identical copies of the DermLIP model card, the Derm1M
  dataset card, and six other DermLIP snapshot files.

The DermLIP license records remain contradictory: YAML `cc-by-nc-4.0`; card body
`cc-by-nc-nd-4.0`; gated access terms CC BY-NC-ND 4.0 non-commercial academic research with a
no-weight-redistribution checkbox. The Derm1M dataset card is a separate CC BY-NC 4.0 track and
must not be used to interpret DermLIP's NoDerivatives terms.

The **598,516,980-byte** DermLIP weight blob
(`experiments/session17_e3/encoder/snapshot/open_clip_model.safetensors`) is **not tracked**, is
ignored by `.gitignore:34`, and is retained local-only. Whether the 14 tracked files are
“derivatives” under CC BY-NC-ND 4.0 is **UNRESOLVED**.

No legal conclusion is offered. Written clarification from the DermLIP authors (A03) is required,
or the DermLIP-derived files must be removed from any public release.

## 4. Stale predecessor sign-off rows

`reports/release_checklist.md` lines 405–414 still report PASS for, among others:

- “568 tests pass”;
- “No credentials, restricted data, or model weights”.

Those rows are stale and must not be carried forward:

- The registered suite count at Session 22 was 786; the Session 23A entry tree collected 790 tests
  and reported **788 passed / 2 failed**, both pre-existing commit-induced environment-state
  failures. Session 23G did not run the suite and claims no test PASS.
- The repository tracks DermLIP-derived features and checkpoints and a Derm1M card. The weights
  blob is local-only, but the “no model-derived files” implication of the old row is false for the
  tracked surface. The correct status is **FAIL / UNRESOLVED** pending A03.

`environment.lock` exists and pins `open-clip-torch==3.3.0`; this checklist makes no claim that the
lock was exercised in a clean environment, because no test or reproduction was run in 23G.

## 5. Open release gates

1. **A03:** written clarification from the DermLIP authors, or removal of all DermLIP-derived
   tracked files from the public artifact.
2. **A06:** apply the Session 23A corrections in place to the nine living documents and clear the
   RQ2 coverage clause.
3. **A07:** resolve the two pre-existing suite failures and record the known nondeterminism bounds;
   re-run under the tracked environment lock.
4. **A08:** add a root `LICENSE` or an explicit “no license granted” notice; complete release
   packaging; render F6–F10 only if separately approved.
5. **Submission review:** accept or revise the Option A C1_nn disclosure and the 14-file license
   inventory; do not present the frozen adjudication as a run-2 adjudication.

## 6. Candidate sign-off

| Criterion | Status |
|---|---|
| Eight candidate deliverables present | Pending final ledger verification |
| Citation markers in candidate manuscript | **0** |
| Citation disposition | **12 verified / 2 retired / 0 unverified** |
| C1_nn canonical count | **9/30** final committed A16 |
| C1_nn original/earlier count disclosed | **10/30**, C1_nn only |
| Adjudication re-run | **No** |
| License release status | **UNRESOLVED** |
| Repository visibility | **PRIVATE** |
| Root LICENSE | **ABSENT** |
| Tests re-run in 23G | **No** |
| Manuscript submission | **NOT CLEARED** |
| Public artifact release | **NOT CLEARED** |

**Recommendation: author review only. Do not submit and do not release.**
