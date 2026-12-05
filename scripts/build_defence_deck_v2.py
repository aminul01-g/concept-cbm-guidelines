#!/usr/bin/env python
"""Build the revision-2.0 defence deck.

The v1.0 deck (`Concept_CBM_Defence_Presentation.pptx`) reports claims that revision 2.0 supersedes
(the 80-case classification contrast, the S1 rank statistic, the "prefix confound"). It is preserved
unchanged as the historical record. This script builds the companion deck that matches the new
evidence, reusing the v1.0 layout helpers so both decks look like one series.

Usage: .venv/bin/python scripts/build_defence_deck_v2.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import PP_ALIGN  # noqa: E402
from pptx.util import Inches  # noqa: E402

import build_defence_deck as base  # noqa: E402  (layout helpers, reused deliberately)

OUT = ROOT / "docs" / "defence" / "Revision2_Defence_Deck.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)
TOTAL = 15

INK, NAVY, TEAL, AMBER, RED, GREEN, GREY, LIGHT, WHITE = (
    base.INK, base.NAVY, base.TEAL, base.AMBER, base.RED, base.GREEN, base.GREY, base.LIGHT,
    base.WHITE)


def _frame(prs, kicker, title):
    number = len(prs.slides) + 1
    s = prs.slides.add_slide(prs.slide_layouts[6])
    base._title(s, kicker, title, number, "Revision 2.0")
    return s


def slide_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    base._set_bg(s, NAVY)
    base._rect(s, 0, 0, 0.18, base.H, AMBER)
    base._text(s, 0.9, 1.5, 11.4, 0.4, "RESEARCH MANUSCRIPT · REVISION 2.0", size=13,
               color=base.TEAL_L, bold=True)
    base._text(s, 0.9, 2.05, 11.2, 2.0,
               "What does a concept bottleneck cost?", size=42, color=WHITE, bold=True,
               spacing=0.95)
    base._text(s, 0.9, 3.55, 10.6, 1.5,
               "A powered decomposition on Derm7pt · a corrected attribution audit · "
               "a scoped negative for guideline-conditioned LLM curation",
               size=15, color=base.TEAL_L)
    base._text(s, 0.9, 5.6, 10.0, 0.9,
               "Aminul · 5 December 2026\nSupersedes v1.0 for claims; v1.0 is preserved for the record",
               size=11.5, color=base.MID)
    base._notes(s, "This deck accompanies revision 2.0 of the manuscript. The v1.0 deck is kept "
                   "unchanged as the historical record. Where a slide here contradicts a v1.0 slide, "
                   "this one governs, and the correction register says why.")


def slide_what_changed(prs):
    s = _frame(prs, "Why there is a revision", "An audit found that the main question had been asked on 80 cases, not 534")
    base._bullets(s, 0.75, 1.95, 5.9, 4.6, [
        "v1.0: classification contrast measured once, on an 80-case split → 95% interval ±0.065 AUROC",
        "The repository held 534 labelled cases the whole time",
        "The same audit found a sign-convention defect in our own faithfulness check",
        "And that the 'prefix confound' is Derm7pt's diagnosis-coded folder, not a patient or site ID",
    ], size=15)
    base._panel(s, 7.0, 1.9, 5.6, 4.7)
    base._stat(s, 7.3, 2.05, 5.0, "534", "labelled cases available; the v1.0 contrast used 80", base.AMBER, 30)
    base._stat(s, 7.3, 3.15, 5.0, "±0.065", "half-width of the v1.0 interval, against effects of 0.02–0.05", base.RED, 30)
    base._stat(s, 7.3, 4.25, 5.0, "8", "corrections registered, one of them to our own audit", base.TEAL, 30)
    base._notes(s, "The honest framing is that the previous conclusion was a statement about 80 cases, "
                   "not about concept bottlenecks. I re-asked the question with all 534 cases, paired "
                   "equivalence tests and a declared margin. The audit also caught two errors of ours; "
                   "both are registered and both are in this deck.")


def slide_design(prs):
    s = _frame(prs, "Design", "Hold the encoder and the folds fixed; vary only the concept layer")
    base._table(s, 0.7, 1.95, 11.9, [
        ["Element", "Specification", "Why"],
        ["Cases", "534 (strategy-C pool), 149 melanoma", "all legitimately labelled data"],
        ["Validation", "5-fold × 10 repeats, stratified, nested C selection", "power + no selection leakage"],
        ["Encoders", "frozen ResNet-50; frozen DermLIP ViT-B/16", "isolate representation"],
        ["Heads", "linear hard · soft K×3 · 2-parameter monotone rule · black box", "isolate head family"],
        ["Banks", "7 concepts; 3 concepts (guideline-pruned set)", "isolate bank size"],
        ["Ceilings", "label head on true concepts; dataset's seven-point score", "what concepts could give"],
        ["Decision rule", "equivalence at δ = 0.02 and 0.05, TOST, declared before running", "absence claims need power"],
    ], [1.6, 5.9, 4.4], header_size=11, body_size=10.5, row_h=0.44)
    base._notes(s, "Every condition is fitted on the same folds with the same in-fold PCA and the same "
                   "inner-CV selection. That is what makes the contrasts paired and the decomposition "
                   "meaningful. Nothing in this design uses the frozen 80-case test split for "
                   "selection.")


def slide_ladder(prs):
    s = _frame(prs, "Result", "The ladder: the concept layer is not where the variance is")
    base._table(s, 0.7, 1.9, 12.0, [
        ["Condition", "AUROC (R50)", "AUROC (DermLIP)", "Reading"],
        ["Seven-point rule (annotations)", "0.9533", "0.9533", "clinical rule as a classifier"],
        ["Oracle: true 7 concepts", "0.9578", "0.9578", "annotation ceiling"],
        ["Oracle: true 3 concepts", "0.9364", "0.9364", "bank-size ceiling"],
        ["Soft bottleneck, 7 concepts", "0.8128", "0.9013", "head family"],
        ["Hard linear CBM, 7 concepts", "0.8081", "0.8958", "the interpretable model"],
        ["Black-box probe", "0.8044", "0.8918", "no concept bottleneck"],
        ["Hard linear CBM, 3 concepts", "0.7984", "0.8938", "bank reduction"],
        ["2-parameter rule head, 3 concepts", "0.7938", "0.8923", "structural guideline"],
    ], [3.7, 1.7, 2.0, 4.6], header_size=11, body_size=10.5, row_h=0.4)
    base._text(s, 0.7, 6.15, 12.0, 0.5,
               "n = 534; repeat-level SD 0.010–0.012 (R50) and 0.004–0.010 (DermLIP). Ceilings consume annotations and are not deployable.",
               size=10, color=GREY)
    base._notes(s, "Look at the ordering. Every learned bottleneck sits within a whisker of the "
                   "black-box probe; the gap that matters is between the learned models and the "
                   "annotation ceiling, and between the two encoders. The clinical rule is far above "
                   "all of them because it reads the annotations.")


def slide_core_contrast(prs):
    s = _frame(prs, "Primary result", "No detectable cost of concept mediation at a 0.05 margin")
    base._table(s, 0.7, 1.95, 12.0, [
        ["Contrast", "Encoder", "ΔAUROC [95% CI]", "δ = 0.05", "δ = 0.02"],
        ["Hard linear 7 − black box", "ResNet-50", "+0.0037 [−0.0212, +0.0295]", "equivalent", "unresolved"],
        ["Soft 3 − black box", "ResNet-50", "+0.0042 [−0.0133, +0.0222]", "equivalent", "unresolved"],
        ["Hard linear 7 − black box", "DermLIP", "+0.0040 [−0.0115, +0.0204]", "equivalent", "unresolved"],
        ["Soft 3 − black box", "DermLIP", "+0.0081 [−0.0045, +0.0202]", "equivalent", "unresolved"],
    ], [3.4, 1.5, 3.6, 1.7, 1.8], header_size=11, body_size=10.5, row_h=0.5)
    base._panel(s, 0.7, 4.75, 5.7, 1.75)
    base._stat(s, 0.95, 4.85, 5.2, "0.036 / 0.023", "AUROC resolvable at 80% power (R50 / DermLIP)", TEAL, 24)
    base._panel(s, 6.85, 4.75, 5.8, 1.75)
    base._stat(s, 7.1, 4.85, 5.3, "1,774 / 688", "cases needed for a 0.02 margin — so we claim nothing there", AMBER, 24)
    base._notes(s, "Four contrasts, all equivalent at five AUROC points, all with positive point "
                   "estimates. The larger observed penalty anywhere in the design is 0.006. And the "
                   "honest limit: at 534 cases we can resolve about 3.6 points, so the 0.02 margin is "
                   "not tested and I do not claim it. A 0.05 margin is about three balanced-accuracy "
                   "points at this prevalence, so equivalence at 0.05 is a substantive statement.")


def slide_decomposition(prs):
    s = _frame(prs, "Decomposition", "The encoder is worth an order of magnitude more than the concept layer")
    base._table(s, 0.7, 1.9, 11.9, [
        ["Factor", "Effect on AUROC", "Verdict"],
        ["Encoder (R50 → DermLIP), same condition", "+0.087 to +0.109", "dominant"],
        ["Bank size 7 → 3 concepts", "−0.0097 and −0.0021", "equivalent at 0.02"],
        ["Head family (linear → soft)", "+0.005", "within tolerance"],
        ["Concept mediation (black box → bottleneck)", "+0.004 to +0.009", "no detected cost"],
        ["Label head 28 → 2 monotone parameters", "−0.005 and −0.002", "equivalent at 0.02"],
        ["Distance to annotation ceiling", "+0.150 (R50) · +0.062 (DermLIP)", "concept prediction"],
    ], [5.6, 4.2, 2.1], header_size=11, body_size=10.5, row_h=0.46)
    base._text(s, 0.7, 5.35, 11.9, 1.4,
               "Difference-in-differences on the mediation cost: +0.0004 (C1L), +0.0080 (C3L), +0.0039 (C3S). "
               "The encoder lifts every condition — including the black box — so it is not a concept-layer effect.",
               size=11.5, color=INK)
    base._notes(s, "This is the slide I would put in front of a group deciding what to build. Choosing a "
                   "domain-pretrained frozen encoder is worth roughly nine AUROC points; every concept-"
                   "layer design decision in this study is worth less than one. The difference-in-"
                   "differences is near zero, which rules out the objection that the encoder changed the "
                   "comparison rather than the level.")


def slide_concept_decoupling(prs):
    s = _frame(prs, "Secondary finding", "Concept accuracy and label AUROC decouple across head families")
    base._table(s, 0.7, 1.95, 7.4, [
        ["Condition", "Mean per-concept accuracy", "Label AUROC"],
        ["Hard linear, 7 (R50 / DermLIP)", "0.701 / 0.759", "0.808 / 0.896"],
        ["Hard linear, 3 (R50 / DermLIP)", "0.669 / 0.723", "0.798 / 0.894"],
        ["Soft K×3, 7 (R50 / DermLIP)", "0.590 / 0.680", "0.813 / 0.901"],
        ["Soft K×3, 3 (R50 / DermLIP)", "0.589 / 0.679", "0.809 / 0.900"],
    ], [3.2, 2.4, 1.8], header_size=10.5, body_size=10, row_h=0.55)
    base._bullets(s, 8.5, 2.0, 4.2, 4.4, [
        "A soft bottleneck is 0.04–0.11 less accurate per concept",
        "…while matching or beating the linear head on the label",
        "This is the leakage mechanism Havasi et al. describe, measured as a trade-off",
        "So 'concept quality' is undefined without naming the head",
    ], size=14)
    base._notes(s, "If someone tells you their CBM has better concepts, ask which head produced them. "
                   "Here the soft bottleneck is clearly worse per concept and just as good on the label. "
                   "That is not a bug; it is the price of an expressive head, and it means interpretability "
                   "cannot be read off the label metric.")


def slide_agent(prs):
    s = _frame(prs, "Guideline conditioning · prompt level", "A 3B agent responds to some guideline, not to its content")
    base._stat(s, 0.9, 2.0, 3.6, "+6.0", "annotated concepts per draw with a guideline vs without (10/10 draws, p = 0.002)", GREEN, 30)
    base._stat(s, 4.9, 2.0, 3.6, "p = 0.0", "real guideline vs no guideline: separable", TEAL, 30)
    base._stat(s, 8.9, 2.0, 3.6, "p = 0.4", "real guideline vs a matched distractor: not separable", RED, 30)
    base._text(s, 0.9, 3.6, 11.6, 2.4,
               "Scope: one local qwen2.5:3b model, temperature 0, ten draws, a machine-written summary of the "
               "checklist without criterion definitions. The confirmatory contrast is not identifiable "
               "(three factors vary jointly and the unconstrained arm's bank is empty), so no claim about "
               "bank quality or model accuracy is made. The transferable contribution is the control: "
               "a matched-distractor placebo for prompt conditioning.",
               size=13.5, color=INK)
    base._notes(s, "The agent reacts to the presence of a guideline strongly and reproducibly. But swap in "
                   "an unrelated guideline of the same shape and the output is statistically "
                   "indistinguishable. So at this scale, 'the agent used clinical knowledge' is "
                   "unsupported. The cheap and general lesson is to run this placebo control before "
                   "claiming that a prompt-conditioned pipeline encodes domain knowledge.")


def slide_rule_head(prs):
    s = _frame(prs, "Guideline conditioning · model level", "A 2-parameter monotone head matches a 52-parameter learned head")
    base._table(s, 0.7, 1.95, 11.9, [
        ["Contrast", "Encoder", "ΔAUROC [95% CI]", "Verdict", "Δlog-loss"],
        ["Rule head vs free head (3 concepts)", "R50", "−0.0046 [−0.0186, +0.0097]", "equivalent at 0.02", "+0.002"],
        ["Rule head vs free head (3 concepts)", "DermLIP", "−0.0015 [−0.0066, +0.0036]", "equivalent at 0.02", "+0.002"],
        ["Rule head vs free head (7 concepts)", "R50", "+0.0044 [−0.0061, +0.0142]", "equivalent at 0.02", "+0.001"],
        ["Rule head on soft bottleneck", "R50", "−0.0182 [−0.0321, −0.0045]", "−1.8 pts AUROC", "−0.097"],
        ["… same, DermLIP", "DermLIP", "−0.0005 [−0.0080, +0.0070]", "equivalent at 0.02", "−0.081"],
        ["Weight-permuted control", "both", "within ±0.008", "equivalent at 0.02", "—"],
    ], [4.3, 1.2, 3.3, 2.2, 1.3], header_size=10.5, body_size=10, row_h=0.46)
    base._text(s, 0.7, 5.5, 11.9, 1.3,
               "Two parameters replace 28–52 and cost nothing in AUROC; on a soft bottleneck the monotone head buys "
               "0.08–0.10 nats of calibration for ≤1.8 AUROC points. The permuted-weight control says the "
               "clinical weights themselves are not what does the work — the monotone, low-dimensional form is.",
               size=12, color=INK)
    base._notes(s, "This is the closest thing in the study to a positive methodological result, and I am "
                   "careful about how I state it. Yes: the published clinical rule can serve as the entire "
                   "concept-to-label map with no AUROC loss. No: I cannot claim that the clinical weights "
                   "are what helps, because permuting them gives the same AUROC. So the claim is about the "
                   "structure, not the knowledge.")


def slide_attribution_correction(prs):
    s = _frame(prs, "Correction", "Our 'unfaithful display' result was a sign convention in our own audit")
    base._stat(s, 0.9, 2.0, 4.2, "0.025", "as frozen: displayed vs masked-effect top-1 agreement", RED, 30)
    base._stat(s, 5.4, 2.0, 4.2, "0.7375", "same model, same cases, corrected orientation", GREEN, 30)
    base._stat(s, 9.6, 2.0, 3.2, "0 / 80", "cases where the two orientations agree on top-1", AMBER, 30)
    base._bullets(s, 0.9, 3.95, 11.6, 2.4, [
        "The frozen check compared a supporting contribution with the change measured AFTER masking — which is its opposite",
        "Corrected: top-1 0.7375, mean Kendall τ +0.533 (the frozen τ was −0.533: same magnitude, opposite sign — the tell)",
        "The residual 26% is analytic: it is the per-concept reference constant W_j·r_j + b/K, reproduced to 10⁻¹⁶",
        "Exact Shapley attribution equals removal attribution to 4×10⁻¹⁶, as it must for a linear head",
        "Decision sufficiency is a different object: one concept preserves the predicted class in 85–100% of cases; the displayed top-1 does so in 85–92.5%",
    ], size=13)
    base._notes(s, "I have to be able to defend this without flinching. The v1.0 claim was that our trace was "
                   "arithmetically exact yet ranked concepts anti-correlated with their real effect. The "
                   "sign of the tau was the clue: same magnitude, opposite sign, and the two orientations "
                   "agree 0/80 times on the top concept. The audit compared the most supporting concept with "
                   "the concept whose masking raises the logit most. Corrected, the display agrees with "
                   "mechanism 74% of the time, and the rest is a reference choice that is fully computable.")


def slide_reference(prs):
    s = _frame(prs, "Methodological point", "Three different things are called 'a faithful concept explanation'")
    base._table(s, 0.7, 1.95, 11.9, [
        ["Object", "Question it answers", "How to audit it", "Result here"],
        ["Additive attribution", "how much did concept j contribute?", "exact decomposition + declared reference", "exact to 10⁻¹⁶"],
        ["Decision sufficiency", "which concepts suffice to justify the call?", "enumerate 2^K subsets, check class preservation", "1 concept suffices in 85–100%"],
        ["Reference convention", "relative to what?", "state the reference and re-rank", "top-1 agreement 0.60–1.00 across references"],
    ], [2.6, 3.5, 3.6, 2.2], header_size=10.5, body_size=10, row_h=0.62)
    base._text(s, 0.7, 5.1, 11.9, 1.6,
               "Teso et al. (2026) prove that faithful decision explanations for widespread CBMs may need every "
               "concept. That is consistent with our measurement: it bites when the bank is large. On a "
               "three-concept bank a single concept usually determines the call — so the warning is "
               "bank-size dependent, which is a more useful form of it.",
               size=12.5, color=INK)
    base._notes(s, "The general lesson is terminology discipline. A paper that says 'our explanations are "
                   "faithful' without naming the object has made no checkable claim. And the decision-"
                   "sufficiency measurement is cheap: two-to-the-K logit evaluations. I would like to see it "
                   "as a standard table in CBM papers.")


def slide_corrections(prs):
    s = _frame(prs, "Integrity", "What we corrected in our own record")
    base._table(s, 0.7, 1.95, 11.9, [
        ["ID", "Frozen record", "Correction", "Effect"],
        ["S24-C1", "rank agreement 0.025 / τ −0.533", "sign convention; 0.7375 / +0.533", "headline claim withdrawn"],
        ["S24-C4", "'not distinguishable from black box' (n = 80)", "+0.004 [−0.021, +0.030] at n = 534; equivalent at 0.05", "central verdict restated"],
        ["S24-C2/C3", "'prefix = site/era/batch'", "diagnosis-coded folder; gains +0.05 over class prior", "limitation re-scoped"],
        ["S24-C5", "0.205 gap to the rule", "0.145 (R50) / 0.058 (DermLIP): encoder-driven", "magnitude corrected"],
        ["S24-C6", "head family confounded", "isolated; ≤ 0.005", "new claim"],
        ["S24-C7", "our audit predicted H-A1 inferiority", "not confirmed", "self-correction"],
        ["S24-C8", "89 tracked files missing from the working tree", "restored; suite 790 passed", "delivery note"],
    ], [1.2, 3.9, 4.4, 2.4], header_size=10, body_size=9.5, row_h=0.48)
    base._notes(s, "Two of these are mine, not the previous draft's. The audit I ran predicted that a hard "
                   "bottleneck would be inferior at 0.02 and it was not, so that is registered as a "
                   "self-correction. All eight are in reports/session24_corrections.json with the artifact "
                   "that carries each.")


def slide_limitations(prs):
    s = _frame(prs, "Threats to validity", "What this study cannot say")
    base._bullets(s, 0.75, 1.95, 6.0, 4.7, [
        "One dataset, one label, one acquisition family — internal validation only",
        "The 0.02 margin is unresolved: 1,774 / 688 cases would be needed",
        "No new method: this is a measurement paper",
        "Encoder arm licence unresolved (CC BY-NC-ND); the ResNet-50 arm stands alone",
        "The LLM result is one 3B model at ten draws",
    ], size=14)
    base._bullets(s, 7.0, 1.95, 5.8, 4.7, [
        "The rule head's clinical weights carry no detectable signal",
        "Annotation noise bounds every absolute number (12.7% inconsistent profiles here)",
        "Soft bottlenecks are CPU-nondeterministic; five seeds and ten repeats mitigate",
        "No human evaluation of explanation usefulness",
        "The v1.0 artifacts still contain the superseded statements, by design",
    ], size=14)
    base._notes(s, "I would rather list these than be asked. The two that a reviewer will press hardest "
                   "are the single dataset and the absence of a new method; neither is fixable by "
                   "rewriting, so they are stated in the abstract.")


def slide_publication(prs):
    s = _frame(prs, "Publication", "A specialist venue, not a flagship one — and not yet")
    base._table(s, 0.7, 1.95, 11.9, [
        ["Target", "Fit", "Condition"],
        ["MICCAI iMIMIC workshop", "strong", "cut to ~9 pages; 3 figures from existing artifacts"],
        ["MIDL short paper", "medium-strong", "same, plus a 'what would change our mind' paragraph"],
        ["Journal (JBI / AIM / XAI)", "medium", "full appendices; resolve the DermLIP licence"],
        ["NeurIPS / ICML / CVPR", "weak", "would need a new method and external validation"],
    ], [4.2, 2.2, 5.5], header_size=11, body_size=10.5, row_h=0.55)
    base._text(s, 0.7, 5.0, 11.9, 1.4,
               "Classification: potentially suitable for a specialised venue once the figures exist and the "
               "licence question is resolved or the encoder arm is dropped. The rigour is above the median "
               "for that tier; the novelty is not above it.",
               size=12.5, color=INK)
    base._notes(s, "I am not going to claim this is a top-tier paper. What it is: a careful, powered "
                   "measurement with two negative controls and a correction, which is publishable in a "
                   "specialist venue and useful to anyone building a CBM.")


def slide_close(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    base._set_bg(s, base.NAVY)
    base._rect(s, 0, 0, 0.18, base.H, base.AMBER)
    base._text(s, 0.95, 1.9, 11.2, 0.4, "IN ONE SENTENCE", size=13, color=base.TEAL_L, bold=True)
    base._text(s, 0.95, 2.45, 11.2, 2.6,
               "Concept mediation is nearly free on this dataset; the encoder is what you pay for — and "
               "a faithfulness number is meaningless until you say which of three different things you "
               "measured.",
               size=26, color=WHITE, bold=True, spacing=0.98)
    base._text(s, 0.95, 5.35, 11.0, 1.0,
               "Evidence: reports/session24_powered/ · reports/session25_attribution/ · "
               "reports/session26_metadata/ · paper/manuscript_v2.pdf",
               size=11, color=base.MID)
    base._notes(s, "If I only get one sentence, that is it.")
    return s


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(base.W)
    prs.slide_height = Inches(base.H)
    slide_title(prs)
    slide_what_changed(prs)
    slide_design(prs)
    slide_ladder(prs)
    slide_core_contrast(prs)
    slide_decomposition(prs)
    slide_concept_decoupling(prs)
    slide_agent(prs)
    slide_rule_head(prs)
    slide_attribution_correction(prs)
    slide_reference(prs)
    slide_corrections(prs)
    slide_limitations(prs)
    slide_publication(prs)
    slide_close(prs)
    prs.save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    raise SystemExit(main())
