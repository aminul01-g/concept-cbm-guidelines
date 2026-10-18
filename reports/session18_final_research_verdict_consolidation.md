# Final Research Verdict — Consolidated (Session 18)

**Date:** 2026-10-18 (Session 18)
**Status:** sidecar consolidation. This document does **not** replace
`reports/final_research_verdict.md` or `reports/experiment_status_table.md`; both carry staged,
uncommitted edits under the finalization workstream and were left byte-for-byte untouched. Every
number below was independently re-derived on 2026-10-18 by
`scripts/session18_consolidation_verify.py` (47 checks, all passed) from the frozen Session 17
artifacts. Where this document and the living documents disagree, this document is the more
recent reading of the evidence; where they disagree about notation, the notation table in §2 is
authoritative.

**Scope of the evidence consolidated:** Sessions 1–17 of
`Final_Research_Proposal_Guideline_Conditioned_CBM.md` as executed on Derm7pt, ending with the
preregistered E3 domain-encoder experiment (Session 17). The project's research question family
concerns a guideline-conditioned, LLM-agent-edited concept bottleneck model for explainable
lesion triage, and the faithfulness audits run against it.

---

## 1. Headline verdict

**The E3 preregistered primary endpoint is SUPPORTED.** A domain-pretrained skin-image encoder
(DermLIP ViT-B/16, frozen) improves concept prediction on the corrected 80-case test split
relative to a fresh ResNet-50 control run through the identical pipeline:

| Quantity | Value |
|---|---|
| Primary estimand | mean per-concept level accuracy across the C3 bank (pigment network, dots and globules, blue-whitish veil), paired C1 vs C2 |
| C1 accuracy | **0.779167** (187/240) |
| C2 accuracy | **0.675000** (162/240) |
| Observed difference | **+0.104167** (95% CI **[+0.054167, +0.162500]**, B=2000, seed 0) |
| Decision | **supported** (CI low > 0 and point >= +0.05, exactly the preregistered rule) |
| Recorded p-value | 1e-12 — the bootstrap floor (`P_VALUE_FLOOR` in `src/concept_cbm/metrics.py`), not an exact probability |

The effect direction was preregistered (E3 is confirmatory for this endpoint). The interpretation
prescribed by the frozen protocol (`reports/session16_next_experiment_protocol.md` §7) is:
**the representation limit is at least partly a pretraining-domain limit; re-scope the
concept-CBM narrative around representation choice; the bank findings (H3) remain.**

Secondary (exploratory, recorded regardless, cannot overturn the primary): downstream label AUROC
under the recorded refit convention is 0.905416 for C1 vs 0.697178 for C2; per-concept paired
log-loss difference is -0.346430 observed (bootstrap resample mean -0.345104, 95% CI
[-0.494819, -0.208542]); all-seven concept accuracy diff +0.062447 (exploratory); the oracle C3
refit exceeds C1's downstream AUROC by +0.008590 under the refit convention.

---

## 2. Notation — resolved and authoritative

The C1/C2 labels collided across documents. The frozen E3 protocol
(`reports/session16_next_experiment_protocol.md`, sha256 `2ed8c1d5…c636`) is authoritative; this
table is its translation for readers of the superseded prospective_v2 notation:

| Symbol | E3 / this document (authoritative) | Older prospective_v2 usage |
|---|---|---|
| C0 | black-box probe (no bottleneck), same image features | same |
| **C1** | **C1 = DermLIP domain-pretrained encoder arm (primary). Test C3-bank acc 0.779167** | fixed concept bank arm |
| **C2** | **C2 = fresh ResNet-50 harness control arm. Test C3-bank acc 0.675000** | unconstrained LLM-authored bank arm |
| C3 | three-concept bottleneck bank built on C1's or C2's features | "edit + guideline" condition |
| oracle | annotation-based concept ceiling (refit); *not a deployable model* | same |
| arm C1−C2 | +0.104167 favors DermLIP | undefined |

**Note on the inversion:** a user-supplied Session 18 brief described C1 as the control and C2 as
DermLIP. The artifacts say otherwise: `scripts/session17_e3_execution.py` compares
`paired_concept_accuracy(pred_c1, pred_c2)` with `c1` the DermLIP arm, and the results JSON
records `c1_accuracy = 0.779167`. Per an explicit decision on 2026-10-18, the protocol
definitions govern, and this inversion is recorded here so no reader re-inverts the finding.
Beware a third collision: in `reports/adjudication_v2/` and the prospective_v2-era narrative,
"C1" is the *fixed* LLM bank ("do nothing" condition) — unrelated to the E3 arms.

---

## 3. Confirmatory vs exploratory — what may be claimed

**Confirmatory (preregistered, single test read after freeze):**
- E3 primary: C1 − C2 mean per-concept C3-bank accuracy, positive, `supported`. The test split
  was frozen (`experiments/session17_e3/validation_freeze.json`, sha256 `cb150245…`, `test_read:
  false`) before the single scoring read; decision order recorded in the run ledger.
- The validation-stage futility gate passed (+0.070833 ≥ +0.02) before the freeze.
- The harness gate confirmed C2 reproduces the shipped ResNet-50 procedure bit-exactly, so the
  comparison isolates the encoder, not the pipeline.

**Exploratory (recorded secondaries; hypothesis-generating only):**
- Downstream label AUROC (label head was refit; C0's 0.745233 anchor is the reference), the
  compressed version showing C1 0.905416 vs C2 0.697178.
- Paired per-concept log-loss (C1 beats C2 by -0.346430 observed; bootstrap mean -0.345104).
- All-seven concept accuracy (banks beyond the C3 bank) and every per-concept breakdown.
- Everything from Sessions 12–16 (encoder diagnostic, E1, E2, S14–S16 analyses): post-hoc
  declared and/or exploratory by construction; see the status table §2 for verification levels.

**May not be claimed:**
- No oracle-as-deployable claim: oracle numbers consume annotations and are ceilings.
- No clinical, deployment, or patient-level generalization claim (Derm7pt-only evidence).
- No claim that C1 dims an encoder-independent bottleneck: only one eligible candidate was run,
  by design; the follow-up in §8 tests whether the effect generalizes.
- No claim from any E3 secondary: the protocol labels the secondary family exploratory and
  multiplicity-unadjusted.
- No equivalence claim from any inconclusive interval at n=80 (23 positives).

---

## 4. Evidence chain and how it was verified in Session 18

The E3 result survives every independent check run this session
(`scripts/session18_consolidation_verify.py`, read-only, 47/47):

1. **Ledger integrity.** 15/15 output hashes in `experiments/session17_e3/hash_ledger.json`
   match the files on disk; 10/10 input digests match (protocol, split manifest, five
   checkpoints, three feature caches, Session 16 anchor source).
2. **Bit-identical control.** The fresh C2 ResNet-50 caches in `experiments/session17_e3/features/`
   are byte-identical (sha `98a385…`, `7dd19e…`, `423656…`) to the frozen
   `data/features/` caches — the control arm reproduces the shipped representation exactly.
3. **Anchor chain.** All five recorded E3 anchors (0.745233, 0.697178, 0.700229, 0.913806,
   0.941648) recompute within 5e-7 and each is independently locatable in
   `reports/session16_concept_sufficiency_results.json` (sha `09a89e98…`).
4. **Recomputation from per-case predictions.** 80 rows, 23 positives; accuracies 187/240 and
   162/240; AUROC 0.905416/0.697178; log-loss means; the decision cell — all recomputed from
   `experiments/session17_e3/per_case_predictions.csv` (sha `5b99adaa…`) with no access to
   held-out labels beyond the frozen 80-case scoring that already occurred.
5. **p-value honesty.** The recorded 1e-12 equals `P_VALUE_FLOOR` (`src/concept_cbm/metrics.py`):
   at B=2000 every resample lay on one side of zero, so the smallest resolvable non-zero value is
   0.001; 1e-12 is the floor marker, not a measured probability.
6. **Environment.** `environment.lock` pins all resolve against the installed tree (134/134);
   the five open-clip additions (open-clip-torch, ftfy, regex, safetensors, timm) are exactly
   the delta recorded by E3, and open-clip-torch declares them directly.
7. **Test suites.** Session 17's claims re-ran: `tests/test_session17_e3.py` 63 passed,
   `tests/test_doc_references.py` + `tests/test_adjudication.py` 52 passed, full suite 751
   passed. Runtime is evidence, not opinion; no suite was skipped.

**Known gaps in the record (documented, not papered over):**
- `summary17.md` reports the porcelain count moved 79→84 during the E3 run; the results JSON
  recorded 79→80. Both are listings at different moments; the post-run additions (test/verifier
  files added after scoring) explain the drift, but the exact intermediate listing is not
  reconstructible. Minor; no evidence depends on it.
- No artifact self-declares a "Session 5" (see status table), and no "Session 11" exists at all;
  the encoder diagnostic/E1/E2 line runs 2026-10-13 under the Session 13 method-decision record.

---

## 5. Findings by research question (as currently decided)

From `reports/adjudication_v2/` (Session 9-era confirmatory bundle) and the Sessions 12–17
follow-ons. Nothing below was modified by Session 18; statuses are the current best reading.

| Item | Verdict | Effect (95% CI) | Current reading |
|---|---|---|---|
| RQ1 (bottleneck vs black box, same representation) | inconclusive_due_to_insufficient_precision | −0.0477 [−0.119, +0.0107] | Not distinguished on 80 cases; separately, every bottleneck trails Derm7pt's own rule by 0.2052 |
| RQ2 (agent-edited bank vs fixed/LLM banks) | not_identifiable | — | C3 vs C2 differ on three declared factors; no factorial isolation |
| RQ3 (editing + guideline improves concepts) | confirmed | +0.2816 [+0.1622, +0.4042] | The LLM-edit effect is the study's positive finding |
| RQ4 (agent editing adds no redundancy cost) | confirmed | −0.0034 [−0.0489, +0.0377] | No material accuracy change |
| RQ5 (faithfulness/auditability) | not_confirmed | — | Computational half confirmed; "accurately reflects the model" half unprovable without human review |
| H1 (representation is the binding limit) | not_testable_under_the_original_protocol → **superseded by E3 (supported)** | +0.104167 | E3 supplies the missing encoder contrast; representation is at least partly pretraining-domain |
| H2 (ceiling is annotation noise) | not_identifiable | — | No annotator IDs/repeats in released metadata |
| H3 (bank composition explains shortfall) | confirmed (as unsupported) | ceiling margin +0.0336 < resolvable margin 0.0798 | Bank composition ruled out at this test size; remains |
| H4 (data scale vs feature scale) | not_identifiable → partially addressed by E3 | — | E3 shows features move concepts; data scale still untested |
| H5 (precision limits only) | inconclusive_due_to_insufficient_precision | — | n=80; prefix clustering a caveat |

Session 16's direct hypotheses (in `reports/session16_concept_sufficiency_results.json`):
H1 supported (prediction share of the ceiling gap 0.888879; gap 0.241419), H2 unresolved,
H3 unsupported, H4 unresolved, H5 unresolved. Session 17's E3 then acted on exactly that
H1/H4 fork and returned the supported branch.

---

## 6. What the consolidated record establishes (and what it does not)

**Establishes:**
1. The LLM-agent editing effect with guideline conditioning is real and large under this harness
   (RQ3, +0.2816) and does not cost accuracy (RQ4).
2. The binding shortfall in the concept bottleneck is upstream of the bank: bank composition is
   ruled out (H3), and a domain-pretrained encoder moves concept accuracy by +0.104167 under a
   frozen, preregistered, bit-exact-controlled comparison (E3, supported).
3. The downstream ceiling remains far away: even with annotations as concepts the refit oracle
   only reaches 0.913806 on the C3 bank, and the dataset's own rule reaches 0.9443 — the
   bottleneck's promise is bounded by its concept set, not by grading.
4. The faithfulness program (traces, audits, guards) is computational and reproducible; the
   human clause of RQ5 is unperformed and stays unperformed in this record.

**Does not establish:** deployment value; clinical validity; patient-level generalization; that
DermLIP is optimal rather than first-eligible; that the representation effect is
encoder-independent (the §8 follow-up); or that any inconclusive interval is null.

---

## 7. Relationship to the living documents

- `reports/final_research_verdict.md` — Session 9/10-era narrative verdict. It predates
  Sessions 12–17 and does not carry the E3 result. It was staged for the finalization workstream
  on 2026-10-18 and left untouched. Readers should treat this sidecar as the E3-era amendment:
  §1 here supersedes its RQ1/H1 rows wherever they conflict with the E3 record.
- `reports/experiment_status_table.md` — same workstream, same stance; the session-by-session
  replacement lives in `reports/session18_experiment_status_consolidation.md`.
- `reports/experiment_status_table.md` and this document deliberately do not modify either file;
  any later reconciliation is the finalization workstream's call, with this sidecar as input.

---

## 8. Next highest-value action

Per the frozen E3 protocol's supported branch: **re-scope the project narrative around
representation choice** (session 5 of the story: bank → guideline → editing → representation),
and run the follow-up that tests the re-scoped claim's generality:

1. **Second-encoder replication under the same protocol template** (highest value). The E3
   limitation list records it: only one eligible candidate was evaluated, by design. A second
   independently pretrained skin-image encoder, frozen, plumbed unchanged, with the same gates
   (harness validity + futility + single read), tests whether the representation-choice effect
   is a DermLIP property or a domain-pretraining property. If it replicates, the narrative
   re-scoping is evidence-backed; if not, E3's effect is candidate-specific and the honest
   claim shrinks.
2. **Data-scale fork (if a second encoder is infeasible).** E3 answered "features matter",
   not "features suffice"; H4's data-scale half remains open. The protocol's inconclusive-branch
   design (annotation-count/learning-curve, same conventions) can be re-pointed at the
   supported-branch question: how much of the remaining oracle gap is dataset size.
3. **Do not** re-run E3's primary or re-read the test split; the single-read discipline is the
   reason the result is credible.

---

## 9. Machine-readable sources (all present, all hashed in the Session 18 ledger)

- `reports/session17_e3_results.json` (sha `d338b1f8…`) — E3 primary/secondary record
- `experiments/session17_e3/hash_ledger.json` — 15 outputs, 10 inputs, decision order
- `experiments/session17_e3/per_case_predictions.csv` (sha `5b99adaa…`) — 80 scored cases
- `experiments/session17_e3/validation_freeze.json` (sha `cb150245…`) — pre-read freeze
- `reports/session16_concept_sufficiency_results.json` (sha `09a89e98…`) — S16 anchors, H1–H5
- `reports/adjudication_v2/hypothesis_verdicts.json`, `reports/adjudication_v2/rq_verdicts.json`
  — Session 9-era confirmatory bundle
- `reports/session16_next_experiment_protocol.md` (sha `2ed8c1d5…`) — frozen E3 preregistration
- `reports/session18_consolidation_hash_ledger.json` — Session 18 additions and their hashes
- `scripts/session18_consolidation_verify.py` — the 47-check re-derivation used above

## 10. Provenance

Consolidated 2026-10-18 (Session 18) at git HEAD `21d444e5…` on branch `main`, read-only over
every pre-existing artifact. Git state was not mutated: no commit, tag, branch, reset, stash, or
revert. The two living documents remain staged exactly as found; diffs attributable to Session 18
are additions only, recorded in `reports/session18_consolidation_hash_ledger.json` and
`reports/session18_execution_report.md`.
