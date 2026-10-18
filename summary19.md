# Session 19 Summary — Methodology and Contribution Audit

**Session outcome: audit complete — no experiment was run.** Session 19 is a read-only audit: it
traces every proposal commitment (aim, O1–O7, RQ1–RQ5, H1–H5, P1–P5) and every post-hoc declared
finding (E1–E3, structural non-identifiability, Session-16 representation limit) from claim to
evidence to verdict, re-deriving every load-bearing number from frozen artifacts. Nothing
pre-existing was touched. HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` and branch `main`
unchanged; no commit, tag, branch, reset, or stash. The two living documents
(`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) remain staged
mid-edit under the finalization workstream — byte-for-byte as found, hashes pinned in the ledger.
Additions only.

**Verification:** `scripts/session19_audit_verify.py` — **86/86 checks passed** on the final tree
(read-only by construction). Full suite: **766 passed** (757 before, the nine new tests included).
All seven Session 19 files were byte-verified after landing (this environment produced two
NUL-byte write glitches mid-session; both files were rewritten and re-verified).

## The four report artifacts

### 1. `reports/session19_methodology_contribution_audit.md` — `b113c884eb86…`
The audit itself (§1–§9): objective inventory (aim, O1–O7, RQ1–RQ5, H1–H5, P1–P5) with the
verdict table; the numbering-collision register (E3 encoder C1/C2 vs bank conditions; Session-16
H1–H6 vs proposal H1–H5; adjudication_v2 "C1"); component status (implemented / partial /
unavailable, including the corrections that narrative rendering is implemented and E3/DermLIP
appears in no living document); evidence map keyed to the 86 verifier checks; ten threats to
validity (power at n = 80/23 positives, prefix structure, no patient IDs, PD-03 guideline literal,
PD-16 agent nondeterminism, measurement history, single dataset, E3 caveats, p-value floor,
delta_min resolution); the seven claims a paper can make; eleven claims to remove or narrow; the
three next steps; and the session record. Every figure was re-derived before finalization.

### 2. `reports/session19_traceability_matrix.json` — `c8d2f0c2a86f…`
Machine-readable matrix, schema `session19_traceability_matrix/v1`: **28 claim rows** — the aim,
O1–O7, RQ1–RQ5, H1–H5, P1–P5 (23 `proposal_faithful`) plus F-E1, F-E2, F-E3, F-NI, F-S16-REP
(5 `post_hoc_declared`) — each with claim, preregistration state, implementation locus, evidence
paths, result with exact figures, verdict string, verdict source, evidence level (V1/V2/V3), and
paper usability. Usability distribution: 6 supported, 11 scoped, 3 methodological findings,
3 negative results, 1 narrow, 4 not claimable. Includes the enumerations and the
numbering-collision section; cross-checked against `reports/adjudication_v2/verdicts.csv` by the
test module.

### 3. `reports/session19_execution_report.md` — `d39219574c6e…`
Full execution record: objectives and deliverables; constraints honored (additions only, no git
mutation, no held-out access beyond the frozen record, no unverified claims, scope decisions);
order of operations (reconnaissance → matrix design → verifier to 86/86 → documents → tests);
the verification table backing every quoted claim; the six findings recorded; deliverable hashes;
final repository state; and the session's own limitations.

### 4. `reports/session19_hash_ledger.json` — `4bb92740482c…`
Ledger, schema `session19_hash_ledger/v1`: SHA-256 of the four content artifacts (audit, matrix,
verifier, test module); the three bookkeeping files not self-hashed (this ledger, the execution
report, this summary); the living-documents-as-found block (paths, staged status codes `A `/`M `,
hashes unchanged from session start); the 86/86 verification summary with key recomputations; and
the test evidence (session19 module 9 passed; full suite 766 passed).

## Supporting files

| File | Role | SHA-256 (short) |
|---|---|---|
| `scripts/session19_audit_verify.py` | Read-only 86-check re-derivation, groups A–G | `826842805d02…` |
| `tests/test_session19_audit.py` | Pins verifier, matrix (incl. verdicts.csv cross-check), ledger integrity, audit figures | `38cf3f72ff2d…` |
| this `summary19.md` | Narrative summary (bookkeeping; not part of the hash ledger, same convention as `summary17.md`/`summary18.md`) | — |

## Headline findings

- **Verdict tally re-derived:** confirmed 2 (H3/RQ3 +0.2816 [+0.1622, +0.4042] n = 55, p = 1e-12
  floor; H4/RQ4 −0.0034 [−0.0489, +0.0377] n = 80), inconclusive 2 (RQ1 −0.0477 [−0.1190, +0.0107]
  n = 80; H5), not identifiable 2 (H2/RQ2), not confirmed 1 (RQ5), not testable 1 (H1, margin
  never tested). No hypothesis rejected; nothing claimed beyond the design.
- **The aim is a robust negative result with a surviving procedural contribution:** the agent bank
  is worse on coverage (3/7 vs 7/7) and concept accuracy (0.6750 vs 0.7464), classification
  indistinguishable from the fixed bank (−0.0034), and the unconstrained comparator does not
  exist as an evaluable bank.
- **Structural non-identifiability is the methodological finding:** 127 non-empty subsets
  enumerated; the best possible selection gain (+0.033562) sits below the resolvable margin
  (0.079845); 88.9% of the ceiling-to-bottleneck gap is concept prediction.
- **E3 is the strongest positive follow-up:** C1 = DermLIP 0.779167 (187/240) vs C2 = fresh
  ResNet-50 0.675000 (162/240), +0.104167 [+0.054167, +0.162500]; AUROC 0.905416 vs 0.697178;
  oracle−C1 +0.008590 (n.s.); single post-freeze test read. Post-hoc relative to the proposal,
  pre-registered in its own right.
- **Living-record gap:** README, `final_research_report.md`, `final_proposal_compliance_matrix.md`,
  and `final_research_verdict.md` predate or omit E3/DermLIP entirely.

## Corrections recorded this session

- **"Narrative unavailable" is false** — the deterministic per-sentence-provenance narrative
  template is implemented; the earlier reading is corrected in the record.
- **E3/DermLIP in no living document** — routed to audit §8② (reconciliation using the Session 18
  sidecars and this audit as inputs).
- **The three "C1"/"C2" collisions and the Session-16 H-numbering collision** are recorded in the
  audit and matrix so no reader conflates them.
- **Verdict ≠ usability:** confirmed findings (H3, H4) are still "scoped" for paper use; the
  per-row assignment is in the matrix.

## Nothing was changed

No experiment; no model was fit; the frozen E3 test split was not re-read; no pre-existing file
was edited, moved, or overwritten; the staged finalization edits stand as found. Session 19's
footprint is six new untracked files in `reports/`·`scripts/`·`tests/` plus this summary —
recorded, hashed, and re-validated before close (verifier 86/86; ledger hashes recomputed valid;
living-document hashes match as-found; `git status --porcelain` additions only).

## Next action

1. **Highest value:** run a second independently pretrained skin encoder under the same frozen E3
   protocol template to test whether the +0.104167 concept-accuracy gain generalizes beyond
   DermLIP — it reuses the frozen split, harness, and 10-input/15-output ledger machinery.
2. **Reconcile the living documents** (`reports/final_research_verdict.md`,
   `reports/experiment_status_table.md`, README, `final_research_report.md`,
   `final_proposal_compliance_matrix.md`) with the Session 18 sidecars and this audit, then land
   the record — only when requested.
3. **Human-validation gate (or data-scale arm)** before any clinical framing: commission the
   RQ5/H5 source-criterion review, or run the data-scale arm implied by S16 H4/E2.
