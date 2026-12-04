# Session 23H — Author Decision Log

**Session:** 23H (documentation-only)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)

> ## Every entry in this log is a RECOMMENDATION, not an approved decision.
> Nothing here has been approved by the author, applied to any artifact, or acted on. Session 23H
> did not send anything, commit anything, publish anything, change visibility, or run a test.
> Where a decision has already been taken elsewhere, that is stated explicitly and attributed.

**Six decisions require author input.** They are ordered by how much they unblock.

| ID | Decision | Recommended default | Unblocks | Status |
|---|---|---|---|---|
| **D1** | C1_nn: dual transparent disclosure, or a provenance-preserving re-adjudication | **Dual disclosure, no re-adjudication** | A05, A09 | **Recommended — not approved** |
| **D2** | A06's frozen-bundle limb and the RQ2 disjunct label | **Defect record + new-namespace re-render; split label in the six living documents** | A06, A12 | **Recommended — not approved** |
| **D3** | A03: send the DermLIP request, or execute the removal fallback | **Send the drafted request; fall back to removal if no answer arrives** | A03, release | **Recommended — not approved** |
| **D4** | A07 re-scoping | **Re-scope to the three true residual gaps; withdraw the environment-lock clause** | A07, A11 | **Recommended — not approved** |
| **D5** | R2 realisation: add the body paragraph, or correct the ledger cell | **Add the body paragraph** | A10 | **Recommended — not approved** |
| **D6** | Promoting the untracked Session 23C–23G documents | **Commit the set in a separately authorised commit session, before any release** | A12 | **Recommended — not approved** |

---

## D1 — C1_nn: dual disclosure or re-adjudication

**Question.** The final committed A16 execution leaves **9/30** Holm-significant secondary
comparisons; the original run and the three earlier A16 executions leave **10/30**; the frozen
adjudication encodes run 1 and was not re-run. Should the manuscript report both counts with the
adjudication labelled historical (no re-adjudication), or should a separately authorised,
provenance-preserving re-adjudication be performed before submission?

**Recommended default: dual disclosure, no re-adjudication.**

**Evidence.**

- Canonical 9/30 re-derived in Session 23H from `reports/prospective_v2/interventions/faithfulness_v2.json`
  at `21d444e`: 9 significant entries of 30; `C1_nn:displacement_matched` p_holm 0.147.
- Historical 10/30 re-derived from `reports/interventions_v2/faithfulness_v2.json` and from
  `174e0b0`, `12d68c8`, `bca0ca3`: 10 of 30 each, C1_nn p_holm 0.024 (0.0 under the earlier
  p-value writer at `174e0b0`).
- The frozen adjudication consumed run 1: `src/concept_cbm/adjudication.py:551-552` hardcodes
  `experiments/interventions_v2/manifest.json` and `reports/interventions_v2/faithfulness_v2.csv`;
  `scripts/build_adjudication.py:1143` overrides only the CSV; H3 and the Holm summary read
  `inputs["v2_manifest"]`. `reports/adjudication_v2/` contains only the run-1 bundle.
- The H3 core result is identical in the canonical payload and in the frozen adjudication:
  0.2816, CI [0.1622, 0.4042], n 55/80, 10/10, 1/10.
- The candidate manuscript already reports both counts correctly and names the "displacement-matched
  comparison" explicitly (`:551-553`). **The estimand conflation is confined to the Session 23G
  sidecar**, not the manuscript.

**Consequence of the recommended default.** Four conditions must hold, all achievable by editing
the candidate package: (1) the sidecar table is split into two estimand column groups (gate A09);
(2) the adjudication's own 10/30 is disclosed adjacent to the verdict tables and in §11.5
(finding F-23H-09); (3) `reports/adjudication_v2/` is labelled the historical run-1 artifact
wherever it is cited as a source of a verdict; (4) no document states that the adjudication was
re-run.

**Consequence of the alternative.** A re-adjudication would have to re-point the *manifest* input,
not merely the CSV, into a **new namespace**, leaving `reports/adjudication_v2/` byte-identical
and cross-labelled as superseded — the pattern described at
`paper/session23f_p0_remediation_report.md:67`. It creates a new analysis artifact, requires
separate authorisation, and is not performed or proposed as performed in Session 23H. It would be
required if the venue expects the adjudication artifact and the reported count to agree, or if the
author prefers one authoritative artifact over dual disclosure.

**Evidence that must not be weakened either way.** Presenting the canonical 9/30 as a stable
result, or presenting the frozen run-1 adjudication as a run-2 adjudication, is contradicted by the
record.

---

## D2 — A06's frozen-bundle limb, and the RQ2 disjunct label

**Question.** A06 asks for the R1–R7 corrections to be applied in place to the nine living
documents **and** for the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause to be corrected.
The frozen clause is `reports/adjudication_v2/rq_verdicts.json:65`, and the governing rule says
frozen artifacts are preserved byte-identically and their defects recorded, not rewritten. How
should A06 be reconciled with the rule, and what should the RQ2 coverage disjunct be labelled?

**Recommended default: defect record plus new-namespace re-render; split label in the six living
documents; RQ2 stays `not_identifiable`.**

**Evidence.**

- The rule: `reports/session23a_claim_corrections.json:8` ("Frozen artifacts … are preserved
  byte-identically; defects inside them are recorded, not rewritten"), reinforced at `:9`, `:29`,
  `reports/session23a_issue_remediation.md:108`, and `paper/session23d_unresolved_items.md:15-17`.
  The A06 wording at `paper/session23e_action_register.md:26` contradicts it.
- The RQ2 verdict rests on two grounds that are **not** the redundancy clause: the three-factor
  confound and the empty C2 committed bank
  (`reports/adjudication_v2/rq_verdicts.json:35`; `reports/rq_adjudication.md:85-99`).
  `reports/session23a_claim_corrections.json:40` states: "The H2 primary verdict
  (not_identifiable) does not rest on the clause."
- The false clause is a **redundancy** comparison: C3 = 0.1338 > C1 = 0.1095. The coverage half
  (2/7 → 3/7) is arithmetically correct. Coverage ≡ `bank_size/7` identically, so the coverage
  shift is a one-concept bank-size difference and not a curation-quality measure.
- No preregistered threshold for "materially increasing redundancy" exists anywhere in `configs/`,
  `reports/`, `src/`, or `scripts/`. The nearest preregistered quantities (R3 = 0.90, observed
  maximum 0.255) are both far above 0.1338 and neither is an H2 decision threshold.

**Consequence of the recommended default.**

1. `reports/adjudication_v2/*` is **not edited**. The frozen digests
   (`h2_analysis.json` = `ca857d1f…`, `rq_verdicts.json` = `469e0f34…`) must be unchanged after
   the session.
2. The defect is recorded in a new non-frozen artifact, quoting the false clause, the corrected
   clause, the corrected label, and the statement that the RQ2 disposition is unchanged and why.
3. If a truthful rendering is required, the generator — already fixed at
   `scripts/build_adjudication.py:257-286` — re-renders into a **new namespace**, with the old
   artifact left intact and cross-labelled as superseded.
4. The six living documents receive the R1 `new_clause` verbatim, the R3 identity, and the split
   disjunct label:

   > coverage gain supported on distinct banks; the "without materially increasing redundancy" half
   > is not established (no preregistered threshold for "materially"; the observed rise is 0.0334 →
   > 0.1338, above the full bank's 0.1095)

5. A06's second limb is reworded so the register stops instructing a prohibited action.

**Why the split and not a wholesale downgrade.** The coverage gain is measured and real; downgrading
it wholesale would overstate the loss. Why not leave the label alone: as written it asserts a
redundancy half that a false comparison was supporting, and the record offers no threshold against
which a corrected rise could be judged. The split label states what was measured, states what was
not established, and asserts nothing the evidence does not carry. It does **not** claim the rise
is immaterial.

**What is explicitly not proposed.** No change to the RQ2 verdict string. It is `not_identifiable`
and it stays `not_identifiable`. No concept-bank size or coverage figure is presented as evidence
of curation quality.

---

## D3 — A03: the DermLIP request or the removal fallback

**Question.** 14 tracked DermLIP/Derm1M files sit under an unresolved CC BY-NC-ND question. The
six-question request is drafted but unsent. Does the author send it, or execute the removal
fallback?

**Recommended default: send the drafted request; fall back to removal if no answer arrives.**

**Evidence.**

- `paper/session23f_author_permission_request.md:3` "Status: **DRAFT — NOT SENT**"; `:42` "**Sent:**
  no"; `:43` "**Response received:** no"; `:44` "**Permission claimed:** no". A repository-wide
  search for a written grant found only requests, status markers, and a contact address.
- The draft's own instruction at `:47`: "**Do not:** send automatically, represent the draft as an
  approval, or describe the study as license-cleared."
- No approved exclusion plan exists. `paper/session23f_artifact_quarantine_plan.md:4` records the
  status as complete *for the 23F recording scope* and explicitly defers the purge decision; `:56`
  is a retention decision ("retain local-only. Do not purge. Do not push"); `:65` lists all four
  future options as requiring separate explicit authorisation that has not been given.
- The weight blob is untracked, gitignored at `.gitignore:34`, absent from `origin`, and reachable
  in local history only from the local branch `backup/pre-weight-purge` (`18b6fc1`) — confirmed by
  per-ref reachability and a live `git ls-remote`.

**Consequence of the recommended default.** The request is sent by the author (Session 23H did
not send it and does not offer to). The licensing state remains **`UNRESOLVED`** until a written
answer is recorded, or until the removal fallback is executed and recorded. Permission is not
inferred from a private repository, from academic use, from a model-card tag, or from a successful
download. No legal conclusion is offered by Session 23H or by this log.

**Sequencing.** D3 gates artifact release only. It does not gate the manuscript.

---

## D4 — A07 re-scoping

**Question.** A07 says to "fix the two failing tests … and add an environment lock including
`open_clip==3.3.0`". The lock already exists. What should A07 actually require?

**Recommended default: re-scope A07 to its three true residual gaps and withdraw the
environment-lock clause.**

**Evidence.**

- `environment.lock` exists, is tracked, and pins `open-clip-torch==3.3.0` at **line 116**; the
  dependency tree was added by commit `54f2a25` itself. The 134-pin count is enforced by
  `scripts/session22_audit_verify.py`.
- The two failing tests are identified with a verifiable mechanism:
  `scripts/session18_consolidation_verify.py:41` pins `EXPECTED_HEAD = 21d444e…`, whose parent
  commit *is* `54f2a25`; and `tests/test_session20_gate.py:167` requires the Session-20 additions
  to appear in `git status` as untracked, which `git show --name-status 54f2a25` shows they no
  longer do. Both would now report `HEAD=3eefeed…`.
- The 788-passed / 2-failed result has **no raw pytest log**. The only raw capture is
  `experiments/prospective_v2/logs/tests.log` (568 passed, last committed in `21d444e`). No test
  run is recorded at `54f2a25`.
- The wording "pre-existing from commit 54f2a25" mis-states the cause. The record says the
  failures were **created by** `54f2a25`
  (`reports/session23a_claim_corrections.json:179`); "pre-existing" in this corpus means
  pre-existing *relative to Session 23A's own changes*.
- There is **no** dedicated known-nondeterminism section anywhere, and **no** `PYTHONHASHSEED`,
  thread-count, `torch.use_deterministic_algorithms`, `--runslow`, or flaky-test handling in the
  repository. The nondeterminism record is empirical (measured differing-field counts) and
  qualitative, not configurational.

**The three true residual gaps:**

1. Fix the two HEAD-pin test failures.
2. Exercise the existing lock in a clean environment for the open_clip tree, and correct the now
   outdated `reports/session22_final_robustness_reproducibility_audit.md:73-75` claim that the
   committed lock predates it.
3. Add a dedicated known-nondeterminism statement.

**Consequence.** A07 cannot be closed until a **separately authorised test session** runs the
suite. Session 23H ran no tests, claims no test PASS, and states that the current suite state is
**not revalidated**. Re-scoping A07 does not require an experiment and needs no new authorisation
beyond the author's agreement to the wording.

---

## D5 — R2 realisation: body paragraph or ledger cell

**Question.** The candidate manuscript's §9.2 ledger asserts that §7.3/§7.5 already carry the R2
composition-artifact correction. They do not. Should the body be changed, or the ledger cell?

**Recommended default: add the body paragraph, and leave the ledger cell as it is.**

**Evidence.**

- `paper/session23g_candidate_manuscript.md:693` asserts the paired difference is "exactly 0.0
  (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases)" and that "0.0714 is stated
  only as the composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750)". Verified: `0.0714`
  occurs only at `:693`, `:701`, `:721`, all inside the correction ledger. §7.3 and §7.5 contain no
  paired 0.0, no `se 0.0`, no `CI [0,0]`, no `p 1.0` and no composition identity. The body reports
  0.746429 vs 0.675000 bare at `:461-462`, `:595`, `:615`, `:806`.
- The claim matrix already records the treatment as implicit
  (C014 `manuscript_section: 7.5 (implicit via R2 treatment)`), so the manuscript ledger
  contradicts the matrix as well as the body.
- The authoritative source is `reports/session23a_claim_corrections.json` R2, whose
  `restatement` and `identity` are re-derived from the frozen checkpoints and feature caches and
  whose `r2_shared_concept_identity` check passed.

**Proposed body text (verbatim from the Session 23A R2 `restatement`):**

> On the three concepts the guideline and full banks share, the fitted heads are identical and the
> paired concept-accuracy difference is exactly 0.0 (se 0.0, CI [0.0, 0.0], p = 1.0). The recorded
> 0.0714 is the difference between C1's seven-concept macro (0.7464) and C3's three-concept macro
> (0.6750); identically, 0.0714 = (4/7) x (0.8000 - 0.6750), where 0.8000 is the mean accuracy of
> the four concepts guideline pruning removed and 0.6750 that of the three retained. Pruning
> removed the four highest-accuracy concepts, so the macro drop is mechanically guaranteed.

**Why the body rather than the ledger.** R2 exists specifically to stop a reader concluding that
the agent's bank is worse on concept accuracy. The body currently presents the two macro
accuracies side by side with no explanation, so the correction is absent from the only place a
reader looks. Correcting the ledger instead would make the ledger true and leave the reader with
the same false impression. The proposed text introduces no new measurement: it is the Session 23A
re-derivation, already recorded, with its verifier check already passing.

**Note.** This is the *manuscript* realisation. The *living-document* realisation of R2 — the
`reports/final_research_verdict.md` and `reports/final_research_report.md` restatements — is part
of A06 and is in `paper/session23h_living_document_patch_plan.md` rows 8–10.

---

## D6 — Promoting the untracked Session 23C–23G documents

**Question.** All 30 Session 23C–23G remediation documents are untracked, while the stale PASS rows
and the pre-remediation C033 wording are live on `origin/main`. Should the remediation set be
committed, and when?

**Recommended default: commit the set in a separately authorised commit session, before any
release. Do not commit it as part of any A06 apply pass, and do not commit it inside Session 23H.**

**Evidence.**

- `git ls-files` shows only four tracked files under `paper/`, all of them the pre-remediation
  Session 23B generation. The corrected 14-file inventory, the `UNRESOLVED` release status, the
  corrected C033 clause, and every A01–A08 status exist only in untracked files.
- The tracked, pushed state still carries `reports/release_checklist.md:406` ("568 tests pass \|
  **PASS**"), `:413` ("No credentials, restricted data, or model weights \| **PASS**"),
  `reports/final_independent_audit.md:225` ("20 `.npz` only", against 33 tracked `.npz` at HEAD),
  and `paper/session23b_claim_evidence_matrix.json:698` (the pre-remediation C033 wording).
- The false "redistributes neither weights nor derivatives" statements are mostly untracked, so
  their exposure is lower. The false PASS rows are not.

**Consequence.** A release that ships the tracked state without the remediation set would publish
the stale PASS rows as current. Committing the set first — and correcting the three stale tracked
locations in the same pass — is the minimum required for any release claim to rest on the audit
record.

**Why not in Session 23H.** Session 23H's authorisation explicitly prohibits commit, tag, push,
and Git history mutation, and requires that all changes be new documentation-only files. A commit
requires a separate authorisation. **No commit was made and none is proposed as made.**

**Sequencing.** D6 should follow the A09 and A10 corrections, so that the committed set contains
the corrected sidecar and manuscript rather than the uncorrected versions.

---

## 7. What was NOT decided here, and why

| Item | Why it is not a decision for this log |
|---|---|
| Whether the study's central negative result is correct | Not a judgement for the author to make; the audit re-verified the supporting artifacts and found no defect. |
| Whether the H3 confirmation stands | Re-verified against the canonical payload and the frozen adjudication; identical in both. |
| Whether the RQ2 disposition should change | It must not. The evidence does not support a different conclusion, and the decision has already been taken correctly. |
| Whether the 14 tracked files are CC BY-NC-ND "derivatives" | A legal question. No legal conclusion is offered, and none should be recorded in a research session. It remains UNRESOLVED pending D3. |
| Whether the repository should be made public | No visibility change is authorised, and D3 plus A08 and A12 must close first. |
| Whether the paper should be submitted | Every applicable publication gate is not demonstrably satisfied, so submission clearance is NOT GRANTED. |

## 8. Checks not performed in Session 23H

No test suite was executed and the current suite state is **not revalidated**. No experiment,
adjudication, training, inference, benchmark, or figure was run; **no adjudication was re-run**. No
model was loaded and no feature, metric, or artifact was recomputed. The restricted DermLIP weight
blob was never opened, read, copied, or hashed. No live licence retrieval and no external
literature query were performed. No external communication was sent, no permission was requested,
and no commit, tag, push, reset, or visibility change was made. Nothing in this log has been
approved or applied.
