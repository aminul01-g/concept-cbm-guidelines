# Session 28 — architectural baselines on identical frozen features and folds

**Protocol:** `research_audit/PROTOCOL_ADDENDUM_S28.md` (frozen before execution).
**Deviations:** `research_audit/PROTOCOL_DEVIATIONS_S28.md` (`S28-D1`, the integrity-gate
substitution; `S28-D2`, the leakage anchor's status).
**Scripts:** `scripts/session28_architectural_baselines.py` (fitting),
`scripts/session28_architectural_analysis.py` (contrasts and decision rules).
**Artifacts:** `oof_predictions_{r50,dermlip}.npz`, `results_*.json`, `analysis_*.json`,
`condition_metrics_*.csv` in this directory.

## What was asked

Revision 2.1's central measurement (B1) is that concept mediation costs nothing on this pool at a
0.05 AUROC margin, and §6.3 attributes the remaining distance to the true-concept reference
(`OR7 − C1L = +0.150`) to *concept prediction*. Both were measured with linear-shaped heads. The
literature ships architectures claimed to close exactly that gap. S28 fits four of them beside the
Session-24 conditions, on the same 534 cases, the same frozen features, the same projection and the
same 50 folds.

| Condition | What it is |
|---|---|
| `CEM7` | Concept Embedding Model (Espinosa Zarlenga et al., NeurIPS 2022): 3-level concept embeddings, `m = 16`, shared probability generator, linear `c2y`, α = 1, five seeds |
| `C1MLP7` | the `C1L` concept distributions + a 32-unit nonlinear label head (CBM-Suite's non-linearity remedy) |
| `C1DIST7` | the `C1L` concept distributions + a head distilled from the fold's own black box (CBM-Suite's distillation remedy) |
| `C1HYB7` | hybrid side channel: label head sees concepts **and** features (leakage anchor, not concept-mediated) |

## Integrity of the design (S28-H1)

The protocol demanded bit-exact reproduction of the Session-24 out-of-fold predictions. It failed on
ResNet-50 (max |Δp| = 7.7e-4) and passed on DermLIP (2.3e-13). Diagnosis, recorded in full in
`S28-D1`: Session 24's **own** code re-run reproduces its R50 artifact only to 3.26e-4, at three
thread counts (3.19e-4 / 4.26e-4 / 3.20e-4), so the limit is L-BFGS's stopping tolerance on an
ill-conditioned 128-dim projection, not this harness. The substituted gate is structural: **all 50
folds select the same `BB` `C` (0.01), the same `n_pca` (128) and the same `C1L` concept/label `C` as
the Session-24 ledger — 0 mismatches** — and the perturbation moves AUROC by 5e-5 and the
`C1L − BB` contrast by 7e-5.

## Conditions

| Condition | R50 AUROC | R50 accuracy | DermLIP AUROC | DermLIP accuracy |
|---|---|---|---|---|
| `OR7` (true concepts, reference) | 0.9578 | 0.9082 | 0.9578 | 0.9082 |
| `C1DIST7` | **0.8129** | **0.8034** | 0.8921 | 0.8502 |
| `CEM7` | 0.8122 | 0.7603 | **0.9022** | 0.8408 |
| `C1S` | 0.8128 | 0.7584 | 0.9013 | 0.8427 |
| `C1L` | 0.8081 | 0.7996 | 0.8958 | 0.8652 |
| `C1MLP7` | 0.8079 | 0.7640 | 0.8942 | 0.8390 |
| `C1HYB7` (leakage anchor) | 0.8051 | 0.7903 | 0.8925 | 0.8464 |
| `BB` | 0.8044 | 0.7865 | 0.8918 | 0.8446 |

`OR7` does not consume features, so it is identical across encoders — a useful internal check.

## Declared contrasts (S28-H2), AUROC, paired case bootstrap

| ID | Contrast | ResNet-50 | DermLIP | Verdict at 0.02 / 0.05 |
|---|---|---|---|---|
| H-D0 | `CEM7 − C1S` | −0.0007 [−0.0057, +0.0042] | +0.0010 [−0.0027, +0.0047] | equivalent / equivalent |
| H-D1 | `CEM7 − C1L` | +0.0041 [−0.0139, +0.0209] | +0.0064 [−0.0068, +0.0186] | equiv.@0.05 (R50: inconcl.@0.02) |
| H-D2 | `CEM7 − BB` | +0.0078 [−0.0065, +0.0219] | +0.0104 [+0.0013, +0.0193] | equivalent / equivalent |
| H-D3 | `C1MLP7 − C1L` | −0.0002 [−0.0046, +0.0044] | −0.0017 [−0.0071, +0.0029] | equivalent / equivalent |
| H-D4 | `C1DIST7 − C1L` | +0.0048 [−0.0010, +0.0106] | −0.0038 [−0.0115, +0.0036] | equivalent / equivalent |

**No contrast reaches Holm significance** (smallest p_holm = 0.13, the DermLIP `CEM7 − BB`). The
design was powered to detect **0.025** (R50) and **0.018** (DermLIP) at 80% power on `H-D1`; the
observed effects are 0.004 and 0.006. This is a *powered null*, not an unpowered one.

**H2 decision (mechanical, per protocol).** No declared contrast is superior or inferior at 0.05 →
the verdict is **unchanged**: the equivalence claim stands, now with the published state-of-the-art
CBM architecture and both CBM-Suite remedies as controls. The strongest version of the paper's
sentence is now: *on this pool, a concept-mediated model is equivalent to a black box at 0.05 under a
logistic head, a softmax bottleneck, a concept-embedding bottleneck with a linear label layer, a
nonlinear concept-to-label head, and a distilled head.*

## H3 — how much of the true-concept gap is label-head capacity?

| | R50 | DermLIP |
|---|---|---|
| `OR7 − C1L` | +0.1497 | +0.0620 |
| `OR7 − best concept-only` | +0.1449 (`C1DIST7`) | +0.0556 (`CEM7`) |
| gap closed by architecture | **3.2%** | **10.3%** |

Both are below the pre-registered 25% threshold, so the §6.3 sentence *"the remaining constraint is
concept prediction"* **stands** and is now supported against an architecture that is designed to
close it. `OR7 − CEM7` is +0.1456 [+0.1060, +0.1866] on R50 and +0.0556 [+0.0267, +0.0852] on
DermLIP — both superior to the concept-only model at 0.02. The gap is upstream of the label head.

## H4 — the leakage anchor

`C1HYB7 − BB` = +0.0007 [−0.0002, +0.0016] (R50) and +0.0007 [−0.0001, +0.0014] (DermLIP). Allowing
the label head a bypass onto the 128-dim image projection adds **less than one thousandth of an AUROC
point** over the black box. On this feature space the concept layer is not losing information that a
side channel can recover: the two pathways see the same frozen embedding, and the concepts carry
essentially all of what the probe can use.

## One measured trade-off worth naming

`CEM7` predicts concepts *less* accurately than `C1L` — mean per-concept level accuracy **0.578 vs
0.697** (R50) and **0.670 vs 0.767** (DermLIP) — while matching or beating it on label AUROC
(+0.004 R50, +0.006 DermLIP). The published architecture buys label performance with individually
worse concept distributions, which is the leakage mechanism of Havasi et al. (2022) observed in the
architecture that was designed to beat it, and a direct extension of §6.4.

## What this does not show

- Nothing here tests a *different feature space*. Every condition consumes the same frozen
  projection, so the §6.3 encoder conclusion is untouched.
- `CEM7` is an adaptation (3-level concepts, fixed features, no training-time interventions); it is
  not the authors' training recipe on raw images and must not be cited as a reproduction of their
  reported numbers.
- Accuracy against the Session-27 bound: the best concept-only condition reaches 0.8034 (R50), 0.170
  below the 0.97378 three-level ceiling; `OR7` remains 0.0655 below it. Architecture does not move
  that either.
