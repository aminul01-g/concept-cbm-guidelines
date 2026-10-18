# Session 16 — Concept Sufficiency, Error Attribution, and Next-Experiment Decision: Analysis

**Status: `PASS`** (all 86 verification anchors reproduced; all input-hash gates matched).

**Run:** `2026-10-17T19:09:14+06:00`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008`, dirty-tree baseline
preserved (Session 16 added new files only). Zero fitting: every reported quantity is a replay of a
stored checkpoint, a read of a frozen artifact, a deterministic reconstruction, or a bootstrap
(verified by `tests/test_session16_concept_sufficiency.py`, including a source scan for `.fit(`).

Full machine-readable output: `reports/session16_concept_sufficiency_results.json`
(schema `session16_concept_sufficiency/v1`). Per-case table:
`experiments/session16_concept_sufficiency/per_case_concept_errors.csv`. Association table:
`experiments/session16_concept_sufficiency/concept_label_association.csv`. Hash ledger:
`experiments/session16_concept_sufficiency/hash_ledger.json`.

---

## 1. Phase A — provenance and research-question audit (verified)

**A1. Every analytic input is pinned and matched.** The run re-hashed 20 inputs against their recorded
sources (`hash_ledger.json`): feature caches, splits manifest, `meta.csv`, the seven real checkpoints
(`C0, C1, C3, C4, X1, X2, oracle.npz`), the two repaired checkpoints, both checkpoint indexes, the S14
results JSON, the S15 CSV/JSON, and `encoder_diagnostic.json`. Every recorded digest matched; the
first-record inputs (schema, diagnostic, etc.) were hashed and pinned in the same ledger.
`checks.input_hashes_all_match = True`.

**A2. The replay chain is closed.** All four primary arms replay exactly (`max_abs_diff = 0.0` for
`shipped_C3`, `repaired_C3`, `shipped_C1`, `repaired_C1`) against the S15 per-case probabilities;
the S14 `per_case_proba` arrays reproduce at `0.0` (shipped arms) and `1.56e-7 <= 5e-7` (repaired
arms). The per-case log-loss helper equals `sklearn.metrics.log_loss` for every arm and concept
(`max_abs_diff = 0.0`). `checks.replay_matrix_consistency`, `checks.s15_csv_reproduction`,
`checks.s14_proba_reproduction`, `checks.logloss_sklearn_consistency` are all fully green.

**A3. Banks, splits, and schema agree.** `C3_BANK` in both checkpoint indexes equals the expected
`pigment_network, dots_and_globules, blue_whitish_veil`; test `y` agrees across the manifest and all
three caches; the corrected split is 80 cases / 23 positives; the concept schema
`concepts/schema/concept_schema_v1.0.0.json` (sha `e4d3075f…`) covers every observed level token
(no unmapped tokens). `concepts/schema` carries no `schema_id` string — the in-file version does;
recorded as `schema_id: null`.

**A4. The seven-point reconstruction formula reproduces the published score**
(`tests/test_splits_and_encoding.py:80-106`): `2*(PN==2) + 2*(BWV==1) + 2*(vascular==2) +
(streaks==2) + (pigmentation==2) + (dots==2) + (regression>0)` agrees with `seven_point_score` for
**1011 / 1011 rows (1.0000)**, far above the 0.99 gate. This certifies the local concept encoding
against the released annotations.

**A5. Headline AUROCs are re-derived, not copied.** The eight anchors in the protocol §7 all reproduce
from checkpoints and stored columns within `5e-7`, including the S14-recorded C1 pair
(0.700229 / 0.699466).

## 2. Phase B — concept sufficiency (exploratory/descriptive)

### B1. The ceiling comparison (corrected pipeline, n=80)

| Quantity | Value | Source |
|---|---|---|
| Shipped C3 test AUROC | 0.697178 | replay + anchor |
| Repaired C3 test AUROC | 0.703280 | replay + anchor |
| Predicted-C1 (all seven predicted concepts) | 0.700229 | replay + anchor |
| Oracle C3 refit head (`oracle_C3_refit`) | 0.913806 | S15 stored columns |
| Oracle C3 frozen head (`oracle_C3_frozen`) | 0.929825 | fresh forward pass + anchor |
| Oracle C1 frozen (all-seven true levels) | 0.943173 | fresh forward pass |
| Oracle all-seven refit (`oracle_all7`) | 0.941648 | S15 stored columns |

The predicted-to-oracle gap on the C3 bank is **0.241419 AUROC** against a recorded prediction
share of the ceiling-to-bottleneck gap of **0.888879** (composition cost `-0.027079`, prediction
cost `-0.216606`). The binding constraint is the image-to-concept prediction, not the bank.

**B2. Bank composition cannot explain the shortfall at this test size.** The recorded best-subset
ceiling (**0.033562**) is below the recorded resolvable margin for an 80-case test
(**0.079845**) — an exhaustive re-enumeration would require 127 fits and was excluded by design.
Directly: all-seven true levels under a frozen head beat the C3 refit oracle by
**+0.027841** with a 95% interval **[-0.005864, +0.063337]** that includes zero (p = 0.099). The
non-C3 concepts carry no resolvable downstream value here.

**B3. Why non-C3 concepts add nothing downstream.** `C1_frozen - C3_frozen` = **+0.013349**
`[-0.0172, +0.0468]`; `C1_frozen - all7_replay` = **+0.001526** `[-0.0153, +0.0180]`. Passing true
non-C3 annotations into the frozen C3 head does not reliably beat the all-seven oracle replay —
consistent with D_recoverability (no family improves the mean materially; two concepts tie their
majority baseline) and with the redundancy table below.

## 3. Phase C — error attribution (exploratory/descriptive)

### C1. Per-concept probability quality (test, C3 bank)

| Arm | Concept | Log-loss | Accuracy | Macro-OVR AUROC |
|---|---|---|---|---|
| shipped | pigment_network | 1.128906 | 0.6250 | 0.732426 |
| shipped | dots_and_globules | 1.186475 | 0.5500 | 0.680360 |
| shipped | blue_whitish_veil | 0.394071 | 0.8500 | 0.770833 |
| repaired | pigment_network | 0.896745 | 0.6250 | 0.754618 |
| repaired | dots_and_globules | 0.945773 | 0.5500 | 0.699968 |
| repaired | blue_whitish_veil | 0.370608 | 0.8750 | 0.752451 |

Paired repaired-minus-shipped differences (case-level bootstrap, B=2000, seed 0):

- `pigment_network`: log-loss **-0.2322** `[-0.4567, -0.0439]`, accuracy +0.0000
  `[-0.0750, +0.0750]`, AUROC +0.0222 `[-0.0149, +0.0620]`.
- `dots_and_globules`: log-loss **-0.2407** `[-0.4199, -0.0839]`, accuracy +0.0000
  `[-0.0875, +0.0875]`, AUROC +0.0196 `[-0.0198, +0.0601]`.
- `blue_whitish_veil`: log-loss -0.0235 `[-0.1157, +0.0546]`, accuracy +0.0250
  `[-0.0250, +0.0750]`, AUROC **-0.0184** `[-0.0646, +0.0243]`.

The repaired intervention sharpens probability quality on the two weak concepts (log-loss
intervals exclude zero) without moving hard-label accuracy on 80 cases; BWV shows no reliable
change in either direction. The C1-bank paired table (`paired_per_concept_repaired_minus_shipped.C1`
in the results JSON) is the same story across seven concepts — only `pigment_network` and
`dots_and_globules` exclude zero, and `vascular_structures` is borderline (`-0.1574
[-0.3536, +0.0064]`).

### C2. Concept error versus label error (association only)

Spearman between per-case concept mean log-loss and label log-loss: shipped **0.4391**
`[0.2228, 0.6314]`; repaired **0.5505** `[0.3626, 0.7091]`. The top-20 overlap between
worst-concept-error and worst-label-error rankings is **7/20** (shipped) and **9/20** (repaired).
Concept errors and label errors are correlated but far from identical — label mistakes with
adequate concepts exist, and vice versa. Per-concept Spearman (shipped): PN 0.332, DG 0.297,
BWV 0.518.

### C3. Concentration

Top shares of total shipped-C3 concept log-loss: top decile (8 cases) **28.97%**, top quartile
(20 cases) **54.73%**, top half **80.05%**; **19/80** cases have >= 2 of 3 concepts wrong.
Per-concept share of the total: PN **41.67%**, DG **43.79%**, BWV **14.54%**. Errors are diffuse,
not driven by a handful of cases. The five worst cases: 690 (`Ael`, y=1, all three wrong),
616 (`Gal`, y=1, PN+DG), 949 (`NFL`, y=0, PN+DG), 845 (`FBL`, y=0, PN), 344 (`FBL`, y=0, PN+BWV).

### C4. Prefix-clustered sensitivity (exploratory)

Resampling the 28 test prefixes instead of cases widens the intervals but keeps the conclusions:
C3 concept log-loss difference **-0.1654** `[-0.2622, -0.0806]`; C1 **-0.1093**
`[-0.1649, -0.0541]` (p floor recorded, `1e-12`). The prefix-only majority classifier — trained on
train prefixes, evaluated out-of-sample — reaches **0.7625** on the test split; the docs'
in-sample full-dataset convention reproduces **0.8210** exactly (`dataset_audit.md`,
`annotation_eligibility.md`). The prefix confound is a real precision caveat in either convention.

## 4. Phase D — annotation-quality evidence (descriptive)

- **Row counts.** `meta.csv` carries **1011** rows and the loader
  (`concept_cbm.data.load_metadata`) yields **1011** rows; official splits 413/203/395; y-positive
  252. Pre-Session-16 documents that stated a "1010-row loader view"
  (`reports/annotation_eligibility.md`) are **stale**: raw dropna and the loader agree at 1011, and
  no row is dropped. The protocol's §7 meta anchors (1011 raw, 0 concept nulls, 27 `case_id`, 9
  `notes`, difficulty 385/372/254) all reproduce.
- **Missingness.** Zero missing concept cells across all seven concepts; all observed level tokens
  map into the schema.
- **Replication of the published score.** Reconstruction agreement 1011/1011.
- **What is absent.** Single annotation pass per case; no annotator identifiers, no repeated
  annotations, no disagreement records, no patient identifier. Annotation noise is therefore
  **unmeasurable** from this repository, and every oracle-adjacent quantity consumes the same
  single pass it would need to adjudicate (H2).

### D2. Concept-label association (descriptive, corrected test split)

| Concept | Cramer's V [95%] | Ordinal AUROC | Presence AUROC | Atypical AUROC |
|---|---|---|---|---|
| pigment_network | 0.516 [0.314, 0.713] | 0.697 | 0.563 | 0.726 |
| streaks | 0.620 [0.422, 0.800] | 0.784 | 0.734 | 0.791 |
| pigmentation | 0.340 [0.138, 0.560] | 0.646 | 0.621 | 0.660 |
| regression_structures | 0.055 [0.003, 0.291] | 0.525 | 0.525 | n/a (level 2 absent) |
| dots_and_globules | 0.600 [0.466, 0.746] | 0.773 | 0.514 | 0.812 |
| blue_whitish_veil | 0.507 [0.276, 0.705] | 0.700 | 0.700 | n/a (level 2 absent) |
| vascular_structures | 0.216 [0.100, 0.409] | 0.503 | 0.500 | 0.535 |

The association is strongest where a guideline concept is a melanoma criterion (streaks,
dots/globules, BWV, pigment network) and weakest for `regression_structures` and
`vascular_structures`; the atypical-architecture directions trump presence directions for
pigmentation and dots/globules (consistent with their guideline roles). Train-time redundancy:
top pairwise phi = streaks–BWV 0.278, regression–DG 0.217, BWV–vascular 0.202, DG–BWV 0.196 —
the bank concepts are not near-duplicates of each other or of the non-C3 seven.

## 5. Hypothesis table (preregistered rules)

| ID | Statement | Status | Decisive evidence |
|---|---|---|---|
| H1 | The binding limit is image-to-concept representation | **supported** | gap 0.241419 >= 0.15; prediction share 0.888879 >= 0.5; concept heads add +0.000763 over features |
| H2 | The ceiling is an annotation-noise artifact | **unresolved** | no repeats/annotator IDs/disagreements exist to test it |
| H3 | Bank composition explains the shortfall | **unsupported** | ceiling 0.033562 < margin 0.079845; all7-minus-refit interval includes zero |
| H4 | 374 train images + annotation granularity bound the study | **unresolved** | requires a new run (E3); no external encoder evaluated here |
| H5 | Evaluation noise limits precision only | **unresolved** | preregistered train-derived prefix majority 0.7625 < 0.8 (docs' in-sample convention 0.8210 also recorded); clustered intervals widen as C4 shows |
| H6 | The pipeline extracts most signal available from these features | **partially_supported** | incremental value of predicted concepts +0.000763 <= 0.01; not proven beyond these features |

## 6. Evidence table (12 rows, from the results JSON)

Verified: shipped/repaired C3 AUROCs; predicted-C1 and oracle-C3-refit AUROCs; frozen-head oracle
0.929825 and all-seven oracle 0.941648; the S14 per-case log-loss difference
-0.165442 `[-0.265622, -0.077780]`; bank ceiling below margin; single-pass annotations; absent
patient identifier and prefix proxy; 80-case/23-positive test split. Partially verified (trusted
after hash gate, recomputation would require fitting): prediction share 0.888879; no concept family
improves recoverability materially. Not available: external-validity evidence.

## 7. What could not be established

1. **Annotation noise magnitude** — no repeats, annotator IDs, or disagreement records; H2 stays
   unresolved and the ceiling is an upper bound under one annotation pass.
2. **Patient-level independence** — no identifier exists; the prefix proxy reaches 0.7625
   out-of-sample (0.8210 in-sample), and C5 is exploratory only.
3. **Data-scale vs feature-scale limits** — indistinguishable without the E3 encoder run (H4).
4. **Live re-fitting of the S13/S14 diagnostics** — the A/B/C/D recoverability and information
   diagnostics are trusted after hash gating because re-executing them means fitting; that is
   outside the zero-fitting stance (recorded limitation).
5. **External validity** — Derm7pt-only evidence; no clinical-validity or deployment claim.

## 8. Deviations and corrections during execution

1. **Loader row count.** An initial anchor expected `loaded_rows = 1010`, inherited from stale
   documentation. The live loader yields **1011**; the anchor was corrected against the loader
   itself before the reported run, with loader counts (1011 / 252 / 413-203-395) added as anchors.
   No preregistered protocol anchor changed.
2. **Concentration share denominator.** The first execution exposed a per-concept share that summed
   to 3.0 (per-case-mean denominator instead of the total concept log-loss). Fixed; shares now sum
   to 1.0 and the fix is pinned by a test.
3. **H5 evidence extended.** The docs' in-sample convention (0.8210) was added to the record; the
   preregistered rule (train-derived, >= 0.8) was applied unchanged and yields `unresolved`.
4. **No analyses dropped, promoted, or added** beyond the above; all 86 anchors passed on the
   reported run.

## 9. Artifacts and reproduction

| Artifact | SHA-256 (full) |
|---|---|
| `reports/session16_concept_sufficiency_results.json` | `09a89e982d34c4ab35367e30f3d2a469893ab62c77606e7efee31213c54358da` |
| `experiments/session16_concept_sufficiency/per_case_concept_errors.csv` | `76ef034f4cc4b32d53c118216cd3a01700c871c9dc5f3996bc7bd159dadae72c` |
| `experiments/session16_concept_sufficiency/concept_label_association.csv` | `37f7776f94d084ca7490de18a1ef63b8c88a53f1b52e71e7d3be51658566fb81` |
| `experiments/session16_concept_sufficiency/hash_ledger.json` | `60135b44c006a546f8fb303630141df6dfd4c83e93280a2af145e37e20db9e10` |
| `scripts/session16_concept_sufficiency.py` | `989680a6a4f64cc5247e7bfe92dd4390921f1f44a8c6a445ea715cbab49a4b54` |
| `reports/session16_concept_sufficiency_protocol.md` | `cf10ad6c82d48fe54c31e4e6fc8b400c3830fb76fa64d3c436d82fb7d1377701` |

Reproduce: `.venv/bin/python scripts/session16_concept_sufficiency.py` (refuses to overwrite; rerun
into a fresh namespace or remove the four Session 16 outputs first). Validate:
`.venv/bin/python -m pytest tests/test_session16_concept_sufficiency.py -q` (47 tests; see
`reports/session16_test_results.md`).

## 10. Limitations carried into every downstream claim

- Single, unadjudicated annotations per case; annotation noise unquantified; oracles consume the
  same pass they measure.
- 80-case / 23-positive test split; case-level intervals; prefix-clustered sensitivity is
  exploratory; a null result is not equivalence.
- Frozen-head oracle is an out-of-distribution forward pass of heads fitted on soft inputs — a
  diagnostic ceiling, not a deployable model.
- Derm7pt-only; no patient identifier; no clinical-validity claim.

**Conclusion.** Under the frozen artifacts and the corrected pipeline, the binding constraint is the
image-to-concept representation (H1 supported), bank composition is ruled out as the explanation at
this test size (H3 unsupported), annotation noise and data scale remain unresolved (H2/H4), and the
pipeline appears to have extracted most of the signal available from the current features (H6
partially supported). The decisive next step is the preregistered E3 domain-encoder experiment in
`reports/session16_next_experiment_protocol.md`.
