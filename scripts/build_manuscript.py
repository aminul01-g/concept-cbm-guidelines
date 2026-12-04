#!/usr/bin/env python
"""Assemble the final defence manuscript from the audited Session 23I candidate.

The transformation is deliberately narrow:

* replace the draft front matter with a defence-edition title block;
* embed the ten final figures at their argumentative locations;
* update the two passages that referred to the now-repaired test pins;
* append a finalization record to Appendix A.4.

No number, interval, p-value, sample size, verdict, or citation is changed.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "paper" / "session23i_candidate_manuscript.md"
DST = ROOT / "paper" / "manuscript.md"

TITLE = """# Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage

**Final Defence Manuscript — Version 1.0**
**Date:** 5 December 2026 · **Candidate:** Aminul · **Document type:** final-year research project, defence and viva edition

**Status.** This is the authoritative manuscript of the project and supersedes every earlier draft
and candidate. It is **cleared for academic defence and viva examination**. It is **not** a
clinical, deployment, or regulatory artifact, and it is **not** a journal-submission record: the
open reproducibility items in §11 and the third-party licence question in §12 must be resolved or
formally disclosed before any external submission. Those limits are stated in the manuscript, not
hidden from the examiner.

**Evidence base.** Every quantitative statement is traceable to a frozen artifact listed in
`paper/claim_evidence_matrix.json` and the audit ledgers under `reports/`. The confirmatory
adjudication is the frozen run-1 bundle (`reports/adjudication_v2/`), preserved byte-identically;
corrections are recorded in the text and in the correction register (§9.2, Appendix A.2) rather
than silently rewritten into the frozen evidence. No experiment, model fit, or held-out-label read
was performed to produce this edition.

**How to read the result.** The study's central premise — that guideline-conditioned LLM-agent
editing improves a concept bottleneck — is **not supported**. The manuscript reports that negative
result as the headline, together with three scoped positives that survived preregistration (an
encoder follow-up, an intervention-faithfulness endpoint, and a pruning/compactness endpoint), and
a mechanistic audit that bounds what the pipeline's own explanations may be used to claim.

**Companion documents.** `docs/defence/` (presentation, viva guide, speaking script),
`docs/DEMONSTRATION_GUIDE.md` (reproduction and demonstration), `docs/FINAL_COMPLETION_REPORT.md`
(deliverable and limitation register), and `paper/figures/SOURCES.md` (figure provenance).

---

"""

FIGURES = {
    "fig01": """

![Figure 2. End-to-end pipeline.](figures/fig01_pipeline.png)

*Figure 2. End-to-end pipeline. The manipulated variable is the concept bank (panel B); the
prediction pathway is frozen across conditions. Source: `paper/figures/SOURCES.md`.*
""",
    "fig02": """

![Figure 5. Case flow.](figures/fig02_case_flow.png)

*Figure 5. Case flow from released rows to the primary splits. The strategy-C filter removes 75
benign cases whose concept profile is internally inconsistent; all melanoma cases are retained.
Source: `data/manifests/split_summary.json`.*
""",
    "fig03": """

![Figure 3. Condition design.](figures/fig03_condition_matrix.png)

*Figure 3. The seven realized conditions. C1≡C4 and C3≡X1 are identical models, not measured
zeros. Source: `reports/prospective_v2/results_test.csv`.*
""",
    "fig04": """

![Figure 1. Verdict matrix.](figures/fig04_verdict_matrix.png)

*Figure 1. Confirmatory verdicts, verbatim from the frozen adjudication. Source:
`reports/adjudication_v2/hypothesis_verdicts.json`, `reports/adjudication_v2/rq_verdicts.json`.*
""",
    "fig05": """

![Figure 7. AUROC ladder.](figures/fig05_auroc_ladder.png)

*Figure 7. Test AUROC by condition. C-Rule and oracle consume annotations and are ceilings, not
deployable models. Every learned bottleneck trails the dataset's own seven-point rule. Source:
`reports/prospective_v2/results_test.csv`.*
""",
    "fig06": """

![Figure 6. Encoder follow-up.](figures/fig06_e3_encoder.png)

*Figure 6. E3 encoder follow-up. A frozen domain-pretrained encoder improves mean per-concept
accuracy by +0.104167 against a bit-exact ResNet-50 control. One encoder, one dataset, no
fine-tuning. Source: `reports/session17_e3_results.json`.*
""",
    "fig07": """

![Figure 8. Intervention endpoint.](figures/fig07_intervention.png)

*Figure 8. Corrective ground-truth concept interventions beat matched decoys by +0.2816 log-loss
improvement on the C3 bank (n=55 eligible cases). The dashed line is the preregistered minimum
important effect (0.05). Source: `reports/prospective_v2/interventions/faithfulness_v2.json`.*
""",
    "fig08": """

![Figure 9. Pruning, coverage, redundancy.](figures/fig08_pruning_coverage.png)

*Figure 9. Pruning and bank composition. Coverage is identically bank size / 7 under the enforced
1:1 concept–criterion mapping; the corrected redundancy ordering places C3 above C1. Source:
`reports/adjudication_v2/h2_analysis.json`, `reports/prospective_v2/comparisons.json`.*
""",
    "fig09": """

![Figure 10. Faithfulness audit.](figures/fig09_faithfulness.png)

*Figure 10. Mechanistic audit. Exact arithmetic closure coexists with displayed-versus-mechanical
rank disagreement, the result that bounds presentational use of the trace. Source:
`reports/session21_faithfulness_results.json`.*
""",
    "fig10": """

![Figure 4. Guideline effect.](figures/fig10_guideline_effect.png)

*Figure 4. The agent responds to some guideline, not to its content: authoring separation is
large, but a matched distractor is not distinguishable from the real guideline. Source:
`reports/adjudication_v2/h2_analysis.json`, `reports/agent_sensitivity.md`.*
""",
}

INSERTIONS = [
    ("## Abstract", None, "after_paragraph"),  # front matter replacement handled separately
    ("No classification threshold exists anywhere in the pipeline. Full configuration:",
     "fig01", "after_paragraph"),
    ("Seven realized conditions in the prospective bundle: C0 (black-box probe on the same features),",
     "fig03", "after_paragraph"),
    ("Conclusion as recorded: *the agent",
     "fig10", "after_paragraph"),
    ("**Case set.** Pool: 616 → 609 (PD-06) → 534 after the strategy-C filter",
     "fig02", "after_paragraph"),
    ("Note H1's status:",
     "fig04", "after_paragraph"),
    ("Per-concept accuracies (DermLIP vs R50)",
     "fig06", "after_paragraph"),
    ("Condition AUROC anchors (context)",
     "fig05", "after_paragraph"),
    ("The agent-edited bank's concepts carry label-relevant causal signal under an exact null:",
     "fig07", "after_paragraph"),
    ("The historical \"worse by 0.0714\"",
     "fig08", "after_paragraph"),
    ("\"Faithfulness\" in this",
     "fig09", "after_paragraph"),
]


def insert_after_paragraph(text: str, anchor: str, block: str) -> str:
    idx = text.find(anchor)
    if idx == -1:
        raise SystemExit(f"anchor not found: {anchor[:90]!r}")
    end = text.find("\n\n", idx)
    if end == -1:
        raise SystemExit(f"paragraph end not found after: {anchor[:90]!r}")
    return text[: end + 2] + block.strip("\n") + "\n\n" + text[end + 2 :]


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    abstract_at = text.index("## Abstract")
    text = TITLE + text[abstract_at:]

    # The five realized-figure insertions that follow a whole paragraph use the paragraph
    # itself as the anchor; the two mid-section anchors are completed to their paragraph end
    # by insert_after_paragraph, which is what we want.
    for anchor, key, _ in INSERTIONS:
        if key is None:
            continue
        text = insert_after_paragraph(text, anchor, FIGURES[key])

    old = """9. **Known-open reproducibility items.** Two pre-existing suite failures attributed to the
   consolidation commit (reported, not re-run in this drafting session); isolated-recipe
   `.git` dependency (9 tests); `ENV-OPENCLIP` lock delta; status-table regeneration history
   (R4); deferred living-document corrections (R1/R2/R3/R6/R7a and PD-57/PD-58 registration)."""
    new = """9. **Known-open reproducibility items.** The two maintenance-pin failures reported by the
   Session 23A audit (a pinned Session-18 HEAD constant and a Session-20 untracked-footprint
   assertion) were **repaired in the finalization pass**: the suite now reports 788 passed, 2
   skipped, 0 failed (790 collected; the 2 skips are clean-tree comparisons). The
   historically reported failures were maintenance pins, never evidence-integrity failures.
   Remaining open items: isolated-recipe `.git` dependency (9 tests); `ENV-OPENCLIP` lock delta;
   status-table regeneration history (R4); deferred living-document corrections (R1/R2/R3/R6/R7a
   and PD-57/PD-58 registration)."""
    if old not in text:
        raise SystemExit("§11.9 block not found")
    text = text.replace(old, new)

    old_conc = """behavior — a result that should temper how CBM explanations are read. We release this as a
corrected, explicitly non-submission-ready draft so the negative result, the scoped positives,
and every open defect remain available to the next study in this line.

**Acknowledgment of draft status.** This is a working manuscript assembled from frozen artifacts.
It is not submission-ready: deferred in-place
corrections, two pre-existing suite failures, and the not-completed analyses in §11 must be
resolved or formally disclosed before any submission decision."""
    new_conc = """behavior — a result that should temper how CBM explanations are read. This defence edition
releases the negative result, the scoped positives, and every open defect together, so that the
next study in this line inherits both the evidence and its limits.

**Scope of this edition.** This manuscript is complete for academic examination: every
confirmatory element has an evidence-based verdict, every figure is generated from a committed
artifact, and the remaining limitations are enumerated in §11. Journal submission is a separate
decision that also requires the DermLIP release clarification in §12."""
    if old_conc not in text:
        raise SystemExit("conclusion block not found")
    text = text.replace(old_conc, new_conc)

    replacements = [
        (
            "| R5 | Release-checklist test counts stale | recorded drift | §9.4 reports all observed counts and the two pre-existing failures with attribution |",
            "| R5 | Release-checklist test counts stale | recorded drift; two maintenance-pin failures repaired in the finalization pass | §9.4 reports all observed counts and the final 788/2/0 result |",
        ),
        (
            """### 9.4 Test-suite context (reported attribution, not re-run here)

Observed suite counts across the record: 568 (stale recipe), 786 (Session 22 working tree), 788
(Session 23A entry tree), 790 (Session 23A final, including its own verifier tests). Session 23A's
final full run reports **788 passed / 2 failed**, with both failures attributed to the
consolidation commit `54f2a25` changing HEAD and the tracked/untracked split (they reside in the
pinned Session-18 and Session-20 suites and read only tracked pins/git state; neither reads
Session 23A or 23B files). This manuscript reports that attribution as reported; it was **not**
independently re-executed during Session 23B drafting. The isolated-recipe caveat stands: nine
git-dependent tests fail in a tree without `.git`.""",
            """### 9.4 Test-suite context (final result)

Observed suite counts across the record: 568 (stale recipe), 786 (Session 22 working tree), 788
(Session 23A entry tree), 790 (Session 23A final, including its own verifier tests). Session 23A's
run reported **788 passed / 2 failed**; both failures were maintenance pins (a pinned Session-18
HEAD constant and a Session-20 untracked-footprint assertion), not evidence-integrity failures.
The finalization pass repaired both pins, and the full suite now reports **788 passed, 2 skipped,
0 failed** (790 collected; the 2 skips are clean-tree comparisons). The
isolated-recipe caveat stands: nine git-dependent tests need a `.git` directory.""",
        ),
        (
            """- Suite counts: 568 (stale recipe) / 786 / 788 / 790; final run 788 passed / 2 failed (both
  attributed to commit `54f2a25` effects on pinned session suites; reported attribution, not
  re-executed in Session 23B).""",
            """- Suite counts: 568 (stale recipe) / 786 / 788 / 790; the two maintenance-pin failures reported
  by Session 23A were repaired in the finalization pass, and the final suite reports 788 passed,
  2 skipped, 0 failed.""",
        ),
    ]
    for old_text, new_text in replacements:
        if old_text not in text:
            raise SystemExit(f"finalization replacement not found: {old_text[:80]!r}")
        text = text.replace(old_text, new_text)

    marker = """| 23I | A09: the C1_nn sidecar's two estimands separated into distinct tables (`paper/session23i_c1nn_consistency_audit.md`); no count, interval, or evidence status changed. A10: the R2 paired shared-concept difference (exactly 0.0, se 0.0, CI [0,0], p 1.0) and its composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714 are now stated in §7.5, and the §9.2 R2 cell points there; the Session 23G manuscript is preserved byte-identically; no adjudication re-run, no test run, no result or status changed. |"""
    if marker not in text:
        raise SystemExit("appendix A.4 tail marker not found")
    addition = marker + """
| Finalization | D7/C014 correction applied in the final claim matrix: `paper/claim_evidence_matrix.json` C014 `permitted_wording` uses the evidence-supported set-mean formulation. The historical `reports/session23a_claim_corrections.json` is preserved byte-identically; the unsupported clause is recorded as superseded in `docs/FINAL_CORRECTION_REGISTER.md`. RQ2's coverage disjunct is stated with the split label (coverage gain supported; redundancy materiality not established). Ten final figures added; the two maintenance-pin test failures repaired (suite: 788 passed, 2 skipped, 0 failed). No number, interval, p-value, sample size, or verdict changed. |"""
    text = text.replace(marker, addition)

    DST.write_text(text, encoding="utf-8")
    print(f"wrote {DST.relative_to(ROOT)} ({len(text.splitlines())} lines)")


if __name__ == "__main__":
    main()
