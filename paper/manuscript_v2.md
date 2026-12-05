# What Does a Concept Bottleneck Cost?

## A powered decomposition on dermoscopic data, a corrected audit of CBM attributions, and a scoped negative result for guideline-conditioned LLM concept curation

**Revision 2.2** · **Date:** 5 December 2026 · **Candidate:** Aminul ·
**Supersedes:** v1.0 (`paper/manuscript.md`, preserved byte-identically for the examination record)

**What changed in revision 2.2 (Sessions 28–29).** Two controls that the central claim needed, and one
scope correction that they forced.

1. **Architectural baselines on the identical frozen features and folds** (§6.9): a Concept Embedding
   Model, a nonlinear concept-to-label head, a head distilled from the black box, and a hybrid side
   channel are all **equivalent** to the linear bottleneck at 0.02–0.05 AUROC (largest effect +0.010,
   none Holm-significant, design resolution 0.018–0.025). No architecture closes more than **10%** of
   the true-concept gap, so the equivalence claim and the "concept prediction" attribution both
   survive the published state-of-the-art architecture.
2. **An external consistency check on PH²** (§6.10), the only other public cohort with clinician
   annotations for dermoscopic criteria: the rule-head equivalence replicates (−0.0025 [−0.0119,
   +0.0065]) and the head-dependent cost appears at small magnitude (hard bottleneck −0.026 [−0.052,
   −0.005]; soft −0.013 [−0.032, +0.006]), but the Derm7pt true-concept gap is **absent** (+0.0005
   vs +0.062/+0.150). PH²'s five-concept encoding collapses 200 cases into 21 profiles and caps
   accuracy at 93.50%, so when the encoding is coarse there is nothing left for better concept
   prediction to recover. The attribution in §6.3 is therefore scoped: *concept prediction binds only
   when the encoding retains label information*, and the equivalence verdict is a statement about this
   cohort, not a universal one.
3. **One reproducibility correction** (§9.4): the ResNet-50 out-of-fold artifact of Session 24 is
   reproducible to 3e-4 in probability and 2e-5 in AUROC, not bit-exactly; the DermLIP artifact is
   bit-exact. No verdict moves, and the claim is corrected rather than dropped.

**What changed in revision 2.1 (Session 27).** An external consistency check produced one correction
and one new bound. (i) An independent implementation reproduces the published rough-set census of
Derm7pt exactly (305 profiles, 50 inconsistent, 306 images, 92.1% ceiling). (ii) Applied to the
analysable pool, the same estimator shows **no** raw-concept inconsistency: v2.0's "12.7%" is the
*pre-filter* rate, and the limitation is restated. (iii) The three-level encoding the models consume
re-introduces inconsistency and caps any concept-only classifier at **97.38% accuracy** (14 forced
errors); a binary collapse would cap it at 85.96%. (iv) `OR7` is relabelled a fitted **true-concept
reference**, not a ceiling — it sits 6.5 points *below* that bound, so the residual oracle gap is
estimation error, not annotation noise. (v) The central equivalence is unchanged on the 491-case
consistency-filtered subset. Figures fig11–fig15 are added.

---

**What changed from v1.0, and why.** Version 1.0 reported a study whose central premise — that
guideline-conditioned LLM-agent editing improves a concept bottleneck — was *not supported*, with the
classification question answered on an 80-case hold-out and the omission of the LLM stage reported as
a failure of that stage's own gate.

An independent audit of this project found that the v1.0 negative core rests on a design that could
not answer its own question: the repository held **534 labelled cases** and the only classification
contrast ever computed used **80** of them, giving a 95% interval half-width of ≈0.065 AUROC for
effects of interest between 0.02 and 0.05. The audit also found that the project's own faithfulness
audit contained a **sign-convention defect** that manufactured its most striking result, and that the
variable it called a "prefix confound" is not a patient, site or acquisition identifier but
Derm7pt's diagnosis-coded source directory.

Revision 2.0 keeps every frozen artifact and reports what the data actually support:

1. **A powered measurement replaces the negative core.** On 534 cases with repeated nested
   cross-validation, a concept bottleneck — linear hard or soft — is **not materially worse** than a
   black-box probe on the same frozen features. Every bottleneck is *equivalent* to the black box at
   a 0.05 AUROC margin; the point estimates are **positive** (+0.004 to +0.009). The v1.0 statement
   that the two are "not distinguished" was a statement about 80 cases, and its point estimate
   (−0.048) is now shown to be noise.
2. **The encoder, not the concept layer, is the binding factor.** Swapping a generic frozen
   ResNet-50 for a frozen domain-pretrained encoder raises *every* condition by **+0.087 to +0.109**
   AUROC, including the black box, while the bottleneck-minus-black-box difference changes by less
   than 0.01 (difference-in-differences). What remains is a gap to the **annotation ceiling**.
3. **Guideline knowledge is better injected structurally than as prompt text.** A 2-parameter
   monotone head that encodes the published seven-point scoring rule matches a 28–52-parameter free
   label head within a 0.02 AUROC margin, and repairs the miscalibration of a soft bottleneck
   (−0.097 and −0.081 log-loss). Its weight-permuted control is equally good in AUROC, which bounds
   the claim honestly: the *form* does the work, not the specific weights.
4. **The attribution "unfaithfulness" reported in v1.0 is a defect in the audit, not in the model.**
   The frozen check compared a supporting-contribution ranking against a *post-masking* change, which
   is its opposite by construction. Under the orientation the display actually answers, top-1
   agreement is **0.7375** with Kendall τ = **+0.533**, not 0.025 with τ = −0.533. The residual
   disagreement is analytic (a per-concept reference constant, reproduced to 10⁻¹⁶), and the shipped
   display's top-ranked concept preserves the model's decision in **85–92.5%** of cases.
5. **The agent result stands, with its scope.** A local 3B model responds to *some* guideline but not
   to its content (real vs absent p = 0.002; real vs matched distractor p = 0.4). That remains a real
   finding about a small model at ten draws, and it is now a *secondary* result, as is the mnemonic
   parallel between it and the permuted-weight head.

**Evidence base.** Every number is traceable to a committed artifact. The v2 confirmatory bundle
(`reports/adjudication_v2/`, `reports/prospective_v2/`, `experiments/prospective_v2/`) is untouched
and governs the v1.0 claims as historical record. New evidence lives in
`reports/session24_powered/` (powered evaluation), `reports/session25_attribution/` (attribution
correction), `reports/session26_metadata/` (metadata audit); corrections are registered in
`reports/session24_corrections.json`; the protocol was frozen before execution in
`research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`.

**Scope statement.** This is a methods-and-measurement paper on one public dataset. It makes no
clinical, deployment, or patient-level claim. "Triage" names the research question, never a validated
use.

---

## Abstract

Concept bottleneck models (CBMs) promise predictions that are explainable through human-defined
concepts, and the literature routinely reports an "accuracy cost" of the bottleneck — usually as a
single-split point estimate, with encoder, head family, concept bank and annotation noise varying at
once. We measure that cost properly on Derm7pt (534 labelled dermoscopic cases, melanoma label,
seven-point-checklist concepts) using repeated nested cross-validation (5 folds × 10 repeats) and a
preregistered protocol with equivalence tests at declared margins, across two frozen encoders
(generic ResNet-50 and domain-pretrained DermLIP ViT-B/16) and four head families.

At adequate power the cost is not detectable: a hard linear bottleneck differs from a black-box probe
on identical features by **+0.0037 AUROC [−0.0212, +0.0295]** (ResNet-50) and **+0.0040 [−0.0115,
+0.0204]** (DermLIP), and a soft K×3 bottleneck by +0.0042 [−0.0133, +0.0222] and +0.0081 [−0.0045,
+0.0202]. All four contrasts are equivalent at a 0.05 margin; none resolves a 0.02 margin, which
would need 1,774 and 688 cases respectively, and we say so. Variation in the **encoder** is an order
of magnitude larger than variation in the concept layer: a frozen domain-pretrained encoder lifts
every condition, including the black box, by **+0.087 to +0.109 AUROC** (difference-in-differences on
the mediation cost: +0.000 to +0.008). Reducing the bank from seven concepts to three costs 0.010
[−0.019, +0.001] and switching head family costs 0.005, both within tolerance.

Encoding the published seven-point clinical rule as a **2-parameter monotone label head** on predicted
concepts is equivalent to a 28-parameter free head (+0.005/−0.005 AUROC, both within a 0.02 margin)
and reduces log-loss by 0.097 [0.052, 0.137] when applied to a soft bottleneck; a weight-permuted
control is equally good in AUROC, so the benefit is attributable to the monotone low-dimensional form
rather than to the clinical weights. The gap to the true-concept reference (0.958 AUROC) is 0.150
under the generic encoder and 0.062 under the domain-pretrained one, locating the remaining shortfall
in concept prediction rather than in bank composition or the label head — and the architectural
baselines of §6.9 confirm that reading: a Concept Embedding Model, a nonlinear concept-to-label head
and a distilled head are each equivalent to the linear bottleneck and close at most 10% of that gap.
That attribution is bounded by an external cohort (§6.10): on PH², whose five-concept encoding is far
coarser, the true-concept reference buys nothing at all, so concept prediction binds only while the
encoding retains label information. The equivalence verdict itself is a statement about this cohort:
on PH² the hard bottleneck costs a small but detectable 0.026 AUROC.

A rough-set analysis bounds what any concept-only classifier can achieve here. On the analysed pool
the raw checklist criteria are perfectly concept-consistent — 0 inconsistent profiles, which is what
the v1.0 case filter achieved — but the three-level encoding re-introduces inconsistency and caps
accuracy at **97.38%**: 14 cases that no function of the encoded concepts can classify correctly. A
binary collapse of the same annotations would cap it at 85.96%. The true-concept reference reaches
90.88% accuracy, 6.5 points below that bound, so what remains of the oracle gap is estimation error,
not annotation disagreement. **The encoding, not the model and not the annotation, sets the ceiling.**

We additionally correct an auditing error that we had ourselves committed. A previously reported
"unfaithfulness" result — displayed concept rank agreeing with mechanism at 0.025 with τ = −0.53 —
compares a supporting-contribution ranking against the *post-masking* change in the logit, which is
its opposite. Under the orientation the display answers, agreement is 0.7375 with τ = +0.533; the
residual discrepancy is a per-concept reference constant (analytic, reproduced to 10⁻¹⁶); and exact
Shapley attribution coincides with single-block removal attribution to 4×10⁻¹⁶ for this head. The
display's top-ranked concept preserves the predicted class in 85–92.5% of cases even though it is not
a faithful *additive decomposition* of the decision, which is the distinction CBM auditing needs.

Finally, we report a scoped negative: a local 3B LLM agent conditioned on a machine-written summary
of the same guideline authors concept banks that differ from its no-guideline output (+6.0 annotated
concepts per draw, 10/10 draws) but is statistically indistinguishable from its output under a
matched distractor guideline (p = 0.4) — it responds to some guideline, not to its content.

**Keywords:** concept bottleneck models; interpretability cost; dermoscopy; equivalence testing;
preregistration; faithfulness; Shapley attribution; LLM concept curation.

---

## 1. Introduction

A concept bottleneck model routes prediction through human-readable concepts [Koh et al., ICML
2020]. The design trades accuracy for inspectability, and the trade is usually reported as a number:
"CBMs are competitive with end-to-end models" or "CBMs cost a few points". Both statements come from
single-split experiments on benchmarks where the encoder, the head family and the concept set are
chosen together. The result is that a practitioner cannot answer the question they actually have —
*if I hold the encoder fixed and only constrain the label to flow through these concepts, what do I
lose?* — and a reviewer cannot check whether a reported loss is a property of concept mediation or of
a weaker backbone.

Dermoscopy makes the question concrete and consequential. The seven-point checklist is a published
clinical rule with explicit weights [Argenziano et al., Arch Dermatol 1998], the concept labels are
released with the images [Kawahara et al., IEEE JBHI 2019], and the dataset's own concept layer is
known to be internally inconsistent at a measurable rate [Nápoles et al., Sci Rep 2026]. That
combination — a real clinical concept set, real annotation noise, and a public benchmark small enough
to make every design choice visible — is exactly where a decomposition is both possible and useful.

This paper reports that decomposition. It began as a study of whether an LLM agent, conditioned on
the clinical guideline, could *curate* a better concept bank. That study produced a negative result,
and — more importantly — an audit of this project showed that its central measurement had been made
on 80 cases when 534 were available. Revision 2.0 therefore does two things that v1.0 did not:
it measures the accuracy cost of concept mediation at adequate power with a declared decision rule,
and it corrects an error in the faithfulness audit that v1.0 had reported as a headline finding.

**Contributions.**

1. **A powered, preregistered measurement of the accuracy cost of concept mediation** on a clinical
   concept set, at two margins, with equivalence testing, a measured power statement, and a
   label-permutation negative control (§6). Result: no material cost at 0.05; the 0.02 margin is
   unresolved and is reported as unresolved.
2. **A factorial decomposition** of that cost into encoder, head family and bank size, with
   difference-in-differences (§6). Result: the encoder dominates by roughly an order of magnitude.
3. **Guideline knowledge as a structural constraint**: a 2-parameter monotone label head that
   encodes the published scoring rule, compared against a free head and against a weight-permuted
   control (§7). Result: statistical equivalence in AUROC with far fewer parameters, a calibration
   benefit on soft bottlenecks, and an honest limit — the weights themselves do not matter.
4. **A correction to concept-attribution auditing** (§8): the previously reported rank
   "unfaithfulness" is a sign-convention artefact of the audit; corrected, the display agrees with
   mechanism at 0.74 top-1; the residual is analytic; and additive attribution is exactly faithful
   for a linear head while *decision* sufficiency is a different object.
5. **A scoped negative result** for guideline-conditioned LLM curation with a placebo control (§7.1),
   and a metadata audit correcting the interpretation of Derm7pt's directory prefix (§4.4).

**What this paper does not claim.** It does not claim a new CBM architecture; it does not claim to be
first to note that CBM explanations can mislead [Teso et al. 2026; Schmalwasser et al. 2026]; it does
not claim that LLM-authored concept banks are novel [Liu et al., CVPR 2025]; and it makes no clinical
claim of any kind.

---

## 2. Questions, hypotheses, and decision rules

The protocol was frozen in `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md` before any new outcome
was computed; its hash is recorded in `reports/session24_powered/results_r50.json`.

| ID | Question | Hypothesis | Decision rule |
|---|---|---|---|
| **RQ-A** | Does a concept bottleneck cost accuracy relative to a black-box probe on identical frozen features, and by how much? | H-A1: a hard linear 7-concept bottleneck is inferior to the black box by more than 0.02; H-A2: a soft K×3 bottleneck is non-inferior at 0.05 | equivalence/inferiority verdict from a paired case-bootstrap CI at δ ∈ {0.02, 0.05} (TOST) |
| **RQ-B** | How much of any cost is attributable to encoder, head family and bank size? | H-B1: 7→3 concepts is equivalent at 0.02; H-B2: the mediation cost does not depend on the encoder (DiD ≈ 0) | same verdict rule; DiD reported with its own bootstrap CI |
| **RQ-C** | Does encoding the published clinical rule as a monotone label head match a free head? | H-C1: R3 is equivalent to C3L at 0.02; H-C2: R3 has lower log-loss; H-C3: R3 beats its weight-permuted control | equivalence at 0.02; paired log-loss difference with a bootstrap CI |
| **RQ-D** | Does guideline-conditioned LLM editing improve the bank? | frozen v2 hypotheses (H2/RQ2): *not identifiable* | as frozen; no new claim |
| **RQ-E** | Is the displayed concept ranking faithful, and to what? | H-E1: the shipped display's top-1 agreement is low and lower than a reference-aware attribution's | measured agreement rates; no threshold |

**Margins.** δ = 0.02 is the margin the v2 protocol declared but could not attain; δ = 0.05 was its
stated alternative. Both are reported for every contrast. A contrast is called *equivalent at δ* only
when the interval lies inside ±δ; a wide interval is called *inconclusive*, never equivalent.

**Multiplicity.** Five confirmatory AUROC contrasts form the Holm-corrected family; secondary
contrasts are labelled and are not used to overturn a confirmatory verdict.

---

## 3. Related work

**The accuracy cost of concept mediation.** Koh et al. (ICML 2020) introduced CBMs and reported
competitive accuracy with standard models, and test-time concept intervention as the compensating
benefit. Havasi, Parbhoo and Doshi-Velez (NeurIPS 2022) showed that the most predictive CBMs are
*soft* — the label head consumes concept probabilities, which can leak information past the concept
layer — and that CBMs become competitive once the concept predictor is expressive and the concept set
adequate. Concept Embedding Models (Espinosa Zarlenga et al., NeurIPS 2022) relax the scalar bottleneck
to high-dimensional concept embeddings to avoid the trade-off. CBM-Suite (Tapli et al., 2026) argues
that linear heads let recent CBMs bypass the bottleneck altogether, proposes non-linearity and
distillation, and provides a concept-set suitability metric. Label-free CBMs (Oikarinen et al., ICLR
2023) obtain concepts from vision-language models rather than annotations. Our contribution is
orthogonal to these: we do not propose an architecture, we measure the cost of the *hard* constraint
with the encoder held fixed, and we show that at adequate power the linear hard bottleneck pays
nothing on this dataset — which is a stronger statement than "competitive" and a weaker one than
"no trade-off exists", because the annotation ceiling remains far above both.

**LLM and VLM concept banks.** Hybrid Concept Bottleneck Models (Liu, Zhang and Gu, CVPR 2025) build a
static concept bank with an LLM and add a learnable dynamic bank, reporting state-of-the-art
performance among CBMs. ConceptCLIP and CBVLM use concept-enhanced vision-language pretraining and
LLM-generated candidate concepts. The idea that an LLM can write or edit a concept bank is therefore
not novel in 2026, and we do not claim it.

**Faithfulness of concept-based explanations.** Teso, Marconato, Azzolin and Vergari (2026) prove
that for widespread CBM architectures, faithful (abductive) explanations must include *all* concepts
in the bottleneck, so heuristics misreport which concepts matter; they recommend modelling concepts
as categorical random variables and sparsifying at training time. Schmalwasser et al. (2026) show that
accuracy-based evaluation of post-hoc CBMs hides unfaithful projections, and Kumar and Ahuja (2025)
provide metrics for concept-explanation unfaithfulness. Our §8 is best read against Teso et al.: we
show empirically that *additive* attribution for a linear hard CBM is exactly faithful and computable
in closed form, that the previously reported unfaithfulness of our own display was a sign convention
in the audit, and that *decision* (sufficient-subset) faithfulness is a different object that behaves
as Teso et al. predict.

**The Derm7pt benchmark.** Kawahara et al. (2019) released the data with seven-point-checklist
annotations. Nápoles, Grau and Salgueiro (Sci Rep 2026) characterise concept-label inconsistency —
50 of 305 profiles (16.4%, 30.3% of images), a hard-CBM ceiling of 92.1% on the raw criteria — and
release Derm7pt+, a filtered benchmark evaluated across 19 backbones. They conclude that **annotation
noise rather than backbone capacity is the binding constraint**. We replicate their census exactly
(§6.8), and then separate three quantities that their framing does not distinguish: the *raw*
annotation ceiling (1.000 on our filtered pool, 0.921 on the unfiltered data), the ceiling imposed by
the *encoding* the model consumes (0.974 for our three-level encoding, 0.860 for a binary collapse),
and the accuracy a *fitted* model reaches (0.909 for a head on true concepts, 0.774–0.808 for model
conditions). Only the first is annotation noise; the second is a design choice; the third is
estimation error. The reconciliation is therefore narrower than v2.0 claimed: Nápoles et al. are
right that annotation inconsistency caps the raw benchmark, and we show that on a filtered benchmark
the binding cap moves to the encoding.

**Monotone and rule-structured models.** Monotonicity constraints on classifiers are long established
(Kotłowski and Słowiński, ICML 2009; Altendorf et al., 2012) and have recently been used to remove
directionally wrong learned relations in clinical risk models at no cost to discrimination (Abbas et
al., 2026; Wargnier-Dauchelle et al., Pattern Recognition 2025). We apply the same idea in the
smallest possible form — two parameters, one constrained non-negative — to the concept→label map of a
CBM, and evaluate it against a free head and a permuted-weight control.

---

## 4. Data, population, and the corrections that govern this revision

### 4.1 Dataset and label

Derm7pt [Kawahara et al. 2019]: 1,011 released rows, one dermoscopic image per case, seven
checklist concepts, binary melanoma label. The study population is the strategy-C corrected pool used
in v1.0 (`data/manifests/primary_splits.csv`): 534 cases, 149 melanoma (prevalence 0.279), obtained
by the v1.0 exclusions PD-02 (row-offset loading), PD-06 (nine non-dermoscopic cases) and strategy C
(drop internally inconsistent concept profiles, retaining all melanoma). The unfiltered re-report
remains a declared sensitivity analysis and is not pooled with anything here.

### 4.2 Why 534 and not 80

The v1.0 primary splits (train 374 / valid 80 / test 80) were a single random draw. For the new
measurement we pool all 534 labelled cases and use repeated stratified cross-validation, because the
question is a *contrast between conditions fitted on identical folds*, not a deployment estimate. The
v1.0 splits and their results are retained unchanged as the confirmatory record for the original
hypotheses; nothing in this revision re-uses the 80-case test split for model selection.

### 4.3 Rule provenance

The seven-point scoring rule is encoded from the publication [Argenziano et al. 1998] as major
criteria (2 points: pigment network, blue-whitish veil, vascular structures) and minor criteria
(1 point: streaks, pigmentation, dots and globules, regression structures). The level thresholds that
credit a point are fixed by the dataset's own encoding table (`src/concept_cbm/data.py`), and the
reconstruction reproduces the dataset's `seven_point_score` on **1011/1011** released cases (verified
in this revision, `scripts/session26_metadata_audit.py`).

### 4.4 Correction: what the "prefix" is (v1.0 §5/§11.3)

v1.0 described the first path component of the `derm` column as an unidentified grouping variable
that "tracks something clinically meaningful (site, difficulty, era, or acquisition batch)" and used
it to argue that the effective sample size is smaller than the case count. Measurement
(`reports/session26_metadata/metadata_audit.json`) shows it is **Derm7pt's diagnosis-coded source
directory**:

| Quantity | Value |
|---|---|
| Prefixes, released / analysis pool | 35 / 34 |
| Single-class prefixes (all or no melanoma) | 9 / 10 |
| Mean dominant-diagnosis share within a prefix | 0.479 |
| Maximum distinct diagnoses within one prefix | 14 |
| Cramér's V, prefix vs binary melanoma label | **0.584** |
| Information about the label supplied by prefix | 0.265 of 0.810 bits (33%) |
| Cramér's V, prefix vs official split | 0.195 |

The prefix is a coarse *diagnosis-family* code. It is not a patient identifier, and no site or
acquisition-batch semantics are recorded anywhere in the release. Two consequences follow, and both
change v1.0's reading:

1. **The S-f "prefix-disjoint" cross-validation is not an independence control.** Because a prefix
   is a diagnosis code, holding prefixes out also shifts class composition: the frozen S-f artifact
   shows hold-out melanoma rates of 0.232–0.365 across its five folds (spread 0.132). S-f must be read
   as a *class-proxy-grouped* partition, not as evidence about patient-level leakage in either
   direction.
2. **The magnitude was overstated.** The correct reference is the class prior, not chance: prefix-only
   majority accuracy is **0.7625** against **0.7125** out-of-sample on the 80 test cases (+0.050), and
   0.8146 against 0.7210 in-sample on the pool (+0.094). The three figures v1.0 quoted (0.821, 0.7625,
   0.8625) were never compared to a common baseline.

Patient-level independence remains **unavailable**: no patient identifier exists in the release. That
is a data limitation, and no re-analysis can remove it.

### 4.5 Corrected status of the original hypotheses

| v1.0 element | Status in revision 2.0 |
|---|---|
| H1 "CBM non-inferior to black box" | **re-asked and answered at power** (RQ-A); v1.0's withdrawal of the margin is superseded by a 0.05-margin equivalence result and an explicit unresolved 0.02 margin |
| H2 / RQ2 "agent editing improves the bank" | **not identifiable** (unchanged; three factors confounded, unconstrained arm's bank empty) |
| H3 / RQ3 "corrective interventions beat decoys" | unchanged: +0.2816 [+0.1622, +0.4042], n = 55 eligible, exact null |
| H4 / RQ4 "pruning preserves performance" | confirmed as *reduction, not equivalence* in v1.0; now measured at power as −0.0097 [−0.0192, +0.0007], equivalent at 0.02 |
| H5 "every displayed element traces to a stored output" | unchanged: arithmetic half confirmed; the manual half (criterion provenance) was never defined |
| RQ5 "trustworthy trace" | unchanged: computational half confirmed; the S1 "not confirmed" clause is **corrected** (§8) |

---

## 5. Methods

### 5.1 Conditions

All conditions are fitted on **identical folds** and consume the same frozen image representation
inside each fold.

| ID | Description | Label-stage free parameters |
|---|---|---|
| `BB` | black-box logistic probe on the projected features | 129 |
| `C1L` | hard linear CBM, seven concepts | 52 |
| `C3L` | hard linear CBM, three concepts (pigment network, dots and globules, blue-whitish veil) | 28 |
| `C1S` | soft K×3 softmax bottleneck, seven concepts, five seeds averaged | — |
| `C3S` | soft K×3 softmax bottleneck, three concepts, five seeds averaged | — |
| `R7`, `R3` | **2-parameter monotone rule head** on `C1L`'s / `C3L`'s predicted concept distributions | 2 |
| `R3S` | rule head on `C3S`'s soft bottleneck distributions | 2 |
| `R3perm` | rule head with the seven-point weights randomly reassigned across the three concepts (ten permutations, seeded) | 2 |
| `OR7`, `OR3` | label head on **true** concept levels — a fitted *reference*, not a bound (not deployable) | 52 / 28 |
| `RULE` | the dataset's own `seven_point_score` (annotations; no learning) | 0 |

### 5.2 The rule-structured monotone head

With predicted concept probabilities `p_j(ℓ)`, published weights `w_j` and per-criterion thresholds
`t_j` (the level at which the dataset credits a point), the head is

  `s(x) = Σ_j w_j · P(level_j ≥ t_j)`,   `logit P(melanoma) = a · s(x) + b`,   `a ≥ 0`,

fitted by maximum likelihood (`L-BFGS-B`) on the training fold. It has two free parameters and cannot
assign a concept the wrong direction. It is the model-level analogue of v1.0's prompt-level
guideline conditioning: the same published rule, injected into the architecture instead of the
prompt.

### 5.3 Encoders

1. **ResNet-50** (IMAGENET1K_V1), frozen, 2048-d, committed feature caches.
2. **DermLIP ViT-B/16** (`redlessone/DermLIP_ViT-B-16` @ `2509ca14…`), frozen, 512-d, extracted in
   this revision from the study's pinned local snapshot through the identical harness (resize 224,
   CLIP normalisation, no fine-tuning). The features are a research-use derivative and are **not
   redistributed** (§12).

### 5.4 Cross-validation and nested selection

Repeated stratified 5-fold cross-validation, 10 repeats (seeds `20261205…20261214`), stratified on
the label. `StandardScaler` and `PCA(128)` are fitted **inside each training fold**; the label-head
regularisation `C` and the concept-head `C` are selected by a 3-fold inner CV on the training fold
only (grid `[0.01, 0.1, 1, 10]`). The outer fold never informs selection. Soft bottlenecks use five
seeds per fold and average the predicted probabilities; their early-stopping split is taken from the
training fold.

### 5.5 Statistics

Out-of-fold predictions are pooled per repeat; the analysis quantity is the pooled AUROC. Point
estimates average the ten repeats; intervals come from a case-level cluster bootstrap (B = 2000,
seed 0) applied to the repeat-averaged predictions, with the same resampled cases used for both
conditions of a contrast. Verdicts apply the protocol's rule at δ ∈ {0.02, 0.05}. Power is reported as
`n_required(δ) = (z₀.₉₇₅ + z₀.₈)² σ̂²/δ²`, with σ̂ the per-case paired SD implied by the bootstrap; this
is an approximation for a difference of correlated AUCs and is labelled as such. Repeat-level SDs are
reported as a design-stability diagnostic. Five confirmatory contrasts are Holm-corrected; all p
values are reported to full precision with no floor.

### 5.6 Controls

- **Reproduction gates.** The frozen pipeline is re-derived (C0 0.745233, C1 0.700229, C3 0.697178 on
  the 80-case split, bit-exact), the rule reconstruction is checked against `seven_point_score`
  (1011/1011), and the frozen C3 checkpoint is rebuilt from its exported arrays (AUROC 0.697178,
  |Δ| = 2.7×10⁻⁷).
- **Label-permutation negative control.** The whole pipeline is re-run on five label permutations
  (seeds 9001–9005) for both encoders; every condition must collapse to chance.
- **Weight-permuted head.** `R3perm` separates "a monotone 1-D head" from "this clinical weighting".

---

## 6. Results: the cost of concept mediation

All values are AUROC on repeat-averaged out-of-fold predictions over 534 cases; repeat-level SDs are
0.010–0.012 (ResNet-50) and 0.004–0.010 (DermLIP).

### 6.1 The ladder

| Condition | ResNet-50 | DermLIP |
|---|---|---|
| `RULE` (dataset's seven-point score) | 0.9533 | 0.9533 |
| `OR7` (true-concept reference, 7) | 0.9578 | 0.9578 |
| `OR3` (true-concept reference, 3) | 0.9364 | 0.9364 |
| `C1S` (soft, 7) | 0.8128 | 0.9013 |
| `R7` (rule head, 7) | 0.8125 | 0.8941 |
| `C1L` (hard linear, 7) | 0.8081 | 0.8958 |
| `C3S` (soft, 3) | 0.8086 | 0.8999 |
| `BB` (black box) | 0.8044 | 0.8918 |
| `R3perm` (permuted rule head) | 0.8010 | 0.8931 |
| `C3L` (hard linear, 3) | 0.7984 | 0.8938 |
| `R3` (rule head, 3) | 0.7938 | 0.8923 |
| `R3S` (rule head on soft, 3) | 0.7904 | 0.8994 |

The true-concept references are identical across encoders, as they must be: they consume annotations
only. They are fitted label heads, not bounds; the information-theoretic bound is in §6.8.

![AUROC by condition and encoder](figures/fig12_auroc_by_condition.png)

*Figure 12.* Conditions on identical frozen features and identical folds (repeat-averaged OOF,
n = 534). The two reference conditions sit above the dotted rule; the encoder shifts an entire block
of conditions upward, including the black box.

### 6.2 The central contrast: is there a cost?

| Contrast | Encoder | ΔAUROC [95% CI] | δ = 0.02 | δ = 0.05 |
|---|---|---|---|---|
| `C1L − BB` (hard linear) | ResNet-50 | **+0.0037** [−0.0212, +0.0295] | inconclusive | **equivalent** |
| `C3S − BB` (soft) | ResNet-50 | **+0.0042** [−0.0133, +0.0222] | inconclusive | **equivalent** |
| `C1L − BB` (hard linear) | DermLIP | **+0.0040** [−0.0115, +0.0204] | inconclusive | **equivalent** |
| `C3S − BB` (soft) | DermLIP | **+0.0081** [−0.0045, +0.0202] | inconclusive | **equivalent** |

**Interpretation, stated precisely.** (i) The hypothesis that a hard linear bottleneck costs more than
0.05 AUROC is rejected: the interval lies inside ±0.05. (ii) The hypothesis that it costs more than
0.02 AUROC is *not* resolved by this design — the interval is wider than ±0.02 — and we do not claim
either way. (iii) The point estimates are positive in all four contrasts, so there is no evidence of a
cost at all on this dataset; the largest mediation penalty anywhere in the design is **0.0060**
AUROC (`C3L − BB`, ResNet-50, δ = 0.05 equivalent), and the largest penalty among all contrasts is
0.018 (`R3S − C3S`, §7.2). (iv) **No confirmatory contrast reaches Holm significance** (all
p_holm ≥ 0.345): these are absence claims, and significance testing is the wrong lens for them.

**Power.** The design resolves 0.036 AUROC (ResNet-50) and 0.023 (DermLIP) at 80% power on the
`C1L − BB` contrast. A 0.02 margin would require 1,774 and 688 cases respectively. This is the
quantity that should govern any reader's interpretation of the v1.0 statement that the two conditions
were "not distinguished": at n = 80 the interval was ±0.065, i.e. four times wider than the effects of
interest, and a *single-split* estimate of −0.048 in that design is fully consistent with the +0.004
measured here.

### 6.3 Decomposition

| Factor | Effect | Reading |
|---|---|---|
| Encoder (ResNet-50 → DermLIP), same condition | **+0.087** [`BB`] to **+0.109** [`R3S`] | by far the largest factor |
| Bank size (7 → 3), hard linear | −0.0097 [−0.0192, +0.0007] (R50); −0.0021 [−0.0079, +0.0036] (DermLIP) | within a 0.02 tolerance |
| Head family (linear hard → soft) | +0.005 (both encoders) | within a 0.02 tolerance |
| Label-head **architecture** (CEM / nonlinear / distilled vs linear) | −0.004 to +0.010 | equivalent at 0.02–0.05; none Holm-significant (§6.9) |
| Concept mediation (`BB` → best bottleneck) | +0.004 to +0.009 | no detected cost on this cohort |
| Label head (28 params → 2 monotone params) | −0.0046 / −0.0015 | equivalent at 0.02 |
| Distance to the true-concept reference (`OR7 − C1L`) | +0.150 (R50); +0.062 (DermLIP) | the remaining constraint is concept prediction, not label-head capacity (§6.9); cohort-dependent (§6.10) |

**Difference-in-differences.** The mediation cost does not depend on the encoder: DiD = +0.0004
(`C1L−BB`), +0.0080 (`C3L−BB`), +0.0039 (`C3S−BB`). The encoder lifts every condition together,
including the black box, so it is not a concept-layer effect.

![Contrast forest plot](figures/fig11_contrast_forest.png)

*Figure 11.* Every declared contrast with its paired 95% interval, both encoders, against the
declared margins. Circles are contrasts that pass equivalence at δ = 0.05.

![Encoder transfer](figures/fig14_encoder_transfer.png)

*Figure 14.* The same conditions under two frozen encoders. The domain-pretrained encoder raises
every condition by +0.082 to +0.109 AUROC, while the difference-in-differences on the mediation cost
stays at 0.000–0.008.

### 6.4 Concept accuracy decouples from label AUROC

Mean per-concept level accuracy: `C1L` **0.701** (ResNet-50) and **0.759** (DermLIP); `C3L` 0.669 and
0.723; `C1S` **0.590** and 0.680; `C3S` 0.589 and 0.679. The soft bottlenecks are *less accurate per
concept* than the linear ones by 0.04–0.11 while matching or beating them on label AUROC. A soft
bottleneck can therefore buy label performance with concept distributions that are individually
worse — the leakage mechanism of Havasi et al. (2022), observed here as a measured trade-off rather
than an assumption. Any statement about "concept quality" in a CBM paper must name the head that
produced the concepts.

### 6.5 Controls

The label-permutation control collapses every condition to chance: the maximum AUROC over
5 permutations × 11 conditions is **0.587** (ResNet-50) and **0.579** (DermLIP), consistent with the
maximum of 55 null draws at n = 534 (null SE ≈ 0.027). No condition retains signal under permuted
labels.

### 6.6 Reconciliation with the frozen 80-case result

The frozen `C3 − C0 = −0.0477 [−0.119, +0.0107]` is inside the interval of the powered estimate
(+0.0037 [−0.0212, +0.0295]) and is reproduced exactly by the frozen pipeline. The difference between
the two studies is therefore not a pipeline disagreement; it is the price of a single 80-case draw.
Reporting both is the honest option, and revision 2.0 does so: the frozen result is the historical
record, the powered result governs the claim.

### 6.7 Margin calibration and repeat-level robustness

*What is 0.05 AUROC worth?* Resampling cases and recording both the AUROC and the balanced-accuracy
difference gives the exchange rate on this population: **0.05 AUROC ≈ 1.4–4.7 balanced-accuracy
points** (slope 0.28–0.93 across contrasts; 0.02 AUROC ≈ 0.6–1.9 points)
(`reports/session24_powered/margin_and_repeat_level.json`). The 0.05 margin is therefore not a
formality: it is roughly three balanced-accuracy points on a 28%-prevalence task, which is the scale
at which triage behaviour would visibly change.

*Does the inference survive a stricter variance model?* The primary intervals resample cases on
repeat-averaged predictions. A complementary t-interval over the ten repeat-level differences
(ignoring fold dependence in the other direction) gives, for the ResNet-50 encoder, `C1L−BB`
+0.0029 [−0.0002, +0.0060], `C3L−C1L` −0.0115 [−0.0147, −0.0083] (all ten repeats negative),
`R3−C3L` −0.0044 [−0.0079, −0.0009] and `R3−R3perm` −0.0073 [−0.0098, −0.0047]; for DermLIP, all
five contrasts span zero or are within ±0.003. Every verdict at δ = 0.05 is unchanged. One
discrepancy is worth naming: `C3S−BB` is −0.0069 [−0.0134, −0.0004] at the repeat level but +0.0042
at the pooled level, because averaging predictions across repeats is itself a mild ensemble that
favours the less stable condition. The soft-bottleneck point estimates should be read with that in
mind; the equivalence verdicts are unaffected.

### 6.8 The encoding, not the annotation, sets the ceiling

Session 27 (`scripts/session27_consistency_bound.py`; protocol
`research_audit/PROTOCOL_ADDENDUM_S27.md`, frozen before execution) applies rough-set theory to the
same population. The CBM literature asks whether concepts or backbones bind; on this pool the answer
depends on a third thing — how the concepts are encoded.

**Replication first.** An independent implementation reproduces the published census of Nápoles et
al. exactly on all 1,011 released cases: 305 unique profiles, 50 inconsistent (16.4%), 306 images on
them (30.3%), hard ceiling 92.09%. The estimator is trusted before it is applied to our pool.

**The analysed pool has no raw inconsistency.** The v1.0 strategy-C filter removed every case on a
raw-criteria-inconsistent profile while retaining all melanoma cases. On the 534 analysed cases the
census is: 220 profiles, **0** inconsistent, raw ceiling **1.000**. The 12.7% figure is the
pre-filter rate on the 609-case pool, not a property of the analysed population; §11.4 now says so.

**The encoding re-imposes a ceiling.** The models do not consume raw criteria, they consume a
three-level encoding. Coarsening a partition can only merge equivalence classes, and merged classes
can be label-conflicted:

| Encoding | Profiles | Inconsistent | Images on them | Hard ceiling | Forced errors |
|---|---|---|---|---|---|
| raw criteria | 220 | 0 | 0 | 100.00% | 0 |
| three-level (shipped) | 179 | 13 | 43 | **97.38%** | 14 |
| binary collapse | 79 | 32 | 376 | **85.96%** | 75 |

The 14 forced errors are a theorem, not an estimate: all cases on a profile must receive that
profile's single label, so no function of the encoded concepts can exceed 97.38% accuracy on this
pool. Concept granularity is therefore a ceiling-setting design choice, and a coarse encoding can
impose an accuracy cost that is easily misattributed to the backbone — the same confounding this
paper documents for encoder and head, one level down.

**How much of the oracle gap is irreducible.** Per-repeat mean accuracy over the ten repeats
(ResNet-50): `OR7` 0.9088, `C1L` 0.7914, `BB` 0.7740. `OR7` sits **6.5 points below** the 97.38%
bound, so only 2.6 of the 9.1 points separating it from 100% are mathematically uncloseable; the
remaining 6.5 are estimation error in the head. The v2.0 statement that annotation noise "bounds
every ceiling, including the 0.958 oracle" is accordingly withdrawn: the 0.958 is the AUROC of a
fitted reference, and the measured accuracy bound is a different object that does not bind it.

**Robustness.** Re-running the Session-24 harness on the 491 cases that are level-consistent gives
`C1L − BB` +0.0041 [−0.0240, +0.0321], `C3S − BB` +0.0094 [−0.0099, +0.0273] and `C3L − C1L`
−0.0101 [−0.0209, +0.0011]. Every point estimate moves by less than 0.006 relative to the full pool,
every δ = 0.05 verdict is unchanged, and the 0.02 verdict for bank size weakens to "inconclusive" on
8% fewer cases. The central claim does not depend on the ambiguous cases.

**One self-correction.** The addendum pre-registered a "realistic ceiling" defined as the training
folds' majority label per profile. `OR7` beats it (0.9088 vs 0.8764, +3.2 points), and a quantity a
fitted model can beat is not a bound. The pre-registered decision rule is recorded as void; only the
omniscient bound is used as a bound, and the lookup rule is retained as a baseline.

![Ceiling by encoding](figures/fig13_encoding_ceiling.png)

*Figure 13.* Left: the hard accuracy ceiling under three encodings of the same 534 cases, with the
number of cases no concept-only function can classify correctly. Right: measured accuracy of the
true-concept reference and of the model conditions against the three-level bound.

### 6.9 Architectural baselines: the published architecture does not move the answer

Everything above was measured with linear-shaped heads. The CBM literature ships architectures
claimed to close exactly this gap — concept embeddings (CEM), hybrid side channels, nonlinear
concept-to-label heads and teacher distillation (both proposed as remedies by CBM-Suite). Session 28
(`scripts/session28_architectural_baselines.py`; protocol `PROTOCOL_ADDENDUM_S28.md`, frozen before
execution) fits four of them **beside** the Session-24 conditions, on the same 534 cases, the same
frozen features, the same projection and the same 50 folds. The training loop, optimiser, class
weighting, early stopping and seeds are the Session-24 objects imported, not re-implemented; CEM uses
its published defaults (`m = 16`, shared probability generator, linear `c2y`, α = 1).

| Condition | ResNet-50 AUROC | DermLIP AUROC |
|---|---|---|
| `OR7` true-concept reference | 0.9578 | 0.9578 |
| `CEM7` concept embedding model | 0.8122 | **0.9022** |
| `C1DIST7` distilled head | **0.8129** | 0.8921 |
| `C1S` soft bottleneck | 0.8128 | 0.9013 |
| `C1L` hard linear bottleneck | 0.8081 | 0.8958 |
| `C1MLP7` nonlinear head | 0.8079 | 0.8942 |
| `C1HYB7` hybrid side channel (not concept-mediated) | 0.8051 | 0.8925 |
| `BB` black box | 0.8044 | 0.8918 |

| Declared contrast | ResNet-50 | DermLIP | Verdict at 0.02 / 0.05 |
|---|---|---|---|
| `CEM7 − C1S` | −0.0007 [−0.0057, +0.0042] | +0.0010 [−0.0027, +0.0047] | equivalent / equivalent |
| `CEM7 − C1L` | +0.0041 [−0.0139, +0.0209] | +0.0064 [−0.0068, +0.0186] | equiv.@0.05 |
| `CEM7 − BB` | +0.0078 [−0.0065, +0.0219] | +0.0104 [+0.0013, +0.0193] | equivalent / equivalent |
| `C1MLP7 − C1L` | −0.0002 [−0.0046, +0.0044] | −0.0017 [−0.0071, +0.0029] | equivalent / equivalent |
| `C1DIST7 − C1L` | +0.0048 [−0.0010, +0.0106] | −0.0038 [−0.0115, +0.0036] | equivalent / equivalent |

**No architecture reaches Holm significance** (smallest p_holm = 0.13), and this is a *powered* null:
the design resolves 0.025 (ResNet-50) and 0.018 (DermLIP) at 80% power on `CEM7 − C1L`, against
observed effects of 0.004 and 0.006. Two further results matter. First, **the embedding layer is not
what the gap was waiting for**: `CEM7` is equivalent to a soft 21-dim bottleneck (`H-D0`), so the
effect of `H-D1` cannot be attributed to concept embeddings rather than to joint training. Second,
**label-head capacity does not explain the true-concept gap**: the best concept-only condition closes
3.2% (ResNet-50) and 10.3% (DermLIP) of `OR7 − C1L`, both below the pre-registered 25% threshold, and
`OR7 − CEM7` remains +0.146 [+0.106, +0.187] and +0.056 [+0.027, +0.085]. The shortfall is upstream of
the label head, which is what §6.3 asserted and what §6.4's concept accuracies imply.

**A measured trade-off.** `CEM7` predicts concepts *less* accurately than `C1L` — mean per-concept
level accuracy 0.578 vs 0.697 (ResNet-50) and 0.670 vs 0.767 (DermLIP) — while matching it on label
AUROC. The architecture designed to beat the accuracy–interpretability trade-off buys label
performance with individually worse concept distributions: Havasi et al.'s leakage mechanism observed
in the architecture that targets it.

**The leakage anchor.** Letting the label head see the 128-dim image projection as well as the
concepts (`C1HYB7`) adds **+0.0007 AUROC** over the black box on both encoders. On this feature space
the concept pathway is not losing information that a bypass can recover, which is why the equivalence
result is not an artefact of a weak black box.

**Integrity gate.** The protocol asked for bit-exact reproduction of the Session-24 out-of-fold
predictions. It passed on DermLIP (2.3×10⁻¹³) and failed on ResNet-50 (7.7×10⁻⁴); the diagnosis is in
§9.4 and rules out this harness: all 50 folds select the same hyper-parameters as the Session-24
ledger, and the perturbation moves AUROC by 5×10⁻⁵.

### 6.10 An external cohort: what travels and what does not

PH² (200 dermoscopic images, one Portuguese hospital, 80/80/40 naevus/atypical-naevus/melanoma) is
the only public dermoscopic cohort besides Derm7pt carrying clinician annotations for dermoscopic
criteria. It annotates **five of the seven** concepts, in the vocabulary A/T/AT/P, mapped to the same
three levels (A→0, T→1, P→1, AT→2). Session 29
(`scripts/session29_external_replication.py`; protocol `PROTOCOL_ADDENDUM_S29.md`) runs the same
pipeline on it: same frozen ResNet-50 features, same projection, same splitter seed, same nested
selection.

**What this can and cannot be.** With 40 melanomas the measured 80%-power detection floor is 0.034
AUROC. This is a **consistency check, not a replication test**, and it is reported as one.

| Condition | AUROC [95% CI] |
|---|---|
| `BB` | **0.9631** [0.9292, 0.9870] |
| `C1S5` soft, five concepts | 0.9505 [0.9184, 0.9772] |
| `OR5` true concepts | 0.9372 [0.8942, 0.9732] |
| `C1L5` hard linear, five concepts | 0.9367 [0.8970, 0.9700] |
| `R5` 2-parameter monotone rule head | 0.9342 [0.8947, 0.9669] |

| Contrast | PH² | Derm7pt |
|---|---|---|
| `C1L5 − BB` | **−0.0264** [−0.0524, −0.0052] | +0.0041 |
| `C1S5 − BB` | −0.0127 [−0.0323, +0.0062] | +0.0094 |
| `R5 − C1L5` | −0.0025 [−0.0119, +0.0065] | −0.0046 |
| `OR5 − C1L5` | **+0.0005** [−0.0478, +0.0522] | +0.150 / +0.062 |

Three findings, in order of how uncomfortable they are.

1. **The mediation cost is small, but out of cohort it is not zero.** The hard bottleneck costs 2.6
   AUROC points with an interval excluding zero. That is inside the 0.05 margin, so the *equivalence*
   verdict is not contradicted — but the honest sentence is "no material cost on Derm7pt, a small
   detectable cost on PH²", not "no cost". The soft bottleneck halves it (−0.013, interval spanning
   zero), so the cost belongs to the head, consistent with §6.4.
2. **The rule-head result travels.** A 2-parameter head encoding the published seven-point rule again
   matches a 22-parameter free head (−0.0025 [−0.0119, +0.0065]), on a different cohort, a different
   annotation vocabulary and a different prevalence (20% vs 28%). This is the first out-of-cohort
   support for the rule-form result.
3. **The Derm7pt true-concept gap does not travel.** On PH² the true-concept reference buys nothing
   (+0.0005), whereas on Derm7pt it buys 0.062–0.150. The explanation is the concept space itself:
   the Session-27 census applied to PH²'s five-concept encoding gives **21 profiles for 200 cases**,
   nine inconsistent (42.9%), 82 images on them, and a hard accuracy ceiling of **93.50%** (13 forced
   errors) — against 179 profiles and a 97.38% ceiling on Derm7pt. A concept space that collapses 200
   cases into 21 profiles leaves little label information for a better concept predictor to recover,
   which is exactly what `OR5 − C1L5 ≈ 0` shows.

**What this changes.** The attribution of the Derm7pt gap to concept prediction is now **scoped**:
concept prediction binds only while the encoding retains label information, and coarse encodings
saturate the concept pathway — an out-of-cohort corroboration of §6.8's thesis that the encoding, not
the model, sets the ceiling. The equivalence verdict is likewise scoped to this cohort. Cohort,
encoding granularity and concept-set size differ together between PH² and Derm7pt, so the
interpretation above is the most parsimonious reading, not an identified effect, and PH² cannot
separate them.

---

## 7. Guideline conditioning: prompt-level and model-level

### 7.1 Prompt-level conditioning: a scoped negative with a placebo control

A local `qwen2.5:3b` agent (temperature 0.0, ten draws per arm) authored, edited or left fixed concept
banks under guideline-supplied and guideline-absent conditions; every call and every edit decision is
logged (`concepts/provenance/calls_v2.jsonl`, 53 calls; `concepts/edits_v2.jsonl`, 737 decisions).

**What the agent does.** The guideline arm retains a mean of **6.3 annotated concepts per draw**
against 0.3 for the no-guideline arm — a paired difference of **+6.0**, SD 1.49, positive in **10/10**
draws, two-sided signed-rank p = 0.00195 (the attainable floor at n = 10). The agent's output is
therefore strongly conditioned on the presence of a guideline text.

**What it does not do.** Under five guideline variants (real, none, permuted, distractor
of matched shape, criteria-only), the real guideline separates from its absence (paired per-draw
agreement p = 0.0) but **not** from an unrelated distractor guideline of identical shape
(p = 0.4). The agent responds to *some* guideline, not to its content.

**What cannot be concluded.** The confirmatory contrast (H2/RQ2) is *not identifiable*: the
preregistered comparison varies three factors jointly (guideline supplied, generation mode, seed
bank) and the unconstrained arm's committed bank is empty, so no downstream quantity exists for it.
We report the authoring effect as an authoring effect and make no claim about bank quality, model
accuracy or clinical guideline curation. A planned agent model-editing stage failed its own
pre-execution gate and executed **zero** calls, edits and test reads; no claim is derived from it.

Scope: one model, ten draws, one machine-written summary of the guideline without criterion
definitions. Nothing here licenses a claim about "clinical guidelines" in general, or about larger
models.

### 7.2 Model-level conditioning: the rule-structured head

| Contrast | Encoder | ΔAUROC [95% CI] | Verdict | Δlog-loss [95% CI] |
|---|---|---|---|---|
| `R3 − C3L` (rule vs free head, 2 vs 28 params) | ResNet-50 | −0.0046 [−0.0186, +0.0097] | **equivalent at 0.02** | +0.0023 [−0.0137, +0.0184] |
| `R3 − C3L` | DermLIP | −0.0015 [−0.0066, +0.0036] | **equivalent at 0.02** | +0.0021 [−0.0081, +0.0118] |
| `R7 − C1L` (2 vs 52 params) | ResNet-50 | +0.0044 [−0.0061, +0.0142] | **equivalent at 0.02** | +0.0008 [−0.0126, +0.0146] |
| `R7 − C1L` | DermLIP | −0.0017 [−0.0091, +0.0055] | **equivalent at 0.02** | +0.0057 [−0.0085, +0.0204] |
| `R3 − R3perm` (weights vs permuted weights) | ResNet-50 | −0.0072 [−0.0158, +0.0008] | **equivalent at 0.02** | +0.0075 [−0.0017, +0.0170] |
| `R3 − R3perm` | DermLIP | −0.0009 [−0.0059, +0.0043] | **equivalent at 0.02** | +0.0014 [−0.0078, +0.0105] |
| `R3S − C3S` (rule head on a soft bottleneck) | ResNet-50 | −0.0182 [−0.0321, −0.0045] | *inferior at 0.02* | **−0.0966 [−0.1369, −0.0519]** |
| `R3S − C3S` | DermLIP | −0.0005 [−0.0080, +0.0070] | equivalent at 0.02 | **−0.0812 [−0.1195, −0.0406]** |

Three findings, one of them negative:

1. **Parameter efficiency without accuracy loss.** A two-parameter monotone head matches the free
   28-parameter head on both encoders and the 52-parameter head on both, well inside a 0.02 margin.
   The label stage of a CBM does not need a free linear map to reach its own ceiling.
2. **A calibration repair for soft bottlenecks.** Applied to the soft K×3 bottleneck, the monotone
   head leaves AUROC unchanged under DermLIP and costs 0.018 under ResNet-50, while reducing log-loss
   by **0.081–0.097** nats. Soft bottlenecks are over-confident; a constrained one-dimensional head
   fixes much of that without a post-hoc calibration step.
3. **The weights do not matter, only the form.** The weight-permuted control is equivalent to the real
   rule in AUROC on both encoders. We therefore cannot attribute the equivalence to clinical knowledge
   encoded in the *weights*; what matters is that the concept→label map is a monotone function of a
   single weighted evidence score with two parameters. This is the same shape of result as §7.1 — the
   presence of *a* guideline-like structure helps, its content does not — and we report it as a limit
   on the claim rather than as a success.

---

## 8. Correcting the attribution audit

### 8.1 What v1.0 reported

v1.0 reported that the displayed concept ranking "does not track masked-concept model effects" —
top-1 agreement **0.025** (null 0.329, permutation p = 1.0) and mean Kendall τ **−0.5333** (null
−0.0110) — and called it "a presentational property that bounds what the trace may be used to claim".
That claim was reproduced exactly in this revision from the frozen checkpoint.

### 8.2 The defect

The frozen check (`scripts/session21_faithfulness.py:214`) defines the "mask effect" as

  `measured_j = logit(mask_j → neutral) − logit(original)`,

i.e. the change measured **after** masking. The displayed contribution is a **supporting**
contribution to the target-class logit. A concept that supports the prediction has a *negative*
`measured_j`; ranking by `measured_j` therefore ranks the *least* supporting concept first. The
comparison was between opposites — and the tell is that the two orientations agree on the top-1
concept in **0 of 80** cases.

Under the orientation the display actually answers (`logit(original) − logit(masked)`), the same frozen
checkpoint, the same 80 cases and the same display give

| Quantity | Frozen convention | Corrected orientation |
|---|---|---|
| top-1 agreement with mechanism | 0.0250 | **0.7375** |
| mean Kendall τ | −0.5333 | **+0.5333** |

![Attribution orientation and decision sufficiency](figures/fig15_attribution_orientation.png)

*Figure 15.* Left: top-1 agreement under the frozen convention, the corrected orientation, and two
reference choices — the disagreement is the reference, not the mechanism. Right: the distribution of
the smallest concept subset that preserves the predicted class, by reference; one concept suffices in
85–100% of cases.

### 8.3 Why the residual 26% is not a mystery

The two quantities are not the same function. The shipped display ranks by
`W_j·p_j + b/K` (absolute decomposition); a removal effect ranks by `W_j·(p_j − r)`. Their difference
is the per-concept constant `W_j·r_j + b/K`, which does not depend on the case. Measured on the frozen
checkpoint, that identity holds to **10⁻¹⁶**; and exact Shapley attribution over concept blocks
coincides with single-block removal attribution to **4×10⁻¹⁶** (as it must for a linear head, whose
value function is modular). Every remaining mismatch is therefore a *reference* choice, not a
mechanism failure.

Reference choice matters a great deal, and it should be reported with any attribution:

| Reference | top-1 agreement with the shipped display | mean Kendall τ |
|---|---|---|
| uniform distribution over levels | **1.000** | +1.000 |
| neutral ('typical' / 'regular' level — v1.0's convention) | 0.7375 | +0.533 |
| absence (level 0) | 0.6625 | +0.517 |
| training-mean concept distribution | 0.6000 | +0.425 |

The pattern is analytic, not accidental: when the reference is the **same for every concept** (uniform
or, exactly, a constant), the reference term `W_j·r_j` is constant across *j*, so the removal ranking
is a monotone shift of the shipped absolute ranking and agreement is perfect. Agreement falls as the
reference becomes concept-specific, which is precisely why the reference must be reported.

### 8.4 Attribution faithfulness is not decision faithfulness

A separate question is whether the *decision* can be explained by fewer concepts. Enumerating all
2³−1 concept subsets and asking which smallest subset preserves the predicted class when the others are
set to a reference:

| Reference | mean minimal sufficient set size | cases where one concept suffices | cases needing all three |
|---|---|---|---|
| neutral | 1.00 | 100% | 0% |
| uniform | 1.01 | 98.8% | 0% |
| training mean | 1.11 | 90.0% | 1.3% |
| absence | 1.18 | 85.0% | 2.5% |

And the practical question a clinician asks — *does the top concept shown to me actually determine the
call?* — has the answer: the shipped display's top-ranked concept preserves the predicted class in
**85.0%** (absence reference), **90.0%** (training mean), **92.5%** (uniform) and **92.5%** (neutral) of
the 80 cases.

**What this means for CBM auditing.** Three distinct objects are routinely conflated:

1. **Additive attribution** — "how much did concept *j* contribute?" For a linear hard CBM this is
   exactly computable and, with a declared reference, exactly faithful. Our display was *always* a
   correct decomposition; v1.0's audit compared it to a differently-signed quantity.
2. **Decision sufficiency** — "which concepts suffice to justify this prediction?" This is the object
   Teso et al. (2026) formalise, and for which their result — faithful explanations may require all
   concepts — applies. We measure it directly (above) and find that on this model and bank a single
   concept usually suffices, so their warning is architecture- and bank-size dependent.
3. **Presentational convention** — the reference against which "how much" is measured. It changes the
   ranking materially (0.60–1.00 top-1 agreement with the shipped display across four reference
   choices, §8.3) and is almost never reported.

**Recommendation.** Report the attribution *and* its reference; state whether the claim is additive
attribution or decision sufficiency; and if the display is used to say "this concept drove the
decision", verify decision sufficiency, which costs 2^K logit evaluations.

### 8.5 What survives from v1.0's faithfulness audit

Unchanged and re-verified: exact arithmetic closure of the stored trace (residuals ≤ 7.77×10⁻¹⁶
under intervention); the label head consumes only the concept tensor (input width 9); bit-identical
shared concept blocks between the C3 and C4 twins; and the access discipline of the audit (one test
feature read, zero test label reads). What does **not** survive is the interpretation of the S1
statistic as evidence of unfaithfulness.

---

## 9. Reproduction, controls, and the correction register

### 9.1 What was re-verified in this revision

| Gate | Result |
|---|---|
| Frozen pipeline re-derived on the 80-case split (C0/C1/C3) | 0.745233 / 0.700229 / 0.697178 — bit-exact against `reports/prospective_v2/results_test.csv` |
| C3 rebuilt from the exported checkpoint | AUROC 0.697178 (|Δ| = 2.7×10⁻⁷) |
| Seven-point rule reconstruction vs `seven_point_score` | 1011/1011 cases |
| Frozen S1 statistic reproduced from the checkpoint | 0.0250 / τ −0.5333 — exact, and shown to be a convention artefact (§8) |
| Label-permutation negative control | max AUROC 0.587 (R50) / 0.579 (DermLIP) over 60 null fits |
| Session-28 harness on the Session-24 folds | all 50 folds select the ledger's hyper-parameters; `BB`/`C1L` predictions reproduce to 7.7×10⁻⁴ (R50) and 2.7×10⁻¹² (DermLIP) |
| PH² provenance gate | 200 rows = 200 images, 80/80/40 diagnosis, codes ⊆ {A,T,AT,P} |
| Repository test suite on a complete checkout | **790 passed, 0 skipped, 0 failed** |

### 9.2 The delivered working tree was incomplete

On receipt, 89 tracked files were absent from the working tree — every `reports/session19_*` record,
the `paper/session23*` drafts, `docs/FINAL_COMPLETION_REPORT.md`,
`docs/LIMITATIONS_AND_DEFENCE_RISKS.md` and the root `summary*.md` files — and the test suite in that
state reported 40 failures and 9 errors, all missing-file errors. Restoring the tree
(`git checkout -- .`) yields 790 passed. No scientific artifact changed; the episode is recorded
because a "final" verification run made in that state would have failed and looked like an evidence
problem.

### 9.3 Corrections registered by this revision

Nineteen corrections are registered in `reports/session24_corrections.json` (S24-C1…C8, S27-C1…C6,
S28-C1, S29-C1…C4); the three from the powered revision that changed a reported result are:

| ID | Frozen record | Correction |
|---|---|---|
| **S24-C1** | S1: top-1 agreement 0.025, τ −0.5333, presented as presentational unfaithfulness | sign convention in the audit; corrected 0.7375 / +0.5333, residual analytic (§8) |
| **S24-C4** | "the bottleneck is statistically indistinguishable from the black-box probe on 80 cases"; premise unsupported | measured at power: +0.004 [−0.021, +0.030]; equivalent at 0.05; 0.02 margin unresolved with a stated power requirement (§6.2) |
| **S24-C2/C3** | "prefix tracks site / difficulty / era / acquisition batch"; prefix accuracy 0.821 / 0.7625 / 0.8625 with no common baseline | prefix is Derm7pt's diagnosis-coded source folder (Cramér's V 0.584; mean dominant-diagnosis share 0.479); gains are +0.050 over the class prior out-of-sample and +0.094 in-sample (§4.4) |

Also registered: S24-C5 (the 0.205 "gap to the rule" is encoder-dominated), S24-C6 (head family was
confounded with the bottleneck contrast), S24-C7 (this audit's own H-A1 prediction was wrong),
S24-C8 (incomplete working tree). Session 27 registered S27-C1…C6 (pre-filter vs analysed
inconsistency rate; the encoding as ceiling; the withdrawn annotation-noise bound; the voided
"realistic ceiling"; the `OR7` relabelling; the README digest successor). Sessions 28–29 register
S28-C1 (bit-exactness claim), S29-C1 (equivalence verdict scoped to the cohort), S29-C2 (the
concept-prediction attribution scoped to fine encodings) and S29-C3 (a decision rule that does not
fit a positive-gap claim, left as executed).

### 9.4 Reproducibility of the new evidence

```bash
# powered evaluation (two encoders, ~4 min each on 12 CPU cores, no GPU)
OMP_NUM_THREADS=4 .venv/bin/python scripts/session24_powered_eval.py --encoder r50
OMP_NUM_THREADS=4 .venv/bin/python scripts/session24_powered_eval.py --encoder dermlip
.venv/bin/python scripts/session24_analysis.py
.venv/bin/python scripts/session24_cross_encoder.py
.venv/bin/python scripts/session24_powered_eval.py --encoder r50 --permutation-control

# attribution correction and metadata audit
.venv/bin/python scripts/session25_attribution.py
.venv/bin/python scripts/session26_metadata_audit.py

# encoding ceiling (Session 27), architectural baselines (28), external cohort (29)
.venv/bin/python scripts/session27_consistency_bound.py
.venv/bin/python scripts/session28_architectural_baselines.py --encoder r50 --encoder dermlip
.venv/bin/python scripts/session28_architectural_analysis.py
.venv/bin/python scripts/session29_external_replication.py
```

Every script writes only into its own report directory; none writes into the frozen namespaces. The
DermLIP and PH² feature archives are written under `data/features/derivatives/` and are git-ignored
(the DermLIP licence is unresolved; PH² is research-use and is not redistributed).

**Bit-exactness, corrected.** Revision 2.1 described the Session-24 artifacts as bit-reproducible.
They are not, for the ResNet-50 arm: re-running the Session-24 code reproduces `BB` to 7.7×10⁻⁴ in
probability and 5×10⁻⁵ in AUROC, at three thread counts (3.19×10⁻⁴ / 4.26×10⁻⁴ / 3.20×10⁻⁴), because
`LogisticRegression` stops on a gradient tolerance and the stopping point depends on BLAS reduction
order. The DermLIP arm reproduces bit-exactly (2.7×10⁻¹²). Every contrast in this paper is two orders
of magnitude larger than that perturbation, so no verdict changes; the claim is corrected in
`PROTOCOL_DEVIATIONS_S28.md` §S28-D1 and registered as S28-C1.

---

## 10. Discussion

### 10.1 The headline result is an absence, and absences need power

That a hard concept bottleneck did not cost accuracy on this dataset is only interesting because the
design could have detected a cost of 0.036 AUROC and did not. Three things follow.

First, the widely repeated claim that CBMs are "competitive but slightly worse" is not a stable
empirical fact at small n: the same pipeline on a single 80-case draw produces −0.048, and on 534
cases with nested selection produces +0.004. Papers that report a CBM accuracy gap without an
equivalence test and a power statement are reporting a coin flip's worth of information, whichever way
it lands.

Second, the quantity that actually varies in this design is the **encoder**: a frozen
domain-pretrained model lifts every condition, including the black box, by roughly 0.09 AUROC. That
result sits between two published positions. Havasi et al. (2022) locate the constraint in concept
predictor expressiveness; Nápoles et al. (2026) locate it in annotation noise and conclude backbone
capacity is not binding. Our fixed-encoder decomposition shows both are right about different
quantities: annotation noise caps what *any* model can reach (0.958 with perfect concepts), and encoder
domain alignment determines how close a learned model gets (0.808 → 0.896 with the same concepts and
the same label stage). Neither statement substitutes for the other, and a paper that reports only one
will be read as contradicting the other.

Third, the head family, which is the subject of much architectural work, contributes within
tolerance — with one important exception. It changes *concept accuracy* substantially (0.70 → 0.59 mean
per-concept accuracy when moving from a linear to a soft bottleneck) while leaving label AUROC
unchanged. Interpretability is not measured by the label metric, and a soft bottleneck buys label
performance with concept distributions that are individually worse.

### 10.2 Guideline conditioning: text versus structure

Prompt-level conditioning fails as a *mechanism* in this study: the agent responds to the presence of
a guideline and not to its content, at 3B parameters and ten draws. Model-level conditioning — the
same published rule, imposed as a monotone two-parameter head — is *equivalent* to a free head and
better calibrated on soft bottlenecks, with the honest caveat that the weight-permuted control is
equally good. Taken together, the two results say the same thing twice: what helps is the presence of
a low-dimensional, monotone, guideline-shaped constraint; what does not demonstrably help is the
specific clinical content injected as text or as weights. A reader who wants "guidelines improve CBMs"
will not find it here; a reader who wants "a clinical scoring rule can replace a learned label head
without loss" will.

### 10.3 Attribution: exactness, faithfulness, and the object confusion

The correction in §8 is uncomfortable and worth stating plainly. The project's most striking v1.0
claim — a trace that closes arithmetically to 10⁻¹⁶ while ranking concepts in an order that is
*anti*-correlated with their effect — was produced by comparing a supporting contribution against a
post-masking change. Corrected, the display agrees with mechanism 74% of the time; the rest is a
reference choice. The general lesson is not that this audit was careless (it was), but that
"faithfulness" needs an object: additive attribution, decision sufficiency, and the reference
convention are three different claims, and a CBM paper that says "the explanation is faithful" without
naming them is making a claim about none of them.

This also calibrates Teso et al. (2026). Their theorem — faithful explanations must include all
concepts — is about decision-level explanations. On our three-concept bank, a single concept preserves
the predicted class in 85–100% of cases depending on the reference, so their warning is real but
bank-size dependent: it bites hardest exactly where CBM interpretability claims are strongest (large
banks).

### 10.4 What the LLM component contributes

The agent result is worth keeping, in its place. A placebo-controlled guideline ablation is a cheap,
general diagnostic for prompt-conditioned pipelines: if an agent cannot distinguish the real
guideline from a matched distractor, claims that its output reflects clinical knowledge are
unsupported. We suggest this control as standard practice for "LLM as curator" studies, alongside the
weight-permuted control we apply to the model-level rule.

---

## 11. Threats to validity

1. **Internal validation plus one external consistency check, not a replication test.** The powered
   estimates are repeated cross-validation over one dataset, and fold dependence is not modelled by the
   case bootstrap, so those intervals are mildly optimistic. PH² (§6.10) adds 200 cases from a different
   hospital and device, but with 40 melanomas its detection floor is 0.034 AUROC: it can expose a
   contradiction, not establish equivalence, and it differs from Derm7pt simultaneously in cohort,
   concept-set size and encoding granularity.
2. **Power at the 0.02 margin.** The design resolves 0.036 (ResNet-50) and 0.023 (DermLIP). Claims at
   0.02 are explicitly withheld; readers who need that resolution require 1,774 or 688 cases.
3. **One label, one acquisition family for the powered estimates.** No patient identifiers exist, so
   patient-level independence is unavailable. PH² annotates five of the seven concepts and no other
   public cohort annotates the checklist at all; a second fully checklist-annotated cohort does not
   exist to our knowledge, so the powered claims remain single-cohort.
4. **The encoding is a hard ceiling; the annotation is not, on this pool.** The analysed 534 cases
   contain **no** raw-criteria-inconsistent profile: 12.7% is the *pre-filter* rate on the 609-case
   pool (Nápoles et al. report 16.4% on the full released set). What binds is the three-level
   encoding, which caps any concept-only classifier at 97.38% accuracy through 14 forced errors
   (§6.8). The 0.958 `OR7` value is an AUROC of a fitted reference, not a bound, and `OR7` reaches
   90.88% accuracy against that 97.38% cap — so the oracle gap is estimation error, not annotation.
5. **Strategy-C selection.** 75 benign cases removed by a declared asymmetric rule; all magnitudes are
   specific to the filtered pool, with the unfiltered re-report retained as a sensitivity analysis.
6. **Soft bottlenecks are CPU-nondeterministic.** Mitigated by five seeds per fold and ten repeats;
   repeat-level SDs are reported.
7. **The DermLIP arm inherits an unresolved licence.** CC BY-NC-ND terms, research use only, no
   redistribution; the claim is capped at "one frozen encoder".
8. **Agent scope.** One 3B model, temperature 0, ten draws, a summary text without criterion
   definitions.
9. **The rule head assumes the published scoring form.** A wrong rule can only hurt, so equivalence is
   conservative — but the permuted-weight control shows the *weights* carry no detectable signal here,
   so the positive is about form, not content.
10. **Corrections are recorded, not rewritten.** Frozen artifacts still contain the superseded
    statements; `reports/session24_corrections.json`, this manuscript and the defence pack are the
    authoritative readings.
11. **The architectural baselines are adaptations, and the null is conditional on the feature
    space.** `CEM7` uses the published architecture and defaults on frozen features with 3-level
    concepts and no training-time interventions; it is not the authors' recipe and must not be read as
    a reproduction of their reported numbers. The nonlinear and distilled heads are implemented from
    CBM-Suite's description, not from its code. All four consume the same 128-dim projection, so the
    result is a statement about head architecture *given these features*, not about end-to-end
    training; a feature space that caps representable performance would produce the same clustering.
    The hybrid anchor (+0.0007 AUROC over the black box) argues against saturation but does not exclude
    it.
12. **PH² was obtained from a mirror.** The official distribution point returns 404; the release used
    here re-encodes BMPs as JPEG (`S29-D1`). Every condition sees the same pixels, so contrasts are
    unaffected, but the cohort's AUROC level is not the level of the original release.
13. **Reproducibility is to optimiser tolerance, not bit-exact** for the ResNet-50 arm (§9.4).

---

## 12. Ethics, licence, and responsible use

**Data.** Derm7pt is public and de-identified; no patient data were collected and no patient
identifier exists. **Models.** ResNet-50 weights are standard ImageNet parameters. The DermLIP encoder
is gated: its Hugging Face tag declares `cc-by-nc-4.0`, its model-card body `cc-by-nc-nd-4.0`, and the
gate states non-commercial academic research use under CC BY-NC-ND 4.0. The study uses the frozen
encoder for non-commercial research, redistributes neither the weights nor a trained derivative, and
keeps the newly extracted features out of version control; the release status of the tracked
DermLIP-derived artifacts from v1.0 remains **unresolved** and requires author clarification before any
public release. **LLM calls** were local; the logs contain no secrets. **No clinical use.** Nothing in
this paper supports diagnosis, triage, deployment or patient-level decision-making; "triage" names the
research question only. **Reporting integrity.** Negative and uncomfortable results are retained:
this revision includes an error in the authors' own audit and a null result for the clinical weights.

---

## 13. Conclusion

The accuracy cost of routing a dermoscopic prediction through a clinical concept layer is, on this
dataset and at a power that can resolve 0.036 AUROC, indistinguishable from zero — and the factor
that does move performance by an order of magnitude more is the encoder's domain alignment. A
two-parameter monotone head that encodes the published seven-point rule is statistically equivalent to
a free 28-parameter label head and better calibrated on a soft bottleneck, though a weight-permuted
control shows the benefit comes from the constraint's form rather than its clinical content. And the
project's own most striking faithfulness finding turned out to be a sign convention: corrected, the
display agrees with mechanism at 0.74 top-1, with the residual explained exactly by the choice of
attribution reference. Concept consistency, measured with rough-set theory, shows that the binding
ceiling on this pool is not annotation disagreement but the three-level concept encoding: 14 of 534
cases cannot be classified correctly by any concept-only function, and the true-concept reference is
a further 6.5 accuracy points below that bound. Two controls fix the scope of those statements. A
concept-embedding architecture, a nonlinear concept-to-label head and a distilled head are each
equivalent to the linear bottleneck and close at most 10% of the true-concept gap, so the shortfall is
not label-head capacity; and an external cohort whose concept encoding is far coarser shows the same
rule-head equivalence but no true-concept gap at all, so concept prediction binds only while the
encoding retains label information. Guideline-conditioned LLM curation, tested with a placebo control,
produces
authoring changes that respond to some guideline but not to its content.

The durable contributions are a measurement, a decomposition, a correction, and a control: measure the
cost with equivalence tests at declared margins; decompose encoder from head from bank; correct
audits against the orientation of the quantity they claim to compare; and placebo-control prompt
conditioning before attributing behaviour to knowledge. Two of those controls now come from outside
the original design — the published CBM architecture, and a cohort from a different hospital — and
they leave the decomposition standing while narrowing what it licenses.

---

## 14. References

1. Koh, P. W., Nguyen, T., Tang, Y. S., Mussmann, S., Pierson, E., Kim, B., Liang, P. "Concept
   Bottleneck Models." *ICML* 2020. arXiv:2007.04612.
2. Havasi, M., Parbhoo, S., Doshi-Velez, F. "Addressing Leakage in Concept Bottleneck Models."
   *NeurIPS* 2022. proceedings.neurips.cc/paper_files/paper/2022/hash/944ecf65a46feb578a43abfd5cddd960.
3. Espinosa Zarlenga, M., Barbiero, P., Ciravegna, G., Marra, G., Giannini, F., Diligenti, M., Shams,
   Z., Precioso, F., Melacci, S., Weller, A., Lió, P., Jamnik, M. "Concept Embedding Models: Beyond
   the Accuracy–Explainability Trade-Off." *NeurIPS* 2022. arXiv:2209.09056.
4. Oikarinen, T., Das, S., Nguyen, L. M., Weng, T.-W. "Label-Free Concept Bottleneck Models."
   *ICLR* 2023. arXiv:2304.06129.
5. Liu, Y., Zhang, T., Gu, S. "Hybrid Concept Bottleneck Models." *CVPR* 2025.
6. Laguna, S., Marcinkevičs, R., Vandenhirtz, M., Vogt, J. E. "Beyond Concept Bottleneck Models: How
   to Make Black Boxes Intervenable?" *NeurIPS* 2024.
7. Tapli, M., Bouniot, Q., Stammer, W., Akata, Z., Akbaş, E. "Rethinking Concept Bottleneck Models:
   From Pitfalls to Solutions." 2026. arXiv:2603.05629.
8. Teso, S., Marconato, E., Azzolin, S., Vergari, A. "When Are Concept Bottleneck Model Explanations
   Faithful and Compact?" 2026. arXiv:2610.06285.
9. Schmalwasser, L., Blunk, J., Penzel, N., Niebling, J., Denzler, J. "On the Faithfulness of
   Post-Hoc Concept Bottleneck Models." 2026. arXiv:2606.30498. doi:10.1007/978-3-032-36846-1_16.
10. Kumar, S., Ahuja, N. "Measuring the (Un)Faithfulness of Concept-Based Explanations." 2025.
    arXiv:2504.10833.
11. Nápoles, G., Grau, I., Salgueiro, Y. "Concept inconsistency in dermoscopic concept bottleneck
    models: a rough-set analysis of the Derm7pt dataset." *Scientific Reports* 16:26545, 2026.
    doi:10.1038/s41598-026-56927-2. arXiv:2604.19323. Code: github.com/gnapoles/Consistent-Derm7pt.
12. Argenziano, G., Fabbrocini, G., Carli, P., De Giorgi, V., Sammarco, E., Delfino, M.
    "Epiluminescence microscopy for the diagnosis of doubtful melanocytic skin lesions." *Archives of
    Dermatology* 134(12):1563–1570, 1998. doi:10.1001/archderm.134.12.1563.
13. Kawahara, J., Daneshvar, S., Argenziano, G., Hamarneh, G. "Seven-Point Checklist and Skin Lesion
    Classification Using Multitask Multimodal Neural Nets." *IEEE Journal of Biomedical and Health
    Informatics* 23(2):538–546, 2019. doi:10.1109/jbhi.2018.2824327.
14. Kotłowski, W., Słowiński, R. "Rule Learning with Monotonicity Constraints." *ICML* 2009.
15. Altendorf, E. E., Restificar, A. C., Dietterich, T. G. "Learning from Sparse Data by Exploiting
    Monotonicity Constraints." arXiv:1207.1364.
16. Wargnier-Dauchelle, V., Grenier, T., Durand-Dubief, F., Cotton, F., Sdika, M. "Explainable
    monotonic networks and constrained learning for interpretable classification and weakly supervised
    anomaly detection." *Pattern Recognition* 160:111186, 2025. doi:10.1016/j.patcog.2024.111186.
17. Abbas, S., Thomas, D., Soomro, N., Shafik, R., Heer, R., Adhikari, K. "Fixing a Model That Learned
    Worse Cancer Means Lower Risk: Monotonic Constraints in Bladder Cancer Recurrence Prediction."
    2026. arXiv:2610.00858.
18. Adebayo, J., Gilmer, J., Muelly, M., Goodfellow, I., Hardt, M., Kim, B. "Sanity Checks for
    Saliency Maps." *NeurIPS* 2018. arXiv:1810.03292.

*Citation status.* References 1–6, 11–13 and 18 were resolved by direct retrieval during this revision
(DOI, proceedings page, or arXiv identifier). References 7–10, 14–17 were resolved by arXiv identifier
or publisher page during the Phase-2 literature scan. Characterisations are limited to
titles/abstracts; no full-text claim is made about any cited work beyond what its abstract states.

---

## Appendix A. The frozen v1.0 findings, retained

| v1.0 element | Value | Status |
|---|---|---|
| Confirmatory contrast C3 − C0 (80 cases) | −0.0477 [−0.119, +0.0107] | reproduced; superseded as an estimate by §6.2, retained as the historical record |
| H2 / RQ2 | not identifiable | unchanged |
| H3 / RQ3 intervention endpoint | +0.2816 [+0.1622, +0.4042], n = 55 | unchanged |
| H4 / RQ4 pruning | −0.0034 [−0.0489, +0.0377]; coverage 1.000 → 0.429 | reduced to a powered estimate in §6.3 |
| H5 arithmetic closure | residuals ≤ 7.77×10⁻¹⁶ | unchanged |
| E3 encoder follow-up (3 concepts, 80 cases) | +0.104167 [+0.054167, +0.162500] concept accuracy | retained; the powered estimate across all seven concepts is +0.058 (0.759 vs 0.701), a smaller and broader-scoped effect |
| Agent authoring effect | +6.0 concepts per draw, 10/10, p = 0.00195 | unchanged |
| Agent content insensitivity | real vs distractor p = 0.4 | unchanged |
| S1 rank agreement | 0.025 / τ −0.5333 | **corrected** (§8) |
| Prefix confound | "site / era / batch" | **corrected** (§4.4) |

## Appendix B. Claim–evidence status for revision 2.2

| Claim | Evidence artifact | Status |
|---|---|---|
| No material cost of concept mediation at δ = 0.05 | `analysis_r50.json`, `analysis_dermlip.json` | established (equivalence) |
| 0.02 margin unresolved; 1,774/688 cases needed | same (`contrasts.*.power`) | established (power statement) |
| Encoder effect +0.087 to +0.109 | `cross_encoder.json` | established |
| DiD of mediation cost ≈ 0 | `cross_encoder.json` | established |
| Bank size cost ≤ 0.01 | `analysis_*.json` (H-B1) | established (equivalence at 0.02) |
| Rule head equivalent to free head | `analysis_*.json` (H-C1) | established (equivalence at 0.02) |
| Rule head improves log-loss on soft bottlenecks | `analysis_*.json` (S-3) | established (CI excludes 0) |
| Clinical weights carry no detectable signal | `analysis_*.json` (H-C3, S-7) | established as a null |
| S1 unfaithfulness was a sign artefact | `attribution_results.json` (`key_agreements`) | established (exact reproduction both ways) |
| Shapley ≡ removal for a linear head | `attribution_results.json` (`analytic`) | established (4×10⁻¹⁶) |
| Display's top-1 preserves the decision in 85–92.5% | `attribution_results.json` | established (descriptive) |
| Prefix is a diagnosis-coded folder | `metadata_audit.json` | established |
| Agent content insensitivity | frozen `reports/agent_sensitivity.md` | established at n = 10, one model |
| No leakage in the new pipeline | `permutation_control_*.json` | established (negative control) |
| Published rough-set census replicates (305/50/306/92.1%) | `consistency_bound.json` → `S27_H1_replication` | established (independent implementation) |
| Analysed pool has 0 raw-inconsistent profiles; raw ceiling 1.000 | `consistency_bound.json` → `censuses.raw` | established (exact census) |
| Three-level encoding caps accuracy at 97.38% (14 forced errors) | `consistency_bound.json` → `censuses.level3` | established (bound) |
| `OR7` is 6.5 points below that bound | `consistency_bound.json` → `S27_H4_achievable_ceiling` | established (descriptive) |
| Equivalence survives on the 491-case consistent subset | `consistency_bound.json` → `S27_H5_subset_robustness` | established (sensitivity) |
| Encoding granularity is a ceiling-setting design choice | `censuses.raw/level3/binary` | established on one dataset, one label |
| The pre-registered "realistic ceiling" is not a bound | `S27_H4_achievable_ceiling.construct_validity` | declared deviation (self-correction) |
| CEM, nonlinear and distilled heads are equivalent to the linear bottleneck | `session28_architectural_baselines/analysis_{r50,dermlip}.json` (H-D0…H-D4) | established (powered null, resolution 0.018–0.025) |
| Label-head capacity closes ≤10% of the true-concept gap | same (`h3`) | established on this cohort |
| A hybrid side channel adds ≤0.001 AUROC beyond the black box | same (X-1) | descriptive |
| PH²: rule head equivalent to the free head | `session29_external_replication/ph2_replication.json` | consistency check (n = 200, 40 positives) |
| PH²: hard bottleneck costs 0.026 AUROC | same (`contrasts.C1L5_minus_BB`) | consistency check, interval excludes zero |
| PH²: no true-concept gap; five-concept ceiling 93.50% | same (`contrasts.OR5_minus_C1L5`, `census`) | descriptive; cohort, encoding and bank size confounded |
| Session-24 R50 artifacts are reproducible to 3e-4, not bit-exact | `PROTOCOL_DEVIATIONS_S28.md` §S28-D1 | established (correction S28-C1) |
