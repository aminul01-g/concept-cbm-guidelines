# Session 23H — Release Gate Register

**Session:** 23H (documentation-only gate reconciliation)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only. No gate was closed, no artifact was released, no visibility change was
made, no experiment, adjudication, test, training, figure, Git mutation, weight-blob access, or
external communication was performed.

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |
| **Repository visibility** | PRIVATE (owner-asserted; not independently probed) |
| **Licensing state** | **UNRESOLVED** |
| **RQ2 disposition** | **`not_identifiable`** (unchanged) |

**A gate is not marked complete because a remediation proposal exists.** Every gate below carries
the evidence that currently holds it open.

---

## 1. Gate-by-gate register

| Gate | Subject | Current status | Evidence supporting the status | Remaining blocker | Next permitted action | Author approval needed? | Blocks manuscript submission? | Blocks public artifact release? |
|---|---|---|---|---|---|---|---|---|
| **A03** | Written DermLIP permission, or an approved exclusion plan | `BLOCKED_PENDING_WRITTEN_RESPONSE` | `paper/session23f_author_permission_request.md:3` "Status: **DRAFT — NOT SENT**"; `:42` "**Sent:** no"; `:43` "**Response received:** no"; `:44` "**Permission claimed:** no". A repository-wide search found no written grant. `paper/session23f_artifact_quarantine_plan.md:4, 56, 65` records a *proposal* and a "retain local-only" decision, with every removal option requiring separate authorisation that has not been given — so there is no approved exclusion plan either. | No written answer from the DermLIP authors; no approved removal plan | The author sends the drafted six-question request, **or** authorises the removal fallback. **Session 23H did not send it and does not offer to.** No legal conclusion is offered and permission is not inferred from a private repository, academic use, a model-card tag, or a successful download | **Yes** | No | **Yes** |
| **A06** | The nine living-document R1–R7 corrections and the RQ2 coverage clause | `OPEN` | `reports/session23a_issue_remediation.md` §5 and `paper/session23d_unresolved_items.md:99-100` enumerate the nine; the R1 clause still renders at 7 locations in 6 of them; `paper/session23g_candidate_claim_matrix.json` U010 status `reported_false` and C044. The correction plan in `paper/session23h_living_document_patch_plan.md` is implementation-ready but **not applied**. | 25 `READY` corrections unapplied; the hash pins (Session 18–22 ledgers) not re-issued; D2 undecided; one row `BLOCKED` by the pin dependency | Apply the corrections under a separate authorisation, in the same pass as the pin re-issue, and re-run the superseded-wording scan. **The frozen bundle is not to be edited in place** | **Yes** (D2, and the pin re-issue) | **Yes** | No |
| **A07** | The two suite failures and the nondeterminism record | `OPEN` | `reports/session23a_execution_report.md:30` and `reports/session23a_hash_ledger.json:106-113` record 788 passed / 2 failed. No raw pytest log exists; the only raw capture is `experiments/prospective_v2/logs/tests.log` (568 passed). The mechanism is verifiable from `scripts/session18_consolidation_verify.py:41` and `tests/test_session20_gate.py:167`. **The A07 action's own premise is false** (F-23H-11): `environment.lock` exists and pins `open-clip-torch==3.3.0` at line 116. | The suite has not been re-run; the current test state is **not revalidated**; no dedicated known-nondeterminism section exists; no hash-seed, thread-count, or deterministic-algorithm pinning exists anywhere | Re-scope A07 (A11), then in a **separately authorised test session** re-run the suite under the tracked lock and add the nondeterminism statement. **Session 23H ran no tests and claims no test PASS** | **Yes** (authorise a test session) | **Yes** | No |
| **A08** | Root `LICENSE`, release packaging, F6–F10 rendering | `OPEN` | No root `LICENSE` exists at HEAD, and no licence file is tracked anywhere. `reports/release_checklist.md:405-414` still carries stale PASS rows, including `:406` "568 tests pass \| **PASS**" and `:413` "No credentials, restricted data, or model weights \| **PASS**". F1–F5 are rendered in `reports/prospective_v2/figures/`; **F6–F10 are not rendered** (no matching files exist). | No LICENSE; stale sign-off rows; F6–F10 not rendered; release packaging incomplete | Add a root LICENSE or an explicit "no license granted" notice; update the checklist with the corrected counts and the correct FAIL/UNRESOLVED status for the model-derived row; render F6–F10 with the captions specified in `paper/session23g_candidate_figure_table_plan.md` (F8 must carry the corrected R1 clause; F9 must carry the R3 identity) — **only if separately approved** | **Yes** | No | **Yes** |
| **A09** | **NEW** — the C1_nn sidecar conflates two estimands | `OPEN` | `paper/session23g_c1nn_consistency_audit.md:31-37` reports the primary-symmetry estimate, CI and n in the same columns as the secondary displacement-matched Holm p-values. Verified in the committed payload: the canonical primary symmetry is 0.0624 / [0.0270, 0.0992] / n 73, while the Holm family member `C1_nn:displacement_matched` is statistic **0.0494**, CI **[0.0146, 0.0853]**, p_raw 0.007, p_holm 0.147. The derived sentence at `:48-50` is a mixed-estimand claim. **The candidate manuscript does not carry the defect** (`:551-553` names the displacement-matched comparison). | The sidecar still mis-describes the payload | Split the table into primary-symmetry and secondary-displacement-matched column groups and rewrite the derived sentence so each inference stays attached to its own estimand. The canonical 9/30 and the historical 10/30 values do not change. Full correction table in `paper/session23h_c1nn_reconciliation.md` §4 | **Yes** (accept the gate) | **Yes** | No |
| **A10** | **NEW** — the R2 correction is declared applied but is absent from the body | `OPEN` | `paper/session23g_candidate_manuscript.md:693` asserts that §7.3/§7.5 "present the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases); 0.0714 is stated only as the composition identity". Verified: `0.0714` occurs only at `:693`, `:701`, `:721`, all inside the correction ledger; §7.3/§7.5 contain no paired 0.0, no `se 0.0`, no `CI [0,0]`, no `p 1.0` and no composition identity. The body reports 0.746429 vs 0.675000 bare at `:461-462`, `:595`, `:615`, `:806`. The claim matrix itself records the treatment as implicit (C014 `manuscript_section: 7.5 (implicit via R2 treatment)`). | The R2 correction is not in the reader-facing results — it is the correction that prevents a reader concluding the agent's bank is worse on concept accuracy | Either insert the Session 23A R2 restatement and identity into §7.5, or correct the §9.2 R2 cell to state the treatment is implicit | **Yes** (D5) | **Yes** | No |
| **A11** | **NEW** — the A07 premise is factually false, and the 788/2 attribution is mis-stated | `OPEN` | `paper/session23e_action_register.md:27` says to "add an environment lock including `open_clip==3.3.0`"; `paper/session23e_publication_readiness_report.md:97` says "no environment lock". Both are false: `environment.lock` exists, is tracked, and pins `open-clip-torch==3.3.0` at line 116. The 788/2 result has no raw pytest log, and the wording "pre-existing from commit 54f2a25" mis-states the cause, which the record states as **created by** `54f2a25` (`reports/session23a_claim_corrections.json:179`) | A07 is mis-scoped, so closing A07 as written would not close the real gap; the attribution wording is wrong wherever it is carried | Re-scope A07 to its three true residual gaps (fix the two HEAD-pin failures; exercise the existing lock in a clean environment for the open_clip tree; add a dedicated known-nondeterminism statement), and correct the attribution wording and the raw-log disclosure | **Yes** | No directly — it makes A07 closable | No |
| **A12** | **NEW** — all Session 23C–23G remediation documents are untracked while stale PASS rows are live on `origin/main` | `OPEN` | All 30 Session 23C, 23D, 23E, 23F and 23G documents are untracked working-tree files; only the four Session 23B files under `paper/` are tracked. `origin/main` still carries `reports/release_checklist.md:406` and `:413` as PASS, `reports/final_independent_audit.md:225` ("20 `.npz` only", against 33 tracked `.npz` at HEAD), and the pre-remediation C033 wording at `paper/session23b_claim_evidence_matrix.json:698`. The corrected inventory, the `UNRESOLVED` release status and the corrected C033 clause exist only in untracked files | No release claim can rest on untracked material; the false PASS rows are the live, pushed state | Commit the Session 23C–23G set, correct the three stale tracked locations, and reword A06's frozen-bundle limb so the register stops instructing a prohibited in-place edit | **Yes** (release) | No | **Yes** |
| **A01** | Citation remediation | `CANDIDATE_APPLIED` with two open defects | 14 references, 12 verified, 2 retired, 0 unverified, 0 `[CITATION NEEDED]` markers — all independently confirmed. The three specific corrections are confirmed applied verbatim. **But** the 12/2/0 disposition is attributed to `reports/citation_verification.json`, which records 11/3 (F-23H-06), and two characterisations exceed the manuscript's own titles-and-abstracts-only boundary (F-23H-07) | Two attribution/characterisation defects in the candidate manuscript | Re-attribute the count; replace or attribute the two characterisations. **No new reference may be added and no external verification performed without separate authorisation** | No | **Yes** (defects) | No |
| **A05** | C1_nn reconciliation | `CANDIDATE_APPLIED` with two open defects | Canonical 9/30 and historical 10/30 both re-derived from the committed payloads; the frozen adjudication's run-1 input confirmed from `src/concept_cbm/adjudication.py:551-552` and `scripts/build_adjudication.py:1143`; Session 23F's `21d444e^` inference confirmed wrong. **But** the sidecar conflates the two estimands (A09) and the adjudication's own run-1 10/30 is disclosed only in the front matter (F-23H-09) | A09 open; one disclosure sentence missing | Close A09 and add the disclosure sentence adjacent to the verdict tables. D1 (dual disclosure, no re-adjudication) is the recommended default | **Yes** (D1) | **Yes** (defects) | No |

---

## 2. Manuscript-submission clearance — kept separate

**Manuscript submission: NOT CLEARED.**

| Blocking item | Why it blocks a manuscript |
|---|---|
| A06 | Nine living documents still carry the superseded R1 clause (7 locations in 6 documents), the R2 and R3 headlines, the R5 test counts, the R6 stability prose and the R7a mislabel. The RQ2 disjunct label is supported by a false comparison. The manuscript is a candidate that claims to supersede this material; the superseding material is not yet correct. |
| A07 | The current test state is not revalidated, and the two known failures have no recorded cause in a form a reviewer can check. |
| A09 | The C1_nn sidecar mis-describes the payload the manuscript reports. |
| A10 | The manuscript's own correction ledger asserts a body correction that is absent. |
| A01 defects | The citation count is attributed to a source that says otherwise, and two characterisations exceed the manuscript's stated evidentiary boundary. |
| F-23H-03 … F-23H-10 | Seven broken cross-references, a self-contradictory CI half-width, an omitted disagreeing sign test, a mis-attributed C2 mechanism, and an undisclosed run-dependence in the δmin count. |

**What does NOT block a manuscript.** A03 does not. The license question is a rights question
about 14 tracked model-derived files; it is not evidence that the scientific manuscript is
invalid, and a manuscript can be scientifically complete while its artifact release is blocked.
Conversely, scientific accuracy grants no redistribution rights.

## 3. Artifact-release clearance — kept separate

**Public artifact release: NOT CLEARED.**

| Blocking item | Why it blocks a release |
|---|---|
| A03 | 14 tracked DermLIP/Derm1M files (3 feature archives, 2 linear-probe checkpoints, 9 card/snapshot files) sit under an unresolved CC BY-NC-ND question, and the derivative question is undecided. No written permission exists; no approved exclusion plan exists. |
| A08 | No root LICENSE. Release packaging is incomplete. F6–F10 are not rendered. The stale sign-off rows would be published as-is. |
| A12 | The corrected inventory, the `UNRESOLVED` status and the corrected C033 clause are untracked, while the false PASS rows are live on `origin/main`. |
| A04 (recorded, not a new gate) | The repository must remain private; `backup/pre-weight-purge` must not be pushed; the 598,516,980-byte weight blob is local-only and must not be redistributed. |

**What does NOT block a release.** A06, A07, A09 and A10 are manuscript-side items. They do not
confer release rights and they do not withhold them.

## 4. Licensing state

**`UNRESOLVED`.** No gate may record otherwise on the current evidence.

- The three DermLIP licence records remain contradictory: YAML `cc-by-nc-4.0`; card body
  `cc-by-nc-nd-4.0`; gated access terms CC BY-NC-ND 4.0 for non-commercial academic research with a
  no-weight-redistribution checkbox. The Derm1M dataset card is a separate CC BY-NC 4.0 track and
  must not be used to interpret DermLIP's NoDerivatives terms.
- The 14-file inventory was **independently re-derived** in Session 23H by directory-scoped
  enumeration of the tracked tree, and all 14 recorded SHA-256 values matched
  `paper/session23f_license_discrepancy_register.md` §3.
- The 598,516,980-byte weight blob is untracked, gitignored at `.gitignore:34`, absent from
  `origin`, and reachable in local history only from the local branch `backup/pre-weight-purge`
  (`18b6fc1`), confirmed by per-ref reachability and a live `git ls-remote`. It was **not opened,
  read, copied, or hashed** in Session 23H.
- **No legal conclusion is offered.** Permission is not inferred from a private repository, from
  academic use, from a model-card tag, or from a successful download.
- Whether the 14 tracked files are "derivatives" under CC BY-NC-ND 4.0 is **UNRESOLVED** and is
  not decidable from the record.

## 5. Gaps the audit found beyond the enumerated gates

Three open gates from the Session 23E register are carried forward so that none is dropped between
sessions: **A01** (citation defects, F-23H-06/07), **A05** (C1_nn defects, A09 + F-23H-09), and
**A04** (visibility and blob retention, recorded and unchanged). Full detail in §1.

## 6. Gate-to-finding crosswalk

Reproduced from `paper/session23h_candidate_audit_report.md` §8.

| Gate | Findings touching it | Evidence that would close it | Owner |
|---|---|---|---|
| A03 | F-23H-13 | A written answer from the DermLIP authors recorded in the repository, **or** an executed removal of every DermLIP-derived tracked file from the public artifact | Author |
| A06 | F-23H-10, F-23H-15 | All 25 `READY` corrections applied and verified, the hash pins re-issued in the same pass, the superseded-wording scan returning zero, and the frozen bundle's digests unchanged. D2 decided | Author (D2) + authorised apply session |
| A07 | F-23H-11, F-23H-12 | An authorised test session that re-runs the suite under `environment.lock` and a dedicated known-nondeterminism statement | Author |
| A08 | F-23H-13 | A root LICENSE or explicit no-license notice; the checklist updated with the corrected counts and the FAIL/UNRESOLVED model-derived status; F6–F10 rendered with the specified captions | Author |
| A09 | F-23H-01 | The sidecar table split into two estimand column groups and the derived sentence rewritten | Author |
| A10 | F-23H-02 | The R2 restatement and identity inserted into §7.5, or the §9.2 R2 cell corrected to match C014 | Author (D5) |
| A11 | F-23H-11, F-23H-12 | A07 re-scoped to remove the environment-lock clause; the attribution wording corrected; the absence of a raw pytest log disclosed | Author |
| A12 | F-23H-13, F-23H-15 | The Session 23C–23G set committed; the three stale tracked locations corrected; A06's frozen-bundle limb reworded | Author |
| A01 | F-23H-06, F-23H-07 | The 12/2/0 count re-attributed; the two unsupported characterisations replaced or attributed | Author |
| A05 | F-23H-01, F-23H-09 | A09 closed and the adjudication's own run-1 10/30 disclosed adjacent to the verdict tables; D1 accepted | Author (D1) |

## 7. Next permitted actions, in order

1. **A09 + A10** — two editorial corrections to the candidate package. No new analysis, no test,
   no experiment. These are the lowest-cost items on the list and they clear two submission
   blockers.
2. **A06** — apply the 25 `READY` corrections and re-issue the hash pins in the same pass, after
   D2 and D5 are decided.
3. **A03** — the author sends the drafted request or authorises the removal fallback. Only the
   author can do this; Session 23H did not send it and offers to.
4. **A07** — a separately authorised test session, after A11 re-scopes it.
5. **A08 + A12** — packaging, licensing, the untracked-set commit, and F6–F10 rendering.

## 8. Checks not performed in Session 23H

No test suite was executed and the current suite state is **not revalidated**. No experiment,
adjudication, training, inference, benchmark, or figure was run; **no adjudication was re-run**.
No model was loaded and no feature, metric, or artifact was recomputed. The restricted DermLIP
weight blob was never opened, read, copied, or hashed. No live licence retrieval and no external
literature query were performed. Repository privacy was not independently probed. No gate was
closed, no artifact was released, no visibility change was made, and no external communication
was sent.
