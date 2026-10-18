# Summary 22 — Final Robustness, Leakage, and Reproducibility Audit (Session 22)

**Session outcome: all five audit dimensions are discharged.** The study's measurement and
provenance layer is reproducible — every linear-condition endpoint, checkpoint identity, freeze
ordering, and access counter re-derived exactly, in-tree and in an isolated tree built per the
release recipe (15 stages, 14 success; the remaining "failure" is the documented `.git`-less
tests stage, 777 passed). The audit adds four claim-layer findings that the existing registries
do not already cover as stated: a **false redundancy comparison** (R1, newly found, unregistered),
an **unremediated composition artifact** in the concept-accuracy headline (R2 = M1/C-1), a
**regeneration regression** reverting the corrected status table (R4 = PD-47, now empirically
confirmed), and the **S-f sign error** (R6 = M6/D-7, reproduced exactly with an aligned
recompute matching Session 12). HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` and branch
`main` are unchanged; no commit, amend, tag, branch, reset, stash, or revert was performed. The
staged living documents remain byte-for-byte as found. Additions only.

## Source artifacts for this summary

| File | Role | SHA-256 (short) |
|---|---|---|
| `reports/session22_final_robustness_reproducibility_audit.md` | Full report (9 sections: scope, A–E dimensions, findings, verdict, integrity) | `4db4df119177…` |
| `reports/session22_issue_register.json` | Machine-readable register, schema `session22_issue_register/v1` — R1–R7 with propagation lists | `a10c28378a52…` |
| `scripts/session22_audit_verify.py` | Read-only 15-check re-derivation from frozen artifacts; exit 0 on the audited tree | `f9339e6db680…` |
| `tests/test_session22_audit.py` | Runs the verifier; pins the check set | `e84fe2830ae9…` |
| `reports/session22_hash_ledger.json` | Ledger, schema `session22_hash_ledger/v1` — deliverables, evidence inputs, re-derivation outputs | bookkeeping |
| this `summary22.md` | Narrative summary (same convention as `summary17.md`–`summary21.md`) | — |

## Headline findings

- **Integrity and leakage (A): PASS.** Splits disjoint and digests aligned; 0 exact duplicate
  images; the 9 PD-06 exclusions are exactly the clinic==derm duplicates; no verifiable
  near-duplicate pair (the closest cross-split pair is two different lesions — the earlier dHash
  alarm is closed as a false positive of an unvalidated screen); patient independence
  unavailable (no identifier exists); prefix confound real and disclosed (M11); selection uses
  validation only; E3 freeze ordered before the single test read.
- **Reproducibility (B):** S18–S21 verifiers 47/47, 86/86, 46/46, 60/60; suite 786 passed;
  S21 dry-run re-verified with **zero writes**; isolated 15-stage rerun reproduces every
  non-`C1_nn` artifact byte-for-byte modulo clocks/paths; frozen inputs 22/23 plus the recorded
  `ENV-OPENCLIP` lock drift; `agent_calls_made = 0`.
- **Statistics (C):** H1 −0.0477 [−0.1190,+0.0107]; H4/C3−C1 −0.0034 [−0.0489,+0.0377]; H3
  0.2816 [0.1622,0.4042] (cluster [0.1600,0.4091]); E3 0.1041667 [0.054167,0.1625]; redundancy
  0.0334/0.1338/0.1095 — all re-derived exactly. D1: shared-concept difference exactly 0.0
  (bit-identical predictions). S-f: misaligned −0.0304 reproduced; aligned +0.0228
  [−0.0081,+0.0546].
- **Robustness (D):** robust — oracle gap, checkpoint identities (`C1≡C4`, `C3≡X1`), E3/H3
  positives, selection boundaries; fragile/exploratory (and so labelled) — R2 pruning
  composition (5/7 flips), agent contrasts (pruning, M7), strategy-C magnitudes, prefix confound,
  `C1_nn` run-dependence; unsupported as written — R1/R2/R4/R6/R3 claim instances.
- **Agent editing and ethics (E):** S20 blocked with **zero** execution counters (correctly);
  v2 generated-bank calls fully logged (53 calls, 737 decisions, failures and retries on
  record); S21 faithfulness gate passed with **zero test label/concept reads**; no patient
  identifiers; no clinical claim.

## Verdict recorded

Publishable as a preliminary study **conditional on the register's corrections** (R1–R6), with
every fragility disclosure kept attached to its claim. The robust negative core stands: at this
scale, guideline-conditioned agent curation does not improve the concept bank on any dimension
this study can measure.

## Integrity statement

HEAD and branch unchanged before/after (`21d444e…`, `main`); staged living docs byte-identical
to entry (`final_research_verdict.md` `35049392653d…`, `experiment_status_table.md`
`fcea126f103c…`). Additions only — the six files in the table above plus nothing else. Tests:
full `pytest tests/ -q` and `tests/test_session22_audit.py`. Declared-impossible checks are
listed in report §9 (patient-level independence; dHash validation; live re-fitting of S13/S14
diagnostics; cluster recomputation inside the real tree).
