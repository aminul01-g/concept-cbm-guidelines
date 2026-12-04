# Final completion report

**Project:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Edition:** final defence edition, version 1.0
**Date:** 5 December 2026
**Candidate:** Aminul

This report states what was completed, what was changed, what was verified, and what remains open.
It is written for the candidate and the examiner, not as a substitute for the manuscript.

---

## 1. Deliverables and exact locations

| # | Deliverable | Path |
|---|---|---|
| 1 | Final organised project directory | repository root (`/home/aminul/Development/research/concept-cbm-guidelines`) |
| 2 | Final research manuscript (PDF) | `paper/manuscript.pdf` |
| 3 | Editable manuscript source | `paper/manuscript.md` |
| 4 | Final figures (10) and provenance | `paper/figures/fig01…fig10.png`, `paper/figures/SOURCES.md` |
| 5 | Claim–evidence matrix | `paper/claim_evidence_matrix.json` |
| 6 | Correction register | `docs/FINAL_CORRECTION_REGISTER.md` |
| 7 | Defence presentation (PPTX, 27 slides, speaker notes) | `docs/defence/Concept_CBM_Defence_Presentation.pptx` |
| 8 | Complete viva Q&A guide | `docs/defence/viva_preparation_guide.md` |
| 9 | Research explanation guide + 2-minute intro | `docs/defence/research_explanation_guide.md` |
| 10 | Slide-by-slide speaking script | `docs/defence/defence_speaking_script.md` |
| 11 | One-page Q&A card | `docs/defence/anticipated_questions_quick_reference.md` |
| 12 | Demonstration and execution guide | `docs/DEMONSTRATION_GUIDE.md` |
| 13 | Limitations and defence risks | `docs/LIMITATIONS_AND_DEFENCE_RISKS.md` |
| 14 | Repository map | `docs/REPOSITORY_MAP.md` |
| 15 | Documentation index | `docs/README.md` |
| 16 | Final project overview | `README.md` |
| 17 | Licence / third-party notice | `LICENSE`, `NOTICE.md` |
| 18 | Citation metadata | `CITATION.cff` |
| 19 | Updated GitHub repository | `https://github.com/aminul01-g/concept-cbm-guidelines` |

---

## 2. What was completed

### 2.1 Research state

The research was already executed and adjudicated. This edition did **not** run a new experiment,
refit a model, re-run the adjudication, or read held-out labels. It completed the research by:

- establishing the final reader-facing manuscript from the audited Session 23I candidate;
- applying the outstanding wording corrections (D7/C014, D2/RQ2 split label, R1, R2, R3, R6,
  R7a) in the manuscript and the final claim matrix;
- generating ten final figures from committed artifacts, with a source map;
- producing the defence, viva, explanation, and demonstration materials;
- repairing two maintenance-pin test failures so the suite reports 788 passed, 2 skipped, 0 failed;
- organising the repository, README, licensing, and notices;
- committing and pushing the final state.

### 2.2 Scientific claims preserved

| Claim | Status |
|---|---|
| Guideline-conditioned agent editing improves the bank | **Not supported / not identifiable** |
| CBM not distinguished from the black-box probe | −0.0477 [−0.119, +0.0107] |
| Every bottleneck trails the dataset's seven-point rule | ≈0.205 AUROC |
| E3 encoder follow-up | +0.104167 [+0.054167, +0.162500] |
| H3/RQ3 intervention | +0.2816 [+0.1622, +0.4042], n=55 |
| H4/RQ4 pruning | −0.0034 [−0.0489, +0.0377] |
| Trace arithmetic closure | max residual 7.77×10⁻¹⁶ |
| Displayed-vs-mechanical rank | top-1 0.025, τ −0.533 |
| Tests | 788 passed, 2 skipped, 0 failed (790 collected) |

No scientific number, interval, p-value, sample size, verdict, or citation was changed by the
finalisation. The corrections are wording and composition interpretations that were already
established by the Session 22/23A audits.

### 2.3 What was newly produced (not previously in the repository)

- `paper/manuscript.pdf` and `paper/manuscript.html` (final defence edition).
- `paper/figures/fig01…fig10.png` and `paper/figures/SOURCES.md`.
- `paper/claim_evidence_matrix.json` (final matrix, with D7/C014 corrected).
- `docs/defence/` (presentation, viva guide, explanation guide, speaking script, quick card).
- `docs/DEMONSTRATION_GUIDE.md`, `docs/LIMITATIONS_AND_DEFENCE_RISKS.md`,
  `docs/REPOSITORY_MAP.md`, `docs/FINAL_CORRECTION_REGISTER.md`, `docs/README.md`.
- `docs/FINAL_COMPLETION_REPORT.md` (this file).
- `README.md` (new public overview; the old one is preserved as `docs/HISTORICAL_README.md`).
- `LICENSE`, `NOTICE.md`, `CITATION.cff`.
- Builders: `scripts/render_final_figures.py`, `scripts/build_manuscript.py`,
  `scripts/build_pdf.py`, `scripts/build_defence_deck.py`.

### 2.4 What was repaired

| Repair | Effect |
|---|---|
| Session-18 verifier HEAD pin accepts a descendant | Evidence verifier no longer fails on a legitimate later commit |
| Session-20 footprint test accepts a committed state | Checks "no undeclared artifacts" rather than "everything untracked" |
| Session-18 / Session-20 ledger hashes re-issued for the two maintenance edits | Verifiers remain self-consistent |
| README hash pins in Session 22 / 23A verifiers re-issued | The public README is now the final overview; audit evidence is unchanged |
| D7/C014 wording corrected in the final matrix | The unsupported "four highest-accuracy concepts" clause is gone from the reader-facing matrix |

### 2.5 Verification

| Check | Result |
|---|---|
| Full test suite | **788 passed, 2 skipped, 0 failed** (790 collected; the 2 skips are clean-tree comparisons) |
| Manuscript PDF | 30 A4 pages, 10 embedded figures |
| Defence deck | 27 slides, speaker notes on every slide |
| Figure sources | 10/10 mapped in `paper/figures/SOURCES.md` |
| Frozen artifacts | unchanged (adjudication, prospective results, checkpoints) |
| Git state | committed and pushed; see §6 |

---

## 3. Repository organisation

The repository now has a clear entry point and a documented map:

```
README.md                  final overview
paper/                     manuscript, figures, claim matrix
docs/                      defence, demonstration, completion, corrections
docs/defence/              PPTX, viva guide, explanation guide, script, card
src/concept_cbm/           pipeline
scripts/                   execution, verification, builders
configs/                   preregistration and run config
concepts/                  banks and agent provenance
data/                      manifests (raw data ignored)
experiments/               checkpoints and per-run outputs
reports/                   frozen evidence and audits
tests/                     790 tests (788 pass, 2 skip on a clean tree)
```

Historical artifacts are preserved. The previous long-form engineering log is at
`docs/HISTORICAL_README.md`; it is not the current overview. `docs/REPOSITORY_MAP.md` explains
which file is authoritative for each question.

---

## 4. Remaining limitations and open items

These are **not** blockers to the academic defence. They are limits on what the study can claim,
and they are disclosed in the manuscript and the defence materials.

### 4.1 Scientific limitations

1. **Sample size.** Primary test n = 80 (23 melanoma). No equivalence or non-inferiority claim is
   licensed; H1's 0.02 margin would need ≈1,354 cases for 80% power.
2. **No patient identifiers.** Patient-level independence is unavailable. Directory prefixes carry
   label signal; 80/80 test cases share a prefix with train. Prefix-cluster sensitivity is
   reported, not a correction.
3. **Strategy-C filtering.** 75 benign cases are removed by a declared asymmetric rule. Every
   concept magnitude is specific to the filtered set; unfiltered numbers differ materially and are
   reported separately.
4. **Small agent.** The agent is qwen2.5:3b. The study is scoped to this pipeline and model scale;
   it does not claim that clinical guidelines do not help concept curation in general.
5. **Primary contrast not identifiable.** H2/RQ2 change three factors jointly and C2's bank is
   empty. The correct status is "not identifiable", not "no effect".
6. **E3 scope.** One encoder, one dataset, no fine-tuning. The ~79% web-sourced share of the
   candidate's pretraining corpus cannot be positively excluded from containing Derm7pt-derived
   figures; disclosed.
7. **H3 practical significance.** The MDE for C3 is 0.1696, above the preregistered 0.05 threshold;
   only 1/10 conditions resolve it. Mechanism confirmed, magnitude not.
8. **Pruning fragility.** The pruning threshold's bootstrap SD is 0.0575, about six times the 0.01
   threshold; 5 of 7 decisions flip under validation resampling. Reduction confirmed, equivalence
   not.
9. **No human plausibility study.** The trace audit is mechanistic. The manual trace-provenance
   audit was never defined and was not executed.
10. **Nine analyses not executed.** 127-subset enumeration, second encoder, image-level
    interventions, patient-level analyses, manual trace audit, human study, data-scale arm,
    systematic novelty confirmation, and the Session 20 model-editing experiment. They are listed,
    not replaced with stand-ins.

### 4.2 Reproducibility items

| Item | Status | Effect |
|---|---|---|
| `C1_nn` run-to-run variance | Disclosed | Quote the range (0.7391 / 0.7346 / 0.7368), not a single value |
| `ENV-OPENCLIP` lock delta | Disclosed | The lock predates the open_clip tree; 134 pins match |
| 9 git-dependent tests | Disclosed | 777 pass in a tree without `.git`; 788 pass + 2 skip with it |
| DermLIP licence | Unresolved | Weights not tracked; derived files tracked; release decision separate from the science |
| Session 20 model-editing experiment | Not executed | Gate failed before execution; zero calls, zero edits, zero test reads |

### 4.3 What would change the conclusion

A larger, identifiable factorial experiment with a non-empty unconstrained arm and a stronger
agent. If guideline conditioning improved concept quality or coverage under that design, the
negative conclusion would be scoped to this pipeline. A human study could change the explanation
conclusion, but not the classification result.

---

## 5. Integrity statement

- No experiment, model fit, adjudication re-run, or held-out-label read was performed for this
  edition.
- The ten figures are re-plots of committed artifacts.
- The manuscript builders apply only the wording, figure, and status changes recorded in
  `docs/FINAL_CORRECTION_REGISTER.md`.
- Frozen artifacts remain byte-identical: `reports/adjudication_v2/*`,
  `reports/prospective_v2/*`, `experiments/prospective_v2/*`.
- Historical artifacts that carry superseded claims are preserved, not deleted.
- No API keys, credentials, private data, or model weights are committed. Raw Derm7pt data and the
  DermLIP weight blob are git-ignored.
- The licence and third-party notice state the unresolved DermLIP position and make no legal
  interpretation.

---

## 6. Git state

| Item | Value |
|---|---|
| Branch | `main` |
| Remote | `https://github.com/aminul01-g/concept-cbm-guidelines.git` |
| Commit | `d16908c` — feat(defence): finalise manuscript, defence package, and reproducible evidence state |
| Push | `origin/main` (see the repository URL above) |

The commit is a normal forward commit; no history rewrite, force-push, or remote overwrite is
performed.

---

## 7. Final checklist

- [x] Research question and gap stated
- [x] Hypotheses and research questions adjudicated
- [x] Methodology and architecture documented
- [x] Dataset and preprocessing documented
- [x] Experimental design and statistics documented
- [x] Results and limitations documented
- [x] Contributions stated with evidence status
- [x] References verified by exact identifier (12/14; 2 retired; 0 unverified)
- [x] Figures generated from frozen artifacts
- [x] Manuscript built (PDF, 30 pages)
- [x] Defence deck built (27 slides with notes)
- [x] Viva guide, explanation guide, speaking script, quick card
- [x] Demonstration and troubleshooting guide
- [x] Repository map and README
- [x] Licence, notice, citation metadata
- [x] Full test suite passes (788 passed, 2 skipped, 0 failed)
- [x] Commit and push
