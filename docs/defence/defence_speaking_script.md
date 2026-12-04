# Defence speaking script

**Deck:** `docs/defence/Concept_CBM_Defence_Presentation.pptx` (27 slides)
**Target:** 15–18 minutes, leaving 10–15 minutes for questions
**Pace:** about 130 words per minute. The script below is roughly 2,300 words; if you speak it
without pauses it is about 18 minutes.

> **Before you start:** open the manuscript at the verdict table (§2.1), the results (§7), and the
> limitations (§11). Have a terminal at the repository root with `.venv` available. Do not run a
> full retrain.

---

## Slide 1 — Title (0:00–0:30)

> "Good morning. My project asks a practical question about explainable machine learning in
> dermatology: if we let a language-model agent edit a clinical concept bank under a published
> guideline, does the resulting concept-bottleneck model get better — and can we trust its
> explanations?
>
> The short answer is no to the first, and only partly to the second. The contribution is a
> rigorous negative result, three scoped findings that survived, and an audit method that shows
> where the evidence can and cannot be trusted."

**Transition:** "Let me give you the whole project on one slide."

---

## Slide 2 — Executive summary (0:30–1:45)

> "The question is whether guideline-conditioned agent editing produces a better concept
> bottleneck: better concepts, better coverage, better classification, and faithful explanations.
>
> The design is deliberately conservative. The protocol was preregistered. There are seven bank
> conditions and ten seeds. The encoder and the splits are frozen. The primary test set is 80
> cases.
>
> The finding is that the central premise is not supported. The primary contrast is not
> identifiable: three factors vary together, and the unconstrained bank is empty. Classification
> is not distinguishable from a black-box probe: minus 0.0477 AUROC, with a confidence interval
> that includes zero. And the agent responds to some guideline, not to its content.
>
> Three findings did survive. A domain-pretrained encoder improved concept accuracy by about
> 0.10. Corrective concept interventions beat matched decoys by 0.28 log-loss. And pruning seven
> concepts to three changed AUROC by only minus 0.0034. I will take each of those in turn."

**Transition:** "First, why this problem matters."

---

## Slide 3 — Motivation (1:45–3:00)

> "A concept bottleneck predicts human-readable concepts first, then the label from those
> concepts. In dermoscopy the concepts are not invented by the model — they are the seven-point
> checklist: pigment network, streaks, pigmentation, regression structures, dots and globules,
> blue-whitish veil, and vascular structures.
>
> That is attractive because the explanation is structurally part of the model. But it also means
> the bottleneck is only as good as the concept bank. If the bank is wrong, incomplete, or
> redundant, the explanation is wrong even when the prediction is right.
>
> Recent work automates concept selection with vision–language models and LLMs. What has not been
> tested is whether a clinical guideline should steer that automation, under a preregistered
> protocol. That is the gap. And the failure mode is real: an agent can produce a bank that looks
> plausible and is worse than the fixed checklist."

**Transition:** "That gives three separate questions."

---

## Slide 4 — Problem statement (3:00–3:45)

> "The first question is whether it helps: concept quality, coverage, redundancy, classification.
> The second is whether the explanation is faithful — not just self-consistent, but actually
> reflecting the model's computation. The third is whether the evidence is credible enough that a
> negative answer can be believed.
>
> The third question is why the project spends so much effort on preregistration, frozen
> artifacts, access counters, and independent audits. A negative result is only useful if the
> study was capable of finding a positive one."

**Transition:** "Here is how the hypotheses and research questions were set up."

---

## Slide 5 — Research objectives (3:45–4:45)

> "There are five hypotheses and five research questions, and every one has a frozen verdict. Four
> are confirmed: the intervention effect and the pruning reduction, each under a hypothesis and a
> research-question name. Two are not identifiable: H2 and RQ2. One is not confirmed: RQ5. Two are
> inconclusive: H5 and RQ1. One is not testable: H1, because the margin was withdrawn before
> testing.
>
> The important line at the bottom is this: zero hypotheses were tested and rejected. The study
> did not turn a non-identifiable result into a rejection, and it did not turn a precision failure
> into a positive."

**Transition:** "The gap is narrow, and I state it narrowly."

---

## Slide 6 — Literature and gap (4:45–5:30)

> "The literature base is concept bottleneck models — Koh et al., Oikarinen et al. — concept
> automation with vision–language models such as ConceptCLIP, CBVLM, and MedCBR, concept
> intervention work by Thapa et al., and the Derm7pt dataset itself, including the 2026 rough-set
> analysis of its concept inconsistencies.
>
> The gap is this: in the scan I performed, no prior work conditions an LLM agent's concept-bank
> editing on an explicit guideline text while auditing the resulting trace under preregistration.
> I do not claim a systematic review. Twelve of fourteen references were verified by exact
> identifier, and none is unverified."

**Transition:** "So what did I actually build?"

---

## Slide 7 — Methodology (5:30–6:45)

> "The prediction pathway is frozen. Images go through a ResNet-50, a PCA fitted on training data
> only, one concept head per concept, and a label head that consumes only the concept tensor. The
> label head never sees the image features — that is verified dimensionally and behaviourally, by
> reconstructing the logits from the concept distribution alone.
>
> The only manipulated variable is the concept bank in panel B: the clinical guideline, the LLM
> agent, and the pruning rules. The explanation trace in panel C is audited separately.
>
> C0 is the one declared feature-to-label path, and that is its purpose: it is the black-box
> comparator."

**Transition:** "The conditions are where the design gets specific."

---

## Slide 8 — Experimental conditions (6:45–7:45)

> "There are seven realized conditions. C0 is the black-box probe. C1 is the fixed seven-concept
> checklist. C2 is unconstrained agent authoring. C3 is guideline-conditioned editing. C4 is the
> unedited twin of C3. X1 and X2 are the single-factor attribution arms.
>
> Two structural facts matter. First, C1 and C4 are the same model, and C3 and X1 are the same
> model: identical banks and byte-identical checkpoints. Those contrasts are unavailable by
> construction, not measured zeros. Second, C2's committed bank is empty. The unconstrained agent
> authored no concept with an annotated counterpart, so the condition is unevaluable and no
> substitute bank is used.
>
> That second fact is why the headline hypothesis is not identifiable."

**Transition:** "The agent itself is worth one slide."

---

## Slide 9 — The intervention (7:45–8:45)

> "The agent is a local qwen2.5:3b model at temperature zero. It produced 53 calls and 737
> decisions, with three recorded validation failures and retries. Every call has a prompt hash and
> a model identity; the provenance audit passes eight structural checks.
>
> The left panel shows the guideline effect on authoring. With a guideline, the agent retains
> about 6.3 annotated concepts per draw; without one, about 0.3. That is plus 6.0 per draw, and it
> is positive in ten out of ten draws.
>
> But the right panel is the important one. When I replace the real guideline with an unrelated
> distractor of identical shape, the output is not distinguishable — p equals 0.4. The agent
> responds to some guideline, not to its content. That bounds what this pipeline can claim at this
> model scale."

**Transition:** "That is the method. Now the data."

---

## Slide 10 — Dataset and preprocessing (8:45–9:45)

> "The dataset is Derm7pt: about a thousand dermoscopic images with seven-point annotations. It is
> public and de-identified. There are no patient identifiers, so patient-level independence is
> unavailable, not established.
>
> Three data decisions are declared. First, nine rows carry a clinical image in the dermoscopic
> column; seven are in the primary pool and are excluded, taking 616 to 609. Second, strategy C
> removes 75 benign cases whose concept profiles are internally inconsistent, while keeping every
> melanoma, taking 609 to 534. Third, the official test split was read repeatedly during
> debugging, so it is reporting-only and never used for selection.
>
> The primary splits are 374 training, 80 validation, and 80 test. Every concept metric describes
> the filtered set; the unfiltered numbers are reported separately."

**Transition:** "The protocol is what makes the negative result credible."

---

## Slide 11 — Protocol and statistics (9:45–10:45)

> "The protocol was frozen before evaluation: conditions, banks, endpoints, and decision rules.
> The primary inference is a paired bootstrap with 2,000 resamples and a two-sided 95% interval.
>
> The H1 non-inferiority margin was withdrawn before testing. The 80-case split cannot attain a
> 0.02 margin, and a 0.02 margin would need about 1,354 cases for 80% power. At a 0.05 margin the
> interval includes the margin, so non-inferiority is not demonstrated. Either way, it is not a
> rejection.
>
> E3 had its own protocol and freeze file, with exactly one test read after the freeze. Multiplicity
> is handled with Holm across the 30-test secondary family. And p equal to 1e-12 is a recorded
> floor, not a measured probability.
>
> This is what makes a negative result credible: the rules were fixed before the answer was seen."

**Transition:** "The endpoints are four families."

---

## Slide 12 — Evaluation (10:45–11:30)

> "Classification is AUROC on the 80 test cases. Concept quality is per-concept level accuracy,
> paired where the heads are shared and macro where the banks differ. Bank structure is coverage
> and redundancy. Explanation is the mechanistic audit: arithmetic closure, display sufficiency,
> rank agreement, and necessity.
>
> One thing I want to be precise about: this is not a human plausibility study. Faithfulness here
> means mechanistic trace consistency under tested tensor interventions. Nothing more."

**Transition:** "Here is the headline result."

---

## Slide 13 — Verdict matrix (11:30–12:15)

> "Every element has a verdict. Four are confirmed. Two are not identifiable. One is not
> confirmed. Two are inconclusive. One is not testable. And none was tested and rejected.
>
> The confirmed ones are the intervention effect and the pruning reduction. The pruning verdict is
> confirmed as a reduction, not as equivalence — I will come back to that. The non-identifiable
> ones are H2 and RQ2, for the structural reasons I described. The not-confirmed one is RQ5: the
> computational half of the trace claim is confirmed, but the manual half was never defined."

**Transition:** "The classification result is the most intuitive place to start."

---

## Slide 14 — Classification (12:15–13:15)

> "The edited bank reaches 0.6972 AUROC. The fixed seven-concept bank is essentially identical at
> 0.7002. The black-box probe reaches 0.7452. The difference is minus 0.0477 with a 95% interval
> from minus 0.119 to plus 0.011 — it includes zero.
>
> So the bottleneck is not distinguished from the black box, and the edited bank is not
> distinguished from the fixed bank. But the most robust negative fact is the gap to the dataset's
> own seven-point rule: 0.9443. Every learned bottleneck sits about two tenths of AUROC below the
> annotation rule it was built to approximate.
>
> I am careful with the word 'equivalent'. The interval is 0.0978 wide against a 0.02 margin. It
> cannot exclude the margin however it is centred. So the correct claim is 'not distinguished',
> not 'equivalent'."

**Transition:** "Why is the headline hypothesis not even identifiable?"

---

## Slide 15 — Why H2 is not identifiable (13:15–14:00)

> "Two reasons. First, the preregistered C3-versus-C2 contrast changes three things at once:
> whether a guideline was supplied, the generation mode, and the seed bank. Even with unlimited
> data, you could not attribute a difference to the guideline. Second, and decisively, C2's
> committed bank is empty. There is no concept vector and no downstream quantity to compare.
>
> The correct conclusion is not identifiable, not no effect. What we can say is that the guideline
> changes what the agent writes. That is a separate, measured authoring effect. This is a
> structural limit of the design at this model scale. Re-running the same pipeline would not make
> the contrast identifiable."

**Transition:** "The first scoped positive is the encoder follow-up."

---

## Slide 16 — E3 encoder (14:00–15:00)

> "A frozen domain-pretrained DermLIP ViT-B/16 improved mean per-concept accuracy by plus 0.104
> over a fresh ResNet-50 control, with a 95% interval from plus 0.054 to plus 0.163. The control
> reproduces the shipped representation bit-exactly, so the comparison really isolates the
> encoder. The preregistered rule was met: interval low above zero, point estimate at least plus
> 0.05.
>
> The scope is one encoder, one dataset, no fine-tuning. This is post-hoc relative to the original
> proposal and does not reclassify H2 or RQ2. It suggests the representation limit is at least
> partly a pretraining-domain limit, not a bank-composition limit."

**Transition:** "The second scoped positive is the intervention endpoint."

---

## Slide 17 — Intervention (15:00–15:45)

> "If you correct a concept the model got wrong, the target loss improves more than if you apply a
> matched decoy intervention. The contrast is plus 0.2816, with a 95% interval from plus 0.162 to
> plus 0.404. The null is exact: it is zero if the head ignores the concept vector. So the concepts
> really do carry label-relevant signal.
>
> But the preregistered minimum practical effect is resolved in only one of ten conditions. The
> primary C3 minimum detectable effect is 0.1696, above the 0.05 threshold. So this confirms the
> mechanism, not the magnitude. It is a statement about head responsiveness, not clinical value."

**Transition:** "The third scoped positive is pruning."

---

## Slide 18 — Pruning (15:45–16:30)

> "Pruning seven concepts to three changed AUROC by minus 0.0034, with an interval from minus 0.049
> to plus 0.038. That sounds like a free lunch, but the interval is wider than the 0.02 resolution
> floor, so I do not claim equivalence.
>
> Coverage falls from 1.000 to 0.429. Under a one-to-one concept–criterion mapping, coverage is
> identically bank size over seven. It is a bank-size fact, not a curation-quality measure. And the
> pruning decisions are fragile: five of seven flip under validation resampling.
>
> The honest statement is compactness at no detected accuracy cost, with a real coverage cost."

**Transition:** "The last result is the one I find most interesting methodologically."

---

## Slide 19 — Faithfulness (16:30–17:30)

> "The stored explanation trace is arithmetically exact. Under intervention, the maximum residual
> is 7.77 times ten to the minus sixteen, well below the 10⁻¹² tolerance. The audit read one test
> feature file and zero test label files.
>
> But the displayed ranking of concepts does not track the model's masked-concept effects. Top-1
> agreement is 0.025, against a null of 0.329. The mean Kendall tau is minus 0.533.
>
> This is not a mechanism violation. It is a presentational property: the intercept convention and
> the neutral reference move ranks. But that is exactly why the trace should not be read as a
> causal importance ranking. A trace can be perfectly self-consistent and still mislead about why
> the model decided. That is the caution for every concept-bottleneck explanation."

**Transition:** "So what does the project contribute?"

---

## Slide 20 — Contributions (17:30–18:30)

> "Four contributions. First, a negative result that is enforced by the method, not asserted after
> the fact. The premise fails by the study's own preregistered rules.
>
> Second, an encoder follow-up with a frozen decision rule that survives. Third, an intervention
> endpoint and a pruning endpoint, both scoped. Fourth, an audit of the audit: exact trace closure
> coexists with rank disagreement, and the evidence chain itself was independently re-derived and
> corrected.
>
> I do not claim clinical validity, deployment, human plausibility, or general encoder superiority."

**Transition:** "The limitations are part of the argument, not an afterthought."

---

## Slide 21 — Limitations (18:30–19:30)

> "The sample is small: 80 test cases and 23 melanomas. The H1 margin is unattainable at this size.
> There are no patient identifiers, and directory prefixes carry label signal, so the effective
> sample is smaller than 80. The strategy-C filter is a declared design choice that changes the
> magnitudes. The agent is a three-billion-parameter local model, so the result is about this
> pipeline, not about clinical guidelines in general. Several analyses were never executed. And the
> DermLIP licence question is separate from the science.
>
> The manuscript lists all of these in §11. None of them changes the negative core; several of them
> bound what the positives can claim."

**Transition:** "If I had more time—"

---

## Slide 22 — Future work (19:30–20:15)

> "The first priority is statistical power: a test set large enough to answer the non-inferiority
> question. The second is identification: a factorial design that separates guideline, generation
> mode, and seed bank. The third is a stronger agent and a guideline with criterion definitions.
> The fourth is a human plausibility study, because that is the only thing that would let the
> explanation claim move beyond mechanistic consistency. The fifth is a broader encoder comparison
> under the same freeze discipline.
>
> The first two are prerequisites. Without them, a stronger agent or a prettier explanation would
> not answer the question."

---

## Slide 23 — Conclusion (20:15–21:00)

> "To conclude: the premise failed, and the evidence is stronger because the study was designed to
> let it fail.
>
> Guideline-conditioned agent editing did not show a supported advantage. The contrast is not
> identifiable, and classification is not distinguished from a black box. Three scoped findings
> survived: the encoder effect, intervention faithfulness, and pruning compactness. And the trace is
> arithmetically exact but presentationally rank-inconsistent, which is a caution for every
> concept-bottleneck explanation.
>
> The durable contribution is the method: preregistration, frozen evidence, access counters, and
> corrections that stay visible.
>
> Thank you. I welcome questions on the design, the statistics, the implementation, and the limits."

---

## Slide 24 — Questions (21:00+)

Use the bridge:

> "I have backup slides on the H1 margin, the reproduction evidence, and the key numbers. Where
> would you like to start?"

Then follow the viva guide. Do not read from the slides. Answer the question, give the number,
name the limit, stop.

---

## Slides 25–27 — Backup

Use only if asked.

**Slide 25 — H1 as not testable:** "The margin was withdrawn before testing. At 0.02, the point
estimate is already outside the margin; at 0.05, the interval includes it. Either way,
non-inferiority is not demonstrated, and that is not the same as inferiority."

**Slide 26 — Evidence chain:** "Every linear endpoint was independently re-derived. The verifiers
are read-only. An isolated 15-stage rerun reproduced the artifacts. The full suite reports 788 passed and 2 skipped by design
on a clean tree, with zero failures. The audit also records what could go wrong: `C1_nn` run variance, the environment-lock
delta, the DermLIP licence, and nine analyses that were never executed."

**Slide 27 — Key numbers:** point to the table. "Every value is traceable to the file in the third
column and to the manuscript."

---

## Timing plan

| Section | Slides | Time |
|---|---|---|
| Opening and summary | 1–2 | 1:45 |
| Background and gap | 3–6 | 3:45 |
| Method | 7–12 | 6:00 |
| Results | 13–19 | 6:15 |
| Contributions, limits, future, conclusion | 20–23 | 3:30 |
| **Total** | | **~21:15** |

If you have 15 minutes, cut slides 6 (literature), 12 (evaluation), and 22 (future work) to one
sentence each. The core sequence is 2, 3, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23.

## Delivery notes

- **Pause after the headline negative.** Let it land before listing the positives.
- **Do not apologise for the negative result.** It is the contribution.
- **Use the numbers, then the limit.** "0.6972 versus 0.7452, interval includes zero — so not
  distinguished, not equivalent."
- **If a slide fails,** move to the manuscript. The deck is a support, not the evidence.
- **If you are running long,** skip the backup slides and the future-work detail; never skip the
  limitations.
