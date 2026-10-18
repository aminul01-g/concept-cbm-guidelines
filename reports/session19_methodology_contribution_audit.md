# Session 19 — Methodology and Contribution Audit

**Date:** 2026-10-18
**Git state:** branch `main`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` — unchanged before,
during, and after this session. No commit, amend, tag, branch, reset, stash, or revert was
performed. No pre-existing artifact was edited, moved, or overwritten; this is an additions-only
audit.
**Session type:** read-only audit. No experiment was run; no model was fit; no test label beyond
the stored per-case predictions was re-read.
**Companion artifacts:**

| Deliverable | Path |
|---|---|
| Machine-readable traceability matrix (28 rows) | `reports/session19_traceability_matrix.json` |
| Read-only verifier (86 checks) | `scripts/session19_audit_verify.py` |
| Pinning test module | `tests/test_session19_audit.py` |
| Hash ledger | `reports/session19_hash_ledger.json` |
| Execution report | `reports/session19_execution_report.md` |

Every verdict and numeric claim quoted in this audit was re-derived from frozen artifacts by
`scripts/session19_audit_verify.py` before this document was finalized (**86/86 checks passed**);
evidence levels below follow the Session 18 convention (V1 re-derived this session; V2 artifact
present and internally audited; V3 narrative/registers only).

---

## 1. Objective inventory

The proposal (`Final_Research_Proposal_Guideline_Conditioned_CBM.md`) commits to an aim, seven
objectives (O1–O7), five research questions (RQ1–RQ5), five hypotheses (H1–H5), and five
contributions (P1–P5). Sessions 13–17 added a post-hoc declared encoder-evidence line (E1, E2,
E3, the structural non-identifiability finding, and the Session-16 representation-limit result).
The full inventory, each row traced claim → preregistration → implementation → evidence → result
→ verdict, is in `reports/session19_traceability_matrix.json`. This section fixes the baselines.

**Aim (proposal §2.1).** A guideline-conditioned, agent-edited concept bank improves concept
quality, guideline coverage, and measured faithfulness without unacceptable classification loss.
**Aim verdict (matrix row `AIM`): not supported as stated** — the improvement premise is falsified
on the dimensions that were measurable; the auditable procedure survives as the deliverable.

**Objectives.** O1 schema (partial); O2 logged agent workflow (complete); O3 comparable-bank
training (complete, C2 unevaluable disclosed); O4 available-annotations-only evaluation
(complete); O5 intervention-based faithfulness (complete); O6 traceable explanations (partial);
O7 reproducible release (complete).

**Research questions and hypotheses** (re-derived from `reports/adjudication_v2/verdicts.csv`):

| id | claim (abridged) | verdict | headline |
|---|---|---|---|
| RQ1 | agent-edited bank near black-box AUROC | `inconclusive_due_to_insufficient_precision` | −0.0477 [−0.1190, +0.0107], p = 0.126, n = 80 |
| RQ2 | agent bank vs unconstrained bank | `not_identifiable` | three-factor confound; comparator bank empty |
| RQ3 | correction beats matched random | `confirmed` | +0.2816 [+0.1622, +0.4042], n = 55, p = 1e-12 (floor) |
| RQ4 | pruning compactness/reduction | `confirmed` (tolerance clause inconclusive) | −0.0034 [−0.0489, +0.0377], n = 80 |
| RQ5 | trace accuracy incl. source criterion | `not_confirmed` | computational clause passes; source clause unexamined |
| H1 | AUROC within 0.02 non-inferiority margin | `not_testable_under_the_original_protocol` | margin below SE 0.0285, withdrawn before test |
| H2 | agent bank beats unconstrained bank | `not_identifiable` | as RQ2 |
| H3 | concept correction effect | `confirmed` | as RQ3 |
| H4 | pruning within tolerance | `confirmed` (tolerance clause inconclusive) | as RQ4 |
| H5 | every displayed element traceable | `inconclusive_due_to_insufficient_precision` | one clause confirmed, one unexamined |

Tally: confirmed 2 (H3/RQ3, H4/RQ4 — 4 rows), inconclusive 2 (RQ1, H5), not identifiable 2
(H2/RQ2), not confirmed 1 (RQ5), not testable 1 (H1). **No hypothesis was rejected**; nothing was
claimed that the design cannot carry.

**Numbering collisions (must travel with any reuse of these labels).**
1. **E3 encoders vs v2 bank conditions.** In the frozen E3 protocol and
   `scripts/session17_e3_execution.py`, **C1 = DermLIP** and **C2 = fresh ResNet-50**; in the
   prospective_v2 bank conditions, C1 = fixed guideline-written bank and C2 = unconstrained
   authoring. Session 18 resolved this in favor of protocol definitions (§2 of
   `reports/session18_final_research_verdict_consolidation.md`).
2. **Session-16 internal H1–H6 vs proposal H1–H5.** S16 H1 = representation limit (supported,
   gap 0.241419, prediction share 0.888879); S16 H4 = data scale (unresolved; partially resolved
   by E3); S16 H6 = pipeline extraction (partially supported). These are unrelated to the
   proposal's H1 (non-inferiority), H4 (pruning), or H3 (faithfulness).
3. **adjudication_v2 "C1"** = fixed LLM bank — the third meaning of "C1" in the repository.

---

## 2. Traceability matrix

`reports/session19_traceability_matrix.json` (schema `session19_traceability_matrix/v1`) carries
28 rows: the aim; O1–O7; RQ1–RQ5; H1–H5; P1–P5 (23 `proposal_faithful` rows) and the five
`post_hoc_declared` rows (F-E1, F-E2, F-E3, F-NI, F-S16-REP). Each row states the claim, its
preregistration state, implementation locus, evidence paths, result with exact figures, verdict
string, evidence level, and **paper usability** under the enumeration
`{supported, scoped, methodological_finding, negative_result, narrow, not_claimable, future_work}`.
Distribution: supported 6, scoped 11, methodological finding 3, negative result 3, narrow 1,
not claimable 4.

Two provenance notes the matrix makes explicit:
- **E3 is post-hoc relative to the proposal but pre-registered in its own right** — protocol
  `reports/session16_next_experiment_protocol.md` (sha256 `2ed8c1d5…c636`), clarifications
  E3-C1..C6 recorded before any image was read, validation freeze and hash ledger on disk
  (`experiments/session17_e3/`). It is not a registered analysis of the original proposal and
  must be labelled as a follow-up.
- **E1/E2/F-NI/F-S16-REP are post-hoc declared** diagnostics: predictions recorded in
  `reports/method_decision.md` §5 and the Session-16 protocol before execution, audited in
  `reports/encoder_experiment_evidence_dossier.md` (E2 bit-exact, 238/238 substantive fields).

---

## 3. Component status: implemented, partial, unimplemented, unverifiable

| Component | Status | Note |
|---|---|---|
| Structured concept schema (O1) | implemented | guideline file is a code literal of criterion names (PD-03) |
| LLM-agent curation workflow (O2) | implemented | 60/60 draws reconciled; v1 log defects F-A1..F-A9 repaired in v2, v1 quarantined (`concepts/historical/MANIFEST.json`) |
| Three-regime comparable banks (O3) | implemented | C2 has no evaluable bank (prunes to zero) and is disclosed as `unevaluable`, no substitute bank |
| Available-annotations-only evaluation (O4) | implemented | 7/7 criteria, 0 of 7077 cells missing |
| Intervention-based faithfulness (O5) | implemented | primary endpoint redesigned pre-evaluation (A15); superseded endpoint labelled invalid, not null |
| Explanation traces (O6) | partial | 80/80 traces × 40 checks, bit-reproducible, deterministic narrative; **localization unavailable** (no masks/annotations in Derm7pt); source-criterion clause human-gated |
| Reproducible release (O7) | implemented | 15/15 stages; clean-environment reproduction 7/7 checkpoints, 8/8 linear conditions |
| Clinical / reader validation | **not performed** | no reviewer; RQ5/H5 unexamined clause |
| Patient-level splitting / evaluation | **impossible on this dataset** | no patient identifiers (`reports/session16_concept_sufficiency_results.json` flags; annotation audit) |
| Two-domain evaluation | **retired** | annotations carry no annotator identifiers; cannot be attributed to annotator groups (Session 12 record) |

Corrections against the older living documents, recorded here so the sidecar and the living
record can be reconciled deliberately rather than silently:
1. **Narrative rendering is implemented, not unavailable** — the deterministic template
   (per-sentence provenance, 16 sentences) is part of the frozen pipeline; any earlier "narrative
   unavailable" reading is false (`reports/experiment_status_table.md` carries this correction).
2. **`C1_nn` instability** is disclosed: the independent audit reproduced every primary number
   except this one secondary arm (`reports/final_independent_audit.md`).
3. **O1–O7 renumbering** (PD-47): the current numbering is the corrected one; earlier artifacts
   may use pre-Session-9 numbering.
4. **E3/DermLIP appears in no living document yet** — README (663 lines),
   `reports/final_research_report.md` (634 lines, "A Pre-Registered Negative Result with a
   Confirmed Faithfulness Endpoint"), `reports/final_proposal_compliance_matrix.md` (372), and
   `reports/final_research_verdict.md` (347, predates E3) contain no E3 or DermLIP mention. The
   E3 result lives only in Session 16/17/18 artifacts. This is the single largest documentation
   gap between the living record and the evidence base; §8 step ② addresses it.

---

## 4. Evidence map and verification

All Session 19 verification is by `scripts/session19_audit_verify.py` (read-only by construction;
86 checks): group A adjudication (verdict strings, estimands, effects, CIs, sample sizes,
p-value floor), B prospective_v2 metrics and narrative renders, C bank sets + guideline effect,
D E3 (ledger digests recomputed, per-case accuracies 187/240 and 162/240 recomputed, AUROCs
recomputed with sklearn from stored probabilities, bootstrap CI bounds, anchors, decision rule),
E encoder diagnostics / Session-16 hypotheses / E1 / E2, F dataset and run ledgers and document
existence, G Session 18 ledger integrity and living-document hashes.

| Claim cluster | Primary evidence | Verification (this session) |
|---|---|---|
| Adjudicated verdicts, effects, CIs | `reports/adjudication_v2/verdicts.csv`, `reports/adjudication_v2/hypothesis_verdicts.json`, `rq_verdicts.json` | group A: all 16 verdict strings and figures match; tally 4/3/2/1 rows as recorded |
| v2 primary metrics | `reports/prospective_v2/results_test.csv`, `comparisons.json` | group B: C-Rule 0.9443, oracle 0.9416, C0 0.7452, C1 0.7002, C3 0.6972; C1 concept acc 0.7464, C3 0.6750; C3−C0 and C3−C4 recomputed |
| Bank sets and the guideline effect | `concepts/versions/bank_v3_prospective.json`, `reports/bank_generation_v2.json`, `concepts/provenance/calls_v2.jsonl` | group C: bank ids (`82d9f10a…`, `4f53cda1…`, `58581346…`, `747c6fff…`); X1 ≡ C3 set; draw counts 0.30 vs 6.30, +6.0/draw, 10/10, p = 0.001953125; provenance audit 53 calls / 737 decisions / 6 banks |
| E3 encoder result | `reports/session17_e3_results.json`, `experiments/session17_e3/per_case_predictions.csv`, `hash_ledger.json`, `validation_freeze.json` | group D: 10/10 input digests and 15/15 output hashes recomputed; 187/240 vs 162/240; AUROC 0.905416 vs 0.697178; CI [+0.054167, +0.162500]; oracle−C1 +0.008590 (n.s.); 5/5 anchors; futility 0.070833 ≥ 0.02; `test_read_count = 1` |
| Structural non-identifiability | `reports/encoder_diagnostic.json` | group E: 127 subsets; ceiling +0.033562 < margin 0.079845; decomposition shares 11.1% / 88.9%; incremental predicted +0.000763 vs true-but-unpredicted +0.155988; recoverability 0.746429 vs majority 0.671429 |
| Session-16 hypotheses | `reports/session16_concept_sufficiency_results.json` | group E: H1 supported (0.241419, 0.888879); H3 unsupported; H6 +0.000763; 7077 cells, 0 missing; patient-id flags false |
| E1 / E2 | `reports/encoder_layer_ablation.json`, `reports/encoder_concept_adaptation.json` | group E: E1 best 0.758929 vs 0.746429 (0.16× margin); E2 0.725 / 0.659722, no seed CI excludes zero |
| Dataset, run, release ledgers | `data/manifests/primary_splits.csv`, `reports/experiment_run_manifest.json`, `reports/session18_consolidation_hash_ledger.json` | groups F/G: 374/80/80 splits (23 test positives); 15/15 stages; Session 18 artifacts re-hash; living-document-as-found hashes unchanged |

Frozen anchors for third-party checks: E3 protocol sha256 `2ed8c1d5…c636`, E3 script sha256
`774ed326…`, E3 per-case CSV sha256 `5b99adaa…` (recorded in the Session 17/18 ledgers). Full
hashes for this session's own artifacts are in `reports/session19_hash_ledger.json`.

---

## 5. Gaps and threats to validity

1. **Power.** n = 80 test cases, 23 positives; paired-bootstrap SE 0.0285. The pre-registered
   0.02 margin was unattainable (smallest attainable margin 0.10); prospective sizing: n ≈ 1354
   for margin 0.02, 217 for 0.05, 54 for 0.10. RQ1/H1/H5 are limited by this, not by execution.
2. **Prefix structure.** The 79/79 prefix grouping means image-level statistics overstate
   independence; the prefix-only baseline (majority 0.7625; in-sample 0.8210 as documented)
   bounds what a concepts-free shortcut explains. All reported intervals use the prefix-clustered
   bootstrap where applicable; this remains a stated limitation, not a repaired one.
3. **No patient identifiers, no repeated annotations, no annotator identifiers.** Patient-level
   claims and two-domain evaluation are impossible; annotation noise is unresolved (S16 H2).
4. **Guideline variable is a code literal (PD-03).** "Guideline-conditioned" means "conditioned on
   criterion names in a schema file"; no verifiable clinical document or definition text sits
   behind the variable. RQ2/H2's authors remain the only ones who can widen this.
5. **Agent nondeterminism (PD-16).** The pinned local backend (qwen2.5:3b, temperature 0) is not
   deterministic; committed banks are anchored by `concepts/agent_cache.json`. The sensitivity
   probe shows the agent responds to *some* guideline but not to its content
   (`reports/agent_sensitivity.json`: real vs none p = 0.0; real vs distractor p = 0.4;
   "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT").
6. **Measurement history.** The independent audit's remediation rows (B1–B4, D1–D19; measurement
   repairs M1/M5/M6) and the deviation register PD-01..PD-56 are the authoritative record of
   repairs; open items PD-37/38/42/43/48 remain open. No claim in this audit depends on a repaired
   quantity that was not re-derived here.
7. **Single dataset, single architecture family.** Derm7pt only; encoder conclusions (E1–E3) are
   conditioned on the frozen pipeline and one eligible pretrained candidate (E3) or one backbone
   family (E1/E2).
8. **E3 mandatory caveats.** One eligible candidate evaluated by design; encoder frozen (no
   fine-tuning); the ~79% web-sourced share of Derm1M cannot be positively excluded from the
   pretraining corpus; n = 80 / 23 positives; no clinical claim. E3 moves the *learned* concept
   head (concept accuracy 0.779167, or 0.8133 weighted) but does not close the C-Rule gap
   (0.905416 vs 0.9443 label AUROC).
9. **p-values are floors at B = 2000** (1e-12 = `P_VALUE_FLOOR`); H3's p is the smallest
   resolvable value, not a measurement.
10. **Delta_min resolution is run-dependent** — the pre-registered minimum important effect in
    H3's machinery is resolved in 1–2 of 10 conditions (neural arms only) under the frozen
    thresholds; magnitude claims beyond existence/direction are unsupported.

---

## 6. Claims a paper can make

Scoped to the evidence above; each maps to a matrix row. Anything not listed here should not
appear in a manuscript without new evidence.

1. **Procedural / auditability claim (P1, P2, P5; `supported`).** A rule-constrained, fully logged
   agent workflow can author, prune, and version concept banks with per-decision provenance that
   reconciles exactly (60/60 draws; 53 calls / 737 decisions / 6 banks), and the whole pipeline
   reproduces in a clean environment (15/15 stages; 7/7 checkpoints; 8/8 linear conditions).
2. **Faithfulness-endpoint claim (P3, RQ3/H3; `scoped`).** Under an exactly exchangeable,
   matched-random control, ground-truth concept corrections improve correct-class log-loss by
   +0.2816 [+0.1622, +0.4042] (n = 55, p = 1e-12 floor), excluding zero in 10/10 conditions.
   Scope: existence and direction on this dataset/architecture; magnitude and clinical value
   unresolved.
3. **Compactness claim (RQ4/H4; `scoped`).** Validation-driven pruning reduces concept count
   (−0.0034 [−0.0489, +0.0377] classification delta, n = 80) with the tolerance clause
   inconclusive. Say "reduction confirmed", never "within tolerance".
4. **Structural non-identifiability claim (RQ2/H2, F-NI; `methodological_finding`).** On Derm7pt,
   bank selection is closed as an object of study: all 127 non-empty subsets were enumerated and
   the best possible selection gain (+0.033562) is below the resolvable margin (0.079845);
   88.9% of the ceiling-to-bottleneck gap is concept prediction (+0.000763 incremental for the
   predicted concepts vs +0.155988 true-but-unpredicted). This is a property of the data and
   annotation vocabulary, not of any method.
5. **Negative main-result claim (AIM, P1; `negative_result`).** The guideline-conditioned
   agent-edited bank does not outperform the fixed guideline-written bank where measurable:
   worse coverage (3/7 vs 7/7), worse concept accuracy (0.6750 vs 0.7464), classification
   indistinguishable (−0.0034); the unconstrained comparator does not exist as an evaluable bank.
6. **Representation-choice claim (F-E3; `scoped`).** Under the frozen pipeline, a domain-
   pretrained encoder (DermLIP) lifts the learned concept head from 162/240 (0.675000) to
   187/240 (0.779167), CI [+0.054167, +0.162500], and label AUROC from 0.697178 to 0.905416,
   with a single post-freeze test read; oracle concepts do not further improve over DermLIP
   (+0.008590, n.s.). Label this a pre-registered *follow-up*, not part of the original
   confirmatory family.
7. **Method-boundary claim (F-NI + §5.2).** The confirmed negative result is a robust
   procedural/methodological finding: the best learned arm (C4_nn 0.7391) still trails the
   rule-based reference (0.9443) by 0.2052 with only concept *prediction* as the binding
   constraint — usable as the study's "why it fails here" analysis.

---

## 7. Claims to remove or narrow

1. **Remove:** "guideline conditioning improves the banks." The authored-output effect
   (+6.0 annotated concepts/draw, 10/10, p = 0.00195) is real but is a seed-level property of the
   authoring procedure, and the evaluated bank is *worse* on coverage and concept accuracy. Keep
   the effect; cut the quality implication.
2. **Remove:** any direction of the agent-vs-unconstrained contrast (RQ2/H2). Report the
   structural reason instead.
3. **Remove:** non-inferiority language (H1). The margin was never tested; describe only.
4. **Narrow:** "guideline coverage" — coverage is always vs the 7 code-literal criteria; state
   that explicitly whenever coverage is quoted (1.0 / 0.4286 / 0.0).
5. **Narrow:** the macro-mean concept-accuracy estimand (equal weight per concept) must be named;
   it is not a case-weighted quantity.
6. **Narrow:** "unconstrained" → "unconstrained in selection"; Derm7pt cannot support any other
   reading (PD-24).
7. **Remove:** "narrative unavailable" (false; corrected — deterministic template implemented).
8. **Narrow:** E3 — one candidate, frozen encoder, web-share caveat, no clinical claim, follow-up
   status. Never let E3 read as resolving RQ2/H2 or closing the C-Rule gap.
9. **Defer:** clinical / reader-validation and source-criterion claims (RQ5/H5) — human-gated.
10. **Remove:** equivalence-from-nulls reasoning anywhere ("no difference" → "within tolerance");
    all null results in this record are inconclusive, not equivalent.
11. **Remove:** any p-value read below 1e-12 (floor) and any magnitude precision for H3 beyond the
    existence/direction scope.

---

## 8. Next steps

**① Second-encoder replication under the frozen E3 template.** Rerun the E3 protocol, unchanged,
with a second pretrained candidate that passes the same eligibility screen (e.g. another
domain-pretrained ViT under the E3-C1..C6 clarifications), to test whether the +0.104167 concept
gain is candidate-specific. This is the cheapest decisive strengthening of the record: it reuses
the frozen split, the frozen harness, and the 10-input/15-output ledger machinery, and it would
convert E3 from "one eligible candidate by design" into "two independent candidates".

**② Reconcile the living documents and land the record.** The living documents predate or omit
E3 (§3.4) and carry the pre-E3 verdict framing. The reconciliation inputs are ready:
`reports/session18_final_research_verdict_consolidation.md`,
`reports/session18_experiment_status_consolidation.md`, and this audit with its matrix. This is a
deliberate edit of the finalization workstream (three living docs) to be performed only when
requested, followed by landing the staged record on the branch.

**③ Human-validation gate (or data-scale arm) before any clinical framing.** Either commission
the RQ5/H5 source-criterion review (a reader examines whether each displayed concept actually
corresponds to an observed criterion) or run the data-scale arm implied by S16 H4/E2 — more
images for the concept heads. Until one of these exists, every clinical or explanation-validity
sentence stays out of the manuscript.

---

## 9. Session record

**Produced (additions only):**

| File | Role |
|---|---|
| `reports/session19_methodology_contribution_audit.md` | this audit |
| `reports/session19_traceability_matrix.json` | 28-row claim→evidence matrix |
| `scripts/session19_audit_verify.py` | 86-check read-only verifier (green: 86/86) |
| `tests/test_session19_audit.py` | pins verifier, matrix, and audit invariants |
| `reports/session19_hash_ledger.json` | hashes of this session's artifacts and living docs as found |
| `reports/session19_execution_report.md` | execution record |
| `summary19.md` | session summary |

**Verification:** `scripts/session19_audit_verify.py` → 86/86 checks passed on the final tree;
full pytest suite recorded in the execution report. The verifier is read-only by construction
(no write path in source; enforced by the test module).

**Files inspected (read-only):** proposal; `reports/final_research_verdict.md`,
`final_proposal_compliance_matrix.md`, `final_research_report.md`, `experiment_status_table.md`,
`final_independent_audit.md`, `deviation_and_limitation_register.md`, `method_decision.md`,
`release_checklist.md`, `agent_workflow_audit.md`, `encoder_experiment_evidence_dossier.md`,
`summary18.md`, `summary17.md`; `reports/adjudication_v2/*`; `reports/prospective_v2/*`;
`experiments/session17_e3/*`; `reports/session16_*`, `session17_*`, `session18_*`;
`concepts/versions/bank_v3_prospective.json`; `concepts/edits_v2.jsonl`;
`concepts/provenance/calls_v2.jsonl`; `data/manifests/primary_splits.csv`; configs.

**Unresolved issues recorded, not resolved:** S5/S11 session-label gaps (no artifact
self-declares them); living-document reconciliation deliberately deferred (§8②); open deviation
register items PD-37/38/42/43/48.

**Repository state as left:** HEAD `21d444e5…` unchanged; no git mutation; all Session 19 files
untracked additions; staged finalization workstream untouched (hashes as found recorded in the
Session 19 ledger).
