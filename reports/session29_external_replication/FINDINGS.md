# Session 29 — external cohort (PH²): what travels, what does not

**Protocol:** `research_audit/PROTOCOL_ADDENDUM_S29.md` (frozen before execution).
**Deviations:** `research_audit/PROTOCOL_DEVIATIONS_S29.md` (`S29-D1` mirror/JPEG, `S29-D2` the
rule/claim mismatch, `S29-D3` the sensitivity head).
**Script:** `scripts/session29_external_replication.py`. **Artifacts:**
`ph2_replication.json`, `oof_predictions_ph2.npz`, `concept_accuracy.json`.

## Why PH² and what it can support

PH² (Mendonça et al., EMBC 2013; 200 dermoscopic images from one Portuguese hospital) is the only
public dermoscopic cohort besides Derm7pt that carries clinician annotations for dermoscopic
criteria. It annotates **five of the seven** concepts used here (pigment network, dots/globules,
streaks, regression areas, blue-whitish veil) in the vocabulary A / T / AT / P.

**This cohort cannot test equivalence.** It has 40 melanomas; the measured 80%-power detection floor
for `C1L5 − BB` is 0.034 AUROC. The design is a *consistency check*, and the protocol says so before
execution. What it can do is detect a contradiction and — as it turned out — expose a scope condition.

**Provenance gate (S29-H1): PASS.** 200 metadata rows = 200 images, names match as sets, clinical
diagnosis reproduces the published 80/80/40 exactly, criteria codes ⊆ {A, T, AT, P}. The metadata
files' sha256 are in the artifact. Note `S29-D1`: the official distribution point is 404 and this is
a mirror of the release with JPEG re-encoded images.

## Conditions (repeat-averaged OOF, 10 × 5-fold, seed 20261205)

| Condition | AUROC [95% CI] | accuracy @0.5 |
|---|---|---|
| `BB` | **0.9631** [0.9292, 0.9870] | 0.920 |
| `C1S5` (soft, 5 concepts) | 0.9505 [0.9184, 0.9772] | 0.810 |
| `OR5` (true concepts, reference) | 0.9372 [0.8942, 0.9732] | 0.900 |
| `C1L5` (hard linear, 5 concepts) | 0.9367 [0.8970, 0.9700] | 0.905 |
| `R5` (2-parameter monotone rule head) | 0.9342 [0.8947, 0.9669] | 0.900 |
| `R5sens` (streaks threshold lowered) | 0.9297 [0.8885, 0.9651] | 0.895 |

The soft bottleneck's low threshold accuracy (0.810) against a high AUROC (0.951) is the
miscalibration already measured on Derm7pt (`C1S` calibration slope 1.68 against `BB`'s 0.69): it
ranks well and sits at the wrong operating point. No contrast here uses the 0.5 threshold.

Mean per-concept level accuracy of `C1L5`: **0.766** — comparable to the DermLIP arm on Derm7pt
(0.767), i.e. the concept layer is predicted about as well here as there.

## Declared contrasts

| Contrast | PH² | Derm7pt reference | Declared verdict |
|---|---|---|---|
| `C1L5 − BB` | **−0.0264** [−0.0524, −0.0052] | +0.0041 (R50) | consistent (inside ±0.05), interval excludes 0 |
| `C1S5 − BB` | −0.0127 [−0.0323, +0.0062] | +0.0094 (R50) | consistent |
| `R5 − C1L5` | −0.0025 [−0.0119, +0.0065] | −0.0046 (R50) | consistent |
| `R5sens − C1L5` | −0.0070 [−0.0204, +0.0048] | — | descriptive |
| `OR5 − C1L5` | **+0.0005** [−0.0478, +0.0522] | +0.150 (R50), +0.062 (DermLIP) | see `S29-D2` |

## Four findings

**1. The mediation cost is small but it is not zero out of cohort.** On Derm7pt the hard linear CBM
is +0.004 (indistinguishable at 0.05). On PH² it is **−0.026 with an interval excluding zero**: a
2.6-point AUROC deficit that the larger cohort was able to detect and this one was not. Inside the
0.05 margin, but no longer "no detected cost" — the honest statement is *no material cost on
Derm7pt; a small, detectable cost on PH²*. The soft bottleneck halves it (−0.013, interval spanning
zero), so the cost is a property of the head, as §6.4 already says.

**2. The rule head travels.** `R5 − C1L5 = −0.0025 [−0.0119, +0.0065]`: a 2-parameter published-rule
head again matches a 22-parameter free head, on a different cohort, a different annotation vocabulary
and a different prevalence (20% vs 28%). The sensitivity head, which is the only version that can
credit streaks here, is also equivalent (−0.007). This is the first out-of-cohort support for B4.

**3. The Derm7pt true-concept gap does not reproduce.** `OR5 − C1L5 = +0.0005`, against +0.062
(DermLIP arm) and +0.150 (R50 arm) on Derm7pt. On this cohort the true-concept reference buys
nothing. That is not a defect in the measurement — it is explained by finding 4.

**4. The encoding, again, sets the headroom.** The Session-27 census applied to PH²'s five-concept
3-level encoding: **21 profiles for 200 cases**, 9 inconsistent (42.9%), 82 images on them (41%),
hard accuracy ceiling **93.50%**, 13 forced misclassifications (the census function is validated on
the Derm7pt pool first: 0 inconsistent, ceiling 1.000 — the check is in the artifact).

That is a *much* coarser concept space than Derm7pt's (179 profiles for 534 cases, 97.38% ceiling).
A concept space that collapses 200 cases into 21 profiles has little label information left for a
better concept predictor to recover, and that is exactly what `OR5 − C1L5 ≈ 0` shows. The
out-of-cohort evidence therefore supports the Session-27 thesis (encoding granularity sets the
ceiling and the headroom) and simultaneously **narrows** the §6.3 attribution: *concept prediction is
the remaining constraint only when the encoding is fine enough to retain label information.*

## What this does not show

- It is not a replication test and must never be described as one: 40 positives, a 0.034 detection
  floor, one device, one hospital, five of seven concepts, JPEG re-encodes of unknown compression
  parameters, and an annotation vocabulary (A/T/AT/P) that is not Derm7pt's (absent/typical/
  atypical).
- It says nothing about Derm7pt's absolute numbers, which remain the paper's only powered estimates.
- It cannot separate "cohort" from "encoding" or from "concept set size": PH² differs on all three at
  once. The interpretation offered in finding 4 is the most parsimonious reading, not an identified
  effect.
