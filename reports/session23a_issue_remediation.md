# Session 23A — Audit-Finding Remediation and Final Evidence Reconciliation

- **Session:** 23A (remediation and reconciliation of the Session 22 audit findings R1–R7)
- **Entry state:** `main` @ `54f2a254b2a779192dee8e50b5dc1182698e9f31`, clean tree (register `entry_git_head` = `21d444e`)
- **Machine-readable companion:** `reports/session23a_claim_corrections.json`
- **Execution record:** `reports/session23a_execution_report.md` · **Hash ledger:** `reports/session23a_hash_ledger.json`
- **Verifier:** `scripts/session23a_remediation_verify.py` (+ `tests/test_session23a_remediation.py`) — 13/13 checks passed
- **No new experiments were run.** Corrections are carried in template generators so re-renders are truthful, and in sidecar artifacts. Frozen artifacts are preserved byte-identically; in-place edits to hash-pinned living documents are deferred by decision (see §7).

## 1. Disposition of R1–R7

| Issue | Severity | Status after Session 23A | One-line disposition |
|---|---|---|---|
| R1 — B3 redundancy clause false (C3 0.1338 vs C1 0.1095) | high | **resolved (generator derived)** | Generator emits the comparison derived from computed rows; frozen artifact keeps the false clause as the historical record; downstream propagation listed in §5 |
| R2 — "Agent worse by 0.0714" presented as paired concept accuracy | high | **reproduced from frozen artifacts** | Paired estimand re-derived = exactly 0.0 (se 0.0, CI [0,0], p = 1.0); 0.0714 confirmed as a composition fact; C-1-style restatement recorded |
| R3 — Coverage deficit 0.571 stated without bank-size identity | medium | **verified / documented** | coverage = bank_size/7 confirmed for all six banks; disclosure sentence specified |
| R4 — PD-47: corrected status table not producible by the generator | high | **resolved (generator fix)** | Fresh render reproduces the committed §1 block and §6 narrative row byte-for-byte |
| R5 — Release checklist counts stale (568/786 vs suite) | low | **drift recorded** | Delivered tree collects 790 tests; historical counts preserved by convention |
| R6 — S-f paired contrast misaligned (sign wrong) | high | **resolved (generator fix + sidecar rerun)** | Aligned contrast +0.0228 [−0.0081, +0.0546] in new sidecar; frozen artifact preserved; stability prose withdrawn |
| R7 — Display/documentation nits (a–d) | info | **recorded; R7c fixed** | R7c default fixed in code; R7a label fix deferred; R7b/R7d recorded as conventions |

No measured number changed. The frozen evidence is authoritative for what was executed; the defects live in derived renderings of it, not in the data.

## 2. Corrected wording and values

### R1 — B3 redundancy comparison (derived, not asserted)

- **Old (false, frozen in `reports/adjudication_v2/h2_analysis.json`):** "…mean absolute redundancy rises only from 0.0334 to 0.1338. **Both are below** the full seven-concept bank's 0.1095, so the guideline bank is more redundant than the unconstrained one but **less than** the complete checklist."
- **Corrected (now produced by `b3_finding()` in `scripts/build_adjudication.py`):** "…mean absolute redundancy rises from 0.0334 to 0.1338. **That is above** the full seven-concept bank's 0.1095, so the guideline bank is more redundant than **both the unconstrained bank and the complete checklist**."
- Consequence: the H2 coverage-disjunct support sentence ("improves guideline coverage without materially increasing redundancy") loses its redundancy half as written; the H2 primary verdict (`not_identifiable`) does not rest on it and is unchanged.

### R2 — Paired concept-accuracy restatement

- **Old framing (live):** "Agent worse by 0.0714" on concept accuracy, presented as "measured, direct, and not attributable to imprecision."
- **Corrected framing:** On the three shared concepts the fitted heads are the same objects and per-case discrete predictions are **bit-identical** across all 80 test cases; `metrics.paired_concept_accuracy` = **0.0 (se 0.0, CI [0.0, 0.0], p = 1.0)**. The **0.0714 is a composition fact**: C1's 7-concept macro (0.7464) minus C3's 3-concept macro (0.6750), identically (4/7) × (0.8000 − 0.6750) — the four pruned concepts were the four highest-accuracy ones, so the macro drop is mechanically guaranteed.

### R3 — Coverage identity

- **Old framing:** "agent worse on coverage by 0.571."
- **Corrected framing:** 0.571 = 4/7: with a 1:1 concept↔criterion bijection, this is identically "the agent bank is four concepts smaller," not a curation-quality difference.

### R6 — S-f alignment

- **Old (misaligned, frozen):** mean_diff −0.0304 [−0.0650, +0.0043].
- **Corrected (pool-ordered arms, sidecar):** mean_diff **+0.0228 [−0.0081, +0.0546]** (bootstrap mean; difference of pooled AUROCs +0.0226; recompute p = 0.142). Both intervals span zero → "S-f does not resolve C3 vs C0" stands; the "stable under re-partitioning" reading is **withdrawn**.

### R7 — Labels

- **R7a:** 0.449 is the SD of per-case differences; SE of the mean = 0.449/√55 ≈ **0.0605**.
- **R7c:** `run_intervention_audit.py` default now `configs/prospective_v2.json` (executed config; orchestrator passes it explicitly regardless).

## 3. Old vs corrected numbers

| Quantity | As shipped | As corrected / re-derived | Source of corrected value |
|---|---|---|---|
| C3 vs C1 redundancy comparison | "Both are below 0.1095" | C3 0.1338 **above** C1 0.1095 | derived rows: C2_unpruned 0.0334 (2 pairs), C3 0.1338 (6), C1 0.1095 (42) |
| Paired concept accuracy (shared 3 concepts) | 0.0 (never run on v2) | **0.0** (se 0.0, CI [0.0, 0.0], p = 1.0) — reproduced end to end | frozen caches + checkpoints re-derivation (verifier check `r2_shared_concept_identity`) |
| "Agent worse by 0.0714" | paired-evidence framing | composition: 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714 | `concept_quality.csv` (recomputed, matches) |
| Coverage deficit 0.571 | standalone metric | = 4/7 bank-size deficit (bijection identity) | `comparisons.json` `coverage_by_bank` |
| S-f paired contrast | −0.0304 [−0.0650, +0.0043] | **+0.0228 [−0.0081, +0.0546]** | aligned rerun sidecar; folds/pooled identical to frozen |
| "SE 0.449" | labeled SE | SD; SE of mean ≈ 0.0605 | `faithfulness_v2.csv`, n_eligible 55 |
| Suite size | 568 (checklist) / 786 (register) | **790 collected** in delivered tree | `pytest --collect-only` (2.91 s) |

## 4. Authoritative-evidence cross-references

| Finding | Authoritative evidence (hashes in `reports/session23a_hash_ledger.json`) | Verifier check |
|---|---|---|
| R1 | `h2_analysis.json` (frozen; `ca857d1f…`) — values table + preserved false clause | `r1_finding_derived`, `r1_frozen_defect_recorded` |
| R2 | frozen feature caches + `experiments/prospective_v2/checkpoints/{C1,C3}` + `concept_quality.csv` | `r2_shared_concept_identity` |
| R3 | `comparisons.json` `coverage_by_bank` (`58bbdbb0…`) | `r3_coverage_identity` |
| R4 | committed `experiment_status_table.md` (`fcea126f…`) vs fresh render | `r4_regeneration_preserves_correction` |
| R5 | `--collect-only` run; execution report | `r5_counts_recorded` |
| R6 | frozen `sensitivity_grouped.json` (`206896665a9eedfa…`) + sidecar `session23a_sensitivity_grouped_aligned.json` (`cc3adb63…`) | `r6_sf_alignment` |
| R7a | `faithfulness_v2.csv` (C1, C3, C4, X1) | `r7a_se_fields_are_per_case_sd` |
| R7c | `run_intervention_audit.py` source + `run_evidence_package.py` explicit pass | `r7c_intervention_default`, `r7c_orchestrator_explicit` |

## 5. Downstream propagation checklist

Legend: **frozen** = preserved as-is (historical record); **deferred** = in-place edit deferred under the sidecar-only decision, corrected text recorded here/companion; **fixed** = resolved in code; **n/a**.

| Document / artifact | Issue(s) | Status |
|---|---|---|
| `reports/adjudication_v2/h2_analysis.json`, `hypothesis_verdicts.json`, `rq_verdicts.json` | R1 | frozen (false clause preserved; generator no longer re-emits it) |
| `reports/hypothesis_adjudication.md`, `reports/rq_adjudication.md` | R1 | deferred (§2 text) |
| `reports/final_proposal_compliance_matrix.md` (2×) | R1, R7a | deferred (R1 clause; "SE 0.449" label) |
| `reports/final_research_report.md` (:252–255, :315, :385–387) | R2, R1, R6 | deferred (restatements §2) |
| `reports/final_research_verdict.md` (:85, :86, :165; "568 tests pass") | R2, R3, R1, R5 | deferred |
| `reports/deviation_and_limitation_register.md` (:135; PD-47) | R1, R4 | deferred (register untouched); PD-47 root cause fixed |
| `reports/protocol_deviation_register.md` (:606) | R6 | deferred; PD-57 proposed (companion §new_pd_entries_proposed) |
| `reports/release_checklist.md` (§4 step 6; B4 line) | R5, R4 | deferred (counts recorded; guard now passes) |
| `reports/prospective_experiment_report.md` (:106) | R6 | deferred (stability sentence withdrawn here) |
| `reports/experiment_status_table.md` | R4 | **reproducible** by patched generator (byte-stable §1/§6) |
| `scripts/build_adjudication.py`, `scripts/render_experiment_report.py`, `scripts/run_grouped_sensitivity.py`, `scripts/run_intervention_audit.py` | R1, R4, R6, R7c | **fixed** |
| `reports/session23a_sensitivity_grouped_aligned.json` | R6 | **new sidecar** (aligned contrast) |

## 6. Unresolved findings

1. **R2/R6 prose remains live** in verdict/report/protocol/deviation texts until the deferred revision; the companion records the exact replacement text.
2. **R1 clause remains rendered** in the frozen v2 bundle and its nine downstream carriers (by design: frozen authority + deferred living docs).
3. **R5 isolated-recipe caveat**: nine git-dependent tests fail in a tree without `.git`; the recipe, not the suite, is the issue; counts now recorded.
4. **R7a label** in the compliance matrix still mislabels the SD as an SE.
5. **PD formalization pending**: PD-57 (S-f misalignment) and PD-58 (D1 composition headline) are proposed in the companion; the register is untouched this session.
6. **R4 register/checklist closure** (PD-47 closing note; B4 line) deferred with the living docs.

## 7. Deferred changes (and why)

- **Sidecar-only corrections** were chosen because the entry-state documents are hash-pinned by three test suites (`tests/test_session19_audit.py`, `tests/test_session20_gate.py`, Session 21/22 verifiers and ledgers) and referenced by historical ledgers; an in-place rewrite would invalidate those pins mid-flight. Editors may apply the recorded replacement strings (§2) at the next full-document revision, when the pins and ledgers are re-issued together.
- **Frozen artifacts** (`adjudication_v2/*`, `prospective_v2/*`, `experiments/prospective_v2/*`) are never rewritten; their defects are the audit's evidence.
- **Timestamp-only re-render difference** on `experiment_status_table.md` line 3, plus the +report/+tests stage rows and the 13/13→15/15 note, are accepted and documented (execution report).

## 8. Ranked publication blockers

1. **(high) R2 restatement** — "0.0714 as paired concept-accuracy evidence" is the most reader-visible false framing; replacement text ready (§2).
2. **(high) R6 stability prose** — three documents still assert a sign-flipped reading; withdrawal text ready; PD-57 registration pending.
3. **(high) R1 clause propagation** — nine documents still carry the false clause; mitigated by the derived generator and the frozen-record convention.
4. **(medium) R4 closure** — PD-47/checklist lines still describe the open regression although the generator fix makes a truthful re-render possible.
5. **(medium) R3 disclosure** — one sentence missing beside two live claims.
6. **(low) R5 checklist counts + recipe caveat; R7a label** — no impact on any conclusion.

**Net effect on conclusions:** none of the corrections changes a measured value or a primary verdict — H1 (encoder effect E3: DermLIP C1 0.779167 vs ResNet-50 C2 0.675000, +0.104167 [+0.054167, +0.162500]), H2 (`not_identifiable`), H3 (0.2816 [0.1622, 0.4042], confirmed), H4 (−0.0034, confirmed), Session 20 gate (BLOCKED, by design), Session 21 faithfulness and robustness results all stand as recorded; the corrections tighten what may be *claimed* about them.
