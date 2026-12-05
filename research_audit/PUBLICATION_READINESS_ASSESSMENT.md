# Publication Readiness Assessment — Concept-CBM Guidelines

**Date:** 2026-12-05 · **Evidence base:** `INDEPENDENT_SCIENTIFIC_AUDIT.md` (incl. Session 30),
`LITERATURE_AND_NOVELTY_MATRIX.md`. Venue scope statements below are directional
standard knowledge about each outlet's remit; **verify current aims, formats and any
article-processing charges on the publisher site at submission time** (no fee figures are
asserted here because none were verified in this cycle).

## Classification

**Current classification: Promising but requires major improvements.**
**After the revisions drafted in `MANUSCRIPT_REVISION.md` are merged and the
agent-language corrections applied: Potentially suitable for a specialized peer-reviewed
venue.** It is not, on present evidence, a strong candidate for a reputable selective
international venue, and not competitive for a highly selective one. No percentile claim
is made or warranted.

## 1. Current readiness — what exists

- A complete frozen evidence base on the remote repository (manuscript v2, 15 figures,
  defence deck, 790-test suite — Medium confidence, artifacts remote-only in this cycle).
- A consolidated executed notebook (local) whose §§19–23 display S24–S29 results and whose
  new §27 adds Session 30.
- Session 30 (new): preregistered folding × encoding × estimand sensitivity analysis with
  bit-identical rerun. **High confidence.**

## 2. Scientific strengths (submission assets)

1. Self-correcting arc: small-split negative → powered decomposition (S24) → remedy
   controls (S28) → folding stress-test (S30). Reviewers reward demonstrated scepticism
   toward one's own headline.
2. Matched-random intervention controls and identifiability vocabulary rare in CBM papers.
3. A clean, bounded measurement contribution (Literature Matrix gap statement) with
   preregistration and a working sanity gate.

## 3. Critical weaknesses (must be fixed or framed before submission)

1. **H2/guideline-effect language** anywhere in title/abstract/conclusions must be removed
   or demoted to "unidentifiable here; future design in §X". (Blocks any venue.)
2. **Agent provenance:** the showcase notebook execution used `invalid_fallback`. The
   manuscript must describe the prospective-v2 cached-call provenance accurately and
   never cite the fallback run as an agent experiment.
3. **DermLIP licensing:** research-use-only features cannot headline a redistributable
   artifact. R50-primary framing required (or permission documented).
4. **Calibration:** soft-CBM miscalibration (slope 2.61 R50 in S24) must be reported
   alongside AUROC equivalence or the equivalence claim is misleading.
5. **Manuscript staleness:** merge S27 correction (pool inconsistency = 0, not 12.7%) and
   S30 folding/estimand caveats; the current §6.3 sentence needs both.
6. **Single-dataset scope + no patient IDs:** must be a stated limitation, with the
   prefix≠patient point made explicitly (S26/S30).

## 4. Remaining work (priority order)

1. Merge `MANUSCRIPT_REVISION.md` into the manuscript; rebuild PDF on the remote repo.
2. Calibration analysis from saved S30 OOF predictions (no refit needed) + reliability figure.
3. Agent-language/provenance correction pass over manuscript, README, deck (Phase-8 alignment).
4. R50-primary reframing; DermLIP demoted to sensitivity analysis with licence note.
5. (Optional, strengthens resubmission) RQ4′ agent-identifiability experiment per
   `RECOMMENDED_RESEARCH_DIRECTION.md` — the only route to any guideline-effect claim.

## 5–7. Venue candidates

| Venue | Why it fits | Bar / notes |
|---|---|---|
| **Artificial Intelligence in Medicine** (Elsevier journal) | Specialist home for AI-methods-in-medicine measurement/evaluation papers; negative results with rigorous protocols are in scope | Major-revision risk on novelty framing; the S30 measurement contribution is the right size for this journal class |
| **Journal of Biomedical Informatics** (Elsevier) | Biomedical informatics methodology + evaluation rigor | Expects informatics significance beyond a single-dataset sensitivity study; needs the calibration + identifiability framing done well |
| **Pattern Recognition** (Elsevier) | Pattern-recognition methodology/benchmarking | Higher novelty bar; would likely demand multi-dataset evidence — stretch goal only |
| **Scientific Reports** (Springer Nature) | Broad-scope, soundness-over-novelty review; negative/measurement results acceptable | Article-processing charge applies (verify current amount); less selective, lower prestige signal |
| **IEEE J. Biomedical & Health Informatics** (venue of the Derm7pt paper) | Perfect topical match | Selective; a sensitivity study without a new method is a hard sell — aspirational, low probability |
| **Workshops** (MICCAI / NeurIPS / ICML-affiliated trustworthy-ML or medical-XAI workshops; cf. per-year CFPs) | Fast feedback, community visibility for measurement papers | Often non-archival or lightly reviewed; good **pre-submission** venue, not a terminal record |

**Not recommended:** top-tier ML conferences (NeurIPS/ICML/ICLR main track) or MICCAI main
track on current evidence — no new method, single small dataset, unidentifiable headline
hypothesis. Submitting there would predictably waste a review cycle.

## 8. Likely reviewer objections (and the evidence that answers each)

1. *"What is new beyond a sensitivity analysis?"* → The gap statement + the fact that the
   folding effect reverses the strength (not just the precision) of a published-style
   equivalence claim for hard CBMs; estimand dependence is itself the finding.
2. *"Your grouped folds are class-disjoint by construction — of course performance drops."*
   → Conceded and pre-empted: S30 reports a folding effect, not pure leakage, and the
   diagnosis-coded-prefix analysis (S26) is the reason the estimand matters.
3. *"The agent/guideline story is unidentifiable — why is it in the paper?"* → It isn't,
   after revision: demoted to limitations + future design (RQ4′).
4. *"AUROC equivalence hides miscalibration."* → Calibration section (work item 2) with
   slopes/ECE under grouped folds.
5. *"DermLIP features can't be redistributed — is the paper reproducible?"* → R50-primary;
   DermLIP sensitivity with licence statement; S30 script + cached R50 features suffice
   to reproduce the primary claims.
6. *"n=534, one dataset, no patients."* → Stated limitation; PH² consistency check (S29)
   included with its power floor; no generalisation claim beyond that.

## 9. Evidence required to upgrade the classification

To reach "strong candidate for a reputable international venue": the RQ4′ experiment with
divergent banks and a positive *or* cleanly-null guideline contrast, calibration study,
and either a second dataset or a licence-clean second encoder. Without those, the honest
ceiling is a specialised journal (tiers above), which — for a rigorous negative/measurement
paper — is a perfectly respectable outcome.

---

## Addendum 2026-12-05 (Sessions 31–33): what changed, and the top-5% question

The owner asked whether this work would stand worldwide in the top ~5%. **Answer: no —
and Sessions 31–33, while strengthening the paper materially, do not change that verdict.**
Top-5% (selective main-track) work requires a new method or insight validated at scale;
this project remains a single-dataset measurement study (now a stronger one).

- **Session 31 (cross-dataset, new):** soft CBM transfers at/above the black box in both
  directions (PH²→Derm7pt +0.064 [0.029, 0.101]); hard CBM fails Derm7pt→PH² (−0.069);
  the checklist rule transfers best (0.936/0.945). Alignment gates passed (within-PH²
  BB 0.954). This is the first cross-cohort evidence in the project and directly addresses
  the external-validity objection — within two small public archives.
- **Session 32 (calibration, new):** DermLIP well calibrated (slopes 0.91–1.06, ECE ≤ 0.041);
  ResNet-50 moderately miscalibrated for all conditions (0.63–0.75). S24's extreme soft
  slope (2.61) does not replicate under repeat-averaging — calibration is estimand-sensitive too.
- **Session 33 (agent RQ4′, new):** properly executed agent run (qwen2.5:3b correct tag,
  logged calls, 19/20 valid). Guideline arm selected exactly the three major checklist
  criteria in every valid draw; unconstrained arm selected generic ABCDE distractors;
  9/9 pairs diverged (H2 testable by the preregistered rule), yet downstream grouped
  AUROC difference is −0.016 [−0.066, +0.035] — **inconclusive**. Caveat: draws
  mode-collapse (≈1 distinct G bank, ≈4 U banks), so effective n ≪ 10 pairs.
  *Weakness 5 (agent provenance) is therefore partially resolved:* an executed, logged
  agent experiment now exists; its result is "bank composition changes, downstream effect
  undetectable at this scale/design" — not a guideline-effect vindication.

**Revised ceiling:** strong specialist-journal measurement paper (Readiness §5–7 venues);
workshop-to-main-track conversion would additionally require a new method, multi-site data,
and human validation — none of which additional analysis of Derm7pt can supply. Claiming
top-5% standing on this evidence base would be exactly the overstatement this audit exists
to prevent.
