# Session 18 Summary — Final Verdict & Experiment-Status Consolidation

**Session outcome: consolidation complete — no experiment was run.** Session 18 is read-only
bookkeeping: it folds the Sessions 1–17 record and the completed E3 result into new sidecar
documents, re-derives every load-bearing number from the frozen artifacts, and touches nothing
pre-existing. HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` and branch `main` unchanged; no
commit, tag, branch, reset, or stash. The two living documents
(`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) remain staged
mid-edit under the finalization workstream — byte-for-byte as found, hashes pinned in the
ledger. Additions only.

The E3 verdict restated: **supported** — C1 = DermLIP **0.779167** (187/240) vs C2 = fresh
ResNet-50 **0.675000** (162/240), observed **+0.104167**, 95% CI **[+0.054167, +0.162500]**,
decision rule met exactly as preregistered (CI low > 0, point ≥ +0.05).

## The four deliverables (plus two supporting files)

| File | Role | SHA-256 (short) |
|---|---|---|
| `reports/session18_final_research_verdict_consolidation.md` | Verdict consolidation: headline E3 result, authoritative C1/C2 notation table (with the inversion documented), confirmatory-vs-exploratory separation, evidence chain and re-verification record, findings by RQ/H, claim boundaries, next highest-value action | `f1cb700765e0…` |
| `reports/session18_experiment_status_consolidation.md` | Session-by-session status table S1–S17 with verification levels V1/V2/V3, explicit rows for the non-existent S5/S11 labels, open gaps, provenance | `174c69dea270…` |
| `reports/session18_consolidation_hash_ledger.json` | Machine-readable ledger, schema `session18_consolidation_hash_ledger/v1`: SHA-256 of the four content artifacts, the 47-check verification summary, test evidence, and the living-documents-as-found block (paths, staged status, hashes) | `fba189cd2d0b…` |
| `reports/session18_execution_report.md` | Full execution record: constraints honored, order of operations, verification table, findings, deliverable hashes, final repository state, limitations | `0469ed4ece85…` |

Supporting: `scripts/session18_consolidation_verify.py` (`a28fd7c33d44…`) — the read-only
47-check re-derivation; `tests/test_session18_consolidation.py` (`d4e01d371bb3…`) — pins the
documents, runs the verifier, and asserts it is read-only by construction. This root-level
`summary18.md` is a narrative summary, not part of the hash ledger (same convention as
`summary17.md`).

## What was done

1. **C1/C2 notation resolved.** The user-supplied brief had the arms inverted. The frozen E3
   protocol (`reports/session16_next_experiment_protocol.md`, sha `2ed8c1d5…c636`) and
   `scripts/session17_e3_execution.py` are authoritative: **C1 = DermLIP (primary), C2 = fresh
   ResNet-50 control**. Decision on 2026-10-18: protocol definitions govern; the inversion (and
   the third collision — adjudication_v2 "C1" = fixed LLM bank) is documented in an explicit
   translation table in the verdict consolidation.
2. **Independent verification.** Built and ran `scripts/session18_consolidation_verify.py`:
   **47/47 checks passed**, recomputing everything from frozen artifacts — 15/15 ledger output
   hashes, 10/10 input digests, 5/5 anchors (0.745233 / 0.697178 / 0.700229 / 0.913806 /
   0.941648), accuracies 187/240 vs 162/240, AUROC 0.905416 vs 0.697178, the decision cell, the
   p-value floor, the environment lock (134/134 pins), and byte-identity of the fresh C2 caches
   against the frozen `data/features/` caches.
3. **Test evidence reproduced.** `tests/test_session17_e3.py` **63 passed**;
   `tests/test_doc_references.py` + `tests/test_adjudication.py` **52 passed**; full suite
   **751 passed** before Session 18 additions, **757 passed** after (the six new tests included).
4. **Verdict consolidation authored** (10 sections): headline, notation, confirmatory vs
   exploratory, evidence chain, findings by RQ/H (RQ1 inconclusive, RQ2 not identifiable,
   RQ3 confirmed +0.2816, RQ4 confirmed −0.0034, RQ5 not confirmed; H1 → superseded by E3,
   H3 remains), claim boundaries (no oracle-as-deployable, no clinical claims, no equivalence
   from nulls), next action: **second-encoder replication under the E3 protocol template**.
5. **Status consolidation authored:** S1–S17 table with what ran, outcome, and verification
   level per row; S5 flagged as never self-labeled, S11 flagged as never existing; date
   collisions and the porcelain-count drift recorded rather than smoothed over.
6. **Ledger + execution report written**, then the whole tree re-checked: ledger artifacts still
   hash-valid, living documents still unchanged, git state additions-only.

## Corrections and findings recorded this session

- **Log-loss mean convention.** S17's cited "−0.345104" is the bootstrap resample mean; the
  exact observed paired mean recomputed from the stored per-case data is **−0.346430**. Both are
  stated, labelled, in the consolidated verdict (CI [−0.494819, −0.208542] brackets both).
- **p = 1e-12 is a floor**, not a measurement: `P_VALUE_FLOOR` in `src/concept_cbm/metrics.py`;
  at B=2000 every resample lay on one side of zero, so the smallest resolvable value is 0.001.
- **Session-label gaps:** no artifact self-declares "Session 5"; no "Session 11" exists at all
  (the encoder diagnostic / E1 / E2 line ran 2026-10-13 under the Session 13 method-decision
  record; E1/E2 remain post-hoc declared, audited by the 2026-10-15 evidence dossier).
- **Porcelain drift:** `summary17.md` reported 79 → 84 entries; the E3 results JSON recorded
  79 → 80. Both are listings at different moments; no evidence depends on it.

## Nothing was changed

No experiment; the frozen E3 test split was not re-read; no pre-existing file was edited,
moved, or overwritten; the staged finalization edits stand as found. Session 18's footprint is
six new untracked files in `reports/`·`scripts/`·`tests/` plus this summary — recorded, hashed,
and re-validated before close.

## Next action

1. **Highest value:** run a second independently pretrained skin encoder under the same frozen
   protocol template (harness validity + futility + single read) to test whether the E3
   representation-choice effect generalizes beyond DermLIP.
2. **If infeasible:** re-point the inconclusive-branch data-scale design (learning curve) at the
   supported-branch question — how much of the remaining oracle gap is dataset size.
3. **Bookkeeping:** the finalization workstream reconciles the living
   `reports/final_research_verdict.md` / `reports/experiment_status_table.md` with these sidecars,
   using `reports/session18_final_research_verdict_consolidation.md` §7 as the pointer.
   Commit/tag only when requested.
