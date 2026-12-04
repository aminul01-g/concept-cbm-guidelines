# Session 23J — A06 Apply Scope

**Session:** 23J (decision preparation only)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only. **Nothing was applied. No living document, predecessor, frozen
artifact, hash pin, ledger, or script was edited. No test, experiment, training, inference,
adjudication, benchmark, figure generation, or held-out-label read occurred. No external
communication was sent. No Git history was mutated.**

| Decision | Status |
|---|---|
| **A06** | **OPEN** — scope reconciled below; **not applied** |
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |

> **This is an inventory, not a work order.** Every entry states the exact target path, the
> intended change, the evidence source, the dependency, and the validation required. Nothing
> here has been authorised. Two author decisions (D2, D7) must be made, and a separate apply
> session must be authorised, before any entry below is executed.

**Sources reconciled:** `paper/session23h_living_document_patch_plan.md` (the A06 plan),
`paper/session23h_release_gate_register.md` (the gate register),
`paper/session23h_author_decision_log.md` (D1-D6),
`paper/session23i_consistency_checklist.md` (F-23I-01),
`reports/session23i_execution_report.md` (the A09/A10 outcome and the remaining blockers),
`reports/session23a_claim_corrections.json` (R1-R7, the governing provenance rule),
`reports/session23a_issue_remediation.md`, `paper/session23e_action_register.md` (A06 as
written).

---

## 1. Scope and authorisation boundary

**What the A06 apply pass would do, if authorised:** correct the nine living documents in place
from the Session 23A R1-R7 record; re-issue the affected Session 18-22 hash pins in the same
pass; add the F-23H-09 run-1 disclosure adjacent to the verdict tables; reconcile C014's
`permitted_wording` with the artifact per D7; and, per D2, record the frozen RQ2 clause as a
known defect and apply the split disjunct label in the six living documents.

**What the A06 apply pass would not do, under any option recorded in the decision packet:**

- Edit `reports/adjudication_v2/*` or `reports/adjudication/*` in place.
- Re-run the adjudication.
- Run the test suite, or any experiment, training, inference, benchmark, or figure generation.
- Commit, tag, push, or mutate Git history.
- Change repository visibility, publish artifacts, or send external communications.
- Read held-out labels or open the restricted DermLIP weight blob.
- Offer any legal conclusion about the unresolved CC BY-NC-ND question.

---

## 2. Mutability classes used in this inventory

| Code | Class | Meaning |
|---|---|---|
| **[DOC]** | Documentation correctable in place | A tracked or untracked living document whose text may be edited, subject to its own pin dependencies |
| **[FROZEN]** | Frozen scientific artifact, immutable | Byte-identical preservation is mandatory; the defect is recorded, never rewritten |
| **[PIN]** | Hash pin to be recomputed after the authorised change | A ledger entry, `ENTRY_HASHES` map, or test constant that must be re-issued in the same pass or the tree is left inconsistent |
| **[TEST]** | Needs a separately authorised test session | Cannot be closed by an editing pass |
| **[ANALYSIS]** | Needs a separately authorised new analysis artifact | Creates a new artifact; a re-render or re-adjudication |
| **[DEC]** | Needs an author decision | Cannot proceed on a recommendation |
| **[AUTH]** | Needs a separate session authorisation | e.g. a commit session, or a session that may edit predecessors |

---

## 3. The nine living documents — the target set and its pre-apply baseline

Derived from `reports/session23a_issue_remediation.md` §5 (rows marked deferred), corroborated by
`paper/session23d_unresolved_items.md:99-100` and
`paper/session23g_candidate_claim_matrix.json` (U010, C044). The union of the deferred R1-R7
prose is exactly nine. R1's clause renders in six of them, at seven locations.

The digests below are the **pre-apply baseline** recorded in
`reports/session23h_hash_ledger.json` -> `a06_living_documents`, and were **re-verified
unchanged in Session 23J** (all nine match the on-disk files).

| # | Path | Pre-apply SHA-256 | R-corrections | Hash-pinned? | Class |
|---|---|---|---|---|---|
| 1 | `reports/hypothesis_adjudication.md` | `d8563aeda6aed88d74dcfefb49197c03a33c68c0565bccaf42b40bc993fd6057` | R1 | No | [DOC] |
| 2 | `reports/rq_adjudication.md` | `9aa5542943fbe84a0883123ed2fed0fbad335e0a874f3ba93d5fa645de0cd619` | R1 | No | [DOC] |
| 3 | `reports/final_proposal_compliance_matrix.md` | `440bab3b45b294a4775ff61458fe1882b69c2ebc801f0b5540237ed472cd2398` | R1 x2, R7a x2 | No | [DOC] |
| 4 | `reports/final_research_report.md` | `26ed3524c919207480e160b842c260f764e8772f4a8d9f1e9bc73612f3e059f3` | R1, R2, R3, R6 | No | [DOC] |
| 5 | `reports/final_research_verdict.md` | `35049392653df54dedf1ebcb111f58da8da060d9a14ef2a61a8d94ded3d33c55` | R1, R2 x2, R3, R5 | **YES** — §6 | [DOC] + [PIN] |
| 6 | `reports/deviation_and_limitation_register.md` | `d54437366fb2a83222813c7d3c098a4c7ca7c1c2e4b856fccd9ef59ea78a5b68` | R1, R4 x2 | No | [DOC] |
| 7 | `reports/protocol_deviation_register.md` | `f6ed1f00cc360a623d5c150d7e0713b4fd86238687ec707b7ec16ccc3721863e` | R6 | No | [DOC] |
| 8 | `reports/release_checklist.md` | `3de932f6d30351d5ebcb1cfed218d5fa2a82e0a077d8eca2c351cc9bb1702e7b` | R4, R5 x5 | No (but tracked) | [DOC] |
| 9 | `reports/prospective_experiment_report.md` | `c1ffa4c91fc882882bed95a5cf0a0f572fe988914565bd997bd2bb87fd9fefe2` | R6 | No (but tracked) | [DOC] |

**Not in the nine.** `reports/dataset_audit.md` carries a separately recorded drift and is not an
R1-R7 carrier. `reports/adjudication/` (the superseded mirror) and `reports/adjudication_v2/*`
are frozen.

**Arithmetic check on the plan's carrier counts:** R1 carriers 6; R2 carriers 2; R3 carriers 2;
R4 carriers 2; R5 carriers 2; R6 carriers 3; R7a carriers 1. Union = 9.

---

## 4. Inventory A — the 21 `READY` rows (mechanically applicable)

Each row is the Session 23H mapping-table row, restated with its evidence, change, dependency
and validation. **Row numbering follows `paper/session23h_living_document_patch_plan.md` §4.**

### 4.1 R1 — the false redundancy clause (7 locations in 6 documents)

The false clause reads "Both are below the full seven-concept bank's 0.1095" (or its
variants). It is false: C3 = 0.1338 > C1 = 0.1095.

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 1 | `reports/hypothesis_adjudication.md:141-142` | "Redundancy rises (0.033 -> 0.134) but stays below the full checklist's 0.110 on the mean. H2's coverage disjunct is **supported** on banks that genuinely differ." | `reports/adjudication_v2/h2_analysis.json` -> `B3_coverage_redundancy.rows` (C3 0.1338 > C1 0.1095); R1 `new_clause` | Replace the "stays below" clause with R1 `new_clause`; apply the split disjunct label | [DOC] | READY | **D2-b** for the label part | find-count == 1 before, 0 after; new clause == 1; "below the full" absent |
| 2 | `reports/rq_adjudication.md:69` | "mean \|r\| 0.033 -> 0.134, below the full bank's 0.110" | same | Replace the redundancy cell; keep the "measured, not decisive" status | [DOC] | READY | D2-b (label only, if applied here) | same replace-and-verify |
| 3 | `reports/final_proposal_compliance_matrix.md:194` | "...while mean absolute redundancy rises from 0.0334 to 0.1338 — **both below the full seven-concept bank's 0.1095**." | same | R1 `new_clause` + the R3 identity; apply the split disjunct label | [DOC] | READY | D2-b | same; also assert the disjunct label no longer reads "supported" for the redundancy half |
| 4 | `reports/final_proposal_compliance_matrix.md:265` | "...redundancy 0.0334 -> 0.1338, below the full bank's 0.1095)." | same | Same replacement (second occurrence, same file) | [DOC] | READY | D2-b | same |
| 5 | `reports/final_research_report.md:315-316` | "...with mean absolute redundancy rising from 0.0334 to 0.1338 — more redundant than the unconstrained bank, less redundant than the complete checklist (0.1095)." | same | Replace with the corrected ordering: more redundant than **both** the unconstrained bank and the complete checklist | [DOC] | READY | none | same |
| 7 | `reports/deviation_and_limitation_register.md:135` | "redundancy 0.0334 -> 0.1338, below the full seven-concept bank's 0.1095." | same | Replace with the corrected ordering | [DOC] | READY | none | same |

### 4.2 R2 — the "worse by 0.0714" headline (2 documents, 3 locations)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 10 | `reports/final_research_report.md:252` | "\| **Concept accuracy** \| **0.7464** \| **0.6750** \| **-0.0714** \|" | R2 `identity` | Replace the delta cell with the paired-0.0 reading plus the composition identity | [DOC] | READY | **D7** (the R2 restatement text it consumes) | old string == 1 before, 0 after |
| 8 | `reports/final_research_verdict.md:85` | "\| Concept accuracy \| **0.6750** (3 concepts) \| Fixed bank (C1): **0.7464** (7 concepts) \| **Agent worse by 0.0714** \|" | R2 `restatement` + `identity` | Replace "**Agent worse by 0.0714**" with the paired-0.0 reading and the composition identity | [DOC] + [PIN] | **BLOCKED** | pin re-issue (§6) | old string == 1 before, 0 after |
| 9 | `reports/final_research_verdict.md:97-99` | "These are measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7 criteria." | R2 `restatement` | Replace with the R2 restatement, which states that the paired difference is exactly 0.0 and the 0.0714 is a composition fact | [DOC] + [PIN] | **BLOCKED** | pin re-issue (§6); **D7** (the restatement text) | old sentence == 1 before, 0 after. **See §11: this row's `find` string must be re-derived before use.** |

### 4.3 R3 — the coverage identity (2 documents)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 12 | `reports/final_research_report.md:253` | "\| **Guideline coverage** \| **1.000** (7/7) \| **0.429** (3/7) \| **-0.571** \|" | R3 `statement`; `coverage_by_bank` | Replace with the R3 identity (0.571 = 4/7 = the bank-size deficit) | [DOC] | READY | none | same |
| 11 | `reports/final_research_verdict.md:86` | "\| Guideline coverage \| **0.429** (3/7) \| Fixed bank (C1): **1.000** (7/7) \| **Agent worse by 0.571** \|" | R3 `statement` | Replace with the R3 identity | [DOC] + [PIN] | **BLOCKED** | pin re-issue (§6) | same |

### 4.4 R4 — the status-table regeneration closure (3 documents)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 13 | `reports/deviation_and_limitation_register.md:480-481` | PD-47 **Status** "RESOLVED (table corrected; generator needs the same fix)" | R4 `generator_change`; `r4_regeneration_preserves_correction` | Update the PD-47 status line to record that the generator is patched and the committed table is reproducible by it | [DOC] | READY | none | old status string == 1 before, 0 after; re-render `reports/experiment_status_table.md` and confirm §1/§6 byte-stable. **See §11: `find` string must be re-derived.** |
| 14 | `reports/deviation_and_limitation_register.md:549` | PD-47 summary row: "The generator behind `experiment_status_table.md` §1 still writes the **old, wrong** objective numbering; only the rendered file was corrected." | same | Replace with the closed state | [DOC] | READY | none | same |
| 15 | `reports/release_checklist.md:418` | "\| Corrections survive regeneration \| **FAIL** — B4 \|" | same | Change to **PASS** with the B4 closure note, once the re-render is confirmed byte-stable | [DOC] | READY | re-render confirmation | re-render the status table; assert §1/§6 byte-stability; then update the row |

### 4.5 R5 — the test-count drift (5 locations in 2 documents)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 16 | `reports/release_checklist.md:66` | "**After B1-B4: re-run `pytest tests/ -q` and confirm 568 passed.**" | R5 `statement` | Replace 568 with the recorded count set | [DOC] | READY | none | old string == 1 before, 0 after |
| 17 | `reports/release_checklist.md:269` | "# expect: **568 passed**" | R5 `statement` | Same | [DOC] | READY | none | same. **See §11: `find` string must be re-derived.** |
| 18 | `reports/release_checklist.md:355` | "*Verify:* **568 passed**." | R5 `statement` | Same | [DOC] | READY | none | same |
| 19 | `reports/release_checklist.md:405-406` | "\| 15/15 stages reproduce from an isolated tree \| **PASS** \|\n\| 568 tests pass \| **PASS** \|" | R5 `statement` | Replace the count row. The "568 tests pass \| PASS" row **must not** be carried forward as PASS without a current run: the recorded state is 788 passed / 2 failed, which is not a PASS | [DOC] | READY | none | old row == 1 before, 0 after |
| 20 | `reports/final_research_verdict.md:16` | "All seven objectives were built. All 15 pipeline stages succeeded. **568 tests pass.** A clean-environment reproduction matches 7 of 7 checkpoints…" | R5 `statement` | Replace with the recorded count set and the 2-failure statement | [DOC] + [PIN] | **BLOCKED** | pin re-issue (§6) | same |

### 4.6 R6 — the S-f pairing (3 documents)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 21 | `reports/prospective_experiment_report.md:106` | "**What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both.**" | R6 `withdrawal`; `reports/session23a_sensitivity_grouped_aligned.json` | Replace with the withdrawal text; both alignments span zero, so the conclusion is unchanged | [DOC] | READY | none | old string == 1 before, 0 after. **See §11: `find` string must be re-derived.** |
| 22 | `reports/protocol_deviation_register.md:606-607` | "**What is stable is the *contrast*: `C3 − C0` = −0.0304 [−0.0650, +0.0043] out of fold** against −0.0477 [−0.1190, +0.0107] on the primary split." | R6 `withdrawal`; the aligned sidecar | Replace the shipped mis-aligned value with the aligned value **+0.0228 [−0.0081, +0.0546]** and withdraw the stability claim | [DOC] | READY | none | old value string == 1 before, 0 after; aligned value == 1. **See §11: `find` string must be re-derived.** |
| 23 | `reports/final_research_report.md:385-387` | "**Prefix-grouped 5-fold (S-f, mandatory).** Pooled out-of-fold AUROC `C0` 0.7682, `C3` 0.7907, `C3 − C0` = −0.0304, CI [−0.0650, +0.0043]." | same | Replace the paired contrast with the aligned value; keep the pooled AUROCs (identical in both artifacts) | [DOC] | READY | none | same |

### 4.7 R7a — the SE/SD mislabel (1 document, 2 locations)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 24 | `reports/final_proposal_compliance_matrix.md:207` | "C3 = **+0.2816**, 95% CI **[+0.1622, +0.4042]**, **SE 0.449**, **n = 55**" | `reports/prospective_v2/interventions/faithfulness_v2.csv`; `r7a_se_fields_are_per_case_sd` | Replace "SE 0.449" with "per-case SD 0.449, SE of the mean ~ 0.0605" | [DOC] | READY | none | "SE 0.449" == 0 after (2 before) |
| 25 | `reports/final_proposal_compliance_matrix.md:279` | same | same | Same replacement (second occurrence) | [DOC] | READY | none | same (one patch, expected occurrences 2) |

### 4.8 Row 26 — the PD-57 / PD-58 registration

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 26 | `reports/deviation_and_limitation_register.md` (new PD rows after PD-56) | PD-57 and PD-58 are proposed in `reports/session23a_claim_corrections.json` -> `new_pd_entries_proposed` but are not registered (the register currently runs PD-01..PD-56) | `reports/session23a_claim_corrections.json` | Register PD-57 (S-f pairing) and PD-58 (R2 composition headline) | [DOC] | READY | none | assert PD-56 is the last existing PD row; assert PD-57 and PD-58 exist exactly once each |

### 4.9 Rows 27-28 — the two `NEEDS_AUTHOR_DECISION` rows (D2)

| Row | Target | Current conflicting wording | Evidence | Required change | Class | Status | Dependency | Validation |
|---|---|---|---|---|---|---|---|---|
| 27 | `reports/adjudication_v2/rq_verdicts.json:63-66` (plus `h2_analysis.json:164`, `hypothesis_verdicts.json:177`, and the `reports/adjudication/` mirror) | "Both are below the full seven-concept bank's 0.1095, so the guideline bank is more redundant than the unconstrained one but less than the complete checklist." | Frozen bundle; `h2_analysis.json` sha256 `ca857d1f…` / `rq_verdicts.json` `469e0f34…` | **DO NOT EDIT.** Record the defect in a new non-frozen artifact; re-render the corrected clause into a new namespace only under a separate authorisation | **[FROZEN]** + [ANALYSIS] | **D2-a** | D2-a decision | assert the frozen files' sha256 values are unchanged after the session |
| 28 | Six living documents (rows 1-5 and 7 above) | `"finding": "supported"` on `coverage_disjunct_on_distinct_banks` | No preregistered threshold for "materially increasing redundancy" exists anywhere in `configs/`, `reports/`, `src/`, `scripts/` | Apply the split label (see the decision packet §3.5) | [DOC] | **D2-b** | D2-b decision | assert the string "supported" no longer appears as the disjunct label; assert the RQ2 verdict "not_identifiable" is unchanged in every file |

---

## 5. Tally reconciliation — a discrepancy in the 23H plan

`paper/session23h_living_document_patch_plan.md:123` states:

> **Tally:** 25 rows `READY`; 1 row `BLOCKED` (hash-pin dependency, §7); 2 rows
> `NEEDS_AUTHOR_DECISION` (frozen-bundle limb and disjunct label). No row is `NOT_APPLICABLE`.

**The table's own per-row status labels do not produce that split.** Reading the 28 rows
directly:

| Status | Rows | Count |
|---|---|---:|
| `READY` | 1, 2, 3, 4, 5, 7, 10, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26 | **21** |
| `BLOCKED` (hash-pinned) | 6, 8, 9, 11, 20 | **5** |
| `NEEDS_AUTHOR_DECISION` | 27, 28 | **2** |
| | **Total** | **28** |

The total (28) matches the stated tally, but the READY/BLOCKED split does not: the table says
**21 READY + 5 BLOCKED**, the tally line says **25 READY + 1 BLOCKED**. The five hash-pinned
rows are 6, 8, 9, 11 and 20, all of which target `reports/final_research_verdict.md`.

**Consequence.** The work content is unchanged — 26 mechanically applicable rows either way —
but the phrase "the 25 `READY` corrections" overstates the immediately-applicable set by four and
understates the hash-gated set by four. It propagated into
`paper/session23h_release_gate_register.md:27`, `:104` and `:119`,
`reports/session23i_execution_report.md` §12 and §13, and
`paper/session23i_consistency_checklist.md:59`. **Session 23J did not edit any of those
predecessors**; the discrepancy is recorded here for the author to correct in whichever session
holds the authorisation to edit them.

---

## 6. Inventory B — the Session 18-22 hash-pin re-issue

`reports/final_research_verdict.md` (living document #5) is byte-pinned by name and digest in
four ledgers and asserted by two test modules. Applying rows 6, 8, 9, 11 and 20 changes its
bytes, so **A06 cannot be closed by editing the nine documents alone**.

| Assertion site | What it asserts | Class | Action |
|---|---|---|---|
| `tests/test_session19_audit.py:157-162` | for every entry in `living_documents_as_found`, `sha256(file) == entry["sha256"]` | [PIN] | re-issue the Session-19 ledger entry |
| `tests/test_session20_gate.py:200-205` | same assertion, over the same ledger shape | [PIN] | re-issue the Session-20 ledger entry |
| `scripts/session19_audit_verify.py:332-336` | `living_ok` check over the Session-19 ledger | [PIN] | re-issue the Session-19 ledger entry |
| `scripts/session20_gate_verify.py:381-385` | `living_ok` check over the Session-20 ledger | [PIN] | re-issue the Session-20 ledger entry |
| `scripts/session22_audit_verify.py` `ENTRY_HASHES` | `reports/final_research_verdict.md` -> `35049392653df54dedf1ebcb111f58da8da060d9a14ef2a61a8d94ded3d33c55`; `reports/experiment_status_table.md` -> `fcea126f…`; `environment.lock` -> `1017473f…`; `README.md` -> `b1fd8af9…`; `reports/session20_gate_assessment.json` -> `90c940f0…`; `reports/session21_faithfulness_results.json` -> `60484868…` | [PIN] | re-issue the map with the post-edit digest of the changed entries only |
| `scripts/session23a_remediation_verify.py` `ENTRY_HASHES` | byte-identical six-file map to the above | [PIN] | re-issue the map identically |
| `tests/test_session22_audit.py:48-52` | enforces the Session-22 verifier map | [PIN] | follows the map re-issue |
| `tests/test_session23a_remediation_test.py:47-51` (via `tests/test_session23a_remediation.py:47-51`) | enforces the Session-23A verifier map | [PIN] | follows the map re-issue |
| `reports/session18_consolidation_hash_ledger.json` `living_documents_as_found` | `reports/final_research_verdict.md` -> `35049392…`; `reports/experiment_status_table.md` -> `fcea126f…` | [PIN] | re-issue; **this ledger also hashes its own verifier script** (`scripts/session18_consolidation_verify.py`, which pins `EXPECTED_HEAD = 21d444e53e61efef712be9ecb38cc0cb3335c008` at line 41) |
| `reports/session19_hash_ledger.json` `living_documents_as_found` | same two entries | [PIN] | re-issue |
| `reports/session20_hash_ledger.json` `living_documents_as_found` | same two entries | [PIN] | re-issue |
| `reports/session21_hash_ledger.json` `living_documents_as_found` | same two entries | [PIN] | re-issue |

**Verified in Session 23J:** all six `ENTRY_HASHES` pins currently match the on-disk files, and
all four `living_documents_as_found` pairs currently match. The tree is consistent **now**; it
is the apply pass that would break it.

**Rules for the re-issue.**

1. Re-issue the `living_documents_as_found` entries for `reports/final_research_verdict.md` in
   the Session 18, 19, 20 and 21 ledgers with the post-edit digest.
2. Re-issue `reports/experiment_status_table.md` **only if** its digest actually changes. The
   R4 validation re-renders it and asserts §1/§6 byte-stability; if it is byte-stable, its
   pin must not be touched.
3. Re-issue the two `ENTRY_HASHES` maps in `scripts/session22_audit_verify.py` and
   `scripts/session23a_remediation_verify.py` for the changed entries only.
4. Re-issue the Session-18 consolidation ledger **together with** the pin in
   `scripts/session18_consolidation_verify.py`, because that ledger hashes its own verifier
   script. `reports/session23a_claim_corrections.json:187-189` records the same dependency.
5. **Do not touch `environment.lock`.** `scripts/session22_audit_verify.py` enforces exactly 134
   pinned distributions, and no entry in this inventory touches the lock.
6. Re-issue a new Session 23J+ hash ledger for the apply pass.

**A pin re-issue is a bookkeeping act, not a scientific change. It does not require an
experiment.** But it does require the same authorisation as the edits themselves, because it
writes to tracked ledgers and to two tracked scripts.

---

## 7. Inventory C — F-23H-09, the run-1 disclosure adjacent to the verdict tables

| Field | Value |
|---|---|
| **Finding** | F-23H-09 (MEDIUM), raised in `paper/session23h_candidate_audit_report.md:150-156` |
| **Defect** | The frozen adjudication records `holm_after_correction: 10` for H3. The candidate manuscript reports 9 comparisons significant in the final committed A16 execution and attributes the verdict tables to `reports/adjudication_v2/hypothesis_verdicts.json`, but discloses that the adjudication encodes run 1 only in the front-matter status block. A reader who opens the cited JSON finds 10 where the text says 9. |
| **Target** | `paper/session23i_candidate_manuscript.md` — the current candidate manuscript (Session 23I), at the two verdict-table citations and in §11 |
| **Current locations** | `:166` "Verdicts below are the frozen adjudication (`reports/adjudication_v2/hypothesis_verdicts.json`)."; `:184` "Verdicts are the frozen adjudication (`reports/adjudication_v2/rq_verdicts.json`)."; front matter `:33`, `:45-46`; §11 item 5 "Model and run dependence" |
| **Evidence** | `reports/adjudication_v2/hypothesis_verdicts.json` (H3 detail, `holm_after_correction: 10`); `paper/session23i_c1nn_consistency_audit.md` §4-§5 (canonical 9/30 vs frozen run-1 10/30); `paper/session23h_c1nn_reconciliation.md` §3, §5 |
| **Required change** | Add one sentence to §2.1 and to §2.2 (or to §6.2) stating that the frozen adjudication encodes the original run-1 A16 execution (10/30), that 9/30 is the canonical committed A16 payload, and that no adjudication was re-run. Add the same disclosure to §11 item 5. |
| **Class** | [DOC] |
| **Dependency** | **D1** (dual disclosure, no re-adjudication) — the recommended default. A re-adjudication is the alternative and is an [ANALYSIS]-class action requiring its own authorisation. |
| **Status** | **Open** — not applied in Session 23I, explicitly deferred |
| **Validation** | Assert the candidate manuscript states 9/30 and 10/30 adjacently at each verdict-table citation; assert no document states that the adjudication was re-run; assert `reports/adjudication_v2/` digests unchanged. |
| **Target scope note** | This is an edit to the **candidate manuscript** (`paper/session23i_candidate_manuscript.md`), which is untracked. It is *not* one of the nine living documents. It does not change any count, CI, p-value, or verdict — it discloses the provenance of a number the manuscript already reports. |

---

## 8. Inventory D — the D7 / C014 wording reconciliation

| Field | Value |
|---|---|
| **Decision** | D7 (scope sub-decision D7-a / D7-b) — see `paper/session23j_author_decision_packet.md` §2 |
| **Targets under D7-a (narrow)** | `paper/session23g_candidate_claim_matrix.json` C014 `permitted_wording` (line 482); `reports/session23a_claim_corrections.json` R2 `correction.restatement` (line 70) |
| **Additional targets under D7-b (extended)** | `paper/session23b_claim_evidence_matrix.json:322`; `paper/session23d_claim_evidence_matrix.json:464`; `paper/session23e_claim_audit.json:489`; `paper/session23h_living_document_patch_plan.md:162` (the `R2_RESTATEMENT` constant); `paper/session23h_author_decision_log.md:240` (the D5 proposed body text); `reports/session23a_issue_remediation.md:35`; `reports/session22_issue_register.json:43`; `reports/scientific_failure_analysis.md:22`, `:170`, `:424` |
| **Not to be edited under any option** | `paper/session23i_consistency_checklist.md:52`; `reports/session23i_execution_report.md:225`, `:238` — these quote the clause in order to characterise it as defective |
| **Evidence** | `reports/prospective_v2/concept_quality.csv` (C1 rows): removed set = `vascular_structures` 0.9125, `regression_structures` 0.8, `pigmentation` 0.7625, `streaks` 0.725 (mean 0.8000); retained = `blue_whitish_veil` 0.85, `pigment_network` 0.625, `dots_and_globules` 0.55 (mean 0.6750). The removed set is neither the top four by accuracy nor by `f1_macro`. |
| **Required change** | Replace the clause "Pruning removed the four highest-accuracy concepts" with the set-mean formulation. See the decision packet §2.4 for the verbatim before/after strings. |
| **Preserved without exception** | The R2 paired-zero estimand (0.0, se 0.0, CI [0.0, 0.0], p 1.0, bit-identical on 80/80 cases) and the composition identity `0.7464 - 0.6750 = (4/7) x (0.8000 - 0.6750) = 0.0714`. C014's `claim_text`, `statistics`, `prohibited_wording`, `verification_status` and `limitations`. The RQ2 and H2 dispositions. |
| **Class** | [DOC] for the untracked artifacts; [DOC] + [AUTH] for the tracked predecessors (D7-b only) |
| **Dependency** | **D7** decision. Under D7-b, an authorisation that permits editing Session 22 / Session 23A predecessors, or an explicit supersession decision. |
| **Status** | **Open** — awaiting author approval. `paper/session23g_candidate_claim_matrix.json` is preserved byte-identical (digest `805cc5a8…`) and was not modified in Session 23J. |
| **Validation** | Assert no occurrence of "highest-accuracy" remains in any of the corrected artifacts; assert the "highest accuracy" and "four highest-accuracy" strings are absent from the nine living documents and the candidate manuscript; assert the removed-set mean 0.8000 and retained-set mean 0.6750 are present where the identity is stated; assert the R2 paired-zero values are unchanged. |
| **Coupled dependency** | The `R2_RESTATEMENT` constant at `paper/session23h_living_document_patch_plan.md:162` is the `replace` payload for patch `P-R2-02` (row 9, `reports/final_research_verdict.md:97-99`). **Row 9 must not be applied until the constant is brought into agreement with the corrected wording**, or the apply pass will write the defective clause into a tracked living document. |

---

## 9. Inventory E — the D2-dependent frozen-bundle limb

| Field | Value |
|---|---|
| **Decision** | D2-a (recommended default: Option B) and D2-b (recommended default: the split label) — see `paper/session23j_author_decision_packet.md` §3 |
| **Frozen targets — NOT to be edited** | `reports/adjudication_v2/rq_verdicts.json` (clause at `:63-66`; label `"finding": "supported"` at `:64`; false evidence string at `:65`); `reports/adjudication_v2/h2_analysis.json:164`; `reports/adjudication_v2/hypothesis_verdicts.json:177`; the superseded `reports/adjudication/` mirror |
| **Class** | [FROZEN] |
| **Required action under Option B** | (i) create a **new, non-frozen** defect record (a new file such as `reports/rq2_coverage_clause_defect_record.json`, or an extension of `reports/session23a_claim_corrections.json`) containing: the artifact and locator; the unchanged frozen sha256 values; the false clause quoted verbatim; the corrected clause quoted verbatim; the corrected disjunct label; and the statement that the RQ2 disposition is unchanged and why. (ii) Apply the split label plus the R1 `new_clause` and the R3 identity to the six living documents. (iii) Reword A06's second limb (see Inventory F). |
| **Optional, separately authorised** | A new-namespace re-render via the already-fixed generator `scripts/build_adjudication.py:257-286` (`b3_finding()`), writing to a **new path**, leaving `reports/adjudication_v2/` byte-identical and cross-labelled superseded. The pattern is `paper/session23f_p0_remediation_report.md:67`. **Class: [ANALYSIS].** Creates a new analysis artifact; needs its own authorisation; not proposed as performed. |
| **Status** | **Open** — awaiting D2. Nothing in the frozen bundle was read-modified, re-run, or altered in Session 23J; the six digests were recomputed and match the recorded values. |
| **Validation** | Assert the six frozen digests are unchanged (`ca857d1f…`, `bc4a9675…`, `ca11da81…`, `469e0f34…`, `7e458684…`, `a3aabe77…`); assert the RQ2 verdict string `not_identifiable` is unchanged in every touched file; assert the H2 verdict `not_identifiable` is unchanged; assert the defect record quotes both clauses and names both digests. |
| **Must not be claimed** | No re-adjudication. No document may state the adjudication was re-run. |

---

## 10. Inventory F — rewording A06's own second limb

| Field | Value |
|---|---|
| **Target** | `paper/session23e_action_register.md:26` — the A06 row in the P1 action table (untracked) |
| **Current wording** | "Apply the Session 23A corrections R1–R7 **in place** to the nine living documents (currently sidecar-only); **additionally correct the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause** that still reads "Both are below the full seven-concept bank's 0.1095"" |
| **Proposed wording** | Replace the second limb with: "record the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause as a known defect and re-render the corrected clause into a new namespace; do not edit `reports/adjudication_v2/*` in place" |
| **Why** | As written, the register instructs a prohibited action. Leaving it would keep directing a future session at an edit the frozen-artifact rule forbids. |
| **Class** | [DOC] + [AUTH] — it edits a Session 23E predecessor |
| **Dependency** | D2-a (the wording records the chosen option) |
| **Status** | **Open** — not edited in Session 23J |
| **Validation** | Assert the register no longer instructs an in-place frozen edit; assert the "Done when" column still requires the nine corrected documents and a zero superseded-wording scan. |

---

## 11. The 24 machine-applicable patch entries, and the five that must be re-derived

`paper/session23h_living_document_patch_plan.md` §5 gives 24 exact `find` -> `replace` pairs and
states: "The apply step must assert `count(find) == expected_occurrences` before writing and
`count(find) == 0` and `count(replace) == expected_occurrences` after writing", and "**every
`find` string above must occur exactly the stated number of times in the file *at the time of
the apply*. If any count differs, the patch must be re-derived, not forced.**"

**Session 23J executed that pre-apply gate read-only, against the current on-disk contents of
all nine target files.**

| Patch | Target | Expected | **Found now** | Gate result |
|---|---|---:|---:|---|
| P-R1-01 | `reports/hypothesis_adjudication.md` | 1 | 1 | **PASS** |
| P-R1-02 | `reports/rq_adjudication.md` | 1 | 1 | **PASS** |
| P-R1-03 | `reports/final_proposal_compliance_matrix.md` | 1 | 1 | **PASS** |
| P-R1-04 | `reports/final_proposal_compliance_matrix.md` | 1 | 1 | **PASS** |
| P-R1-05 | `reports/final_research_report.md` | 1 | 1 | **PASS** |
| P-R1-06 | `reports/final_research_verdict.md` | 1 | 1 | **PASS** |
| P-R1-07 | `reports/deviation_and_limitation_register.md` | 1 | 1 | **PASS** |
| P-R2-01 | `reports/final_research_verdict.md` | 1 | 1 | **PASS** |
| **P-R2-02** | `reports/final_research_verdict.md` | 1 | **0** | **MISMATCH** |
| P-R2-03 | `reports/final_research_report.md` | 1 | 1 | **PASS** |
| P-R3-01 | `reports/final_research_verdict.md` | 1 | 1 | **PASS** |
| P-R3-02 | `reports/final_research_report.md` | 1 | 1 | **PASS** |
| P-R4-01 | `reports/deviation_and_limitation_register.md` | 1 | **0** | **MISMATCH** |
| P-R4-02 | `reports/deviation_and_limitation_register.md` | 1 | 1 | **PASS** |
| P-R4-03 | `reports/release_checklist.md` | 1 | 1 | **PASS** |
| P-R5-01 | `reports/release_checklist.md` | 1 | 1 | **PASS** |
| **P-R5-02** | `reports/release_checklist.md` | 1 | **0** | **MISMATCH** |
| P-R5-03 | `reports/release_checklist.md` | 1 | 1 | **PASS** |
| P-R5-04 | `reports/release_checklist.md` | 1 | 1 | **PASS** |
| P-R5-05 | `reports/final_research_verdict.md` | 1 | 1 | **PASS** |
| **P-R6-01** | `reports/prospective_experiment_report.md` | 1 | **0** | **MISMATCH** |
| **P-R6-02** | `reports/protocol_deviation_register.md` | 1 | **0** | **MISMATCH** |
| P-R6-03 | `reports/final_research_report.md` | 1 | 1 | **PASS** |
| P-R7a-01 | `reports/final_proposal_compliance_matrix.md` | 2 | 2 | **PASS** |

**19 PASS / 5 MISMATCH / 24 total.**

**The five mismatches, with the actual file text.** In every case the *target wording exists in
the file*; the plan's `find` string is a serialisation of it that does not match byte-for-byte.

| Patch | The plan's `find` | The file actually contains | Why it fails |
|---|---|---|---|
| **P-R2-02** | `These are measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7 criteria.` (one line) | `:97` "...**coverage.** These are" / `:98` "   measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7" / `:99` "   criteria." | the sentence wraps across three lines; the plan's find is a single line |
| **P-R4-01** | `**RESOLVED** (table corrected; generator needs the same fix)` | `:481` "**Status** \`RESOLVED\` (table corrected; generator needs the same fix)" | the plan uses `**RESOLVED**`; the file uses backticks |
| **P-R5-02** | `# expect: **568 passed**` | `:269` "# expect: 568 passed   (568 + any tests added in step 9)" | the plan adds bold markers the file does not have, and omits the trailing parenthetical |
| **P-R6-01** | `**What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both.**` | `:106` "...**no claim is made that the prefix confound is absent**. What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both. The grouped analysis bounds..." | the plan wraps the clause in `**...**`; the file has no bold markers there, and the clause is mid-paragraph |
| **P-R6-02** | `**What is stable is the *contrast*: \`C3 − C0\` = −0.0304 [−0.0650, +0.0043] out of fold** against −0.0477 [−0.1190, +0.0107] on the primary split.` | `:606` "absent**. What is stable is the *contrast*: \`C3 − C0\` = −0.0304 [−0.0650, +0.0043] out of fold" / `:607` "against −0.0477 [−0.1190, +0.0107] on the primary split. S-f bounds the prefix confound, not" | the sentence wraps across two lines and begins mid-line |

**Consequence and required action.**

- These are **serialisation defects in the patch plan's `find` strings**, not defects in the
  underlying corrections and not defects in the target documents. The corrected content and
  the intended replacement for all five rows are unaffected.
- The plan's own rule requires the `find` string to be **re-derived, not forced**. The
  re-derivation is a mandatory pre-apply work item for rows 9 (P-R2-02), 13 (P-R4-01), 17
  (P-R5-02), 21 (P-R6-01) and 22 (P-R6-02).
- The re-derived `find` strings must be verified against the file state **at the time of the
  apply**, not against the state recorded here, because the apply pass changes the files.
- The plan's claim at §5 that "the counts recorded here were measured against the entry state of
  Session 23H" holds for 19 of 24 rows only.
- The 23H plan file itself is an **untracked Session 23H predecessor**. The re-derivation
  therefore also requires authorisation to edit a predecessor, or must be carried in the apply
  session's own record instead.

---

## 12. Blocked items and further author decisions

| Item | Blocked on | Class | Notes |
|---|---|---|---|
| Rows 6, 8, 9, 11, 20 (all `reports/final_research_verdict.md`) | The Session 18-22 pin re-issue (§6) | [DOC] + [PIN] | The pins must be re-issued in the **same pass**; the tree must not be left with stale pins. |
| Row 9 (P-R2-02) | D7 (the restatement text) and the `find` re-derivation (§11) | [DOC] + [PIN] + [DEC] | Two independent preconditions. |
| Row 13 (P-R4-01) | `find` re-derivation (§11) | [DOC] | No decision needed. |
| Row 17 (P-R5-02) | `find` re-derivation (§11) | [DOC] | No decision needed. |
| Rows 21, 22 (P-R6-01, P-R6-02) | `find` re-derivation (§11) | [DOC] | No decision needed. |
| Row 26 (PD-57/PD-58 registration) | none | [DOC] | Ready. |
| Row 27 (frozen RQ2 clause) | **D2-a** | [FROZEN] + [ANALYSIS] | No in-place edit under any option. |
| Row 28 (RQ2 disjunct label) | **D2-b** | [DOC] | Six living documents. |
| D7 (C014 / R2 wording) | **D7** | [DOC] (+ [AUTH] under D7-b) | See Inventory D. |
| F-23H-09 disclosure | **D1** | [DOC] | Candidate manuscript, not a living document. |
| A06's second limb rewording | D2-a + predecessor-edit authorisation | [DOC] + [AUTH] | See Inventory F. |
| The 23H patch plan's `find` strings | predecessor-edit authorisation | [AUTH] | Five re-derivations (§11). |
| The "25 READY" tally in the 23H plan and its downstream propagations | predecessor-edit authorisation | [AUTH] | §5 of this document. |
| Committing the untracked Session 23C-23I set | **D6** + a commit authorisation | [AUTH] | A separate commit session. |

---

## 13. Tasks requiring a separate test or experiment authorisation

These are **not** part of the A06 apply pass and cannot be closed by it.

| Task | Why it is separate | Class |
|---|---|---|
| Re-running the four affected test modules (`tests/test_session19_audit.py`, `tests/test_session20_gate.py`, `tests/test_session22_audit.py`, `tests/test_session23a_remediation.py`) | The apply pass changes the files the pins assert; the pins must be re-issued first, and the suite must then be run. A test run is a separate authorisation. | [TEST] |
| The A07 suite re-run under `environment.lock` | A07 is a separate gate with a separate authorisation. **No test result may be claimed before it runs.** | [TEST] |
| The R4 status-table re-render | The plan's own validation for rows 13-15 requires re-rendering `reports/experiment_status_table.md` and asserting §1/§6 byte-stability. This executes project code, so it needs a test/experiment authorisation. | [TEST] |
| Any new-namespace re-render of the adjudication | Creates a new analysis artifact. | [ANALYSIS] |
| Any re-adjudication (the D1 alternative) | Creates a new analysis artifact. | [ANALYSIS] |
| Re-derivation of the R2 paired estimand by executing the Session 23A heavy verifier | Re-runs a refit from frozen caches. Its recorded result (`r2_shared_concept_identity`, `passed`) is relied on instead. | [TEST] |
| F6-F10 figure rendering (A08) | Figure generation. | [TEST] |

**Not performed and not claimed in this session: no test, experiment, training, inference,
adjudication, benchmark, or figure generation.**

---

## 14. Validation required for the authorised apply pass

Adapted from `paper/session23h_living_document_patch_plan.md` §9, with the Session 23J additions.

1. Assert the pre-apply digests of all nine documents match the baseline in §3 of this document.
2. For each patch, assert `count(find) == expected_occurrences` in the target file **at the time
   of the apply**. If the count differs, **re-derive the `find` string; do not force it.**
3. Apply the patch; assert `count(find) == 0` and `count(replace) == expected_occurrences`.
4. Re-scan the nine documents for the superseded wording. The scan must return zero for:
   "both below the full", "below the full seven-concept bank's 0.1095", "still below the full
   bank", "below the full bank's 0.1095", "Agent worse by 0.0714", "Agent worse by 0.571",
   "SE 0.449", "568 tests pass", "confirm 568 passed", "568 passed", "**FAIL** — B4", and the
   two S-f stability sentences.
5. Assert the frozen bundle digests are **unchanged**: `h2_analysis.json` `ca857d1f…`,
   `rq_verdicts.json` `469e0f34…` (and the other four).
6. Assert the RQ2 verdict string `not_identifiable` is unchanged in every touched file, and
   that the H2 verdict `not_identifiable` is unchanged.
7. Re-issue the hash pins per §6, **then** re-run the four affected test modules in a
   separately authorised test session.
8. Re-issue the Session 18-22 ledgers and a new Session 23J+ ledger.
9. **Session 23J addition:** scan every artifact touched by D7 for the strings
   "highest-accuracy" and "four highest-accuracy" and assert zero remaining occurrences in
   the artifacts D7 covered, while asserting the three defect-characterising quotations are
   still present.
10. **Session 23J addition:** assert the R2 paired-zero values (0.0, se 0.0, CI [0.0, 0.0],
    p 1.0) and the identity `0.7464 - 0.6750 = (4/7) x (0.8000 - 0.6750) = 0.0714` are
    unchanged in every file that states them.
11. **Session 23J addition:** assert no document states that the adjudication was re-run, and
    that the run-1 10/30 disclosure is present adjacent to the verdict tables that cite the
    frozen bundle.

---

## 15. Non-actions in Session 23J

- **No living document was edited.** All nine remain byte-identical to their entry state.
- **No correction was applied.** Every entry above is a proposal.
- **No frozen artifact was edited, and no adjudication was re-run.**
- **No hash pin, ledger, or verifier constant was re-issued.**
- **No test was run.** The validation procedure in §14 was written, not executed. The only
  measurements performed were read-only string-occurrence counts and SHA-256 digests over
  already-committed files.
- **No experiment, adjudication, training, inference, benchmark, or figure was run.**
- **No restricted artifact was accessed.** The DermLIP weight blob was not opened, read,
  copied, or hashed.
- **No predecessor was edited.** Sessions 23A through 23I are untouched.
- **No Git history was mutated.** No commit, tag, push, reset, rebase, or clean.
- **No external communication was sent and no legal conclusion was offered.**

**A06 remains OPEN. Manuscript submission: NOT CLEARED. Public artifact release: NOT CLEARED.**
