# Experiment Status — Consolidated Session-by-Session (Session 18)

**Date:** 2026-10-18 (Session 18)
**Status:** sidecar consolidation of `reports/experiment_status_table.md` (staged under the
finalization workstream; **not modified**). This table answers one question per session:
*what ran, what was found, and how well is it verified today?* Verification levels below were
assigned on 2026-10-18 using only read-only checks
(`scripts/session18_consolidation_verify.py`, 47/47 passed, plus the three test suites re-run:
63 + 52 + 751 passed). Nothing here re-reads the held-out test split or re-trains anything.

**Verification-level key**

| Level | Meaning |
|---|---|
| **V1** | Re-derivable: hash-ledgered artifacts on disk were re-verified this session; key numbers recomputed from stored per-case data or anchors |
| **V2** | Artifact present and internally audited, but not independently re-executed this session (audits noted inline; e.g. E2 bit-exact reproduction in `reports/encoder_metric_verification.json`) |
| **V3** | Documented in narrative/registers only; artifact present but no independent re-derivation this session |
| **—** | Session label not self-declared by any artifact (row included for completeness; see note) |

**Evidence for this whole table:** git HEAD `21d444e5…` unchanged (last code commit 2026-10-12;
everything after is uncommitted work by design); repository carries ~80 unstaged + 20 staged
entries, all long-standing; Session 18 added six files only (this table, the verdict
consolidation, the verifier script, its test module, the hash ledger, and the execution report).

---

## 1. Session-by-session

| Session | Date (as recorded) | What ran | Outcome / artifact | Level |
|---|---|---|---|---|
| **S1** | 2026-10-09/10 era (commits `4225531` → `7316df2` per register) | Citation verification and pre-registration; protocol amendments A1–A12 | `configs/preregistration.md`, `reports/citation_verification.json`; findings quoted in `reports/protocol_deviation_register.md` (rows "Found — Session 1") | V3 |
| **S2** | 2026-10-11 | Deviation-register compilation; annotation-eligibility and guideline-provenance audits | `reports/protocol_deviation_register.md` (compiled 2026-10-11, Session 2), `reports/annotation_eligibility.md`, `reports/guideline_provenance_audit.md`; PD-01…PD-21 | V3 |
| **S3** | 2026-10-11 | Agent-workflow repair (PD-22…PD-28) | `reports/protocol_deviation_register.md` § "Session 3 — agent workflow repair" | V3 |
| **S4** | 2026-10-11 | Corrected case set; prospective_v1 run begins | `reports/prospective_experiment_report.md`, `experiments/prospective_v1/`; README "Prospective result — corrected case set (Session 4)" | V3 |
| **S5** | — | **No artifact self-declares a Session 5.** The S4–S7 window is the prospective_v1 run record; this row exists so the numbering gap is explicit, not so it can be cited | (window covered by S4/S6/S7 rows) | — |
| **S6** | (not dated in artifact) | Prefix-clustered bootstrap (distinct from the never-run preregistered S-f); numeric corrections to the comparability audit | `reports/comparability_audit.md` correction notes; `reports/prospective_experiment_report.md` S1 row | V3 |
| **S7** | dated 2026-10-10 in `reports/final_proposal_compliance_matrix.md` | Compliance-audit corrections; explanation-trace audit after mutation testing (11.5% detection → repaired) | `reports/final_proposal_compliance_matrix.md`, `reports/explanation_trace_audit.md`, `reports/rq_adjudication.md` supersession notes, `reports/artifact_recovery_log.md` rows | V3 |
| **S8** | 2026-10-12 | prospective_v2 rerun with run ledger; clean-environment reproduction from a tag | `reports/experiment_run_manifest.json`, `reports/experiment_run_manifest.md`, `experiments/prospective_v2/`, README "Verified in a clean environment"; PD-29…PD-35 | V2 |
| **S9** | 2026-10-13 era | Final compliance pass and claim correction; adjudication_v2 bundle assembled | `experiments/adjudication_v2/`, `reports/adjudication_v2/hypothesis_verdicts.json`, `reports/adjudication_v2/rq_verdicts.json`; `reports/final_research_verdict.md` (staged) | V3 |
| **S10** | 2026-10-13 era | Independent-audit findings D4/D14 closed by new guards | `reports/final_independent_audit.md`; machine-readable/analysis-pointer guards added to `tests/test_doc_references.py` (PD-50/52/54) | V2 |
| **S11** | — | **No artifact, register entry, or narrative self-declares a Session 11.** The window between S10 and S12 is covered by the Session 12 report itself | (none) | — |
| **S12** | 2026-10-13 12:32 | Scientific failure analysis: diagnose why the bottleneck fails (attribution split, error analysis design) | `reports/scientific_failure_analysis.md` (612 lines; birth == modify to the microsecond, untracked since creation) | V2 |
| **S13** | 2026-10-13 (evening; revised 2026-10-15); oracle-bottleneck stage 2026-10-16 | Method decision; encoder diagnostic locating the binding constraint; **E1** layer/pooling ablation; **E2** layer4 concept-head adaptation (3 seeds); later the oracle-concept bottleneck run | `reports/method_decision.md`; `reports/encoder_diagnostic.json`; `reports/encoder_layer_ablation.json` (E1, post-hoc declared); `reports/encoder_concept_adaptation.json` (E2, bit-exact reproduction in `reports/encoder_metric_verification.json`); `scripts/encoder_*.py`; `reports/encoder_experiment_evidence_dossier.md` (2026-10-15 read-only audit); `reports/session13_oracle_bottleneck_protocol.md`, `reports/session13_oracle_bottleneck_results.json`, `reports/session13_oracle_bottleneck_analysis.md` | V2 |
| **S14** | 2026-10-16 | Concept-head regularization lattice (C sweep) | `reports/session14_concept_head_regularization_analysis.md`, `experiments/session14_concept_head_regularization/` | V3 |
| **S15** | 2026-10-16 | Oracle-gap audit; repaired bottleneck verification | `reports/session15_oracle_gap_analysis.md`, `experiments/session15_oracle_gap_audit/` | V3 |
| **S16** | 2026-10-17 | Concept sufficiency study (H1–H5 battery) and freeze of the E3 protocol | `reports/session16_concept_sufficiency_results.json` (sha `09a89e98…`), `reports/session16_concept_sufficiency_analysis.md`, `reports/session16_next_experiment_protocol.md` (sha `2ed8c1d5…`) | V1 |
| **S17** | 2026-10-17 | **E3:** preregistered domain-encoder experiment (single eligible candidate, single test read) | `reports/session17_e3_results.json` (sha `d338b1f8…`), `experiments/session17_e3/` (ledger 15 outputs / 10 inputs, freeze, per-case CSV), `reports/session17_e3_execution_report.md`, `reports/session17_e3_test_results.md`; primary **supported** (+0.104167) | V1 |
| **(S18)** | 2026-10-18 | This consolidation: six read-only additions, no experiment | `reports/session18_final_research_verdict_consolidation.md`, this file, `scripts/session18_consolidation_verify.py`, `tests/test_session18_consolidation.py`, `reports/session18_consolidation_hash_ledger.json`, `reports/session18_execution_report.md` | V1 |

---

## 2. Verification notes (what V1 actually covered)

- **S17:** 15/15 ledger output hashes recomputed; 10/10 input digests recomputed; 5/5 anchors
  0.745233 / 0.697178 / 0.700229 / 0.913806 / 0.941648 recomputed within 5e-7; accuracies
  187/240 vs 162/240, AUROC 0.905416 vs 0.697178, observed log-loss diff -0.346430
  (bootstrap mean -0.345104), decision cell and p-floor 1e-12 all recomputed from
  `experiments/session17_e3/per_case_predictions.csv`; fresh C2 ResNet-50 caches byte-identical
  to the frozen `data/features/` caches; environment lock 134/134 pins resolve; suites re-run
  (63 / 52 / 751 passed).
- **S16:** results JSON hash matches the E3 input gate; the five anchor values independently
  located in its anchors section; its H1–H5 statuses read directly from the artifact.
- **S13 (E1/E2/encoder low-level):** the 2026-10-15 evidence dossier and
  `reports/encoder_metric_verification.json` already record independent re-execution (E2
  reproduced with 238/238 substantive fields identical, only wall-clock fields differ) and the
  known non-material issues (one E1 float32/float64 dupe, magnitude 0.000762; diagnostic blocks
  A/C use fixed-head convention, not `tune_c`). Session 18 did **not** re-run E1/E2 (GPU costs,
  no need — the dossier did it); E1 remains **post-hoc declared**, E2 the same.
- **S1–S10:** narrative and register artifacts only; no numbers from those sessions are load-
  bearing for the E3 verdict except the session-history context. Their document status is
  guarded by `tests/test_doc_references.py` (recovered-report hashes, reference resolution).

## 3. Open gaps this table makes explicit

1. **S5 and S11 do not exist as self-declared sessions.** S5: no artifact uses the label; the
   prospective_v1 record covers the window. S11: nothing anywhere claims it; the S10→S12
   transition on 2026-10-13 is documented by `reports/scientific_failure_analysis.md` alone.
   Any future "session log" should adopt the artifact-declared labels, not a chronological tally.
2. **Dates collide between artifacts** (S4 dated 2026-10-11 in the README; S7 dated 2026-10-10
   in the compliance matrix; S2's register compiled 2026-10-11). Recorded dates above are quoted
   per artifact; no reconciliation was attempted because none is verifiable.
3. **Porcelain-count drift** (summary17: 79→84; results JSON: 79→80): both snapshots are
   listings at different moments; post-run additions explain the difference; not evidenced as a
   defect.
4. **S13's oracle-bottleneck stage spans two calendar days** under one session label. The
   artifacts self-declare Session 13 for files created 2026-10-16; that is kept as-is.

## 4. Provenance

Compiled 2026-10-18 (Session 18), read-only, at git HEAD `21d444e5…`, branch `main`. The
pre-existing `reports/experiment_status_table.md` was not modified (still staged exactly as
found). Hashes of everything Session 18 added are in
`reports/session18_consolidation_hash_ledger.json`; the full execution record is
`reports/session18_execution_report.md`. All machine-readable paths cited above resolve on disk.
