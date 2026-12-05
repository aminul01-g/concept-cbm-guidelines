# Revision 2.0 — what changed in the defence materials

**Use this note with `Revision2_Defence_Deck.pptx`.** The v1.0 deck
(`Concept_CBM_Defence_Presentation.pptx`) is preserved unchanged as the examination record for the
original hypotheses. Where the two disagree, revision 2.0 governs, and the reason is registered in
`reports/session24_corrections.json`.

---

## 1. Which deck to present

| Situation | Deck | Manuscript |
|---|---|---|
| Current claims, viva under revision 2.0 | `Revision2_Defence_Deck.pptx` (15 slides) | `paper/manuscript_v2.pdf` |
| Historical record of the v1.0 study | `Concept_CBM_Defence_Presentation.pptx` (26 slides) | `paper/manuscript.pdf` |

If the examiner holds the v1.0 manuscript, say at the start: *"The v1.0 document is preserved as the
record of what was executed. An audit afterwards showed that its central classification contrast was
under-powered and that one of its audits had a sign error. I re-ran the central question on all 534
labelled cases and corrected the record; the current manuscript is revision 2.0."*

---

## 2. Slide-level changes

| v1.0 slide content | Revision 2.0 replacement |
|---|---|
| "Classification is not distinguishable from the black-box probe (−0.0477, 95% CI [−0.119, +0.011])" | "Concept mediation costs **+0.0037 [−0.0212, +0.0295]** at n = 534; **equivalent at a 0.05 margin**; the 0.02 margin is unresolved and we say so." |
| "Every learned bottleneck trails the dataset's rule by 0.2052" | "Rule 0.9533 vs learned 0.8081 (ResNet-50) and 0.8958 (DermLIP): a gap of 0.145 and 0.058, dominated by the encoder." |
| "The CBM is not distinguished; no equivalence claim" | Equivalence *is* now claimed at 0.05, with a power statement (0.036 / 0.023 resolvable; 1,774 / 688 cases for 0.02) and a margin translated into balanced accuracy (1.4–4.7 points). |
| "Displayed rankings do not track masked effects: top-1 0.025, τ −0.533" | "**Correction:** that statistic compared a supporting contribution with a post-masking change. Corrected: top-1 **0.7375**, τ **+0.533**; the two orientations agree 0/80 times on top-1, which is the tell." |
| "No patient identifiers; directory prefixes carry label signal; effective n smaller" | "The prefix is Derm7pt's **diagnosis-coded source folder** (Cramér's V 0.584 vs the label; mean dominant-diagnosis share 0.479). It does not create an image-only leakage channel; prefix-majority accuracy is +0.050 over the class prior out-of-sample. Patient-level independence remains unavailable because no identifier exists." |
| "Contributions: negative result + audit machinery" | "Contributions: (1) powered cost measurement, (2) factorial decomposition, (3) guideline-as-structure head with a permuted control, (4) corrected attribution audit, (5) scoped agent negative with a placebo control." |
| "H1 margin withdrawn before testing" | "H1 re-asked as RQ-A at power with declared margins; the withdrawal is no longer the end of that thread." |

## 3. Answers that must change in the viva

| Question | Old answer | New answer |
|---|---|---|
| "Is the CBM worse than the black box?" | "Not distinguished on 80 cases." | "Not materially worse: +0.004 AUROC, equivalent at 0.05 on 534 cases with two encoders; the 0.02 margin needs ~1,774 cases and I do not claim it." |
| "Isn't a faithfulness finding your strongest result?" | "Yes — exact closure with 0.025 rank agreement." | "No. That was a sign convention in my audit. Corrected, agreement is 0.74; what survives is the distinction between additive attribution, decision sufficiency and reference convention." |
| "What is the binding constraint?" | "Concept prediction is upstream — 0.205 gap to the rule." | "The encoder: +0.087 to +0.109 AUROC on every condition. Annotation noise sets the ceiling (0.958); the encoder sets the distance to it (0.808 → 0.896)." |
| "Did the guideline agent help?" | "No — the premise failed." | "The agent changes what it writes (+6.0 concepts per draw) but cannot distinguish the real guideline from a matched distractor (p = 0.4). That is a claim about a 3B model at ten draws, not about guidelines. At the model level, a 2-parameter monotone rule head is equivalent to a learned head — though permuted weights are equally good, so the *form* helps, not the content." |
| "What is your contribution?" | "A preregistered negative result and an audit method." | "A powered measurement and decomposition of the cost of concept mediation, a structural alternative that is free in AUROC, and a correction that changes how CBM faithfulness should be reported." |

## 4. Figures and numbers to have open

- `reports/session24_powered/FINDINGS.md` — the one-page result summary.
- `reports/session24_powered/analysis_r50.json` — contrasts, TOST, Holm, power.
- `reports/session24_powered/cross_encoder.json` — encoder effects and DiD.
- `reports/session25_attribution/attribution_results.json` — both orientations, reference table,
  decision sufficiency.
- `reports/session26_metadata/metadata_audit.json` — prefix evidence.
- `reports/session24_corrections.json` — the eight corrections.

## 5. What not to say

- Do not say "concept bottlenecks cost nothing" without "on Derm7pt, at a 0.05 margin".
- Do not say "guidelines do not help concept models". The agent null is about one model; the rule head
  result is about form, not content.
- Do not say "the explanations are faithful" without naming which of the three objects you mean.
- Do not say "the v1.0 paper was wrong" — say which estimate was under-powered, and that both are
  reported.

---

## 6. Revision 2.1 (Session 27) — slide-level note

**One new slide's worth of content**, and one corrected limitation. If the deck is presented as-is, the
speaker must say the correction verbally; the deck itself still says "revision 2.0" and that is not
wrong, only incomplete.

| Topic | Say this | Do not say this |
|---|---|---|
| Pool consistency | "Our analysed pool has **no** raw-concept inconsistency — our own filter removed those cases; the 12.7% figure in the 2.0 write-up was the pre-filter rate." | "Our pool is 12.7% inconsistent." |
| The ceiling | "The three-level encoding we feed the model caps any concept-only classifier at **97.38%** accuracy — 14 cases are impossible. A binary encoding would cap it at 86%." | "Annotation noise caps our model." |
| `OR7` | "`OR7` is a fitted head on true concepts, so it is a *reference*, not a ceiling. It reaches 90.88%, 6.5 points below the bound." | "`OR7` is the ceiling." |
| The external check | "We reproduce Nápoles et al.'s published census exactly before using their estimator on our pool. That is the validation gate." | "We invented a new bound." |
| If asked about the self-correction | "The comparator I pre-registered for the oracle gap turned out not to be an upper bound — the true-concept head beat it — so I voided the rule and kept the record." | Silence, or presenting the 6.5-point decomposition as pre-registered. |

**Deck status.** The existing `Revision2_Defence_Deck.pptx` is accurate for revision 2.0's claims and
does not contain a false statement about 2.1; it simply lacks §6.8. Regenerating the PPTX was not
possible on this machine (no LibreOffice render path), so the update note carries the delta instead of a
rebuilt deck. Do not present the "annotation noise" limitation slide without the verbal correction above.
