# Experimental Improvement Plan — Session 30 (preregistered before execution)

**Status:** PREREGISTERED 2026-12-05, before any Session-30 model was fitted.
Design inspection before this plan was limited to file schemas, shapes, row counts and
label/concept distributions (no grouped-CV outcomes, no encoding-ablation outcomes computed).
Prior results motivating the hypotheses (Session 24 powered eval; Session 26 metadata audit;
Session 27 encoding ceiling) are already in the frozen record and are cited as prior evidence,
not re-derived here. This plan supersedes no prior protocol; it adds a new, separately
versioned experiment (`experiments/session30_prefix_grouped_encoding/`). All original frozen
artifacts are untouched (they are not present in this slimmed working copy; the experiment
reads only `data/`).

**Post-execution rename note (2026-12-05, owner request):** experiment directories were
renamed to drop session numbers after execution (e.g. `experiments/session30_prefix_grouped_encoding/`
→ `experiments/prefix_grouped_cv_encoding/`). The body below is the preregistered text and is
unchanged; read its paths through the mapping in `FINAL_RESEARCH_ASSESSMENT.md` (addendum:
"Directory rename"). No hypothesis, endpoint, or decision rule was altered by the rename.

## 1. Why a new experiment: the gap neither Session 24 nor Session 26 closed

- Session 24 (534 strategy-C cases, repeated stratified 5-fold CV ×10, both encoders) showed
  bottlenecks equivalent to the black box at a 0.05 AUROC margin under **random** folds.
- Session 26 showed the Derm7pt first path component ("prefix") is a **diagnosis-coded source
  directory**, strongly associated with the label (Cramér's V prefix-vs-binary-label = 0.584),
  so random folds place same-prefix cases on both sides of every split.
- No session evaluated any model under **prefix-grouped** folds, and no session empirically
  compared the 3-level concept encoding against a binary collapse (Session 27 computed the
  binary *ceiling* theoretically: 85.96% vs 97.38% accuracy cap, but fitted no binary model).

Two questions therefore remain open and are answerable from the cached features in `data/`:

## 2. Research questions and hypotheses

**RQ-A (folding).** How much of the Session-24 performance level depends on random folding
with same-prefix cases in train and test?
- **H-A:** AUROC under prefix-grouped CV is lower than under random CV for the same
  condition/encoder (paired by repeat). Decision: material inflation if the repeat-level
  95% CI for (random − grouped) excludes 0 in the positive direction for the black-box
  condition in both encoders; otherwise report the estimate and CI without a claim.
- *Declared nuance:* because prefix is diagnosis-coded (S26), grouped folds are partially
  class-disjoint. The random−grouped difference therefore mixes (i) same-source similarity
  leakage and (ii) class-composition shift between folds. It will be reported as a
  **folding-scheme effect**, not as a pure leakage estimate.

**RQ-B (encoding).** Does collapsing concepts from 3 levels to binary change bottleneck
classification performance, as Session 27's ceiling analysis predicts it must at the oracle?
- **H-B:** The binary-encoded oracle (OR7-binary) scores below the 3-level oracle
  (OR7-3lvl) under grouped CV. For learned bottlenecks (CBM-3, hard and soft) the
  3-level-vs-binary difference is estimated descriptively (direction not asserted,
  because binary targets are easier to predict even though they carry less information).

**RQ-C (mediation cost under grouping).** Does the Session-24 conclusion — concept mediation
costs ≈0 AUROC at adequate power — survive prefix-grouped folding?
- **H-C:** Under grouped CV, CBM-3-hard minus black-box remains within ±0.05 AUROC
  (descriptive margin, as in S24; a CI inside ±0.05 is reported as "consistent with
  equivalence at 0.05", never as proven equivalence, and a CI crossing a bound is
  reported as inconclusive at that margin).

## 3. Population, data, sample-size rationale

- **Population:** the 534 strategy-C pool cases in `data/manifests/primary_splits.csv`
  (official train+valid pool after the Sec. 5.4 asymmetric inconsistency filter and PD-06
  non-dermoscopic exclusion; 149 melanoma, prevalence 0.279 — same population as S24).
  The official test split (393) is **not touched**: no fitting, no scoring.
- **Features (cached, read-only):**
  `data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz` (ResNet-50, 534×2048)
  and `data/features/derivatives/dermlip_pool534_dce9c7ee3bd4ede7.npz` (DermLIP ViT-B/16,
  534×512; file embeds licence field "research-use-only").
- **Alignment gates (must pass or the run aborts, no fallback):**
  (1) `primary_splits.csv` row order matches both npz files: `y` identical and the seven
  `*_lvl` columns identical to npz `c`.
  (2) Level semantics derived by joining `meta.csv` concept strings on `case_num`:
  each raw string must map to exactly one level integer; the mapping table is printed
  into the results file. Binary collapse is defined on raw strings
  (pigment_network: atypical=1; streaks: irregular=1; pigmentation: diffuse/localized
  irregular=1; regression_structures: blue areas/white areas/combinations=1;
  dots_and_globules: irregular=1; blue_whitish_veil: present=1;
  vascular_structures: dotted/linear irregular=1 — i.e. the levels carrying a positive
  seven-point score in Kawahara et al. 2019, Table I).
- **Sample size:** fixed by the available pool (534). Session 24 measured an 80%-power
  detection floor of ≈0.036 AUROC for case-level contrasts at this n; grouped folds have
  only ~34 prefix groups, so effective information is lower and CIs — not p-values — are
  the primary inferential output. No new cases are manufactured.

## 4. Design

Factorial: **encoder** (ResNet-50, DermLIP) × **folding** (random stratified, prefix-grouped
StratifiedGroupKFold) × **condition** (below) × **encoding** (3-level, binary; oracles and
CBMs only). 10 repeats × 5 folds per scheme. Repeat seeds: random scheme 20261205+r
(same base as S24); grouped scheme 777000+r (declared new). All preprocessing fitted on
train folds only: StandardScaler → PCA(128) → logistic heads (C=1.0 fixed for every head;
*declared simplification* vs S24's nested tuning — identical settings across arms keep the
folding/encoding contrasts internally valid, at the cost of exact S24 point-estimate
reproduction, which is therefore a sanity check, not an equality gate).

| Condition | Definition |
|---|---|
| BB | PCA features → logistic label head (black box) |
| CBM3-L | concept heads (3 concepts: pigment_network, dots_and_globules, blue_whitish_veil) → argmax one-hot → logistic label head |
| CBM3-S | concept heads → predicted probabilities → logistic label head |
| OR7 | true 7 concepts (encoding-dependent representation) → logistic label head |

Concept heads: multinomial logistic (3-level) / binary logistic (binary), C=1.0, on PCA
features. Label heads: binary logistic, C=1.0. No test-fold information enters any fit.

## 5. Metrics and statistical analysis plan

- Per repeat: pooled out-of-fold AUROC (each case predicted once per repeat), accuracy at
  0.5, log-loss. Primary metric: AUROC (comparable to S24).
- **Primary inference:** paired per-repeat differences for the 6 primary contrasts
  (H-A: BB and CBM3-L under each encoder = 4; H-B: OR7 3lvl−binary under grouped, each
  encoder = 2). Report mean difference across 10 repeats with a t-based 95% CI and a
  Wilcoxon signed-rank p, Holm-adjusted across the 6. n=10 repeats bounds attainable
  Wilcoxon resolution (min two-sided p = 0.002); CIs govern interpretation.
- **Secondary:** case-level percentile bootstrap (2,000 resamples, seed 0) on
  repeat-averaged OOF probabilities for each primary contrast; H-C reported on the same
  grouped-CV OOF probabilities with the ±0.05 descriptive-margin language of §2.
- All 24 encoder×folding×condition×encoding cell means are reported (no selective
  reporting); CBM3-S and the random-scheme encoding contrasts are secondary/descriptive.
- Sanity check (declared in advance): random-scheme OR7 and BB point estimates should land
  near S24's (OR7 0.9578; BB 0.8044 R50 / 0.8918 DermLIP). A deviation >0.03 AUROC triggers
  investigation of protocol differences before any interpretation.

## 6. Expected limitations (declared in advance)

1. Prefix is diagnosis-coded, not a patient/source ID: grouped CV is partially
   class-disjoint, so H-A estimates a folding effect, not pure leakage (see §2).
2. ~34 groups, several single-class: grouped test folds are compositionally extreme;
   pooled-OOF AUROC (not per-fold means) is used for this reason.
3. Fixed C=1.0/PCA-128 differs from S24's nested tuning; absolute levels are not directly
   comparable, within-S30 contrasts are.
4. Single dataset (Derm7pt pool), frozen encoders; DermLIP features are research-use-only
   derivatives and cannot be redistributed.
5. Results cannot rescue H1/H2 identifiability from the original 80-case protocol; S30
   addresses folding and encoding only.

## 7. Reproducibility requirements

Standalone script `experiments/session30_prefix_grouped_encoding/run_session30.py`
(dependencies: numpy, pandas, scikit-learn, scipy, matplotlib only; reads `data/` only).
Outputs: `results.json` (config, versions, seeds, level-mapping table, per-repeat metrics,
contrasts), `condition_metrics.csv`, `oof_predictions_<encoder>_<scheme>.npz`
(repeat-averaged), `fig_grouped_vs_random.png`. No original artifact is overwritten
(none is read except `data/` inputs). Runtime and per-stage timings logged in results.

## 8. Deviation log

- **D-30.1 (filed after v1 execution, before any v2 outcome was computed).**
  The preregistered sanity gate triggered: v1 random-arm BB AUROC was 0.758 (R50) /
  0.837 (DermLIP) vs Session 24's 0.804 / 0.892 (deviation > 0.03), while OR7 matched
  (0.9571 vs 0.9578). Investigation (factor check, BB only) attributed the gap to the
  fixed C=1.0: Session 24's recorded nested selections chose C=0.01 for BB and concept
  heads (`reports/session24_powered/results_r50.json` → `hyperparams`, remote @88c1554),
  and C=1.0 on scaled PCA features yields overconfident probabilities (v1 BB log-loss
  1.47 R50 vs S24 0.48). **Amendment:** v2 (primary confirmatory) sets C_BB=C_concept=0.01,
  C_label=C_oracle=1.0 — values from S24's recorded selections, not from S30 outcomes.
  Hypotheses, contrasts, folds and decision rules are unchanged. v1 results are retained
  in full as a sensitivity analysis (`results_v1_fixedC.json` etc.). Within-experiment
  contrasts were internally valid in both versions (identical settings across arms);
  absolute levels and the H-C mediation-cost magnitude are protocol-sensitive and are
  reported for both versions.
- **Implementation note (v1+v2):** label heads are fitted on train-fold concept-head
  predictions (sequential convention of Koh et al. 2020, matching S24). Train-fold concept
  probabilities are therefore in-sample for the label head — a declared limitation shared
  with the prior protocol, listed here because the preregistration did not spell it out.
- **sklearn API fix:** `RepeatedStratifiedKFold`/`StratifiedGroupKFold` called with
  keyword arguments (sklearn 1.9); no design change.

---

# Addendum (2026-12-05, filed before Session 31/32/33 execution)

Owner question: can this work stand in the worldwide top ~5%? Independent answer: no on
current evidence (see `PUBLICATION_READINESS_ASSESSMENT.md`). The sessions below close the
closable gaps a top-tier reviewer would cite. Hypotheses and decision rules are fixed here,
before any Session 31/32/33 outcome is computed.

## Session 31 — Cross-dataset transfer Derm7pt ↔ PH² (new)

- **RQ:** Do BB/CBM/oracle/rule performances transfer across the two public cohorts, and
  does the CBM-vs-BB cost survive transfer? (S29 measured *within*-PH² CV only.)
- **Design:** binary concept encoding (avoids inventing PH² level mappings; mapping:
  PH² PN/DaG `AT`=1, streaks/regression/BWV `P`=1, else 0; Derm7pt binary per S30
  `POSITIVE` sets restricted to the 5 shared concepts). ResNet-50 features only (no PH²
  DermLIP features exist locally). Scaler+PCA128 fit on source only; C_BB=C_concept=0.01,
  C_label=C_oracle=1.0 (S30 v2 settings).
  Direction A (primary): train Derm7pt pool (534) → test PH² (200).
  Direction B (secondary): train PH² (200) → test Derm7pt pool (534).
  Conditions: BB, CBM5-L (hard), CBM5-S (soft), OR5 (true concepts), Rule5 (weighted
  checklist score AUROC, threshold-free; weights PN/BWV=2, others=1).
- **Alignment gates (abort if failed, no fallback):** within-PH² 5-fold CV BB AUROC ≥ 0.90
  and OR5 ≥ 0.88 (S29 replication levels: BB 0.963, OR5 0.937); feature row order assumed =
  `PH2_dataset.txt` row order, tested by these gates.
- **Metrics:** target AUROC + case-bootstrap 95% CI (2,000, seed 0) for every condition;
  accuracy/log-loss/calibration slope descriptive. **H-X1:** transfer AUROC < within-source
  AUROC (estimated, CI-based). **H-X2:** CBM5−BB on target reported with CI; ±0.05
  equivalence language only if the whole CI lies inside ±0.05 (PH² has 40 positives —
  most contrasts will be inconclusive, which will be reported as such).
- Official Derm7pt test untouched. PH² used as target (A) and as training source (B),
  declared.

## Session 32 — Calibration audit on Session-30 OOF predictions (descriptive, prespecified)

- **Inputs:** `experiments/session30_prefix_grouped_encoding/oof_predictions_v2.npz`
  (repeat-averaged), conditions BB/CBM3-L-3lvl/CBM3-S-3lvl, both encoders × schemes.
- **Metrics per condition:** calibration intercept/slope (logistic recalibration of
  logit(p)), ECE (10 equal-count bins), Brier score; reliability-bin table saved.
  No hypotheses; no refitting; no model selection. Purpose: test whether S24's
  AUROC-equivalence hides probability-quality failure under grouped folds.

## Session 33 — Agent identifiability experiment RQ4′ (new)

- **Model:** Ollama `qwen2.5:3b` (exact tag; verified present 2026-12-05), temperature 0.7,
  per-draw seed = draw index. **Abort-don't-fallback:** every raw prompt/response logged to
  `calls.jsonl` with SHA-256; if >20% of calls error/unparseable, stop and report blocker.
- **Task (both arms identical except guideline text):** from a 13-concept candidate pool
  (7 annotated Derm7pt concepts + 6 unannotated ABCDE distractors: asymmetry, border
  irregularity, color variegation, diameter, elevation, ulceration), select a bank of
  3–7 concepts, rank them by importance, justify each in one line. Arm G prompt includes
  the seven-point checklist (criteria + weights from the project schema); arm U does not.
  10 draws/arm, paired by seed.
- **Primary endpoint (identifiability):** paired bank divergence (Jaccard distance of
  selected sets). **Decision rule fixed in advance:** H2 is testable only if ≥7/10 pairs
  diverge; otherwise the conclusion is "unidentifiable at this agent/scale" — reported,
  not spun.
- **Secondary endpoints:** annotated coverage (selected ∩ 7 annotated), guideline-criterion
  coverage, downstream grouped-CV AUROC (S30 v2 protocol, ResNet-50, grouped folds) of
  CBM-L using each draw's *matched annotated subset* (draws with zero matched concepts
  counted unevaluable). G−U downstream contrast reported with draw-level CI, descriptively
  (n=10 draws bounds resolution).
- **Runtime box:** if the agent loop cannot complete 20 draws in 45 minutes, stop and
  report partial results with counts — no fabricated completions.

---

# Addendum 2 (2026-12-05) — blocker-tackling sessions 34/35, preregistered before execution

Owner instruction: tackle each of (1) no new method, (2) one dataset/no patient IDs/small PH²,
(3) no clinician validation, (4) DermLIP licence. Feasible tackles filed here in advance:

## Session 34 — PD-CBM: prefix-debiased soft CBM + lesion grouping + official-test eval

- **New method component (PD-CBM):** concept heads fitted with prefix inverse-propensity
  weights computed **on the train fold only**: for prefix g, P̃(y=1|g) with Laplace smoothing
  (n₁+1)/(n_g+2); w_i = P̃(y_i)/P̃(y_i|g_i) (i.e. P(y)/P(y|g) for positives,
  (1−P(y))/(1−P(y|g)) for negatives), clipped to [0.25, 4]. Label head unweighted (primary).
  Rationale: Sessions 26/30 showed prefix is diagnosis-coded; standard concept heads can
  exploit prefix-correlated features. No prior CBM variant debiases concept learning w.r.t.
  this grouping (GroupDRO-style robustness exists generally; application here is the claim,
  labelled incremental).
- **Eval A (grouped CV, primary):** pool 534, ResNet-50, prefix-grouped folds
  (seed 777000, 10×5, S30 v2 settings otherwise): BB, STD-S (standard soft CBM3-3lvl),
  PD-S (debiased concept heads). Primary contrast PD-S − STD-S per-repeat AUROC (mean, t-CI,
  Wilcoxon). Direction not asserted (Deleting spurious signal could cost AUROC if prefix
  signal is partly legitimate prevalence information — either result is reportable).
- **Eval B (lesion-group sensitivity):** groups = filename stem of `derm` image with trailing
  "bis" stripped (same-lesion duplicate proxy; **not** patient IDs — documented as proxy).
  StratifiedGroupKFold 5×5 (seed 888000) for BB and STD-S; reported descriptively vs
  prefix-grouped and random schemes.
- **Eval C (larger held-out):** single fit on full pool → evaluate on official-test features
  (`official_test_*.npz`, n=393) for BB/STD-S/PD-S. **Alignment gate:** within-official-test
  5-fold CV BB ≥ 0.70 and OR7 ≥ 0.85 required (row-order assumption = official_splits.csv
  official-test order), else Eval C aborted as alignment-suspect. Disclosure: the project
  record states the official test was executed repeatedly during earlier debugging
  (reporting-only split); S34 models never train on it, but it is not a pristine test set.
- Patient IDs: **unresolvable** on Derm7pt as released (no such field exists in meta.csv —
  verified by inspection); lesion-stem grouping is the ceiling proxy. Stated, not papered over.

## Session 35 — Annotation-noise value-of-information (clinician-validation motivation)

- **Question:** how much AUROC does concept-label noise cost, i.e. what would clinician
  adjudication of concepts buy? (No clinician data exists; this bounds its value.)
- **Design:** grouped 5-fold (seed 777000), ResNet-50, soft CBM3-3lvl (S30 v2 settings).
  Corrupt **train** concept labels at rates {0, 5, 10, 20}% (flip to a uniformly chosen
  other level, seed 42 fixed per rate; test labels clean). Companion oracle arm: corrupt
  **test** true concepts at same rates (label head trained clean). Endpoints: AUROC drop
  vs 0% per rate; concept-head accuracy drop. Descriptive, no significance claims.
- **Deliverable:** analysis + a ready-to-run clinician validation protocol
  (`research_audit/CLINICIAN_VALIDATION_PROTOCOL.md`) for a future real study — protocol
  only, no simulated raters presented as clinicians.

## Licence-clean encoder substitution (contingent, timeboxed)

Attempt: extract CLIP ViT-B/16 features (permissive weights) for pool + PH² with a CPU
torch install in the throwaway venv; rerun grouped BB/STD-S contrasts R50 vs CLIP vs
DermLIP (S30 refs). Abort criterion: install/download/inference not complete in ~30 min →
document blocker; ResNet-50-primary framing (already in docs) stands as the mitigation.
DermLIP features themselves are never redistributed (research-use-only, embedded field).
