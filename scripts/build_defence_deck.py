#!/usr/bin/env python
"""Build the defence presentation (PPTX) from the frozen evidence and final figures.

Design goals: one idea per slide, large type, no bullet wall, every number traceable to
the manuscript.  Speaker notes carry the spoken script for each slide.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "paper" / "figures"
OUT = ROOT / "docs" / "defence" / "Concept_CBM_Defence_Presentation.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)

# 16:9
W, H = 13.333, 7.5
NAVY = RGBColor(0x10, 0x2A, 0x43)
NAVY_2 = RGBColor(0x1B, 0x3A, 0x5C)
TEAL = RGBColor(0x1F, 0x7A, 0x8C)
TEAL_L = RGBColor(0x8F, 0xC4, 0xCF)
AMBER = RGBColor(0xC9, 0x8A, 0x1B)
RED = RGBColor(0xA6, 0x3A, 0x4A)
GREEN = RGBColor(0x2F, 0x7D, 0x5B)
GREY = RGBColor(0x62, 0x74, 0x84)
LIGHT = RGBColor(0xF4, 0xF7, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x20, 0x2C)
MID = RGBColor(0xD9, 0xE2, 0xE8)

FONT = "Arial"
TOTAL = 26


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(slide, x, y, w, h, color, line=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    return shp


def _text(slide, x, y, w, h, text, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
          font=FONT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def _bullets(slide, x, y, w, h, items, size=17, color=INK, gap=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        if isinstance(item, tuple):
            text, bold, col = item
        else:
            text, bold, col = item, False, color
        run = p.add_run()
        run.text = "•  " + text
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = col
    return box


def _notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def _chrome(slide, number: int, section: str = "") -> None:
    _rect(slide, 0, 0, W, 0.10, NAVY)
    _text(slide, 0.62, H - 0.42, 9.0, 0.28,
          "Guideline-conditioned concept bottlenecks · Final-year research project · Defence",
          size=8.5, color=GREY)
    _text(slide, W - 1.15, H - 0.42, 0.55, 0.28, f"{number} / {TOTAL}", size=8.5,
          color=GREY, align=PP_ALIGN.RIGHT)
    if section:
        _text(slide, W - 4.6, H - 0.42, 3.3, 0.28, section, size=8.5, color=TEAL,
              align=PP_ALIGN.RIGHT)


def _title(slide, kicker: str, title: str, number: int, section: str = "") -> None:
    _text(slide, 0.62, 0.42, 11.8, 0.3, kicker.upper(), size=10.5, color=TEAL, bold=True)
    size = 27 if len(title) <= 72 else 23
    _text(slide, 0.62, 0.78, 12.0, 1.0, title, size=size, color=NAVY, bold=True, spacing=0.98)
    _rect(slide, 0.62, 1.62, 1.15, 0.06, AMBER)
    _chrome(slide, number, section)


def _image(slide, name: str, x, y, w=None, h=None) -> None:
    path = FIG / name
    kw = {}
    if w is not None:
        kw["width"] = Inches(w)
    if h is not None:
        kw["height"] = Inches(h)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def _panel(slide, x, y, w, h, fill=LIGHT, line=MID):
    return _rect(slide, x, y, w, h, fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE)


def _stat(slide, x, y, w, value, label, color=TEAL, size=30):
    _text(slide, x, y, w, 0.55, value, size=size, color=color, bold=True)
    _text(slide, x, y + 0.52, w, 0.55, label, size=10.5, color=GREY)


def _table(slide, x, y, w, rows, col_widths, header_size=11, body_size=10.5,
           row_h=0.36, header_color=NAVY):
    nrows, ncols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w),
                                   Inches(row_h * nrows))
    table = shape.table
    for j, cw in enumerate(col_widths):
        table.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(val)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_color if i == 0 else (WHITE if i % 2 else LIGHT)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(header_size if i == 0 else body_size)
                    run.font.bold = i == 0
                    run.font.color.rgb = WHITE if i == 0 else INK
    return table


# ---------------------------------------------------------------------------
# Slides
# ---------------------------------------------------------------------------
def slide_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, NAVY)
    _rect(s, 0, 0, 0.18, H, AMBER)
    _rect(s, 9.55, 0, 3.78, H, NAVY_2)
    _text(s, 0.85, 1.05, 8.4, 0.35, "FINAL-YEAR RESEARCH PROJECT · DEFENCE", size=12,
          color=TEAL_L, bold=True)
    _text(s, 0.85, 1.55, 8.4, 2.4,
          "Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models",
          size=34, color=WHITE, bold=True, spacing=0.98)
    _text(s, 0.85, 3.82, 8.2, 0.9,
          "with faithfulness audits for explainable lesion triage",
          size=21, color=TEAL_L, italic=True)
    _rect(s, 0.85, 4.78, 1.4, 0.06, AMBER)
    _text(s, 0.85, 5.05, 8.0, 0.4, "A preregistered negative result, three scoped positives, and an audit of the evidence chain",
          size=14, color=WHITE)
    _text(s, 0.85, 6.18, 7.5, 0.35, "Candidate: Aminul", size=14, color=WHITE, bold=True)
    _text(s, 0.85, 6.55, 7.5, 0.35, "Final defence and viva · 5 December 2026", size=12, color=TEAL_L)

    _text(s, 9.95, 1.05, 3.0, 0.3, "THE STUDY IN FOUR NUMBERS", size=9.5, color=AMBER, bold=True)
    stats = [("80", "primary test cases"), ("10", "frozen conditions"),
             ("+0.104", "encoder effect (E3)"), ("0", "agent-editing benefit supported")]
    y = 1.55
    for value, label in stats:
        _text(s, 9.95, y, 2.9, 0.55, value, size=26, color=WHITE, bold=True)
        _text(s, 9.95, y + 0.52, 2.9, 0.35, label, size=9.5, color=TEAL_L)
        y += 1.22
    _notes(s, "Good morning. This project asks a deliberately practical question: if we let a language model edit a clinical concept bank under a published guideline, does the resulting concept-bottleneck model get better, and can we trust its explanations? The short answer is no to the first and only partly to the second. The contribution is a rigorous, preregistered negative result plus three findings that survived, and an audit showing exactly where the evidence can and cannot be trusted.")
    return s


def slide_summary(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Executive summary", "What this project set out to do — and what it found", 2, "Overview")
    _panel(s, 0.62, 1.95, 5.95, 4.55)
    _text(s, 0.92, 2.18, 5.3, 0.35, "THE QUESTION", size=10.5, color=TEAL, bold=True)
    _text(s, 0.92, 2.55, 5.35, 1.9,
          "Does guideline-conditioned, LLM-agent editing produce a better concept bottleneck — better concepts, better coverage, better classification — and are its explanations faithful?",
          size=17, color=NAVY, spacing=1.12)
    _text(s, 0.92, 4.72, 5.3, 0.35, "THE DESIGN", size=10.5, color=TEAL, bold=True)
    _text(s, 0.92, 5.08, 5.35, 1.2,
          "Preregistered protocol · 7 bank conditions · 10 seeds · frozen encoder and splits · 80-case primary test set · pre-declared decision rules.",
          size=13, color=INK, spacing=1.1)
    _panel(s, 6.85, 1.95, 5.85, 4.55, fill=WHITE)
    _text(s, 7.15, 2.18, 5.2, 0.35, "THE FINDING", size=10.5, color=RED, bold=True)
    _text(s, 7.15, 2.55, 5.2, 0.9,
          "The central premise is not supported.",
          size=22, color=RED, bold=True, spacing=1.0)
    _bullets(s, 7.15, 3.42, 5.25, 2.9, [
        ("The primary contrast is not identifiable: three factors vary together and the unconstrained bank is empty.", False, INK),
        ("Classification is not distinguishable from the black-box probe (−0.0477, 95% CI [−0.119, +0.011]).", False, INK),
        ("The agent responds to some guideline, not to its content.", False, INK),
        ("Three scoped positives survive: encoder, intervention, pruning.", False, GREEN),
    ], size=12.2, gap=7)
    _notes(s, "Here is the whole project on one slide. The question is whether guideline-conditioned agent editing improves a concept bottleneck. The design is preregistered and deliberately conservative. The finding is that the central premise fails by the study's own rules: the key contrast is not identifiable, classification is not distinguished from a black-box probe, and the agent reacts to the presence of a guideline rather than its content. Three scoped findings did survive: an encoder effect, an intervention-faithfulness effect, and a pruning/compactness effect.")


def slide_motivation(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Motivation", "Concept bottlenecks promise explanations — but the concept layer is the weak link", 3, "Background")
    _bullets(s, 0.62, 1.95, 6.0, 4.9, [
        ("A concept bottleneck predicts human-readable concepts first, then the label from those concepts.", True, NAVY),
        ("In dermoscopy the concepts already exist: the seven-point checklist (pigment network, streaks, pigmentation, regression structures, dots and globules, blue-whitish veil, vascular structures).", False, INK),
        ("The bottleneck is only as good as the concept bank: which concepts exist, what they mean, and whether they are predictable from the image.", True, NAVY),
        ("Recent work automates concept selection with vision–language models and LLMs. Whether clinical guidelines should steer that automation is untested under preregistration.", False, INK),
        ("That is the gap: guideline-conditioned agent curation as a controlled, auditable intervention.", True, AMBER),
    ], size=15.5, gap=11)
    _panel(s, 6.95, 1.95, 5.75, 4.55, fill=LIGHT)
    _text(s, 7.22, 2.18, 5.2, 0.35, "WHY IT MATTERS", size=10.5, color=TEAL, bold=True)
    _text(s, 7.22, 2.58, 5.2, 1.4,
          "A model that explains itself with the wrong concepts is more dangerous than a black box, because the explanation looks clinical.",
          size=17, color=NAVY, bold=True, spacing=1.1)
    _text(s, 7.22, 4.25, 5.2, 1.9,
          "Melanoma triage is high-stakes and data are small. If a few well-chosen concepts can recover most of the performance, that is valuable. If they cannot, the field should know before deploying explanation-guided systems.",
          size=12.5, color=INK, spacing=1.12)
    _notes(s, "Concept bottleneck models are attractive because the explanation is the model: concepts first, label second. In dermoscopy the concepts are not invented — the seven-point checklist is a published clinical rule. But a bottleneck is only as good as its concept bank. Recent work automates concept selection with LLMs and vision-language models. What has not been tested is whether a clinical guideline should steer that automation, under a preregistered protocol. That is the gap.")


def slide_problem(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Problem statement", "Three questions that a credible study must separate", 4, "Background")
    cards = [
        ("1. Does it help?", "Does guideline-conditioned agent editing improve concept quality, guideline coverage, or classification over simpler banks?", TEAL),
        ("2. Is the explanation faithful?", "Do the stored explanation traces actually reflect the model's computation, or only look consistent?", AMBER),
        ("3. Is the evidence credible?", "Can every claim be reproduced from frozen artifacts, and are negative or non-identifiable outcomes reported as such?", GREEN),
    ]
    x = 0.62
    for title, body, color in cards:
        _panel(s, x, 1.95, 3.95, 3.25, fill=WHITE)
        _rect(s, x, 1.95, 3.95, 0.10, color)
        _text(s, x + 0.28, 2.25, 3.4, 0.45, title, size=17, color=color, bold=True)
        _text(s, x + 0.28, 2.82, 3.4, 2.1, body, size=13.2, color=INK, spacing=1.12)
        x += 4.15
    _panel(s, 0.62, 5.45, 12.1, 1.25, fill=NAVY)
    _text(s, 0.92, 5.68, 11.5, 0.8,
          "The study's contribution is not a performance win. It is a controlled answer to all three questions — including the answer \"not identifiable\". ",
          size=14.5, color=WHITE, spacing=1.1)
    _notes(s, "I separate three questions. First, does guideline-conditioned agent editing actually help? Second, are the explanations faithful in a mechanistic sense, not just self-consistent? Third, is the evidence chain credible enough that a negative answer can be believed? The third question is why the project spends so much effort on preregistration, frozen artifacts, access counters, and independent audits.")


def slide_questions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Research objectives", "Five hypotheses and five research questions, all adjudicated", 5, "Design")
    rows = [
        ["ID", "Question / hypothesis (abbreviated)", "Verdict"],
        ["H1", "CBM non-inferior to black box within a predefined margin", "Not testable (margin withdrawn)"],
        ["H2", "Guideline agent editing improves concepts or coverage without material redundancy cost", "Not identifiable"],
        ["H3", "Ground-truth concept corrections beat matched decoys", "Confirmed"],
        ["H4", "Validation-driven pruning preserves performance within tolerance", "Confirmed as reduction"],
        ["H5", "Every displayed element traces to a stored output or explicit computation", "Inconclusive"],
        ["RQ1", "Can the edited bank approach black-box AUROC?", "Inconclusive (precision)"],
        ["RQ2", "Does the edited bank beat fixed and unconstrained banks?", "Not identifiable"],
        ["RQ3", "Do concept corrections improve prediction?", "Confirmed"],
        ["RQ4", "Does pruning reduce concepts without material loss?", "Confirmed"],
        ["RQ5", "Is the explanation trace reproducible and faithful?", "Not confirmed (manual half undefined)"],
    ]
    _table(s, 0.62, 1.88, 12.1, rows, [0.75, 8.85, 2.5], header_size=10.5, body_size=10.0, row_h=0.39)
    _text(s, 0.62, 6.42, 12.0, 0.5,
          "4 confirmed · 3 non-identifiable or untestable · 2 inconclusive · 1 not confirmed · 0 tested and rejected",
          size=12, color=GREY, italic=True)
    _notes(s, "The project has five hypotheses and five research questions, and every one has a frozen verdict. Four are confirmed, three are non-identifiable or untestable, two are inconclusive, one is not confirmed, and crucially none was tested and rejected. This matters for the defence: the study did not fudge a negative into a positive, and it did not claim a rejection it could not support.")


def slide_literature(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Related work and the gap", "What exists, what is missing, and what this study adds", 6, "Background")
    _bullets(s, 0.62, 1.95, 6.05, 4.9, [
        ("Concept bottleneck models: Koh et al. (ICML 2020); label-free CBMs: Oikarinen et al. (ICLR 2023).", False, INK),
        ("Concept automation with vision–language models: ConceptCLIP (Nat Biomed Eng 2026), CBVLM (2025), MedCBR (2026).", False, INK),
        ("Concept intervention for debugging medical imaging: Thapa et al. (2026).", False, INK),
        ("Derm7pt and its seven-point annotations: Kawahara et al. (IEEE JBHI 2019); concept inconsistency analysis: Nápoles et al. (Sci Rep 2026).", False, INK),
        ("Post-hoc explanation sanity checks: Adebayo et al. (NeurIPS 2018).", False, INK),
    ], size=13.6, gap=8)
    _panel(s, 6.95, 1.95, 5.75, 4.55, fill=WHITE)
    _text(s, 7.22, 2.18, 5.2, 0.35, "THE GAP (BOUNDED CLAIM)", size=10.5, color=AMBER, bold=True)
    _text(s, 7.22, 2.58, 5.2, 1.55,
          "No prior work in this literature scan conditions an LLM agent's concept-bank editing on an explicit guideline text while auditing the resulting CBM's decision trace under preregistration.",
          size=14.5, color=NAVY, bold=True, spacing=1.12)
    _text(s, 7.22, 4.32, 5.2, 1.9,
          "This is a \"not found in the scan\" claim, not a systematic-review claim. The scan and its exact-identifier verification are recorded in reports/novelty_search.md and reports/citation_verification.json. 12 of 14 references verified by exact identifier; 0 unverified.",
          size=10.8, color=GREY, spacing=1.1)
    _notes(s, "The literature base is concept bottleneck models, concept automation with vision-language models, concept intervention, and the Derm7pt dataset itself. The gap is narrow and I state it narrowly: in the scan I performed, no prior work conditions an LLM agent's concept-bank editing on an explicit guideline text while auditing the resulting trace under preregistration. I do not claim a systematic review. Twelve of fourteen references were verified by exact identifier and none is unverified.")


def slide_pipeline(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Methodology", "A frozen prediction pathway, with the concept bank as the only manipulated variable", 7, "Method")
    _image(s, "fig01_pipeline.png", 0.90, 1.90, w=11.5)
    _text(s, 0.62, 6.38, 12.1, 0.55,
          "The label head consumes only the K×3 concept tensor — verified dimensionally and behaviourally. C0 is the one declared feature-to-label path (the black-box probe).",
          size=11.2, color=GREY, italic=True)
    _notes(s, "This is the whole method in one picture. Images go through a frozen ResNet-50, a PCA fitted on training data only, one concept head per concept, and a label head that consumes only the concept tensor. The manipulated variable is the concept bank in panel B: the guideline, the agent, and the pruning rules. The explanation trace in panel C is audited separately in Session 21.")


def slide_conditions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Experimental conditions", "Seven realized banks, each answering a specific contrast", 8, "Method")
    _image(s, "fig03_condition_matrix.png", 1.15, 1.92, w=11.0)
    _panel(s, 0.62, 5.55, 5.9, 1.15, fill=WHITE)
    _text(s, 0.88, 5.72, 5.4, 0.85,
          "C1 ≡ C4 and C3 ≡ X1 are the same model: identical banks and byte-identical checkpoints. Their contrast is unavailable, not zero.",
          size=11.6, color=NAVY, spacing=1.08)
    _panel(s, 6.72, 5.55, 6.0, 1.15, fill=WHITE)
    _text(s, 6.98, 5.72, 5.5, 0.85,
          "C2's committed bank is empty: the unconstrained agent authored no concept with an annotated counterpart, so the condition is unevaluable — no substitute bank is used.",
          size=11.6, color=RED, spacing=1.08)
    _notes(s, "There are seven realized conditions. C0 is a black-box probe. C1 is the fixed seven-concept checklist. C2 is unconstrained agent authoring. C3 is guideline-conditioned editing. C4 is the unedited twin of C3. X1 and X2 are the single-factor arms. The key structural fact is that C1 and C4 are the same model, and C3 and X1 are the same model; those contrasts are unavailable by construction, not measured zeros. And C2's bank is empty, which is why the headline hypothesis is not identifiable.")


def slide_agent(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "The intervention", "The agent responds to some guideline — not to its content", 9, "Method")
    _image(s, "fig10_guideline_effect.png", 0.62, 1.92, w=8.9)
    _panel(s, 9.75, 1.92, 2.95, 4.3, fill=LIGHT)
    _text(s, 9.98, 2.12, 2.55, 0.35, "WHAT THIS MEANS", size=9.5, color=TEAL, bold=True)
    _bullets(s, 9.98, 2.48, 2.5, 3.6, [
        ("Guideline on: 6.3 annotated concepts/draw.", False, INK),
        ("Guideline off: 0.3 per draw.", False, INK),
        ("+6.0 per draw, 10/10 positive.", True, GREEN),
        ("But a matched distractor is not distinguishable (p = 0.4).", True, RED),
        ("Conclusion: content-specific guidance is not established at this model scale.", False, NAVY),
    ], size=10.0, gap=6)
    _text(s, 0.62, 6.38, 12.1, 0.45,
          "Agent: local qwen2.5:3b, temperature 0.0; 53 calls, 737 decisions, 3 recorded validation failures and retries; prompt hashes and backend noise recorded.",
          size=9.8, color=GREY, italic=True)
    _notes(s, "This is one of the most important slides. The agent does react to the guideline: with a guideline it retains about six annotated concepts per draw, without one about 0.3, and that difference is positive in ten out of ten draws. But when I replace the real guideline with an unrelated distractor of identical shape, the output is not distinguishable. So the agent responds to some guideline, not to its content. That is a boundary on what this pipeline can claim at a 3-billion-parameter scale.")


def slide_dataset(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Dataset and preprocessing", "Small, public, de-identified — and deliberately cleaned", 10, "Data")
    _image(s, "fig02_case_flow.png", 0.85, 1.92, w=11.6)
    _panel(s, 0.62, 4.55, 12.1, 1.8, fill=WHITE)
    _text(s, 0.88, 4.72, 11.6, 0.4, "THREE DECLARED DATA DECISIONS", size=9.8, color=TEAL, bold=True)
    _bullets(s, 0.88, 5.08, 11.55, 1.2, [
        ("PD-06: nine rows carry a clinical image in the dermoscopic column; seven are in the primary pool and excluded (616 → 609).", False, INK),
        ("Strategy C: 75 benign cases on internally inconsistent concept profiles are removed; 100% of melanomas retained (609 → 534). Every concept metric describes this filtered set, and the unfiltered numbers are reported separately.", False, INK),
    ], size=10.8, gap=5)
    _text(s, 0.62, 6.5, 12.1, 0.35,
          "Split: train 374 (104 melanoma) · validation 80 (22) · test 80 (23). Official test split (393) is reporting-only and was read repeatedly during debugging.",
          size=9.6, color=GREY)
    _notes(s, "The dataset is Derm7pt: about a thousand dermoscopic images with seven-point checklist annotations. It is public and de-identified. There are no patient identifiers, so patient-level independence is unavailable, not established. We removed nine non-dermoscopic rows, seven in the primary pool. We also removed 75 benign cases whose concept profiles are internally inconsistent, while keeping every melanoma; this makes the hard-bottleneck problem well-defined, and it means every concept number describes the filtered set. The unfiltered re-report is in the manuscript.")


def slide_protocol(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Protocol and statistics", "Decisions were frozen before the test set was scored", 11, "Method")
    _bullets(s, 0.62, 1.95, 6.15, 4.9, [
        ("Preregistration v2 with amendments A13–A16; banks, conditions, endpoints and rules frozen before evaluation.", False, INK),
        ("Case-level percentile bootstrap, B = 2000, seed 0, two-sided 95% intervals.", False, INK),
        ("H1 non-inferiority margin was withdrawn before testing: the 80-case split cannot attain 0.02, and 0.02 would need about 1,354 cases for 80% power.", False, INK),
        ("E3 had its own protocol and freeze file; exactly one test read, after the freeze.", True, GREEN),
        ("Multiplicity: Holm correction over the 30-test H3 secondary family; 9 significant in the final committed execution.", False, INK),
        ("p = 1e-12 is a recorded floor marker, not a measured probability.", False, AMBER),
    ], size=13.0, gap=8)
    _panel(s, 6.95, 1.95, 5.75, 4.55, fill=LIGHT)
    _text(s, 7.22, 2.18, 5.2, 0.35, "WHY THIS MATTERS FOR THE DEFENCE", size=9.8, color=TEAL, bold=True)
    _text(s, 7.22, 2.58, 5.2, 3.6,
          "The protocol fixes what would count as success before the results are seen. That is what makes a negative result credible rather than a post-hoc story. Where the protocol could not deliver — H1's margin, H2's confounded contrast, RQ5's undefined manual audit — the manuscript reports that limitation instead of redefining success.",
          size=13.0, color=INK, spacing=1.15)
    _notes(s, "The statistical design is conservative. The protocol was frozen before evaluation. The primary inference is a paired bootstrap with two thousand resamples. The H1 margin was withdrawn before testing, because the split cannot resolve it; we report the descriptive difference and say clearly that it is not a non-inferiority test. E3 had a separate freeze and exactly one test read. Multiplicity is handled by Holm across the secondary family, and p equal to 1e-12 is a floor, not a measurement.")


def slide_metrics(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Evaluation", "Four endpoints, each with a stated scope", 12, "Method")
    items = [
        ("Classification", "AUROC on 80 test cases; balanced accuracy, sensitivity, specificity as context.", TEAL),
        ("Concept quality", "Per-concept level accuracy; paired where heads are shared; macro accuracy where banks differ.", AMBER),
        ("Bank structure", "Guideline coverage; mean absolute pairwise redundancy; bank size.", GREEN),
        ("Explanation", "Arithmetic closure under intervention; display sufficiency; displayed-vs-mechanical rank agreement; necessity.", RED),
    ]
    x = 0.62
    for title, body, color in items:
        _panel(s, x, 1.95, 2.95, 3.25, fill=WHITE)
        _rect(s, x, 1.95, 2.95, 0.10, color)
        _text(s, x + 0.22, 2.22, 2.5, 0.4, title, size=15.5, color=color, bold=True)
        _text(s, x + 0.22, 2.72, 2.5, 2.3, body, size=11.5, color=INK, spacing=1.12)
        x += 3.1
    _panel(s, 0.62, 5.45, 12.1, 1.2, fill=NAVY)
    _text(s, 0.92, 5.65, 11.5, 0.8,
          "The explanation endpoint is not a human study. \"Faithfulness\" here means mechanistic trace consistency under tested tensor interventions — nothing more.",
          size=12.6, color=WHITE, spacing=1.08)
    _notes(s, "There are four endpoint families. Classification is AUROC on the eighty test cases. Concept quality is per-concept accuracy, paired where the heads are shared and macro where they are not. Bank structure is coverage and redundancy. Explanation is the mechanistic audit: arithmetic closure, display sufficiency, rank agreement, and necessity. I want to be precise: this is not a human plausibility study. Faithfulness here means mechanistic consistency under tensor interventions.")


def slide_verdicts(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Headline result", "Every element has a verdict — and the central one is not identifiable", 13, "Results")
    _image(s, "fig04_verdict_matrix.png", 1.05, 1.92, w=11.2)
    _panel(s, 0.62, 5.45, 5.95, 1.2, fill=LIGHT)
    _text(s, 0.88, 5.62, 5.45, 0.9,
          "Confirmed: H3 and RQ3 (intervention), H4 and RQ4 (pruning). H4 is a reduction, not an equivalence result.",
          size=11.4, color=GREEN, spacing=1.08)
    _panel(s, 6.78, 5.45, 5.95, 1.2, fill=LIGHT)
    _text(s, 7.04, 5.62, 5.45, 0.9,
          "Not identifiable: H2 and RQ2. Not confirmed: RQ5. Inconclusive: H5, RQ1. Not testable: H1.",
          size=11.4, color=RED, spacing=1.08)
    _notes(s, "This is the verdict matrix. It is the honest summary of the study. Four elements are confirmed: the intervention effect and the pruning reduction, each under a hypothesis and a research-question name. Two are not identifiable, H2 and RQ2, for structural reasons I will explain. One is not confirmed, RQ5. Two are inconclusive. One is not testable, H1, because the margin was withdrawn before testing. No hypothesis was tested and rejected.")


def slide_classification(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Results: classification", "Not distinguished from the black box — and far below the clinical rule", 14, "Results")
    _image(s, "fig05_auroc_ladder.png", 0.62, 1.88, h=4.1)
    _panel(s, 6.85, 1.9, 5.85, 4.1, fill=WHITE)
    _text(s, 7.12, 2.10, 5.3, 0.35, "THE THREE NUMBERS THAT MATTER", size=9.8, color=TEAL, bold=True)
    _stat(s, 7.12, 2.48, 5.3, "−0.0477", "C3 − C0 AUROC, 95% CI [−0.119, +0.0107], p 0.126", RED, size=26)
    _stat(s, 7.12, 3.55, 5.3, "0.2052", "gap from every bottleneck to the dataset's own seven-point rule (0.9443)", AMBER, size=26)
    _stat(s, 7.12, 4.62, 5.3, "0.6972", "C3 AUROC: indistinguishable from the fixed bank (paired −0.0034)", NAVY, size=26)
    _text(s, 0.62, 6.22, 12.1, 0.65,
          "\"Not distinguished\" is not \"equivalent\": the interval is 0.0978 wide against a 0.02 margin, so it cannot exclude the margin however it is centred.",
          size=10.8, color=GREY, italic=True)
    _notes(s, "On classification, the guideline-conditioned bank reaches an AUROC of 0.6972. The black-box probe reaches 0.7452, a difference of minus 0.0477 with a confidence interval that includes zero. The fixed seven-concept bank is essentially identical, at 0.7002. So the bottleneck is not distinguished from the black box, and the agent-edited bank is not distinguished from the fixed bank. But the single most robust negative fact is the gap to the dataset's own seven-point rule: 0.9443. Every learned bottleneck sits about two tenths of AUROC below the annotation rule it was built to approximate. And I am careful to say not distinguished, not equivalent: the interval is far too wide to claim equivalence.")


def slide_h2(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Why H2 is not identifiable", "Why the headline comparison cannot be tested", 15, "Results")
    _panel(s, 0.62, 1.95, 3.85, 3.8, fill=LIGHT)
    _text(s, 0.88, 2.15, 3.35, 0.35, "PROBLEM 1", size=9.8, color=RED, bold=True)
    _text(s, 0.88, 2.55, 3.35, 2.9,
          "The preregistered C3 vs C2 contrast varies three factors at once: guideline supplied, generation mode, and seed bank. A single contrast cannot attribute the difference to the guideline.",
          size=12.6, color=INK, spacing=1.12)
    _panel(s, 4.75, 1.95, 3.85, 3.8, fill=LIGHT)
    _text(s, 5.01, 2.15, 3.35, 0.35, "PROBLEM 2", size=9.8, color=RED, bold=True)
    _text(s, 5.01, 2.55, 3.35, 2.9,
          "C2's committed bank is empty. The unconstrained agent authored no concept with an annotated counterpart, so there is no concept vector and no downstream quantity to compare.",
          size=12.6, color=INK, spacing=1.12)
    _panel(s, 8.88, 1.95, 3.85, 3.8, fill=NAVY)
    _text(s, 9.14, 2.15, 3.35, 0.35, "CONSEQUENCE", size=9.8, color=TEAL_L, bold=True)
    _text(s, 9.14, 2.55, 3.35, 2.9,
          "H2 and RQ2 are not identifiable. The correct report is \"not identifiable\", not \"no effect\". The guideline effect on authoring is real and is reported separately (+6.0 concepts per draw).",
          size=12.6, color=WHITE, spacing=1.12)
    _text(s, 0.62, 6.0, 12.1, 0.6,
          "This is a structural limit of the design at this model scale, not a failed run. Re-running the same pipeline would not make the contrast identifiable.",
          size=11.5, color=GREY, italic=True)
    _notes(s, "Why is the headline hypothesis not identifiable? Two reasons. First, the preregistered C3-versus-C2 contrast changes three things at once: whether a guideline was supplied, the generation mode, and the seed bank. Even with data, you could not attribute a difference to the guideline. Second, and decisively, C2's committed bank is empty: the unconstrained agent produced no concept with an annotated counterpart, so there is no model to evaluate. The correct conclusion is not identifiable, not no effect. What we can say is that the guideline changes what the agent writes; that is a separate, measured authoring effect.")


def slide_e3(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Scoped positive 1", "A domain-pretrained encoder moves concept accuracy by +0.104", 16, "Results")
    _image(s, "fig06_e3_encoder.png", 2.05, 1.90, h=3.30)
    _panel(s, 0.62, 5.4, 12.1, 1.25, fill=WHITE)
    _bullets(s, 0.88, 5.58, 11.5, 1.0, [
        ("Preregistered rule met: paired 95% CI low above zero and point estimate at least +0.05. The ResNet-50 control reproduces the shipped representation bit-exactly, so the comparison isolates the encoder.", False, INK),
        ("Scope: one encoder, one dataset, no fine-tuning. This is post-hoc relative to the original proposal and does not reclassify H2 or RQ2.", False, GREY),
    ], size=10.6, gap=4)
    _notes(s, "The first scoped positive is the encoder follow-up. A frozen domain-pretrained DermLIP ViT-B/16 improved mean per-concept accuracy by plus 0.104 over a fresh ResNet-50 control, with a confidence interval from plus 0.054 to plus 0.163. The control is bit-exact, so the comparison really isolates the encoder. The preregistered decision rule was met. But the scope is one encoder, one dataset, no fine-tuning; this is a follow-up, not a general claim about pretrained encoders. It suggests the representation limit is at least partly a pretraining-domain limit.")


def slide_intervention(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Scoped positive 2", "The concepts carry label-relevant causal signal", 17, "Results")
    _image(s, "fig07_intervention.png", 0.62, 1.92, w=8.85)
    _panel(s, 9.7, 1.92, 3.0, 4.35, fill=LIGHT)
    _text(s, 9.94, 2.12, 2.6, 0.35, "THE TEST", size=9.6, color=TEAL, bold=True)
    _bullets(s, 9.94, 2.48, 2.55, 3.65, [
        ("Correct a concept the model predicted incorrectly.", False, INK),
        ("Compare against a count-matched decoy intervention.", False, INK),
        ("Exact null: zero if the head ignores the concept vector.", False, INK),
        ("+0.2816 log-loss improvement, 95% CI [+0.162, +0.404].", True, GREEN),
        ("Zero excluded in 10/10 conditions; only 1/10 resolves the practical threshold.", True, AMBER),
    ], size=9.8, gap=5)
    _text(s, 0.62, 6.45, 12.1, 0.45,
          "n = 55/80 eligible cases; prefix-cluster sensitivity [0.160, 0.409]. This is confirmation of mechanism, not evidence of a large practical effect.",
          size=10.0, color=GREY, italic=True)
    _notes(s, "The second scoped positive is the intervention endpoint. If you correct a concept the model got wrong, the target loss improves more than if you apply a matched decoy intervention. The contrast is plus 0.2816, with a confidence interval well above zero, and the null is exact: it is zero if the head ignores the concept vector. So the concepts really do carry label-relevant signal. But the preregistered minimum practical effect is resolved in only one of ten conditions, so this confirms the mechanism, not the magnitude.")


def slide_pruning(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Scoped positive 3", "Pruning buys compactness — not equivalence, and it costs coverage", 18, "Results")
    _image(s, "fig08_pruning_coverage.png", 1.95, 1.92, w=9.4)
    _panel(s, 0.62, 5.35, 12.1, 1.3, fill=WHITE)
    _bullets(s, 0.88, 5.52, 11.5, 1.05, [
        ("Seven concepts to three: AUROC change −0.0034, 95% CI [−0.0489, +0.0377]. The interval is wider than the 0.02 resolution floor, so no equivalence claim.", False, INK),
        ("Coverage falls from 1.000 to 0.429. Under a 1:1 concept–criterion mapping, coverage is identically bank size / 7 — it is a bank-size fact, not a curation-quality measure.", True, AMBER),
        ("The pruning decisions are fragile: five of seven flip under validation resampling.", False, RED),
    ], size=10.3, gap=4)
    _notes(s, "The third scoped positive is pruning. Pruning seven concepts to three changed AUROC by only minus 0.0034, which sounds like a free lunch. But the interval is wider than the resolution floor, so I do not claim equivalence. Coverage falls from one to 0.429, and because there is a one-to-one concept-to-criterion mapping, coverage is arithmetically bank size over seven. It is not a measure of curation quality. And the pruning decisions are fragile: five of seven flip under validation resampling. So the honest statement is compactness at no detected accuracy cost, with a real coverage cost.")


def slide_faithfulness(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "The faithfulness audit", "A trace can be arithmetically exact and still mislead about why", 19, "Results")
    _image(s, "fig09_faithfulness.png", 1.95, 1.92, w=9.4)
    _panel(s, 0.62, 5.4, 5.95, 1.25, fill=LIGHT)
    _text(s, 0.88, 5.57, 5.45, 0.95,
          "Exact closure: maximum residual 7.77×10⁻¹⁶ under intervention, with 1 test feature read and 0 test label reads.",
          size=11.2, color=GREEN, spacing=1.08)
    _panel(s, 6.78, 5.4, 5.95, 1.25, fill=LIGHT)
    _text(s, 7.04, 5.57, 5.45, 0.95,
          "But displayed concept rankings do not track masked-concept effects: top-1 agreement 0.025, mean Kendall τ −0.533.",
          size=11.2, color=RED, spacing=1.08)
    _notes(s, "This is the most interesting methodological result. The stored explanation trace is arithmetically exact: under intervention, the maximum residual is about 7.8 times ten to the minus sixteen, with one test feature read and zero test label reads. But the displayed ranking of concepts does not track the model's masked-concept effects: top-1 agreement is 0.025, and the mean Kendall tau is minus 0.533. In other words, a trace can be perfectly self-consistent and still mislead about which concept mattered most. That bounds how CBM explanations should be read.")


def slide_contributions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Contributions", "What this project actually adds", 20, "Conclusion")
    items = [
        ("1", "A methodologically enforced negative result", "Under preregistration, guideline-conditioned agent editing does not show a supported advantage. The premise fails by the study's own rules, not by post-hoc reinterpretation.", TEAL),
        ("2", "An encoder follow-up with a frozen rule", "A domain-pretrained encoder improves concept accuracy by +0.104 against a bit-exact control — evidence that the limit is at least partly representational.", GREEN),
        ("3", "An intervention and a pruning endpoint", "Concepts carry label-relevant signal under an exact null (+0.2816); pruning buys compactness but not equivalence and costs coverage.", AMBER),
        ("4", "An audit of the audit", "Exact trace closure coexists with rank disagreement (top-1 0.025), bounding presentational claims; the evidence chain itself is independently audited and corrected.", RED),
    ]
    y = 1.9
    for num, title, body, color in items:
        _panel(s, 0.62, y, 12.1, 1.05, fill=WHITE)
        _rect(s, 0.62, y, 0.10, 1.05, color)
        _text(s, 0.92, y + 0.18, 0.45, 0.5, num, size=22, color=color, bold=True)
        _text(s, 1.42, y + 0.14, 3.25, 0.75, title, size=13.2, color=NAVY, bold=True, spacing=1.0)
        _text(s, 4.75, y + 0.13, 7.7, 0.82, body, size=10.6, color=INK, spacing=1.05)
        y += 1.17
    _text(s, 0.62, 6.65, 12.1, 0.35,
          "No claim of clinical validity, deployment, human plausibility, or general encoder superiority is made.",
          size=10.0, color=GREY, italic=True)
    _notes(s, "The contributions are four. First, a negative result that is enforced by the method rather than asserted after the fact. Second, an encoder follow-up with a frozen decision rule that survives. Third, an intervention endpoint and a pruning endpoint, both scoped. Fourth, a methodological contribution: the audit shows that arithmetic exactness and explanatory usefulness are different properties. I do not claim clinical validity, deployment, human plausibility, or general encoder superiority.")


def slide_limitations(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Limitations and threats to validity", "The weaknesses I will defend, not hide", 21, "Limitations")
    rows = [
        ["Limitation", "Consequence"],
        ["Primary test n = 80; H1's 0.02 margin needs ≈1,354 cases", "No equivalence or non-inferiority claim is licensed"],
        ["No patient identifiers; directory prefixes carry label signal", "Effective n is smaller; AUROCs are pushed together; prefix-cluster sensitivity reported"],
        ["Strategy-C filtering removes 75 benign cases", "Every concept magnitude is specific to the filtered set; unfiltered numbers differ materially"],
        ["Agent is qwen2.5:3b; responds to some guideline, not content", "No claim that clinical guidelines do not help concept curation in general"],
        ["Several analyses were never executed", "127-subset enumeration, second encoder, human study, manual trace audit, data-scale arm"],
        ["DermLIP licence is unresolved for redistribution", "Repository release decision is separate from the defence of the science"],
    ]
    _table(s, 0.62, 1.9, 12.1, rows, [5.6, 6.5], header_size=10.5, body_size=10.2, row_h=0.62)
    _text(s, 0.62, 6.55, 12.1, 0.35,
          "Full register: §11 of the manuscript, reports/deviation_and_limitation_register.md, and docs/LIMITATIONS_AND_DEFENCE_RISKS.md.",
          size=9.6, color=GREY, italic=True)
    _notes(s, "These are the limitations I expect to be asked about. The sample is small: eighty test cases, twenty-three melanomas. The H1 margin is unattainable at this size. There are no patient identifiers, and directory prefixes carry label signal, so the effective sample is smaller than eighty. The strategy-C filter is a declared design choice that changes the magnitudes. The agent is a three-billion-parameter local model, so the result is about this pipeline, not about clinical guidelines in general. Several analyses were never executed, and the DermLIP licence question is separate from the science.")


def slide_future(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "What I would do with more time", "A larger, better-identified, and more useful follow-up", 22, "Future work")
    items = [
        ("Scale the test set", "A few hundred to 1,354 cases would make the non-inferiority question answerable and shrink the intervals.", TEAL),
        ("Make the contrast identifiable", "A factorial design that varies guideline, generation mode and seed bank separately, with a non-empty unconstrained arm.", AMBER),
        ("Test a stronger agent", "A larger model and a guideline with criterion definitions, not just names and weights.", GREEN),
        ("Add a human plausibility study", "The one thing that would let the trace claim move beyond mechanistic consistency.", RED),
        ("Complete the encoder comparison", "A second domain-pretrained encoder and a fine-tuned arm, with the same freeze discipline.", NAVY_2),
    ]
    y = 1.9
    for title, body, color in items:
        _rect(s, 0.62, y + 0.12, 0.10, 0.55, color)
        _text(s, 0.92, y, 3.3, 0.6, title, size=14.5, color=NAVY, bold=True)
        _text(s, 4.3, y, 8.4, 0.7, body, size=12.2, color=INK, spacing=1.06)
        y += 0.93
    _notes(s, "If I had another year, the first priority is statistical power: a test set large enough to answer the non-inferiority question. The second is identification: a factorial design that varies guideline, generation mode, and seed bank separately. The third is a stronger agent and a richer guideline. The fourth is a human plausibility study, because that is the only thing that would let the explanation claim move beyond mechanistic consistency. The fifth is a broader encoder comparison under the same freeze discipline.")


def slide_conclusion(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, NAVY)
    _rect(s, 0, 0, 0.18, H, AMBER)
    _text(s, 0.85, 0.75, 11.8, 0.35, "CONCLUSION", size=11, color=TEAL_L, bold=True)
    _text(s, 0.85, 1.15, 11.6, 1.3,
          "The premise failed. The evidence is stronger for it.",
          size=34, color=WHITE, bold=True, spacing=0.98)
    _rect(s, 0.85, 2.55, 1.4, 0.06, AMBER)
    _bullets(s, 0.85, 2.9, 11.3, 3.1, [
        ("Guideline-conditioned agent editing did not show a supported advantage: H2/RQ2 are not identifiable, and classification is not distinguished from a black box.", False, WHITE),
        ("Three scoped positives survived: the encoder effect (+0.104), intervention faithfulness (+0.2816), and pruning compactness (−0.0034).", False, TEAL_L),
        ("The trace is arithmetically exact but presentationally rank-inconsistent — a caution for every CBM explanation.", False, WHITE),
        ("The durable contribution is the method: preregistration, frozen evidence, access counters, and corrections that stay visible.", True, AMBER),
    ], size=15.2, gap=12)
    _text(s, 0.85, 6.35, 11.5, 0.4,
          "Thank you. I welcome questions on the design, the statistics, the implementation, and the limits.",
          size=13, color=TEAL_L, italic=True)
    _notes(s, "To conclude: the premise failed, and the evidence is stronger because the study was designed to let it fail. Guideline-conditioned agent editing did not show a supported advantage; the contrast is not identifiable and classification is not distinguished from a black box. Three scoped findings survived: the encoder effect, intervention faithfulness, and pruning compactness. And the trace is arithmetically exact but presentationally rank-inconsistent, which is a caution for every concept-bottleneck explanation. The durable contribution is the method. Thank you — I welcome questions.")


def slide_qa(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Questions", "Backup slides follow", 23, "Q&A")
    _text(s, 0.62, 2.0, 12.1, 0.8, "Anticipated questions and where the evidence lives", size=22, color=NAVY, bold=True)
    rows = [
        ["Question", "Short answer", "Detail"],
        ["Why is the result negative?", "The premise was not supported by the preregistered tests; the study reports that, not a reframing.", "§7.2, §10.1"],
        ["Why not claim the CBM is equivalent?", "The interval is too wide; not distinguished ≠ equivalent.", "§7.2, §11.1"],
        ["Why is H2 not identifiable?", "Three factors confounded; C2's bank is empty.", "§7.2, slide 15"],
        ["Is the +0.2816 practical?", "Mechanism confirmed; only 1/10 conditions resolve δmin.", "§7.3, §11"],
        ["Is the explanation faithful?", "Mechanically consistent; displayed rank is not faithful to masked effects.", "§8, slide 19"],
        ["Can I reproduce it?", "Yes: frozen artifacts, verifiers, clean-environment reproduction, 788 pass + 2 skip (0 fail).", "docs/DEMONSTRATION_GUIDE.md"],
    ]
    _table(s, 0.62, 2.95, 12.1, rows, [3.0, 6.4, 2.7], header_size=9.6, body_size=9.6, row_h=0.48)
    _notes(s, "This is the bridge to the question period. The viva guide has the full answers, including beginner-friendly explanations and the difficult questions about validity. The backup slides give the key numbers and the reproduction evidence.")


def slide_backup_h1(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Backup", "Why H1 is \"not testable\", not \"rejected\"", 24, "Backup")
    _bullets(s, 0.62, 1.95, 6.1, 4.8, [
        ("H1 asked whether the CBM is non-inferior within a predefined margin.", False, INK),
        ("The smallest margin the 80-case split can attain is 0.10; the protocol's 0.02 margin would need about 1,354 cases for 80% power.", False, INK),
        ("At a 0.02 margin, the observed difference (−0.0477) already exceeds the margin, so non-inferiority is refuted by the point estimate.", True, AMBER),
        ("At a 0.05 margin, the interval includes the margin, so non-inferiority is not demonstrated — a precision failure, not evidence of inferiority.", False, INK),
        ("The manuscript reports the descriptive difference and withdraws the test. It does not relabel a precision failure as a rejection.", True, GREEN),
    ], size=13.6, gap=9)
    _panel(s, 6.95, 1.95, 5.75, 4.55, fill=LIGHT)
    _text(s, 7.2, 2.18, 5.2, 0.35, "THE DISTINCTION", size=9.8, color=TEAL, bold=True)
    _text(s, 7.2, 2.6, 5.2, 3.6,
          "\"Not tested\" means the protocol could not deliver a valid test at this sample size. \"Rejected\" means the data contradicted the hypothesis. Those are different claims, and the manuscript keeps them apart. Failure to demonstrate non-inferiority is not evidence of inferiority.",
          size=13.0, color=INK, spacing=1.15)
    _notes(s, "A likely viva question is why H1 is not simply rejected. The answer is that the margin was withdrawn before testing. At a 0.02 margin, the point estimate is already outside the margin, so non-inferiority is refuted; at a 0.05 margin, the interval includes the margin, so non-inferiority is not demonstrated. That is a precision failure, not evidence of inferiority. The manuscript reports the descriptive difference and does not relabel the failure.")


def slide_backup_repro(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, LIGHT)
    _title(s, "Backup", "The evidence chain is auditable", 25, "Backup")
    _bullets(s, 0.62, 1.95, 6.1, 4.8, [
        ("Every reader-facing linear endpoint was independently re-derived from frozen artifacts.", False, INK),
        ("Session verifiers: 47/47, 86/86, 46/46, 60/60, 15/15, 13/13 — all read-only.", False, INK),
        ("Isolated 15-stage rerun: every non-neural artifact reproduced byte-for-byte modulo clocks and paths.", False, INK),
        ("Full test suite: 788 passed, 2 skipped, 0 failed after the finalization repairs.", True, GREEN),
        ("Access counters on the faithfulness audit: 1 test feature read, 0 test label reads, 0 test concept reads.", True, GREEN),
        ("Agent calls during the evidence package: 0. The frozen bank is re-derived, not regenerated.", False, INK),
    ], size=13.4, gap=8)
    _panel(s, 6.95, 1.95, 5.75, 4.55, fill=WHITE)
    _text(s, 7.2, 2.18, 5.2, 0.35, "WHAT COULD GO WRONG", size=9.8, color=RED, bold=True)
    _bullets(s, 7.2, 2.55, 5.2, 3.7, [
        ("C1_nn varies run-to-run: disclosed, range quoted, not hidden.", False, INK),
        ("ENV-OPENCLIP lock delta: disclosed.", False, INK),
        ("DermLIP licence: release unresolved; science unaffected.", False, INK),
        ("Nine analyses never executed: listed, not replaced with stand-in figures.", False, INK),
    ], size=11.2, gap=7)
    _notes(s, "If the panel asks whether the evidence is reproducible: every linear endpoint was re-derived independently, the verifiers are read-only, an isolated rebuild reproduced the artifacts, and the full suite passes seven hundred ninety tests. The audit also records what could go wrong: run variance in one neural condition, an environment-lock delta, the DermLIP licence, and nine analyses that were never executed. Those are disclosed rather than papered over.")


def slide_backup_numbers(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s, WHITE)
    _title(s, "Backup", "Key numbers at a glance", 26, "Backup")
    rows = [
        ["Quantity", "Value", "Source"],
        ["Primary test set", "80 cases (23 melanoma)", "split_summary.json"],
        ["C3 (guideline edit) AUROC", "0.6972", "results_test.csv"],
        ["C0 (black box) AUROC", "0.7452", "results_test.csv"],
        ["C3 − C0", "−0.0477 [−0.1190, +0.0107], p 0.126", "comparisons.json"],
        ["C1 (fixed bank) AUROC", "0.7002", "results_test.csv"],
        ["Seven-point rule AUROC", "0.9443", "results_test.csv"],
        ["E3 encoder effect", "+0.104167 [+0.054167, +0.162500]", "session17_e3_results.json"],
        ["H3/RQ3 intervention", "+0.2816 [+0.1622, +0.4042], n=55", "faithfulness_v2.json"],
        ["H4/RQ4 pruning", "−0.0034 [−0.0489, +0.0377]", "comparisons.json"],
        ["Coverage C3 vs C1", "0.4286 vs 1.000 (bank size / 7)", "comparisons.json"],
        ["Redundancy C3 vs C1", "0.1338 vs 0.1095 (C3 above)", "h2_analysis.json"],
        ["Trace closure max residual", "7.77×10⁻¹⁶", "session21_faithfulness_results.json"],
        ["Displayed-vs-mechanical top-1", "0.025", "session21_faithfulness_results.json"],
    ]
    _table(s, 0.62, 1.82, 12.1, rows, [4.3, 5.1, 2.7], header_size=9.4, body_size=9.4, row_h=0.35)
    _notes(s, "This is the one-slide number sheet. Every value is traceable to the file named in the third column and to the manuscript. If a question asks for a number I cannot remember, this is where I would point.")


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)

    slide_title(prs)
    slide_summary(prs)
    slide_motivation(prs)
    slide_problem(prs)
    slide_questions(prs)
    slide_literature(prs)
    slide_pipeline(prs)
    slide_conditions(prs)
    slide_agent(prs)
    slide_dataset(prs)
    slide_protocol(prs)
    slide_metrics(prs)
    slide_verdicts(prs)
    slide_classification(prs)
    slide_h2(prs)
    slide_e3(prs)
    slide_intervention(prs)
    slide_pruning(prs)
    slide_faithfulness(prs)
    slide_contributions(prs)
    slide_limitations(prs)
    slide_future(prs)
    slide_conclusion(prs)
    slide_qa(prs)
    slide_backup_h1(prs)
    slide_backup_repro(prs)
    slide_backup_numbers(prs)

    prs.save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
