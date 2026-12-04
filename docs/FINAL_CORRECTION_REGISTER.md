# Final correction register

This register records every correction that the final defence edition applies to the reader-facing
record, and every historical artifact that is deliberately **not** rewritten. It exists so that an
examiner can see what changed, why, and where the frozen bytes still live.

**Rule.** Frozen artifacts (`reports/adjudication_v2/*`, `reports/prospective_v2/*`,
`experiments/prospective_v2/*`) are authoritative for what was executed and are preserved
byte-identically. Defects inside them are recorded, not rewritten. The manuscript and the final
claim matrix carry the corrected reading.

---

## 1. Corrections applied in the final edition

| ID | Historical statement | Corrected statement | Where the correction lives | Frozen record |
|---|---|---|---|---|
| **R1** | The guideline bank's redundancy (0.1338) is "below" the full bank's 0.1095. | 0.1338 is **above** 0.1095. The guideline bank is more redundant than both the unconstrained bank (0.0334) and the complete checklist. | Manuscript §7.5; `paper/claim_evidence_matrix.json` | `reports/adjudication_v2/h2_analysis.json` (unchanged) |
| **R2** | "The agent is worse by 0.0714" on concept accuracy, read as a paired difference. | On the three shared concepts the fitted heads are identical and the paired difference is exactly **0.0** (se 0.0, CI [0,0], p 1.0; bit-identical predictions on 80 cases). 0.0714 is the composition fact `0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750)`. | Manuscript §7.5, §9.2; final claim matrix C014 | `reports/session23a_claim_corrections.json` (unchanged) |
| **R3** | Coverage "worse by 0.571" presented as a quality difference. | Under the enforced 1:1 concept–criterion mapping, coverage is identically `bank_size / 7`. 0.571 = 4/7 is the four-concept bank-size deficit. | Manuscript §7.5 | `reports/prospective_v2/comparisons.json` (unchanged) |
| **R6** | The S-f paired contrast `−0.0304 [−0.0650, +0.0043]` and a "stability" reading. | The shipped artifact was mis-paired. The aligned recompute is **+0.0228 [−0.0081, +0.0546]** on the same folds with identical pooled AUROCs. Both span zero; the stability prose is withdrawn. | Manuscript §6.4, §9.2, §9.3 | `reports/prospective_v2/sensitivity_grouped.json` (unchanged); sidecar in `reports/session23a_*` |
| **R7a** | "SE 0.449" for H3. | 0.449 is the **per-case standard deviation**; the SE of the mean is `0.449/√55 ≈ 0.0605`. | Manuscript §7.3 | `reports/prospective_v2/interventions/faithfulness_v2.json` (unchanged) |
| **D7** | "Pruning removed the four highest-accuracy concepts." | The removed set's **mean** accuracy (0.8000) exceeds the retained set's (0.6750). The removed set is not the top four by accuracy or by `f1_macro` (e.g. `blue_whitish_veil` 0.85 was retained; `streaks` 0.725 was removed). | `paper/claim_evidence_matrix.json` C014 `permitted_wording`; this register | Session 23A JSON preserved; historical clause recorded as superseded |
| **D2/RQ2** | The RQ2 coverage disjunct labelled simply "supported" on a false redundancy comparison. | Split label: **coverage gain supported on distinct banks** (2/7 → 3/7); the "without materially increasing redundancy" half is **not established** (no preregistered threshold; the observed rise is 0.0334 → 0.1338, above the full bank's 0.1095). RQ2 remains `not_identifiable`. | Manuscript §7.5, §9.2; final claim matrix | `reports/adjudication_v2/rq_verdicts.json` (unchanged) |
| **C014** | `permitted_wording` asserted the unsupported "four highest-accuracy" clause. | Set-mean formulation, with the 0.8000 / 0.6750 values named. | `paper/claim_evidence_matrix.json` C014 | `paper/session23g_candidate_claim_matrix.json` (preserved) |
| **H1** | (Historical reading) the CBM is "worse" than the black box. | H1 is **not testable**: the margin was withdrawn before testing. The descriptive difference is −0.0477 [−0.119, +0.0107]; the interval includes zero. | Manuscript §2.1, §7.2, §11 | `reports/adjudication_v2/hypothesis_verdicts.json` (unchanged) |
| **H4/RQ4** | (Historical reading) pruning is "equivalent". | **Confirmed as a reduction, not equivalence.** The interval [−0.0489, +0.0377] is wider than the 0.02 resolution floor. | Manuscript §7.4 | `reports/prospective_v2/comparisons.json` (unchanged) |

---

## 2. Repairs made during finalization (not scientific changes)

| Item | Change | Reason |
|---|---|---|
| Session-18 verifier HEAD pin | Accepts the pinned HEAD or a descendant (`git merge-base --is-ancestor`) | The repository moved forward after Session 18; a pinned HEAD should not make the evidence verifier fail on a legitimate descendant |
| Session-20 footprint test | Accepts declared untracked additions **or** maintenance modifications | The Session-20 files were committed after the gate; the test now checks "no undeclared session-20 artifacts" rather than "everything is untracked" |
| Session-18 / Session-20 hash ledgers | Re-issued the hashes for the two maintenance-edited files | The verifiers hash their own test/script files; the pins must follow a maintenance edit |
| README hash pins (Session 22 / 23A verifiers) | Re-issued for the new public README | The README is now the final public overview; the audit evidence artifacts remain byte-identical |
| Test suite | Two maintenance-pin failures repaired | Final suite: **788 passed, 2 skipped, 0 failed** (790 collected) |

These are maintenance changes. They do not alter any scientific number, interval, p-value, sample
size, verdict, or citation.

---

## 3. What is deliberately *not* changed

| Artifact | Why it stays |
|---|---|
| `reports/adjudication_v2/*` | Authoritative record of what was executed; six digests pinned |
| `reports/prospective_v2/*` | Frozen prospective results |
| `experiments/prospective_v2/*` | Fitted checkpoints and per-case outputs |
| `reports/session23a_claim_corrections.json` | Historical correction sidecar; the final matrix carries the D7 wording |
| `reports/scientific_failure_analysis.md` | Historical analysis; the manuscript carries the corrected reading |
| `reports/final_research_verdict.md` | Session 9 verdict; superseded by the manuscript, preserved as history |
| `docs/HISTORICAL_README.md` | Previous engineering log; not the current overview |
| `paper/session23b…session23j_*` | Superseded drafts and audit packages; the audit trail |

---

## 4. Where to find the authoritative statement

| Question | Authoritative location |
|---|---|
| What is the final claim? | `paper/manuscript.pdf` |
| What is the permitted wording for a claim? | `paper/claim_evidence_matrix.json` |
| What was executed? | `reports/adjudication_v2/`, `reports/prospective_v2/`, `experiments/prospective_v2/` |
| What was corrected and why? | This register; manuscript §9.2 |
| What remains open? | `docs/FINAL_COMPLETION_REPORT.md` §4 |

---

## 5. Integrity statement

No experiment, model fit, adjudication re-run, or held-out-label read was performed to produce the
final edition. The ten final figures are re-plots of committed artifacts. The manuscript builders
read the audited Session 23I candidate and apply only the wording, figure, and status changes
recorded here. All frozen artifact digests remain unchanged.
