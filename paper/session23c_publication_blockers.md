# Session 23C — publication blockers and ranked actions

**Purpose:** ranked list of everything that should be resolved before the Session 23B manuscript
package is treated as submission-ready. Created by the read-only Session 23C audit; it makes no
legal conclusion and does not certify the manuscript.
**Companion files:** `paper/session23c_independent_audit.md`, `paper/session23c_claim_audit.json`,
`reports/session23c_execution_report.md`, `reports/session23c_hash_ledger.json`.

---

## Blocker ranking

### B1 (high) — DermLIP license handling must be upgraded [F-23C-04]

The HF license tag says `cc-by-nc-4.0`, the model-card body and the access gate say
**CC BY-NC-ND 4.0 for non-commercial academic research**, and the weights are behind a gated access
agreement. The repository record captures only the tag-vs-body text discrepancy, not the gate.
Before any release that includes encoder-derived files: (a) record the gate terms verbatim, (b) seek
clarification from the authors on the NoDerivatives scope for embeddings/derived artifacts, (c) keep
the non-commercial restriction attached wherever the encoder is acknowledged. The study's own
artifacts do not redistribute the weights, so nothing in the current package is blocked by this — the
*release decision* is.

### B2 (medium) — claim-matrix consistency corrections [F-23C-01, F-23C-02, F-23C-06]

Three matrix defects, all documentation-level, fixable in one pass:

1. C028: replace planning-era `35 prefixes / 9 single-class` with the executed **34 / 10**
   (recomputed read-only from `primary_splits.csv`), keeping the 35/9 as a scope note.
2. C044 limitation string and U010 reason: `eight living documents` → **nine** (C013/D3/D1 already say
   nine).
3. C025: correct the source path `concepts/provenance/edits_v2.jsonl` → `concepts/edits_v2.jsonl`.

### B3 (medium) — primary-pool profile figures must be reconciled [F-23C-03]

Manuscript §5 / C042 use **29 of 223 profiles (13.0%), ceiling 0.9286** (pre-PD-06 scoping, from
`dataset_audit.md` §3.1); the executed frozen manifest records **28 of 220 (12.73%), ceiling 0.9294**
on the 609-case post-PD-06 pool. Either restate the manuscript with the executed values (recommended)
or mark the 223/29 figure as pre-PD-06 scope; add the drift to the reconciliation list so the next
revision pass keeps it visible.

### B4 (low) — manuscript internal counts and completeness [F-23C-05, F-23C-07]

1. §6.2 "26 lesion clusters sensitivity" → **25** (primary C3; §7.3 and Session 22 already use 25).
2. §11.10 lists 7 of the 9 not-executed analyses; add the data-scale arm (H4/E2 counterpart,
   unresolved item 5.8) or state that the companion file carries the full list.

### B5 (low) — citation residuals [F-23C-08, F-23C-10]

1. Thapa characterization → phrase as concept *intervention*/debugging per the verified title;
   restore "Multimodal" in the Kawahara title.
2. Ref 12 (Oikarinen) stays `[CITATION NEEDED]`: the external attempt showed the proposal's
   characterization does not match arXiv:2304.06129 (a different ICLR 2023 paper). If the background
   sentence is kept, re-identify the intended work before submission. The located ISIC reference
   (Codella et al., arXiv:1902.03368) is available if the retired arm is ever restored; not adopted.

---

## Recorded, not blocking (context)

- **F-23C-09 (info):** audit HEAD was `3eefeed` (one commit past the expected `54f2a25`); all 23B
  artifact hashes match the 23B ledger, so nothing in the audit targets changed. Future handoffs
  should quote `3eefeed` (or later).
- **Test suite (reported, not blocking):** Session 23A reported 788 passed / 2 failed; both failures
  are maintenance pins (`scripts/session18_consolidation_verify.py:41` EXPECTED_HEAD;
  `tests/test_session20_gate.py` untracked-footprint), not evidence-integrity failures. Reported with
  attribution in the manuscript; not re-run in 23C (execution prohibited).
- **Long-standing open items** already recorded in the manuscript package and unresolved-items list:
  C1_nn run-to-run variance, ENV-OPENCLIP tree/lock delta, agent-backend nondeterminism at
  temperature 0.0 with cache-anchored banks, 14/15 isolated rerun (tests stage needs `.git`), nine
  never-executed analyses, deferred R4 re-pinning. These are correctly disclosed and require no new
  action for the internal review; they remain relevant to any external reproduction claim.

## What this audit did not do

No tests were executed; no experiments were re-run; no held-out test labels were accessed; no existing
file was modified; no git state was changed. "Verified" in this package means read-only re-derivation or
hash-match against frozen artifacts, never re-execution.
