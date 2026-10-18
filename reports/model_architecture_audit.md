# Model Architecture Audit

**Scope.** The end-to-end modelling path — image encoder, feature extraction, preprocessing,
projection, target labels, concept predictors and task heads — checked against what the study
declares it uses (proposal §6.2–§6.3, §7; `configs/preregistration_v2.md` Part II).

**Case set.** Corrected for **PD-02** (official-split index convention) and **PD-06** (nine
clinical-image cases excluded). Train 374 · validation 80 · test 80 (melanoma 104 / 22 / 23).
The v1 artifacts were produced on a different case set and are superseded, not overwritten.

**Verdict: PASS.** The architecture matches the declared model. There is no image-feature bypass
into any concept bottleneck; the one condition with a feature path to the label is `C0`, which is
declared to be exactly that. Two defects found during the audit — a test-set read behind seed
nomination, and an empty-bank substitution that could silently reintroduce a seven-concept bank —
were fixed rather than documented, and both are now regression-tested.

---

## 1. The declared architecture, and what is actually built

Proposal §6.3 requires a **concept-only prediction pathway**: the task classifier receives the
concept vector and never a direct copy of the image embedding. Two head families implement it.

### 1.1 Linear bottleneck (conditions C1–C4, X1, X2)

```
image ──► frozen ResNet-50 ──► 2048-d ──► StandardScaler+PCA(128, fitted on TRAIN) ──► z
                                                                                        │
                                                    ┌───────────────────────────────────┤
                                                    ▼                                   ▼
                          one multinomial LR per concept                logistic LR label head
                          (fitted on z_train, C tuned on valid)          (fitted on the concept
                                                                            distributions)
```

`experiments.run_linear_cbm` fits one `LogisticRegression` per concept on `z`, predicts a
per-concept distribution, concatenates them into a `K × 3` vector, and fits the label head on **that
vector**. The label head's input dimension is `K × LEVELS`, never the feature width.

**Verified.** `tests/test_confirmatory_evaluation.py::TestConceptOnlyPathwayPersists::test_linear_label_head_input_dimension_is_concepts`
asserts `head.coef_.shape[1] == K*3` and `!= n_pca`.

### 1.2 Neural bottleneck (`*_nn` conditions)

`models.SoftmaxBottleneckModel` is `Linear(in_dim → K·3)`, a softmax over each concept's 3 levels,
flattened, then `Linear(K·3 → 2)`.

**Verified two ways.**

1. *Dimensionally*: `to_classes.in_features == K*3`, asserted by
   `test_neural_label_head_takes_only_concepts`.
2. *Behaviourally* — the stronger statement. `test_neural_logits_are_a_function_of_the_concept_distribution`
   shows the logits are exactly reproducible from the bottleneck distribution alone. If a feature
   path existed into the label head, the logits would depend on the image and this reconstruction
   would fail. It is the operational form of "no bypass": not "the layer dimensions look right" but
   "the label is a function of the concept vector, full stop".

### 1.3 The one legitimate feature path

| Condition | Path to the label | Declared? |
|---|---|---|
| `C0` | `z → logistic head` | **Yes** — the black-box probe, `is_concept_based=False` |
| `oracle` | true concept levels → logistic head | Ceiling, not a condition |
| `C-Rule` | `meta.csv:seven_point_score` | No learning; the dataset's own annotation (§6.5) |
| `C1`–`C4`, `X1`, `X2` | `z → concept heads → concept vector → label head` | Bottleneck |
| `*_nn` | `z → softmax bottleneck → label head` | Bottleneck |

`C0` is the only learned condition with a feature path to the label, and it is the condition whose
purpose is to be that path. Every other learned condition routes through a concept vector.

---

## 2. Encoder, features, preprocessing

| Component | Value | Where |
|---|---|---|
| Backbone | `resnet50`, `IMAGENET1K_V1`, `fc = Identity`, `.eval()` | `features.build_backbone` |
| Frozen | yes — no backbone parameter is ever optimised | extraction under `torch.no_grad` |
| Output width | 2048 | `config.FEAT_DIM` |
| Preprocessing | `Resize((224,224))`, `ToTensor`, `Normalize(ImageNet mean/std)` | `features.TRANSFORM` |
| Projection | `StandardScaler` + `PCA(n_components=128)`, **fitted on the train split only** | `models.fit_projection` |
| Cache key | split-membership digest + **encoding-table digest** + backbone + level count | `features.cache_path` |

Three properties worth stating because they were each a defect at some point:

- **The projection is fitted on train only.** `fit_projection` receives `stored["train"]["X"]` and
  returns a closure applied to all three splits. Validation and test enter the PCA as data to be
  transformed, never as data to fit it.
- **The feature cache invalidates on an encoding change.** The key includes a digest of
  `data.ENCODING_TABLE`, because `n_levels` alone cannot distinguish the shipped mapping from a
  corrected one — both declare three levels. Without it, fixing `encode_level` would silently
  re-run the whole study on stale concept labels while appearing to succeed. This actually happened;
  six orphaned pre-digest `.npz` files were found when it was fixed.
- **The transform is identical for every split and every condition.** There is one `TRANSFORM`,
  applied at extraction time, before any condition sees a pixel.

**Concept-to-image alignment** is verified for every split: the cached concept array and label
vector equal the manifest's encoded levels row for row.

```
train  (374): concept array matches manifest levels: True | y matches: True
valid  ( 80): concept array matches manifest levels: True | y matches: True
test   ( 80): concept array matches manifest levels: True | y matches: True
official_test (393): concept array matches manifest levels: True | y matches: True
```

---

## 3. Target labels

`y = diagnosis contains "melanoma"`, case-insensitive. Pinned by test
(`test_melanoma_label_rule_is_consistent_and_pinned`):

- `y` equals the contains-rule for **every** row — no disagreement.
- **252** melanoma cases, in **six** sub-types: `melanoma` (1), `melanoma (less than 0.76 mm)` (102),
  `melanoma (in situ)` (64), `melanoma (0.76 to 1.5 mm)` (53), `melanoma (more than 1.5 mm)` (28),
  `melanoma metastasis` (4).
- `melanoma metastasis` counts as melanoma. This is now pinned rather than incidental, and it is
  the rule that made the PD-06 disclosure discrepancy visible: `configs/preregistration_v2.md` §4.2
  said the nine excluded clinical-image cases contain **one** melanoma, but under this rule they
  contain **three** (case 800, and cases 824 and 827, both `melanoma metastasis`). The protocol
  figure counted only the primary spelling. Corrected to 3 in §4.2 and in PD-06.

**Decision surfaced, not resolved silently:** including metastasis in the positive class is a
defensible reading of "binary melanoma vs non-melanoma", and it is what the code has always done.
It is stated here because it is a definitional choice, not a measurement.

---

## 4. Concept predictors

One multinomial logistic regression per concept (linear) or a 3-way softmax per concept (neural),
fitted on `z_train` only, with `C` selected on the validation split from the fixed grid
`[0.01, 0.1, 1.0, 10.0]`.

**Missing concept annotations.** There are none: **0 missing cells** across 7 concepts × 1011
cases. The mechanism that keeps it that way is `data.assert_no_missing_concepts`, which **raises**
before encoding rather than defaulting a missing cell to level 0. `encode_level` *does* map a
missing token to 0, and that branch is safe only because the guard runs first and only because no
cell is ever missing. The guard is tested against `np.nan`, `None`, the string `"nan"`, `""`, and
pandas' `string` dtype (where `astype(str)` leaves `NaN` as `NaN` and a naive string comparison
would defeat the guard).

The concept loss consumes the encoded levels directly and applies **no mask**, because on this
dataset there is nothing to mask. That is the correct design here and is stated as such: a mask
would be dead code guarding a condition that cannot occur. What is *not* the case — and is
separately tested — is a missing label ever being encoded as a negative.

---

## 5. Defects found and fixed

### 5.1 Empty banks were substituted with all seven concepts

`pipeline.run_study` contained `banks = {name: (bank or concept_ids) for ...}`. A condition whose
agent produced nothing therefore became a full seven-concept bank and reported an AUROC normally.
Under the corrected case set the authoring arm `C2` prunes to **exactly that** — an empty bank — so
this fallback would have converted the study's most informative negative into a fabricated positive.

`experiments.run_linear_cbm` also simply crashed on an empty bank
(`ValueError: need at least one array to concatenate`).

**Fixed.** `confirmatory.Unevaluable` carries the condition with its reason; `paired_comparison`
returns an explicit *unavailable* marker rather than a difference of zero. `C2` is reported
`UNEVALUABLE`, and the RQ2′ authoring-arm contrast is reported **NOT AVAILABLE** with the reason,
not as `0.0000`.

### 5.2 The representative seed was nominated on the test split

`experiments.run_neural_cbm` chose which seed produced the reported concept metrics and
interventions by **median test AUROC**. It is not model selection — the choice affects only which
trained model's outputs are reported — but it is a test-derived quantity behind a reporting
decision, and §7.2 item 7 rules out "a test-set-derived quantity entering any selection decision".

**Fixed.** `confirmatory.run_neural_condition` ranks by **median validation AUROC**, ties to the
lowest seed index. Measured on the run: for `C1_nn` the two criteria nominate different seeds
(validation → 5, test → 6) and the validation one is used.

### 5.3 PD-02: the loader read row offsets as `case_num`

Not an architecture defect but a correctness one that moved every case between splits. See
`reports/protocol_deviation_register.md` PD-02. All manifests regenerated; superseded feature
caches preserved under `concepts/historical/features_v1/`.

---

## 6. What was verified, and what a reviewer can re-run

| Claim | Test |
|---|---|
| Neural label head consumes only concepts | `test_neural_label_head_takes_only_concepts` |
| Label logits are a function of the concept vector alone | `test_neural_logits_are_a_function_of_the_concept_distribution` |
| Linear label head input is `K×3`, not the feature width | `test_linear_label_head_input_dimension_is_concepts` |
| Empty bank is unevaluable, never substituted | `test_empty_bank_is_unevaluable_not_substituted`, `test_the_prospective_banks_leave_c2_empty` |
| An unevaluable arm yields *unavailable*, not zero | `test_paired_comparison_with_an_unevaluable_side_is_unavailable_not_zero` |
| Representative seed comes from validation | `test_neural_condition_ranks_seeds_by_validation_not_test` |
| Loader assigns every released case exactly once | `test_loader_assigns_every_case_exactly_once`, `test_loader_uses_row_offsets` |
| Label rule consistent and pinned | `test_melanoma_label_rule_is_consistent_and_pinned` |
| Missing concept labels never become negatives | `test_missing_labels_are_not_silently_negative` (and 3 siblings) |
| Every condition scored on the same test cases | `test_all_evaluable_conditions_score_the_same_n` |

```bash
.venv/bin/python -m pytest tests/test_confirmatory_evaluation.py tests/test_models_and_explanations.py -q
```

---

## 7. Scope limits

- **The encoder is a deviation, unchanged.** Sec. 6.3 asks for a vision-language encoder; frozen
  ImageNet ResNet-50 is used and the deviation is recorded. Not introduced here.
- **Preprocessing is `Resize((224,224))`, not resize-then-centre-crop.** A square resize distorts
  aspect ratio. It is applied identically to every condition, so it cannot bias a *contrast*, but
  it is a choice, not a standard recipe.
- **No augmentation, ever.** Feature extraction is deterministic, which is what makes the cache and
  the paired bootstrap meaningful. It also means the encoder sees one view per lesion.
- **Patient-level independence is unavailable.** One `case_num` is one lesion; Derm7pt carries no
  patient identifier. CIs are lesion-level and may understate uncertainty if lesions cluster within
  patients. Not resolved here; see `reports/comparability_audit.md` §6.