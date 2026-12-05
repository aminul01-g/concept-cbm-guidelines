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
| B1 | On Derm7pt, a hard or soft concept bottleneck is **equivalent to a black-box probe on identical frozen features at a 0.05 AUROC margin** (Δ = +0.004), for two independent encoders **and four head architectures**; **out of cohort (PH²) the same contrast is −0.026 [−0.052, −0.005]** — inside the margin but not zero, so the verdict is cohort-scoped | `reports/session24_powered/analysis_r50.json`, `analysis_dermlip.json`, `reports/session28_architectural_baselines/analysis_*.json`, `reports/session29_external_replication/ph2_replication.json` | strong on Derm7pt (paired, nested, 534 cases, declared margins, two variance models, permutation control, powered architecture null); medium out of cohort (n = 200, 40 positives) |
| B2 | The **encoder dominates** every concept-layer choice by an order of magnitude: +0.087 to +0.109 AUROC on all conditions, with the mediation-cost DiD ≈ 0 | `cross_encoder.json` | strong |
| B3 | **Three ceilings are distinct**: annotation (0 on the analysed pool), encoding (**97.38%** accuracy, a theorem), estimation (`OR7` reaches 90.88%, i.e. 6.5 points below the bound) — and the encoder sets how far a learned model gets. The encoding ceiling replicates out of cohort (PH²: 21 profiles, **93.50%**), where the true-concept gap disappears entirely | `condition_metrics_*.csv`, `reports/session27_consistency_bound/`, `reports/session29_external_replication/ph2_replication.json`, §6.3, §6.8, §6.10 | strong as measurement; supersedes the v2.0 claim that annotation noise binds the oracle gap |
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
**788 passed, 2 skipped, 0 failed** on a clean tree (two tests compare against the working tree and skip
when it is clean; with uncommitted changes the same suite reports 790/0 — the earlier "790 passed"
figure was state-dependent, registered as `S27-C5`).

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

---

# Revision 2.1 addendum (Session 27)

**Date:** 2026-12-05. **Scope:** this addendum supersedes sections A, B, C, F and H where they conflict
with what follows, and it replaces section G's git state. The revision-2.0 text is retained above as the
record of what was believed at that point.

## A′. Did the second pass add research, or more documentation?

It added research, and it also corrected two of its own documents. Of the seven things produced:

| # | Work | Kind |
|---|---|---|
| 1 | Independent replication of the published rough-set census (305/50/306/92.1%) | verification |
| 2 | Measured census of the analysed pool (0 inconsistent profiles) | **correction** of v2.0 §11.4 |
| 3 | Encoding-granularity ceiling (100.00% → 97.38% → 85.96%, 0/14/75 forced errors) | **new measurement** |
| 4 | Oracle-gap decomposition (2.62 points irreducible, 6.53 estimation) | **new measurement** |
| 5 | Full-harness robustness run on the 491 level-consistent cases | new experiment |
| 6 | Five publication figures from committed artifacts | presentation (was a real blocker) |
| 7 | Correction of a void pre-registered comparator (`S27-C4`) | self-correction |

No new data, no new model. What changed is that the paper now states a bound it can prove, instead of
attributing an oracle gap to a mechanism it had not measured.

## B′. The contribution after 2.1

Established, in addition to B1–B9:

| # | Contribution | Evidence | Strength |
|---|---|---|---|
| B10 | The published Derm7pt inconsistency census **replicates exactly** under independent implementation | `consistency_bound.json` → `S27_H1_replication` | strong (four independent quantities) |
| B11 | After the study's own consistency filter the raw-concept ceiling is **100%**, so v2.0's "12.7% on this pool" was the pre-filter rate | `S27_H2_H3_pool` | strong (exact census) |
| B12 | The **encoding** sets a hard ceiling: 97.38% for the shipped 3-level encoding (14 forced errors), 85.96% for a binary collapse; no model or dataset change can recover those cases | `censuses.level3/binary` | strong (theorem + measurement) |
| B13 | The **oracle gap is estimation, not annotation**: `OR7` reaches 90.88% against a 97.38% bound | `S27_H4_achievable_ceiling` | strong as measurement |
| B14 | The central AUROC equivalence is **robust** to the 43 level-ambiguous cases | `S27_H5_subset_robustness` | strong (full re-run) |

Demoted or withdrawn:

- "Annotation noise sets the ceiling (0.958 with true concepts)" — **withdrawn**. 0.958 is the AUROC of a
  fitted reference, not a bound; the measured accuracy bound is 97.38%, and `OR7` sits below it.
- "12.7% of profiles on this pool are inconsistent" — **wrong population**, corrected to 0% on 534
  cases / 12.7% on the 609 pre-filter cases.

Still not claimed: any AUROC ceiling, any new method, any external validity.

## C′. Publishability

**Unchanged classification: promising, specialist-venue candidate, not a flagship paper.** Two of the
three blockers identified in revision 2.0 are now closed (figures; the misdescribed ceiling), and the
third (DermLIP licence) is external. One dataset, one label and no architectural baselines remain, and
none of them can be fixed with the available data and compute.

## D′. Competitiveness

- **Novelty:** unchanged overall. The measurement is now sharper (a theorem-backed bound) but it is an
  application of a published method to a filtered pool, not a new method.
- **Rigour:** improved. The paper now contains a replication gate, a bound, a decomposition, and a
  sensitivity analysis — and three declared self-corrections instead of two.
- **Scope:** unchanged and narrow.
- No percentile is asserted, and none should be inferred.

## F′. What was implemented

| Kind | Item |
|---|---|
| New code | `scripts/session27_consistency_bound.py` (census replication, encoding ceilings, fold-wise achievable accuracy, subset re-run), `scripts/build_v2_figures.py` (five figures) |
| New evidence | `reports/session27_consistency_bound/consistency_bound.json`, `oof_predictions_r50_consistent.npz`, `FINDINGS.md` |
| New protocol | `research_audit/PROTOCOL_ADDENDUM_S27.md` (frozen before execution; digest recorded in the artifact) |
| New figures | `paper/figures/fig11`–`fig15`, mapped in `SOURCES.md`; `make figures-v2` |
| Manuscript | revision 2.1: new §6.8, corrected abstract/§3/§5.1/§6.1/§6.3/§6.5/§11.4/§13/Appendix B, five figures embedded, rebuilt PDF (31 pages) |
| Register | `reports/session24_corrections.json` extended from 8 to 13 entries (`S27-C1`…`S27-C5`) |
| Audit trail | audit §13, peer review round 2, defence §10, readiness §8, literature update, README, Makefile |
| Frozen artifacts | untouched: v1.0 manuscript, `reports/prospective_v2/`, `reports/adjudication_v2/`, `reports/session24_powered/` |

**Verification actually performed this session:** six declared contrasts recomputed from raw OOF
predictions and matched the artifacts exactly (max abs difference 0.0); condition accuracies recomputed;
788 passed / 2 skipped / 0 failed on a clean tree; five 2026 citations retrieved and confirmed real;
published census replicated exactly; S27 executed end-to-end; PDF rebuilt and a page containing a figure
inspected visually; five figures visually inspected and two rendering defects fixed.

**Not done:** the bit-exact pipeline reproduction was not re-run (accepted from the Session-24 record,
and the OOF-level reproduction above controls the inference); PPTX not re-rendered (no LibreOffice path
on this machine); no external cohort; no larger agent model.

## H′. What should happen next (revised, by scientific value)

1. **Architectural baselines** (CBM-Suite / HybridCBM / CEM) on the same frozen features and folds. This
   is now the single largest gap to a venue that expects a method comparison. It is also the only item
   that could change a verdict rather than refine one.
2. **Decompose the 6.5-point estimation gap**: is it head capacity, regularisation, or the fold-wise
   fitting of a linear head on 9-d one-hot inputs? Cheap to test with a richer head on true concepts.
3. **Resolve the DermLIP licence**, or submit with the ResNet-50 arm and the second encoder as a
   withheld-feature robustness check.
4. **External replication** on a second concept-annotated dermoscopy cohort; without it, every claim
   stays dataset-scoped.
5. **Do not add more documentation.** The evidence-to-document ratio is the binding constraint on this
   repository now.

## G′. Final GitHub state (replaces section G)

| Field | Value |
|---|---|
| Repository | https://github.com/aminul01-g/concept-cbm-guidelines |
| Visibility | **private**, unchanged (no visibility change was made or requested) |
| Branch | `main` |
| Evidence commit | `be895ca` — S27 analysis, protocol addendum, correction register, verifier registrations |
| Manuscript/docs commit | `a9f137f` — manuscript 2.1, figures 11–15, audit trail, README, citation, Makefile |
| Push | `8ccec31..a9f137f  main -> main` to `origin` |
| History | preserved; no force-push, no rebase, no branch deletion, no history rewrite |
| Frozen artifacts | unchanged (`reports/prospective_v2/`, `reports/adjudication_v2/`, `reports/session24_powered/`, `paper/manuscript.*`) |
| Living-document digests | README successor `eb532486…` registered in both verifiers (`S27-C6`); the guards still fail on any unregistered change |
| Working tree | clean after this record commit |
| Excluded from version control | DermLIP feature caches (`data/features/derivatives/`), encoder weights |
| Test suite | 790 passed / 0 skipped with a dirty tree; on a clean checkout 788 passed / 2 skipped, both skips being clean-tree comparisons in `tests/test_session8_evidence_package.py` |

**Final commit:** the commit that carries this section. Its hash is in `git log -1` at the remote HEAD;
recording it inside itself would be circular, so the two content commits above are named explicitly.

---

## A″. Did Session 28–29 change a verdict? (revision 2.2)

**Asked for:** run the architectural baselines — "the only item that could change a verdict" — and then
do external replication. **Delivered:** both, under frozen protocols, plus one reproducibility
correction found on the way.

The honest answer has two halves.

**The architecture test did not change the verdict, and that is the result.** A Concept Embedding
Model, a nonlinear concept-to-label head, a distilled head and a hybrid side channel were fitted on
the identical 534 cases, features and 50 folds. Every declared contrast is equivalent at 0.02–0.05
(largest +0.010, smallest Holm p = 0.13) and the design resolves 0.018–0.025, so this is a *powered*
null. The best concept-only architecture closes **3.2%** (ResNet-50) and **10.3%** (DermLIP) of the
`OR7 − C1L` gap, against a pre-registered 25% threshold, so §6.3's attribution to concept prediction
survives the architecture that was designed to overturn it. Had it gone the other way, the abstract's
equivalence claim would have been rewritten; that decision rule was fixed before execution.

**The external cohort did change it — in scope, not in direction.** On PH²:

- the **rule-head equivalence replicates** (−0.0025 [−0.0119, +0.0065]) — first out-of-cohort support
  for B4;
- the **mediation cost is small but non-zero** (−0.0264 [−0.0524, −0.0052]), so "no cost" is now a
  statement about Derm7pt, not about concept mediation (`S29-C1`);
- the **true-concept gap vanishes** (+0.0005 against +0.062/+0.150), because PH²'s five-concept
  encoding collapses 200 cases into 21 profiles with a 93.50% ceiling — concept prediction binds only
  while the encoding retains label information (`S29-C2`).

**And one claim was wrong.** Revision 2.1 called the Session-24 ResNet-50 artifacts bit-reproducible.
They are not (3e-4 in probability, 5e-5 in AUROC; DermLIP is bit-exact at 2e-13). Found by the
Session-28 integrity gate before any architecture number was inspected, diagnosed as L-BFGS's
stopping tolerance, registered as `S28-C1`. No verdict moves.

**So: one verdict narrowed (B1's scope), one attribution narrowed (B3/§6.3), one measurement added
(powered architecture null), one reproducibility claim retracted.** That is what the remaining work
was worth.

## B″. Contribution after 2.2

| # | Contribution | Strength |
|---|---|---|
| B1 (scoped) | Concept mediation is equivalent to a black box on Derm7pt at 0.05, under logistic, softmax, embedding, nonlinear and distilled heads; on PH² the hard bottleneck costs 0.026 | strong on Derm7pt; medium out of cohort |
| B10 (new) | **No CBM architecture closes the true-concept gap**: the published CEM, a nonlinear head and a distilled head close ≤10% of it, with a design that resolves 0.018–0.025 | strong (powered null on identical folds) |
| B4 (extended) | The 2-parameter published-rule head matches a free head, now on a second cohort and annotation vocabulary | strong within Derm7pt; medium-high out of cohort |
| B11 (new) | **The encoding decides where the constraint lives**: between 97.38% (179 profiles) and 93.50% (21 profiles) ceilings, the true-concept gap goes from +0.150 to +0.0005 | medium (cohort/encoding/size confounded) |

## C″. Publishability after 2.2

Unchanged in target and slightly stronger in defence. A reviewer can no longer object that the
architectures were not tested, and the paper now pre-empts "your external cohort is too small" by
conceding it. What remains missing for a flagship venue is a positive method contribution, and no
amount of additional control fixes that. **Specialist venue (MICCAI iMIMIC / MIDL short) or a journal
with major revision; not a flagship paper.**

## D″. Competitiveness after 2.2

The rigour position improves: powered nulls with pre-registered decision rules, an out-of-cohort
consistency check, recorded deviations including one self-correction and one retracted exactness
claim. The novelty position does not: the architecture result is a null, and the encoding-granularity
thesis is adjacent to CBM-Suite (2026). The defensible summary is unchanged — a rigorous small-scale
measurement study, competitive at specialist venues, not at flagship ones.

## E″. What still prevents stronger publication potential

1. **No second fully-annotated cohort exists publicly.** PH² has five of seven concepts and 40
   positives; it can scope claims, not carry them. *Blocker: data.*
2. **No positive method contribution.** Architecture is now excluded as the explanation for the
   oracle gap; optimisation/regularisation/head-capacity are not separated.
3. **0.02 margin unresolved** (1,774/688 cases). *Blocker: data size.*
4. **Licence** for DermLIP unresolved; PH² not redistributable.
5. **PH² confounds cohort, encoding granularity and bank size**; separating them needs a third cohort.

## H″. What should happen next, by scientific value

1. **Decompose the 6.5-point `OR7` shortfall** into optimisation, regularisation and head capacity —
   the one remaining explanation the architecture test did not touch.
2. **A 7-point-annotated second cohort.** Nobody has one; creating one (even 150 cases with two
   annotators and an IRR estimate) would do more for this paper than any further analysis of Derm7pt.
3. **Cut to a 9-page specialist submission** using §6.2–6.3, §6.8–6.10 and §8, with the register as an
   appendix.

## G″. Final GitHub state after revision 2.2

| Item | Value |
|---|---|
| Remote / branch | `https://github.com/aminul01-g/concept-cbm-guidelines.git`, `main`, **private** |
| Evidence commit | `cd0d0d4` — protocols, deviations, three scripts, both report directories |
| Manuscript/docs commit | `488091d` — revision 2.2 manuscript (md/html/pdf, 34 pages), register at 19 entries, five audit documents, README successor digest |
| Push | `083f0c8..488091d main -> main`; `HEAD == origin/main`; working tree clean |
| Tests on the clean tree | **788 passed, 2 skipped** (the two skips are the clean-tree guards, which unskip when the tree is dirty: 790 pass there) |
| Not written into history | PH² images (144 MB, git-ignored, research-use only) and both encoders' feature caches (`data/features/` is ignored) |

**What a new reader should open, in order:** `README.md` (2.2 headline rows) →
`paper/manuscript_v2.pdf` §6.2–6.3, §6.8–6.10 → `reports/session28_architectural_baselines/FINDINGS.md` →
`reports/session29_external_replication/FINDINGS.md` → `research_audit/PROTOCOL_DEVIATIONS_S28.md`
(because a promise that fails is more informative than one that holds) →
`reports/session24_corrections.json` (19 entries, five of them from this revision).
