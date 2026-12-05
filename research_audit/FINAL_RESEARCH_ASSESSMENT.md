# Final Research Assessment

**Date:** 2026-12-05 · **Branch:** `main` · **Base commit at start of this work:** `ddf13d3`
**Question this document answers:** did we actually conduct meaningful research, what is the
contribution, is it publishable, how does it compare internationally, and what remains?

Every statement below is tied to an artifact that exists in the repository.

---

## A. Did we actually conduct meaningful research?

**What was already there (v1.0).** A preregistered CBM study on Derm7pt with frozen artifacts, a
blocked experiment reported as blocked, an intervention endpoint, a pruning endpoint, an encoder
follow-up, an independent audit and a correction pass. Its central claim was a negative: the
guideline-conditioned agent premise was "not supported". The measurement behind that claim was a
single 80-case contrast.

**What this revision added (new experiments, executed this session).**

1. A **powered re-evaluation** of the accuracy cost of concept mediation: 534 cases, repeated nested
   5-fold CV × 10 repeats, two frozen encoders, twelve conditions, paired equivalence tests at
   0.02 and 0.05, Holm correction, a power statement, and a label-permutation negative control.
2. A **factorial decomposition** (encoder × head family × bank size) with difference-in-differences
   on identical cases.
3. A **model-level guideline conditioning experiment**: a 2-parameter monotone label head encoding
   the published seven-point rule, with a free-head comparison and a weight-permuted control.
4. A **corrected attribution audit**: the frozen statistic reproduced, the orientation defect
   identified, the corrected statistic measured, the residual explained analytically (to 10⁻¹⁶),
   and decision sufficiency measured by exact subset enumeration.
5. A **metadata audit** that identifies Derm7pt's directory prefix and re-scopes the
   grouped-split sensitivity analysis and its baselines.
6. A **robustness programme**: margin translation into balanced accuracy, repeat-level inference
   complementing the case bootstrap, and permutation controls for both encoders.

**What changed as a result.** The study's central verdict inverted in substance: from "the CBM is not
distinguishable from a black box, and the premise fails" to "concept mediation is equivalent to the
black box at a 0.05 AUROC margin, and the encoder is what matters". One of the project's own headline
findings was retracted as an auditing artefact.

**What remains incomplete.** External validation on a second cohort; architectural baselines
(CEM / HybridCBM / CBM-Suite); larger-agent replication; human evaluation; a fully resolved licence
position for the encoder arm. These are listed as blockers, not as future work to be waved at.

**Verdict.** Yes — meaningful research was conducted, and more of it in this session than in the
finalisation sessions that preceded it. The project moved from *an under-powered negative result with
excellent bookkeeping* to *a powered measurement with a decomposition, a structural alternative and a
correction*.

---

## B. What is our actual scientific contribution?

**Established by evidence in this repository (each with its artifact):**

| # | Contribution | Evidence | Strength |
|---|---|---|---|
| B1 | On Derm7pt, a hard or soft concept bottleneck is **equivalent to a black-box probe on identical frozen features at a 0.05 AUROC margin** (Δ = +0.004), for two independent encoders | `reports/session24_powered/analysis_r50.json`, `analysis_dermlip.json` | strong: paired, nested, 534 cases, declared margins, two variance models, permutation control |
| B2 | The **encoder dominates** every concept-layer choice by an order of magnitude: +0.087 to +0.109 AUROC on all conditions, with the mediation-cost DiD ≈ 0 | `cross_encoder.json` | strong |
| B3 | **Annotation noise sets the ceiling** (0.958 with true concepts) while the encoder sets the distance to it (0.808 → 0.896) — which reconciles two published diagnoses that read as contradictory | `condition_metrics_*.csv`, §3, §6.3 | strong as measurement; the reconciliation is an interpretation |
| B4 | A **2-parameter monotone head encoding the published clinical rule** matches a 28–52-parameter free head within a 0.02 margin, and improves log-loss by 0.081–0.097 on a soft bottleneck | `analysis_*.json` H-C1, S-3 | strong for the equivalence; the calibration gain is a real trade with ≤0.018 AUROC |
| B5 | The **clinical weights carry no detectable signal**: a weight-permuted control is equivalent in AUROC | `analysis_*.json` H-C3, S-7 | strong as a null; it caps the "guideline knowledge" claim |
| B6 | A previously reported **"unfaithful explanation" result was a sign convention**; corrected, agreement is 0.7375/τ +0.533, and the residual is the per-concept reference constant | `attribution_results.json` | strong: both orientations reproduced from one checkpoint |
| B7 | **Decision sufficiency is a different object** from additive attribution: one concept preserves the predicted class in 85–100% of cases on this bank, and the displayed top-1 does so in 85–92.5% | `attribution_results.json` | strong as description; ties to Teso et al. 2026 |
| B8 | Derm7pt's **directory prefix is a diagnosis-coded source folder**, not a patient/site/batch identifier; the correct baseline for its predictive content is the class prior (+0.050 out-of-sample) | `metadata_audit.json` | strong |
| B9 | A **placebo-controlled guideline ablation**: a 3B agent responds to some guideline, not to its content (real vs matched distractor p = 0.4) | frozen `reports/agent_sensitivity.md` | moderate: one model, ten draws — but the *control* is transferable |

**Promising but not yet validated:**

- That the "no material cost" result generalises to other clinical concept sets and encoders.
- That the monotone-head calibration benefit holds beyond soft bottlenecks and beyond this dataset.
- That decision-sufficiency auditing is a useful standard (it is cheap; its utility is untested).

**Explicitly not our contribution:** LLM-authored concept banks; the phenomenon of CBM explanation
unfaithfulness; monotone constraints as a technique; Derm7pt concept-inconsistency characterisation.

---

## C. Is the research publishable?

**Honest answer: not yet, but close — as a specialist measurement paper, not a flagship one.**

| Venue class | Assessment |
|---|---|
| MICCAI iMIMIC / MIDL short | realistic target after cutting to ~9 pages and adding three figures from existing artifacts |
| Journal (JBI / AIM / Explainable AI) | plausible with major revision, especially the licence and single-dataset objections |
| NeurIPS / ICML / CVPR | not realistic: no new method, one dataset, no external validation |

What blocks submission today is not the science: it is (i) no figures for the new analysis,
(ii) the unresolved DermLIP licence for the second encoder arm, and (iii) length/format. The full
reasoning and the reviewer-objection table are in `PUBLICATION_READINESS_ASSESSMENT.md`.

---

## D. How competitive is the research internationally?

Judged against the actual 2025–2026 literature (see `LITERATURE_AND_NOVELTY_MATRIX.md`):

- **Novelty:** *low for the agent component* (LLM concept banks are established: HybridCBM CVPR 2025,
  CBVLM, ConceptCLIP), *moderate for the measurement*, *moderate for the placebo control*, *moderate
  for the attribution correction* (it is adjacent to, and must be read against, Teso et al. 2026).
- **Methodological rigour:** *above the median* for this literature — paired equivalence tests with
  declared margins, nested selection, permutation controls, a correction register that includes a
  self-correction, and a reproducible four-command re-run. Most CBM papers report a single-split point
  estimate with no equivalence test.
- **Experimental evidence:** *adequate for the claims made*, *narrow in scope* (one dataset, one
  label, one annotation layer).
- **Reproducibility:** *strong*. 790 tests, frozen artifacts, access counters, bit-exact pipeline
  reproduction, and a published protocol whose deviations are logged.
- **Significance:** *moderate*. The actionable message (encoder ≫ concept layer) is useful to
  practitioners; the correction is useful to the sub-field; neither changes clinical practice.

**No percentile is asserted.** The defensible summary is: a rigorous small-scale measurement study
with one genuinely useful negative control and one correction, competitive at specialist venues and
not at flagship ones.

---

## E. What still prevents stronger publication potential?

1. **One dataset.** Nothing addresses it without external cohort access; PH2/ISIC lack checklist
   concepts. *Blocker: data.*
2. **No new method.** An architectural contribution would be needed for a flagship venue; the
   literature already answers the architecture question. *Blocker: scope.*
3. **Licence for the encoder arm.** CC BY-NC-ND terms; features not redistributable. *Blocker:
   external clarification from the DermLIP authors.*
4. **The 0.02 margin is unresolved** (needs 1,774/688 cases). *Blocker: data size.*
5. **The guideline knowledge claim is capped** by the permuted-weight and distractor controls — this
   is a scientific limit, not a fixable defect.
6. **The agent study is one 3B model at ten draws.** A scale ladder would need API budget.
   *Blocker: funding.*
7. **No human evaluation** of explanation usefulness. *Blocker: ethics/participants.*
8. **Annotation noise bounds every absolute number.** Partially mitigable by adopting Derm7pt+.

---

## F. What was actually implemented?

**New code (all committed, all run):**

| File | Purpose |
|---|---|
| `scripts/session24_powered_eval.py` | repeated nested CV harness; 12 conditions; two encoders; permutation control |
| `scripts/session24_analysis.py` | metrics, paired bootstrap, TOST verdicts, Holm, power |
| `scripts/session24_cross_encoder.py` | encoder effects and difference-in-differences |
| `scripts/session24_margin_justification.py` | margin→balanced-accuracy exchange rate; repeat-level inference |
| `scripts/session25_attribution.py` | shipped vs removal vs exact Shapley; reference table; decision sufficiency |
| `scripts/session26_metadata_audit.py` | prefix identification, baselines, encoding re-check |
| `scripts/build_defence_deck_v2.py` | revision-2 defence deck (15 slides) |
| `scripts/build_pdf.py` | now variant-aware (`--variant v2`), v1.0 output unchanged |

**Modified code:** `scripts/session22_audit_verify.py` and `scripts/session23a_remediation_verify.py`
now accept *registered* successor digests for living documents (instead of failing on any change),
with the replaced digest and the authorising record written into the check output.

**New evidence:** `reports/session24_powered/` (out-of-fold predictions, per-condition metrics,
contrasts, power, permutation controls, cross-encoder, margin analysis, `FINDINGS.md`),
`reports/session25_attribution/`, `reports/session26_metadata/`, `reports/session24_corrections.json`.

**New documents:** `research_audit/` — independent audit, literature and novelty matrix, recommended
direction, frozen experimental protocol, peer review, publication readiness, contribution defence,
this report; `paper/manuscript_v2.md|.pdf|.html`; `docs/defence/REVISION_2_UPDATE.md` and
`Revision2_Defence_Deck.pptx`; updated `README.md`, `CITATION.cff`, `Makefile`,
`docs/LIMITATIONS_AND_DEFENCE_RISKS.md`.

**Verification performed:** frozen pipeline reproduced bit-exactly (0.745233 / 0.700229 / 0.697178);
rule reconstruction 1011/1011; checkpoint rebuilt (|ΔAUROC| 2.7×10⁻⁷); frozen S1 statistic reproduced
(0.0250 / −0.5333) and corrected (0.7375 / +0.5333); permutation controls clean; test suite
**790 passed, 0 skipped, 0 failed**.

**Not verified:** the PPTX could not be rendered visually (no LibreOffice/Chromium-to-image path for
PPTX on this machine); layout was produced with the same helpers as the working v1.0 deck, but the
slides have not been eyeballed. The manuscript PDF was regenerated and its page count checked (25).

---

## G. What is the final GitHub state?

| Field | Value |
|---|---|
| Repository | https://github.com/aminul01-g/concept-cbm-guidelines |
| Visibility | **private** (unchanged) |
| Branch | `main` |
| Content commits | `aa8ae1c` session24 · `4f5037a` session25 · `89b6c9c` session26 · `ce766fe` audit documents · `08ceb4a` manuscript v2 · `ffe4d5b` revision-2 deck · `1fb5992` make/repro · `e37e07a` registered-document pins · `57072ea` README/citation/limitations · `aded962` assessment record · `6b48ae2` rebuilt PDF |
| Push status | pushed to `origin/main`; final commit `6b48ae2` (this record: `aded962`) |
| Frozen-artifact digests | unchanged; the session-22 and session-23A verifiers pass with a registered revision for `README.md` |
| History | preserved; no force-push, no rebase, no history rewrite; all prior commits intact |
| Frozen artifacts | unchanged (`reports/adjudication_v2/`, `reports/prospective_v2/`, `experiments/prospective_v2/`) |
| Working tree | clean after the final documentation commit |
| Excluded from version control | DermLIP-derived feature caches (`data/features/derivatives/`), the 598 MB encoder weights |

---

## H. What should happen next (prioritised by scientific value)

1. **Three figures from existing artifacts** (forest plot of the declared contrasts; AUROC ladder with
   ceiling bands; encoder × head interaction). No new computation. This is the only thing between the
   current state and a workshop submission.
2. **Decide the encoder arm's fate**: obtain written clarification from the DermLIP authors, or submit
   with the ResNet-50 arm only. Do not let an unresolved licence block publication of the arm that is
   already safe.
3. **Replicate the central contrast on Derm7pt+** (Nápoles et al.; public, MIT). It is the cheapest
   possible external check of the "no material cost" result and it directly engages the one published
   paper that appears to contradict our framing.
4. **Formalise decision-sufficiency auditing** as a reusable script and report it as a table in any
   CBM paper: minimal sufficient subset distribution, and whether the displayed top-k is sufficient.
   This is 2^K logit evaluations and it is the most transferable methodological output of §8.
5. **Scale-ladder the placebo control** (3B → 7B → 14B, more draws) if funding exists. This is the
   only experiment here whose scientific value scales with compute: it converts "a small model can't
   tell guidelines apart" into "content-sensitivity appears at scale X".
6. **Fix the process defects that this audit found**, in preference to adding more documents:
   (a) never finalise a claim on a single small hold-out when more labelled data exists;
   (b) never compare two attributions without stating the orientation and the reference;
   (c) never interpret a metadata column without opening its values;
   (d) keep the correction register as the single source of truth for superseded numbers.

**What not to do next:** more documentation, more slides, or another finalisation pass. The bottleneck
on this project is now evidence, not presentation.
