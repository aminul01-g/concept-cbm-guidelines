# Independent Scientific Audit — Concept-CBM Guidelines

**Date:** 2026-12-05 · **Auditor basis:** slimmed working copy = consolidated notebook
(`concept_cbm_guidelines.ipynb`, 61 cells at audit start, embedded outputs from the 2026-12-05 execution;
rebuilt to 41 cells in the subsequent hard-audit edition — see `FINAL_RESEARCH_ASSESSMENT.md`)
+ `data/` (Derm7pt release, cached features, manifests, PH² mirror). Remote repository
inspected read-only at `main` = `88c1554` (the mission brief states final commit `ddf13d3`;
`git ls-remote` on 2026-12-05 shows only `88c155447577db0bdc48c7164a9a0c56d362be29` —
**discrepancy recorded; `ddf13d3` was not found on any remote ref**). Prior `research_audit/`
documents on the remote were treated as claims to verify, not as evidence.
**New evidence produced for this audit:** Session 30 (preregistered, see
`EXPERIMENTAL_IMPROVEMENT_PLAN.md` §Session 30 + `experiments/prefix_grouped_cv_encoding/`).

Confidence key: **High** = directly re-derived from local files/outputs in this audit;
**Medium** = present in notebook outputs/frozen tables but underlying artifact files are on
the remote only; **Low** = reported in prior documents, not re-verified locally.

## 1. Research status — answers to the fifteen audit questions

1. **Problem.** Can a concept bottleneck model whose intermediate concepts are dermoscopic
   criteria from the seven-point checklist match a black-box classifier on the same frozen
   image features, while remaining faithful/intervenable? (Notebook §0, §13.)
2. **Scientific questions.** RQ1 classification parity; RQ2 guideline-conditioned vs
   unconstrained agent banks; RQ3 targeted vs random concept interventions; RQ4 pruning;
   RQ5 explanation-trace validity (§23 adjudication table).
3. **Hypotheses.** H1 non-inferiority of CBM vs black box (margin 0.02, later retired —
   §8 gate: measured tolerance 0.0636 > margin); H2 guideline-conditioned bank superiority;
   H3 targeted corrections beat matched random; H4 pruning maintains performance;
   H5 trace/display validity (§15, §23).
4. **Methodology actually implemented.** Frozen ResNet-50 (and later DermLIP) features →
   PCA/logistic concept heads → logistic label heads, conditions C0–C4/X1–X2/C-Rule/oracle;
   7-stage agent curation with train/validation-only pruning; intervention audits vs matched
   random controls; later repeated-CV powered re-evaluation (S24), architecture controls
   (S28), external PH² check (S29), encoding-ceiling census (S27). **High.**
5. **Executed.** Core pipeline (§4, re-executed in-notebook 2026-12-05), prospective v2
   (§15), sessions 13–29 as displayed (§§16–22). 790-test suite passed during consolidation
   (recorded in session history; test files themselves are on the remote only). **Medium.**
6. **Planned but never executed.** Nine analyses listed in prior audits (remote
   `research_audit/`) remain unexecuted; locally verifiable examples: human/clinician
   validation of the bank (none), patient-level resampling (no patient IDs exist),
   prefix-cluster sensitivity inside S21 ("not computable without reading files that carry
   test labels; declared" — notebook §18). **Medium** (list itself is remote-only).
7. **Frozen-artifact support.** §15 prospective table, §§19–22 session tables are displays
   of committed JSON/CSV artifacts (remote `reports/session24_powered/` etc.). Locally, only
   their notebook renderings survive. **Medium.**
8. **Statistically supported.** H3/RQ3 and H4/RQ4 confirmed in the v2 adjudication (§23);
   S24 equivalence-at-0.05 claims under random folds; S17 encoder concept-accuracy gain
   (+0.104, CI [0.054, 0.163]); S30 folding effect for BB (new, §6 below). **High for S30;
   Medium for the rest.**
9. **Actual contribution.** Measurement, not method: (i) powered decomposition showing the
   encoder, not mediation, binds performance (S24); (ii) architecture-remedy controls showing
   the oracle gap is informational (S28 closed ≤3.3% of it); (iii) encoding-ceiling census
   (S27); (iv) new folding/encoding sensitivity results (S30). See §3.
10. **Original.** The diagnosis-coded-prefix analysis (S26) and its experimental follow-up
    (S30); the identifiability record for guideline conditioning; the Derm7pt-specific
    powered decomposition. **Not original:** CBMs, dataset, checklist, LLM concept
    generation, leakage theory, grouped-CV methodology (see Literature Matrix).
11. **Established by others.** Everything in Literature Matrix rows 1–14.
12. **Unresolved.** H1/H2 as originally framed (unidentifiable on this dataset); patient-level
    independence (no IDs); clinician validation; DermLIP feature licensing for redistribution;
    whether *any* guideline-conditioning effect exists when banks actually differ.
13. **Negative result meaningful?** Yes — narrowly. "On the 80-case split the published
    checklist (0.944) and true-concept oracle (0.942) beat learned bottlenecks (≤0.75), and
    the loss localises to concept prediction from frozen features" (§§5–6, S13–S15) is a
    coherent, replicated measurement. It is **not** evidence that CBMs fail in general
    (S24 reverses the practical conclusion at power). **High.**
14. **Manuscript conclusions supported?** The v2 manuscript-ward claims (remote
    `paper/manuscript_v2.md`, 85 KiB per notebook §24) are broadly consistent with the frozen
    tables, with two corrections already forced by later sessions: the S27 finding that the
    analysed pool's inconsistency rate is 0 (not 12.7%), and S30's folding sensitivity of the
    mediation-cost claim. **Medium.**
15. **Submission-suitable today?** Not at a selective venue; potentially at a specialised
    venue after the revisions in `PUBLICATION_READINESS_ASSESSMENT.md`. **High** (judgement
    based on §§4–5 weaknesses below).

## 2. Methodological strengths (verified)

- **Pre-committed splits and gates.** Primary split re-derived and written before modelling;
  official test declared reporting-only after debugging exposure (§3). Measured (not
  configured) feasibility tolerance (§8).
- **Matched random controls** for interventions (§6–7) — the design most CBM evaluations omit.
- **Powered re-evaluation instead of defending the small split.** S24 (534 cases, 10×5 CV,
  identical folds across conditions/encoders, nested tuning) explicitly overturned the
  small-split practical conclusion — rare and creditable self-correction.
- **Architecture controls (S28)** implementing the exact remedies the 2026 CBM literature
  prescribes (nonlinear head, distillation, CEM, hybrid): none closed the oracle gap.
- **Honest adjudication vocabulary:** `not_identifiable` / `not_testable` preserved instead
  of being rewritten as "no effect" (§23). **High.**
- **S30 preregistration discipline:** plan filed before execution; sanity gate triggered,
  investigated, and amended transparently (D-30.1) with v1 retained as sensitivity analysis;
  rerun metrics bit-identical. **High.**

## 3. Actual scientific contributions (with evidence)

| # | Contribution | Evidence | Confidence |
|---|---|---|---|
| C1 | Powered decomposition: at n=534, hard/soft CBMs are equivalent to the black box at a 0.05 margin under random folds; encoder (R50→DermLIP +0.082…+0.109) is the binding factor; remaining gap is to the annotation ceiling (OR7 0.958) | Notebook §19 tables/contrasts; remote `reports/session24_powered/` | Medium |
| C2 | Remedy controls: CEM / nonlinear / distilled / hybrid heads close ≤3.3% of the OR7−C1L gap on both encoders — the gap is informational (concept prediction), not head-shape | §21 (S28 H3 verdict) | Medium |
| C3 | Encoding-ceiling census: published rough-set census replicates (305 profiles, 92.1% full-data ceiling); on the analysed pool the 3-level encoding itself caps accuracy at 97.38% (binary collapse 85.96%) — a *design* constraint, previously misstated as 12.7% inconsistency | §20 (S27 verdicts) | Medium |
| C4 | **New (S30):** folding-scheme sensitivity — prefix-grouped CV lowers BB AUROC by +0.013 (DermLIP) / +0.026 (R50) vs random; hard-CBM cost under grouping ≈0.04 AUROC per-repeat (pooled-OOF inconclusive); soft CBM ≈ BB under both schemes; binary encoding costs ≈0 AUROC at the oracle (refuting the naive ceiling extrapolation) | `experiments/prefix_grouped_cv_encoding/results_v2.json` | **High** |
| C5 | Identifiability/provenance record: guideline-conditioning contrast is unidentifiable when arms converge to identical banks; agent invocation in the consolidated execution fell back (`invalid_fallback`, §9/§12) | §§9, 12, 15, 23 | **High** |

Explicitly **not** contributions: a new model class, new dataset, new concept-generation
method, clinical validation, or a demonstrated guideline-conditioning effect.

## 4. Methodological weaknesses

**Fundamental (cannot be fixed with available data):**
1. **H2/RQ2 unidentifiable by construction** after arm convergence (C2≡C3 banks; X1≡C3;
   prospective C2 bank empty). Any guideline-effect claim would be fabrication. (§15, §23)
2. **No patient identifiers; prefix is a diagnosis code, not a patient/site ID** (S26
   conclusion, §20). Patient-level independence and site-generalisation claims are impossible
   on Derm7pt as released. Grouped CV by prefix is only a partial remedy (§6, S30 nuance).
3. **H1 margins below the noise floor** on the 80-case split (tolerance 0.064 vs proposed
   0.02). Rescued narratively by S24, but the original confirmatory claim is gone. (§8)
4. **Single dataset family + PH² consistency-only check** (40 melanomas; 80%-power floor
   0.034 AUROC). External validity beyond two public archives is unestablished. (§22)

**Serious but addressable:**
5. **Agent provenance in the consolidated execution:** edits record `ollama: model not
   pulled`; manifest source = `invalid_fallback` (§9, §12). The small Qwen2.5-3B agent
   therefore did not execute in that run — the seed bank did. All agent claims must rest on
   the prospective-v2 cached-call record (remote `concepts/provenance/calls_v2.jsonl`, not
   locally re-verified), and the notebook's §4 must never be cited as an agent run. **High.**
6. **Trace/display validity:** core audit passes 20/20 structured traces (§10), but S21/S25
   show ranking-orientation fragility (shipped post-masking ordering is opposite to removal
   attribution by construction, §20); the mission-listed displayed-vs-mechanical top-1
   agreement of 0.025 could not be re-verified from local notebook outputs (**Low** — needs
   the remote `rank_agreement.csv`). Displayed explanations must not be claimed faithful
   without the orientation correction.
7. **Calibration:** soft CBMs are badly miscalibrated (S24 R50 C3S slope 2.608; §19) despite
   AUROC equivalence. AUROC-only equivalence claims overstate deployability.
8. **Licensing:** DermLIP features are research-use-only (embedded licence field in
   `data/features/derivatives/dermlip_pool534_*.npz`); PH² mirror terms restrict
   redistribution. A submission must present R50 as primary or resolve terms. **High.**
9. **Manuscript staleness:** v2 manuscript (remote) predates S27's correction and S30;
   its §6.3 "concept prediction" sentence survives S28 but needs the folding caveat. **Medium.**

## 5. Statistical validity

- Paired bootstrap CIs, measured tolerances, Holm/Wilcoxon machinery, and explicit
  "inconclusive ≠ equivalent" language are correctly used in the frozen record (§§6, 15, 19).
- Wilcoxon across 5 seeds cannot reach p<0.05 (min two-sided 0.0625, §15 `statistics`
  note) — correctly flagged in-project.
- **Estimand sensitivity (new, S30):** per-repeat AUROC contrasts and pooled
  repeat-averaged-OOF bootstrap contrasts can disagree materially (grouped hard-CBM cost:
  −0.044/−0.039 per-repeat vs −0.011/−0.015 pooled). Both are reported; neither may be
  cherry-picked. This affects S24-style equivalence readings and is a general warning for
  repeated-CV CBM papers. **High.**
- S30 primary family (6 contrasts) Holm-controlled; case-bootstrap secondary. n=10 repeats
  bounds resolution; CIs govern. **High.**

## 6. New Session-30 evidence (summary; full tables in results_v2.json)

Protocol: 534-case pool, both encoders, random vs prefix-grouped (33 groups) CV, 10×5,
S24-matched regularization (v2 primary; v1 fixed-C retained as sensitivity — directions agree).
- **H-A:** BB random−grouped = +0.026 R50 [0.013, 0.040], +0.013 DermLIP [0.006, 0.020]
  (Holm p ≤ 0.029); CBM3-L folding diffs smaller and non-significant after Holm.
  Interpretation is a *folding-scheme effect* (grouped folds are partially class-disjoint
  because prefix is diagnosis-coded), not a pure leakage estimate.
- **H-B:** OR7 3-level − binary = −0.0022 AUROC (both encoders, by construction) —
  the preregistered direction (3-level superior) is **refuted**; magnitude is negligible
  either way. S27's accuracy-ceiling penalty does not materialise as an AUROC penalty.
- **H-C:** hard CBM3 − BB under grouped folding = −0.044 R50 / −0.039 DermLIP per-repeat
  (CIs exclude 0; R50 CI crosses the −0.05 descriptive bound → inconclusive at 0.05;
  DermLIP CI inside ±0.05 → consistent with 0.05-equivalence), but pooled-OOF bootstrap
  (−0.011/−0.015, CIs include 0) is inconclusive. Soft CBM3 ≈ BB under both schemes
  (grouped: R50 0.763 vs 0.767; DermLIP 0.882 vs 0.875). **The S24 headline
  ("mediation costs nothing") is therefore folding- and estimand-sensitive for hard CBMs,
  and robust for soft CBMs.**

## 7. Reproducibility assessment

- S30: standalone script, alignment gates, recorded versions/seeds, bit-identical metric
  rerun. **High.** Limitation: our CBM3-L absolute level sits below S24's C3L
  (0.739 vs 0.798 random R50) — protocol details (concept-head training) differ in ways the
  slimmed copy cannot inspect; within-S30 contrasts are unaffected.
- Whole-project: frozen artifacts + 790 tests + hash ledgers on the remote (**Medium**,
  not locally re-run here). The consolidated notebook's §4 agent fallback (weakness 5) is
  the largest reproducibility caveat for the agent narrative.
- Slimmed-copy constraint: §§1–13 and §§14–26 of the notebook are now embedded-output
  displays; they cannot be re-executed without `src/` (deleted by user instruction).
  Only the new §27 (S30) cells re-execute from `data/` + S30 outputs.

## 8. Novelty assessment

No defensible novelty in models, data, checklist, LLM concept generation, or leakage theory
(Literature Matrix rows 1–9). Defensible novelty, narrowly: (i) first prefix-grouped folding
evaluation of CBM cost claims on Derm7pt (S30, building on S26's identifiability analysis);
(ii) empirical encoding-ablation refuting the AUROC extrapolation of S27's ceiling;
(iii) estimand-sensitivity demonstration for repeated-CV equivalence claims. This is
*measurement novelty* — publishable in principle at a specialist venue, not a
top-tier-methods contribution. **Confidence: High.**

## 9. Critical threats to validity (ranked)

1. Agent-provenance fallback in any run citing §4 (wrong causal story for the banks).
2. H2 unidentifiability being misread as "guidelines don't help" (they are untested, §23).
3. Diagnosis-coded prefix confounding all Derm7pt CV estimates (now quantified, S30).
4. Estimand/folding sensitivity of the headline equivalence claim (S30).
5. Calibration failure of soft CBMs hidden by AUROC equivalence (S24).
6. Licence-restricted DermLIP features in headline encoder comparisons.
7. Displayed-explanation orientation fragility (S25; 0.025 figure unverified locally).

## 10. Missing evidence & recommended improvements

Implemented in this audit cycle: S30 folding/encoding experiment; sanity-gate investigation;
independent literature matrix; this audit.
Still missing (prioritised): (1) a genuinely executed agent run with a pulled model and
logged calls, or removal of agent-causal language; (2) clinician review of the bank
(external, cannot be fabricated); (3) patient-level grouping (impossible on Derm7pt —
state it); (4) calibration-first reporting (reliability curves + ECE alongside AUROC);
(5) DermLIP licence resolution or R50-primary reframing; (6) manuscript merge of S27/S30
corrections (see `MANUSCRIPT_REVISION.md`); (7) the remote-only nine unexecuted analyses —
triage which are still valuable vs superseded by S24–S30.

**Bottom line:** the project contains a real, honestly-bounded measurement contribution
(C1–C5) surrounded by an unidentifiable causal claim (H2) and a provenance flaw in its
showcase execution. With S30 added and the language corrections in the companion documents,
it is a credible specialist-venue negative/measurement paper — not a top-tier methods paper,
and it should not be presented as one.

## Addendum 2026-12-05 — Sessions 31–33 (post-audit evidence)

- **S31 cross-dataset transfer (new, High confidence):** soft CBM ≥ black box both
  directions (PH²→Derm7pt +0.064 [0.029, 0.101]); hard CBM −0.069 Derm7pt→PH²
  [−0.140, −0.004]; checklist rule transfers best (0.936/0.945). First cross-cohort
  evidence in the project; alignment gates passed.
- **S32 calibration (new, High):** DermLIP slopes 0.91–1.06 (ECE ≤ 0.041); ResNet-50
  0.63–0.75 for BB and CBMs alike. S24's slope-2.61 soft-CBM figure is estimand-sensitive
  (repeat-averaging), reinforcing §5's warning.
- **S33 agent identifiability (new, High for execution, Medium for generalisation):**
  executed logged run (qwen2.5:3b, 19/20 valid). G arm → exactly the 3 major criteria
  every valid draw; U arm → ABCDE distractors; 9/9 pairs diverged (H2 testable);
  downstream G−U = −0.016 [−0.066, +0.035] (inconclusive; draws mode-collapse to
  ≈1 G / ≈4 U distinct banks). Weakness 5 is **partially resolved**: provenance is now
  clean for this experiment; the effect is behaviourally real (bank choice) but
  downstream-undetectable at this scale. H2's status changes from "unidentifiable" to
  "tested at 3B-agent scale: no detectable downstream advantage" — a weaker claim than
  the original hypothesis, honestly bounded.
- **Top-5% verdict (unchanged):** no. See Readiness addendum. The remaining gaps are
  structural (new method, multi-site data, human validation), not analytical.

## Addendum 2 (2026-12-05) — blocker-tackling sessions 34–36

Owner instructed tackling each remaining blocker. Outcomes, honestly bounded:

1. **No new method → PD-CBM attempted (negative).** Prefix-debiased soft CBM
   (train-fold IPW concept heads) costs −0.008 grouped AUROC [−0.011, −0.005] and
   −0.007 on the official test — debiasing removes partly-legitimate case-mix signal.
   The method component is designed, preregistered and evaluated; it does not help.
   Novelty blocker therefore stands in substance (no *effective* new method), with the
   attempt itself now part of the record. (Session 34)
2. **One dataset / no patient IDs → partially tackled, hard ceiling documented.**
   Lesion-stem grouping: 534 singleton groups in-pool (no detectable duplicate-lesion
   leakage; pool↔official overlap = 2 stems). Official-test eval (n=393, alignment
   verified exact after PD-06 filtering): soft CBM ≈ BB (−0.002 [−0.033, +0.031]) —
   parity at larger n. Patient IDs remain impossible (no such field exists); PH² remains
   200 cases. (Sessions 34–35 context)
3. **No clinician validation → bounded + protocolised, not fabricated.** Label-noise
   value-of-information: 20% noise costs −0.045 (train) to −0.121 (oracle test) AUROC —
   adjudication is worth a real study. `CLINICIAN_VALIDATION_PROTOCOL.md` specifies the
   smallest rigorous blinded study (≥2 dermatologists, 100 stratified cases, κ endpoints,
   ethics route). Until executed, the limitation stands.
4. **DermLIP licence → substituted.** Licence-clean CLIP ViT-B/16 (OpenAI weights,
   force_quick_gelu corrected) grouped BB 0.824 / soft CBM 0.823 — between R50
   (0.767/0.763) and DermLIP (0.875/0.882), reproducing soft parity on a third encoder;
   transfer Derm→PH² BB 0.822. Framing: R50+CLIP primary/redistributable, DermLIP
   sensitivity-only. (Session 36)

Net: blockers 2 (partially) and 4 (substantively) tackled; blocker 1 attempted with a
negative result; blocker 3 reduced to an executable protocol plus quantified motivation.
Top-5% verdict unchanged — these raise the specialist-journal ceiling, not the
selective-venue one.
