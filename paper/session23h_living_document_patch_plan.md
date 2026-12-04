# Session 23H — Living-Document Patch Plan (A06)

**Session:** 23H (documentation-only preparation of the A06 remediation)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only. **No living document was edited. No correction was applied.**

> ## No changes were applied to the living documents.
> Every entry in this plan is a *proposal*. The nine target files are byte-identical to their
> state at the entry HEAD of Session 23H. Verification of that is recorded in
> `reports/session23h_execution_report.md` and `reports/session23h_hash_ledger.json`.

**Gate:** A06. **Status:** `OPEN`. **Author approval required:** yes, for D2 (frozen-bundle limb)
and D5 (R2 realisation form). The nine-document limb is mechanical once the pin re-issue in §7 is
authorised.

## 1. What A06 asks, and what it is allowed to ask

`paper/session23e_action_register.md:26` defines A06 as two limbs:

> | A06 | Apply the Session 23A corrections R1–R7 **in place** to the nine living documents
> (currently sidecar-only); **additionally correct the frozen RQ2
> `coverage_disjunct_on_distinct_banks` clause** that still reads "Both are below the full
> seven-concept bank's 0.1095" | U010; F-23C-02; R1; `reports/adjudication_v2/rq_verdicts.json` |
> Nine documents carry the corrected clauses; superseded wording scan returns zero |

**Limb 1 (the nine living documents) is consistent with the governing provenance rule and is
actionable.** Limbs are treated separately throughout this plan.

**Limb 2 (the frozen RQ2 clause) contradicts the governing provenance rule and is not actionable as
written.** The rule is quoted at `reports/session23a_claim_corrections.json:8` and reinforced at
`:9`, `:29`, `reports/session23a_issue_remediation.md:108`, and `paper/session23d_unresolved_items.md:15-17`:

> Frozen artifacts (`reports/adjudication_v2/*`, `reports/prospective_v2/*`,
> `experiments/prospective_v2/*`) are authoritative for what was executed and are preserved
> byte-identically; **defects inside them are recorded, not rewritten.**

The frozen clause is `reports/adjudication_v2/rq_verdicts.json:65`. It is not one of the nine
living documents. **This plan therefore does not propose editing it**, and proposes instead a
defect record plus a new-namespace re-render (§6.3). This is author decision **D2**.

## 2. The nine-document inventory

Derived from `reports/session23a_issue_remediation.md` §5 (rows marked deferred) and corroborated
by `paper/session23d_unresolved_items.md:99-100` and `paper/session23g_candidate_claim_matrix.json`
(U010, C044). The union of the deferred R1–R7 prose is **exactly nine**. R1's clause renders in
**six** of them, at **seven** locations.

| # | Exact repository-relative path | Role | R-corrections | Hash-pinned by a test? |
|---|---|---|---|---|
| 1 | `reports/hypothesis_adjudication.md` | H1–H5 hypothesis verdicts with per-hypothesis reasoning | R1 | No |
| 2 | `reports/rq_adjudication.md` | RQ1–RQ5 research-question verdicts | R1 | No |
| 3 | `reports/final_proposal_compliance_matrix.md` | Element-by-element claim→proposal compliance matrix | R1 ×2, R7a ×2 | No |
| 4 | `reports/final_research_report.md` | Main narrative research report | R1, R2, R3, R6 | No |
| 5 | `reports/final_research_verdict.md` | Headline verdict one-pager | R1, R2 ×2, R3, R5 | **YES — see §7** |
| 6 | `reports/deviation_and_limitation_register.md` | Final deviation & limitation register (PD-01…PD-56) | R1, R4 ×2 | No |
| 7 | `reports/protocol_deviation_register.md` | Protocol deviation register (master deviation log) | R6 | No |
| 8 | `reports/release_checklist.md` | Release / reproduction checklist and sign-off table | R4, R5 ×5 | No (but tracked) |
| 9 | `reports/prospective_experiment_report.md` | Generated prospective-v2 experiment report | R6 | No (but tracked) |

**Arithmetic check:** R1 carriers 6; R2 carriers 2; R3 carriers 2; R4 carriers 2; R5 carriers 2;
R6 carriers 3; R7a carriers 1. Union = 9. ✔

**Not in the nine.** `reports/dataset_audit.md` carries a separately recorded drift
(`paper/session23d_unresolved_items.md:101-108`) and is **not** an R1–R7 carrier; it is outside
this plan and outside the "nine" count. The superseded `reports/adjudication/` mirror is frozen.
The superseded `reports/adjudication_v2/*` files are frozen.

## 3. Correction inventory and authoritative evidence

| ID | Defect | Authoritative evidence | Status in 23A record | Live text still carries it? |
|---|---|---|---|---|
| **R1** | The redundancy clause "Both are below the full seven-concept bank's 0.1095" is **false**: C3 = 0.1338 > C1 = 0.1095 | `reports/adjudication_v2/h2_analysis.json` (frozen, sha256 `ca857d1f…`) rows C2_unpruned 0.0334 (2 pairs), C3 0.1338 (6), C1 0.1095 (42); independently recomputed at `reports/session22_issue_register.json:20` | `reproduced_from_frozen_artifacts` | **Yes — 6 docs, 7 locations** |
| **R2** | "Agent worse by 0.0714" on concept accuracy is a **composition artifact**, not a paired estimand | `reports/session23a_claim_corrections.json` R2 (re-derived from the frozen checkpoints and feature caches; `r2_shared_concept_identity` check passed) | `reproduced_from_frozen_artifacts` | **Yes — 2 docs** |
| **R3** | Coverage deficit "worse by 0.571" stated without the identity coverage ≡ bank_size/7 | `reports/prospective_v2/comparisons.json` → `coverage_by_bank`; identity verified for all six banks by `scripts/session23a_remediation_verify.py:264-279` | `reproduced_from_frozen_artifacts` | **Yes — 2 docs** |
| **R4** | PD-47: the corrected `experiment_status_table.md` was not producible by the generator; only the rendered file was corrected | Committed `reports/experiment_status_table.md` (sha256 `fcea126f…`) vs a fresh render; `r4_regeneration_preserves_correction` | `resolved_generator_fix_applied` | **Yes — 2 docs (closure text deferred)** |
| **R5** | Release-checklist Sec. 4 expects 568 tests; the delivered suite collects 790 | `pytest --collect-only` (2.91 s) and the Session 23A full run, recorded in `reports/session23a_claim_corrections.json` R5 `full_run_result` | `recorded_documentation_drift` | **Yes — 2 docs** |
| **R6** | The S-f paired contrast was misaligned; the shipped sign is wrong and stability prose propagates it | Frozen `reports/prospective_v2/sensitivity_grouped.json` (sha256 `2068966…`) vs the aligned sidecar `reports/session23a_sensitivity_grouped_aligned.json`: shipped −0.0304 [−0.0650, +0.0043] vs aligned **+0.0228 [−0.0081, +0.0546]** | `resolved_generator_fix_applied` | **Yes — 3 docs** |
| **R7a** | "SE 0.449" is a mislabel: 0.449 is the per-case **SD**; SE of the mean = 0.449/√55 ≈ 0.0605 | `reports/prospective_v2/interventions/faithfulness_v2.csv` (C1, C3, C4, X1); `r7a_se_fields_are_per_case_sd` | `info_recorded` | **Yes — 1 doc, 2 locations** |
| R7b | Holm p-floor display rounding | `reports/prospective_v2/comparisons.json` | `info_recorded` | No action — display convention only |
| R7c | Latent v1 config default in `scripts/run_intervention_audit.py` | `r7c_intervention_default` | `info_recorded` | Fixed in code; no living document affected |
| R7d | C1_nn seed-level run-dependence disclosure | `reports/final_independent_audit.md:606-611` | `info_recorded` | Already disclosed; no action |

**Also proposed but not yet registered:** PD-57 (R6) and PD-58 (R2), per
`reports/session23a_claim_corrections.json` → `new_pd_entries_proposed`. Both are still
unregistered in `reports/deviation_and_limitation_register.md` (which currently runs PD-01…PD-56).

## 4. Correction mapping table

Nine columns as required. `Status` uses `READY`, `BLOCKED`, `NEEDS_AUTHOR_DECISION`,
`NOT_APPLICABLE`.

| # | Correction ID | Exact file path | Current conflicting wording or state | Authoritative evidence source | Required change | Safe to apply without a new experiment? | Author approval required? | Verification procedure | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | R1 | `reports/hypothesis_adjudication.md:141-142` | "Redundancy rises (0.033 → 0.134)\nbut stays below the full checklist's 0.110 on the mean. H2's coverage disjunct is **supported**\non banks that genuinely differ." | `reports/adjudication_v2/h2_analysis.json:129-167` (C3 0.1338 > C1 0.1095); R1 `new_clause` | Replace the "stays below" clause with R1 `new_clause`; downgrade the disjunct label to the split label (§6.2) | **Yes** — no new experiment; the values are already recorded | No (mechanical) — but the disjunct-label downgrade is part of D2 | Replace-and-verify: assert the old substring occurs exactly 1× before and 0× after; assert the new clause occurs 1×; assert "below the full" no longer appears in the file | `READY` |
| 2 | R1 | `reports/rq_adjudication.md:69` | "\| redundancy \| **measured, not decisive** (mean \|r\| 0.033 → 0.134, below the full bank's 0.110) \|" | same | Replace the redundancy cell with the corrected reading; keep the "measured, not decisive" status | **Yes** | No | Same replace-and-verify procedure | `READY` |
| 3 | R1 | `reports/final_proposal_compliance_matrix.md:194` | "…while mean absolute redundancy rises from 0.0334 to 0.1338 — **both below the full seven-concept bank's 0.1095**." | same | Replace with R1 `new_clause` + the R3 identity; downgrade the disjunct label | **Yes** | No | Same procedure; also assert the disjunct label no longer reads "supported" for the redundancy half | `READY` |
| 4 | R1 | `reports/final_proposal_compliance_matrix.md:265` | "…redundancy 0.0334 → 0.1338, below the full bank's 0.1095)." | same | Same replacement | **Yes** | No | Same procedure (second occurrence in the same file) | `READY` |
| 5 | R1 | `reports/final_research_report.md:315-316` | "…with mean absolute redundancy rising from 0.0334 to 0.1338 —\nmore redundant than the unconstrained bank, less redundant than the complete checklist (0.1095)." | same | Replace with the corrected ordering: more redundant than both the unconstrained bank and the complete checklist | **Yes** | No | Same procedure | `READY` |
| 6 | R1 | `reports/final_research_verdict.md:165` | "…with redundancy rising 0.0334 → 0.1338, **still below the full bank's 0.1095**." | same | Replace with the corrected ordering | **Yes** | No | Same procedure, plus the §7 pin re-issue | `BLOCKED` — hash-pinned |
| 7 | R1 | `reports/deviation_and_limitation_register.md:135` | "redundancy 0.0334 → 0.1338, below the full seven-concept bank's 0.1095." | same | Replace with the corrected ordering | **Yes** | No | Same procedure | `READY` |
| 8 | R2 | `reports/final_research_verdict.md:85` | "\| Concept accuracy \| **0.6750** (3 concepts) \| Fixed bank (C1): **0.7464** (7 concepts) \| **Agent worse by 0.0714** \|" | R2 `restatement` + `identity` | Replace "**Agent worse by 0.0714**" with the paired-0.0 reading and the composition identity | **Yes** | No | Assert the old string occurs 1× before and 0× after | `BLOCKED` — hash-pinned |
| 9 | R2 | `reports/final_research_verdict.md:97-99` | "These are measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7 criteria." | R2 `restatement` | Replace with the R2 restatement, which states that the paired difference is exactly 0.0 and the 0.0714 is a composition fact | **Yes** | No | Assert the old sentence occurs 1× before and 0× after | `BLOCKED` — hash-pinned |
| 10 | R2 | `reports/final_research_report.md:252` | "\| **Concept accuracy** \| **0.7464** \| **0.6750** \| **−0.0714** \|" | R2 `identity` | Replace the delta cell with the paired-0.0 reading plus the composition identity | **Yes** | No | Same procedure | `READY` |
| 11 | R3 | `reports/final_research_verdict.md:86` | "\| Guideline coverage \| **0.429** (3/7) \| Fixed bank (C1): **1.000** (7/7) \| **Agent worse by 0.571** \|" | R3 `statement`; `coverage_by_bank` | Replace with the R3 identity (0.571 = 4/7 = the bank-size deficit) | **Yes** | No | Same procedure | `BLOCKED` — hash-pinned |
| 12 | R3 | `reports/final_research_report.md:253` | "\| **Guideline coverage** \| **1.000** (7/7) \| **0.429** (3/7) \| **−0.571** \|" | R3 `statement` | Replace with the R3 identity | **Yes** | No | Same procedure | `READY` |
| 13 | R4 | `reports/deviation_and_limitation_register.md:480` | PD-47 **Status** `RESOLVED` (table corrected; generator needs the same fix) — the generator has since been patched | R4 `generator_change`; `r4_regeneration_preserves_correction` | Update the PD-47 status line to record that the generator is patched and the committed table is reproducible by it | **Yes** — the fix is already applied in code; only the register text is stale | No | Assert the old status string occurs 1× before and 0× after; re-render `reports/experiment_status_table.md` and confirm §1/§6 are byte-stable | `READY` |
| 14 | R4 | `reports/deviation_and_limitation_register.md:549` | PD-47 summary row: "The generator behind `experiment_status_table.md` §1 still writes the **old, wrong** objective numbering; only the rendered file was corrected." | same | Replace with the closed state | **Yes** | No | Same procedure | `READY` |
| 15 | R4 | `reports/release_checklist.md:418` | "\| Corrections survive regeneration \| **FAIL** — B4 \|" | same | Change to **PASS** with the B4 closure note, once the re-render is confirmed byte-stable | **Yes** | No | Re-render the status table; assert §1/§6 byte-stability; then update the row | `READY` |
| 16 | R5 | `reports/release_checklist.md:66` | "**After B1–B4: re-run `pytest tests/ -q` and confirm 568 passed.**" | R5 `statement` | Replace 568 with the recorded count set | **Yes** — no new experiment; the counts are recorded | No | Assert the old string occurs 1× before and 0× after | `READY` |
| 17 | R5 | `reports/release_checklist.md:269` | "# expect: **568 passed**" | R5 `statement` | Same | **Yes** | No | Same | `READY` |
| 18 | R5 | `reports/release_checklist.md:355` | "*Verify:* **568 passed**." | R5 `statement` | Same | **Yes** | No | Same | `READY` |
| 19 | R5 | `reports/release_checklist.md:405-406` | "\| 15/15 stages reproduce from an isolated tree \| **PASS** \|\n\| 568 tests pass \| **PASS** \|" | R5 `statement` | Replace the count row; and the "568 tests pass \| PASS" row must **not** be carried forward as PASS without a current run — the recorded state is 788 passed / 2 failed, which is not a PASS | **Yes** | No | Assert the old row occurs 1× before and 0× after | `READY` |
| 20 | R5 | `reports/final_research_verdict.md:16` | "All seven objectives were built. All 15 pipeline stages succeeded. **568 tests pass.** A clean-environment reproduction matches 7 of 7 checkpoints…" | R5 `statement` | Replace with the recorded count set and the 2-failure statement | **Yes** | No | Same procedure | `BLOCKED` — hash-pinned |
| 21 | R6 | `reports/prospective_experiment_report.md:106` | "**What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both.**" | R6 `withdrawal`; aligned sidecar | Replace with the withdrawal text; both alignments span zero, so the conclusion is unchanged | **Yes** | No | Assert the old string occurs 1× before and 0× after | `READY` |
| 22 | R6 | `reports/protocol_deviation_register.md:606` | "**What is stable is the *contrast*: `C3 − C0` = −0.0304 [−0.0650, +0.0043] out of fold** against −0.0477 [−0.1190, +0.0107] on the primary split." | R6 `withdrawal`; `reports/session23a_sensitivity_grouped_aligned.json` | Replace the shipped mis-aligned value with the aligned value **+0.0228 [−0.0081, +0.0546]** and withdraw the stability claim | **Yes** | No | Assert the old value string occurs 1× before and 0× after; assert the aligned value occurs 1× | `READY` |
| 23 | R6 | `reports/final_research_report.md:385-387` | "**Prefix-grouped 5-fold (S-f, mandatory).** Pooled out-of-fold AUROC `C0` 0.7682, `C3` 0.7907,\n`C3 − C0` = −0.0304, CI [−0.0650, +0.0043]." | same | Replace the paired contrast with the aligned value; keep the pooled AUROCs (they are identical in both artifacts) | **Yes** | No | Same procedure | `READY` |
| 24 | R7a | `reports/final_proposal_compliance_matrix.md:207` | "C3 = **+0.2816**, 95% CI **[+0.1622, +0.4042]**, **SE 0.449**, **n = 55**" | R7a; `reports/prospective_v2/interventions/faithfulness_v2.csv` | Replace "SE 0.449" with "per-case SD 0.449, SE of the mean ≈ 0.0605" | **Yes** | No | Assert "SE 0.449" occurs 0× after (2 occurrences before) | `READY` |
| 25 | R7a | `reports/final_proposal_compliance_matrix.md:279` | "C3 = **+0.2816**, 95% CI **[+0.1622, +0.4042]**, **SE 0.449**, **n = 55**" | same | Same replacement (2nd occurrence) | **Yes** | No | Same procedure | `READY` |
| 26 | R6 / R2 registration | `reports/deviation_and_limitation_register.md` (new PD rows after PD-56) | PD-57 and PD-58 are proposed in `reports/session23a_claim_corrections.json` → `new_pd_entries_proposed` but are not registered | `reports/session23a_claim_corrections.json` | Register PD-57 (S-f pairing) and PD-58 (R2 composition headline) | **Yes** | No | Assert PD-56 is the last existing PD row; assert PD-57 and PD-58 exist exactly once each | `READY` |
| 27 | RQ2 clause | `reports/adjudication_v2/rq_verdicts.json:65` (plus `h2_analysis.json:164`, `hypothesis_verdicts.json:177`, and the `reports/adjudication/` mirror) | "Both are below the full seven-concept bank's 0.1095, so the guideline bank is more redundant than the unconstrained one but less than the complete checklist." | Frozen bundle, sha256 `ca857d1f…` / `469e0f34…` | **DO NOT EDIT.** Record the defect in a new non-frozen artifact; re-render the corrected clause into a new namespace if a truthful rendering is needed | **Yes** for the defect record; a re-render is a new analysis artifact | **Yes — D2** | Assert the frozen files' sha256 values are unchanged after the session | `NEEDS_AUTHOR_DECISION` |
| 28 | RQ2 disjunct label | six living documents (rows 1–5, 7 above) | `"finding": "supported"` on `coverage_disjunct_on_distinct_banks` | No preregistered threshold for "materially increasing redundancy" exists anywhere in `configs/`, `reports/`, `src/`, `scripts/` | Apply the split label (§6.2) | **Yes** | **Yes — D2** | Assert the string "supported" no longer appears as the disjunct label; assert the RQ2 verdict "not_identifiable" is unchanged in every file | `NEEDS_AUTHOR_DECISION` |

**Tally:** 25 rows `READY`; 1 row `BLOCKED` (hash-pin dependency, §7); 2 rows `NEEDS_AUTHOR_DECISION`
(frozen-bundle limb and disjunct label). No row is `NOT_APPLICABLE`.

## 5. Machine-applicable patch artifacts

Each entry is an exact `find` → `replace` pair for a future authorised apply step, with the
occurrence count **verified in Session 23H against the current file contents**. The apply step must
assert `count(find) == expected_occurrences` before writing and `count(find) == 0` and
`count(replace) == expected_occurrences` after writing.

**R1 — corrected clause (the string is already canonical; it is what the patched generator emits
at `scripts/build_adjudication.py:274-277` and what the candidate manuscript already carries at
`paper/session23g_candidate_manuscript.md:578-580`).**

`R1_NEW_CLAUSE` = "while the bank's mean absolute redundancy rises from 0.0334 to 0.1338. That is
above the full seven-concept bank's 0.1095, so the guideline bank is more redundant than both the
unconstrained bank and the complete checklist."

`R1_IDENTITY` = "Coverage is a strict 1:1 concept↔criterion bijection over 7 criteria, so coverage
is identically bank_size/7; the 2/7 → 3/7 shift is a one-concept bank-size difference, not a
curation-quality measure."

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R1-01 | `reports/hypothesis_adjudication.md` | `Redundancy rises (0.033 → 0.134)\nbut stays below the full checklist's 0.110 on the mean. H2's coverage disjunct is **supported**\non banks that genuinely differ.` | `Redundancy rises from 0.0334 to 0.1338. That is above the full checklist's 0.1095 on the mean, so the guideline bank is more redundant than both the unconstrained bank and the complete checklist. H2's coverage disjunct is supported on the coverage clause only; the "without materially increasing redundancy" half is not established (no preregistered threshold for "materially"; observed rise 0.0334 → 0.1338, above the full bank's 0.1095).` | 1 |
| P-R1-02 | `reports/rq_adjudication.md` | `mean \|r\| 0.033 → 0.134, below the full bank's 0.110` | `mean \|r\| 0.0334 → 0.1338, above the full bank's 0.1095 (no preregistered threshold for "materially increasing redundancy")` | 1 |
| P-R1-03 | `reports/final_proposal_compliance_matrix.md` | `while mean absolute redundancy rises from 0.0334 to 0.1338 — both below the full seven-concept bank's 0.1095.` | `while the bank's mean absolute redundancy rises from 0.0334 to 0.1338. That is above the full seven-concept bank's 0.1095, so the guideline bank is more redundant than both the unconstrained bank and the complete checklist.` | 1 |
| P-R1-04 | `reports/final_proposal_compliance_matrix.md` | `redundancy 0.0334 → 0.1338, below the full bank's 0.1095` | `redundancy 0.0334 → 0.1338, above the full bank's 0.1095` | 1 |
| P-R1-05 | `reports/final_research_report.md` | `more redundant than the unconstrained bank, less redundant than the complete checklist (0.1095).` | `more redundant than both the unconstrained bank and the complete checklist (0.1095).` | 1 |
| P-R1-06 | `reports/final_research_verdict.md` | `with redundancy rising 0.0334 → 0.1338, still below the full bank's 0.1095.` | `with redundancy rising from 0.0334 to 0.1338. That is above the full bank's 0.1095, so the guideline bank is more redundant than both the unconstrained bank and the complete checklist.` | 1 |
| P-R1-07 | `reports/deviation_and_limitation_register.md` | `redundancy 0.0334 → 0.1338, below the full seven-concept bank's 0.1095.` | `redundancy 0.0334 → 0.1338, above the full seven-concept bank's 0.1095.` | 1 |

**R2 — composition artifact.**

`R2_RESTATEMENT` = "On the three concepts the guideline and full banks share, the fitted heads are
identical and the paired concept-accuracy difference is exactly 0.0 (se 0.0, CI [0.0, 0.0],
p = 1.0). The recorded 0.0714 is the difference between C1's seven-concept macro (0.7464) and C3's
three-concept macro (0.6750); identically, 0.0714 = (4/7) x (0.8000 - 0.6750), where 0.8000 is the
mean accuracy of the four concepts guideline pruning removed and 0.6750 that of the three retained.
Pruning removed the four highest-accuracy concepts, so the macro drop is mechanically guaranteed."

`R2_IDENTITY` = "0.7464 - 0.6750 = (4/7) x (0.8000 - 0.6750) = 0.0714"

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R2-01 | `reports/final_research_verdict.md` | `**Agent worse by 0.0714**` | `**Paired difference exactly 0.0** (composition fact: 0.0714 = (4/7)(0.8000 − 0.6750))` | 1 |
| P-R2-02 | `reports/final_research_verdict.md` | `These are measured, direct, and not attributable to imprecision — the coverage difference is 4 of 7 criteria.` | `R2_RESTATEMENT` (verbatim) | 1 |
| P-R2-03 | `reports/final_research_report.md` | `\| **Concept accuracy** \| **0.7464** \| **0.6750** \| **−0.0714** \|` | `\| **Concept accuracy** \| **0.7464** (7 concepts) \| **0.6750** (3 concepts) \| **paired 0.0** (se 0.0, CI [0,0], p 1.0); 0.0714 = (4/7)(0.8000 − 0.6750) is a composition fact \|` | 1 |

**R3 — coverage identity.** `R3_STATEMENT` = "The 0.571 coverage deficit equals 4/7: with one
criterion per concept, it is identically the four-concept bank-size deficit. The only coverage
comparison that holds bank size apart is the distinct-bank disjunct (C2_unpruned 2/7 -> C3 3/7)."

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R3-01 | `reports/final_research_verdict.md` | `**Agent worse by 0.571**` | `**Deficit 0.571 = 4/7** — identically the four-concept bank-size deficit (coverage ≡ bank_size/7), not a curation-quality measure` | 1 |
| P-R3-02 | `reports/final_research_report.md` | `\| **Guideline coverage** \| **1.000** (7/7) \| **0.429** (3/7) \| **−0.571** \|` | `\| **Guideline coverage** \| **1.000** (7/7) \| **0.429** (3/7) \| **0.571 = 4/7** — identically the four-concept bank-size deficit (coverage ≡ bank_size/7) \|` | 1 |

**R5 — test counts.** The Session 23A wording is carried verbatim, with a 23H correction to the
attribution (finding F-23H-12): "pre-existing environment-state failures" is retained as the
Session 23A wording of record, but the cause clause is restated as *caused by* commit `54f2a25`
rather than *pre-existing from* it, and the absence of a raw log is disclosed.

`R5_STATEMENT` = "The delivered suite collects 790 tests (786 registered at Session 22; 788 in the
Session-23A entry tree; 790 after adding the two Session 23A verifier tests). Session 23A's final
full run reports 788 passed / 2 failed. Both failures are environment-state failures in the pinned
Session-18 and Session-20 suites, caused by the consolidation commit 54f2a25 changing HEAD and the
tracked/untracked split against pins recorded during Sessions 18-22; neither is attributable to
Session 23A changes, and the two Session 23A verifier tests pass. That result is recorded in prose
and JSON sidecars; no raw pytest log for it exists in the repository, and the suite has not been
re-run since. The isolated-recipe caveat stands: nine git-dependent tests fail in a tree without
.git."

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R5-01 | `reports/release_checklist.md` | `confirm 568 passed` | `confirm the recorded suite result (see the test-count statement)` | 1 |
| P-R5-02 | `reports/release_checklist.md` | `# expect: **568 passed**` | `# expect: the recorded suite result (790 collected; 788 passed / 2 failed at the Session 23A entry tree; not re-run since)` | 1 |
| P-R5-03 | `reports/release_checklist.md` | `*Verify:* **568 passed**.` | `*Verify:* the recorded suite result (790 collected; 788 passed / 2 failed at the Session 23A entry tree; not re-run since).` | 1 |
| P-R5-04 | `reports/release_checklist.md` | `\| 568 tests pass \| **PASS** \|` | `\| Suite result \| **NOT GREEN** — 788 passed / 2 failed at the Session 23A entry tree, both caused by commit 54f2a25; not re-run since \|` | 1 |
| P-R5-05 | `reports/final_research_verdict.md` | `568 tests pass` | `the recorded suite result is 788 passed / 2 failed at the Session 23A entry tree, not re-run since` | 1 |

**R6 — S-f pairing.** `R6_WITHDRAWAL` = "The re-partitioning stability claim propagates a sign
error and is withdrawn; S-f's conclusion is unchanged (the interval spans zero in both
alignments). The aligned out-of-fold contrast is +0.0228 [−0.0081, +0.0546]."

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R6-01 | `reports/prospective_experiment_report.md` | `**What is stable under re-partitioning is the *contrast*: C3 trails C0 by a similar margin on both.**` | `**The re-partitioning stability claim is withdrawn: the shipped paired contrast was misaligned. The aligned out-of-fold contrast is +0.0228 [−0.0081, +0.0546]; both intervals span zero, so the conclusion is unchanged.**` | 1 |
| P-R6-02 | `reports/protocol_deviation_register.md` | `**What is stable is the *contrast*: \`C3 − C0\` = −0.0304 [−0.0650, +0.0043] out of fold** against −0.0477 [−0.1190, +0.0107] on the primary split.` | `**The paired contrast was misaligned and the stability claim is withdrawn. The aligned out-of-fold contrast is \`C3 − C0\` = +0.0228 [−0.0081, +0.0546]**, against −0.0477 [−0.1190, +0.0107] on the primary split; both intervals span zero, so the conclusion is unchanged.` | 1 |
| P-R6-03 | `reports/final_research_report.md` | `` `C3 − C0` = −0.0304, CI [−0.0650, +0.0043]. `` | `` `C3 − C0` = +0.0228, CI [−0.0081, +0.0546] (aligned; the shipped value was misaligned). `` | 1 |

**R7a — SE/SD label.** `R7A_STATEMENT` = "per-case SD 0.449, SE of the mean ≈ 0.0605"

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R7a-01 | `reports/final_proposal_compliance_matrix.md` | `SE 0.449, **n = 55**` | `per-case SD 0.449, SE of the mean ≈ 0.0605, **n = 55**` | 2 |

**R4 — regeneration closure.** The generator fix is already applied in code; only the register and
checklist text is stale.

| ID | File | `find` | `replace` | Expected occurrences |
|---|---|---|---|---:|
| P-R4-01 | `reports/deviation_and_limitation_register.md` | `**RESOLVED** (table corrected; generator needs the same fix)` | `**RESOLVED** (table corrected and the generator patched; the committed table is reproducible by the patched generator)` | 1 |
| P-R4-02 | `reports/deviation_and_limitation_register.md` | `The generator behind \`experiment_status_table.md\` §1 still writes the **old, wrong** objective numbering; only the rendered file was corrected.` | `The generator behind \`experiment_status_table.md\` §1 was patched; the corrected O1-O7 scheme, the objective-numbering context note, the per-objective statuses and the corrected narrative-availability row are now produced by the generator, and the committed table is reproducible by it.` | 1 |
| P-R4-03 | `reports/release_checklist.md` | `\| Corrections survive regeneration \| **FAIL** — B4 \|` | `\| Corrections survive regeneration \| **PASS** — B4 closed; the patched generator reproduces the committed §1/§6 byte-stably \|` | 1 |

**Pre-apply gate (must be satisfied by the authorised session, not by Session 23H):** every `find`
string above must occur exactly the stated number of times in the file *at the time of the apply*.
If any count differs, the patch must be re-derived, not forced. The counts recorded here were
measured against the entry state of Session 23H.

## 6. RQ2 coverage clause — disposition

### 6.1 What the evidence can and cannot establish

**The RQ2 disposition does not change: `not_identifiable`.** It is recorded in
`reports/adjudication_v2/rq_verdicts.json:26`, `reports/rq_adjudication.md:18, 58`,
`configs/conditions/index.json` (`rq2_status.label`), `configs/preregistration_v2.md:336, 439-453,
753-754, 770-771`, the candidate claim matrix (C006, U004) and the candidate manuscript
(lines 155, 173).

It rests on two independent grounds, **neither of which is the redundancy clause**:

1. **Three-factor confound.** C3 vs C2 varies `guideline_supplied`, `generation_mode` and
   `seed_bank` jointly, so the contrast estimates their joint effect
   (`reports/adjudication_v2/rq_verdicts.json:35`; `configs/conditions/index.json`).
2. **Empty comparator bank.** C2's committed bank is empty, so no downstream quantity is
   computable for it at all (`reports/adjudication_v2/rq_verdicts.json:35`;
   `reports/rq_adjudication.md:85-99`).

The Session 23A record says so explicitly
(`reports/session23a_claim_corrections.json:40`): "The H2 primary verdict (not_identifiable) does
not rest on the clause."

**What the evidence CAN establish:**

- Guideline conditioning raises covered criteria from **2/7 to 3/7** (0.286 → 0.429) on genuinely
  distinct banks (C2_unpruned vs C3) — measured, and arithmetically correct.
- Mean absolute redundancy on those banks rises from **0.0334 to 0.1338**, which is **above** the
  full seven-concept bank's **0.1095**. The three values are all correct; the comparison
  ("both are below") is what is false.
- The 2/7 → 3/7 coverage shift is, under the enforced 1:1 concept↔criterion bijection over 7
  criteria, **identically a one-concept bank-size difference**. Coverage is `bank_size/7` by
  construction (`src/concept_cbm/schema.py:365-383`;
  `src/concept_cbm/confirmatory.py:481-503`; verified for all six banks by
  `scripts/session23a_remediation_verify.py:264-279`).

**What the evidence CANNOT establish:**

- Whether a 0.0334 → 0.1338 redundancy rise is a **"material"** increase. The term appears in the
  H2 hypothesis text (`Final_Research_Proposal_Guideline_Conditioned_CBM.md:95`), its quotations,
  and the prereg estimand table (`configs/preregistration_v2.md:336`) — **never with a number**.
  The nearest preregistered redundancy quantities are the duplicate-definition pruning threshold
  R3 = 0.90 and the observed maximum 0.255, both far above 0.1338 and neither an H2 decision
  threshold.
- Any statement that the guideline bank is *better curated*, more *clinically complete*, or
  *equivalent* to the full checklist. Coverage measures vocabulary coverage, not clinical
  validity; redundancy is statistical similarity and does not establish that two concepts are
  interchangeable (`reports/adjudication_v2/h2_analysis.json:165`).
- Any causal effect of guideline conditioning on concept quality. That is the question RQ2 asks
  and the question the design cannot answer.

**Consequence for H2's disjunct.** H2 is a disjunction: "outperform the unconstrained LLM-generated
bank on concept-level performance for concepts with suitable ground-truth annotations, **or** improve
guideline coverage without materially increasing redundancy." The performance clause has no
evaluable comparator. The coverage clause is met on distinct banks. The redundancy clause of the
second disjunct was asserted as met on a false comparison. Once corrected, the disjunct label
`"finding": "supported"` **cannot stand as a single word**, because half of it was supported by a
false statement and the other half has no preregistered threshold to judge it against.

**This is a support-level defect, not a verdict-level defect. RQ2 remains `not_identifiable`, and
H2 remains `not_identifiable`.** `reports/session23a_issue_remediation.md:30` states the same:
"the H2 coverage-disjunct support sentence loses its redundancy half as written; the H2 primary
verdict (not_identifiable) does not rest on it and is unchanged."

### 6.2 Recommended replacement wording (author decision D2)

Three parts, applied together.

**Part 1 — the R1 evidence string.** Verbatim from `reports/session23a_claim_corrections.json:39`:

> while the bank's mean absolute redundancy rises from 0.0334 to 0.1338. That is above the full
> seven-concept bank's 0.1095, so the guideline bank is more redundant than both the unconstrained
> bank and the complete checklist.

**Part 2 — the R3 identity, appended.** Verbatim from
`reports/session23a_claim_corrections.json:101`:

> The 0.571 coverage deficit equals 4/7: with one criterion per concept, it is identically the
> four-concept bank-size deficit. The only coverage comparison that holds bank size apart is the
> distinct-bank disjunct (C2_unpruned 2/7 -> C3 3/7).

**Part 3 — the split disjunct label**, replacing `"finding": "supported"`:

> coverage gain supported on distinct banks; the "without materially increasing redundancy" half is
> not established (no preregistered threshold for "materially"; the observed rise is 0.0334 →
> 0.1338, above the full bank's 0.1095)

**Why Part 3 is a split and not a wholesale downgrade.** The coverage gain (2/7 → 3/7) is
measured and real; downgrading it wholesale would overstate the loss. Why Part 3 is not left
alone: the label as written asserts a redundancy half that a false comparison was supporting, and
the record offers no threshold against which a corrected rise could be judged. The split label
states what was measured, states what was not established, and asserts nothing that the evidence
does not carry. It contains **no** claim that the rise is immaterial — only that materiality is
not decidable from the record.

**No replacement wording is proposed for the RQ2 verdict string.** It is `not_identifiable` and it
stays `not_identifiable`.

### 6.3 The frozen-bundle limb — what is proposed instead of an in-place edit

The frozen clause renders at four locations in the frozen bundle
(`reports/adjudication_v2/rq_verdicts.json:65`, `reports/adjudication_v2/h2_analysis.json:164`,
`reports/adjudication_v2/hypothesis_verdicts.json:177`, and the superseded `reports/adjudication/`
mirror). **None of them may be edited in place.** The proposed action is:

1. **Record the defect in a new, non-frozen artifact** — a new
   `reports/rq2_coverage_clause_defect_record.json` (or an extension of
   `reports/session23a_claim_corrections.json`) stating: the artifact and locator; the unchanged
   frozen sha256 values; the false clause quoted verbatim; the corrected clause quoted verbatim;
   the corrected disjunct label; and the statement that the RQ2 disposition is unchanged and why.
2. **Re-render into a new namespace if a truthful rendering is required.** The generator is already
   fixed (`scripts/build_adjudication.py:257-286`, `b3_finding()`); any re-render must write to a
   new path, leaving `reports/adjudication_v2/` byte-identical and cross-labelled as superseded.
   This is the same pattern Session 23F used for the C1_nn adjudication
   (`paper/session23f_p0_remediation_report.md:67`). It creates a new analysis artifact and needs
   separate authorisation.
3. **Reword A06's second limb** so the register does not instruct a prohibited action: replace
   "additionally correct the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause" with
   "record the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause as a known defect and
   re-render the corrected clause into a new namespace; do not edit `reports/adjudication_v2/*` in
   place".

## 7. Hash-pin dependency — why five rows are not `READY` today

`reports/final_research_verdict.md` (living document #5) is byte-pinned by name and digest in
three ledgers and asserted by two test modules:

| Assertion site | What it asserts |
|---|---|
| `tests/test_session19_audit.py:157-162` | For every entry in `living_documents_as_found`, `sha256(file) == entry["sha256"]` |
| `tests/test_session20_gate.py:200-205` | Same assertion, over the same ledger shape |
| `scripts/session19_audit_verify.py:332-336` | `living_ok` check over the Session-19 ledger |
| `scripts/session20_gate_verify.py:381-385` | `living_ok` check over the Session-20 ledger |
| `scripts/session22_audit_verify.py` `ENTRY_HASHES` | `reports/final_research_verdict.md` → `35049392653df54dedf1ebcb111f58da8da060d9a14ef2a61a8d94ded3d33c55`; also `reports/experiment_status_table.md` → `fcea126f…`, `environment.lock` → `1017473f…`, `README.md` → `b1fd8af9…`, `reports/session20_gate_assessment.json` → `90c940f0…`, `reports/session21_faithfulness_results.json` → `60484868…` |
| `scripts/session23a_remediation_verify.py` `ENTRY_HASHES` | Byte-identical six-file map to the above |

The two verifier maps are enforced by `tests/test_session22_audit.py:48-52` and
`tests/test_session23a_remediation_test.py:47-51` (via `tests/test_session23a_remediation.py:47-51`).

**Consequence: A06 cannot be closed by editing the nine documents alone.** Applying rows 6, 8, 9,
11 and 20 breaks at least four test modules until the pins and the Session-18/19/20/21/22 ledgers
are re-issued in the same pass. `reports/session23a_claim_corrections.json:187-189` records the
same dependency: "re-pinning the Session-18/20 suites to the post-commit HEAD is deferred: the
session18 ledger hashes its verifier script, so re-pinning requires re-issuing that session's
ledger alongside a future commit."

**All six pinned digests currently match the files on disk** (verified in Session 23H).

**Required before any apply step (author approval, D5-adjacent):**

1. Re-issue the `living_documents_as_found` entries in the Session 19, 20 and 21 ledgers with the
   post-edit digests of `reports/final_research_verdict.md` and
   `reports/experiment_status_table.md`.
2. Re-issue the two `ENTRY_HASHES` maps in `scripts/session22_audit_verify.py` and
   `scripts/session23a_remediation_verify.py`.
3. Re-issue the Session-18 consolidation ledger, which hashes its own verifier script.
4. Confirm `scripts/session22_audit_verify.py`'s `environment_lock` check still expects exactly
   134 pinned distributions — a change to `environment.lock` would break it. **No patch in this
   plan touches `environment.lock`.**

## 8. Author-approval requirements

| ID | Decision | Needed for | Recommended default |
|---|---|---|---|
| **D2** | A06's frozen-bundle limb, and the split disjunct label | Rows 27–28 of the mapping table | Record the defect in a new non-frozen artifact; re-render only under separate authorisation; apply the split label to the six living documents |
| **D5** | The R2 realisation form: add the body paragraph to the candidate manuscript, or change the ledger cell to say the treatment is implicit | Rows 8–10 and the candidate-manuscript defect F-23H-02 | Add the body paragraph. It is the correction that prevents a reader concluding the agent's bank is worse on concept accuracy |
| **D5-adjacent** | Re-issuing the Session 18–22 hash pins in the same pass as the nine edits | Rows 6, 8, 9, 11, 20 | Re-issue the pins in the same pass; do not leave the tree in a state where the pins are stale |

Everything else in the mapping table is mechanical and needs no new author judgement, provided the
author accepts the R5 wording correction from finding F-23H-12 (the attribution wording change
from "pre-existing from commit 54f2a25" to "caused by commit 54f2a25", and the disclosure that no
raw pytest log exists for the 788/2 result).

## 9. Verification procedure for a future authorised apply step

1. Assert the entry digests of all nine documents match the values recorded in
   `reports/session23h_hash_ledger.json` → `preserved_artifacts`.
2. For each patch, assert `count(find) == expected_occurrences` in the target file.
3. Apply the patch; assert `count(find) == 0` and `count(replace) == expected_occurrences`.
4. Re-scan the nine documents for the superseded wording. The scan must return zero for:
   "both below the full", "below the full seven-concept bank's 0.1095", "still below the full bank",
   "below the full bank's 0.1095", "Agent worse by 0.0714", "Agent worse by 0.571", "SE 0.449",
   "568 tests pass", "confirm 568 passed", "568 passed", "**FAIL** — B4", and the two S-f stability
   sentences.
5. Assert the frozen bundle digests are **unchanged**:
   `reports/adjudication_v2/h2_analysis.json` = `ca857d1f…`,
   `reports/adjudication_v2/rq_verdicts.json` = `469e0f34…`.
6. Assert the RQ2 verdict string `not_identifiable` is unchanged in every touched file, and that
   the H2 verdict `not_identifiable` is unchanged.
7. Re-issue the hash pins per §7, then re-run the four affected test modules
   (`tests/test_session19_audit.py`, `tests/test_session20_gate.py`,
   `tests/test_session22_audit.py`, `tests/test_session23a_remediation.py`) — **in a separately
   authorised test session**, not in the apply session.
8. Re-issue the Session 18–22 ledgers and the new Session 23H+ ledger.

## 10. Explicit non-actions in Session 23H

- **No living document was edited.** All nine remain byte-identical to their entry state.
- **No correction was applied.** Every patch above is a proposal.
- **No frozen artifact was edited.**
- **No hash pin was re-issued.**
- **No test was run.** The verification procedure in §9 was written, not executed.
- **No experiment, adjudication, training, inference, benchmark, or figure was run.**
- **No restricted artifact was accessed.**
