# Viva preparation guide

**Project:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Candidate:** Aminul
**Purpose:** understand the project well enough to answer unexpected questions, not to memorise
a script.

---

## How to use this guide

1. Read **Part 1** first: it gives the three answers you will use most.
2. Read **Part 2** until every term is explainable in one sentence without jargon.
3. Read **Parts 3–6** with the manuscript open. Each answer names the section or artifact that
   supports it.
4. Rehearse **Part 7** aloud. These are the questions that test validity, not recall.
5. Use **Part 10** as a one-page card on the day.

A useful rule for the viva: **answer the question that was asked, give the number, name the
limit, then stop.** Most defence answers fail by over-claiming, not by being short.

---

# Part 1 — The three answers to have ready

## 1.1 The 30-second answer

> "I built and preregistered a concept-bottleneck pipeline for dermoscopic melanoma triage and
> tested whether a language-model agent, guided by the clinical seven-point checklist, produces a
> better concept bank. The answer is no: the central comparison is not identifiable, the edited
> bank is not distinguishable from a black-box probe, and the agent responds to the presence of a
> guideline rather than its content. Three scoped findings survived: a domain-pretrained encoder
> improves concept accuracy by about 0.10, corrective concept interventions beat matched decoys by
> 0.28 log-loss, and pruning seven concepts to three costs almost nothing in AUROC but a lot in
> coverage. The main contribution is the rigorous negative result and the audit method."

## 1.2 The 2-minute answer

> "Concept bottleneck models are attractive because the explanation is part of the model:
> predict concepts, then predict the label from the concepts. In dermoscopy the concepts are
> already clinical — the seven-point checklist — so the design question is whether the concept
> bank can be improved by letting an LLM agent edit it under the guideline.
>
> I built a frozen pipeline: a ResNet-50 encoder, a PCA fitted on training data only, one concept
> head per concept, and a label head that consumes only the concept vector. I preregistered seven
> bank conditions, ten seeds, the endpoints, and the decision rules. The agent was a local
> qwen2.5:3b model; every call and edit was logged.
>
> The headline is negative. The key contrast, C3 versus C2, changes three things at once and C2's
> committed bank is empty, so H2 is not identifiable — not 'no effect'. Classification is also
> not distinguished from a black-box probe: C3 is 0.6972 AUROC, C0 is 0.7452, difference −0.0477
> with a confidence interval that includes zero. Bank composition does not explain the shortfall:
> the best-subset ceiling is +0.0336, below the resolvable margin of 0.0798. And every learned
> bottleneck trails the dataset's own seven-point rule by about 0.205 AUROC.
>
> Three findings survived. A frozen DermLIP encoder improved per-concept accuracy by +0.104
> against a bit-exact ResNet-50 control. Corrective concept interventions beat matched decoys by
> +0.2816 under an exact null, so the concepts carry label-relevant signal. And pruning seven
> concepts to three changed AUROC by −0.0034, though it cost coverage and the pruning decisions
> are fragile.
>
> Finally, the faithfulness audit found that the trace is arithmetically exact — residuals below
> 10⁻¹⁵ — but the displayed concept ranking does not track the model's masked-concept effects,
> top-1 agreement 0.025. That is a caution for how CBM explanations are read.
>
> So the contribution is a preregistered negative result, three scoped positives, and an audit
> method that keeps the evidence honest."

## 1.3 The one-sentence answer if the panel is impatient

> "Guideline-conditioned agent editing did not improve the concept bottleneck, but the study
> establishes that rigorously and shows where the real limit is: concept prediction and
> representation, not bank composition."

---

# Part 2 — Fundamentals you must be able to explain

## 2.1 Concept bottleneck model (CBM)

A CBM is a model with two stages:

1. **Concept predictor** `c(x)`: maps the image to human-defined concepts.
2. **Label predictor** `g(c)`: maps the concept vector to the target label.

The label is therefore a function of the concepts, not of the raw image. In this project the
concepts are the seven dermoscopic criteria, each with three ordered levels (0, 1, 2). The label
head sees a `K × 3` vector of concept probabilities, never the image features. That is verified
both by the input dimension and behaviourally: the logits are exactly reproducible from the
concept distribution alone.

**Why it matters:** the explanation is not post-hoc. If the concept layer is wrong or
uninformative, the explanation is wrong even if the label is right.

## 2.2 Soft vs hard bottleneck

- A **hard** bottleneck passes a discrete concept value (e.g. "streaks = 2") to the label head.
- A **soft** bottleneck passes a probability distribution over the three levels and lets the
  label head use uncertainty.

This study uses a soft bottleneck for the linear conditions: multinomial logistic regression per
concept, then a logistic label head on the concatenated distributions. The neural conditions use a
`K × 3` softmax bottleneck.

**Hard-bottleneck ceiling:** if two cases have identical concept profiles but different labels, a
hard bottleneck cannot distinguish them. On the raw Derm7pt profiles, 28 of 220 profiles are
inconsistent on the primary pool, giving a ceiling of 0.9294. Strategy C removes the inconsistent
benign profiles, which is why the study's concept metrics are defined on the filtered set.

## 2.3 The seven-point checklist

A published dermoscopic rule (Argenziano et al., 1998) with seven criteria: pigment network,
streaks, pigmentation, regression structures, dots and globules, blue-whitish veil, and vascular
structures. Derm7pt annotates each criterion on a three-level scale and also provides a
`seven_point_score`. The score's AUROC on the test split is 0.9443 — the dataset's own annotation
rule, not a learned model.

**Important distinction:** a **criterion** is a guideline item; a **concept** is a model input
with a definition and levels. The study enforces a one-to-one mapping, which is why coverage is
identically bank size / 7.

## 2.4 AUROC

AUROC is the probability that a randomly chosen positive case is ranked above a randomly chosen
negative case. 0.5 is chance; 1.0 is perfect. It is threshold-free, which is why it is used for
classification comparisons. It does **not** measure calibration, clinical utility, or the cost of
false positives and false negatives.

## 2.5 Bootstrap confidence interval

Resample the 80 test cases with replacement 2,000 times, recompute the statistic each time, and
take the 2.5th and 97.5th percentiles. It makes no normality assumption. It is not a Bayesian
credible interval and it does not create information: with 80 cases, the interval is wide.

## 2.6 p-value

The probability of observing data at least as extreme as the data, **if the null hypothesis were
true**. It is not the probability that the null is true, nor the probability that the result will
replicate. In this project, p = 1e-12 is a **recorded floor marker** for the bootstrap, not a
measured probability; the smallest non-zero value a 2,000-resample bootstrap can resolve is
0.001.

## 2.7 Non-inferiority, equivalence, and "not distinguished"

- **Non-inferiority:** the new method is not worse than the comparator by more than a prespecified
  margin. It is a one-sided test.
- **Equivalence:** the confidence interval lies entirely inside ±margin.
- **Not distinguished:** the interval includes zero, but is too wide to rule out a meaningful
  difference.

These are different. Failing to demonstrate non-inferiority is **not** evidence of inferiority.
The manuscript keeps the three apart. H1 is "not testable" because the margin was withdrawn; H4 is
"confirmed as a reduction" but not as equivalence.

## 2.8 Minimum detectable effect (MDE)

The smallest effect a study of a given size and variance can detect with a given power. For H3's
primary C3 endpoint, the MDE is 0.1696, above the preregistered practical threshold of 0.05. So
the effect is statistically distinguishable from zero but not shown to be practically large.

## 2.9 Multiplicity and Holm correction

Testing 30 secondary comparisons inflates the chance of a false positive. Holm is a step-down
procedure: sort p-values, compare the smallest to α/30, the next to α/29, and stop at the first
failure. In the final committed execution, 9 of 30 are significant; the original run and earlier
executions left 10, the difference confined to the run-dependent `C1_nn` condition.

## 2.10 Preregistration

A protocol written and frozen **before** the confirmatory test: hypotheses, conditions, endpoints,
decision rules, and analysis code. It prevents the analyst from changing the question after seeing
the answer. This study's protocol is `configs/preregistration_v2.md`, with amendments A13–A16.
Where the protocol could not deliver (H1's margin, H2's confounded contrast, RQ5's undefined
manual audit), the manuscript reports the limitation instead of redefining success.

## 2.11 Confounding and identifiability

A contrast is **identifiable** if the design can attribute the difference to one factor. C3 vs C2
varies three factors jointly: whether a guideline was supplied, the generation mode (edit vs
author), and the seed bank. Even with unlimited data, the contrast cannot separate them. The
second problem is that C2's committed bank is empty, so there is no downstream quantity to
compare. Hence "not identifiable", not "no effect".

## 2.12 Faithfulness

In explainable AI, faithfulness means the explanation reflects the model's actual computation.
This study distinguishes:

- **Mechanistic faithfulness:** the stored trace closes arithmetically under interventions, the
  label head consumes only the concepts, and the displayed values reconstruct the displayed risk.
- **Human plausibility:** whether a clinician finds the explanation convincing. This study does
  **not** measure it; no human study was run.

"Faithfulness" in the manuscript always means the mechanistic sense.

## 2.13 Coverage and redundancy

- **Coverage:** fraction of the seven guideline criteria represented in the bank. Because the
  study enforces one concept per criterion, coverage = bank size / 7. It is a vocabulary
  completeness measure, not a quality measure.
- **Redundancy:** mean absolute pairwise correlation between concept predictions. Higher means
  concepts carry overlapping information. It does not establish that two concepts are clinically
  interchangeable.

## 2.14 Oracle and annotation ceiling

An **oracle** model is trained on ground-truth concepts at test time. It is not deployable — it
uses annotations — but it bounds what a perfect concept layer could achieve. The oracle all-seven
AUROC is 0.9416; the dataset rule is 0.9443; the learned bottlenecks are around 0.70–0.74. The gap
is the cost of predicting concepts from images.

## 2.15 Seeds and run-to-run variance

The linear conditions are deterministic given the data and hyperparameters. The neural conditions
are trained with stochastic optimisation and are not thread-deterministic on CPU. `C1_nn` has been
observed at 0.7391, 0.7346, and 0.7368 across runs. The manuscript quotes the range and discloses
the variance rather than picking a favourable value. The seed-level test (10 seeds) measures
training-procedure stability, not generalisation to new lesions.

---

# Part 3 — The research, question by question

## 3.1 Why did you choose this problem?

Because concept bottlenecks are sold as explainable by construction, but their explanation is only
as good as the concept bank, and the bank is usually hand-designed. LLMs make automated curation
possible, and clinical guidelines are an obvious source of domain constraint. Nobody had tested
guideline-conditioned agent curation under preregistration with a faithfulness audit. That is a
well-defined gap with a real failure mode: an agent can produce a plausible-looking bank that is
worse than the fixed checklist.

## 3.2 What exactly is the research gap?

In the literature scan, no prior work conditions an LLM agent's concept-bank editing on an
explicit guideline text while auditing the resulting CBM's decision trace under preregistration.
This is a "not found in the scan" claim, not a systematic-review claim. The scan and exact-
identifier verification are in `reports/novelty_search.md` and `reports/citation_verification.json`.

## 3.3 What are the hypotheses?

| ID | Hypothesis | Verdict |
|---|---|---|
| H1 | CBM is non-inferior to the black box within a predefined margin | Not testable (margin withdrawn) |
| H2 | Guideline agent editing improves concepts or coverage without material redundancy cost | Not identifiable |
| H3 | Ground-truth concept corrections improve prediction more than matched decoys | Confirmed |
| H4 | Validation-driven pruning preserves performance within tolerance | Confirmed as reduction |
| H5 | Every displayed concept/criterion/contribution traces to a stored output | Inconclusive |

## 3.4 What are the research questions?

| ID | Question | Verdict |
|---|---|---|
| RQ1 | Can the edited bank approach black-box AUROC? | Inconclusive (precision) |
| RQ2 | Does the edited bank beat fixed and unconstrained banks? | Not identifiable |
| RQ3 | Do concept corrections improve prediction? | Confirmed |
| RQ4 | Does pruning reduce concepts without material loss? | Confirmed as reduction |
| RQ5 | Is the trace reproducible and faithful? | Not confirmed (manual half undefined) |

## 3.5 What is the study design in one paragraph?

A frozen ResNet-50 encodes each image; a 128-component PCA fitted on training data only yields the
representation. Seven bank conditions are evaluated: C0 black-box probe, C1 fixed seven-concept
checklist, C2 unconstrained agent-authored bank, C3 guideline-conditioned agent-edited bank, C4
unedited twin of C3, X1 edit arm without guideline, X2 author arm with guideline. Concept heads
and label heads are fitted with identical budgets; the test split is read once after the freeze.
The primary test set is 80 cases (23 melanoma), with 374 training and 80 validation cases. All
endpoints and decision rules were preregistered.

## 3.6 Why these seven conditions?

They isolate the factors the proposal named: guideline presence, generation mode (author vs edit),
and pruning. C1 is the hand-written comparator. C0 is the black-box comparator. C2 is the
unconstrained-agent comparator. C3 is the treatment. C4 is the unedited twin, so C3 vs C4
isolates pruning. X1 and X2 are the single-factor attribution arms. The design is not a full
factorial, and that is exactly why H2 is not identifiable.

## 3.7 Why is C2 empty, and is that a bug?

C2's agent authored 69 concepts across draws, but 66 had no annotated counterpart in Derm7pt's
seven-column vocabulary, so they cannot be supervised. The 3 that resolved all failed the
predeclared R2 pruning rule. The committed bank is therefore empty. The pipeline reports the
condition as **unevaluable** and uses no substitute bank. This is a finding about the mismatch
between open-ended LLM vocabulary and a narrow annotated dataset, not a crash. An earlier defect
that silently substituted the full seven-concept bank was found and fixed before the prospective
run; it is regression-tested.

## 3.8 Why Derm7pt?

It is public, de-identified, and has seven-point-checklist concept annotations that align with the
clinical guideline, plus a `seven_point_score` for the rule baseline. It is small, which is a
limitation, but it is the right dataset for a first controlled test. The study does not claim
generalisation beyond it.

## 3.9 What is the intervention exactly?

For H3/RQ3, the audit takes a case, finds a concept the model predicted incorrectly, and replaces
its predicted distribution with the ground-truth one-hot. The comparator is a **matched decoy**:
the same number of interventions, applied to a concept selected uniformly from the eligible set in
both arms. The outcome is the improvement in target-class log-loss. The null is exactly zero if
the label head ignores the concept vector. This is a strong, exchangeable control.

## 3.10 What is the encoder follow-up (E3)?

A separate preregistered experiment comparing a frozen domain-pretrained DermLIP ViT-B/16 against
a fresh ResNet-50 control through the identical pipeline. The primary endpoint is mean per-concept
level accuracy on the three-concept bank. The rule: 95% CI low above zero and point estimate at
least +0.05. Result: +0.104167, CI [+0.054167, +0.162500], supported. The ResNet-50 control
reproduces the shipped representation bit-exactly, so the comparison isolates the encoder.

## 3.11 What is the faithfulness audit?

A read-only instrumentation of the frozen linear checkpoints and the stored trace:

- **P1 — arithmetic closure:** the stored logit decomposition closes under intervention, masking,
  and the correction counterfactual.
- **P2 — display sufficiency:** reconstruct the displayed risk from the displayed concept blocks.
- **S1 — rank agreement:** compare the displayed concept ordering with the ordering induced by
  masked-concept model effects.
- **S2 — necessity:** verify the label head consumes the concept tensor only; permutation and
  all-neutral controls.
- **S3 — C4 twin:** separate shared-concept effects from pruned-block effects.

Access counters: 1 test feature read, 0 test label reads, 0 test concept reads.

---

# Part 4 — Technical implementation questions

## 4.1 What are the main components?

| Component | File | Role |
|---|---|---|
| Data loading, splits, encoding | `src/concept_cbm/data.py` | Derm7pt rows, official splits, level encoding, exclusion manifests |
| Feature extraction | `src/concept_cbm/features.py` | Frozen ResNet-50, PCA, cache |
| Agent | `src/concept_cbm/agent.py` | Guideline ingestion, authoring, editing, validation, pruning, logging |
| Models | `src/concept_cbm/models.py` | Linear and neural bottlenecks, logistic heads |
| Metrics | `src/concept_cbm/metrics.py` | AUROC, bootstrap, paired differences, p-floor |
| Experiments | `src/concept_cbm/experiments.py` | Fit/evaluate conditions, checkpoints |
| Confirmatory evaluation | `src/concept_cbm/confirmatory.py` | Prospective bundle, comparisons |
| Faithfulness | `src/concept_cbm/faithfulness.py` | P1/P2/S1–S3 audit |
| Adjudication | `src/concept_cbm/adjudication.py` | Verdicts, Holm, decision rules |
| Reporting | `src/concept_cbm/report.py` | Tables and trace reports |

## 4.2 Why PCA?

The frozen ResNet-50 produces 2,048-dimensional features; the dataset has 374 training cases. A
128-component PCA fitted on training data only reduces dimensionality and variance while keeping
the pipeline identical across conditions. It is shared across all conditions by assertion, so a
difference between conditions cannot come from a different projection.

## 4.3 Why logistic regression heads?

They are deterministic, interpretable, and stable at this sample size. Each concept gets a
multinomial logistic head over three levels; the label head is logistic on the concatenated
concept distributions. Hyperparameters (`C` grid) are tuned on validation only, with identical
budgets across conditions.

## 4.4 How do you know the label head does not see the image?

Two checks. Dimensionally, `head.coef_.shape[1] == K*3`, not 2,048. Behaviourally, the logits are
exactly reproducible from the concept distribution alone. The test
`test_neural_logits_are_a_function_of_the_concept_distribution` is the operational form of "no
bypass". C0 is the only declared feature-to-label path, and that is its purpose.

## 4.5 How do you prevent test-set leakage?

- PCA and heads are fitted on training data only.
- Hyperparameters and seeds are selected on validation only.
- The test split selects no concept, no threshold, and no model.
- E3 has a freeze file written before the single test read.
- The official test split was executed repeatedly during debugging and is therefore
  reporting-only; it is never used for selection.
- The faithfulness audit has access counters and reads zero test labels.

## 4.6 How do you handle missing concept annotations?

There are none: 0 missing cells across 7 concepts × 1,011 cases. `assert_no_missing_concepts`
raises before encoding rather than defaulting to level 0. The guard is tested against `NaN`,
`None`, the string `"nan"`, empty string, and pandas string dtype.

## 4.7 How is the agent constrained?

The agent is a local `qwen2.5:3b` at temperature 0.0. It may accept, revise, reject, or propose
concepts. Every decision is validated against the schema, logged with prompt hash and model
identity, and subject to deterministic pruning rules. Pruning is **not** delegated to the LLM.
The v2 log has 53 calls and 737 decisions, with 3 recorded validation failures and retries. The
provenance audit passes eight structural checks.

## 4.8 Why is the agent non-deterministic at temperature 0?

Because the backend (Ollama) can vary in batching and numerics even at zero temperature. The study
records the backend noise instead of hiding it. The frozen banks anchor the reported run to one
execution history, and the sensitivity diagnostic re-runs the agent under five guideline variants.

## 4.9 What are the concept-bank pruning rules?

Predeclared deterministic rules R1/R2/R3 applied to train/validation statistics: remove concepts
that do not resolve onto an annotated column, remove concepts below the validation-gain threshold,
and remove duplicates above a correlation threshold. The bank used by the prospective run is
`concepts/versions/bank_v3_prospective.json`; its id is asserted by the evidence package. The
pruning threshold is fragile: its bootstrap SD is about 0.0575, roughly six times the 0.01
threshold, and 5 of 7 decisions flip under validation resampling. That is disclosed, not hidden.

## 4.10 What is the difference between the frozen adjudication and the corrected reading?

The frozen bundle (`reports/adjudication_v2/`) is authoritative for what was executed and is
preserved byte-identically. It contains two defects: a false redundancy comparison (R1) and a
composition artifact reported as a paired concept-accuracy difference (R2). The manuscript
presents the corrected reading and records the defect; the frozen bytes are not rewritten. This is
a provenance choice: rewriting the record would destroy the evidence that the correction was
needed.

## 4.11 What was the R2 correction?

The recorded 0.0714 "agent worse on concept accuracy" is not a paired difference. On the three
concepts the C1 and C3 banks share, the fitted heads are identical and the paired difference is
exactly 0.0 (se 0.0, CI [0, 0], p 1.0; bit-identical predictions on 80 cases). The 0.0714 is the
difference between C1's seven-concept macro (0.7464) and C3's three-concept macro (0.6750), and
identically `(4/7)(0.8000 − 0.6750)`. The removed set's mean accuracy (0.8000) exceeds the
retained set's (0.6750), so the macro drop follows mechanically from composition. The manuscript
says this precisely; the historical "worse by 0.0714" reading is withdrawn as written.

## 4.12 What was the R1 correction?

The frozen bundle said the guideline bank's redundancy (0.1338) was "below" the full bank's
(0.1095). It is above. The corrected reading is that the guideline bank is more redundant than
both the unconstrained bank (0.0334) and the complete checklist (0.1095). The frozen artifact
preserves the false clause; the generator and the manuscript carry the correction.

## 4.13 How do you know the trace is the same model?

The faithfulness audit refits the bottleneck from the stored checkpoints and reproduces every
stored probability, logit, level, confidence, contribution, and correction value to a maximum
absolute difference of 8.88×10⁻¹⁶, tolerance 10⁻¹². So the audit measures the same model the
shipped traces describe.

## 4.14 What does "exact arithmetic closure" mean?

For every stored label-logit decomposition, applying the stated concept intervention and recomputing
the logit gives the stored value. Across 640 closure pairs the maximum residual is 6.66×10⁻¹⁶;
across 240 mask-to-neutral pairs, 7.77×10⁻¹⁶; across 80 correction counterfactuals, 5.55×10⁻¹⁶.
All are below 10⁻¹². This proves internal consistency, not human plausibility.

## 4.15 Why is the displayed rank not faithful?

The displayed ordering uses each concept's contribution under the model's intercept convention and
a neutral reference. Masked-concept effects use a different intervention. These move ranks
differently. Top-1 agreement is 0.025, with mean Kendall τ −0.533, against a null of 0.329 and
−0.011. This is labelled a **presentational property**, not a mechanism violation: the trace is
arithmetically exact, but it should not be read as a causal importance ranking.

---

# Part 5 — Statistics questions

## 5.1 Why was the H1 margin withdrawn?

The 80-case split cannot attain a 0.02 margin: prospective sizing requires about 1,354 cases for
80% power against the observed difference. At a 0.02 margin, the observed −0.0477 is already
outside the margin, so non-inferiority is refuted by the point estimate. At a 0.05 margin, the
interval includes the margin, so non-inferiority is not demonstrated. Either way, a non-inferiority
claim is not available. "Not tested, never met, never failed" is the precise status.

## 5.2 If the result is negative, why not just say the CBM is worse?

Because "not distinguished" is not "worse". The C3−C0 interval is [−0.119, +0.0107]. It includes
zero and is too wide to rule out a meaningful difference in either direction. The correct claim is
that the study cannot distinguish them at this sample size. The one comparison where the CBM is
clearly worse is against the dataset's own rule (0.205 AUROC), which does not depend on this
study's precision.

## 5.3 Why is the confidence interval so wide?

Eighty test cases, 23 positive. AUROC differences on that sample have a standard error around
0.03, so a 95% interval is roughly ±0.06–0.07. That is the resolution the dataset offers. The
manuscript reports it and does not make equivalence claims.

## 5.4 Is the p-value 1e-12 real?

No. It is a floor marker. The bootstrap with 2,000 resamples cannot resolve a non-zero p below
0.001. The manuscript labels 1e-12 as a floor and does not treat it as a measured probability.

## 5.5 Why Holm and not Bonferroni?

Holm is uniformly more powerful than Bonferroni and still controls the family-wise error rate. It
is the preregistered procedure for the 30-test H3 secondary family.

## 5.6 Why is the H3 effect significant if the bank is bad?

Because the bank's concepts can carry label-relevant signal even if they are not the best possible
bank. H3 tests whether the label head responds to the concept vector in the direction correctness
requires. It does. That is a statement about mechanism, not about the quality of the bank or its
clinical value.

## 5.7 Is the H3 decoy fair?

Yes. Both arms apply exactly one intervention, with uniform selection over the eligible concept
set, and the intervention is count-matched. The null is exactly zero if the head ignores the
concept vector. The contrast is not "correct concept vs no intervention"; it is "correct concept
vs a randomly selected concept", which controls for the act of intervening.

## 5.8 Why is H3's practical threshold not met?

The preregistered minimum important effect is 0.05 log-loss. The minimum detectable effect at
n=55 is 0.1696 for C3, so the study cannot resolve an effect as small as 0.05. Only 1 of 10
conditions resolves it. The confirmation is for existence and direction, not magnitude.

## 5.9 What is the S-f correction?

The shipped prefix-grouped sensitivity artifact had a misaligned pairing; its −0.0304 was
reproduced but mis-paired. The aligned recompute is +0.0228 [−0.0081, +0.0546] on the same folds,
with identical pooled AUROCs. Both span zero, so the conclusion "S-f does not resolve C3 vs C0"
survives; the stability prose is withdrawn.

## 5.10 Why cluster the sensitivity analysis?

There are no patient identifiers, but directory prefixes group cases by acquisition/site. The
prefix-cluster bootstrap is the closest available proxy for lesion grouping. It is reported as
sensitivity only, never as a primary result. The H3 cluster interval is [0.160, 0.409], which
still excludes zero.

## 5.11 What would make the result stronger?

A larger test set (hundreds to ~1,354 cases), a factorial design that separates guideline,
generation mode, and seed bank, a stronger agent, and a human plausibility study. The first two
would change what is identifiable; the third would change the scope; the fourth would change what
"faithful" can mean.

---

# Part 6 — Interpreting the results

## 6.1 Why is the central premise "not supported" rather than "false"?

Because a hypothesis test can fail for two reasons: the effect is absent, or the design cannot
detect it. H2 fails for the second reason: the contrast is confounded and the comparator is empty.
The correct statement is "not supported by this design", not "proven false". The study does show
that the agent's authoring behaviour changes with the guideline, and that the resulting bank is
not better than the fixed bank on the measured dimensions.

## 6.2 What is the single most robust finding?

The gap between every learned bottleneck and the dataset's own seven-point rule: about 0.205
AUROC (0.9443 vs 0.70–0.74). This does not depend on the study's interval width and has survived
every audit and correction. It says the shortfall is in concept prediction and representation, not
in bank composition.

## 6.3 Why is bank composition ruled out?

A best-subset analysis over the seven-concept pool bounds the improvement from any bank composition
at +0.0336 AUROC, below the resolvable margin of 0.0798 at this test size. So changing which
concepts are in the bank cannot explain the shortfall. The 127-subset enumeration was not
executed; the bound is the recorded analysis.

## 6.4 Why does the encoder follow-up matter?

It shows the representation limit is at least partly a pretraining-domain limit. A frozen
domain-pretrained encoder improves concept accuracy by +0.104 against a bit-exact control. This is
one encoder, one dataset, no fine-tuning — a scoped finding, not a general claim.

## 6.5 Why does pruning "confirm" H4 if it is not equivalence?

H4's verdict is "confirmed" for the **reduction** in concept count and the absence of a detected
accuracy loss. It is not an equivalence verdict: the interval [−0.0489, +0.0377] is wider than the
0.02 resolution floor. The manuscript says "confirmed as a reduction, not as equivalence". The
coverage cost (1.000 → 0.429) is real.

## 6.6 Why is coverage not a quality measure?

Because the study enforces a one-to-one concept–criterion mapping, coverage is identically bank
size / 7. A three-concept bank covers 3/7 by construction. It measures vocabulary completeness,
not whether the concepts are correct, predictive, or clinically valid. The only coverage
comparison that holds size apart is the distinct-bank C2_unpruned (2/7) vs C3 (3/7).

## 6.7 Why is redundancy higher for the guideline bank?

C3's mean absolute redundancy is 0.1338, above C1's 0.1095 and C2_unpruned's 0.0334. The
guideline bank is smaller and its three concepts are more correlated. The corrected reading is
that it is more redundant than both comparators, not less. This does not change the H2 verdict,
which rests on identifiability and the empty C2 bank.

## 6.8 What does the faithfulness audit add?

It separates two properties that are often conflated: **internal consistency** and **explanatory
usefulness**. The trace is internally exact (residuals below 10⁻¹⁵), but the displayed ranking
does not track masked-concept effects (top-1 0.025). A self-consistent explanation can still
mislead about why the model decided. That is a methodological contribution.

## 6.9 What is the practical takeaway for a clinician?

None, and the study does not offer one. It is a research study on a public dataset, not a clinical
validation. The practical takeaway for researchers is that concept-bank curation by a small LLM
under a guideline is not a free improvement, and that explanation traces need behavioural audits,
not just arithmetic checks.

## 6.10 What is the practical takeaway for an ML engineer?

Three things: (1) preregister the contrast and check identifiability before running; (2) an empty
or unevaluable condition is a result, not a bug to paper over; (3) a trace that closes
arithmetically can still rank concepts misleadingly, so audit the display against model behaviour.

---

# Part 7 — Critical and hostile questions

## 7.1 "A negative result is not a contribution. Why should this pass?"

The contribution is not "we tried and failed". It is a **preregistered, auditable negative result**
on a question the literature assumes is positive, plus three scoped findings and a reusable audit
method. The study shows that guideline-conditioned agent curation does not improve the bank at
this scale, that the agent responds to the presence of a guideline rather than its content, and
that trace consistency does not imply explanatory faithfulness. Those are claims the field can
build on, and they are backed by frozen artifacts and independent re-derivation.

## 7.2 "Isn't your agent just too weak? GPT-4 would do better."

Possibly. The study is explicitly scoped to a local 3-billion-parameter model. A stronger agent is
future work. The point is not that no agent can help; it is that the widely assumed benefit does
not appear under a controlled test at this scale, and that the evaluation machinery can detect it
if it does. I do not generalise beyond the tested model.

## 7.3 "Why didn't you use GPT-4 or a hosted API?"

Cost, reproducibility, and data governance. A local model allows hundreds of calls with full
logging and no external data transfer. A hosted model would introduce version drift and cost. The
trade-off is stated as a limitation, not hidden.

## 7.4 "C2's bank is empty. Isn't that a bug in your pipeline?"

No. The agent authored 69 concepts; 66 had no annotated counterpart in Derm7pt's seven-column
vocabulary, and the 3 that resolved failed the predeclared pruning rule. The pipeline reports the
condition as unevaluable and uses no substitute. An earlier defect that substituted the full bank
was found and fixed before the prospective run, and it is regression-tested. The empty bank is a
finding about vocabulary mismatch.

## 7.5 "Did you tune anything on the test set?"

No. PCA and heads are fitted on training data; hyperparameters and seeds are selected on
validation; the test split selects nothing. E3 has a freeze file written before the single test
read. The official test split was read repeatedly during debugging and is therefore reporting-only,
never used for selection.

## 7.6 "Eighty test cases is far too small."

Yes, for precision. That is why the study makes no equivalence or non-inferiority claim and
reports wide intervals. The robust negative finding — the 0.205 AUROC gap to the rule — does not
depend on the interval width. The H1 margin was withdrawn precisely because the sample cannot
support it.

## 7.7 "Why should I believe the 0.205 gap if the sample is small?"

Because it is a point-estimate gap of about 0.2 AUROC, roughly three times the width of the
confidence intervals in the study, and it has survived every audit and correction. It is also
consistent with the oracle ceiling: even perfect concepts reach only 0.9416, and the learned
bottlenecks are around 0.70. The gap is not a marginal difference.

## 7.8 "Your H3 effect is significant but not practical. Isn't that a contradiction?"

No. Statistical significance and practical significance are different. H3 shows the mechanism
exists and the direction is right; the MDE is too large to resolve the preregistered 0.05
threshold. The manuscript says exactly that: confirmation of mechanism, not magnitude.

## 7.9 "Why is the trace 'unfaithful' if the arithmetic is exact?"

Because arithmetic closure is necessary but not sufficient. The displayed ranking uses a different
intervention from the masked-effect ranking, so it can be internally consistent and still
misleading about which concept mattered. That is the finding: exactness and explanatory usefulness
are different properties.

## 7.10 "Isn't the rank disagreement just a definitional artifact?"

It is a presentational property, and I label it as such. The intercept convention and the neutral
reference move ranks. But that is exactly why the trace should not be read as a causal importance
ranking. The audit measures what the display actually does, not what it was intended to do.

## 7.11 "Why did you change the redundancy and concept-accuracy conclusions? Did you massage the results?"

The changes came from an independent audit and are recorded, not hidden. The frozen artifact said
C3's redundancy was below C1's; it is 0.1338 vs 0.1095, so it is above. The 0.0714 concept-accuracy
difference is a composition fact: on shared concepts the paired difference is exactly 0.0 and the
predictions are bit-identical. The manuscript reports the corrected reading and preserves the
frozen bytes. No number, interval, or verdict was changed to make the result look better; if
anything, the corrections make the negative result sharper.

## 7.12 "What is your novelty relative to ConceptCLIP, CBVLM, or MedCBR?"

Those works automate concept discovery with vision–language models. This study asks a different
question: whether a **clinical guideline** should constrain an LLM agent's **bank editing**, and
whether the resulting trace is faithful, under preregistration. The novelty is the controlled
intervention and the audit, not a new architecture. I do not claim to outperform those methods.

## 7.13 "Is this clinically meaningful?"

Not yet. It is a research study on a public, de-identified dataset, with no clinical validation,
no deployment, and no patient-level analysis. "Triage" names the research question. The clinical
value would require a prospective study, a larger sample, and a human plausibility evaluation.

## 7.14 "Why no human evaluation of the explanations?"

It was out of scope and is listed as a limitation. A human study would be the right way to test
plausibility, but it would not substitute for the mechanistic audit. The two measure different
things, and the manuscript is explicit that "faithfulness" here means mechanistic consistency.

## 7.15 "What would change your conclusion?"

A larger, identifiable factorial experiment with a non-empty unconstrained arm and a stronger
agent. If guideline conditioning improved concept quality or coverage under that design, the
negative conclusion would be scoped to this pipeline. A human study could change the explanation
conclusion, but not the classification result.

## 7.16 "What is the biggest weakness of the study?"

The sample size and the identifiability of the primary contrast. The study is honest about both.
The biggest strength is that the negative result is not a post-hoc story: the rules were frozen,
the evidence is reproducible, and the corrections are recorded.

## 7.17 "Why should we trust the code?"

Because the evidence chain is independently re-derived, the verifiers are read-only, the full test
suite reports 788 passed and 2 skipped by design, with zero failures, and the frozen artifacts are byte-identical. The audit records what could
go wrong: `C1_nn` run variance, the `ENV-OPENCLIP` lock delta, and nine analyses that were never
executed. Trust is not requested; it is demonstrated by reproducibility.

## 7.18 "If you had six more months, what would you do first?"

Scale the test set and make the contrast identifiable. Without those, a stronger agent or a
prettier explanation would not answer the question. The second priority is a human plausibility
study, because that is the one thing that would let the explanation claim move beyond mechanistic
consistency.

---

# Part 8 — When you do not know

Do not improvise a number. Use one of these:

- "I don't have that number in front of me. It is in the manuscript at §X / in artifact Y; I can
  point you to it."
- "That analysis was not run. It is listed as a limitation in §11. I can tell you what it would
  take to run it."
- "That is a good challenge. The study does not establish that. The claim I can defend is X."
- "I would need to check the artifact before answering precisely; my recollection is X, but the
  manuscript is authoritative."

Never claim a test passed, a citation exists, or an experiment was run unless you can point to the
artifact. The project's credibility rests on that discipline.

---

# Part 9 — Key numbers

| Quantity | Value | Where |
|---|---|---|
| Primary test cases | 80 (23 melanoma) | `data/manifests/split_summary.json` |
| Training / validation | 374 / 80 | same |
| C3 AUROC | 0.6972 | `reports/prospective_v2/results_test.csv` |
| C0 AUROC | 0.7452 | same |
| C1 AUROC | 0.7002 | same |
| C3 − C0 | −0.0477 [−0.1190, +0.0107], p 0.126 | `comparisons.json` |
| C3 − C1 | −0.0034 [−0.0489, +0.0377] | same |
| Seven-point rule AUROC | 0.9443 | `results_test.csv` |
| Oracle all-seven AUROC | 0.9416 | same |
| E3 encoder effect | +0.104167 [+0.054167, +0.162500] | `session17_e3_results.json` |
| DermLIP / R50 concept accuracy | 0.779167 / 0.675000 | same |
| H3/RQ3 intervention | +0.2816 [+0.1622, +0.4042], n=55 | `faithfulness_v2.json` |
| H3 cluster sensitivity | [0.1600, 0.4091], 25 clusters | same |
| H3 MDE | 0.1696 (C3) | same |
| H4 pruning | −0.0034 [−0.0489, +0.0377] | `comparisons.json` |
| Coverage C1 / C3 / C2_unpruned | 1.000 / 0.4286 / 0.2857 | `comparisons.json`, `h2_analysis.json` |
| Redundancy C1 / C3 / C2_unpruned | 0.1095 / 0.1338 / 0.0334 | `h2_analysis.json` |
| Trace closure max residual | 7.77×10⁻¹⁶ | `session21_faithfulness_results.json` |
| Displayed-vs-mask top-1 | 0.025 (null 0.329) | same |
| Displayed-vs-mask Kendall τ | −0.533 (null −0.011) | same |
| P2 mean |Δlogit| R1 / R2 | 0.4886 / 0.1618 | same |
| Tests | 788 passed, 2 skipped, 0 failed | `pytest` |

---

# Part 10 — One-page card

**Open with:** "Concept bottlenecks make the explanation part of the model. I tested whether a
guideline-guided LLM agent can improve the concept bank. It cannot, under a preregistered test."

**Three numbers:** C3 0.6972, C0 0.7452, rule 0.9443.

**Why H2 fails:** three factors confounded; C2's bank is empty. "Not identifiable", not "no
effect".

**Three positives:** E3 +0.104; H3 +0.2816; pruning −0.0034.

**The caution:** trace exact (7.77×10⁻¹⁶) but rank agreement 0.025.

**The limit:** n=80, no patient IDs, one small agent, nine analyses not run, DermLIP licence
unresolved.

**The contribution:** a rigorous negative result, three scoped findings, and an audit method that
keeps corrections visible.

**Close with:** "The premise failed, and the evidence is stronger for it."
