# Manuscript Revision Package — ready-to-merge amendments (Session 27/30 cycle)

**Date:** 2026-12-05 · **Status:** BLOCKER DOCUMENTED — the full manuscript
(`paper/manuscript_v2.md`, 85 KiB) lives only in the remote repository (`main` @ `88c1554`);
it was **not** restored into this slimmed copy per the owner's instruction. This package
contains replacement text ready to merge into manuscript_v2 on a full checkout, followed
by a PDF rebuild. Nothing here edits the frozen manuscript in place.

## Merge instructions (full checkout)

1. Clone the remote repo elsewhere; copy this slim copy's `research_audit/`,
   `experiments/session30_prefix_grouped_encoding/` and updated notebook over it.
   **Conflict warning:** local `EXPERIMENTAL_IMPROVEMENT_PLAN.md` is the Session-30 plan;
   the remote file of the same name is the Session-24 protocol. Merge by appending the
   Session-30 plan as a new section (or rename to `EXPERIMENTAL_IMPROVEMENT_PLAN_S30.md`)
   — do not overwrite the S24 protocol.
2. Apply the text replacements below; rebuild figures (`make figures-v2` plus the S30
   figure copied to `paper/figures/fig16_grouped_vs_random.png` — caption below);
   rebuild PDF (`make pdf-v2`); run `make verify`.
3. Commit as a new revision (suggested: `docs(paper): session30 folding/encoding revision`).

## Replacement abstract (draft)

> Concept bottleneck models (CBMs) are often reported to match black-box accuracy while
> remaining interpretable and intervenable. We stress-test that claim on Derm7pt, the
> public benchmark with clinician seven-point-checklist concept annotations. In a powered
> repeated-CV evaluation (534 cases, both frozen ResNet-50 and DermLIP encoders), hard and
> soft bottlenecks are equivalent to a black-box probe at a 0.05 AUROC margin under random
> folds, and neither literature remedy architectures (embeddings, nonlinear/distilled/
> hybrid heads) close more than 3% of the gap to a true-concept oracle — the binding
> constraint is concept prediction from frozen features, and the encoder, not mediation.
> We then show the equivalence is folding- and estimand-sensitive: under prefix-grouped
> folds (the filename prefix is diagnosis-coded), random folding inflates black-box AUROC
> by 0.013–0.026, hard bottlenecks trail by ≈0.04 AUROC per-repeat (pooled-OOF
> inconclusive), soft bottlenecks remain at parity, and collapsing concepts binary costs
> ≈0 AUROC at the oracle despite a lower theoretical accuracy ceiling. The
> guideline-conditioning contrast for agent-curated banks is unidentifiable when arms
> converge to identical banks, which we document rather than resolve. We report these
> measurement results with full provenance, including one execution in which the agent
> invocation fell back to the seed bank and is explicitly excluded from agent claims.

## New Results subsection (Session 30) — paste-ready

> **Folding scheme, encoding, and estimand sensitivity (Session 30).** We preregistered
> (protocol filed before execution) a paired comparison on the same 534-case pool:
> random stratified vs prefix-grouped (33 diagnosis-coded prefixes) repeated CV
> (10×5), both encoders, with Session-24-matched regularization. Black-box AUROC fell
> under grouping by 0.026 (ResNet-50; 95% CI [0.013, 0.040]) and 0.013 (DermLIP;
> [0.006, 0.020]). Hard 3-concept bottlenecks trailed the black box under grouping by
> 0.044 (R50) and 0.039 (DermLIP) in per-repeat AUROC, whereas pooled repeat-averaged
> OOF bootstrap gave −0.011/−0.015 with intervals including zero; we report both
> estimands and draw no equivalence verdict for hard bottlenecks under grouping.
> Soft bottlenecks matched the black box under both folding schemes. Binary concept
> encoding changed oracle AUROC by −0.002 (3-level minus binary) — negligible and
> opposite to the direction predicted from the Session-27 accuracy ceiling, which
> concerns argmax profile accuracy, not ranking. Sanity check against Session 24
> triggered a documented protocol amendment (regularization), with the v1 analysis
> retained as sensitivity analysis; rerun metrics were bit-identical.
> Figure: `fig16_grouped_vs_random.png` (Session-30 v2 figure).

## Discussion amendments (replace/add sentences)

1. §6.3 gap sentence — append: "…and this attribution is folding-sensitive: under
   prefix-grouped folds the hard-bottleneck cost re-emerges (≈0.04 AUROC per-repeat;
   Session 30), while soft bottlenecks remain at parity."
2. Inconsistency claim — replace any "12.7% of the analysed pool" with Session 27's
   correction: 12.7% is the *pre-filter* rate (609 cases); the analysed 534-case pool
   has 0 raw-inconsistent profiles; the binding ceiling is the 3-level encoding
   (97.38% accuracy cap).
3. Agent paragraphs — add provenance sentence: "In the consolidated notebook execution the
   agent invocation fell back to the seed bank (`invalid_fallback`); no agent claim in
   this paper rests on that run. Guideline-conditioning effects are unidentifiable when
   arms converge to identical banks (H2), and are reported as such."
4. Calibration — add: "AUROC equivalence does not imply probability quality: soft
   bottlenecks are miscalibrated on ResNet-50 features (calibration slope 2.61,
   Session 24); grouped-fold calibration is reported in Supplement."
5. Limitations — add: "Derm7pt has no patient identifiers; filename prefix is a
   diagnosis-coded source directory, so grouped folds are partially class-disjoint and
   patient-level independence cannot be verified. DermLIP features are used under
   research-only terms and are not redistributed; ResNet-50 results are primary."

## Claim-correction checklist for the merge

- [ ] No sentence presents the §4 consolidated run as an LLM-agent execution.
- [ ] H2/RQ2 phrased as unidentifiable everywhere (title, abstract, §6, conclusion).
- [ ] "Mediation costs nothing" qualified by folding + estimand + hard/soft.
- [ ] Pool inconsistency stated per Session 27 correction.
- [ ] DermLIP licence sentence present; R50 primary.
- [ ] S30 figure/table added with preregistration + D-30.1 deviation cited.
- [ ] Displayed-explanation claims carry the S25 orientation correction.
- [ ] `make verify` green after merge; PDF rebuilt from merged source.
