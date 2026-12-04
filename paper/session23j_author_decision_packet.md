# Session 23J — Author Decision Packet

**Session:** 23J (decision-preparation only)
**Entry/exit HEAD:** `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
**Mode:** documentation-only decision preparation. **No correction was applied to any tracked
living document. No predecessor was edited. No frozen artifact was edited. No test, experiment,
training, inference, adjudication, benchmark, figure generation, or held-out-label read occurred.
No external communication was sent. No Git history was mutated.**

| Decision | Status |
|---|---|
| **Manuscript submission** | **NOT CLEARED** |
| **Public artifact release** | **NOT CLEARED** |
| **D2** (A06 frozen-bundle limb + RQ2 disjunct label) | **AWAITING AUTHOR APPROVAL** — recommended default recorded below, not decided |
| **D7** (C014 `permitted_wording` / Session 23A R2 `restatement` wording) | **AWAITING AUTHOR APPROVAL** — recommended replacement recorded below, not applied |

> ## Nothing in this packet has been approved or applied.
> This document records the *exact* choice each decision requires, the evidence, the
> alternatives, and the consequences of each. Where the record does not establish a decision,
> the decision is presented explicitly as awaiting author approval. A prior session's
> *recommendation* is not a decision and is not treated as one here.

---

## 1. How to use this packet

Two decisions block the A06 living-document correction pass:

| ID | Decision | Blocks | Section |
|---|---|---|---|
| **D7** | Whether the unsupported "four highest-accuracy concepts" clause is corrected in the two artifacts that carry it, and in how many further artifacts | A06 (D7/C014 reconciliation), A10 residual | §2 |
| **D2** | How A06's frozen-bundle limb is reconciled with the frozen-artifact rule, and what the RQ2 coverage disjunct is labelled | A06 (rows 27-28), A12 | §3 |

Section §4 records the other open author decisions so that none is dropped between sessions.
Section §5 is the sign-off table.

Each decision section ends with a **decision record block** intended to be filled in by the
author. Until that block is completed and the packet is acted on, nothing changes.

---

## 2. D7 — the unsupported "four highest-accuracy concepts" clause

### 2.1 The exact current wording, and where it is

**Artifact 1 — `paper/session23g_candidate_claim_matrix.json`, claim `C014`, field
`permitted_wording` (line 482).** Current value, verbatim:

> `composition fact; paired value exactly zero; the macro drop is mechanically guaranteed because pruning removed the four highest-accuracy concepts`

**Artifact 2 — `reports/session23a_claim_corrections.json`, issue `R2`, field
`correction.restatement` (line 70).** Current value, verbatim:

> On the three concepts the guideline and full banks share, the fitted heads are identical and the paired concept-accuracy difference is exactly 0.0 (se 0.0, CI [0.0, 0.0], p = 1.0). The recorded 0.0714 is the difference between C1's seven-concept macro (0.7464) and C3's three-concept macro (0.6750); identically, 0.0714 = (4/7) x (0.8000 - 0.6750), where 0.8000 is the mean accuracy of the four concepts guideline pruning removed and 0.6750 that of the three retained. **Pruning removed the four highest-accuracy concepts, so the macro drop is mechanically guaranteed.**

The disputed clause is the final sentence in Artifact 2 and the subordinate clause
`because pruning removed the four highest-accuracy concepts` in Artifact 1.

### 2.2 Why the clause is unsupported

The source of record is `reports/prospective_v2/concept_quality.csv` (C1 rows, n = 80 per
concept). Guideline pruning (R2) removed `streaks`, `pigmentation`, `regression_structures` and
`vascular_structures`; it retained `pigment_network`, `dots_and_globules` and
`blue_whitish_veil`.

| Concept | Accuracy | f1_macro | Pruning outcome |
|---|---:|---:|---|
| `vascular_structures` | 0.9125 | 0.50815 | removed |
| `blue_whitish_veil` | 0.85 | 0.657143 | **retained** |
| `regression_structures` | 0.8 | 0.632606 | removed |
| `pigmentation` | 0.7625 | 0.683872 | removed |
| `streaks` | 0.725 | 0.593137 | removed |
| `pigment_network` | 0.625 | 0.540447 | **retained** |
| `dots_and_globules` | 0.55 | 0.526728 | **retained** |

Two facts falsify the clause:

1. **The removed set is not C1's four highest-accuracy concepts.** `blue_whitish_veil` (0.85) is
   the **second** most accurate concept in C1 and was **retained**, while `streaks` (0.725) is the
   fifth most accurate and was **removed**.
2. **The removed set is not C1's four highest-`f1_macro` concepts either.** By `f1_macro` the
   order is `pigmentation` 0.683872, `blue_whitish_veil` 0.657143, `regression_structures`
   0.632606, `streaks` 0.593137, `pigment_network` 0.540447, `dots_and_globules` 0.526728,
   `vascular_structures` 0.50815. `blue_whitish_veil` is again second and retained, and
   `vascular_structures` — the *lowest* by `f1_macro` — was removed.

### 2.3 What the record *does* support, and what must be preserved

**Supported.** The removed set's **mean** per-concept accuracy (0.8000) exceeds the retained
set's **mean** per-concept accuracy (0.6750). This is the comparison the composition identity
actually rests on, and it is arithmetically sufficient for the "mechanically guaranteed"
conclusion: the C1 seven-concept macro is `(4 x 0.8000 + 3 x 0.6750) / 7 = 0.746429`, the C3
three-concept macro is `0.675000`, and the difference is exactly
`(4/7) x (0.8000 - 0.6750) = 0.071429`. The "mechanically guaranteed" wording is therefore
supportable **on the set-mean basis**, and only on that basis.

**Must be preserved unchanged by any D7 outcome:**

| Preserved item | Value | Source |
|---|---|---|
| R2 paired estimand | exactly **0.0** (se 0.0, CI [0.0, 0.0], p = 1.0); per-case discrete predictions bit-identical on all 80 test cases | `reports/session23a_claim_corrections.json` R2 `restatement` / `verification`; verifier check `r2_shared_concept_identity` = `passed`; independently corroborated read-only by byte comparison of `experiments/prospective_v2/checkpoints/C1.npz` vs `C3.npz` (Session 23I §6) |
| Composition identity | `0.7464 - 0.6750 = (4/7) x (0.8000 - 0.6750) = 0.0714` | same R2 record `identity`; re-derived from `reports/prospective_v2/concept_quality.csv` |
| C014 `claim_text` | unchanged | `paper/session23g_candidate_claim_matrix.json` C014 — the clause under review is in `permitted_wording`, not in `claim_text` |
| C014 `statistics` | `paired_shared_concept_diff` 0.0, `paired_se` 0.0, `paired_ci` [0.0, 0.0], `paired_p` 1.0, `removed_concepts_mean_accuracy` 0.8, `retained_concepts_mean_accuracy` 0.675 | same |
| C014 `prohibited_wording` | unchanged | same |
| R2 `severity`, `status`, `summary`, `verification`, `affected_claims` | unchanged | `reports/session23a_claim_corrections.json` R2 |
| RQ2 / H2 dispositions | unchanged | `reports/adjudication_v2/rq_verdicts.json`; `reports/adjudication_v2/hypothesis_verdicts.json` |

**A D7 outcome changes one clause in one field of one artifact. It changes no number, no
interval, no p-value, no sample size, no identity, and no verdict.**

### 2.4 Recommended replacement wording

**Recommended default: approve the correction, with the wording below.**

**Artifact 1 — `paper/session23g_candidate_claim_matrix.json`, C014 `permitted_wording`:**

> current: `composition fact; paired value exactly zero; the macro drop is mechanically guaranteed because pruning removed the four highest-accuracy concepts`
>
> proposed: `composition fact; paired value exactly zero; the macro drop is mechanically guaranteed because the four removed concepts had a higher mean per-concept accuracy (0.8000) than the three retained (0.6750)`

**Artifact 2 — `reports/session23a_claim_corrections.json`, R2 `correction.restatement`** — replace
only the final sentence; the preceding two sentences stay byte-identical:

> current final sentence: `Pruning removed the four highest-accuracy concepts, so the macro drop is mechanically guaranteed.`
>
> proposed final sentence: `The four removed concepts had a higher mean per-concept accuracy than the three retained, so the macro drop is mechanically guaranteed.`

The `0.8000` and `0.6750` values are already named in the sentence immediately above the
disputed one, so the replacement does not need to repeat them; the values are repeated in the
C014 field because that field is read standalone.

**Why the set-mean formulation and not a weaker hedge.** The set-mean comparison is the
comparison the identity is built on; it is exactly true, it is verifiable in one line from the
committed CSV, and it carries the same "mechanically guaranteed" conclusion. A hedge such as
"pruning removed a set of comparatively accurate concepts" would assert a comparison the record
does not support either, because the removed set is not top-ranked on any per-concept measure.

**Why the recommendation is not a licence to edit.** See §2.6.

### 2.5 The full propagation inventory of the clause

The clause is not confined to the two artifacts D7 names. A repository-wide search for
`highest-accuracy` / `highest accuracy` returns **15 occurrences across 12 files**. Three of
those occurrences *quote the clause in order to characterise it as defective* and must not be
changed. The remaining **12 occurrences across 11 files** affirm the clause.

**2.5.1 Defect-characterising quotations — NOT to be edited**

| # | Path | Line | Why it stays |
|---|---|---:|---|
| 1 | `paper/session23i_consistency_checklist.md` | 52 | F-23I-01's finding text. It quotes the clause *to say it is unsupported*. Changing it would destroy the finding. |
| 2 | `reports/session23i_execution_report.md` | 225 | F-23I-01's finding text, same reason. |
| 3 | `reports/session23i_execution_report.md` | 238 | F-23I-01's finding text, same reason. |

**2.5.2 Affirmative occurrences of the clause — 12 occurrences, 11 files**

| # | Path | Line | Git status | Relationship to D7 |
|---|---|---:|---|---|
| 4 | `paper/session23g_candidate_claim_matrix.json` | 482 | untracked | **Named by D7.** C014 `permitted_wording`. |
| 5 | `reports/session23a_claim_corrections.json` | 70 | **tracked** | **Named by D7.** R2 `correction.restatement`. |
| 6 | `paper/session23b_claim_evidence_matrix.json` | 322 | **tracked** | C014 `permitted_wording` in the Session 23B generation. Same defect, earlier generation. |
| 7 | `paper/session23d_claim_evidence_matrix.json` | 464 | untracked | C014 `permitted_wording` in the Session 23D generation. |
| 8 | `paper/session23e_claim_audit.json` | 489 | untracked | C014 `permitted_wording` in the Session 23E generation. |
| 9 | `paper/session23h_living_document_patch_plan.md` | 162 | untracked | The `R2_RESTATEMENT` constant — a verbatim copy of the Session 23A restatement, used as the `replace` payload for patch `P-R2-02`. |
| 10 | `paper/session23h_author_decision_log.md` | 240 | untracked | The D5 "proposed body text", quoted verbatim from the Session 23A R2 `restatement`. |
| 11 | `reports/session23a_issue_remediation.md` | 35 | **tracked** | "the four pruned concepts were the four highest-accuracy ones". Session 23A predecessor. |
| 12 | `reports/session22_issue_register.json` | 43 | **tracked** | "R2 removed exactly the 4 highest-accuracy concepts". Session 22 predecessor. |
| 13 | `reports/scientific_failure_analysis.md` | 22 | **tracked** | "R2 removed exactly the four highest-accuracy concepts, so the drop is mechanically guaranteed." |
| 14 | `reports/scientific_failure_analysis.md` | 170 | **tracked** | "R2 removed **exactly the four highest-accuracy concepts**." |
| 15 | `reports/scientific_failure_analysis.md` | 424 | **tracked** | M1 row: "R2 removed the 4 highest-accuracy concepts (0.800 vs 0.675)". |

**Materiality of the wider footprint.** Six of the eleven files are **tracked** at HEAD, so the
unsupported clause is present in the pushed state. `reports/scientific_failure_analysis.md` is
also one of the two `source_artifacts` named by C014 itself, and it carries the Session 23A
**C-1 withdrawal** that the Session 23A record states "stands as the recorded withdrawal"
(`reports/session23a_claim_corrections.json` R2 `unresolved_dependencies`). Correcting the
clause inside that document must not disturb the withdrawal.

### 2.6 The scope sub-decision

Because the clause propagates, D7 has a scope dimension. Both options below are legitimate and
the record does not choose between them.

| Option | Scope | Consequence |
|---|---|---|
| **D7-a (narrow)** | Correct only the two artifacts D7 names: `paper/session23g_candidate_claim_matrix.json` C014 `permitted_wording` and `reports/session23a_claim_corrections.json` R2 `correction.restatement` | The two named artifacts stop asserting an unsupported claim. **Ten further affirmative occurrences remain**, six of them in tracked files at HEAD, and one of them (`reports/scientific_failure_analysis.md`) is a named `source_artifacts` entry of C014. The `R2_RESTATEMENT` constant in the 23H patch plan would then carry a clause that contradicts the corrected Session 23A record, and the `P-R2-02` patch would apply that contradictory text to `reports/final_research_verdict.md`. |
| **D7-b (extended)** | Correct all 12 affirmative occurrences, with the 3 defect-characterising quotations left untouched | Every affirmative occurrence in the repository is evidence-supported. Requires editing **five tracked** files (items 5, 6, 11, 12, 13-15) — four of which are Session 22/23A predecessors — and therefore requires an authorisation that permits editing predecessors, or an explicit decision to supersede rather than edit them. |

**The two options are not equivalent in cost, and the record does not make the choice.** D7-a
is a one-line-per-artifact change to two files. D7-b is a ten-location change across eleven
files, five of them tracked, four of them predecessors.

**A note on the P-R2-02 dependency.** Whichever option is chosen, the `R2_RESTATEMENT` constant
at `paper/session23h_living_document_patch_plan.md:162` must be brought into agreement with the
corrected Session 23A wording before `P-R2-02` is applied, or the apply pass will write the
defective clause into `reports/final_research_verdict.md`. Under D7-a that means correcting the
constant without correcting its source, which leaves the patch plan internally inconsistent. This
is the strongest practical argument for D7-b, and it is offered as evidence, not as a decision.

### 2.7 What has **not** been done

- `paper/session23g_candidate_claim_matrix.json` was **not** modified. It remains byte-identical
  to its recorded digest `805cc5a8…` (`reports/session23h_hash_ledger.json` -> `preserved_artifacts`).
- `reports/session23a_claim_corrections.json` was **not** modified.
- No other occurrence of the clause was modified.
- No wording has been changed anywhere in the repository on the strength of this packet.
- The claim matrix remains the authority for C014's `claim_text`, `statistics`,
  `prohibited_wording`, `verification_status` and `limitations`, all unchanged.

### 2.8 Decision record — D7

> **D7 decision:** ☐ D7-a (narrow: the two named artifacts) ☐ D7-b (extended: all 12
> affirmative occurrences) ☐ Defer
>
> **If D7-a or D7-b is selected, is the recommended wording in §2.4 approved verbatim?** ☐ Yes
> ☐ No — alternative wording attached: ______
>
> **Is editing Session 22 / Session 23A predecessor files authorised** (required for D7-b)? ☐ Yes
> ☐ No — in which case D7-b must be executed as a supersession record rather than an in-place
> edit, and that alternative must be stated by the author.
>
> **Author:** ______ **Date:** ______

---

## 3. D2 — A06's frozen-bundle limb and the RQ2 disjunct label

### 3.1 The exact choice required

A06 asks for two things (`paper/session23e_action_register.md:26`):

> Apply the Session 23A corrections R1–R7 **in place** to the nine living documents (currently
> sidecar-only); **additionally correct the frozen RQ2 `coverage_disjunct_on_distinct_banks`
> clause** that still reads "Both are below the full seven-concept bank's 0.1095"

The second limb instructs an in-place edit of a frozen artifact. The governing provenance rule
says the opposite:

> Frozen artifacts (`reports/adjudication_v2/*`, `reports/prospective_v2/*`,
> `experiments/prospective_v2/*`) are authoritative for what was executed and are preserved
> byte-identically; **defects inside them are recorded, not rewritten.**
> — `reports/session23a_claim_corrections.json:8`, reinforced at `:9`, `:29`,
> `reports/session23a_issue_remediation.md:108`, `paper/session23d_unresolved_items.md:15-17`

D2 therefore requires **two** separable decisions:

- **D2-a — the reconciliation.** How is A06's frozen-bundle limb brought into line with the
  frozen-artifact rule?
- **D2-b — the label.** What replaces `"finding": "supported"` on the RQ2 coverage disjunct in
  the six living documents?

**D2-b depends on D2-a only in the sense that both must be decided before the A06 apply pass can
close. The split label does not require the frozen bundle to be re-rendered.**

### 3.2 The frozen-adjudication constraint, stated precisely

| Constraint | Consequence |
|---|---|
| `reports/adjudication_v2/*` is authoritative for what was executed | The bundle records the run-1 adjudication: seed 5, started 2026-10-12T19:24:28, H3 `holm_after_correction: 10` |
| The bundle is preserved byte-identically | Its six digests must be unchanged after any session: `h2_analysis.json` `ca857d1f…`, `hypothesis_detail.json` `bc4a9675…`, `hypothesis_verdicts.json` `ca11da81…`, `rq_verdicts.json` `469e0f34…`, `seed_level_tests.json` `7e458684…`, `seed_resolution.json` `a3aabe77…` |
| Defects inside frozen artifacts are **recorded, not rewritten** | A corrected clause may be **rendered** into a new namespace; it may not be **written over** the frozen bytes |
| The superseded `reports/adjudication/` mirror is also frozen | It is not an available editing target either |

**No frozen verdict or adjudication artifact may be edited in place under any D2 option.** The
options below differ in what is done *instead*, never in whether the frozen bytes change.

### 3.3 The evidence

**The false clause.** `reports/adjudication_v2/rq_verdicts.json:63-66`:

```json
"coverage_disjunct_on_distinct_banks": {
  "finding": "supported",
  "evidence": "Guideline conditioning raises covered criteria from 2/7 to 3/7 (0.286 -> 0.429) while the bank's mean absolute redundancy rises only from 0.0334 to 0.1338. Both are below the full seven-concept bank's 0.1095, so the guideline bank is more redundant than the unconstrained one but less than the complete checklist."
}
```

The three redundancy values are all correct (`reports/adjudication_v2/h2_analysis.json` ->
`B3_coverage_redundancy.rows`, verified in Session 23J):

| Bank | Coverage | Mean abs. redundancy | Max abs. redundancy | n_pairs |
|---|---:|---:|---:|---:|
| `C2_unpruned` | 0.2857 | **0.0334** | 0.0334 | 2 |
| `C3` | 0.4286 | **0.1338** | 0.1961 | 6 |
| `C1` | 1.0 | **0.1095** | 0.2777 | 42 |

**The comparison is false:** C3 (0.1338) is **above** C1 (0.1095), not below it. The coverage
half (2/7 -> 3/7) is arithmetically correct. Under the enforced 1:1 concept-criterion bijection
over 7 criteria, coverage is identically `bank_size/7`, so the coverage shift is a one-concept
bank-size difference and not a curation-quality measure.

**The verdict does not rest on the clause.** RQ2 = `not_identifiable` rests on two independent
grounds, neither of which is the redundancy clause: the three-factor confound (C3 vs C2 varies
`guideline_supplied`, `generation_mode` and `seed_bank` jointly) and the empty C2 committed bank.
`reports/session23a_claim_corrections.json:40` states: "The H2 primary verdict (not_identifiable)
does not rest on the clause."

**There is no preregistered threshold for "materially".** The term appears in the H2 estimand
text and in ordinary prose throughout `configs/`, `reports/`, `src/` and `scripts/`, but in
every instance it is used as an ordinary adverb ("materially lower", "materially above") and
**never with a number**. The nearest preregistered redundancy quantities are the
duplicate-definition pruning threshold R3 = 0.90 and the observed maximum 0.255
(`configs/preregistration_v2.md:291`), both far above 0.1338, and neither is an H2 decision
threshold.

**Consequence.** Once the comparison is corrected, the single-word label `"supported"` cannot
stand: one half of it rested on a false comparison, and the other half has no preregistered
threshold against which to judge it. This is a **support-level** defect, not a verdict-level
defect. **RQ2 remains `not_identifiable` and H2 remains `not_identifiable`.**

### 3.4 The options and their consequences

| Option | What it does | Consequence |
|---|---|---|
| **A. Edit the frozen bundle in place** (A06 as literally written) | Rewrites `reports/adjudication_v2/rq_verdicts.json:63-66` and, for a consistent rendering, `h2_analysis.json:164` and `hypothesis_verdicts.json:177`; the superseded `reports/adjudication/` mirror carries the same clause | **Violates the governing provenance rule.** Destroys the bundle's authority as the record of what was executed. Invalidates the six recorded digests and every ledger that cites them. A partially-edited bundle is also self-inconsistent — the mirror, the CSV and the generator would no longer agree. **Not recommended; not proposed.** |
| **B. Defect record + new-namespace re-render + split label** | (i) `reports/adjudication_v2/*` untouched; (ii) a **new**, non-frozen artifact records the defect (artifact + locator, unchanged frozen digests, false clause verbatim, corrected clause verbatim, corrected label, and the statement that the RQ2 disposition is unchanged and why); (iii) if a truthful rendering is required, the already-fixed generator (`scripts/build_adjudication.py:257-286`, `b3_finding()`) re-renders into a **new namespace**, with the old artifact left intact and cross-labelled superseded; (iv) the six living documents receive the R1 `new_clause`, the R3 identity and the split disjunct label; (v) A06's second limb is reworded so the register stops instructing a prohibited action | **The frozen bundle stays byte-identical and verifiable.** Creates one new non-frozen artifact. The re-render is a **new analysis artifact** and needs its own authorisation; it is optional — the defect record alone satisfies the rule. The pattern is the one Session 23F used for the C1_nn adjudication (`paper/session23f_p0_remediation_report.md:67`). |
| **C. Defect record only; leave the label alone** | (i) and (ii) as in B, but the six living documents keep `"finding": "supported"` | The false clause is recorded but the **label continues to assert a redundancy half that a false comparison was supporting**. The record offers no threshold against which a corrected rise could be judged, so the label stays unjudgeable. Leaves the defect live in the reader-facing documents. |
| **D. Defect record + wholesale downgrade of the coverage disjunct** | The coverage disjunct is relabelled not-supported in its entirety | **Overstates the loss.** The coverage gain (2/7 -> 3/7) is measured and real. A wholesale downgrade asserts that the coverage half is not established, which the evidence contradicts. |

### 3.5 Recommended default

**Option B — defect record plus new-namespace re-render, split label in the six living
documents, RQ2 stays `not_identifiable`.** This is the Session 23H recommendation
(`paper/session23h_author_decision_log.md:80-129`); it is recorded here as a **recommendation
that has not been approved**.

**The split label, verbatim, replacing `"finding": "supported"`:**

> coverage gain supported on distinct banks; the "without materially increasing redundancy"
> half is not established (no preregistered threshold for "materially"; the observed rise is
> 0.0334 -> 0.1338, above the full bank's 0.1095)

**Why a split and not a wholesale downgrade.** The coverage gain is measured and real;
downgrading it wholesale would overstate the loss. **Why the label cannot be left alone.** As
written it asserts a redundancy half that a false comparison was supporting, and the record
offers no threshold against which a corrected rise could be judged. The split label states what
was measured, states what was not established, and asserts nothing the evidence does not carry.
It does **not** claim the rise is immaterial — only that materiality is not decidable from the
record.

**The R1 evidence string and R3 identity, applied with the split label:**

> R1: while the bank's mean absolute redundancy rises from 0.0334 to 0.1338. That is above the
> full seven-concept bank's 0.1095, so the guideline bank is more redundant than both the
> unconstrained bank and the complete checklist.
>
> R3: The 0.571 coverage deficit equals 4/7: with one criterion per concept, it is identically
> the four-concept bank-size deficit. The only coverage comparison that holds bank size apart is
> the distinct-bank disjunct (C2_unpruned 2/7 -> C3 3/7).

**Explicitly not proposed.** No change to the RQ2 verdict string. It is `not_identifiable` and
it stays `not_identifiable`. No concept-bank size or coverage figure is presented as evidence of
curation quality.

### 3.6 Status

**D2 is AWAITING AUTHOR APPROVAL.** The record does not establish a decision.

`paper/session23h_author_decision_log.md:6-9` states that every entry in that log is a
recommendation, not an approved decision, and that nothing in it has been approved by the
author, applied to any artifact, or acted on. Session 23I re-recorded D1 and D5 as still open
and adopted D5's recommended default only under the separate A10 authorisation
(`reports/session23i_execution_report.md` §8). **No authorisation covering D2 has been recorded
in any session read during Session 23J.** D2 is therefore presented here as a decision that has
not been made.

### 3.7 Decision record — D2

> **D2-a (frozen-bundle limb):** ☐ Option B (defect record + optional separately-authorised
> new-namespace re-render + reword A06's second limb) ☐ Option C (defect record only, no
> re-render, no label change) ☐ Defer
>
> **D2-b (RQ2 disjunct label):** ☐ Adopt the split label in §3.5 ☐ Leave the label unchanged
> ☐ Wholesale downgrade ☐ Defer
>
> **Is a new-namespace re-render authorised now?** ☐ No — the defect record alone is sufficient
> ☐ Yes — the re-render is authorised in a separately authorised session, into a new namespace,
> leaving `reports/adjudication_v2/*` byte-identical and cross-labelled superseded
>
> **Confirm:** `reports/adjudication_v2/*` will not be edited in place under this decision.
> ☐ Confirmed
>
> **Confirm:** the RQ2 verdict string remains `not_identifiable`. ☐ Confirmed
>
> **Author:** ______ **Date:** ______

---

## 4. Other open author decisions, carried forward

Recorded so that no decision is dropped between sessions. **None of these is decided.**

| ID | Decision | Recommended default (unapproved) | Status | Owner |
|---|---|---|---|---|
| **D1** | C1_nn: dual transparent disclosure, or a provenance-preserving re-adjudication | Dual disclosure, no re-adjudication | **Recommended — not approved** | Author |
| **D2** | A06's frozen-bundle limb and the RQ2 disjunct label | Defect record + new-namespace re-render; split label in the six living documents | **Recommended — not approved** (see §3) | Author |
| **D3** | A03: send the drafted DermLIP request, or execute the removal fallback | Send the drafted request; fall back to removal if no answer arrives | **Recommended — not approved** | Author only |
| **D4** | A07 re-scoping to the three true residual gaps; withdraw the environment-lock clause | Re-scope to the three residual gaps | **Recommended — not approved** | Author |
| **D5** | R2 realisation: add the body paragraph, or correct the ledger cell | Add the body paragraph | **Adopted under the A10 authorisation in Session 23I** for the *manuscript* realisation only; the *living-document* realisation remains part of A06 | Author |
| **D6** | Committing the untracked Session 23C–23G documents | Commit in a separately authorised commit session, before any release | **Recommended — not approved** | Author |
| **D7** | The C014 / Session 23A R2 wording | Correct to the evidence-supported set-mean formulation | **Recommended — not approved** (see §2) | Author |

**A note on D5.** Session 23I adopted D5's recommended default *for the candidate manuscript
only*, under the A10 authorisation. The **living-document** realisation of R2 — the
`reports/final_research_verdict.md` and `reports/final_research_report.md` restatements — is
**still part of A06** and was explicitly not touched. D5 is therefore closed for the manuscript
and still open for the living documents.

---

## 5. Sign-off summary

| # | Decision | Status after this packet | Blocks | Author signature |
|---|---|---|---|---|
| 1 | **D7-a / D7-b** — C014 and Session 23A R2 wording, and scope | Awaiting author approval; recommended wording in §2.4 | A06 | ______ |
| 2 | **D2-a** — A06's frozen-bundle limb | Awaiting author approval; recommended default Option B in §3.4 | A06, A12 | ______ |
| 3 | **D2-b** — RQ2 disjunct label | Awaiting author approval; recommended split label in §3.5 | A06 | ______ |

**Neither D2 nor D7 is decided by this packet. No wording in this repository has been changed on
the strength of it.**

**Manuscript submission: NOT CLEARED. Public artifact release: NOT CLEARED.**
