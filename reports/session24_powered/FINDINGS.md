# Session 24 — Findings: the powered decomposition

**Protocol:** `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md` (sha256 recorded in
`results_r50.json` → `ledger.protocol_sha256`), frozen before execution.
**Population:** 534 strategy-C cases (melanoma 149, prevalence 0.279).
**Design:** repeated stratified 5-fold CV × 10 repeats, nested hyper-parameter selection, identical
folds across every condition and both encoders.
**Encoders:** frozen ResNet-50 (committed features) and frozen DermLIP ViT-B/16 (research-use
features, not redistributed).
**Artifacts:** `reports/session24_powered/` (`oof_predictions_*.npz`, `results_*.json`,
`analysis_*.json`, `cross_encoder.json`, `permutation_control_*.json`).

> **Headline.** At adequate power the reported "major negative" does not replicate. A concept
> bottleneck — hard linear or soft — is **not materially worse** than a black-box probe on the same
> frozen features: every bottleneck is equivalent to the black box at a 0.05 AUROC margin, and the
> point estimates are within ±0.01. The binding factor is the **encoder** (R50 → DermLIP: +0.087 to
> +0.109 AUROC on *every* condition, including the black box), and the gap that remains is between
> the learned model and the **annotation ceiling** (0.958), not between the CBM and the black box.

---

## 1. Pipeline gates

| Gate | Result |
|---|---|
| Frozen-pipeline reproduction (linear C0/C1/C3 on the 80-case split) | C0 0.745233, C1 0.700229, C3 0.697178 — **bit-exact** against `reports/prospective_v2/results_test.csv` |
| Rule reconstruction reproduces `seven_point_score` | **1011 / 1011** released cases |
| Frozen-checkpoint reproduction (C3 rebuilt from `checkpoints/C3.npz`) | AUROC 0.697178 (|Δ| = 2.7×10⁻⁷) |
| Label-permutation negative control (5 permutations × 11 conditions) | R50 max AUROC **0.587**, DermLIP max **0.579** — consistent with 55 null draws at n = 534 (SE ≈ 0.027); no leakage |
| Repeat-wise stability | every declared contrast agrees in sign with its pooled estimate; repeat SD ≤ 0.009 |

## 2. Condition AUROC (repeat-averaged out-of-fold predictions, n = 534)

| Condition | What it is | R50 | DermLIP |
|---|---|---|---|
| `RULE` | the dataset's own seven-point score (annotations; no learning) | 0.9533* | 0.9533* |
| `OR7` | label head on **true** 7 concepts (ceiling, not deployable) | 0.9578 | 0.9578 |
| `OR3` | label head on **true** 3 concepts (ceiling) | 0.9364 | 0.9364 |
| `BB` | black-box probe on projected features | 0.8044 | 0.8918 |
| `C1L` | hard linear CBM, 7 concepts | **0.8081** | **0.8958** |
| `C3L` | hard linear CBM, 3 concepts | 0.7984 | 0.8938 |
| `C1S` | soft 7×3 bottleneck (5 seeds) | 0.8128 | 0.9013 |
| `C3S` | soft 3×3 bottleneck (5 seeds) | 0.8086 | 0.8999 |
| `R7` | **2-parameter monotone rule head** on C1L concepts | 0.8125 | 0.8941 |
| `R3` | 2-parameter monotone rule head on C3L concepts | 0.7938 | 0.8923 |
| `R3S` | 2-parameter monotone rule head on C3S concepts | 0.7904 | 0.8994 |
| `R3perm` | same head, seven-point weights randomly reassigned (control) | 0.8010 | 0.8931 |

\* computed on the pool directly, not through the CV harness (a rule needs no fitting).
Repeat-level SD is 0.010–0.012 for the R50 conditions and 0.004–0.010 for the DermLIP conditions.

## 3. Declared contrasts and verdicts

Verdicts follow the protocol's rule (§4): *equivalent at δ* iff the 95% CI lies inside ±δ;
*inferior/superior* iff it excludes the margin; otherwise *inconclusive*.

| ID | Contrast | Encoder | ΔAUROC [95% CI] | Verdict at 0.02 | Verdict at 0.05 |
|---|---|---|---|---|---|
| H-A1 | C1L − BB | R50 | **+0.0037** [−0.0212, +0.0295] | inconclusive | **equivalent** |
| H-A2 | C3S − BB | R50 | **+0.0042** [−0.0133, +0.0222] | inconclusive | **equivalent** |
| H-B1 | C3L − C1L | R50 | −0.0097 [−0.0192, +0.0007] | **equivalent** | equivalent |
| H-C1 | R3 − C3L | R50 | −0.0046 [−0.0186, +0.0097] | **equivalent** | equivalent |
| H-C3 | R3 − R3perm | R50 | −0.0072 [−0.0158, +0.0008] | **equivalent** | equivalent |
| H-A1 | C1L − BB | DermLIP | +0.0040 [−0.0115, +0.0204] | inconclusive | **equivalent** |
| H-A2 | C3S − BB | DermLIP | +0.0081 [−0.0045, +0.0202] | inconclusive | **equivalent** |
| H-B1 | C3L − C1L | DermLIP | −0.0021 [−0.0079, +0.0036] | **equivalent** | equivalent |
| H-C1 | R3 − C3L | DermLIP | −0.0015 [−0.0066, +0.0036] | **equivalent** | equivalent |
| H-C3 | R3 − R3perm | DermLIP | −0.0009 [−0.0059, +0.0043] | **equivalent** | equivalent |

**No confirmatory contrast reaches significance under Holm** (all p_holm ≥ 0.345). That is the
intended outcome of an equivalence-style design: the claims are *absences of material difference*,
not discoveries of a difference.

**Power.** The design resolves ≈0.036 AUROC on the H-A1 contrast (R50) and ≈0.023 (DermLIP) at 80%
power. A 0.02 margin would need ≈1,774 cases (R50) or ≈688 (DermLIP). **The 0.02 margin is therefore
not tested and no claim is made about it**; the 0.05 margin is resolved and passed.

## 4. What the decomposition says

| Factor | Effect on AUROC | Interpretation |
|---|---|---|
| Encoder (R50 → DermLIP), same condition | **+0.087 to +0.109** | the single largest factor in the study |
| Bank size (7 → 3 concepts) | **−0.0097** (R50), −0.0021 (DermLIP) | within a 2-point tolerance; consistently small |
| Head family (linear hard → soft bottleneck) | +0.005 (R50), +0.005 (DermLIP) | within tolerance |
| Concept mediation (BB → best bottleneck) | **+0.004 to +0.009** | no measurable cost; point estimates are *positive* |
| Label head (52 params → 2 monotone params) | **−0.0046 / −0.0015** | equivalent at a 0.02 margin |
| Distance to annotation ceiling (OR7 − C1L) | **+0.150 (R50), +0.062 (DermLIP)** | concept prediction is the remaining constraint |

**Difference-in-differences.** The bottleneck-vs-black-box gap changes by DiD = +0.0004 (C1L),
+0.0080 (C3L), +0.0039 (C3S) when the encoder is swapped: the encoder lifts *every* condition
together. The "cost of concept mediation" is therefore not an encoder artefact — it is ≈0 for both
encoders.

## 5. Three secondary findings worth reporting

1. **Concept accuracy and label AUROC decouple across head families.** Mean per-concept accuracy:
   C1L **0.701** (R50) / **0.759** (DermLIP) versus C1S **0.590** / **0.680**, while the label AUROC
   is *equal or higher* for the soft bottleneck. A soft bottleneck can therefore buy label
   performance with concept distributions that are individually less accurate — the leakage
   mechanism Havasi et al. (NeurIPS 2022) describe, observed here as a measurable trade-off. Any
   claim about "concept quality" must state which head produced it.
2. **The 2-parameter monotone rule head is equivalent in AUROC but not better calibrated than the
   free head** — and on the soft bottleneck it *repairs* calibration: R3S vs C3S changes AUROC by
   −0.018 [−0.032, −0.005] (R50; C3S slightly better ranked) while log-loss improves by **−0.097**
   [−0.137, −0.052]; on DermLIP the AUROC cost vanishes (−0.0005) and the log-loss gain remains
   −0.081. A monotone 1-D head is a calibration regulariser for an over-confident bottleneck.
3. **The permuted-weight control is also equivalent** (R3 − R3perm = −0.007 [−0.016, +0.001]).
   The specific *content* of the clinical weights does not matter for AUROC; what matters is the
   2-parameter monotone form. This is an honest limit on the "guideline-as-constraint" claim: the
   constraint, not the weights, does the work — the same shape of result the study found for the
   LLM agent (it responds to a guideline, not to its content).

## 5b. Margin calibration and repeat-level robustness

- **Margin exchange rate.** Resampling cases jointly for AUROC and balanced accuracy gives a slope of
  0.28–0.93 BA points per AUROC point: **0.05 AUROC ≈ 1.4–4.7 BA points** (0.02 AUROC ≈ 0.6–1.9).
  The margins are therefore behaviourally meaningful on a 28%-prevalence task.
- **Stricter variance model.** A t-interval over the ten repeat-level differences gives `C1L−BB`
  +0.0029 [−0.0002, +0.0060], `C3L−C1L` −0.0115 [−0.0147, −0.0083] (10/10 negative), `R3−C3L`
  −0.0044 [−0.0079, −0.0009], `R3−R3perm` −0.0073 [−0.0098, −0.0047] (R50); all DermLIP contrasts
  span zero or are within ±0.003. **No verdict at δ = 0.05 changes.**
- **One caveat.** `C3S−BB` is −0.0069 at the repeat level but +0.0042 pooled, because averaging
  predictions across repeats is a mild ensemble that favours the less stable condition. Mean
  per-condition AUROC over repeats is reported alongside the pooled value for this reason
  (`BB` 0.7934 vs 0.8044 pooled, R50).

## 6. What this overturns in the frozen manuscript

| Frozen claim | Powered result | Status |
|---|---|---|
| "Classification is not distinguishable from a black-box probe" (n=80, Δ = −0.0477) | Δ = +0.004 [−0.021, +0.030] at n=534; equivalent at 0.05 | **superseded** — the n=80 point estimate was noise; the direction even reverses |
| "Every learned bottleneck trails the dataset's rule by ≈0.205 AUROC" | Rule 0.9533 vs C1L 0.8081 (R50) → 0.145; vs DermLIP 0.8958 → 0.058 | **superseded in magnitude**; the qualitative claim survives but is mostly an encoder effect |
| "The shortfall is upstream in concept prediction" | confirmed: OR7 − C1L = +0.150 (R50), +0.062 (DermLIP) | **confirmed, quantified** |
| "H1 not testable" | now tested at δ = 0.05, inconclusive at δ = 0.02 with a stated power requirement | **improved** |
| "Pruning is nearly free" | −0.0097 [−0.019, +0.001] — equivalent at 0.02 | **confirmed** |

The frozen artifacts and the v1.0 manuscript are preserved untouched; these are new-estimate
statements, not edits to the record.

## 7. Limitations (declared)

- Internal repeated CV, not an external test set; fold dependence is not modelled by the case
  bootstrap, so intervals are mildly optimistic. Repeated CV is nonetheless far better powered than
  the single 80-case split that produced the frozen numbers.
- One dataset (Derm7pt, single acquisition family), one binary label, no patient identifiers.
- Concept labels come from a single annotation layer whose inconsistency rate is 12.7% of profiles
  on this pool (Nápoles et al. 2026 report 16.4% on the full released set) — this bounds every
  ceiling, including OR7.
- The DermLIP arm is a research-use derivative of a CC BY-NC-ND-licensed artifact; its features are
  not redistributed and the licence question remains open.
- The soft-bottleneck conditions are CPU-thread nondeterministic; mitigated by 5 seeds and 10
  repeats, and quantified by the repeat-level SD.
