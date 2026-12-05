# Independent Peer Review (simulated)

**Manuscript reviewed:** `paper/manuscript_v2.md` (rev. 2.0) with the frozen evidence base and the new
artifacts under `reports/session24_powered/`, `reports/session25_attribution/`,
`reports/session26_metadata/`.
**Review date:** 2026-12-05.
**Instruction to reviewers:** be sceptical; the authors have already retracted one of their own
headline claims, so treat every remaining claim as unproven until the artifact is checked.

**Decision summary.**

| Reviewer | Recommendation | Main reason |
|---|---|---|
| 1 — novelty | **Major revision** | the strongest claim is a well-measured absence; novelty rests on the decomposition and the correction, both of which are closer to a methods note than to a discovery |
| 2 — methodology and statistics | **Major revision** | the design is sound, but the inference is internal-only and two verdicts are margin-dependent; several claims need to be weakened |
| 3 — reproducibility and significance | **Minor-to-major revision** | the pipeline is unusually reproducible, but one arm (DermLIP) may be undeliverable and the clinical significance is nil by construction |

---

## Reviewer 1 — scientific novelty

**R1.1 "The main result is an absence. An absence is only as interesting as the design that produced
it, and this design is one dataset deep."**
*Concern:* the paper's headline is that a concept bottleneck does not cost accuracy. That is valuable
only if a reader learns something general. With one dataset, one label, one concept set, the result
could be a property of Derm7pt.
*Evidence:* §6, n = 534, single dataset.
*Severity:* high.
*Resolvable:* partly. The margins, power and negative controls make the *measurement* trustworthy;
generality is a different claim and must not be made. Recommend the abstract state "on Derm7pt" in the
first sentence and drop any implicit generalisation.
*Implemented:* the abstract and §6.2 now scope every claim to Derm7pt and to the two tested encoders;
§11.3 lists external validation as unavailable rather than as future work to be waved at.

**R1.2 "The LLM negative is a null on a 3B model with ten draws. It tells us nothing about guideline
curation."**
*Concern:* the agent result will be read as "clinical guidelines don't help CBMs", which the design
cannot support.
*Evidence:* 53 calls, one local model, temperature 0, ten draws, a summary text with no criterion
definitions.
*Severity:* high for the original framing, low for the current one.
*Resolvable:* yes — by demotion and by emphasising the *placebo control* as the transferable
contribution.
*Implemented:* §7.1 is now explicitly scoped, the placebo control is named as the methodological
contribution, and the v1.0 headline ("the premise failed") is replaced in the title and abstract.

**R1.3 "The monotone rule head is a known technique (Kotłowski & Słowiński 2009; Wargnier-Dauchelle et
al. 2025; Abbas et al. 2026). Wrapping it in CBM terminology does not make it new."**
*Concern:* novelty inflation.
*Evidence:* §7.2.
*Severity:* medium.
*Resolvable:* yes — by claiming only what is measured: that the label stage of a CBM can be replaced
by two monotone parameters without AUROC loss, and that the weight content is not what does the work
(the permuted control). The paper already concedes the second point, which is its most credible
feature.
*Implemented:* §7.2 item 3 and §1's "does not claim" paragraph state this; the contribution is listed
as "guideline knowledge as a structural constraint" with the negative attached, not as a new method.

**R1.4 "The attribution section is a bug report about the authors' own code, dressed as a
contribution."**
*Concern:* correcting one's own sign error is housekeeping.
*Evidence:* §8.
*Severity:* medium-low.
*Resolvable:* partly. What elevates it is the generalisable measurement that follows: the
reference-dependence table (0.60–1.00 top-1 agreement across four references) and the
decision-sufficiency measurement (a single concept usually suffices for this bank). Software or
science, the object-confusion lesson — additive attribution ≠ decision sufficiency ≠ reference
convention — is a real and citable clarification, and it is consistent with Teso et al. (2026) while
bounding where their theorem bites.
*Implemented:* §8.4–8.5 make the general claim explicit, and §10.3 credits Teso et al. rather than
claiming the phenomenon as new.

**R1.5 "Where are the architectural alternatives? Concept Embedding Models, HybridCBM, CBM-Suite's
non-linearity and distillation. A CBM paper in 2026 that compares only a linear head and a small
softmax bottleneck is comparing obsolete baselines."**
*Concern:* the comparison set is narrow relative to the current literature.
*Evidence:* §5.1.
*Severity:* high for a venue with architectural expectations; medium for a measurement venue.
*Resolvable:* no, not within this project. Training CEMs/CBM-Suite at 534 cases with 10×5 folds on CPU
is feasible in principle but changes the paper's question from "what does the constraint cost?" to
"which architecture is best?", and the latter is already answered by the cited work.
*Documented as unresolved:* added to §11 and to the next-step roadmap; the manuscript now says
explicitly that head-family conclusions are limited to the two families tested.

---

## Reviewer 2 — methodology and statistics

**R2.1 "Repeated cross-validation is not external validation, and the intervals are too narrow because
you resample cases while the folds share information."**
*Concern:* the equivalence claims could be artefacts of optimistic variance.
*Evidence:* §5.5; bootstrap ignores fold dependence.
*Severity:* medium-high.
*Resolvable:* partly, and the authors did the right complement: a t-interval over the ten repeat-level
differences, which models repeat-to-repeat variation and is *narrower* here, not wider (§6.7). Since
both variance models agree on every 0.05 verdict, the conclusion is robust to this criticism — but the
0.02 "inconclusive" verdicts are correctly left unresolved either way.
*Implemented:* §6.7 and `margin_and_repeat_level.json`.

**R2.2 "A 0.05 AUROC margin is arbitrary. Why should anyone care about equivalence at 5 points?"**
*Concern:* margin justification.
*Evidence:* §2 margins; §6.7 exchange rate.
*Severity:* medium.
*Resolvable:* yes — and now answered quantitatively: 0.05 AUROC ≈ 1.4–4.7 balanced-accuracy points at
28% prevalence. That is a behaviourally visible difference, so equivalence at 0.05 is a substantive
claim, not a weak one.
*Implemented:* §6.7.

**R2.3 "You report twelve conditions and select the ones you discuss. Where is the multiplicity
control?"**
*Concern:* selective reporting.
*Evidence:* §6.1, §7.2.
*Severity:* medium.
*Resolvable:* yes. Five confirmatory contrasts are declared and Holm-corrected (all p_holm ≥ 0.345 —
i.e. nothing is claimed as significant); eight secondary contrasts are labelled and not used to
overturn anything. The full ladder is reported, including conditions that look bad for the authors'
argument (`R3S` loses 0.018 AUROC under ResNet-50).
*Implemented:* the family is stated in §2 and the artifact records `family` per contrast.

**R2.4 "The soft bottleneck averages five seeds and ten repeats; you are comparing an ensemble to a
single fit."**
*Concern:* the soft conditions get a free variance reduction that the linear ones do not.
*Evidence:* §5.4.
*Severity:* medium.
*Resolvable:* partly — the report now states the consequence explicitly: `C3S−BB` is −0.0069 at the
repeat level but +0.0042 pooled, precisely because pooling is an ensemble. The equivalence verdicts are
unaffected; the soft parameters' point estimates are flagged.
*Implemented:* §6.7 final paragraph.

**R2.5 "The rule head may appear equivalent only because the label stage is not the bottleneck."**
*Concern:* ceiling effects.
*Evidence:* `C3L` 0.798 vs `OR7` 0.958; the headroom is 0.16 AUROC.
*Severity:* low.
*Resolvable:* yes — there is ample headroom, and the monotone head is equivalent across both encoders
even where the free head is 0.09 AUROC higher (DermLIP). So the equivalence is not a ceiling artefact.
*Implemented:* noted in §7.2 with the numbers.

**R2.6 "The `R3S − C3S` AUROC loss (−0.018, CI excludes zero) contradicts your narrative that the rule
head is 'free'."**
*Concern:* internal tension.
*Evidence:* §7.2 row 7.
*Severity:* low-medium.
*Resolvable:* yes — it is reported as a trade (0.018 AUROC for 0.081–0.097 nats of log-loss), and it is
the only place where a material trade is detected. It is retained deliberately because it makes the
calibration claim honest.
*Implemented:* §7.2 item 2.

**R2.7 "Your own hypothesis H-A1 predicted inferiority and was wrong. Is the rest of the audit similarly
speculative?"**
*Concern:* audit reliability.
*Evidence:* `research_audit/INDEPENDENT_SCIENTIFIC_AUDIT.md` §12.
*Severity:* low.
*Resolvable:* yes — the self-correction is disclosed with its cause (over-reading an n=80 point
estimate). It strengthens rather than weakens the audit's credibility, because every other prediction
in §12 was checked against artifacts.
*Implemented:* §9.3 (S24-C7) and the audit §12.

---

## Reviewer 3 — reproducibility and practical significance

**R3.1 "The encoder arm depends on a model whose licence is unresolved. If you cannot release the
features, the main positive result is not reproducible."**
*Concern:* reproducibility of the second-largest claim.
*Evidence:* DermLIP CC BY-NC-ND terms; features git-ignored.
*Severity:* high.
*Resolvable:* partly. The model is publicly gated and downloadable under those terms, and the
extraction script is committed, so any researcher who accepts the gate can reproduce the arm. What
cannot be done is redistribute the derived features. A venue may still object. The authors should be
prepared to publish the paper with the ResNet-50 arm only.
*Implemented:* §12 states the constraint plainly; §11.7 caps the claim at one frozen encoder; the
extraction path is `scripts/session24_powered_eval.py::dermlip_features` and is committed.

**R3.2 "Neural conditions are CPU-nondeterministic. Your 'reproducible' claim is limited to the linear
parts."**
*Concern:* determinism.
*Evidence:* §11.6.
*Severity:* low.
*Resolvable:* yes — five seeds × ten folds × ten repeats, with repeat-level SDs reported (0.004–0.012).
The claim "deterministic" is made only for the linear conditions.
*Implemented:* wording changed from "reproducible" to "reproducible up to the disclosed stochastic
components".

**R3.3 "Practically, this paper tells a hospital nothing. There is no clinical validation and no
deployment study."**
*Concern:* significance.
*Evidence:* whole paper.
*Severity:* medium.
*Resolvable:* not in this project; it is a methods paper. The honest practical message is that
encoder choice matters more than concept-layer design by an order of magnitude, which is actionable
for anyone building a CBM regardless of clinical deployment.
*Implemented:* §10.1 and the abstract's last sentence.

**R3.4 "The dataset is small and its concept labels are noisy. Both your ceiling and your encoder
effect may be artefacts of annotation noise."**
*Concern:* construct validity.
*Evidence:* Nápoles et al. 2026: 16.4% inconsistent profiles.
*Severity:* medium.
*Resolvable:* partly — the ceiling is measured with *true* concepts, so annotation noise is inside
both the ceiling and every condition, which makes the *comparison* between conditions fair, though the
absolute levels are noise-limited. This is stated.
*Implemented:* §11.4 and §3's reconciliation paragraph.

**R3.5 "Can a reader actually reproduce this in an hour?"**
*Concern:* practicality.
*Evidence:* §9.4.
*Severity:* low.
*Resolvable:* yes — four commands, ~10 minutes of CPU, all artifacts regenerated into new
directories. Verified by re-running the analysis stages in this session. One qualification: the
DermLIP extraction needs the gated snapshot.
*Implemented:* §9.4; `Makefile` target `session24`.

---

## Consolidated action list and disposition

| # | Criticism | Severity | Disposition |
|---|---|---|---|
| 1 | one dataset; absence claims may not generalise | high | **resolved by scoping** (abstract, §6.2, §11.3) |
| 2 | LLM null is model-scoped | high | **resolved by demotion + placebo framing** (§7.1) |
| 3 | monotone head is known | medium | **accepted; claim narrowed** (§7.2, §1) |
| 4 | attribution section is a bug report | medium | **partly resolved**; general lesson + reference/decision measurements (§8.4–8.5) |
| 5 | no architectural alternatives (CEM, HybridCBM, CBM-Suite) | high | **unresolved**; documented (§11) and roadmap |
| 6 | CV is not external validation; fold dependence | medium-high | **resolved by the repeat-level complement** (§6.7) |
| 7 | margin arbitrariness | medium | **resolved quantitatively** (§6.7) |
| 8 | multiplicity / selective reporting | medium | **resolved**: declared family, secondary labels, full ladder |
| 9 | soft-vs-linear ensemble asymmetry | medium | **disclosed with its effect** (§6.7) |
| 10 | ceiling artefact | low | **resolved with numbers** (§7.2) |
| 11 | `R3S−C3S` trade contradicts "free" | low-medium | **retained as a trade** (§7.2) |
| 12 | the audit itself was wrong once | low | **disclosed** (§9.3, audit §12) |
| 13 | DermLIP licence limits the encoder arm | high | **unresolved**; fallback to the ResNet-50 arm stated |
| 14 | CPU nondeterminism | low | **disclosed** (§11.6) |
| 15 | no clinical significance | medium | **accepted by scope** (§12) |
| 16 | annotation noise limits absolute claims | medium | **disclosed** (§3, §11.4) |

**Net assessment of the reviewers.** The paper is now defensible as a *measurement* contribution with
a correction attached. It is not defensible as a *method* contribution, and the reviewers would
reject it at a venue that expects a new architecture. Two items (5, 13) cannot be closed within this
project and are recorded as such.

---

## Round 2 — adversarial review of revision 2.1 (Session 27 material)

The new material was reviewed as a hostile reviewer would review an added section, not as an
improvement. Each objection is stated in the reviewer's voice.

**R2-1 (Novelty) — "A rough-set consistency census is not new and not yours."**
*Concern:* the bound is the obvious application of Nápoles et al. (2026) to your own pool; the method
is theirs and the data are theirs.
*Evidence:* `research_audit/LITERATURE_AND_NOVELTY_MATRIX.md` row 11; `consistency_bound.json`.
*Severity:* high for a novelty claim, low for a measurement claim.
*Resolution:* accepted and scoped. The paper claims: (i) an **exact replication** of a published
census by an independent implementation, (ii) the **encoding-granularity** effect (raw 100.00% →
3-level 97.38% → binary 85.96%), which no cited paper measures, and (iii) the decomposition of the
oracle gap (2.6 points irreducible, 6.5 estimation). It does **not** claim rough-set theory, the
Derm7pt+ benchmark, or the discovery of annotation inconsistency. The section is framed as a bound,
not a discovery.

**R2-2 (Method) — "Your bound does not bound what you claim."**
*Concern:* your headline claims are AUROC; your bound is an accuracy ceiling. You cannot use one to
support the other.
*Evidence:* the census is over label-consistency, which constrains 0–1 accuracy only.
*Severity:* high if unaddressed; fatal if the bound were used to support the AUROC equivalence.
*Resolution:* resolved by scope. The manuscript states twice (abstract, §6.8) that no AUROC ceiling is
claimed, and the bound is used only for (i) the accuracy decomposition and (ii) the argument that
annotation noise does not explain the oracle gap. The AUROC equivalence stands on its own TOST.

**R2-3 (Method) — "The 'ceiling' you tested against was chosen after seeing that it failed."**
*Concern:* the pre-registered comparator (profile lookup) was replaced by the omniscient bound after
the lookup was beaten.
*Evidence:* `S27_H4_achievable_ceiling.construct_validity`, `decision_rule_status = VOID`.
*Severity:* medium. This is exactly the p-hacking shape, even though nothing was tuned to a favourable
result.
*Resolution:* **partly resolved.** The substitution is defensible in principle — an omniscient bound is
a theorem, so it is admissible regardless of outcomes — but the sequence of events is disclosed in the
protocol deviation (`S27-C4`), in §6.8, and here. The void rule is retained in the artifact rather
than deleted. A reviewer may still discount the 6.5-point decomposition; the paper's central claim does
not depend on it.

**R2-4 (Statistics) — "The subset robustness analysis is underpowered on purpose."**
*Concern:* 491 cases instead of 534, and one δ = 0.02 verdict flips to inconclusive; the flip is
buried in a sensitivity paragraph.
*Evidence:* `S27_H5_subset_robustness`; `C3L−C1L` −0.0101 [−0.0209, +0.0011].
*Severity:* low-medium.
*Resolution:* disclosed in §6.8 with the exact interval and the reason (43 fewer cases widen the
interval by 0.0017). The δ = 0.05 verdicts — which are the paper's claims — are unchanged. The
sensitivity analysis is not used to strengthen any claim.

**R2-5 (Generality) — "Encoding granularity will matter differently elsewhere."**
*Concern:* the 2.62-point encoding cost is a property of this checklist's granularity; on another
concept set it could be 0.2 or 20 points.
*Evidence:* one dataset, one concept layer, one label.
*Severity:* medium for generalisation; none for the within-dataset claim.
*Resolution:* accepted and stated (§11.4, audit §13.4 item 6). The transferable claim is the
*mechanism* — coarsening a partition can only lower the ceiling — not the magnitude.

**R2-6 (Completeness) — "Still no CEM, HybridCBM or CBM-Suite baseline."**
*Concern:* unchanged from round 1; a fixed-encoder decomposition does not substitute for comparing
against the architectures the field uses.
*Evidence:* literature matrix; §11.
*Severity:* high for a flagship venue.
*Resolution:* **unresolved.** Recorded as the primary roadmap item; not fixable within the current
artifact set without new fitting runs and, for CEM, a probabilistic bottleneck implementation.

**R2-7 (Presentation) — "The paper had no figures for its main evidence."**
*Concern:* round 1's version had five new numeric results and zero new figures.
*Evidence:* `paper/figures/fig11`–`fig15`, `SOURCES.md`, `scripts/build_v2_figures.py`.
*Severity:* medium.
*Resolution:* **resolved.** Five figures, each mapped to a committed artifact, embedded at the passages
they support, and regenerable from JSON with one command. The figures were visually inspected for
overlap and legibility after two rendering defects were found and fixed.

**Net effect of round 2.** One new high-severity objection (R2-1, novelty of the bound) is answered by
narrowing the claim; one (R2-3) is answered only by disclosure; one (R2-6) remains unresolved. The
paper's central claim is unchanged and its evidence base is larger. The reviewer would still not call
this a method contribution.

---

## Round 3 — adversarial review of revision 2.2 (Sessions 28–29 material)

Round 2 left **R2-6** open: "no comparison against the CBM architectures the field uses". That was the
one objection that could change a verdict. Sessions 28–29 close it and raise six new objections, three
of which are only partially answered.

**R3-1 (Validity) — "Your CEM is not the CEM paper's CEM."**
*Concern:* the baseline runs on frozen features with 3-level concepts and no training-time
interventions, and the nonlinear/distilled heads are re-implemented from a description.
*Evidence:* `PROTOCOL_ADDENDUM_S28.md` (condition specification), manuscript §11.11.
*Severity:* medium.
*Resolution:* **disclosed, not resolved.** The paper describes it as an adaptation and makes no claim
of reproducing the authors' reported numbers. The claim it supports is narrow and appropriate:
*on this frozen feature space, replacing the label head family does not change the mediation verdict.*

**R3-2 (Design) — "The architecture null is an artefact of the feature space."**
*Concern:* every condition consumes 128 PCA components of a frozen encoder, where the black box itself
reaches only 0.804 AUROC (ResNet-50). If the features cap representable performance, all heads may
cluster for reasons that have nothing to do with concept mediation.
*Evidence:* §6.9 (all conditions share the projection), `C1HYB7 − BB = +0.0007` (the bypass adds
nothing, so the concept pathway is not the bottleneck), and the fact that the same harness *does*
separate conditions elsewhere (`OR7 − C1L = +0.150`).
*Severity:* **high**.
*Resolution:* **partially resolved.** The hybrid anchor and the large `OR7` separation argue against a
saturated feature space, but a claim about architecture-in-general would require end-to-end training,
which is outside this revision. The paper's sentence is scoped to "on identical frozen features",
which is exactly the comparison the cost claim is about.

**R3-3 (Interpretation) — "Two cohorts, two answers; which one is the result?"**
*Concern:* §6.2 says equivalent at 0.05; §6.10 reports −0.0264 with an interval excluding zero. A
reader will read one of them as the refutation of the other.
*Evidence:* `ph2_replication.json`, `analysis_r50.json`.
*Severity:* medium.
*Resolution:* **resolved by scoping, not by choosing.** Both are cohort-specific measurements of the
same contrast; the PH² interval lies inside the declared 0.05 margin, so it does not contradict the
equivalence verdict, and it does show that on that cohort the cost is not zero. The abstract states
both, in that order, and says the equivalence verdict is a statement about Derm7pt.

**R3-4 (Statistics) — "40 positives is not a replication."**
*Concern:* PH² cannot test equivalence at any margin used here; calling it external evidence is
overreach.
*Evidence:* `contrasts.C1L5_minus_BB.power` (detection floor 0.034); protocol S29-H3.
*Severity:* medium.
*Resolution:* **resolved.** The protocol forbade an equivalence claim before execution, the paper
labels it a consistency check, and the only claims it carries are directional. The audit (§14.3)
states the same.

**R3-5 (Attribution) — "Your concept-prediction conclusion now rests on an encoding argument."**
*Concern:* the Derm7pt gap is attributed to concept prediction; on PH² there is no gap and the
explanation offered is encoding granularity (21 profiles, 93.50% ceiling). Cohort, bank size and
granularity differ simultaneously.
*Evidence:* S27 census, §6.8, §6.10, `S29-C2`.
*Severity:* medium.
*Resolution:* **partially resolved.** The encoding explanation is coherent with the S27 theorem and
predicts the direction of the difference, but the cohort cannot separate the three confounded factors.
The paper says "most parsimonious reading, not an identified effect" and the audit repeats it.

**R3-6 (Reproducibility) — "Revision 2.1 claimed bit-exact reproduction; now you say 3e-4."**
*Concern:* if a claimed exactness was wrong, what else in the reproduction story is overstated?
*Evidence:* `PROTOCOL_DEVIATIONS_S28.md` §S28-D1; the failure was diagnosed before any result was
inspected; all 50 folds match the ledger's selected hyper-parameters; materiality is 5e-5 AUROC.
*Severity:* medium.
*Resolution:* **resolved as a correction, unresolved as a precedent.** The register now distinguishes
"bit-exact" (DermLIP, 2.3e-13) from "reproducible to optimiser tolerance" (ResNet-50, 3e-4), and no
verdict depends on the difference.

**Net effect of round 3.** The high-severity objection that motivated this revision (R2-6) is closed
with a powered null. Three new objections are answered, two are partially answered with the residual
stated in the paper (R3-2 feature space, R3-5 confounded cohort), and one is a correction. The paper
is now harder to reject on "you did not test the architectures" and easier to reject on "your
external cohort is too small to carry the second claim" — which the manuscript concedes in advance.
A method contribution is still absent, so the venue assessment does not change.
