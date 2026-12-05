# Experimental Improvement Plan (pre-execution protocol)

**Status:** frozen before execution. Any change after first execution is recorded as a deviation in
§10. Protocol file hash is recorded in `reports/session24_powered/protocol_snapshot.json` at run
time.

**Lineage.** This is a **new protocol**, not an amendment to `configs/preregistration_v2.md`. The
v2 confirmatory bundle and its frozen artifacts are untouched. This protocol governs
`session24`–`session26` only. It is retrospective in the sense that the dataset and pipeline are
already fixed; it is *prospective* with respect to every number it produces: no new outcome had
been computed when the hypotheses and decision rules below were written.

---

## 1. Why the original design cannot answer the questions

The v2 design asked the classification question at n=80 (23 melanoma) and obtained a CI half-width
of ≈0.065 AUROC. The study's own prospective sizing requires n≈1,354 for a 0.02 margin and n≈217
for 0.05. The 534-case strategy-C pool was available and never used for a classification
contrast. Meanwhile the frozen table mixes head families (linear C1 = 0.7002, soft C4_nn = 0.7391,
black box = 0.7452), so the literature's central question — *what does concept mediation cost?* —
cannot be read off it.

## 2. Population and sample size rationale

- **Population:** the 534 strategy-C cases in `data/manifests/primary_splits.csv` (melanoma 149,
  prevalence 0.279). These are the same cases the frozen study reports on; pooling them for CV
  triples-plus the effective sample of the classification contrast.
- **Why 534 and not 609:** the strategy-C filter is the study's declared design (remove
  internally inconsistent concept profiles, keep all melanoma). Using the unfiltered pool would
  change the estimand. The unfiltered re-report (S-g) remains the declared sensitivity analysis
  and is not re-used here.
- **Sample-size rationale:** at n=534 a paired AUROC contrast with per-case SD ≈0.38 (the value
  observed in the frozen bootstrap) has a standard error ≈0.016, giving 80% power to detect
  ≈0.045 and a TOST at δ=0.05 with good power. This is the largest labelled set the project
  legitimately has. **No cases are added, imputed, or synthesised.**

## 3. Design

**Repeated stratified K-fold cross-validation.** K = 5 folds, R = 10 repeats, stratified on `y`,
seeds 20261205…20261214 (`RepeatedStratifiedKFold` semantics: fresh permutation per repeat).
Every condition is fitted on **identical folds**; all contrasts are therefore paired at the case
level within a repeat.

**Nested hyperparameter selection.** Inside each training fold, a 4-fold inner CV selects the
label-head regularisation `C` (grid `[0.01, 0.1, 1, 10]`) and the concept-head `C` (same grid).
The outer test fold never informs any selection. This is stricter than the original pipeline,
which selected `C` on a fixed 80-case validation split.

**Projection.** `StandardScaler` + `PCA(n_components=min(128, n_train−1))` fitted **inside each
training fold**, refitted per encoder. The original pipeline fitted PCA once on the 374-case
training split; per-fold fitting is required for honest CV.

### 3.1 Conditions

| ID | Description | Free parameters (label stage) |
|---|---|---|
| `BB` | black-box logistic probe on projected features (the v2 `C0`) | 129 |
| `C1L` | hard linear CBM, 7 concepts | 52 |
| `C3L` | hard linear CBM, 3 concepts (v2 `C3` bank: pigment network, dots and globules, blue-whitish veil) | 28 |
| `C1S` | soft K×3 bottleneck, 7 concepts, 5 seeds averaged | — |
| `C3S` | soft K×3 bottleneck, 3 concepts, 5 seeds averaged | — |
| `R7` | **rule-structured monotone head** on `C1L`'s predicted concept distributions | 2 |
| `R3` | rule-structured monotone head on `C3L`'s predicted concept distributions | 2 |
| `R3S` | rule-structured monotone head on `C3S`'s soft bottleneck distributions | 2 |
| `R3perm` | same head with the seven-point weights randomly permuted across the 3 concepts (negative control, 10 permutations, seeded) | 2 |
| `OR7`, `OR3` | label head on **true** concept levels (ceiling; annotations; not deployable) | 52 / 28 |
| `RULE` | the dataset's own `seven_point_score` (no learning; annotations) | 0 |

**Rule-structured head (formal definition).** With concept probabilities `p_j(ℓ)` and the
published checklist weights `w` (major criteria 2: pigment network, blue-whitish veil, vascular
structures; minor criteria 1: streaks, pigmentation, dots and globules, regression structures) and
the criterion thresholds `t` (level ≥ 2 for pigment network, streaks, pigmentation, dots and
globules, vascular structures; level ≥ 1 for regression structures and blue-whitish veil — this
reconstruction reproduces the dataset's `seven_point_score` on **1011/1011** cases, verified in
this session):

```
s(x) = Σ_j w_j · P_j(level_j ≥ t_j)
logit(p = melanoma) = a · s(x) + b,   with a ≥ 0
```

`a, b` are fitted by maximum likelihood on the training fold (scipy `minimize`, L-BFGS-B,
`a ∈ [0, 50]`). Interpretation: the clinical rule becomes the *only* concept→label map; `a` can
only be non-negative, so no concept can be credited with the wrong direction. This is
"guideline conditioning at the model level" as opposed to prompt text.

### 3.2 Encoders

1. **R50** — frozen `torchvision` ResNet-50 (IMAGENET1K_V1), committed feature caches
   (`data/features/*.npz`).
2. **DermLIP** — frozen `redlessone/DermLIP_ViT-B-16` @ `2509ca14…`, loaded from the study's
   pinned local snapshot (`experiments/session17_e3/encoder/snapshot`), features extracted for the
   534 pool with the identical harness (resize 224, CLIP normalisation, no fine-tuning).
   **Licence:** non-commercial research use under the study's existing access terms; the new
   feature archive is **not committed** while the release question is unresolved.

## 4. Hypotheses and decision rules (declared)

Margins: **δ₁ = 0.02** (the margin the v2 protocol declared but could not attain) and
**δ₂ = 0.05** (the margin v2 examined as an alternative).

For a paired AUROC difference Δ (condition − reference) with two-sided 95% CI [L, U]:

| Verdict | Rule |
|---|---|
| equivalent at δ | `L > −δ` and `U < δ` |
| inferior at δ | `U < −δ` |
| superior at δ | `L > δ` |
| inconclusive at δ | otherwise |

Equivalence additionally requires a **TOST** pass (both one-sided tests at α = 0.025), which
returns the same verdict under the alpha-spending convention used here.

| ID | Contrast (primary reference first) | δ | Declared expectation |
|---|---|---|---|
| **H-A1** | `C1L − BB` | 0.02 | inferior at 0.02 (the hard bottleneck costs more than 2 AUROC points) |
| **H-A2** | `C3S − BB` | 0.05 | equivalent or inconclusive; we expect non-inferiority |
| **H-B1** | `C3L − C1L` | 0.02 | equivalent (bank size 3 vs 7 costs < 2 points) |
| **H-C1** | `R3 − C3L` | 0.02 | equivalent (2-parameter rule head matches the 52-parameter free head) |
| **H-C2** | `R3` vs `C3L` on log-loss | n/a | R3 lower (better calibrated) |
| **H-C3** | `R3perm − R3` | 0.02 | R3 superior to its weight-permuted control |
| **H-B2** | DermLIP `C3L − BB` vs R50 `C3L − BB` | direction | DermLIP reduces the hard-bottleneck cost |
| **H-E1** | attribution (session 25) | n/a | shipped display's top-1 agreement < 0.5 and < Shapley's |

Family for Holm correction: the six AUROC contrasts H-A1, H-A2, H-B1, H-C1, H-C3, H-B2 at
δ = 0.02. H-C2 and H-E1 are secondary and reported with their own CIs.

**H-A2/H-B1/H-C1 are equivalence claims and are only asserted when the CI excludes ±δ.** A wide
interval is reported as *inconclusive*, never as equivalence — the error the v2 manuscript
correctly avoided for pruning but has no machinery to detect.

## 5. Metrics

- Primary: AUROC on the pooled out-of-fold predictions.
- Secondary: log-loss, Brier score, balanced accuracy at 0.5, calibration slope and intercept.
- Concept stage: mean per-concept level accuracy, mean per-concept log-loss (where applicable).
- Stability: per-repeat SD of each metric across the 10 repeats.

## 6. Statistical analysis plan

1. **Out-of-fold predictions.** For each condition, each case receives one prediction per repeat
   (5 folds × 10 repeats ⇒ 10 out-of-fold predictions per case). The analysis quantity per
   condition and repeat is the pooled AUROC over all 534 cases.
2. **Point estimate.** Mean over the 10 repeats.
3. **Interval.** Case-level cluster bootstrap, B = 2000, seed 0, on the repeat-averaged
   out-of-fold predictions (each bootstrap sample resamples cases, taking each case's
   repeat-averaged prediction). The paired difference uses the same resampled cases for both
   conditions. Percentile interval.
4. **Repeat-level dispersion.** SD of the 10 per-repeat differences; reported as a design-stability
   diagnostic, not as the CI.
5. **Power.** For each contrast,
   `n_required(δ) = n · (z_{0.975} + z_{0.80})² · σ̂² / δ²`, where σ̂ is the SD of the per-case
   paired contribution implied by the bootstrap; reported as "cases needed for 80% power at δ".
   This is an approximation for a difference of correlated AUCs and is labelled as such.
6. **Multiplicity.** Holm (full precision) over the six declared AUROC contrasts.
7. **Negative control.** The entire pipeline is re-run on 5 label permutations of `y` (seeds
   9001–9005), single repeat of 5 folds; every condition must yield AUROC ≈ 0.5 (we report the
   maximum over conditions and permutations and treat > 0.60 as a pipeline defect).

## 7. Reproducibility requirements

- Every condition seed, fold assignment, seed list, hyperparameter grid, and selected `C` written
  to `reports/session24_powered/results.json`.
- Out-of-fold predictions stored as `oof_predictions.npz` (keys `<condition>__<repeat>`).
- SHA-256 of every input artifact and every output recorded in `hash_ledger.json`.
- Scripts are deterministic given seeds; neural conditions are the only stochastic component and
  their repeat-level SD is reported.
- Environment: `environment.lock`; runtime recorded.

## 8. Expected limitations (declared in advance)

- CV on 534 cases is not external validation; no patient identifiers exist; single dataset.
- Repeated CV underestimates variance relative to a truly independent test set; the cluster
  bootstrap over cases does not model fold dependence. Reported honestly as "internal
  validation".
- The rule head assumes the published checklist *scoring* is the correct functional form; a
  wrong rule can only hurt, so a negative result is informative and a positive result is
  conservative.
- DermLIP features are a derivative of a CC BY-NC-ND-licensed artifact; the arm is research-only
  and its artifacts are not redistributed.
- `C1S`/`C3S` inherit CPU thread nondeterminism; mitigated by 5 seeds per condition and repeated
  folds.

## 9. What would falsify the direction

If `C1L − BB` turns out equivalent at 0.02, the "concept bottleneck costs accuracy" claim
collapses for this dataset and the paper becomes a *positive* result about hard bottlenecks —
which would be reported as such. If `R3` is *worse* than `C3L` by more than the margin, the
rule-as-constraint contribution is falsified and is reported as a negative.

## 10. Deviation log

| ID | Date | Deviation | Reason | Effect on verdicts |
|---|---|---|---|---|
| — | — | (none yet) | — | — |
