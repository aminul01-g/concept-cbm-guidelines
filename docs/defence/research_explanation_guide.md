# Research explanation guide

**How to explain this project without jargon — and without over-claiming.**

This guide is for the moment before the slides, when someone asks "what is your project about?"
It gives a 2-minute introduction, a 10-question framework, a whiteboard version, and the sentences
to avoid.

---

## 1. The 2-minute introduction (word-for-word)

> "Concept bottleneck models are a way of making a model explain itself. Instead of going straight
> from an image to 'melanoma' or 'not melanoma', the model first predicts a set of human-readable
> concepts — in dermoscopy, the seven-point checklist — and then predicts the diagnosis from those
> concepts. The explanation is therefore built into the model, not added afterwards.
>
> The catch is that the concept layer is only as good as the concept bank. If the bank is wrong,
> incomplete, or redundant, the explanation is wrong even when the prediction is right. Recent work
> uses large language models to automate concept selection. My question was: if we give the agent
> the clinical guideline, does it produce a better concept bank?
>
> I built a frozen pipeline and preregistered seven bank conditions, ten seeds, the endpoints, and
> the decision rules. The agent was a small local model, and every call and edit was logged. The
> headline is negative. The main comparison is not identifiable — it changes three things at once,
> and the unconstrained bank ends up empty. The edited bank is also not distinguishable from a
> black-box probe: 0.6972 versus 0.7452 AUROC, a difference of −0.0477 with an interval that
> includes zero. And every learned bottleneck trails the dataset's own seven-point rule by about
> 0.205 AUROC.
>
> Three findings survived. A domain-pretrained encoder improved concept accuracy by about 0.10
> against a bit-exact control. Corrective concept interventions beat matched decoys by 0.28
> log-loss, so the concepts do carry signal. And pruning seven concepts to three changed AUROC by
> only −0.0034, though it cost coverage and the pruning decisions are fragile.
>
> The last part is the faithfulness audit. The explanation trace is arithmetically exact —
> residuals below 10⁻¹⁵ — but the displayed ranking of concepts does not match the model's actual
> masked-concept effects. Top-1 agreement is 0.025. So a trace can be perfectly self-consistent and
> still mislead about why the model decided. That is the caution I would take away.
>
> The contribution is a rigorous negative result, three scoped positives, and an audit method that
> keeps the evidence honest."

**Delivery notes:** about 420 words, 2 minutes at a measured pace. Pause after "The headline is
negative." Do not rush the three positives; they are what make the project a contribution rather
than a failed attempt.

---

## 2. The 10-question framework

Answer these in order and you can explain the whole project at any depth.

### 2.1 What is my research about?

A controlled test of whether clinical-guideline conditioning plus LLM-agent editing improves a
concept bottleneck model for dermoscopic melanoma triage, and whether the resulting explanations
are faithful.

### 2.2 Why did I select this problem?

Because concept bottlenecks are promoted as explainable by construction, but their explanation
depends entirely on the concept bank. LLMs make bank curation cheap; guidelines are an obvious
source of domain constraint; and nobody had tested the combination under preregistration with a
trace audit. The failure mode is real: an agent can produce a plausible bank that is worse than
the fixed checklist.

### 2.3 What gap did I identify?

In the literature scan, no prior work conditions an LLM agent's concept-bank editing on an
explicit guideline text while auditing the resulting CBM's decision trace under preregistration.
The claim is bounded: "not found in the scan", not "does not exist".

### 2.4 What did I actually do?

I built a frozen pipeline (ResNet-50 → PCA → concept heads → label head), created seven bank
conditions, ran a local LLM agent to author or edit banks under guideline-on and guideline-off
conditions, evaluated classification and concept quality on an 80-case test set, audited the
explanation trace mechanistically, and had the evidence independently re-derived.

### 2.5 How does the methodology work?

The image representation is frozen. The only manipulated variable is the concept bank. Concept
heads and label heads are fitted identically across conditions. The test split is read once after
the freeze. The agent's outputs are logged, validated, and pruned by deterministic rules — not by
the LLM. The audit recomputes the trace from the checkpoints and compares displayed rankings with
masked-concept effects.

### 2.6 What results did I obtain?

The central premise is not supported. H2/RQ2 are not identifiable; C3−C0 is −0.0477 [−0.119,
+0.0107]; the best-subset ceiling is +0.0336, below the resolvable margin; every bottleneck trails
the rule by about 0.205 AUROC. E3 is +0.104167; H3 is +0.2816; pruning is −0.0034. The trace is
arithmetically exact but rank-inconsistent (top-1 0.025).

### 2.7 What is my actual contribution?

1. A preregistered negative result on a question the literature assumes is positive.
2. An encoder follow-up with a frozen decision rule.
3. An intervention endpoint and a pruning endpoint, both scoped.
4. An audit method showing that arithmetic exactness and explanatory usefulness are different
   properties.

### 2.8 Why does the contribution matter?

Because it prevents the field from assuming that guideline-conditioned agent curation is a free
improvement. It also gives a reusable evaluation pattern: freeze the conditions, make the contrast
identifiable, report unevaluable conditions as unevaluable, and audit the display against model
behaviour.

### 2.9 What are the limitations?

Small test set (80 cases), no patient identifiers, prefix confounding, a declared filtering choice
that changes magnitudes, a small local agent, several analyses not executed, and an unresolved
third-party licence. The manuscript lists all of them in §11.

### 2.10 What would I improve with more time?

Scale the test set, make the contrast identifiable with a factorial design, use a stronger agent
and a richer guideline, and add a human plausibility study. The first two are prerequisites; the
last changes what "faithful" can mean.

---

## 3. The whiteboard version

Draw this in 30 seconds:

```
image ──► frozen encoder ──► PCA ──► concept heads ──► label head ──► prediction
                                              ▲
                                              │
                         guideline ──► LLM agent ──► concept bank
                                              │
                                              ▼
                                      explanation trace
                                              │
                                      mechanistic audit
```

Then write four numbers:

```
C3 0.6972     C0 0.7452     rule 0.9443     E3 +0.104
```

Then say: "The bank is the only thing I change. The model is frozen. The rule is the ceiling. The
negative result is the gap."

---

## 4. Analogies that work

- **Concept bottleneck:** a radiologist who first writes down the findings, then makes the
  diagnosis from the findings. If the findings are wrong, the diagnosis is wrong even if the
  handwriting is neat.
- **Coverage = bank size / 7:** a checklist with three of seven boxes is not "43% accurate"; it is
  missing four boxes. Coverage measures completeness, not correctness.
- **Pruning:** removing four of seven instruments from a toolbox. The remaining three may still do
  the job, but you have fewer tools and no guarantee they are the right ones.
- **Faithfulness:** a receipt can add up perfectly and still itemise the wrong purchase. Arithmetic
  closure is the receipt adding up; rank agreement is whether the items are the ones that actually
  drove the price.
- **Not identifiable:** a recipe tested by changing the oven, the flour, and the baking time at
  once. Even if the cake is better, you cannot say which change did it.

---

## 5. What not to say

| Don't say | Say instead |
|---|---|
| "The CBM is worse than the black box." | "The CBM is not distinguished from the black box at this sample size; the interval includes zero." |
| "Guidelines don't help concept curation." | "In this pipeline, at this model scale, guideline conditioning did not show a supported advantage." |
| "The agent failed." | "The agent changed what it wrote (+6.0 concepts per draw), but the downstream bank did not improve." |
| "The explanation is faithful." | "The trace is mechanically consistent; its displayed ranking is not faithful to masked-concept effects." |
| "The result is negative, so the project failed." | "The premise failed; the evidence is stronger for it." |
| "We proved equivalence." | "We did not demonstrate a difference; the interval is too wide for equivalence." |
| "The p-value is 1e-12." | "The recorded p is a floor marker; the bootstrap cannot resolve below 0.001." |
| "The model is 70% accurate." | "Test AUROC is 0.6972; accuracy is not the endpoint and the class balance is about 29%." |

---

## 6. The 30-second version for a non-specialist

> "I tested whether a language model, guided by a clinical checklist, can build a better
> explainable model for skin-cancer triage. It cannot, in my experiments. But I showed exactly why,
> and I found three smaller things that do work. The main lesson is that an explanation can look
> consistent and still be misleading, so we need to audit explanations against the model's actual
> behaviour."

---

## 7. The 10-second version

> "I tested guideline-guided LLM curation of concept bottlenecks. The premise did not hold, but the
> study shows where the real limit is and how to audit the explanations."

---

## 8. Bridging from the explanation to the defence

After the 2-minute introduction, the natural next sentence is:

> "I can go deeper on the design, the statistics, the implementation, or the limitations —
> whichever is most useful."

That gives the panel a choice and signals that you are not reciting a fixed script. Keep the
manuscript open at the verdict table (§2.1) and the results (§7).
