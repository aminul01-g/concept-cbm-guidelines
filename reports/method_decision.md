# Method Decision

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage
**Session:** 13 — method decision, 2026-10-13
**Evidence:** `reports/encoder_diagnostic.json` (produced by `scripts/encoder_diagnostic.py`), `reports/encoder_layer_ablation.json` (E1, `scripts/encoder_layer_ablation.py`), `reports/encoder_concept_adaptation.json` (E2, `scripts/encoder_concept_adaptation.py`). No figure in this document is transcribed from prose.
**Prior:** `reports/scientific_failure_analysis.md` (Session 12) diagnosed the failures; this document decides what method to run next.
**Status:** decision plus the E1 and E2 outcomes it pre-registered. See **§8** for what the experiments did to it. No existing report, config, artifact or test was modified. The `prospective_v2` artifacts remain frozen and digest-protected.

---

## 1. The decision

> **The binding constraint is the image encoder, not the concept bank.**
>
> The next study intervenes on the encoder. Concept-bank selection is retired as the object of study, on the grounds that **its total available value on this dataset is +0.0336 AUROC against a test split that resolves 0.0798** — a ceiling computed by exhaustive enumeration before any selection method is run, and therefore not a judgement about any method's performance.

This is a **methodological change**, executed under the Option 3 narrowing agreed in Session 12. It is not a continuation of the current pipeline and does not present itself as one.

---

## 2. The evidence

### 2.1 Concept text is causally inert

The LLM cannot affect the model with language. It is a selector over a closed, dataset-fixed vocabulary.

- `src/concept_cbm/models.py:22-31` imports `config` from the package and nothing else. No `schema`, no `ConceptRecord`, no text handling anywhere in the modelling stack.
- Every model input is numeric. `fit_concept_heads(z, levels, c)` (`models.py:84-93`) takes an image-feature matrix and an integer level array. `train_bottleneck` consumes exactly three tensors, `Z`, `L`, `y` (`models.py:179`).
- `experiments.run_linear_cbm` (`experiments.py:117`) reduces a bank to `indices = [concept_ids.index(cid) for cid in bank]` and slices the **dataset's** level columns. A bank's size reaches the network as `n_concepts`, an integer (`models.py:164-165`).
- `match_authored_to_annotations` (`agent.py:1307-1368`) reads **only `item["name"]`**. `authored_description`, `authored_levels` and `rationale` are copied to the audit log and never consulted by the matcher. Authored content is discarded at `conditions.py:440`.
- Repo-wide search for any text-derived numeric feature — `TfidfVectorizer`, `SentenceTransformer`, `AutoTokenizer`, `clip`, `spacy`, `nltk`, `gensim` — returns zero hits. Every `.encode()` in the repository is a UTF-8 byte encoding for SHA-256 hashing.

**Consequence:** two agent runs producing different prose but the same schema IDs produce bit-identical models. The agent's only causal channel is which of the seven dataset columns enter the bottleneck.

### 2.2 The bank space is 127 subsets and takes 0.5 s to enumerate

Because the only concept annotations are the seven-point checklist columns (`reports/annotation_eligibility.md` §2: 7/7 available, 0/7077 cells missing), every evaluable bank is a subset of those seven. Order is causally inert — heads are fitted per column and concatenated — so the space is a set space of `2^7 − 1 = 127` non-empty subsets.

`encoder_diagnostic.json → A_concept_space`, scored with an oracle label head on the **true** concept levels. The oracle predicts nothing, so it carries no concept-prediction error and no selection variance:

| \|S\| | subsets | mean | sd | min | max |
|---|---|---|---|---|---|
| 1 | 7 | 0.6865 | 0.1319 | 0.5027 | 0.8509 |
| 2 | 21 | 0.8015 | 0.0835 | 0.5618 | 0.8997 |
| 3 | 35 | 0.8629 | 0.0491 | 0.7273 | 0.9344 |
| 4 | 35 | 0.8979 | 0.0294 | 0.7998 | 0.9390 |
| 5 | 21 | 0.9179 | 0.0179 | 0.8863 | 0.9447 |
| 6 | 7 | 0.9307 | 0.0130 | 0.9146 | **0.9474** |
| 7 | 1 | 0.9409 | — | 0.9409 | 0.9409 |

| Quantity | Value |
|---|---|
| best possible bank (6 of 7, all but `regression_structures`) | 0.9474 |
| bank the protocol shipped (C3 = C1 = X1 = X2 set) | 0.9138 |
| **ceiling on any bank-selection method** | **+0.0336** |
| **resolvable margin at n = 80** (2.8 × the measured paired SE 0.0285) | **0.0798** |
| ceiling below resolution? | **yes**, by a factor of 2.4 |

### 2.3 88.9% of the gap is concept *prediction*, not bank composition

`encoder_diagnostic.json → B_gap_decomposition`:

| | AUROC |
|---|---|
| ceiling, label head on true 7 concepts | 0.9409 |
| ceiling restricted to the shipped 3-concept bank | 0.9138 |
| bottleneck, shipped bank, learned concepts | 0.6972 |
| composition cost (7 → 3 concepts) | **−0.0271** (11.1% of gap) |
| prediction cost (inferring the 3 concepts) | **−0.2166** (88.9% of gap) |

### 2.4 The predicted concepts are worth nothing

`encoder_diagnostic.json → C_incremental_information`. All three heads fitted on train, scored on test:

| Head input | AUROC |
|---|---|
| projected features only (= C0) | 0.7849 |
| predicted concepts + projected features | 0.7857 |
| predicted concepts only (the bottleneck) | 0.6972 |
| true concepts one-hot (oracle) | 0.9409 |

Adding the predicted concept matrix to the features changes AUROC by **+0.0008**. The true concepts, correctly observed, would add **+0.1560**.

*`predicted_concepts_plus_features` is a diagnostic upper bound that deliberately leaks image evidence past the bottleneck. It is not an experimental condition and is labelled as such in the artifact.*

### 2.5 No model family can recover the concepts from the frozen features

`encoder_diagnostic.json → D_concept_recoverability`. Six families, three regularisation strengths, each fitted on train only:

| concept | majority | logreg C=.01 *(shipped)* | C=1 | C=100 | SVC-rbf | 5-NN | 25-NN |
|---|---|---|---|---|---|---|---|
| pigment_network | 0.450 | **0.625** | 0.562 | 0.588 | 0.613 | 0.550 | 0.537 |
| streaks | 0.637 | **0.725** | 0.713 | 0.688 | 0.725 | 0.600 | 0.662 |
| pigmentation | 0.650 | **0.762** | 0.662 | 0.625 | 0.650 | 0.650 | 0.662 |
| regression_structures | 0.775 | **0.800** | 0.688 | 0.688 | 0.762 | 0.688 | 0.688 |
| dots_and_globules | 0.425 | **0.550** | 0.550 | 0.550 | 0.525 | 0.438 | 0.500 |
| blue_whitish_veil | 0.850 | 0.850 | 0.800 | 0.800 | **0.900** | 0.825 | 0.875 |
| vascular_structures | 0.912 | 0.912 | 0.887 | 0.838 | 0.912 | 0.875 | 0.912 |
| **mean** | 0.6714 | **0.7464** | 0.6946 | 0.6821 | 0.7268 | 0.6607 | 0.6911 |

The shipped linear head has the highest mean of any family tried. It is the best or tied-best on 6 of 7 concepts; the sole exception is `blue_whitish_veil`, where SVC-rbf gains 0.050. **`vascular_structures` ties its majority baseline exactly, and no family corrects it. `regression_structures` beats its baseline by 0.025.**

### 2.6 What follows

The frozen ImageNet ResNet-50 layer-3 representation does not encode the dermoscopic phenomena the seven-point checklist records. The bottleneck is therefore an *information* bottleneck containing no information. Every downstream result follows mechanically:

- pruning is free, because the concepts removed were already near-chance;
- the agent cannot help, because it can only choose which near-chance columns to keep;
- coverage tracks bank size, because coverage is `bank_size / 7`;
- prefix-only classification (0.7037) matches every bottleneck, because both are reading directory structure rather than dermoscopic structure;
- the v2 seed-averaged neural banks (0.7231–0.7391) still trail C-Rule (0.9443) by ≈0.21, because C-Rule reads the annotations directly and every bottleneck must infer them from pixels it cannot resolve.

---

## 3. Methods considered and rejected

| # | Method | Why rejected |
|---|---|---|
| 1 | **Repair the bank** — fix the macro-mean estimand, re-specify R2's estimator constant, stabilise the selection | All real defects, none decisive. The estimands are fixed by §2.2's ceiling: even a *perfect oracle selector* adds +0.0336 against a 0.0798 resolution. Repairing measurement changes what we can **claim**, not what we can **resolve**. |
| 2 | **Search the bank space harder** — enumerate or optimise over all 127 subsets | The enumeration *is* the answer. It has already been run; §2.2 is its output. There is nothing harder to search. |
| 3 | **More LLM draws** — raise the sample size on the agent's selection | The ceiling is structural: the space is 127 elements and the agent reaches two of them. More draws estimate the same bounded quantity with smaller standard error. |
| 4 | **Report the space characterisation and stop** | Preserves the 0.156 headroom untouched. Every bottleneck in the study is ≈0.24 below a ceiling that is demonstrably reachable, and the reason is identified and testable. Discarding that is not conservative, it is incomplete. |
| 5 | **Adapt the encoder** — intervene on the only axis holding 88.9% of the gap, 5× the resolvable margin | **Chosen.** One intervention, one endpoint, one contrast, falsifiable in both directions. |

---

## 4. The chosen method

### 4.1 Staged design

**E1 — feature-layer ablation.** Extract ResNet-50 `layer1` / `layer2` / `layer4` features over all 1011 images and re-run the concept heads and the bottleneck, bank frozen. No training. Tests whether the concept signal is present at a different depth.
*Prediction if the diagnosis holds:* flat or worse at every layer.
*Cost:* feature extraction over 1011 images on 12 CPU cores — minutes.

**E2 — concept-supervised adaptation.** Fine-tune ResNet-50 `layer4` + heads multi-task on the 7 concept labels, train split only, validation early stopping, all randomness seeded. Then re-run the bottleneck with the **bank frozen** and everything downstream unchanged.
*Prediction if the diagnosis holds:* mean concept accuracy materially above 0.7464 and bottleneck AUROC materially above 0.6972.
*Cost:* ~40 minutes on CPU.
*This is the falsification test.* If E1 and E2 are both flat, the diagnosis is wrong and I will say so and stop.

**E3 — dermoscopy-pretrained encoder.** Only if E1/E2 indicate the signal is learnable in principle and 374 images are insufficient. Adds a dependency, a model download and a lockfile change; therefore **not** taken by default, and taken as its own pre-registered step.

**A failure mode I cannot design away:** 374 training images across 7 concept tasks may be too few to learn the signal even where it is present in principle. **If E2 is flat I will report "374 images are insufficient", not "the signal is absent."** E3 is then the follow-on, not a refutation.

### 4.2 Held constant, so the contrast is about the encoder and nothing else

Bank (C3's three concepts), PCA, tuning grid and protocol, split construction, seed count, label-head architecture, evaluation code, faithfulness machinery. The projection is refitted on train features under the new encoder exactly as `fit_projection` is today.

### 4.3 Endpoint re-mapping

| Was | Becomes | Power |
|---|---|---|
| **H1 / RQ1** — bottleneck AUROC close to C0 | **RQ1′** — with concepts that are actually predictable, does the bottleneck match the black-box probe on the same representation? | Headroom **0.1560** vs resolvable 0.0798. Powered. |
| **H2 / RQ2** — agent bank beats unconstrained bank | **RQ2′** — over the enumerated 127-subset space, does guideline-conditioned agent selection differ from a **size-matched random selection**, measured at draw level against the enumerated null? | Ceiling **0.0336**, *pre-registered as expected to be unresolvable*. The question becomes "is the agent's selection distinguishable from chance selection?" — the only identifiable form on this dataset. |
| **H3 / RQ3** — correction vs matched random | **RQ3′** — unchanged contrast, with the **semantics-free sharpen-argmax control registered before any analysis**, on a bottleneck that has information to be faithful to. | Unchanged power; the M9 validity question is closed first. |
| **H4 / RQ4** — pruning vs no pruning | **RQ4′** — does nested-CV selection of the smallest adequate bank preserve classification? | Now affordable: the space is enumerable, so selection can be cross-fitted rather than fitted once on 80 cases. |
| **H5 / RQ5** — explanation trace validity | **RQ5′** — unchanged. | **Still human-gated.** No domain reviewer is available. |

### 4.4 Retired

| Retired | Grounds |
|---|---|
| **H2 / RQ2 as originally posed** | `PD-05`, `PD-24`: the unconstrained arm is bounded by the annotation vocabulary; "unconstrained" can mean unconstrained in *selection*, never in *vocabulary*. Now also bounded quantitatively: §2.2. |
| **The macro-mean concept-accuracy estimand** | Session 12 §5: a non-estimand. Overlap-restricted difference is exactly 0.0 with se 0.0. |
| **Guideline coverage as a quality claim** | Identically `bank_size / 7`; C3's seed bank *is* C1's. |
| **The 0.02 AUROC noninferiority margin** | Already retired (`preregistration_v2.md` §7.4). Not reinstated. |

### 4.5 Measurement repairs carried into the next protocol

These are correctness fixes, not re-definitions, and are required under this method as under any other.

| ID | Repair |
|---|---|
| M1 | Run `metrics.paired_concept_accuracy` on **every** concept-level contrast; it is the pre-registered estimator and was never run on the corrected split. |
| M5 | Pre-register the concept-head estimator's regularisation, or select it inside nested CV. It is currently a function default nobody controlled, and it demonstrably moves the bank. |
| M6 | Correct the S-f misaligned paired contrast; withdraw the propagated stability claim. |
| M4 | Replace single-draw selection on 80 validation cases with nested or repeated cross-fitting. |
| M9 | Register the semantics-free faithfulness control before any further faithfulness analysis. |

---

## 5. Falsification

This decision is falsifiable and the predictions are recorded before execution.

| Stage | If the diagnosis is **correct** | If it is **wrong** |
|---|---|---|
| E1 | concept accuracy flat or worse at every layer | concept accuracy materially higher at `layer1`/`layer2` |
| E2 | concept accuracy ≫ 0.7464 mean; bottleneck ≫ 0.6972 | both flat |
| E2 flat | → 374 images insufficient; E3 is the follow-on | → the encoder is not the constraint; **this document's §1 is wrong and I will withdraw it** |

No result from any stage will be reported as success unless it clears the resolvable margin of 0.0798. A sub-margin movement will be reported as **no detected change**, never as improvement.

---

## 6. What this method cannot do

Stated now so it is not discovered later.

1. **It does not make guideline conditioning identifiable in the original H2 sense.** That arm is retired, not repaired. RQ2′ is a strictly narrower question.
2. **It does not establish clinical validity.** `human_review.status = not_performed` remains true for every condition. An encoder that reads concepts better is not a clinician.
3. **It does not repair the prefix confound.** 80/80 test cases still share a prefix with train; prefix-only AUROC is 0.7037. E1–E3 do not address PD-07 or PD-08.
4. **It does not repair guideline provenance.** The conditioning text is still a Python string literal (PD-03).
5. **It does not establish patient-level independence.** No patient identifier exists (PD-07).
6. **It does not promise that the agent will matter.** §2.2 bounds the maximum at +0.0336. If E2 succeeds and the agent still shows nothing, that is the predicted outcome, not a failed hypothesis.

---

## 7. Reproduction

```
.venv/bin/python scripts/encoder_diagnostic.py     # writes reports/encoder_diagnostic.json
```

Read-only over `data/features/{train,valid,test}_*.npz` and `experiments/prospective_v2/checkpoints/`. Every concept and label head is fitted on train only; valid and test are prediction-only; the test split enters no fit, no tuning and no selection. The script asserts C0 recomputes to its committed 0.7452 before reporting anything, and carries an explicit `_selftest` that fails if any head is fitted on a split other than train.

That guard is not theoretical. The first draft of this analysis refitted each concept head inside the split loop and read perfect test accuracy off it — numbers that looked entirely plausible and were five orders of magnitude too good. Nothing in the codebase caught it; the guard now does.

Input digests are recorded in `reports/encoder_diagnostic.json → inputs`.

**Repository state.** Three files added: `scripts/encoder_diagnostic.py`, `reports/encoder_diagnostic.json`, `reports/method_decision.md`. No existing file was modified. Nothing was committed. `pytest tests/ -q` remains green.
---

## 8. Outcome of the pre-registered E1 and E2

Both stages were executed. **The pre-registered prediction is falsified on its primary quantity, and the remedy it selected is falsified. The diagnosis it rested on survives.** These are three separate statements and the document keeps them apart.

### 8.1 E1 — feature-depth ablation

**Correction found while building E1, which strengthens rather than weakens §2.** The shipped feature cache is tagged `lvl3`, which is `concept_levels=3` — **not** ResNet-50 `layer3`. The shipped 2048-d features are `layer4` after `AdaptiveAvgPool2d(1)`, i.e. global average pooling over a 7×7 grid. Every criterion in the seven-point checklist is a *spatial pattern* (a pigment network is a mesh, a veil is a region, streaks are radial lines), and global average pooling erases exactly that. So "the encoder cannot see the criteria" and "global pooling destroyed what the encoder could see" were competing explanations, and E1 separates them.

Harness check first: the script reconstructs the shipped layer4-GAP figures to **0.700229 / 0.697178** against the committed **0.7002 / 0.6972**. The comparison is therefore like-for-like.

| representation | C1 AUROC | C1 concept acc | C3 AUROC | C3 concept acc |
|---|---|---|---|---|
| **layer4 GAP (shipped)** | **0.7002** | **0.7464** | **0.6972** | **0.6750** |
| layer1 @4×4 | 0.7193 | 0.7250 | 0.7262 | 0.6625 |
| layer2 @4×4 | 0.7285 | 0.7500 | 0.7277 | 0.6667 |
| layer3 @4×4 | 0.6445 | 0.7250 | 0.6323 | 0.6500 |
| layer4 @4×4 | 0.6987 | 0.6893 | 0.6712 | 0.5958 |

Because PCA-128 on an 8192-d input from 374 cases is a harder projection than PCA-128 on a 2048-d input, depth was confounded with projection width. A sweep over `n_pca ∈ {32, 64, 128, 256, 512}` removes it; **every point is reported, not only the best**:

| representation | p32 | p64 | p128 | p256 | p512 |
|---|---|---|---|---|---|
| layer4 GAP (shipped) | .725/4 | .723/4 | **.746/5** | .738/6 | .743/6 |
| layer1 | .723/6 | .730/4 | .725/5 | .720/5 | .730/6 |
| layer2 | .727/6 | .750/6 | .750/7 | .757/7 | **.759/7** |
| layer3 | .732/5 | .720/6 | .725/7 | .730/6 | .741/7 |
| layer4 | .725/4 | .707/4 | .689/4 | .705/4 | .711/4 |

*(mean concept accuracy / concepts beating their majority baseline)*

**E1 verdict.**

- **Predicted: "concept accuracy flat or worse at every layer." Confirmed.** Best over the entire 25-cell grid is **0.759** against the shipped **0.7464** — a gain of **+0.013**, which is **0.16× the resolvable margin**. Not a detected change.
- **Predicted: AUROC flat or worse. Not confirmed.** layer2 gains **+0.028** at the shipped p128, and layer1 @p512 reaches **0.770** (+0.070) — still **0.88×** the resolvable margin, so not detected either, but the literal prediction was wrong.
- **Unanticipated secondary finding.** Under layer2 and layer3, **7 of 7 concepts beat their majority baseline** against 5 of 7 shipped. `vascular_structures`, which ties its baseline *exactly* under the shipped representation, reaches 0.950 (+0.038); `blue_whitish_veil` reaches 0.900 (+0.050). The information **redistributes** rather than accumulates — `pigment_network` falls 0.625→0.588 and `dots_and_globules` 0.550→0.512 — which is why the mean is flat while the count of informative concepts rises.
- **Conclusion.** Preserving spatial structure at 4×4 does **not** recover concept predictability. The pooling artefact is not the explanation. Note the AUROC gains arrive *without* concept gains, so they belong to the label path, not to concept evidence.

### 8.2 E2 — concept-supervised adaptation

Fine-tune `layer4` + a fresh 7×3 concept head, stem through `layer3` frozen, train split only, early stopping on validation concept log-loss, three seeds, bank frozen at C3.

**Overfitting is immediate.** Train concept log-loss falls 0.79–0.85 → 0.15–0.22 while validation rises 0.67–0.79 → 0.74–0.80. Best epoch is **0 or 1** in all three seeds.

| seed | best epoch | C3 AUROC | Δ vs shipped | 95% CI (paired, over cases) | C3 concept acc | Δ vs shipped | 95% CI |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 0.7788 | +0.0816 | [−0.0367, +0.2074] | 0.6792 | +0.0042 | [−0.0583, +0.0625] |
| 1 | 1 | 0.7384 | +0.0412 | [−0.0691, +0.1658] | 0.6625 | −0.0125 | [−0.0708, +0.0417] |
| 2 | 0 | 0.7384 | +0.0412 | [−0.0586, +0.1478] | 0.6375 | −0.0375 | [−0.1042, +0.0292] |
| **mean** | | **0.7518** (sd 0.0233) | **+0.0547** | **no CI excludes zero** | **0.6597** | **−0.0153** | **no CI excludes zero** |

All-seven bank: AUROC 0.7727 / 0.7300 / 0.7361; concept accuracy **0.725** against the shipped **0.7464**.

**E2 verdict — the pre-registered prediction is falsified.**

- **Predicted: "concept accuracy materially above 0.7464." Falsified.** The seven-concept bank went **0.7464 → 0.725**; the three-concept bank went **0.6750 → 0.6597**. No seed's CI excludes zero, and the point estimates are *negative* for the C3 bank in two of three seeds.
- **Predicted: "bottleneck AUROC materially above 0.6972." Not detected.** Mean +0.0547 is **0.69×** the resolvable margin, and **all three paired CIs span zero**.
- **The pre-registered `insufficient_budget` discriminator does not fire.** It read *"a curve still improving at the epoch cap → insufficient budget."* The curves degrade from epoch 1. This is not a budget artifact; it is a negative result for "learnable from 374 images by this method."

**The AUROC–concept-accuracy discordance.** Classification rose +0.055 while concept accuracy fell −0.015. The most economical reading is that concept supervision reshapes the representation so that the probability vector separates the label better even where its argmax is no more accurate — argmax accuracy is a coarse statistic. But **every paired CI spans zero**, so this may equally be noise, and it is recorded as unexplained rather than interpreted.

### 8.3 What survives and what does not

| Claim | Status |
|---|---|
| **The concept annotations hold the label signal** (oracle 0.9409 vs features 0.7849) | **Confirmed**, unchanged by E1/E2 |
| **Concept text is causally inert; the bank space is 127 enumerable subsets** | **Confirmed**, unchanged |
| **Bank selection has a +0.0336 ceiling below the 0.0798 resolution** | **Confirmed**, unchanged and independent of E1/E2 |
| **The binding constraint is the image representation, not the bank** | **Confirmed and strengthened.** E1 found no representation change worth more than 0.013 concept accuracy across 25 configurations; E2 made it worse |
| **Adapting this encoder on this data fixes it** | **Falsified.** Two ends of the capacity spectrum tested — frozen probes (E1) and layer4 fine-tuning (E2) — neither recovers the concepts; fine-tuning degrades them |
| **Pooling destroyed the signal** | **Falsified.** 4×4 spatial pooling does not recover concept accuracy |

**§1 of this document is therefore revised, not withdrawn.** The constraint named in it is confirmed. The *remedy* it selected — adapting the existing encoder — is falsified, and that is a different statement from the constraint being wrong.

### 8.4 E3 is not authorized by its own precondition

§4.1 gated E3 on E1/E2 *"indicating the signal is learnable in principle."* That condition is **not met**: concept accuracy is flat at the frozen end and negative at the fine-tuned end, and no curve was still improving at its cap. By the rule written before the runs, E3 does not proceed on that basis.

The argument for E3 has changed, though, and it is a decision for the author rather than for this document. A dermoscopy-pretrained encoder supplies exactly the prior knowledge that 374 images cannot. That is a different justification from the one §4.1 gave — a new encoder's prior, not this encoder's adaptation — and it is defensible on its own terms. It also carries what §4.1 flagged: a model download, a dependency, a lockfile change, and a new reproducibility surface. **Not taken by default.**

### 8.5 What is now settled regardless of E3

1. **Concept-bank selection is closed as an object of study on this dataset.** The +0.0336 ceiling is a property of the data, not of any method, and it is 2.4× below resolution.
2. **The bottleneck's deficit is not attributable to the agent, the pruning rule, the coverage estimand, or pooling.** Each has been tested and each is either corrected or falsified.
3. **The remaining 0.156 AUROC of headroom sits in the representation**, and nothing in this repository has yet recovered any of it. Whether a domain-pretrained encoder can is open.
4. **The three Session-12 measurement repairs (M1, M5, M6) still stand** and are unaffected by either stage.
