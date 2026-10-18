# Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models for Explainable Lesion Triage
## A Pre-Registered Negative Result with a Confirmed Faithfulness Endpoint

**Manuscript draft — Session 9, 2026-10-13.**
Prepared for submission from `reports/adjudication_v2/`. Every number is read from the artifacts
the final `prospective_v2` run wrote; none is typed in. Element-by-element verdicts in
`reports/final_proposal_compliance_matrix.md`; full deviation history in
`reports/deviation_and_limitation_register.md`.

---

## Abstract

**Background.** Concept Bottleneck Models classify medical images through an intermediate layer
of human-interpretable concepts, which makes it possible to ask not only *what* a model
predicted but *whether it used the concepts it displays*. The quality of such a system depends
entirely on the concept bank. Clinical guidelines offer a principled source of concept
definitions, and a rule-constrained LLM agent can plausibly maintain a bank against them. We
build that apparatus and test it.

**Methods.** We implemented a logged LLM-agent concept-curation workflow with propose, accept,
reject and prune actions under explicit rules, and trained concept bottleneck models on dermoscopic
lesions (Derm7pt) under three bank regimes — fixed guideline-written, unconstrained LLM-generated,
and guideline-conditioned agent-edited — plus two attribution arms that isolate a single factor
each. Classification was evaluated against a black-box probe and against the dataset's own
seven-point score. Concept quality and guideline coverage were measured per bank. Faithfulness was
tested by concept intervention against an exchangeable control under a pre-registered estimand,
with the superseded control retained and reported. Explanation traces were recomputed from the
trained heads and checked by a mutation-validated harness. All seventeen objectives, research
questions and hypotheses were adjudicated against pre-registered estimands.

**Results.** The agent-edited bank was **inferior to a fixed, hand-written bank** on both concept
accuracy (0.6750 vs 0.7464) and guideline coverage (3/7 vs 7/7), and **indistinguishable** from it
on classification AUROC (−0.0034, 95% CI [−0.0489, +0.0377]). Against the unconstrained LLM bank
the comparison was **not identifiable**: the unconstrained arm's bank prunes to zero concepts and
therefore cannot be trained. The hypothesis that guideline-conditioned agent curation improves a
concept bank was therefore not supported. Separately and decisively, **every** learned bottleneck —
of every kind — trailed the dataset's own seven-point score by 0.205 AUROC (0.9443 vs 0.7391).
One claim was confirmed: correcting a concept the model got wrong improves the prediction and
corrupting one it got right degrades it, by +0.2816 (95% CI [+0.1622, +0.4042], n = 55), a
contrast that excludes zero in 10 of 10 conditions under a control whose null is exact. The
pre-registered non-inferiority margin was withdrawn before testing and was not restored.

**Conclusions.** Guideline-conditioned agent curation of concept banks is a reproducible procedure
that does not, on this dataset, produce a better bank. The bottleneck–faithfulness question is
answerable and is answered affirmatively here; the bank-improvement question is not answerable on
Derm7pt, for a structural reason we identify and do not work around. Every learned bottleneck
underperforms the human annotation rule it approximates, by a margin far larger than anything
this study can resolve.

**Keywords:** concept bottleneck models; explainable AI; LLM agents; clinical guidelines; concept
faithfulness; intervention studies; dermoscopy; negative results; pre-registration

---

## 1. Introduction

### 1.1 The question this study actually poses

Concept Bottleneck Models (CBMs) classify a medical image through an intermediate layer of named
concepts — lesion structure, pigment pattern, vascular morphology — and then map those concepts
to a diagnostic label. This architecture does something post-hoc explanation cannot: it exposes the
intermediate representation the decision was actually computed from, which makes it possible to
intervene on that representation and observe what changes.

That possibility is only as good as the concept bank. A bank may be incomplete, redundant, poorly
grounded in clinical criteria, or disconnected from what the model attends to. Guidelines are an
obvious source of well-motivated concepts. The attractive proposition is that an LLM agent can
maintain such a bank against a guideline under explicit rules, and that the resulting bank is
better than one written by hand or generated without constraint.

**We built that apparatus in full and tested the proposition. It did not hold.** This paper
reports the negative result as the primary finding, alongside the one faithfulness claim that
did hold.

### 1.2 Why a negative result here is worth publishing

Three reasons, stated up front so a reader can weigh the contribution before reading the results.

**First, the design is unusually complete for a negative result.** Seventeen pre-registered
elements were adjudicated, a superseded estimand was retained rather than quietly replaced, a
structural non-identifiability was identified and disclosed rather than papered over with a
proxy, and a previously reported null was found to be an *invalid test* and corrected in public.
A negative result is only as informative as the machinery that produced it, and this machinery is
the contribution.

**Second, the failure has a mechanism, not just a number.** The agent-edited bank did not merely
fail to win — it lost, on two axes, and the reason the unconstrained comparison cannot be run at
all is a property of the dataset's annotation vocabulary rather than of the agent. That mechanism
generalises: *on any dataset whose only concept annotations are a fixed criteria list, an
unconstrained concept generator cannot escape that list by construction.*

**Third, the same study produced a clean positive on a different question.** Whether a bottleneck
head's predictions respond to its concept vector in the direction correctness requires is
answerable, and here it is answered affirmatively under a control whose null is exact.

### 1.3 Prior work and positioning

ConceptCLIP (Nie et al., *Nat. Biomed. Eng.* 2026) provides large-scale concept-enhanced medical
vision–language pretraining with CBM-style explanations but does not use a rule-constrained agent
to construct or edit a bank under acceptance rules with versioned logs. MedCBR (Harmanani et al.,
CVPR 2026 Findings) is the closest prior work on guideline plus reasoning; it uses guidelines to
enrich existing annotations and to drive narrative reasoning, and does not run a fixed versus
unconstrained versus agent-edited multi-bank experiment. Thapa et al. (AMAI@MICCAI 2026) support
concept interventions to isolate causal from spurious concepts, for model diagnosis rather than
bank curation. Nápoles et al. (*Sci. Rep.* 2026) quantify concept–label inconsistency on Derm7pt
and thereby impose an accuracy ceiling on hard bottlenecks — a data constraint this study
measures and addresses, not a competing method.

We claim no priority on guideline-conditioned CBMs, on the use of clinical guidelines with
concepts, or on concept-intervention evaluation. The residual combination we set out to evaluate
is: a rule-constrained agent that proposes, revises, accepts, rejects and prunes concepts under
explicit guideline and data-support constraints; a versioned audit log of every edit; and a
pre-registered intervention protocol comparing masking and ground-truth correction against matched
random-intervention controls on a frozen test set, across all three bank regimes.

**Our contribution is the evaluation, and the evaluation's answer is negative.**

---

## 2. Materials and methods

### 2.1 Dataset and case set

Derm7pt, 1011 released cases, binary melanoma versus benign-or-non-melanoma, with the seven-point
checklist annotated as seven categorical concepts. Annotation availability was measured rather
than assumed: **all 7 criteria available, 0 of 7077 cells missing, no other concept annotations
exist.** This measurement determines the study's central limitation and is reported in §2.7.

Splits were derived from the official train+valid pool (616 cases), with the official test split
(393 cases, 100 melanoma) **held out and used for reporting only**. Nine cases carry a clinical
photograph in the dermoscopic column (byte-identical files, dataset note *"Clinical missing and
replaced with derm"*); seven of these fall in the pool and are excluded inside split
construction, leaving 609.

The proposal's §5.4 gate required resolving concept–label inconsistency before training. Strategy
C (asymmetric) was applied: profiles inconsistent with the checklist's internal structure were
excluded, removing **28 of 220 inconsistent profiles** covering **143 of 609 images (23.48%)**,
with 43 forced misclassifications and a hard-bottleneck ceiling that rose from 0.9294 to 1.0.

Final splits: **train 374 (104 melanoma), validation 80 (22), test 80 (23)**, from a 534-case pool.
The test set was executed approximately five times during debugging before pre-registration and is
**therefore retired from the primary endpoint and reported as reporting-only**; no model,
hyperparameter or concept was selected on its performance.

### 2.2 Backbone and models

ResNet-50, layer-3 pooled features, 2048-dimensional, frozen. A vision-language encoder was
specified as permitted-not-required; the backbone was frozen before test inspection and was not
re-litigated.

Conditions trained: `C0` direct image-to-label probe; `C1` fixed guideline-written bank;
`C2` unconstrained LLM-generated bank; `C3` guideline-conditioned agent-edited bank; `C4`
prune-only; attribution arms `X1` (edit, no guideline) and `X2` (author, with guideline); plus
`C-Rule` (the dataset's own seven-point score) and `oracle` (perfect bottleneck) as references.
Each was trained with a linear and a neural concept head over 10 seeds. The representative seed
is nominated on **validation** AUROC; the v1 pipeline chose on test and that was corrected.

### 2.3 Agent workflow and auditability

The agent proposes candidate concepts, links each to a guideline criterion, and applies
acceptance rules that accept, reject and prune. Every LLM call — **including those that failed
validation** — is written to a provenance log carrying its prompt hash, seed, decoding
configuration, input-bank version, `validation_status`, `validation_error` and attempt number.
Every declared draw has a draw-level record; the counts reconcile for all six authoring
conditions.

Two properties are established by inspection rather than assertion. First, the v1 log was
insufficient — all 13 rows carried the hash of the *guideline file* rather than of a prompt, two
prompts were used, and no rows existed for one arm — so the log was rebuilt to schema v2. Second,
the v1 `revise` action recorded a decision that never occurred; it was removed rather than
implemented, because an unused action in an audit log is indistinguishable from a fabricated one.

**One measured limit on attribution.** Pruning rule R2 removes 4 of the 7 annotated concepts on
the committed split. Contrasts between *pruned* agent banks therefore largely measure R2 rather
than the agent. This is reported rather than worked around, because re-specifying the rules would
invalidate the pre-registered pruning contrast.

### 2.4 Faithfulness protocol

**Pre-registered primary (v1), retained.** The paired difference between ground-truth
concept-correction effects and matched random-intervention effects, with a bootstrap CI. A design
audit found this control **does not measure the same intervention as the treatment**: it is a
no-op whenever it lands on a concept the model already predicted correctly. Measured
`control_noop_rate` = 0.5837, and ≈**69%** of the endpoint came from a component the treatment
does not share. The endpoint was therefore **invalid, not null**. It is still computed, still
reported under the label `retained_historical`, and its numbers stand as recorded.

**Adopted primary (pre-evaluation).** A **corrective-vs-decoy symmetry** contrast. Treatment:
correct one uniformly-drawn concept the model got *wrong*. Control: corrupt one uniformly-drawn
concept the model got *right* to a uniformly-drawn non-annotated level. Both arms apply exactly one
intervention with uniform selection, so the contrast is **exactly zero if and only if** the head's
output does not respond to the concept vector at all. The null is exact. Direction upward.

Three disclosures. The design pilot ran on the superseded split and had already reported +0.158,
so the design choice saw outcome data. Interventions write a **hard one-hot** into a head trained on
**soft** distributions (mean max-probability 0.806, mean L1 displacement 0.749), so every
intervention is off-manifold; this is measured, disclosed, and not fixed. Eligibility is
bank-dependent: 0.8375 at seven concepts, 0.688 at three.

A secondary exchangeable single-concept contrast (A10) is retained alongside both. Multiplicity:
primary family size 2 with no correction, fixed in advance; secondary family size 3 with Holm at
α = 0.05.

### 2.5 Explanation traces

Each case's trace carries predicted concepts with confidences and annotated counterparts,
guideline references, per-concept contribution to the target-class logit, a correction block, and
localization status. A **deterministic narrative** (`deterministic_template_v1`, 16 sentences) is
rendered from the validated record; every sentence carries an explicit list of the structured
fields it draws from, which is what makes the narrative checkable rather than merely present.

The recomputation harness was itself audited by **mutation testing**: single-field display values
were mutated and the harness re-run. The original 12-check harness detected only **11.5%**
(40 of 349) of mutations, missing 17 of 19 mutation types. It was replaced by a **40-check**
harness detecting **349/349**.

### 2.6 Statistics

Paired bootstrap for classification contrasts (2000 resamples). Wilcoxon signed-rank and sign test
for seed-level contrasts. Multiplicity as §2.4. The **pre-registered minimum practically important
effect** for faithfulness is 0.05 target-class log-loss per eligible case, with the disclosure that
the design pilot's +0.158 sits above it.

Two precision facts govern interpretation. At 5 seeds the smallest attainable two-sided
signed-rank p is 0.0625, so **no five-seed test could ever have been significant**; the study uses
10 seeds (floor 0.00195), which attains α = 0.05 but still resamples the *training procedure*, not
the case set. And seeds are not cases: a seed-level test bounds reproducibility of a procedure, not
generalisation to new lesions.

### 2.7 What this design cannot answer, declared before results

**Derm7pt's only concept annotations are the seven-point checklist columns.** Every evaluable bank
on this dataset is therefore a subset of the guideline's own criteria, whatever the agent is
told. *"Unconstrained" can only mean unconstrained in its **selection**, never in its
**vocabulary**.* This is not repairable by prompt engineering.

Two further declared limits: the conditioning variable is a byte-stable **criterion-name list
authored in this repository**, not a verifiable clinical-guideline document; and patient-level
independence cannot be established, because `case_id` is populated for 27 of 1011 rows and parses
as the case's own image numbers.

---

## 3. Results

### 3.1 The agent-edited bank is inferior to a fixed bank

| | `C1` fixed | `C3` agent-edited | Δ |
|---|---|---|---|
| Bank size | 7 concepts | 3 concepts | −4 |
| **Concept accuracy** | **0.7464** | **0.6750** | **−0.0714** |
| **Guideline coverage** | **1.000** (7/7) | **0.429** (3/7) | **−0.571** |
| Classification AUROC | 0.7002 | 0.6972 | −0.0034, CI [−0.0489, +0.0377] |

**The agent bank lost on both measurable dimensions of bank quality.** The coverage difference is
4 of 7 criteria and is not attributable to imprecision. The classification difference is
indistinguishable from zero — which is *not* a finding of equivalence; the interval is 0.0978 wide
against a 0.02 margin and cannot exclude that margin however it is centred.

Per-concept, the three retained concepts are `atypical_pigment_network` (accuracy 0.625, majority
baseline 0.450), `irregular_dots_and_globules` (0.550 vs 0.425) and `blue_whitish_veil` (0.850 vs
0.850 — **at the majority baseline, i.e. no better than predicting the majority level**). In the
fixed bank, five of seven concepts beat their majority baseline and two do not.

### 3.2 Every learned bottleneck trails the annotation rule by a wide margin

| Condition | AUROC | Bank |
|---|---|---|
| `C-Rule` — **the dataset's own seven-point score** | **0.9443** | — |
| `oracle` — perfect bottleneck | 0.9416 | 7 |
| `C0` — black-box probe | 0.7452 | — |
| `C4_nn` | 0.7391 | 7 |
| `C1_nn` | 0.7346 | 7 |
| `X2_nn` | 0.7292 | 3 |
| `C3_nn` | 0.7231 | 3 |
| `C1` / `C4` | 0.7002 | 7 |
| `C3` / `X1` / `X2` | 0.6972 | 3 |
| `C2` | **unevaluable** | 0 |

**The gap to the published rule is 0.205 AUROC at the best bottleneck.** This is the study's most
robust finding and it does not depend on its precision: the interval around the best-vs-black-box
comparison spans roughly 0.13, an order of magnitude smaller than the gap to the rule. Note that
`C-Rule` reads the dataset's score field rather than re-applying the published rule, so it measures
the dataset's annotation; any claim that a learned bottleneck "came within X of the published
rule" is unsupported by this baseline.

### 3.3 The agent-edited bank versus the unconstrained bank is not identifiable

The unconstrained arm `C2` produced **an empty bank**. 66 of 69 authored concepts had no annotated
counterpart in Derm7pt and cannot be supervised; the 3 that resolved all failed pruning rule R2.
With no concept vector there is no model, so no concept accuracy, no coverage, no redundancy and
no AUROC exist for `C2`. It is reported **unevaluable**, with no substitute bank used — the v1
fallback would have silently turned the empty bank into a seven-concept bank.

The attribution arms fare as follows. `X1` vs `C3` is reported **unavailable**: the two conditions
use the identical bank, so the difference is identically zero by construction. *"A negative result
must never be reported as a difference of 0.0000."* `X2` vs `C2` is **not available** because
`C2` is empty. And `C3` vs `C2` differs on **three** factors at once — `guideline_supplied`,
`generation_mode` and `seed_bank` — so it estimates their joint effect regardless.

**The prospective rerun (amendment A16) was scoped to confirm this label and did not lift it.**

### 3.4 The guideline does change what the agent authors

The estimable narrower question — does the guideline change *what the agent produces*? — is
answered affirmatively.

| | With guideline (`X2`) | Without guideline (`C2`) | Δ |
|---|---|---|---|
| Annotated concepts per draw (10 draws) | 7,7,7,5,3,7,6,7,7,7 — **mean 6.30** | 0,0,0,1,0,0,1,1,0,0 — **mean 0.30** | **+6.0** |

**10 of 10 paired draws favour the guideline.** Wilcoxon signed-rank p = **0.00195**; sign test
p = **0.00195**; both agree at α = 0.05. Guideline coverage on these genuinely distinct banks rises
from **2/7 (0.286) to 3/7 (0.429)**, with mean absolute redundancy rising from 0.0334 to 0.1338 —
more redundant than the unconstrained bank, less redundant than the complete checklist (0.1095).

Two caveats travel with this. It is **seed-level**: seeds resample the training procedure, not the
case set, so it bounds reproducibility of the procedure and cannot bound generalisation. And it
concerns *authoring*, not *performance*: the guideline changes what is written down; whether that
produces a bank that classifies better is a different question this design cannot answer.

### 3.5 Faithfulness: confirmed, with a scoped claim

Corrective-vs-decoy symmetry contrast:

| Condition | Bank | Contrast | 95% CI | n | Resolves Δ_min |
|---|---|---|---|---|---|
| `C3` | 3 | **+0.2816** | [+0.1622, +0.4042] | 55 | no |
| `X1` | 3 | +0.2816 | [+0.1622, +0.4042] | 55 | no |
| `X2` | 3 | +0.2687 | [+0.1502, +0.3897] | 55 | no |
| `C1` / `C4` | 7 | +0.1223 | [+0.0728, +0.1720] | 67 | no |
| `X2_nn` | 3 | +0.1336 | [+0.0794, +0.1865] | 52 | no |
| `C3_nn` | 3 | +0.1296 | [+0.0826, +0.1772] | 53 | no |
| `C1_nn` | 7 | +0.0867 | [+0.0469, +0.1283] | 72 | no |
| `C4_nn` | 7 | +0.0552 | [+0.0225, +0.0878] | 73 | **yes** |

Zero is excluded in **10 of 10** conditions. Cluster-robust intervals agree. The decomposed arms for
`C3` are corrective **+0.1546** and decoy **−0.1270**, i.e. correcting helps and corrupting hurts,
in the expected directions and by comparable magnitudes.

**The claim is scoped.** The pre-registered minimum practically important effect is resolved in
**1 of 10** conditions. This establishes that the effect **exists and points the right way** under
a null that is exact. It does not establish that it is large enough to matter.

**The superseded endpoint, reported.** The pre-registered `targeted − matched-random` contrast gave
`C3` +0.0551, CI [−0.0123, +0.1210], and excluded zero in **0 of 10** conditions after Holm. That
is **not a null result about the method** — the endpoint could not have detected an effect, because
its control was a no-op 58% of the time and ≈69% of its value came from a non-exchangeable
component.

### 3.6 Pruning: the reduction is confirmed, the equivalence is not

`C3` vs `C4`: **−0.0034**, 95% CI **[−0.0489, +0.0377]**, p = 0.895, n = 80. Bank size **7 → 3**.

The equivalence check against a pre-fixed 0.02 margin returns **`inconclusive_interval_too_wide`**:
the interval is 0.0978 wide against a margin of 0.0200 and cannot exclude the margin however it is
centred. **No equivalence claim is licensed.** Crossing zero is not evidence that two methods
agree.

The costs are real: coverage falls 1.000 → 0.429. And the pruning rule itself is unstable — R2 fires
when a concept's validation gain is at or below 0.01, while the bootstrap standard deviation of
that gain is ≈0.0575, roughly **six times the threshold**, so **five of seven pruning decisions flip
under resampling**. Any particular pruned bank's composition is closer to a coin flip than its size
suggests.

### 3.7 Explanation traces: computationally verified, clinically unverified

All **80 of 80** traces pass **40** recomputation checks. A refit bottleneck reproduces every stored
probability, logit, concept level, confidence and per-concept contribution **bit for bit**. The
40-check harness detects **349/349** single-field display mutations.

Localization is **incomplete**: lesion-level `unavailable`, attribute-level `incomplete`, both
recorded with their own reasons in all 80 traces. The backbone emits a pooled 2048-d vector with no
spatial tensor and no hooks, so there is nothing to attribute to. No spatial metric — IoU,
pointing accuracy, region overlap — is reported, and none can be.

**No manual accuracy audit was performed.** `human_review.status = not_performed` for every
condition. An automated harness establishes internal consistency and model reproduction. It does
not establish clinical correctness: **a trace that faithfully records a wrong model passes every
check in the suite.**

### 3.8 Sensitivity analyses

**Prefix-grouped 5-fold (S-f, mandatory).** Pooled out-of-fold AUROC `C0` 0.7682, `C3` 0.7907,
`C3 − C0` = −0.0304, CI [−0.0650, +0.0043]. **The pre-registered expectation did not hold** — both
arms rose relative to the primary split, attributed to evaluation size rather than to the confound
being removed. **No claim is made that the prefix confound is absent.** A grouping variable is
present in the data and no split respects it; 79 of 79 primary test cases have a directory prefix
that also occurs in training, and prefix-only majority-vote accuracy reaches 0.8218.

**Unfiltered re-report (S-g).** Of 75 recovered cases, all are benign, so the AUROC half of the
pre-specified analysis **could not be evaluated** and is reported as such. Concept accuracy falls
from 0.7464 / 0.6750 to **0.6381 / 0.5200**, below the majority baseline (0.7048 / 0.6533) for
`C1` and `C4`. Concept metrics on the internally-consistent primary split therefore describe a
selected subset, and this is the size of that selection effect.

### 3.9 Adjudication

| | Verdict | |
|---|---|---|
| H1 | `not_testable_under_the_original_protocol` | margin withdrawn before testing |
| H2 | `not_identifiable` | comparator has no bank |
| H3 | **`confirmed`** | +0.2816 [+0.1622, +0.4042] |
| H4 | **`confirmed`** (reduction) | 7 → 3; −0.0034 [−0.0489, +0.0377] |
| H5 | `inconclusive_due_to_insufficient_precision` | conjunction, one clause unexamined |
| RQ1 | `inconclusive_due_to_insufficient_precision` | −0.0477 [−0.1190, +0.0107] |
| RQ2 | `not_identifiable` | three factors; empty comparator |
| RQ3 | **`confirmed`** | +0.2816 [+0.1622, +0.4042] |
| RQ4 | **`confirmed`** (compactness) | −0.0034 [−0.0489, +0.0377] |
| RQ5 | `not_confirmed` | third clause unestablished |

**Four confirmed, three non-identifiable or untestable, two inconclusive, one not confirmed. No
hypothesis was tested and rejected.**

The non-inferiority margin is reported as withdrawn and **not** restored. Restoring it would
retrofit a confirmatory test onto a decision withdrawn before any test ran. A prospective sizing is
given instead: at 0.02 the point estimate is already beyond the margin and non-inferiority is
**refuted** by the point estimate itself (n = 1354 required for 80% power, and no sample size
rescues it); at 0.05 and 0.10 it is **not demonstrated** and that is a precision failure rather than
evidence of inferiority; at 0.15 it is **demonstrated** (n = 24). The smallest attainable margin at
n = 80 is 0.10.

---

## 4. Discussion

### 4.1 The negative result, stated as a negative result

Guideline-conditioned agent curation did not produce a better concept bank. It produced a smaller
one covering fewer guideline criteria, with lower concept-level accuracy, and with classification
performance indistinguishable from a hand-written bank. Its advantage over an unconstrained LLM
bank **could not be estimated at all**, because the unconstrained arm's bank is empty and the two
arms differ on three factors besides the guideline.

This is the answer to the question the study was built to ask. It is not a measurement of small
effect, and it is not an inconclusive result awaiting more power. On concept accuracy and coverage
the agent bank was **worse**, and those differences are large relative to anything this study can
resolve.

### 4.2 Why the comparison could not be run — and why that generalises

The unconstrained arm produced no usable concepts. This is not a failure of the agent. Derm7pt's
only concept annotations are the seven-point checklist columns, and **a concept that has no
annotated counterpart cannot be supervised**. Withholding the guideline leaves the agent free to
*select* from an unrestricted space, but every concept it selects that is worth measuring is
either already one of the seven criteria or is unmeasurable.

This is a structural property of the dataset, not of the pipeline, and it predicts the outcome: an
unconstrained generator on a closed annotation vocabulary produces mostly unmeasurable concepts, so
the comparison arm evaporates. The implication for the field is direct — **comparisons of
guideline-conditioned against unconstrained concept banks require datasets whose annotation
vocabulary is richer than the guideline being tested.** On a dataset where the guideline and the
annotations are the same seven columns, the comparison is not merely underpowered; it is
undefined.

### 4.3 What the faithfulness result does and does not mean

The confirmed result is clean and worth stating precisely: **a trained bottleneck head's output
responds to its concept vector in the direction correctness requires.** Correct a concept the model
got wrong and the target-class prediction improves; corrupt one it got right and it degrades. The
contrast excludes zero in every condition under a control whose null is exactly zero if and only if
the head ignores its bottleneck. This is a genuine and useful property of the architecture.

Three limits. It is a statement about **head responsiveness**, not about whether the concepts are
right — a head can respond correctly to a wrong concept vector, and nothing here distinguishes the
cases. The practical magnitude is unresolved: the pre-registered minimum important effect is
resolved in 1 of 10 conditions. And the interventions are **off-manifold** — a hard one-hot
written into a head trained on soft distributions, mean L1 displacement 0.749 — so the measured
response is to an input the head would not naturally produce.

The agent-edited bank's larger contrast (0.2816) than the fixed bank's (0.1223) is **not**
evidence that agent curation improves faithfulness. Smaller banks are mechanically easier to
perturb coherently, eligibility differs (0.6875 vs 0.8375), and the two contrasts are not otherwise
comparable on that axis. We report the numbers and decline the inference.

### 4.4 Every bottleneck lost to the annotation rule

The 0.205 AUROC gap between the best learned bottleneck and the dataset's own seven-point score is
the largest effect in this study and the one least dependent on our precision. The interval around
the best bottleneck's comparison with the black-box probe spans roughly 0.13; the gap to the rule
exceeds that by a wide margin.

A bottleneck cannot exceed the ceiling imposed by concept–label inconsistency in its annotations,
and it is further limited by how much diagnostic information a pooled backbone feature retains. On
this dataset the annotation rule itself achieves 0.9443 — humans reading the same seven criteria
do very well — while a learned bottleneck over those same criteria reaches 0.70–0.74. **The
bottleneck is the constraint, not the concept set.** That is a useful negative for the architecture:
the interpretation cost of the bottleneck is not free, and on this task it is expensive.

### 4.5 What the procedural contribution is worth

Independently of the scientific verdict, the apparatus is complete and reusable: a logged agent
workflow whose every call reconciles against its declared draws; a superseded estimand retained
rather than replaced silently; a structural non-identifiability identified and disclosed instead of
worked around with a proxy; a harness validated by mutation testing rather than by asserting a pass
rate; and a rerun that confirmed a negative rather than searching for a positive.

Two corrections to earlier versions of this work are worth recording because they are instructive.
A previously reported **null** faithfulness result was found to be an **invalid test**, not a null:
its control was a no-op more than half the time. And a previously reported **"no guideline effect"**
was found to be **wrong**, computed against a mislabelled comparator; the guideline effect on
authored output is large and confirmed at p = 0.00195. Both corrections were made in public and
both changed conclusions. Neither the original reports nor the corrected ones were edited to hide
the change.

### 4.6 Threats to validity

**Selection.** The §5.4 filter removed 23.48% of pool images and raised prevalence from ~24% to
~28%; concept metrics and intervention numbers on the primary split therefore describe
internally-consistent cases only (S-g quantifies this).

**Leakage risk.** Directory prefix reaches 0.8218 majority-vote accuracy and 79 of 79 primary test
cases share a prefix with training. No split respects it. The grouped sensitivity analysis ran; its
pre-registered expectation did not hold; the confound is not claimed to be absent.

**Independence.** Patient-level independence cannot be established — `case_id` is populated for 27
of 1011 rows and parses as the case's own image numbers.

**Generality.** One dataset, one backbone, one binary task. Nothing here extends to BUSI,
CBIS-DDSM or ISIC, all retired. Nothing here extends to mammography or ultrasound.

**Guideline grounding.** The conditioning variable is a byte-stable criterion-name list authored in
this repository, not a verifiable clinical-guideline document; the atypical-vascular rule that
determines concept level 2 is absent from it. The seven-point checklist itself is anchored in a
resolved citation and in the dataset's score field, which agrees with our encoding on 1010/1010
cases — but the file the agent reads cannot be checked against a clinical guideline by anyone.

**Attribution.** Pruning rule R2 removes 4 of 7 annotated concepts, so pruned-bank contrasts
largely measure R2 rather than the agent.

**Reproducibility.** The agent stage is not bit-reproducible on a fresh cache: 8 identical prompts
at temperature 0 produced 5 distinct outcomes. The committed cache is the sole anchor for bank
reproduction. Everything downstream of the banks reproduces exactly — 7/7 checkpoints and 8/8
linear conditions byte-identical in a clean environment — and the rerun made zero agent calls.

---

## 5. Limitations

Ten limitations bound every result above. Each is a live constraint on the conclusions, not a
disclaimer.

1. **n = 80** on the frozen test set. The imprecision in RQ1 and the H4/RQ4 tolerance clause
   follows directly and no analysis closes it.
2. **Patient-level independence is not established.**
3. **A grouping variable is present; no split respects it.** 79/79 primary test cases share a
   prefix with train.
4. **ResNet-50, not a vision-language encoder.** Frozen by design.
5. **One dataset.** No two-domain contribution is claimed.
6. **Localization is incomplete** — lesion-level unavailable, attribute-level incomplete, for a
   structural reason. No spatial metric is reported.
7. **No clinical validation.** No manual or expert audit of explanations was performed.
8. **Agent nondeterminism.** The cache is load-bearing for bank reproduction.
9. **Seed-level inference resamples the procedure, not the case set.** Where tests disagree
   (`C1_nn` vs `C3_nn`: Wilcoxon p = 0.0371 against sign test p = 0.109) both are reported.
10. **Three of fourteen references remain unverified** by exact-identifier resolution, and they are
    the guideline sources — see §4.6.

---

## 6. Conclusion

We built a reproducible procedure for rule-constrained, LLM-agent curation of guideline-grounded
concept banks, and we evaluated it under pre-registered estimands on dermoscopic lesion
classification.

**The procedure works and the improvement does not exist.** On the only dataset where the
comparison can be attempted, a guideline-conditioned agent-edited bank is inferior to a fixed,
hand-written bank on concept accuracy and on guideline coverage, and indistinguishable from it on
classification. Against an unconstrained LLM bank the comparison is not identifiable — because
the unconstrained bank is empty, and because the annotation vocabulary of the dataset is the
guideline's own criteria, so the unconstrained arm cannot escape it by construction.

**One claim held.** A trained bottleneck head responds to its concept vector in the direction
correctness requires, by a margin that excludes zero in every condition under an exact null. This
is a real and useful finding about interpretability. It is not evidence that agent curation helps,
and it is not offered as such.

**Every learned bottleneck lost to the human annotation rule by 0.205 AUROC** — the largest effect
in the study, and the one that does not depend on our precision.

The most transferable finding is a limitation of the field's evaluation setup rather than of its
methods: **to compare a guideline-conditioned concept bank against an unconstrained one, a dataset
is needed whose concept annotations extend beyond the guideline under test.** Without that, the
comparison is undefined, and the honest report is that the question could not be asked — not that
it was asked and answered.

---

## Appendix A. Verdict table

| Element | Requirement (abbreviated) | Verdict |
|---|---|---|
| O1 | Structured, guideline-referenced concept schema | `met_weak_sense` — names, not definitions |
| O2 | Logged agent workflow, all five actions | `met` — 60/60 draw records reconcile |
| O3 | Train comparable CBMs, three bank regimes | `met` — shared protocol, verified gate |
| O4 | Evaluate using only available annotations | `met` — 0/7077 missing |
| O5 | Masking + correction vs matched random controls | `met` by revision, fully disclosed |
| O6 | Trace: concepts, evidence, references, contributions | **`partial`** — localization incomplete |
| O7 | Release reproducible artifacts | `met` — 15/15 stages, clean-environment |
| RQ1 | C3 close to black-box? | `inconclusive_precision` |
| RQ2 | Agent bank improves quality / coverage / redundancy? | `not_identifiable` |
| RQ3 | Correction beats matched random? | **`confirmed`** |
| RQ4 | Pruning improves compactness without cost? | **`confirmed`** (compactness) |
| RQ5 | Reproducible trace, no unsupported claims? | `not_confirmed` |
| H1 | Non-inferiority at 0.02 AUROC | `not_testable_under_the_original_protocol` |
| H2 | Agent bank beats unconstrained bank | `not_identifiable` |
| H3 | Correction beats matched random | **`confirmed`** |
| H4 | Pruning reduces concept count while holding performance within tolerance | **`confirmed`** for the reduction (7 → 3); **`inconclusive_precision`** for the tolerance |
| H5 | Every claim traces to a stored output | `inconclusive_precision` |

## Appendix B. Artifact map

| Claim in this paper | Artifact |
|---|---|
| Classification table, concept accuracy, coverage | `reports/prospective_v2/results_test.csv`, `comparisons.json` |
| Faithfulness contrasts, both endpoints | `reports/interventions_v2/faithfulness_v2.csv` |
| Verdict strings | `reports/adjudication_v2/verdicts.csv`, `hypothesis_verdicts.json`, `rq_verdicts.json` |
| Verdict reasoning | `reports/hypothesis_adjudication.md`, `reports/rq_adjudication.md` |
| Trace audit, mutation coverage | `reports/explanation_trace_audit.md` |
| Localization status | `reports/localization_evaluation.md` |
| Split construction, §5.4 | `data/manifests/split_summary.json`, `reports/dataset_audit.md` |
| Sensitivity analyses | `reports/prospective_v2/unfiltered.json`, `sensitivity_grouped.json` |
| Reproducibility, clean environment | `reports/reproducibility.md` Parts A–B, `reports/reproducibility_prospective.md` |
| Run ledger, 15 stages | `reports/experiment_run_manifest.json`, `reports/experiment_run_manifest.md` |
| Deviations | `reports/deviation_and_limitation_register.md` |
| Citation status | `reports/citation_verification.json` |
| Per-element compliance | `reports/final_proposal_compliance_matrix.md` |

---

*Draft status: consistent with `reports/adjudication_v2/` as of 2026-10-13. Numbers regenerate
from artifacts; no value in this document is hand-entered. The pre-registration
(`configs/preregistration_v2.md`) and all historical result records remain unaltered.*