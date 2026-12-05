# Research Contribution Defence

Purpose: to be able to explain this work honestly under questioning. Every answer below is
short enough to say aloud and is backed by an artifact. Nothing here is a script to memorise; if a
number is challenged, open the file named beside it.

---

## 1. What is genuinely original about this research?

Three things, in descending order of strength.

**(a) A powered decomposition of the accuracy cost of concept mediation on a clinical concept set.**
The literature reports CBM accuracy as single-split point estimates with encoder, head family and
concept bank varying together. This study holds the encoder and folds fixed and measures each factor
separately on 534 cases with equivalence tests at two declared margins
(`reports/session24_powered/`). To my knowledge no published CBM study reports a paired equivalence
test at a pre-declared AUROC margin on a clinical concept set.

**(b) A placebo control for guideline conditioning, applied twice.** For the LLM agent we compare the
real guideline against a matched distractor of identical shape (agent cannot tell them apart, p = 0.4).
For the model-level rule head we compare the real clinical weights against permuted weights (also
indistinguishable in AUROC). Both controls point the same way: the *presence* of a guideline-shaped
constraint matters; its clinical *content* is not detectable at this scale.

**(c) A correction that generalises.** We show that a concept-attribution display can be
arithmetically exact and simultaneously reported as anti-correlated with mechanism — because the audit
compared a supporting contribution to a post-masking change. Corrected, agreement is 0.74 top-1; the
residual is a per-concept reference constant reproduced to 10⁻¹⁶; and decision sufficiency is shown to
be a different object (a single concept suffices for 85–100% of cases on this bank).

**What is *not* original, and must not be claimed:** LLM-authored concept banks (HybridCBM, CVPR
2025), the observation that CBM explanations can be unfaithful (Teso et al., 2026), monotonicity
constraints as a technique (2009 onwards), and the characterisation of Derm7pt concept inconsistency
(Nápoles et al., Sci Rep 2026).

---

## 2. Why should the research community care?

- A practitioner choosing between a black box and a CBM needs the cost **with an interval**. The
  answer here is: at most a few tenths of a point at 0.05 AUROC resolution, and the encoder is worth
  ~9 points. That ordering is actionable and was not previously established at power.
- It reconciles two published, apparently contradictory diagnoses of CBM weakness — concept-predictor
  expressiveness (Havasi et al. 2022) versus annotation noise (Nápoles et al. 2026). Both are right
  about different quantities: annotation noise sets the ceiling (0.958 with perfect concepts);
  encoder alignment sets the distance to it (0.808 → 0.896).
- The two equivalence claims are *negative results with power*, which the field lacks: "head family
  costs ≤ 0.005 AUROC" and "the clinical weights cost nothing in AUROC" are both useful
  falsifications of plausible assumptions.
- The attribution correction is directly usable: state your attribution object and your reference, or
  your faithfulness claim is undefined.

---

## 3. What is the strongest evidence supporting the contribution?

| Claim | Evidence | Why it is strong |
|---|---|---|
| No material cost of concept mediation | C1L − BB = +0.0037 [−0.0212, +0.0295] (R50), +0.0040 [−0.0115, +0.0204] (DermLIP), n = 534, 5×10 nested CV | equivalence at a margin meaning ~3 BA points; survives both variance models; point estimates positive; permutation control clean |
| Encoder dominates | +0.087 to +0.109 on every condition, including the black box; DiD of the mediation cost +0.000 to +0.008 | a difference-in-differences on identical cases removes any concern that the encoder changed the *comparison* |
| Rule head is parameter-free in cost | R3 − C3L = −0.0046 [−0.0186, +0.0097]; R7 − C1L = +0.0044 [−0.0061, +0.0142]; 2 vs 28/52 parameters | equivalence at 0.02 on both encoders, with a permuted-weight control that is honest about *why* |
| Attribution correction | frozen statistic reproduced exactly (0.0250 / −0.5333) *and* corrected (0.7375 / +0.5333) from the same checkpoint | both numbers come from one script; the two orientations agree on top-1 in 0/80 cases, which proves they are opposites rather than merely different |

The strongest single artifact is `reports/session24_powered/analysis_r50.json`: it contains the
contrasts, the bootstrap draws' summary statistics, the TOST p-values, the power calculation and the
Holm family, all from one run.

---

## 4. What are the most serious weaknesses?

1. **One dataset.** Derm7pt only. No external cohort has the same checklist annotations. Every claim is
   "on Derm7pt".
2. **The 0.02 margin is unresolved.** The design resolves 0.036 (R50) and 0.023 (DermLIP). I do not
   claim equivalence at 0.02 and say so in the abstract.
3. **No new method.** This is a measurement paper. A reviewer expecting an architecture will reject it.
4. **The encoder arm has an unresolved licence.** CC BY-NC-ND terms; features not redistributed. The
   arm is re-runnable from the gated public model, but a venue may ask for it to be dropped.
5. **The LLM result is one 3B model at ten draws.** It cannot support a claim about guideline curation
   in general.
6. **The rule head's clinical weights carry no detectable signal.** That is a genuine limit on the
   "guideline conditioning works" story.
7. **Concept annotation noise bounds everything.** 12.7% of profiles on this pool are inconsistent, so
   absolute AUROC levels are noise-limited even though condition comparisons are fair.
8. **The v1.0 record contains superseded claims.** They are preserved, corrected in revision 2.0 and
   registered — but a reader who opens only the old PDF will be misled.

---

## 5. What would a sceptical reviewer challenge, and what is the answer?

| Challenge | Answer |
|---|---|
| "Your main result is an absence. Prove you had power." | 0.036/0.023 AUROC at 80% power; 1,774/688 cases for 0.02; two variance models agree on every 0.05 verdict; label permutation collapses to chance (§6.2, §6.7, §6.5). |
| "You resampled cases while folds share data." | Complemented by a t-interval over ten repeats, which is narrower here and agrees; the 0.02 verdicts are withheld regardless (§6.7). |
| "Is 0.05 AUROC meaningful?" | 1.4–4.7 balanced-accuracy points at 28% prevalence — a visible behaviour change (§6.7). |
| "Your soft bottleneck is an ensemble." | Yes, and I disclose that it reverses one point estimate (`C3S−BB` −0.0069 at the repeat level, +0.0042 pooled). Verdicts unchanged (§6.7). |
| "Your rule head is monotonicity dressed up." | Yes. The claim is "two monotone parameters cost nothing in AUROC and fix calibration on a soft bottleneck", not "a new method"; the permuted control shows the weights do not matter (§7.2). |
| "Your attribution section is a bug report." | It is, and it generalises into two measurements: reference-dependence (0.60–1.00 top-1 across references) and decision sufficiency (85–100% single-concept) (§8.3–8.5). |
| "Why not compare CEM/HybridCBM/CBM-Suite?" | Because the question is a fixed-encoder cost decomposition, not an architecture search; architectural comparisons are cited as answering a different question (§3, §11). |
| "Your agent null is a null on a toy model." | Correct. It is scoped to a 3B model at ten draws; its transferable part is the placebo control (§7.1). |
| "Your v1.0 paper said the opposite." | Correct. The v1.0 contrast was one 80-case draw with a ±0.065 interval; revision 2.0 reports both and registers the correction (§9.3, S24-C4). |

---

## 6. Why is the work still valuable if its results are negative?

Because three of the five contributions are *measurements of zero effect with power*, which is exactly
what a design community needs before it invests in a mechanism. Specifically:

- "Head family costs ≤ 0.005 AUROC" tells an implementer they can use the cheaper, more interpretable
  head.
- "The clinical weights cost nothing in AUROC" tells a clinical-informatics group that a monotone
  scoring head is a legitimate simplification — the rule does not have to be re-learned.
- "The attribution disagreement was a convention" tells every CBM paper that reports a faithfulness
  number that the number is undefined without its reference.

And one genuinely negative result remains informative: a 3B agent given a guideline cannot
distinguish it from a distractor. That is a warning about a widely used design pattern ("LLM as
curator"), obtained with a control that costs almost nothing.

The negative result is *not* "guidelines do not help concept models". That claim was never tested and
this project cannot test it.

---

## 7. What would be the next meaningful scientific investigation?

Ordered by scientific value per unit of effort.

1. **External replication of the cost decomposition** on a second cohort with checklist-style
   annotations, or on Derm7pt+ (Nápoles et al.) which is public and MIT-licensed. Question: does the
   "no material cost" result survive a different filtering of the same benchmark? *Effort: moderate;
   data available.*
2. **A larger agent study with an explicit scale ladder.** The placebo control becomes a scientific
   instrument if you can show *where* content-sensitivity appears (3B → 7B → 14B → 70B, more draws).
   Question: at what model scale does a guideline's *content* start to matter? *Effort: high
   (compute/API budget); this is the one place where funding buys science.*
3. **Decision-sufficiency auditing as a standard.** Turn §8.4 into a reusable audit: for any CBM and
   bank, report the distribution of minimal sufficient concept subsets and whether the displayed top-k
   is sufficient. Question: how does decision sufficiency scale with bank size, and does it explain the
   gap between "faithful by construction" and "useful in practice"? *Effort: low; directly extends this
   code.*
4. **The cost of concept mediation under distribution shift.** All of the above is in-distribution.
   The clinically relevant question is whether a CBM degrades *worse* than a black box under site shift,
   which is testable with the prefix structure and with Derm7pt+ vs Derm7pt. *Effort: moderate.*
5. **Fine-tuned versus frozen encoders.** Nápoles et al. show backbone capacity is not binding when
   fine-tuning; we show domain alignment is binding when frozen. A 2×2 (frozen/fine-tuned ×
   generic/domain) would settle the interaction. *Effort: high on CPU; trivial on a GPU.*

---

## 8. One-minute answer, if asked "what did you actually contribute?"

"I measured what a concept bottleneck costs when you hold the encoder fixed and vary only the concept
layer. On 534 dermoscopy cases with repeated nested cross-validation and equivalence tests, the cost is
not detectable — every bottleneck is within 0.05 AUROC of a black box, and the point estimates are
actually positive. What does move performance is the encoder: a domain-pretrained frozen encoder adds
about 0.09 AUROC to every condition, including the black box. A two-parameter monotone head that
encodes the published seven-point rule matches a 52-parameter learned head with no AUROC loss and
better calibration on a soft bottleneck — though a permuted-weight control shows the weights
themselves don't matter, only the monotone form. I also had to correct one of my own results: what
looked like a deeply unfaithful explanation display was a sign convention in my audit. Corrected, the
display agrees with mechanism 74% of the time, and the remaining difference is a reference choice. And
the LLM agent part is a scoped negative: a 3B model responds to some guideline but cannot tell a real
guideline from a distractor."

## 9. Thirty-second answer, if asked "so what?"

"Concept mediation is nearly free on this dataset; the encoder is what you pay for. And if you report a
CBM faithfulness number, you must say which of three different things you measured — attribution,
decision sufficiency, or reference convention — because they disagree."

---

## 10. Revision 2.1 — the encoding bound, and how to defend it

**In one sentence.** The concepts a CBM consumes are not the raw annotations: they are an encoding,
and that encoding can be shown to make some cases impossible, which caps accuracy at 97.38% on this
pool and means the "annotation noise" story needs to be told more carefully than the literature
usually tells it.

**Question: what did you actually add in 2.1?**
Three things, in ascending order of importance. First, an exact independent replication of the
published rough-set census, which tells you the estimator is trustworthy before you use it. Second, a
correction: our analysed pool has *no* raw-concept inconsistency — the 12.7% figure we had written was
the pre-filter rate — so our own limitation statement was wrong, in our favour. Third, a new bound:
the three-level encoding re-introduces 13 inconsistent profiles and 14 cases that **no** concept-only
classifier can get right, so the hard ceiling is 97.38%, not 100%. A binary collapse would be 85.96%.

**Question: why does that matter?**
Because it changes where the blame goes. The true-concept head — a logistic model given the correct
concepts — reaches 90.88%. That is 6.5 points *below* the ceiling. So when we say "the learned CBM
trails the oracle by 0.15 AUROC", the oracle gap is mostly the head and the fold-wise estimation, not
the annotations. And when a practitioner reports that a coarse concept encoding cost them accuracy,
the honest attribution is the encoding, not the backbone.

**Question: isn't 97.38% just 14 cases out of 534?**
Yes — 2.6 points. That is the point: it is small enough to be invisible in a single-split experiment,
and it is a theorem rather than an estimate. Small, exact, and previously unstated is more useful than
large and unfalsifiable.

**Question: what would a sceptic attack first?**
That the bound is theirs, not ours — it is Nápoles et al.'s method applied to our pool. The defence is
the framing: we claim the replication, the encoding effect, and the gap decomposition, not rough-set
theory. The second attack is that the bound is an accuracy bound while our claims are AUROC; we say so
ourselves and never use one to support the other. The third is that we replaced a failing
pre-registered comparator; that is disclosed, the void rule is kept in the artifact, and no claim rests
on the replacement.

**Question: did you find another mistake of your own?**
Yes — the comparator just mentioned. The pre-registered "realistic ceiling" (a profile-lookup rule) is
beaten by the true-concept head, so it could not be a ceiling. That is registered as `S27-C4`. It is
the third self-correction in this project, and the pattern is consistent: the errors we find are in our
*auditing instruments*, not in the pipeline's arithmetic.

**If asked "why should I trust this number?"**
Because the same script reproduces the published census on 1,011 cases exactly, and then applies the
identical estimator to 534 cases. The estimator is validated on someone else's published result before
it is used on ours. That is the strongest form of methodological transfer available without new data.

---

## 11. Revision 2.2 — the architecture control and the external cohort

Two questions are now answerable that were not before, and one claim had to be narrowed. In defence
terms that is the best shape a revision can have, because it means the examiner's two strongest
objections have been met *and* the answers have changed what we are entitled to say.

**Question: "You never compared against the architectures the field actually uses (CEM, hybrid,
nonlinear or distilled heads). Doesn't that invalidate the cost claim?"**
No, and the test now exists rather than being conceded. All four were fitted on the same 534 cases,
the same frozen features and the same 50 folds, with the Session-24 training loop imported so that
only the architecture varies. Every contrast is equivalent at a 0.02–0.05 AUROC margin, the smallest
Holm-adjusted p is 0.13, and the design could have detected 0.018–0.025 — this is a powered null, not
an absence of evidence. Stronger still, the embedding architecture closes **3.2%** (ResNet-50) and
**10.3%** (DermLIP) of the true-concept gap, so the claim that the shortfall is upstream of the label
head survives the architecture designed to fix it.

**Question: "Is 'no cost' a property of the task or of your cohort?"**
Of the cohort — and that is a correction we made, not one that was forced on us. On PH², a different
hospital, device and annotation vocabulary, the same pipeline gives a hard-bottleneck deficit of
**−0.0264 [−0.0524, −0.0052]**. Inside the 0.05 margin, so the equivalence verdict is not refuted, but
an interval excluding zero, so "no cost" is wrong out of cohort. The defensible sentence is: *no
material cost on Derm7pt, a small detectable cost on PH², and the soft bottleneck halves it.* That is
registered as `S29-C1`.

**Question: "Then what does travel?"**
Two things, and one thing that does not. The **rule-form result travels**: a 2-parameter head encoding
the published seven-point rule matches a 22-parameter free head (−0.0025 [−0.0119, +0.0065]) on PH²,
which is the first out-of-cohort support for it. The **concept-prediction attribution does not travel**:
on PH² the true-concept reference buys **+0.0005** where it buys +0.062 to +0.150 on Derm7pt. The
explanation is in our own Session-27 result: PH²'s five-concept encoding collapses 200 cases into 21
profiles and caps accuracy at 93.50%, so there is nothing left for better concept prediction to
recover. Concept prediction binds only while the encoding retains label information. That narrows
§6.3, and it is registered as `S29-C2`.

**Question: "Isn't a 200-case cohort too small to conclude anything?"**
It is too small to conclude *equivalence*, which is why the protocol forbade that claim before the
run and why the paper calls it a consistency check with a 0.034 detection floor. It is not too small
to detect a −0.026 deficit, to show a rule-head equivalence of −0.003, or to measure an encoding
ceiling — and it is the only public dermoscopic cohort with clinician-annotated criteria other than
Derm7pt, obtained from a mirror because the official distribution point now returns 404 (`S29-D1`).

**Question: "You claimed bit-exact reproduction in revision 2.1. Now you say 3e-4."**
Correct, and we corrected it ourselves before looking at any architecture result. The ResNet-50
out-of-fold artifact is reproducible to 3e-4 in probability and 5e-5 in AUROC, not exactly; the cause
is L-BFGS's stopping tolerance on an ill-conditioned projection (three thread counts give three
different answers, none matching the file); the DermLIP artifact is bit-exact at 2.3e-13. No verdict
moves — every interval is two orders of magnitude wider — but the word "bit-exact" is retracted for
that arm and registered as `S28-C1`.

**One-sentence defence of the revision.** The strongest architecture test the literature offers
leaves the decomposition intact, and the first external cohort shows exactly which parts of it are
properties of the world and which are properties of the encoding.
