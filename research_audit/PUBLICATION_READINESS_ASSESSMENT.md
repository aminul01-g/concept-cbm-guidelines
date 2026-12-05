# Publication Readiness Assessment

**Assessment date:** 2026-12-05
**Manuscript assessed:** rev. 2.0 (`paper/manuscript_v2.md`, `paper/manuscript_v2.pdf`)
**Evidence base:** frozen v2 artifacts (unchanged) + `reports/session24_powered/`,
`reports/session25_attribution/`, `reports/session26_metadata/`

---

## 1. Classification

> **Potentially suitable for a specialised peer-reviewed venue — but not yet submittable.**

Justification, and what separates this from the neighbouring categories:

- Not "not ready": the paper now has a decision-grade measurement, declared margins, equivalence
  tests, a measured power statement, a negative control, a decomposition, a correction, and full
  reproducibility from four commands. That is more methodological discipline than a typical specialist
  paper.
- Not "strong candidate for a reputable international venue": there is no new method, one dataset, and
  no external validation. A flagship-track reviewer would reject it on novelty and scope.
- The gap to "submittable" is **administrative and structural, not scientific**: the licence question
  for the encoder arm, and the absence of a figure set for the re-analysis (the results are tables and
  JSON; a venue will want 2–3 figures).

## 2. Scientific strengths

| Strength | Evidence |
|---|---|
| A measurement where the literature has point estimates | §6; equivalence at δ = 0.05 with stated power, on 534 cases, nested selection |
| A factorial decomposition that reconciles two published, apparently contradictory claims | §6.3, §6.6, §3 (Havasi vs Nápoles) |
| Negative controls for both the pipeline (label permutation) and the mechanism (weight-permuted head) | §6.5, §7.2 |
| An honest, self-correcting record | `reports/session24_corrections.json` (8 entries, one a self-correction) |
| Exceptional reproducibility | 790 tests; frozen artifacts; four-command re-run; access counters |
| A cheap structural alternative (2-parameter monotone head) with an honest null attached | §7.2 |

## 3. Critical weaknesses

1. **No new method.** The contribution is measurement. Venues with architectural expectations (NeurIPS,
   ICML, CVPR, ICCV) will reject on novelty.
2. **One dataset, no external validation.** Derm7pt only; no second cohort with the same concept
   vocabulary exists in the public domain, and PH2/ISIC lack checklist annotations.
3. **Encoder arm licence.** The DermLIP-derived features are CC BY-NC-ND-adjacent and cannot be
   redistributed; the second-largest claim depends on them. A venue may require the arm to be
   re-runnable from a gated model (it is) or removed.
4. **The 0.02 margin remains unresolved.** Reviewers who care about that resolution will note that
   1,774 cases are needed and the authors did not have them.
5. **The LLM component is a null on a 3B model.** It cannot carry a paper; it is a secondary result.
6. **No human evaluation** of explanation usefulness.
7. **No figures for the new analysis.** Tables only.

## 4. Remaining work before submission

| Priority | Task | Effort |
|---|---|---|
| 1 | Choose the venue and conform to its template and length (the current document is 25 pages with appendices; most venues want 8–12 + appendix) | medium |
| 2 | Produce three figures from `oof_predictions_*.npz`: (a) the AUROC ladder with ceiling bands, (b) forest plot of the declared contrasts at both margins, (c) encoder × head interaction / DiD | low (data exist) |
| 3 | Resolve or formally withhold the DermLIP arm (author clarification or resubmission without it) | external |
| 4 | Decide the anonymisation policy: Derm7pt is public and the repo is private; a submission may need a de-anonymised artifact release | low |
| 5 | Add a one-page "what would change our mind" statement (pre-specified replication conditions) | low |
| 6 | If time permits: replicate the central contrast on one additional public dermoscopy cohort with *approximate* concepts (e.g. a VLM-labelled subset), clearly labelled as a weaker transfer test | high |

## 5. Candidate venues

Assessed by fit, not prestige. The order is a recommendation.

| Venue | Type | Fit | Why / why not | Likely decision |
|---|---|---|---|---|
| **MICCAI workshop — iMIMIC (interpretability of ML in medical imaging)** | workshop, peer-reviewed | **strong** | exactly the intended audience for "what does interpretability cost"; short format suits a measurement + correction paper; workshop norms tolerate negative results | plausible accept after one revision cycle |
| **MICCAI workshop — AMAI (agents and ML in imaging)** | workshop | medium | fits the guideline-agent negative + placebo control, but the paper's weight has moved away from agents | plausible if reframed around the placebo control |
| **MIDL** (Medical Imaging with Deep Learning), short paper | conference, short track | medium-strong | values rigorous small-scale studies and reproducibility; open review | plausible |
| **Journal of Biomedical Informatics / Artificial Intelligence in Medicine** | journal | medium | accepts methodological evaluations with clinical framing; longer format suits the appendices; slow | plausible with major revision |
| **Explainable AI (Springer) or Pattern Recognition Letters** | journal | medium | methods/evaluation papers welcome; the monotone-head calibration result fits | plausible |
| **NeurIPS / ICML / CVPR / ICLR** | flagship | weak | no new method, one dataset | reject |
| **Nature Communications / npj Digital Medicine** | high-impact journal | very weak | requires a clinical claim with external validation | reject |

**Recommended submission path.** iMIMIC (or MIDL short) first, with the paper cut to ~9 pages: the
powered cost measurement, the decomposition, the attribution correction as a boxed methodological
note, and the agent null in two sentences. If rejected for scope, extend to a journal with the full
appendices.

## 6. Likely reviewer objections and the evidence required

| Objection | Evidence that answers it | Where it lives |
|---|---|---|
| "Absence claims need power" | 0.036/0.023 AUROC resolution; 1,774/688 cases for a 0.02 margin; two variance models agreeing | §6.2, §6.7 |
| "Is the margin meaningful?" | 0.05 AUROC ≈ 1.4–4.7 balanced-accuracy points | §6.7 |
| "Did you leak?" | label-permutation control (max 0.587 over 60 null fits); nested selection; in-fold PCA | §6.5, §5.4 |
| "Soft bottlenecks get an ensemble advantage" | disclosed, with the repeat-level counter-estimate | §6.7 |
| "Why is the rule head interesting if permuted weights work too?" | stated as a limit; the claim is about form, not content | §7.2 |
| "Your attribution correction is a bug report" | the reference-dependence and decision-sufficiency measurements generalise it | §8.3–8.5 |
| "Only one dataset" | scoped claims; no generalisation | §11 |
| "The encoder arm is not redistributable" | re-runnable from the gated public model; fallback arm exists | §12 |
| "Why not compare CEM / CBM-Suite / HybridCBM?" | the question is a fixed-encoder cost decomposition; architectural comparison is cited as the answer to a different question | §3, §11 |
| "The LLM part is weak" | placed as a scoped secondary result with a placebo control | §7.1 |

## 7. Honest prognosis

- **As a workshop/short paper:** realistic acceptance probability is moderate — the rigour is above
  the median for that track, and negative/measurement results are welcome there.
- **As a journal paper:** possible with major revision, mostly on scope (one dataset) and on the
  licence.
- **As a flagship paper:** not realistic without a new method and external validation, and no amount
  of rewriting will change that.

The manuscript should say this in its own words rather than implying more.

---

## 8. Update after revision 2.1 (Session 27)

**Readiness class: unchanged — "potentially suitable for a specialised peer-reviewed venue", still
conditional.** Two of the three blockers named in §3 are now closed and one is not.

| Blocker from §3 | Status after 2.1 |
|---|---|
| No figures for the new analysis | **closed** — `fig11`–`fig15`, each mapped to a JSON artifact in `paper/figures/SOURCES.md`, embedded at the passages they support, regenerable with `make figures-v2` |
| The ceiling was misdescribed / a limitation was wrong about its own population | **closed** — corrected, with the published census replicated and the encoding bound measured (§6.8) |
| DermLIP licence unresolved | **open** — unchanged, external dependency |
| One dataset | **open** — unchanged, data dependency |
| No architectural baselines | **open** — unchanged, scope |

**What 2.1 adds to the submission case.** The paper now contains an information-theoretic bound with a
replication gate, a decomposition of the oracle gap, and a sensitivity analysis on a
consistency-filtered subset. For a methods-and-measurement venue (iMIMIC/AMIA-style workshop, MIDL
short, a clinical-AI or explainability journal), that is a materially stronger package than revision
2.0: it gives a reviewer something to check rather than something to believe.

**What 2.1 does not fix.** It is still one dataset, one binary label, one annotation layer, no external
cohort, no new architecture. The 0.02 AUROC margin is still unresolved and the paper still says so.
Nothing here moves the work toward a flagship venue, and the honest target remains a specialist
contribution.

**Most likely new reviewer objection.** "The bound is an accuracy bound, your claims are AUROC." The
manuscript pre-empts it in the abstract and in §6.8, and claims no AUROC ceiling. The second most
likely: "the bound is Nápoles et al.'s". Answered by claiming the replication, the encoding-granularity
effect, and the gap decomposition rather than the theory itself.

**Recommended submission posture.** ResNet-50 arm only if the licence is unresolved at submission;
state the DermLIP arm as a second-encoder robustness check with features withheld; lead with the
measurement, not with the LLM agent; keep the correction register as an appendix rather than a section.

---

## 9. Update after revision 2.2 (Sessions 28–29)

**What the blocker list looks like now.** Of the six items in §4, one is closed and one is partly
addressed:

| §4 item | Status after 2.2 |
|---|---|
| No architectural baselines | **closed.** CEM, nonlinear head, distillation and a hybrid anchor fitted on the identical folds; all equivalent at 0.02–0.05, powered null (0.018–0.025). |
| One dataset, no external validation | **partly addressed.** PH² consistency check (200 cases, five concepts): rule head replicates, mediation cost small but non-zero, true-concept gap absent. Not a replication test and not described as one. |
| Licence for the DermLIP arm | unchanged |
| 0.02 margin unresolved | unchanged |
| Guideline-knowledge claim capped | unchanged |
| Agent scope (one 3B model) | unchanged |

**Does the venue assessment change? No — but the failure modes change.** A reviewer can no longer
say "you did not compare against the architecture the field uses"; they will now say "your external
cohort is 200 cases with 40 positives and cannot carry your second claim", and the manuscript concedes
that in the abstract (§6.10). The paper is more defensible and no more novel: a powered null about
architectures and a consistency check on a small external cohort are rigour, not contribution.

**Most likely new reviewer objection.** "Your CEM is an adaptation, so the null may not hold for their
training recipe." Pre-empted in §11.11 and in the protocol: the claim is scoped to head architecture
given the frozen projection, which is the comparison the cost claim requires.

**Second most likely.** "The PH² result conflates cohort, encoding granularity and bank size." The
manuscript states the interpretation as the most parsimonious reading, not an identified effect; an
examiner who wants it separated needs a third cohort with 7-point annotations, which does not exist
publicly.

**Submission posture, updated.** Unchanged in target (specialist venue: MICCAI iMIMIC / MIDL short, or
a journal with major revision). Lead with the measurement and the two controls; present PH² as a
scope-setting consistency check, never as external validation; keep the correction register as an
appendix. If space is tight, §6.9 survives and §6.10 is the compressible one — but if §6.10 is cut,
B1 must go back to being an unqualified equivalence claim, which is precisely the overstatement this
project exists to avoid.
