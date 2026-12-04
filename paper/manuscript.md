# Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage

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

## Abstract

Concept bottleneck models (CBMs) promise predictions that are explainable through human-defined
concepts, but their accuracy on small dermatology datasets is limited, and the value of guiding
concept-bank curation with clinical guidelines through LLM agents is untested under preregistered
conditions. We report a prospective study on the Derm7pt dermoscopic dataset in which a local LLM
agent (qwen2.5:3b) authored, edited, or left fixed concept banks under guideline-supplied and
guideline-absent conditions; banks drove frozen-encoder concept predictors and label heads; and a
mechanistic faithfulness audit instrumented the resulting trace. The study's core premise — that
guideline-conditioned agent editing improves the concept bottleneck — is **not supported**: the
primary hypothesis comparison was not identifiable (the unconstrained arm's committed bank was
empty, and the single-factor contrast could not isolate the guideline), the guideline-conditioned
bottleneck was not distinguished from the black-box probe on 80 test cases (AUROC difference
−0.0477, 95% CI [−0.119, +0.0107]), and bank composition was ruled out as the binding shortfall
(best-subset ceiling +0.0336 versus a resolvable margin of 0.0798 at this test size). Three
scoped positive results survive: (i) a preregistered follow-up encoder experiment in which a
frozen domain-pretrained DermLIP ViT-B/16 encoder improved mean per-concept test accuracy over a
bit-exact fresh-ResNet-50 control by +0.104167 (95% CI [+0.054167, +0.162500]), supporting the
interpretation that the representation limit is at least partly a pretraining-domain limit;
(ii) ground-truth concept corrections improved the target-class loss more than matched decoy
interventions, +0.2816 (95% CI [+0.1622, +0.4042], n=55 eligible cases), confirming that the
bottleneck's concepts carry label-relevant signal under an exact null; and (iii) validation-driven
pruning from seven to three concepts changed classification by −0.0034 (95% CI [−0.0489, +0.0377]),
confirming compactness at no detected accuracy cost while reducing guideline coverage. A planned
LLM model-editing experiment was blocked before execution by its own gate; it produced zero agent
calls and zero edits, and no claim about agent editing benefit is made from it. The mechanistic
audit confirmed exact internal closure of the stored explanation trace (residuals ≤ 7.77×10⁻¹⁶
under intervention) but also showed that displayed concept rankings do not track masked-concept
model effects (top-1 agreement 0.025), a presentational property that bounds what the trace may be
used to claim. We contribute the negative result, the audit method, and the corrected evidence
base; we do not claim clinical, deployment, or patient-level validity.

**Keywords:** concept bottleneck models; explainability; dermatology; dermoscopy; large language
models; agentic concept curation; faithfulness; preregistered negative results; reproducibility.

---

## 1. Introduction

Concept bottleneck models (CBMs) route prediction through an intermediate layer of human-readable
concepts, offering explanations that name clinically meaningful attributes rather than image
regions [Koh et al., ICML 2020; verified citation]. In dermoscopy, candidate concepts are concrete
(the seven-point checklist) and the datasets are small, so the concept layer's quality — which
concepts exist, what they mean, how they are annotated — is a first-order design variable
[Argenziano et al., Arch Dermatol 1998; verified; Kawahara et al., IEEE JBHI 2019; verified].
Recent work has begun to automate concept selection and concept naming with vision-language
models and LLMs [ConceptCLIP, Nat Biomed Eng 2026; verified; CBVLM, arXiv:2501.12266; verified;
MedCBR, arXiv:2603.08921; verified], adjacent work studies concept intervention for debugging
medical imaging models [Thapa et al., arXiv:2610.09031; verified], and an independent
rough-set analysis of exactly the dataset used here has documented concept-label inconsistencies
[Nápoles, Grau & Salgueiro, Sci Rep 2026; verified].

This study asks whether **guideline conditioning plus LLM-agent editing** — an agent that writes
or edits a concept bank under, or without, the published clinical checklist — produces a better
concept bottleneck for dermoscopic melanoma triage, whether the resulting model's explanation
traces are faithful, and whether the study's own evidence chain is auditable. The intended
contribution was a methodology: a frozen, preregistered pipeline in which every curation claim,
intervention claim, and faithfulness claim is decided by a pre-declared rule.

The study was executed under that methodology and **the primary premise failed**. This manuscript
reports the failure as the headline, together with the scoped findings that survived: an encoder
follow-up showing the representation limit is at least partly a pretraining-domain limit; an
intervention endpoint confirming that the concepts carry label-relevant causal signal; a
pruning endpoint showing compactness at no detected accuracy cost; and a mechanistic audit whose
results bound what the pipeline's own traces may be claimed to show. We also report a blocked
experiment honestly: a planned LLM model-editing stage failed its execution gate and **produced
zero agent calls, zero edits, and zero test reads** (Session 20); nothing in this manuscript
claims a benefit from agent model editing.

Contributions, each with its evidence status (see `paper/session23g_candidate_claim_matrix.json`
for the full claim-by-claim table):

1. **Negative core (methodologically enforced).** Under preregistration v2 with pre-declared
   decision rules, the guideline-conditioned, agent-edited bank does not show a supported
   advantage: the headline hypothesis H2 is *not identifiable* (three factors vary jointly; the
   unconstrained arm has no evaluable bank), and the classification question RQ1 is
   *inconclusive* at n=80 (§7.3).
2. **An encoder follow-up with a frozen decision rule (supported).** A preregistered follow-up
   (E3) compared one domain-pretrained encoder (DermLIP ViT-B/16, frozen) against a fresh
   ResNet-50 control through a byte-identical harness; the preregistered primary endpoint passed:
   +0.104167 mean per-concept accuracy, 95% CI [+0.054167, +0.162500] (§7.1). This is
   post-hoc relative to the original proposal and must not be read as supporting the original
   aims; no generalization beyond the tested arms is claimed.
3. **Intervention faithfulness (confirmed, scope-bounded).** Corrective ground-truth concept
   interventions beat matched decoys on target-class loss, +0.2816 (95% CI [+0.1622, +0.4042]),
   with the pre-registered minimum important effect resolved in only 1 of 10 conditions (§7.3).
4. **Pruning compactness (confirmed as a reduction, not as equivalence).** Seven concepts reduced
   to three with a classification change of −0.0034 (95% CI [−0.0489, +0.0377]); the interval is
   wider than the resolution the test split offers, so no equivalence claim is made, and
   guideline coverage falls from 1.000 to 0.429 (§7.3).
5. **Audit machinery and its own audit.** A mechanistic faithfulness audit with access counters
   (1 test feature read, 0 test label reads) established exact arithmetic closure of the trace,
   and displayed-versus-mechanical rank disagreement (top-1 0.025) that bounds the trace's
   presentational use (§8); the evidence base was then independently audited (Session 22) and
   corrected (Session 23A), with corrections and residual defects recorded, not hidden (§9).
6. **A blocked experiment reported as blocked.** Session 20's agent model-editing stage failed
   its gate precondition and executed nothing; its preregistration is a draft that was never run
   (§4.7).

---

## 2. Research objectives and questions

### 2.1 The confirmatory hypothesis bundle (proposal H1–H5)

Verdicts below are the frozen adjudication (`reports/adjudication_v2/hypothesis_verdicts.json`).

| ID | Hypothesis (abbreviated) | Verdict | Effect (95% CI) | n |
|---|---|---|---|---|
| H1 | The CBM is non-inferior to the black-box baseline within a predefined margin | **not testable under the original protocol** | margin withdrawn before testing; retrospective difference −0.0477 [−0.119, +0.0107] (descriptive only) | 80 |
| H2 | Guideline-conditioned agent editing improves concepts or coverage without material redundancy cost | **not identifiable** | — (three factors vary jointly; the unconstrained arm has no evaluable bank) | — |
| H3 | Ground-truth concept corrections improve prediction more than matched random interventions | **confirmed** | +0.2816 [+0.1622, +0.4042] | 55 of 80 eligible |
| H4 | Validation-driven pruning maintains performance within tolerance | **confirmed (as reduction; not as equivalence)** | −0.0034 [−0.0489, +0.0377] | 80 |
| H5 | Every displayed concept, criterion, and contribution traces to a stored output or explicit computation | **inconclusive due to insufficient precision** | — (needs a criterion-provenance audit that was never defined) | — |

Note H1's status: the margin was withdrawn *before* testing because the smallest margin the
80-case split could attain (0.10) was already below what would be meaningful, the prospective
sizing showed a 0.02 margin would require approximately 1,354 cases for 80% power, and the
observed difference (−0.0477) was already beyond a −0.02 margin — i.e., a non-inferiority claim
at that margin is refuted by the point estimate itself. "Not tested, never met, never failed."

![Figure 1. Verdict matrix.](figures/fig04_verdict_matrix.png)

*Figure 1. Confirmatory verdicts, verbatim from the frozen adjudication. Source:
`reports/adjudication_v2/hypothesis_verdicts.json`, `reports/adjudication_v2/rq_verdicts.json`.*

### 2.2 The research questions (RQ1–RQ5)

Verdicts are the frozen adjudication (`reports/adjudication_v2/rq_verdicts.json`).

| ID | Question (abbreviated) | Verdict | Key evidence |
|---|---|---|---|
| RQ1 | Can a guideline-conditioned, agent-edited bank support classification AUROC close to a black-box classifier? | **inconclusive (insufficient precision)** | C3−C0 = −0.0477 [−0.119, +0.0107] p 0.126; "close to" was never given a margin; every bottleneck trails the dataset's own seven-point rule by 0.2052 AUROC (recorded adjudication convention: rule 0.9443 vs representative-seed bottleneck 0.7391) |
| RQ2 | Does the agent-edited bank improve concept performance/coverage/redundancy against fixed and unconstrained banks? | **not identifiable** | pre-registered contrast C3 vs C2 confounds guideline-supplied, generation mode, and seed bank; C2's committed bank is empty (§7.3) |
| RQ3 | Do ground-truth concept corrections improve prediction more than matched random interventions? | **confirmed** | +0.2816 [+0.1622, +0.4042], null 0 exact, zero excluded in 10/10 conditions |
| RQ4 | Does validation-driven pruning reduce concept count/redundancy without reducing classification beyond tolerance? | **confirmed** | −0.0034 [−0.0489, +0.0377]; 7→3 concepts; equivalence inconclusive (interval wider than the 0.02 margin's resolution) |
| RQ5 | Can the system generate a reproducible, case-specific trace reflecting the model's concepts and computations with no unsupported narrative? | **not confirmed** | computational half confirmed (80/80 prospective traces pass automated checks; 20/20 in v1); the "accurately reflects the model's concepts" clause requires a manual/expert audit that was never defined and was not executed |

### 2.3 The post-hoc follow-up (E3)

E3 is a **post-hoc follow-up relative to the original proposal**, with its own preregistration
(`reports/session16_next_experiment_protocol.md`, sha256 `2ed8c1d5…c636`) frozen before any test
label was read in that experiment. Its question: does a domain-pretrained skin-image encoder,
plumbed through the unchanged concept/label pipeline, improve concept prediction on the corrected
split? Its preregistered decision rule: pass iff the paired-bootstrap 95% CI low is above 0 and
the point estimate is at least +0.05 on mean per-concept level accuracy across the three-concept
bank. Result: **supported** (§7.1). E3 does not reclassify the original proposal's aims; it
supplies the missing encoder contrast that the original underpowered design could not.

### 2.4 Notation

The label "C1"/"C2" collided across documents. This manuscript uses descriptive names for the
E3 encoder arms and keeps the frozen bank-condition labels for everything else. The mapping
follows the authoritative Session 18 notation table.

| Symbol used here | Meaning | Protocol label (frozen) |
|---|---|---|
| bank conditions C0–C4, X1, X2 | C0 black-box probe; C1 fixed verified seven-concept bank; C2 unconstrained agent-authored bank; C3 guideline-conditioned agent-edited bank (three concepts); C4 unedited twin of C3; X1 edit-arm guideline-off variant; X2 author-arm guideline-on variant | unchanged |
| **DermLIP arm** | E3 encoder arm: frozen `redlessone/DermLIP_ViT-B-16` (revision `2509ca14…`) through the unchanged pipeline | E3 "C1" |
| **R50 control arm** | E3 control arm: fresh `torchvision` ResNet-50 (IMAGENET1K_V1) through the identical pipeline | E3 "C2" |
| oracle | annotation-based ceiling (linear refit of the label head on ground-truth concept vectors); **not a deployable model** | unchanged |
| `*_nn` | neural-bottleneck variant of a condition (K×3 softmax bottleneck) | unchanged |

Identity facts to keep in view: conditions C1 and C4 use the identical fixed bank; C3 and X1
produce identical banks (and byte-identical checkpoints), so the edit-arm guideline contrast
"X1 vs C3" is unavailable by construction — it is the same model, not a measured zero (§7.3).

---

## 3. Related work

**Concept bottleneck models.** The CBM of Koh et al. [ICML 2020; verified citation] predicts
concepts, then labels from concepts, trading accuracy for inspectability; follow-up literature
studies interventions and leakage, and post-hoc explanation evaluation has documented how
readily saliency-style explanations decouple from model behavior [Adebayo et al., NeurIPS 2018;
verified citation]. Oikarinen and colleagues' label-free concept bottleneck models learn concepts
without concept annotations and are directly relevant background [Oikarinen et al., ICLR 2023;
arXiv:2304.06129; verified].

**Concepts and VLMs in dermatology and biomedicine.** ConceptCLIP [Nat Biomed Eng 2026;
verified] and CBVLM [arXiv:2501.12266; verified] use concept-enhanced vision–language pretraining
and LLM-generated candidate concepts; MedCBR [arXiv:2603.08921; verified] targets medical
concept-based reasoning; Thapa et al. [arXiv:2610.09031; verified] study concept intervention
for debugging medical imaging models (verified title: "Beyond Explanation: Debugging Medical
Imaging Models via Concept Intervention"). The characterizations here are drawn from
titles/abstracts and exact identifiers
only — this study's citation verifier performed exact-identifier resolution, not full-text
review, and no claim about these works beyond their existence and stated topic is made
(`reports/citation_verification.json`: 12 of 14 references verified by exact identifier; 2 retired
sources; 0 unverified; see `paper/session23g_citation_change_log.md`).

**The dataset and its annotations.** Derm7pt [Kawahara et al., IEEE JBHI 2019; verified] supplies
dermoscopic images with seven-point-checklist concept annotations; a 2026 rough-set analysis of
Derm7pt concept inconsistencies [Nápoles et al., Sci Rep 2026; verified] is directly relevant and
motivates this study's inconsistency handling (§5). The clinical guideline text used for
conditioning is the Argenziano et al. dermoscopic seven-point checklist [Arch Dermatol 1998;
verified], summarized machine-readably inside this repository.

**Positioning of this study.** To our knowledge at the level of this literature scan (itself
bounded by exact-identifier verification), no prior work conditions an LLM agent's concept-bank
editing on an explicit guideline text while auditing the resulting CBM's decision trace under
preregistration. That positioning claim rests on the scan in `reports/novelty_search.md` and must
not be stated more strongly than "not found in the scan"; a systematic review is out of scope of
what was executed; a systematic novelty review was not performed and is future work (A12).

---

## 4. Methodology and system architecture

### 4.1 Pipeline

Inputs are Derm7pt dermoscopic images on the corrected case set (§5). A frozen ResNet-50
(IMAGENET1K_V1) encodes each image; a 128-component PCA projection (fitted on the training split
only, shared across all conditions by assertion) yields the image representation. Concept
predictors are trained per concept on the train split with hyperparameters tuned on validation
only; the label head consumes the concatenated concept distributions (linear conditions:
multinomial logistic heads per concept, then a logistic label head; `C` grids and training
budgets identical across conditions). The linear pipeline is deterministic; neural conditions
(K×3 softmax bottleneck) are trained with early stopping and are not thread-deterministic on CPU.
No classification threshold exists anywhere in the pipeline. Full configuration:
`configs/prospective_v2.json`; architecture audit: `reports/model_architecture_audit.md`.

![Figure 2. End-to-end pipeline.](figures/fig01_pipeline.png)

*Figure 2. End-to-end pipeline. The manipulated variable is the concept bank (panel B); the
prediction pathway is frozen across conditions. Source: `paper/figures/SOURCES.md`.*

### 4.2 Conditions and bank construction

Seven realized conditions in the prospective bundle: C0 (black-box probe on the same features),
C1 (fixed verified seven-concept bank — the full checklist; no LLM involved), C2 (unconstrained
agent-authored bank, no guideline), C3 (guideline-conditioned agent-edited bank), C4 (the
unedited twin of C3, sharing its arm group), X1 (edit arm without guideline), X2 (author arm with
guideline), plus neural variants for each non-empty bank. Banks come from the frozen derived set
`concepts/versions/bank_v3_prospective.json` (bank id `d99493a887b8f189a8aca7239659fd491d90005c2499b71a4ff4bbea232b6576`),
which re-applies the pre-declared R1/R2/R3 pruning rules to the recorded unpruned agent outputs
of `concepts/versions/bank_v2.json` using train/valid statistics measured on the corrected case
set. Empty banks are reported as *unevaluable* with their reason and excluded from contrasts; no
substitute bank is used. The representative seed for neural conditions is selected by median
**validation** AUROC (the earlier test-AUROC convention was declared a defect and corrected,
A14).

![Figure 3. Condition design.](figures/fig03_condition_matrix.png)

*Figure 3. The seven realized conditions. C1≡C4 and C3≡X1 are identical models, not measured
zeros. Source: `reports/prospective_v2/results_test.csv`.*

### 4.3 The agent

The agent is a local `qwen2.5:3b` model at temperature 0.0 (declared non-deterministic in
practice; backend noise is recorded, not hidden). It produced the frozen record of
`concepts/provenance/calls_v2.jsonl` (53 calls) and `concepts/edits_v2.jsonl` (737 decisions
across 6 banks), with raw responses, prompt hashes, and validation verdicts (3 recorded
validation failures and retries). A provenance audit passed all eight structural checks
(every decision references a real call; revise decisions change content; agent rows carry prompt
hashes; bank membership flags match). Guideline text: `configs/guidelines/derm7pt_seven_point.md`
(sha256 `4690ba65…`), a machine-written summary of the published checklist generated from an
in-code literal — it must not be presented as the complete clinical guideline, and it carries no
criterion definitions. The criterion weights and encoding tables were independently verified
against the publication, the dataset's own `seven_point_score` field, and upstream scoring tables
(`reports/guideline_provenance_audit.md`). A v1-era prompt-template leak (a template artifact
that could influence generation) was identified and fixed before the v2 run (recorded as M2).

### 4.4 Bank-authoring diagnostics

Because the agent's role in the primary question could not be isolated in the confirmatory
bundle (H2/RQ2, §7.3), two dedicated diagnostics bound what the agent actually does. **B1
(guideline effect on authoring)** is a single-factor paired design at the draw level (10 draws
per arm) holding generation mode, backend, model, temperature, draws, projection matcher, and
pruning inputs constant: the guideline arm (X2) retained a mean 6.3 annotated concepts per draw
against 0.3 for the no-guideline arm (C2) — a paired difference of +6.0 concepts per draw
(SD 1.49071, 10/10 draws positive, two-sided signed-rank p = 0.001953125, the attainable floor
at n=10; sign test agrees). **Agent sensitivity diagnostic** re-ran the agent under five
guideline variants (real, none, permuted, distractor, criteria-only; 10 repeats each): the real
guideline separates from its absence (paired per-draw agreement p = 0.0) but **not** from an
unrelated distractor guideline of identical shape (p = 0.4). Conclusion as recorded: *the agent
responds to some guideline, not to its content*, and its outputs are unstable against themselves;
this bounds what can be claimed from this pipeline at this model scale and is not evidence that
clinical guidelines do not help concept curation.

![Figure 4. Guideline effect.](figures/fig10_guideline_effect.png)

*Figure 4. The agent responds to some guideline, not to its content: authoring separation is
large, but a matched distractor is not distinguishable from the real guideline. Source:
`reports/adjudication_v2/h2_analysis.json`, `reports/agent_sensitivity.md`.*

### 4.5 Explanation traces

Each linear condition emits case-specific explanation traces: per-concept predicted levels and
confidences, per-concept contributions to the logit decomposition, and a correction
counterfactual. The corrected trace schema (v2) removed four displayed fields that were
tautological or dataset-derived (a tautological "annotated value is correct" flag; a by-
construction residual; the dataset label and diagnosis text, moved to an explicitly named
`ground_truth` block); trace coverage and internal consistency are audited in §8. Traces are
regenerated with a timestamp, so two runs are not byte-identical; the content is reproducible
given the head.

### 4.6 The blocked model-editing experiment (Session 20)

A separate preregistered experiment (LLM edits to model internals/parameters rather than
concepts) exists as `experiments/session20_agent_editing/preregistration.md` in **DRAFT — NOT
EXECUTED** status. Its gate assessment failed before any execution: stage-0 tally 4 established /
1 with limit / 2 not established, with the authoritative guideline source and the primary-endpoint
definition unmet, and precondition P0-1 failed because no condition had a permitted determinism
claim. Execution counters are all zero: `agent_calls_made = 0`, `agent_edits_generated = 0`,
`test_reads = 0`, `files_modified = 0`. **No model-editing benefit claim exists in this study.**
Historical agent-bank comparisons elsewhere in the repository are scoped to the evaluated
variants only and are pruning contrasts where noted (X1/X2 arms).

---

## 5. Dataset, annotations, and preprocessing

**Dataset.** Derm7pt (public, de-identified): 1,011 rows, each case one lesion with a
dermoscopic image; 1,010 released dermoscopic cases used. No patient identifier exists in the
released metadata (`case_id` is populated for 27/1,011 rows and parses as concatenated image
numbers, mapping one-to-one to cases — it must not be used as a grouping key). Lesion-level and
image-level resampling coincide; patient-level independence is *unavailable*, not established.

**Index correction (PD-02).** Official-split membership is resolved by positional row offset,
and the three released index files are asserted to partition every row exactly once. The earlier
`index == case_num` reading loaded 1,010 rows with a mis-derived pool; all artifacts from that
reading are superseded and retained unmodified. The corrected pool is 616 cases.

**Seven-point inconsistency handling (strategy C, "asymmetric Derm7pt+").** A hard bottleneck
cannot be consistent with cases whose concept profile appears under both classes. Measured on raw
categorical profiles: 50 of 305 profiles (16.4%; 30.3% of images) are inconsistent on the full
dataset (hard-bottleneck ceiling 0.9209, reproducing the ~92% figure in the literature);
28 of 220 profiles (12.73%; 143 images, 23.48%) on the executed 609-case primary pool
(hard-bottleneck ceiling 0.9294; `data/manifests/split_summary.json`). The pre-execution audit's
primary-pool figures (29 of 223 profiles, 13.0%, ceiling 0.9286; `reports/dataset_audit.md` §3.1)
use pre-PD-06 scoping and are retained as a recorded historical value (reconciliation register,
Appendix A.2); the executed manifest governs. Strategy C removes internally inconsistent
profiles asymmetrically, keeping 100% of melanomas. This is a declared study-design choice with
a selection consequence: every concept metric in this manuscript describes the
internally-consistent filtered case set, and the removed cases are released in
`data/manifests/excluded_inconsistent_cases.csv` (75 cases, all benign).

**Non-dermoscopic exclusion (PD-06).** Nine rows carry a clinical image in the dermoscopic
column (byte-identical `clinic`/`derm` paths; dataset note "Clinical missing and replaced with
derm"), three of them melanoma. Seven lie in the primary pool and are excluded (616 → 609;
melanoma 151 → 149); the remaining two are in the official test split. The exclusion is declared
in the configuration, not silent.

**Case set.** Pool: 616 → 609 (PD-06) → 534 after the strategy-C filter (melanoma retained:
149). Primary splits: train 374 (melanoma 104, prevalence 0.278), validation 80 (22, 0.275),
test 80 (23, 0.287). The official test split was executed repeatedly during pipeline debugging
and is **reporting-only** (393 cases, 100 melanoma — post-PD-06 scoping; 395 cases, 101 melanoma
before the two PD-06 exclusions).

![Figure 5. Case flow.](figures/fig02_case_flow.png)

*Figure 5. Case flow from released rows to the primary splits. The strategy-C filter removes 75
benign cases whose concept profile is internally inconsistent; all melanoma cases are retained.
Source: `data/manifests/split_summary.json`.*

**Encoding fidelity.** The three-level concept encoding is verified against the dataset's own
`seven_point_score` by reconstructing the score from encoded levels alone: 100% agreement on
the 1,010 released cases (an earlier 5.2% disagreement, all `dotted` vascular patterns, was
fixed).

**Known data limitations (carried into §11).** Single institution/device family; no lesion masks
or region annotations (no localization claims anywhere); no patient identifiers; a directory
prefix grouping variable exists that no split respects — the executed 534-case set carries 34
distinct prefixes (10 single-class), 80/80 primary test cases share a prefix with train, and
prefix-only majority-vote accuracy is 0.821 full-dataset in-sample (Session 16 H5) and 0.7625
train-derived out-of-sample over 28 prefixes. Planning-era documents state 35 prefixes / 9
single-class under a pre-PD-06 convention, and Session 22's audit records 0.8625 as the in-sample
prefix-majority accuracy (its source computation is not identified in the record); the scope
discrepancies are carried in `paper/session23b_unresolved_items.md`. The prefix tracks something
clinically meaningful (site, difficulty, era, or acquisition batch); the effective sample size is
smaller than the case count, and any prefix-correlated batch effect is shared between train and
test.

---

## 6. Experimental design and statistical analysis

### 6.1 Preregistration

The confirmatory bundle was governed by preregistration v2 (`configs/preregistration_v2.md`,
amendments A13–A16) with conditions, banks, endpoints, decision rules, and analysis scripts
frozen before evaluation; the S-f and S-g secondary analyses were declared but never executed in
v1 and were executed under prospective_v2. E3 has its own frozen protocol and freeze file
(`experiments/session17_e3/validation_freeze.json`, sha256 `cb15024506e3…`, `test_read: false`
before scoring). Deviations from the original proposal are collected in
`reports/deviation_and_limitation_register.md` (PD-01…PD-56, plus PD-57/PD-58 proposed by
Session 23A).

### 6.2 Endpoints and rules (as frozen)

- **Classification contrasts (H1/H4/RQ1/RQ4):** case-level percentile bootstrap (B=2000,
  seed 0), two-sided 95% intervals on AUROC differences; recorded p-values are display
  quantities, decisions follow the preregistered rules.
- **H1** used a pre-declared non-inferiority margin; the margin (0.02; also examined at 0.05)
  was withdrawn before testing (§7.3) because the split cannot attain it and prospective sizing
  required n≈1,354 (0.02 margin) or n=217 (0.05 margin) for 80% power against the observed
  difference of −0.0477.
- **H3 interventional endpoint (A15):** mean over draws and eligible cases of
  [(loss before − loss after corrective) − (loss before − loss after decoy)], upward direction,
  exact null 0; eligibility requires the case's concepts to be intervention-symmetric
  (55/80 cases; 25 lesion-prefix clusters sensitivity — the primary C3 configuration; the
  C1/C4 blocks carry 26). The pre-registered minimum important effect
  δmin = 0.05 log-loss is resolved only when the minimum detectable effect at the given sample
  falls at or below 0.05.
- **RQ4 equivalence check:** compared against the 0.02 margin the protocol declares unattainable
  on this split, used explicitly as a resolution floor, not a clinical margin.
- **E3 primary:** paired bootstrap (B=2000, seed 0) on mean per-concept level accuracy across
  the C3 bank; decision: CI low > 0 **and** point ≥ +0.05; a validation-stage futility gate
  (proceed iff validation difference ≥ +0.02) ran before freeze; exactly one test read occurred,
  after the freeze.
- **Multiplicity:** the H3 secondary family (3 endpoints × 10 conditions = 30) is Holm-corrected
  at full precision; 9 comparisons are significant in the final committed A16 execution. The
  original run and earlier executions of the same A16 protocol left 10; the difference is confined
  to the run-dependent `C1_nn` displacement-matched comparison. The E3 secondary family is
  preregistered as exploratory and multiplicity-unadjusted; it reports no confirmatory claim.
- **p-value floor:** the bootstrap-facing p-value floor is 1e-12 (`P_VALUE_FLOOR` in
  `src/concept_cbm/metrics.py`); recorded 1e-12 values are floor markers, not measured
  probabilities, and the smallest non-zero value the B=2000 bootstrap could resolve is 0.001.
- **Cluster sensitivity:** a prefix-cluster bootstrap (the closest available proxy for lesion
  grouping) is reported as sensitivity only and never as a primary result.

### 6.3 The faithfulness-audit protocol (Session 21)

A frozen-checkpoint, read-only instrumentation audited the linear conditions: (P1) exact
arithmetic closure of the stored label-logit decomposition under concept interventions, mask-to-
neutral operations, and the correction counterfactual; (P2) display sufficiency — reconstruction
of the displayed risk from displayed concept blocks under two display rules; (S1) rank agreement
between displayed concept ordering and masked-concept model effects; (S2) necessity — the
label head consumes the concept tensor only, with permutation and all-neutral controls;
(S3) the C4 twin arm to separate shared-concept effects from pruned-block effects. Neural
conditions are excluded by construction (no single checkpoint; CPU thread nondeterminism). The
audit reports access counters: **1 test feature read, 0 test label reads, 0 test concept reads**.

### 6.4 Secondary analyses (S-f, S-g)

**S-f (prefix-grouped 5-fold AUROC)** re-partitions the 534-case pool into 5 prefix-disjoint
folds (grouping seed `20261012`, fixed before evaluation; 0 leaking prefixes per fold) and
re-computes the C3−C0 out-of-fold contrast. Its shipped frozen artifact carries a sign error
(misaligned pairing, R6, §9.2); the aligned recompute is +0.0228 [−0.0081, +0.0546] on the same
folds with identical pooled AUROCs (C0 0.768151, C3 0.790726). Both alignments span zero; the
conclusion "S-f does not resolve C3 vs C0" survives, and the previously propagated *stability*
reading is withdrawn. **S-g (unfiltered re-report)** recomputes concept quality on the unfiltered
609-case pool (75 recovered cases, all benign): concept accuracies shift from 0.746429 (C1) /
0.675000 (C3) on the primary test to 0.638095 / 0.520000 on recovered cases — magnitudes are
strategy-C-specific, and no AUROC is computable on recovered cases (all benign; no ranking).
S-g is never pooled with primary numbers.

---

## 7. Results

### 7.1 E3: the encoder follow-up (preregistered primary endpoint — supported)

| Quantity | Value |
|---|---|
| Primary estimand | mean per-concept level accuracy across the three-concept bank (pigment network, dots and globules, blue-whitish veil), paired DermLIP arm vs R50 control arm |
| DermLIP arm accuracy | **0.779167** (187/240) |
| R50 control arm accuracy | **0.675000** (162/240) |
| Difference (paired bootstrap, B=2000, seed 0) | **+0.104167**, 95% CI **[+0.054167, +0.162500]** (bootstrap mean 0.104240, SE 0.028643) |
| Decision | **supported** — CI low > 0 and point ≥ +0.05, exactly the preregistered rule |
| Recorded p | 1e-12 (floor marker, §6.2) |
| Validation futility gate | passed pre-freeze: validation difference +0.070833 ≥ +0.02 |
| Test reads | one, after the freeze (`test_read: false` recorded at freeze time) |
| Harness control | the fresh ResNet-50 control reproduces the shipped representation bit-exactly (feature caches byte-identical, max abs difference 0.0), so the comparison isolates the encoder |

Per-concept accuracies (DermLIP vs R50): pigment network 0.7500/0.6250; dots and globules
0.6875/0.5500; blue-whitish veil 0.9000/0.8500.

![Figure 6. Encoder follow-up.](figures/fig06_e3_encoder.png)

*Figure 6. E3 encoder follow-up. A frozen domain-pretrained encoder improves mean per-concept
accuracy by +0.104167 against a bit-exact ResNet-50 control. One encoder, one dataset, no
fine-tuning. Source: `reports/session17_e3_results.json`.*

**Secondary results (exploratory by protocol; cannot overturn the primary).** Downstream label
AUROC under the recorded refit convention: 0.905416 (DermLIP) vs 0.697178 (R50), difference
+0.208220 [95% CI +0.086820, +0.347829]. Paired per-concept log-loss difference: −0.345104
[−0.494819, −0.208542]. All-seven concept accuracy (beyond the three-concept bank): +0.062447
[+0.026741, +0.098214]. Oracle C3 refit minus DermLIP arm: +0.008590 [−0.071653, +0.097664],
p 0.879 — statistically indistinguishable, i.e., the DermLIP arm's concepts carry most of the
annotation-based signal for this bank; oracle C3 refit minus R50 control: +0.216811
[+0.092718, +0.344583] (Session 22's independently recomputed rounded-anchor value is +0.216629;
the artifact value governs).

**Scope of the E3 claim (hard limits).** One eligible candidate was evaluated, by design; no
claim is made about pretrained encoders in general. No fine-tuning was performed (a fine-tuned
encoder is a different experiment). Derm7pt-only; no clinical, deployment, or patient-level
claim. The ~79% web-sourced share of the candidate's pretraining corpus cannot be positively
excluded from containing Derm7pt-derived figures; eligibility follows the documented sources.
The effect direction was preregistered in E3's own protocol; relative to the original proposal,
E3 is post-hoc.

### 7.2 The confirmatory bundle: nothing stands as a supported advantage

The headline comparison is C3 (guideline-conditioned, agent-edited) versus C0 (black-box), plus
the pruning/editing contrasts within the frozen bundle:

| Contrast | Effect (95% CI, B=2000) | p (recorded) | Reading |
|---|---|---|---|
| H1/RQ1: C3 − C0 (classification, descriptive) | −0.0477 [−0.119, +0.0107] | 0.126 | not distinguished on 80 cases; interval far too wide for "close to" |
| C3 − C4 (pruning/editing effect) | −0.0034 [−0.0489, +0.0377] | 0.895 | one contrast, not two: C1≡C4 and C3≡X1 are identical conditions |
| C3 − C1 (fixed bank) | −0.0034 [−0.0489, +0.0377] | 0.895 | same contrast as above (C1≡C4 identity) |
| RQ2' X1 − C3 (edit-arm guideline) | unavailable | — | identical banks by construction — the same model; not a measured zero |
| RQ2' X2 − C2 (author-arm guideline) | unevaluable | — | C2's committed bank is empty (no concept vector to train) |

Condition AUROC anchors (context): C0 0.745233; C3 0.697178; C1 0.700229; the dataset's own
seven-point rule 0.9443; recorded adjudication gap to the rule 0.2052 (rule vs representative-seed
bottleneck convention, §2.2). Neural-condition seed-level test (C1_nn vs C3_nn, 10 seeds,
Wilcoxon statistic 7.0, raw p 0.0371) is recorded as low-powered training-variance evidence, not
generalization evidence.

![Figure 7. AUROC ladder.](figures/fig05_auroc_ladder.png)

*Figure 7. Test AUROC by condition. C-Rule and oracle consume annotations and are ceilings, not
deployable models. Every learned bottleneck trails the dataset's own seven-point rule. Source:
`reports/prospective_v2/results_test.csv`.*

**H2 not identifiable — why.** The preregistered contrast C3 vs C2 varies three declared factors
jointly (guideline supplied, generation mode, seed bank) and, decisively, C2's committed bank is
empty: the unconstrained agent authored no concept with an annotated counterpart in enough draws
to form an evaluable bank, so no downstream quantity exists for the unconstrained arm; with the
`unevaluable` policy (no substitute banks) the H2 disjunct about concept-level performance cannot
be evaluated. What *is* established from this bundle is a **guideline effect on authoring**
(§4.4): +6.0 annotated concepts per draw (10/10 draws, p = 0.001953125 at the attainable floor)
and a coverage shift on genuinely distinct banks from 2/7 to 3/7. The authoring effect is real;
it does not make H2 as written testable, and reporting it under H2's name would claim an
evaluation that did not occur.

### 7.3 RQ3: the intervention endpoint (confirmed)

The agent-edited bank's concepts carry label-relevant causal signal under an exact null:
corrective ground-truth concept interventions beat count-matched decoy interventions by
**+0.2816 log-loss improvement** (95% CI [+0.1622, +0.4042], B=2000; n=55/80 eligible cases,
eligibility fraction 0.6875; the decoy arm's mean improvement is −0.126975 with 81.8% of cases
worsened, the corrective arm +0.154639 with 65.5% improved). Zero is excluded in 10/10
conditions; the primary estimate's per-case standard deviation is 0.449 (the SE of the mean is
0.449/√55 ≈ 0.0605; a display label "SE 0.449" in historical documents is corrected per R7a).
Cluster sensitivity (25 lesion-prefix clusters): [+0.1600, +0.4091]. The pre-registered minimum
important effect δmin = 0.05 is resolved in only **1 of 10** conditions (the neural C4 twin,
minimum detectable effect 0.0453) — the primary C3 estimate does **not** resolve δmin (MDE
0.1696), so this is confirmation of the endpoint under an exact null, not evidence of a
practically large effect. The v1-era control is retained and labelled as an *invalid* control
(it intervened on already-correct concepts and reproduced part of the treatment's own
interventions; expected difference near zero by construction — not a null finding). Multiplicity:
Holm across the 30-test secondary family leaves 9 significant in the final committed A16
execution; the original run and earlier executions of the same protocol left 10, with the
difference confined to the run-dependent `C1_nn` displacement-matched comparison. The
single-concept exchangeable contrast is significant in 0/10 conditions and supports no
confirmatory claim. The
semantics-free sharpen-argmax control bounds the mechanism at approximately 14% of the contrast
(disclosed).

![Figure 8. Intervention endpoint.](figures/fig07_intervention.png)

*Figure 8. Corrective ground-truth concept interventions beat matched decoys by +0.2816 log-loss
improvement on the C3 bank (n=55 eligible cases). The dashed line is the preregistered minimum
important effect (0.05). Source: `reports/prospective_v2/interventions/faithfulness_v2.json`.*

### 7.4 RQ4/H4: pruning (reduction confirmed; equivalence not established)

Validation-driven pruning reduced the active bank from 7 concepts to 3 with a classification
change of **−0.0034** (95% CI [−0.0489, +0.0377]; interval half-width 0.0489 against a 0.02
resolution floor → "inconclusive interval too wide"; no equivalence claim). The coverage cost is
real and large: 7/7 → 3/7 (1.000 → 0.429). Pruning-rule stability is fragile at this n: the
validation-gain threshold (0.01) is roughly one-sixth of the bootstrap SD of the gain statistic
(≈0.0575), and five of seven pruning decisions flip under resampling of validation cases; the
rules were predeclared and applied uniformly, and the fragility attaches to any particular pruned
bank's composition, not to the measured consequence.

### 7.5 Coverage, redundancy, and the corrected comparisons (R1, R2)

Coverage is a strict 1:1 concept↔criterion bijection over 7 criteria, so coverage is
**identically bank_size/7** (verified for all six banks): C1 1.0 (7 concepts), C3 0.4286 (3),
C2_unpruned 0.2857 (2). The recorded "coverage worse by 0.571" is therefore arithmetically the
four-concept bank-size deficit (0.571 = 4/7), not a curation-quality measure; only the distinct-
bank comparison that holds size apart (C2_unpruned 2/7 → C3 3/7) carries coverage information.
Redundancy (mean absolute pairwise concept correlation): C2_unpruned **0.0334** (2 pairs), C3
**0.1338** (6 pairs), C1 **0.1095** (42 pairs). The correct reading (R1): the guideline bank's
redundancy rises from 0.0334 to **0.1338, which is above the full bank's 0.1095** — the guideline
bank is more redundant than both the unconstrained bank and the complete checklist. The historical
clause "both are below the full seven-concept bank's 0.1095" is false as written; the frozen
artifact preserves it (`reports/adjudication_v2/h2_analysis.json`, sha256 `ca857d1f…`, unchanged
by design) and Session 23A corrected the generator and recorded the corrected clause
(`reports/session23a_claim_corrections.json`, R1).

**The corrected concept-accuracy comparison (R2).** On the three concepts the guideline and full
banks share (pigment network, dots and globules, blue-whitish veil), the fitted heads are the
same objects and the paired concept-accuracy difference is exactly 0.0 (se 0.0, CI [0.0, 0.0],
p = 1.0); the per-case discrete predictions are bit-identical on all 80 test cases. This was
re-derived end to end from the frozen checkpoints and feature caches by the Session 23A heavy
verifier (check `r2_shared_concept_identity`, result `passed`;
`reports/session23a_claim_corrections.json`, R2), and the head identity is visible directly in
the shipped checkpoints `experiments/prospective_v2/checkpoints/C1.npz` and `C3.npz`. The recorded
0.0714 is therefore not a paired estimand: it is the difference between C1's seven-concept macro
(0.7464) and C3's three-concept macro (0.6750), and identically
0.0714 = (4/7) × (0.8000 − 0.6750), where 0.8000 is the mean accuracy of the four concepts
guideline pruning removed and 0.6750 that of the three it retained. The removed set's mean
accuracy exceeds the retained set's, so the macro drop follows mechanically from the removal
set's composition rather than from any paired degradation of concept quality (per-concept
accuracies: `reports/prospective_v2/concept_quality.csv`). The historical "worse by 0.0714"
reading of the concept-accuracy comparison is withdrawn as written (§9.3).

![Figure 9. Pruning, coverage, redundancy.](figures/fig08_pruning_coverage.png)

*Figure 9. Pruning and bank composition. Coverage is identically bank size / 7 under the enforced
1:1 concept–criterion mapping; the corrected redundancy ordering places C3 above C1. Source:
`reports/adjudication_v2/h2_analysis.json`, `reports/prospective_v2/comparisons.json`.*

### 7.6 The oracle ceiling and the deployability gap

Annotation-based concept ceilings (linear refit of the label head on ground-truth vectors;
consumers of annotations; **not deployable**): oracle three-concept refit 0.913806; oracle
all-seven 0.941648; the dataset's own seven-point rule 0.9443. Predicted concepts trail the
annotation ceiling substantially: predicted_C1 0.700229 vs oracle all-seven 0.941648 → gap
0.241419, of which the image-to-concept prediction share is 0.888879 (Session 16 H1, supported);
predicted concepts add only +0.000763 AUROC over image features alone (0.785660 vs 0.784897),
while true-but-unpredicted concepts would add +0.155988 — the shortfall is upstream (concept
prediction), not in the label head. Concept recoverability: the shipped head reaches 0.746429
mean accuracy against a majority baseline of 0.671429; no alternative family improves the mean
materially and two concepts tie their majority baseline. These quantities define the study's
practical ceiling argument: even perfect concepts in this annotation system reach only ~0.91–0.94,
and the bottlenecks reach ~0.70–0.75 — the gap is the representation/prediction problem that E3
partially addresses, not a bank-composition problem.

### 7.7 Structural non-identifiability of bank choice

A direct enumeration of all 2⁷−1 = 127 non-empty concept subsets from the seven-concept pool
was excluded by design (127 fits); a recorded best-subset analysis bounds the effect: the
best-subset ceiling exceeds the shipped bank by **+0.033562**, below the recorded resolvable
margin at this test size (**0.079845**). Bank composition is therefore *ruled out* at this test
size as the explanation of the classification shortfall (Session 16 H3, unsupported), and the
127-fit enumeration remains unexecuted — it is listed as a not-completed analysis in the
unresolved-items companion.

### 7.8 Unfiltered re-report (S-g)

On the unfiltered 609-case pool (strategy-C filter disabled; 75 recovered cases, all benign),
concept accuracies are 0.638095 (C1) and 0.520000 (C3), against 0.746429 / 0.675000 on the
primary test split. The strategy-C filtering therefore *raises* measured concept accuracy and
every magnitude in this manuscript is specific to the filtered design; no AUROC is computable on
recovered cases (all benign). S-g is never pooled with primary numbers.

---

## 8. Mechanistic faithfulness audit (Session 21)

All values from `reports/session21_faithfulness_results.json`; neural conditions excluded by
construction; access counters 1 test feature read / 0 test label reads / 0 test concept reads.

**Reproduction gate.** The refitted bottleneck reproduces every stored probability, logit, level,
confidence, contribution, and correction value (max |Δlogit| 8.88×10⁻¹⁶; max |Δprob| 1.11×10⁻¹⁶;
tolerance 10⁻¹²), so the audit measures the same model the shipped traces describe.

**P1 — arithmetic closure (exact).** Stored label-logit decompositions close under intervention:
640 constraint/closure pairs, max residual 6.66×10⁻¹⁶; 240 mask-to-neutral pairs, max residual
7.77×10⁻¹⁶; 80 correction-counterfactual pairs, max residual 5.55×10⁻¹⁶; all within tolerance
10⁻¹², zero over-tolerance.

**P2 — display sufficiency (measurement; no threshold).** Reconstructing the displayed risk from
displayed concept blocks under display rule R1 leaves a mean absolute logit displacement of
0.4886 [0.4110, 0.5671] and flips the displayed classification in 4 of 80 cases; under R2,
0.1618 [0.1359, 0.1903], 2 of 80 flips. The displacement is structural: the label head consumes
a soft concept distribution while interventions write hard one-hots (off-manifold by
construction; mean max concept probability 0.7802; 8.75% of blocks above 0.99).

**S1 — rank agreement (presentational finding).** Displayed concept orderings do not track
masked-concept model effects: top-1 agreement 0.025 (vs null mean 0.329; permutation p = 1.0);
mean Kendall τ −0.5333 (vs null −0.0110; p = 1.0). Top-1 agreement between the displayed
ordering and the ordering induced by the display effect is 0.375. This is labelled a
*presentational property*, not a mechanism violation (the
intercept convention b/K and the neutral reference both move ranks); it bounds the trace's use
for "which concept mattered most" statements.

**S2 — necessity.** The label head consumes the concept tensor only (input width 9 = 3 concepts
× 3 levels; structural no-leakage check passed). Perturbation behavior: median |Δlogit| under
permutation 1.1470 [0.9700, 1.3426]; per-case flip rate 0.254 [0.2010, 0.3145]; all-neutral
probe mean +0.0065, median +0.3136, 12/80 flips — the model depends on concept values, with a
recorded asymmetry between mean and median neutral responses.

**S3 — the C4 twin arm.** Shared-concept blocks are bit-identical between C3 and C4 (agreement
1.0, max probability difference 0.0) — a bit-level confirmation of the C1≡C4 / C3≡X1 identity
structure; shared concept-head divergence contributes +0.5768 mean logit, pruned-block
contribution −0.6846, net effect −0.1079 (1/80 class flip).

**Scope (hard limits).** The audit measures internal consistency of a model the pipeline
produced; it does not measure human plausibility (no human study exists), clinical validity, or
image-level faithfulness, and it performs no image-space intervention. "Faithfulness" in this
manuscript always means *mechanistic trace consistency under the tested tensor interventions*.

![Figure 10. Faithfulness audit.](figures/fig09_faithfulness.png)

*Figure 10. Mechanistic audit. Exact arithmetic closure coexists with displayed-versus-mechanical
rank disagreement, the result that bounds presentational use of the trace. Source:
`reports/session21_faithfulness_results.json`.*

---

## 9. Robustness, reproduction, and corrections

### 9.1 Session 22 audit (independent, read-only)

An independent audit re-derived every reader-facing endpoint from frozen artifacts; all linear
endpoints reproduced exactly (H1/H4 CIs identical; H3 exact; E3 exact; the S-f misaligned value
exact; the aligned recompute matching Session 12's independent result). It ran all four session
verifiers without modification (47/47, 86/86, 46/46, 60/60) and a full isolated 15-stage rerun:
14/15 stages succeeded; the tests stage fails only in a tree without `.git` (9 git-dependent
tests; 777 passed). Frozen inputs: 22 of 23 byte-identical plus a recorded `ENV-OPENCLIP`
environment delta (open_clip_torch 3.3.0 tree; committed lock predates it); `agent_calls_made =
0`. `environment.lock` matches the installed environment on all 134 pins. Data-integrity checks:
zero exact duplicate images over 1,011; the nine PD-06 rows are the only same-path cases; the
closest cross-split pair is visually distinct (dHash is recorded as a screen, not evidence);
selection boundaries verified (representative seed by validation AUROC; PCA and heads train-only;
official test reporting-only; no classification threshold anywhere); E3 freeze ordering
verified. The audit classified findings into robust / fragile / unsupported (below) and issued
seven register items R1–R7.

### 9.2 Session 23A corrections (R1–R7), applied in this draft

| ID | Defect | Status | How this draft treats it |
|---|---|---|---|
| R1 | Redundancy clause "both below 0.1095" false (C3 = 0.1338 > 0.1095) | generator fixed; the frozen bundle + six living documents render the clause (in-place edits deferred) | §7.5 presents the corrected reading and preserves the artifact record |
| R2 | "Agent worse by 0.0714" on concept accuracy was a composition artifact | reproduced from frozen artifacts; living-doc restatement deferred | §7.5 presents the paired shared-concept difference as exactly 0.0 (se 0.0, CI [0,0], p 1.0; bit-identical predictions on all 80 cases) and states 0.0714 only as the composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750); the body carries this correction as of the Session 23I candidate |
| R3 | Coverage deficit "worse by 0.571" stated without the bank-size identity | verified; disclosure deferred | §7.5 states the identity coverage = bank_size/7 explicitly |
| R4 | Status-table regeneration previously reverted a correction | generator fixed; a fresh render reproduces the committed sections byte-for-byte | No living document was edited; the status table remains hash-pinned and unchanged |
| R5 | Release-checklist test counts stale | recorded drift; two maintenance-pin failures repaired in the finalization pass | §9.4 reports all observed counts and the final 788/2/0 result |
| R6 | S-f paired contrast misaligned (sign wrong; stability prose propagates it) | call site fixed; aligned sidecar produced | §6.4 and §9.3 present the aligned value and withdraw the stability claim; the frozen artifact and the sidecar are both on record |
| R7 | Display nits (SE/SD label; p-floor display rounding; latent v1 config default; seed-noise disclosures) | recorded; SE/SD fixed in this draft (R7a), config default fixed (R7c) | §7.3 uses per-case SD 0.449 / SE ≈ 0.0605 correctly; 1e-12 is labelled a floor; C1_nn run-dependence disclosed |

The two correction entries proposed for the formal deviation register are PD-57 (S-f pairing)
and PD-58 (the 0.0714 composition headline), both recorded in
`reports/session23a_claim_corrections.json`; their in-place registration is deferred (see the
unresolved-items companion).

### 9.3 Robust versus fragile: how to read every comparison in this manuscript

**Robust (survive replication and alternative conventions).** The oracle gap and information-loss
conclusion; the identity structure C1≡C4 and C3≡X1 (byte-identical checkpoints); E3 and H3
positives; the selection boundaries and freeze ordering; the corrected redundancy ordering
(R1); the coverage = bank_size/7 identity (R3).

**Fragile / exploratory (correctly labelled, never pooled with primary results).** The R2
pruning threshold and any particular pruned bank's composition (5/7 decisions flip under
resampling); the agent contrasts (they are pruning contrasts; X1/X2 arms); S-g magnitudes
(strategy-C-specific); the prefix confound (pushes AUROCs together; ordering conclusions less
affected than magnitudes); `C1_nn` (the only condition whose artifacts vary run-to-run);
statistical-floors and one-ulp last-bit arithmetic differences (H1 p 0.126 vs 0.129 under
independent recomputation — same draws, identical CIs).

**Withdrawn as written (historical documents contain the superseded text).** The redundancy
clause (R1); the 0.0714 paired reading (R2); S-f stability (R6); "SE 0.449" as a standard error
(R7a); "568 tests" (R5).

### 9.4 Test-suite context (final result)

Observed suite counts across the record: 568 (stale recipe), 786 (Session 22 working tree), 788
(Session 23A entry tree), 790 (Session 23A final, including its own verifier tests). Session 23A's
run reported **788 passed / 2 failed**; both failures were maintenance pins (a pinned Session-18
HEAD constant and a Session-20 untracked-footprint assertion), not evidence-integrity failures.
The finalization pass repaired both pins, and the full suite now reports **788 passed, 2 skipped,
0 failed** (790 collected; the 2 skips are clean-tree comparisons). The
isolated-recipe caveat stands: nine git-dependent tests need a `.git` directory.

---

## 10. Discussion

### 10.1 The negative core, stated precisely

At this scale, on this dataset, under this preregistration, the guideline-conditioned
LLM-agent-edited concept bottleneck does not show a supported advantage over simpler alternatives.
The reasons are structural, not incidental: (i) the confirmatory contrast that would measure the
premise is not identifiable (three factors confounded; the unconstrained comparator bank is
empty); (ii) on the classification endpoint, the bottleneck is statistically indistinguishable
from the black-box probe on 80 cases, with an interval too wide to support "close to" and no
predeclared margin; (iii) bank composition cannot explain the shortfall (best-subset ceiling
0.0336 < resolvable margin 0.0798); (iv) the agent responds to some guideline but not to its
content (real vs absent p = 0.0; real vs distractor p = 0.4), so "guideline conditioning" as a
mechanism is unsupported at this model scale; and (v) the planned agent model-editing experiment
never ran (gate failure; zero calls). The premise fails *by the study's own pre-declared
machinery*, which is the point of reporting it.

### 10.2 The scoped positives, stated with their limits

Three positives survived preregistration. **E3** shows the representation limit is at least
partly a pretraining-domain limit: a frozen domain-pretrained encoder moved concept accuracy by
+0.104167 against a bit-exact control — one encoder, one dataset, no fine-tuning, no generality
claim. **H3** shows the bottleneck's concepts carry label-relevant signal under an exact null
(+0.2816), while the pre-registered minimum effect is resolved in only 1/10 conditions — a
confirmation of mechanism, not of magnitude. **RQ4** shows pruning is nearly free in detected
accuracy terms (−0.0034) while costing coverage (1.000 → 0.429) and resting on volatile inclusion
decisions (5/7 flips) — compactness, not equivalence.

### 10.3 The methodological deliverable

The study's most transferable output is the machinery: frozen banks and conditions, a
bit-exact control arm for encoder comparisons, single-read freeze ordering with recorded decision
order, a p-value floor made explicit, access counters on audit code, preregistered
not-identifiable outcomes reported as such (rather than re-framed post hoc), an invalid control
retained and labelled invalid, and an independent audit followed by a correction pass whose
unresolved items stay visible. The audit also produced a cautionary mechanism result: exact
arithmetic closure of a trace (residuals ≤ 7.77×10⁻¹⁶) coexists with displayed-versus-mechanical
concept-rank disagreement (top-1 0.025) — a trace can be perfectly self-consistent and still
misleading about *why* the model decided, which is precisely the distinction mechanistic
faithfulness auditing exists to draw.

### 10.4 Claims this study does not make

No clinical validity, diagnostic accuracy, deployment, triage, or patient-level claims (Derm7pt
only; no patient identifiers exist). No human plausibility claim (no human study). No
agent-benefit claim (Session 20 executed nothing; the confirmatory arm is not identifiable). No
generalization from E3 to "domain-pretrained encoders" beyond the single tested arm. No
equivalence claims from any wide interval. No causal claims beyond the tested interventional
endpoints. The word "triage" describes the research question, not a validated use.

---

## 11. Threats to validity and limitations

1. **Sample size and power.** Primary test n=80 (23 positives); H1's 0.02 margin is unattainable
   at this size and required n≈1,354 for 80% power; E3 intervals likewise carry n=80 width;
   no equivalence claims are licensed.
2. **Class imbalance and task definition.** Melanoma prevalence ≈25–29% across splits; the
   binary label is a dataset field, not a clinical endpoint.
3. **No patient identifiers; prefix structure.** Patient-level independence is unavailable (no
   identifier exists). Directory prefixes carry label information (executed set: 34 prefixes,
   10 single-class; planning documents state 35/9 under a pre-PD-06 convention; 80/80 test
   cases share a prefix with train; prefix-only majority 0.8210 full-dataset in-sample / 0.7625
   train-derived out-of-sample; Session 22 records 0.8625 in-sample, source computation
   unidentified). The effective n is
   smaller than 80 and all AUROCs are pushed together; the S-f and cluster analyses are the
   declared companions, not corrections.
4. **Selection consequence of strategy C.** Every concept metric describes the
   internally-consistent filtered case set (75 benign cases removed by a declared asymmetric
   choice); unfiltered numbers differ materially (0.7464/0.6750 → 0.6381/0.5200) and are
   reported separately, never pooled.
5. **Model and run dependence.** `C1_nn` artifacts vary run-to-run; neural conditions have no
   single checkpoint (excluded from the mechanistic audit); the agent backend is declared
   non-deterministic at temperature 0.0; LLM caching anchors the frozen banks to one execution
   history.
6. **The guideline variable is shallow.** The conditioned text is a machine-written summary
   without criterion definitions, generated from an in-code literal; "guideline conditioning"
   in this study means criterion names and weights visible to the prompt, nothing more.
7. **Fragile comparisons.** Listed in §9.3; the R2 pruning threshold's bootstrap SD (0.0575) is
   5.75× the threshold itself.
8. **Statistical floors and conventions.** 1e-12 p-values are floors; bootstrap B=2000 resolves
   non-zero p only to 0.001; H1/H4 one-ulp recomputation differences are arithmetic-order
   effects; H3's +0.2816 uses the per-case SD 0.449 (SE ≈ 0.0605).
9. **Known-open reproducibility items.** The two maintenance-pin failures reported by the
   Session 23A audit (a pinned Session-18 HEAD constant and a Session-20 untracked-footprint
   assertion) were **repaired in the finalization pass**: the suite now reports 788 passed, 2
   skipped, 0 failed (790 collected; the 2 skips are clean-tree comparisons). The
   historically reported failures were maintenance pins, never evidence-integrity failures.
   Remaining open items: isolated-recipe `.git` dependency (9 tests); `ENV-OPENCLIP` lock delta;
   status-table regeneration history (R4); deferred living-document corrections (R1/R2/R3/R6/R7a
   and PD-57/PD-58 registration).
10. **Not-completed analyses.** The 127-subset enumeration; a second encoder; image-level
    interventions; patient-level analyses; the manual trace-provenance audit; a human
    plausibility study; the data-scale arm (the H4/E2 counterpart, unresolved item 5.8);
    systematic novelty confirmation; and the Session 20 model-editing experiment, whose gate
    failure and non-execution are covered at §4.7 and §10.1. See the unresolved-items companion
    (§5) for the full nine-item enumeration.

---

## 12. Ethics and responsible use

The study uses a public, de-identified dataset (Derm7pt); no new patient data were collected, no
patient identifiers exist in the data, and no clinical use is proposed or supported. LLM calls
were made to a local model; call logs were audited for secrets and contain none. The DermLIP
candidate artifact (`redlessone/DermLIP_ViT-B-16`, revision `2509ca14…`) is **gated**: its HF
license tag declares `cc-by-nc-4.0`, its model-card body states `cc-by-nc-nd-4.0`, and the access
gate states the model "is released under CC BY-NC-ND 4.0 for non-commercial academic research,"
with access conditions that must be accepted (approval is automatic). All three elements were
re-confirmed by live retrieval on 2026-10-19 and are recorded verbatim (external-evidence block
of `reports/session23d_hash_ledger.json`). The repository's earlier record captured only the
tag-versus-body discrepancy; the NoDerivatives gate terms govern access to the model files and
are stricter than the tag suggests. **The artifact's release/redistribution status is
UNRESOLVED** pending written clarification from the DermLIP authors. The repository tracks three
DermLIP-derived feature archives, two DermLIP-trained linear-probe checkpoints, two copies of the
DermLIP model card, the Derm1M dataset card, and six other DermLIP snapshot files; it does not
track the 598,516,980-byte DermLIP weight blob, which is retained local-only. Whether these tracked
files are “derivatives” under CC BY-NC-ND 4.0 is unresolved. The study's use is non-commercial
research on the frozen encoder; no clinical or commercial deployment is proposed. No legal
interpretation is offered. All "triage" language in this manuscript names the research question;
nothing here supports clinical decision-making.
Fabrication risk is addressed by the evidence-status conventions of this draft: every claim's
source artifact and permitted wording is enumerated in
`paper/session23g_candidate_claim_matrix.json`, and no result is presented at a scope its
artifact does not support.

---

## 13. Conclusion

A guideline-conditioned, LLM-agent-edited concept bottleneck for dermoscopic lesion triage was
built, frozen, and adjudicated under preregistration; its central premise failed by its own
rules. The failure is informative: guideline conditioning moves what the agent *writes* (+6.0
annotated concepts per draw) but not measurably what the model *achieves*, bank composition does
not explain the shortfall, and the representation limit is at least partly a pretraining-domain
limit (E3, +0.104167, preregistered rule met). The bottleneck's concepts demonstrably carry
label-relevant signal (H3) at a magnitude below the pre-registered practical threshold in every
condition but one; pruning buys compactness but not equivalence and costs coverage. The trace is
arithmetically exact but presentationally rank-inconsistent with the model's own masked
behavior — a result that should temper how CBM explanations are read. This defence edition
releases the negative result, the scoped positives, and every open defect together, so that the
next study in this line inherits both the evidence and its limits.

**Scope of this edition.** This manuscript is complete for academic examination: every
confirmatory element has an evidence-based verdict, every figure is generated from a committed
artifact, and the remaining limitations are enumerated in §11. Journal submission is a separate
decision that also requires the DermLIP release clarification in §12.

---

## 14. References

Verified references carry resolutions from the study's exact-identifier verification
(`reports/citation_verification.json`, verified 2026-10-13; method: exact-identifier resolution
only — title, first author, and year must agree).

1. Koh, P. W., et al. "Concept Bottleneck Models." ICML 2020. [Verified; PMLR proceedings.]
2. Adebayo, J., et al. "Sanity Checks for Saliency Maps." NeurIPS 2018. arXiv:1810.03292.
   [Verified.]
3. Argenziano, G., Fabbrocini, G., Carli, P., De Giorgi, V., Sammarco, E., Delfino, M.
   "Epiluminescence Microscopy for the Diagnosis of Doubtful Melanocytic Skin Lesions."
   Arch Dermatol 1998;134(12):1563–1570. doi:10.1001/archderm.134.12.1563 (PMID 9875194).
   [Verified.]
4. Kawahara, J., Daneshvar, S., Argenziano, G., Hamarneh, G. "Seven-Point Checklist and Skin
   Lesion Classification Using Multitask Multimodal Neural Nets." IEEE J Biomed Health Inform
   2019;23(2):538–546. doi:10.1109/jbhi.2018.2824327. [Verified.]
5. Nie, Y., et al. "An Explainable Biomedical Foundation Model via Large-Scale
   Concept-Enhanced Vision–Language Pretraining." Nat Biomed Eng 2026.
   doi:10.1038/s41551-026-01764-x (arXiv:2501.15579). [Verified.]
6. Nápoles, G., Grau, I., Salgueiro, Y. "Concept Inconsistency in Dermoscopic Concept
   Bottleneck Models: A Rough-Set Analysis of the Derm7pt Dataset." Sci Rep 2026;16.
   doi:10.1038/s41598-026-56927-2. [Verified.]
7. MedCBR. arXiv:2603.08921. [Verified by exact identifier; full title per verification record.]
8. Thapa, et al. arXiv:2610.09031. [Verified by exact identifier; full title per verification
   record.]
9. CBVLM. arXiv:2501.12266. [Verified by exact identifier; full title per verification record.]
10. BUSI: Al-Dhabyani, W., et al. "Dataset of Breast Ultrasound Images." Data in Brief 2020.
    doi:10.1016/j.dib.2019.104863. [Verified; dataset arm retired — cited for completeness of
    the scan only.]
11. CBIS-DDSM: Lee, R. S., et al. "A Curated Mammography Data Set for Use in Computer-Aided
    Detection and Diagnosis Research." Sci Data 2017. doi:10.1038/sdata.2017.177. [Verified;
    dataset arm retired — cited for completeness of the scan only.]
12. Oikarinen, T., Das, S., Nguyen, L. M., and Weng, T.-W. "Label-Free Concept Bottleneck Models."
    In Proc. 11th International Conference on Learning Representations (ICLR), 2023.
    arXiv:2304.06129. [Verified.]
13. BI-RADS atlas. [Retired source; not cited and no claim depends on it.]
14. ISIC 2018 dataset release. [Retired source; not cited and no claim depends on it.]

Citation status: 12 of 14 verified by exact identifier; 2 retired sources; 0 unverified.
Characterizations of cited works in §3 are limited to titles/abstracts and verified identifiers;
full-text claims are out of scope of what was verified. Two §3 characterization defects identified by the Session
23C audit were corrected in this draft (Thapa topic; the reference-4 title). An external
re-identification attempt for reference 12 is recorded in the Session 23C audit but was not
adopted; Session 23F verified reference 12 as Oikarinen et al., ICLR 2023, arXiv:2304.06129.

---

## Appendix A. Evidence status and reconciliation register

**A.1 Source of record.** All quantities were spot-checked against the frozen artifacts listed
in `paper/session23b_claim_evidence_matrix.json` during drafting (see
`reports/session23b_execution_report.md` for the exact checks). Where a value exists only in
report prose, the claim matrix marks it "reported".

**A.2 Historical discrepancies recorded (not silently reconciled).**
- Redundancy clause (R1) and composition headline (R2), coverage framing (R3): false/misleading
  as written in the frozen v2 bundle and six living documents (nine living documents carry
  deferred R1–R7 prose overall); corrected reading used here; in-place edits deferred.
- S-f sign (R6): frozen artifact −0.0304 [−0.0650, +0.0043]; aligned sidecar +0.0228 [−0.0081,
  +0.0546]; both on record; stability prose withdrawn.
- E3 oracle contrast: artifact +0.216811 [+0.092718, +0.344583]; Session 22 rounded-anchor
  recompute +0.216629 [+0.0927, +0.3446]; artifact governs.
- Suite counts: 568 (stale recipe) / 786 / 788 / 790; the two maintenance-pin failures reported
  by Session 23A were repaired in the finalization pass, and the final suite reports 788 passed,
  2 skipped, 0 failed.
- Prefix-majority figures: 0.821 (full-dataset in-sample, Session 16 H5), 0.8625 (in-sample, per
  the Session 22 audit; source computation not identified), 0.7625 (train-derived out-of-sample,
  Session 16); scopes differ; all recorded in §5 and §11.
- Prefix counts: executed 534-case set has 34 prefixes / 10 single-class (evidence dossier; S-f
  register; re-verified against `data/manifests/primary_splits.csv` in Session 23D); planning-era
  documents state 35 / 9 (pre-PD-06 convention). This draft and the Session 23D claim matrix use
  the executed 34 / 10; the planning-era figure is retained as a documented discrepancy
  (in-place edits to planning-era documents not made).
- Profile counts (strategy-C primary pool): the pre-execution audit's figures (29 of 223
  profiles, 13.0%, ceiling 0.9286; `reports/dataset_audit.md` §3.1) use pre-PD-06 scoping; the
  executed frozen manifest (`data/manifests/split_summary.json`, 609-case pool) records 28 of
  220 profiles (12.73%), 143 images (23.48%), ceiling 0.9294. The executed manifest governs and
  is used in §5 and the Session 23D claim matrix; the audit document is not edited (recorded
  drift).
- "SE 0.449" (R7a): per-case SD; SE ≈ 0.0605.

**A.3 Not-identifiable / not-executed statuses that must survive editing.** H2 not identifiable;
RQ2 not identifiable; Session 20 not executed; manual trace audit not defined; 127-fit
enumeration not executed; second encoder not run; human study not run. These are results of the
process, not defects to be "fixed" by re-framing.

**A.4 Session 23D correction record.** This draft was produced by the Session 23D correction
pass, which applies the Session 23C independent audit's findings
(`paper/session23c_independent_audit.md`; `paper/session23c_publication_blockers.md`). Claim-level
verification statuses live in `paper/session23g_candidate_claim_matrix.json`; open items in
`paper/session23d_unresolved_items.md`; execution detail and hashes in
`reports/session23d_execution_report.md` and `reports/session23d_hash_ledger.json`.

| Finding | Correction applied in this draft |
|---|---|
| F-23C-01 | §5/§11 prefix counts: executed 34 prefixes / 10 single-class used; planning-era 35/9 recorded (Appendix A.2) |
| F-23C-02 | Living-document count: nine (no residual "eight"-count strings remain in this draft) |
| F-23C-03 | §5 profile figures: executed 28 of 220 (12.73%), 143 images (23.48%), ceiling 0.9294; 29/223 (13.0%) retained as pre-PD-06 historical (Appendix A.2) |
| F-23C-04 | §12: gated access and CC BY-NC-ND terms recorded; release/redistribution status UNRESOLVED; research-use-only scope |
| F-23C-05 | §6.2: 25 lesion-prefix clusters (primary C3; C1/C4 carry 26) |
| F-23C-06 | Claim matrix C025 source path corrected to `concepts/edits_v2.jsonl` (matrix-only; no manuscript string) |
| F-23C-07 | §11.10: data-scale arm and Session 20 cross-reference added (nine items) |
| F-23C-08 | §3/§14: Thapa characterization corrected; reference-4 title restored ("Multitask Multimodal Neural Nets") |
| F-23C-09 | Evidence state (header): correction produced at HEAD `3eefeed…`; drafting HEAD `54f2a254…` recorded |
| F-23C-10 | External re-verification attempt recorded in the 23C audit; superseded by Session 23F, which verified Oikarinen et al., ICLR 2023, arXiv:2304.06129. |
| 23G | Citation markers closed; license wording corrected with release status kept `UNRESOLVED`; C1_nn count reconciled to the final committed A16 execution (9/30) with original/earlier A16 10/30 disclosed; no adjudication re-run. |
| 23I | A09: the C1_nn sidecar's two estimands separated into distinct tables (`paper/session23i_c1nn_consistency_audit.md`); no count, interval, or evidence status changed. A10: the R2 paired shared-concept difference (exactly 0.0, se 0.0, CI [0,0], p 1.0) and its composition identity 0.7464 − 0.6750 = (4/7)(0.8000 − 0.6750) = 0.0714 are now stated in §7.5, and the §9.2 R2 cell points there; the Session 23G manuscript is preserved byte-identically; no adjudication re-run, no test run, no result or status changed. |
| Finalization | D7/C014 correction applied in the final claim matrix: `paper/claim_evidence_matrix.json` C014 `permitted_wording` uses the evidence-supported set-mean formulation. The historical `reports/session23a_claim_corrections.json` is preserved byte-identically; the unsupported clause is recorded as superseded in `docs/FINAL_CORRECTION_REGISTER.md`. RQ2's coverage disjunct is stated with the split label (coverage gain supported; redundancy materiality not established). Ten final figures added; the two maintenance-pin test failures repaired (suite: 788 passed, 2 skipped, 0 failed). No number, interval, p-value, sample size, or verdict changed. |
