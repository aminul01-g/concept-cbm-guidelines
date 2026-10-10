# Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage

**Research Proposal**  
**Applicant:** [Name]  
**Affiliation:** [Institution / Department]  
**Supervisor:** [Supervisor Name]  
**Date:** [DD Month YYYY]  
**Proposed duration:** 9 months  
**Document status:** Research plan for review; all dataset, guideline, and bibliographic details marked for verification must be checked before submission.

---


## Abstract

Deep-learning systems for medical-image classification can produce accurate predictions while providing explanations that are difficult to interpret or verify. Concept Bottleneck Models (CBMs) address this problem by predicting an intermediate set of human-interpretable concepts and using those concepts to produce a final classification. However, a CBM's usefulness depends on the quality of its concept bank: concepts may be incomplete, redundant, poorly grounded in clinical criteria, or weakly connected to the model's actual predictions.

This project proposes a reproducible method for constructing and auditing guideline-grounded concept banks with a large language model (LLM) agent. The agent will propose, revise, add, and prune candidate concepts using explicit clinical-guideline references and predefined acceptance rules. Every edit will be logged. A vision-language encoder and a concept bottleneck classifier will then be trained and evaluated using fixed, unconstrained LLM-generated, and guideline-conditioned agent-edited concept banks. The primary experimental track will focus on dermoscopic lesion classification using Derm7pt, with ISIC data considered for external evaluation only where label and concept compatibility can be established. A secondary breast-ultrasound track using BUSI will be attempted if the available annotations support meaningful concept-level evaluation. CBIS-DDSM will be considered only as a separate mammography experiment, not as an interchangeable ultrasound dataset.

Evaluation will include AUROC, balanced accuracy, concept-level performance on annotated concepts, guideline-criterion coverage, concept redundancy, and intervention-based faithfulness tests. These tests will compare concept masking and ground-truth concept correction against matched random-intervention controls, using validation data for concept selection and reserving the test set for final evaluation. The explanation interface will expose predicted concepts, available localized image evidence, guideline references, and a traceable account of how the concept vector influences the model output. LLM-generated narratives will be constrained to report only supported model outputs and guideline references.

The expected contribution is a transparent and reproducible concept-curation and faithfulness-auditing procedure, rather than a claim of clinical readiness. This is a retrospective research study using public datasets; the resulting system is not intended for diagnosis or clinical deployment.

**Keywords:** concept bottleneck models; explainable AI; large language model agents; clinical guidelines; concept faithfulness; dermoscopy; breast ultrasound; medical image classification

---

## 1. Introduction

### 1.1 Background

Medical-image classifiers commonly map an image directly to a diagnostic label. Although this can support high predictive performance, a label alone does not show which clinically meaningful image features contributed to the prediction. Post-hoc visualization methods can highlight image regions, but highlighted regions do not necessarily establish which concepts the model used to make its decision.

Concept Bottleneck Models provide a more structured alternative. A CBM first predicts a set of named concepts—such as lesion shape, border characteristics, or dermoscopic structures—and then predicts the target label from those concepts. This creates an explicit interface for evaluating concept predictions and testing whether correcting a concept changes the final output as expected.

Clinical guidelines and structured criteria offer a principled source for concept definitions. For example, dermoscopic assessment may use the seven-point checklist, while breast imaging uses modality-specific BI-RADS descriptors. However, converting guideline text into a complete, machine-usable, visually measurable concept bank is not straightforward. Concepts can be duplicated, ambiguous, unsupported by dataset annotations, or difficult to identify from the image representation.

An LLM agent may help maintain a concept bank by proposing candidate concepts, linking each concept to a guideline criterion, identifying redundancy, and documenting each edit. Its decisions must nevertheless be constrained and audited: an LLM's rationale is not proof that a concept is clinically valid or that a trained model faithfully uses it.

### 1.2 Problem Statement

This research addresses four connected problems:

1. **Concept-bank construction:** Creating a structured concept vocabulary from clinical criteria requires substantial manual effort and may produce inconsistent definitions.
2. **Guideline alignment:** Concepts generated by language models may be incomplete, ambiguous, or unrelated to the criteria that define the intended task.
3. **Concept and prediction faithfulness:** A model may achieve good classification performance while its concept predictions are inaccurate or its final prediction relies on information outside the declared bottleneck.
4. **Auditable explanations:** Concept labels alone do not provide localized evidence or a verifiable trace connecting model outputs to guideline criteria.

### 1.3 Research Gap

Prior research has investigated concept bottleneck learning, vision-language concept alignment, medical concept-based reasoning, guideline-informed concept models, and LLM-assisted concept generation. Closely related systems already exist and must be positioned against explicitly:

- **ConceptCLIP** (Nie et al., *Nat. Biomed. Eng.* 2026) provides large-scale concept-enhanced medical vision–language pretraining and supports CBM-style explanations, but does not use a rule-constrained LLM agent to construct or edit a guideline-grounded concept bank with versioned logs.
- **MedCBR** (Harmanani et al., CVPR 2026 Findings) is the strongest prior art on *guideline + reasoning*: it transforms clinical descriptors into guideline-conformant text, trains a multi-task concept model, and uses a reasoning model to produce structured diagnostic narratives (BI-RADS, ultrasound/mammography). MedCBR uses guidelines to *enrich existing annotations* and to drive narrative reasoning; it does **not** employ an agent that proposes, revises, accepts, rejects, or prunes the concept *bank itself* under acceptance rules, nor does it log a versioned edit history of bank construction, nor does it run a fixed vs. unconstrained-LLM vs. agent-edited multi-bank experiment.
- **Thapa et al.** (arXiv:2610.09031, AMAI@MICCAI 2026) is the strongest recent work on *debugging via concept interventions*: a plug-and-play CBM (encoder aligned to BioMedCLIP) supports interventions that isolate causal vs. spurious concepts and enable counterfactual fine-tuning. Its goal is model diagnosis and refinement, not agent-mediated concept-bank curation; it does not compare curated banks under different generation regimes, and it does not use matched random-intervention controls as a pre-registered primary faithfulness endpoint on a frozen test set.
- **Nápoles et al.** (*Sci. Rep.* 2026) quantifies concept–label inconsistency on Derm7pt (≈16% of concept profiles inconsistent), imposing a hard accuracy ceiling for hard CBMs—a data constraint this project must address, not a competing method.

The residual gap addressed here is therefore narrower: the **systematic combination** of (a) a rule-constrained LLM *agent* that proposes, revises, accepts, rejects, and prunes concepts under explicit guideline and data-support constraints, (b) a versioned, auditable log of every edit, and (c) a pre-registered intervention protocol that compares concept masking and ground-truth correction against *matched random-intervention controls* on a frozen test set, evaluated under fixed-guideline, unconstrained-LLM, and agent-edited bank conditions. The project does **not** claim to introduce the first guideline-conditioned medical CBM, the first use of clinical guidelines with concepts, or the first concept-intervention evaluation.

A documented novelty search (10 October 2026) is recorded in `reports/novelty_search.md`. Claims below are scoped to this residual combination.

### 1.4 Significance

A reproducible method for guideline-grounded concept curation could make CBM development more auditable and reduce the effort required to create concept vocabularies for related tasks. An intervention-based evaluation protocol can also help distinguish a model that merely displays concepts from one whose predictions are demonstrably influenced by those concepts. These contributions are methodological and do not, by themselves, establish clinical utility.

---

## 2. Aim, Objectives, Research Questions, and Hypotheses

### 2.1 Aim

To develop and evaluate a reproducible framework in which an LLM agent edits a clinical-guideline-grounded concept bank for concept bottleneck learning, and to determine whether the resulting model improves concept quality, guideline coverage, and measured faithfulness without unacceptable loss of classification performance.

### 2.2 Objectives

- **O1.** Define a structured, guideline-referenced concept schema for the selected lesion-imaging task.
- **O2.** Implement a logged LLM-agent workflow that proposes, accepts, revises, rejects, and prunes concepts using explicit rules.
- **O3.** Train comparable CBMs using fixed guideline-written, unconstrained LLM-generated, and guideline-conditioned agent-edited concept banks.
- **O4.** Evaluate classification performance and concept quality using only the labels and annotations actually available in each dataset.
- **O5.** Test concept faithfulness through masking and ground-truth correction, compared with matched random-intervention controls.
- **O6.** Produce an explanation trace containing predicted concepts, available localized evidence, guideline references, and the model's concept-to-output contribution.
- **O7.** Release reproducible code, configurations, concept-bank versions, edit logs, and split manifests, subject to dataset licensing restrictions.

### 2.3 Research Questions

- **RQ1.** Can a guideline-conditioned, agent-edited concept bank support lesion classification with AUROC close to a black-box classifier using the same image representation?
- **RQ2.** Does the agent-edited bank improve concept-level performance, guideline-criterion coverage, or redundancy compared with a fixed guideline-written bank and an unconstrained LLM-generated bank?
- **RQ3.** Do correcting model-predicted concepts using valid ground-truth annotations improve the final prediction or target-class loss more consistently than matched random concept interventions?
- **RQ4.** Does validation-driven concept pruning improve the compactness or generalization of the concept bank without reducing classification performance beyond a predefined tolerance?
- **RQ5.** Can the system generate a reproducible, case-specific explanation trace that accurately reflects the model's concepts and computations without unsupported narrative claims?

### 2.4 Hypotheses

- **H1 — Classification performance:** The proposed CBM will achieve AUROC within a predefined non-inferiority margin of the black-box baseline on the primary test set. A provisional margin of 0.02 AUROC will be considered, subject to sample size and advisor review before experimentation.
- **H2 — Concept quality:** The guideline-conditioned agent-edited bank will outperform the unconstrained LLM-generated bank on concept-level performance for concepts with suitable ground-truth annotations, or improve guideline coverage without materially increasing redundancy.
- **H3 — Intervention faithfulness:** Ground-truth concept correction will improve the relevant prediction or reduce target-class loss more than matched random interventions, on average, for cases where valid concept annotations are available.
- **H4 — Pruning:** Validation-driven pruning will reduce concept count or redundancy while maintaining classification performance within the predefined tolerance.
- **H5 — Explanation trace validity:** Each displayed concept, guideline reference, and reported model contribution can be traced to a stored model output, source criterion, or explicitly defined computation; unsupported claims will be treated as explanation failures.

Hypotheses, primary endpoints, exclusion rules, and analysis procedures will be recorded before final test-set evaluation. Negative findings will be reported rather than reinterpreted as success.

---

## 3. Related Work and Literature Review Plan

The literature review will be organized around five areas.

### 3.1 Concept Bottleneck Models

Review foundational CBMs, label-free or automatically generated concept bottlenecks, methods for concept supervision, and methods that permit test-time concept intervention. The review will distinguish models that predict exclusively through concepts from models that retain a direct image-to-label pathway.

### 3.2 LLM-Based Concept Generation and Editing

Review methods that use LLMs to generate, describe, organize, or refine visual concepts. Determine whether existing approaches use iterative agents, validation-driven pruning, explicit source constraints, or concept-level ground truth.

### 3.3 Medical Concept-Based and Vision-Language Models

**ConceptCLIP** (Nie et al., 2026) is treated as a strong concept-aware medical VLM / potential frozen backbone, not as a competing agent-editing pipeline. **CBVLM** is treated as a training-free prompting baseline for concept presence → diagnosis, distinct from curated banks.

**Positioning against MedCBR (Harmanani et al., CVPR 2026 Findings).** MedCBR is the closest prior system on guideline-conditioned concept-based medical reasoning. It (i) enriches annotated clinical descriptors into guideline-conformant text via an LVLM, (ii) trains a multi-task vision–language concept model (contrastive + concept + diagnosis), and (iii) uses a reasoning model to emit structured diagnostic narratives aligned with BI-RADS-style guidelines. Overlap is real on the use of clinical guidelines and concept-mediated prediction. Differentiation is deliberate on four axes:

1. **Object of guideline conditioning:** MedCBR conditions *enrichment and reasoning* on guidelines given existing concept annotations; this project conditions *construction and editing of the concept bank itself* on guidelines plus data-support rules.
2. **Agent role:** MedCBR does not run a propose–revise–accept–reject–prune agent over the bank; this project does, with explicit acceptance rules.
3. **Audit trail:** MedCBR does not publish a versioned edit log of bank construction; this project requires one (`concepts/edits.jsonl`).
4. **Experimental contrast:** MedCBR does not compare fixed guideline-written, unconstrained LLM-generated, and agent-edited banks under matched splits/encoders; that multi-bank design is central here.

Primary evaluation remains Derm7pt / seven-point checklist (with explicit handling of documented inconsistency); MedCBR's main medical results are on ultrasound and mammography. Any secondary BUSI track will cite MedCBR as related guideline-conditioned work without claiming methodological identity.

### 3.4 Explanation Faithfulness and Interventions

Review limitations of saliency maps, concept interventions, concept completeness, and faithfulness metrics. Avoid treating a single intervention score as a complete measure of explanation quality.

**Positioning against Thapa et al. (arXiv:2610.09031, AMAI@MICCAI 2026).** Thapa et al. introduce a plug-and-play CBM (single-modality encoder linearly aligned to BioMedCLIP) and use concept interventions to isolate causal versus spuriously correlated concepts, support expert validation, and generate counterfactuals for targeted fine-tuning. Their goal is *debugging and refining* an existing model. Differentiation is deliberate:

1. **Purpose:** Thapa et al. optimize intervenability for diagnosis of model behaviour; this project uses interventions as a *pre-registered faithfulness audit* of how much the final prediction depends on the declared bottleneck, after the concept bank and model are frozen.
2. **Controls:** This project requires *matched random-intervention controls* (matched by count and, where practical, concept type/prevalence) and reports paired differences with confidence intervals; random controls are not the primary design in Thapa et al.
3. **Leakage discipline:** Concept selection / pruning that uses intervention outcomes is restricted to train/validation; final test-set interventions are run only after bank and model freeze.
4. **Upstream link:** Interventions here are evaluated on banks produced under fixed, unconstrained-LLM, and agent-edited regimes, tying faithfulness results to the curation method—something intervention-debugging frameworks do not study.

Earlier concept-correction results (e.g., BI-RADS CBMs for breast ultrasound that improve AUC after ground-truth concept correction) are cited as supporting evidence that interventions can matter, not as prior instances of the full protocol above.

### 3.5 Clinical Guidelines and Datasets

Review the applicable edition of the dermoscopic seven-point checklist and, if the breast-imaging extension is undertaken, the appropriate modality-specific BI-RADS lexicon. Verify dataset annotation fields, patient identifiers, license terms, and the compatibility of image labels with concept-level evaluation.

### 3.6 Search and Novelty Verification Protocol

A documented search was completed on 10 October 2026 and recorded in `reports/novelty_search.md` (Google Scholar, arXiv, CVPR 2026 Findings, MICCAI 2026 main and workshops, related journals). Absolute claims of being the first guideline-conditioned medical CBM were dropped after identifying MedCBR (guideline + reasoning), ConceptCLIP (concept-enhanced foundation model), Thapa et al. (intervention debugging), and Nápoles et al. (Derm7pt inconsistency). Residual novelty is scoped to the combination of rule-constrained agent bank editing with versioned logs, multi-bank experimental comparison, and pre-registered random-control intervention audits. The statement will be re-checked before manuscript submission if closer work appears.

---

## 4. Proposed Contributions

Contributions are scoped to the residual gap after positioning against MedCBR and Thapa et al. They do **not** claim priority for guideline-conditioned medical CBMs or for concept interventions in general.

1. **Rule-constrained, agent-mediated concept curation:** A workflow in which an LLM agent proposes, maps, revises, accepts, rejects, and prunes concepts under explicit clinical-guideline references and data-support constraints—producing comparable banks under fixed-guideline, unconstrained-LLM, and agent-edited conditions. This is distinct from MedCBR's use of guidelines to enrich annotations and drive diagnostic narratives.
2. **Auditable agent editing:** A versioned log of each proposal and edit (source criterion, decision, reason, model version, prompt/configuration identifier), enabling independent inspection of bank construction.
3. **Intervention-based faithfulness evaluation with random controls:** Concept masking and ground-truth correction evaluated against matched random interventions, with effect sizes, confidence intervals, and pre-registered analysis on a frozen test set. This is distinct from Thapa et al.'s use of interventions primarily for model debugging and refinement.
4. **Traceable explanations:** A model-grounded explanation record linking predicted concepts and available image evidence to guideline references and the concept-to-output computation, with narrative text constrained to supported records.
5. **Reproducible evaluation:** Code, configs, evaluation scripts, concept-bank versions, edit logs, and split manifests (subject to data terms); explicit handling of Derm7pt concept–label inconsistency where relevant.

Cross-domain validation is a staged extension. Dermoscopy and breast imaging use separate concept banks, task definitions, and evaluation protocols.

---

## 5. Data and Scope

### 5.1 Primary Experimental Track: Dermoscopy

**Derm7pt** is the proposed primary dataset because its seven-point checklist is directly related to the intended concept-based explanation task. Before use, inspect its annotation schema to confirm which criteria are available per image and which labels are suitable for supervised concept evaluation. Confirm access and license terms.

**Known concept–label inconsistency (mandatory Month 1 input).** Nápoles, Grau & Salgueiro (*Scientific Reports*, 2026; arXiv:2604.19323) applied rough-set analysis to Derm7pt and reported that, among 305 unique concept profiles formed by the seven dermoscopic checklist criteria, 50 profiles (16.4%) are inconsistent—identical concept vectors map to conflicting diagnosis labels—affecting 306 images (30.3% of the dataset). For any *hard* CBM that routes predictions exclusively through discrete concepts, this implies a theoretical accuracy ceiling of approximately 92.1% on the raw dataset, independent of backbone. Over half of melanoma images fall in the boundary region. The concepts most associated with boundary ambiguity (e.g., irregular dots/globules, irregular streaks) are also among the strongest melanoma indicators. The authors propose filtered subsets (Derm7pt+): symmetric removal of all boundary images (705 images, fully consistent) and an asymmetric variant that retains all melanoma cases (841 images).

This finding is not optional background: it directly bounds concept accuracy, label accuracy for hard bottlenecks, and the interpretation of intervention-based faithfulness tests. Month 1 must decide how the primary track handles it (see §5.4).

**ISIC 2018** may be used as an external evaluation dataset only if the task labels, image characteristics, and concept annotations are sufficiently compatible. If concept-level annotations are absent or incompatible, ISIC will be used only for classification-level external evaluation, and no concept accuracy will be claimed for unannotated criteria.

### 5.2 Secondary Feasibility Track: Breast Ultrasound

**BUSI** may be used for a secondary breast-ultrasound experiment. Its suitability for concept-level evaluation must be determined from the actual annotations. Image-level benign/malignant/normal labels or lesion segmentation masks do not automatically provide ground truth for all BI-RADS descriptors. If adequate concept labels cannot be obtained from valid annotations, the study will report only the metrics supported by the data and will not claim full BI-RADS concept accuracy.

### 5.3 Optional, Separate Modality: Mammography

**CBIS-DDSM** is a mammography dataset, not a breast-ultrasound dataset. It may be included as a separate extension if time, annotations, and resources permit. Mammography-specific concepts and splits must be treated separately from ultrasound concepts. It will not be used as if it were a directly interchangeable external test set for BUSI.

### 5.4 Scope Decision and Go/No-Go Gate

The first month will finalize the primary dataset, target labels, concept schema, annotation availability, and the Derm7pt inconsistency decision. The minimum viable study will be the Derm7pt primary track, with ISIC external evaluation where compatible. The BUSI track will be added only if its concept labels, data processing, and computational workload can be handled without compromising the primary experiment. The project will not claim a two-domain contribution unless both tracks are completed and evaluated adequately.

**Month 1 Derm7pt inconsistency decision (required before any training).** One of the following strategies must be chosen, recorded in `reports/dataset_audit.md`, and reflected in the pre-registration summary:

| Option | Action | Implications for metrics and claims |
|--------|--------|-------------------------------------|
| **A. Raw Derm7pt + soft / probabilistic concepts** | Keep all images; treat concept scores as continuous or probabilistic rather than hard discrete profiles | Avoids the hard-CBM accuracy ceiling; concept accuracy and intervention effects must be reported with the inconsistency rate disclosed; do not claim a hard bottleneck is fully consistent with labels |
| **B. Symmetric Derm7pt+** | Exclude all images whose concept profile is inconsistent (≈705 images remain) | Restores a consistent hard-concept mapping; reduces sample size and may under-represent melanoma; patient-level split validity must be re-checked |
| **C. Asymmetric Derm7pt+** | Retain all melanoma images; remove only conflicting non-melanoma counterparts (≈841 images) | Preserves sensitivity-oriented clinical prior; residual imbalance and selection effects must be reported |
| **D. Dual reporting** | Train/evaluate primarily under one of A–C; report a secondary analysis under another | Strongest transparency; requires pre-specifying which setting is primary for H1/H3 |

Whatever option is chosen:

1. **Concept accuracy ceilings.** Supervised concept metrics will be computed only on concepts/images with valid annotations. If option A is used, the manuscript will state that identical concept profiles can map to different labels and that concept-level accuracy does not imply a unique diagnosis.
2. **Faithfulness evaluation.** Ground-truth concept correction remains meaningful only for concepts that are validly annotated and for cases outside known inconsistent profiles (or after filtering). Intervention results on inconsistent profiles will be excluded from the primary faithfulness endpoint or analysed separately as sensitivity analyses. Matched random controls will be drawn from the same eligible set.
3. **Classification claims.** Non-inferiority or absolute performance claims for hard concept-only pathways will reference the known ceiling when the raw set is used. Soft-bottleneck or hybrid pathways are not subject to the same hard ceiling but must not be described as purely concept-mediated without qualification.
4. **Reproducibility.** The chosen filter (or lack thereof), the list of excluded image IDs, and the rationale will be released with the split manifests.

### 5.5 Data Handling and Splits

- Use public, de-identified datasets and follow their licenses and citation requirements.
- Prefer patient-level splits whenever reliable patient identifiers are available.
- Where patient identifiers are unavailable, document the split method and potential leakage risks.
- Save train, validation, and test manifests before model development.
- Use training data for fitting; validation data for hyperparameter tuning and concept pruning; and the test set only for final, frozen evaluation.
- Do not use test-set performance or test-set intervention results to decide which concepts to retain.
- Document missing labels, exclusions, duplicate images, and preprocessing decisions.

---

## 6. Methodology

### 6.1 Overview

The study will follow this pipeline:

1. Verify related work, data terms, label definitions, and concept annotations.
2. Create an initial concept schema from the applicable guideline.
3. Generate and curate candidate banks under different experimental conditions.
4. Extract image representations using a frozen vision-language encoder.
5. Train the black-box baseline and concept bottleneck models.
6. Evaluate classification performance, concept quality, coverage, and redundancy.
7. Conduct intervention-based faithfulness tests on the frozen test set.
8. Generate model-grounded explanation traces and audit their correctness.
9. Run ablations, statistical analysis, and a reproducibility check.

### 6.2 Concept Schema

Each concept will be represented as a structured record containing, at minimum:

- `concept_id`: stable unique identifier;
- `name`: concise concept name;
- `definition`: operational definition suitable for annotation or visual recognition;
- `allowed_values`: binary, categorical, ordinal, or continuous values as appropriate;
- `guideline_source`: guideline title, edition, section, and page or criterion identifier;
- `visual_evidence`: expected image evidence and any localization requirement;
- `annotation_source`: dataset field, independently verified annotation, or unavailable;
- `evaluation_method`: metric and subset used to assess the concept;
- `status`: proposed, accepted, revised, rejected, or pruned;
- `decision_record`: reason and provenance for the status.

A concept will not be treated as empirically validated solely because an LLM maps it to a guideline. Concepts without ground-truth labels may be included in coverage and qualitative audits but will not be included in supervised concept-accuracy calculations.

### 6.3 Backbone and Model Architecture

A frozen vision-language image encoder will produce an embedding for each image. A concept predictor will map that embedding to concept scores. A task classifier will then predict the target label using the concept vector.

The primary CBM will use a **concept-only prediction pathway**: the final task classifier will receive the concept vector and will not receive a direct copy of the image embedding. This design makes the bottleneck explicit and enables controlled concept interventions. A model with a direct image-to-label bypass may be evaluated as a separate ablation, not described as a fully concept-mediated model.

A ConceptCLIP-style medical vision-language encoder will be considered if its implementation, weights, and license are accessible and appropriate. Otherwise, a specified general-purpose CLIP-compatible backbone will be used. The chosen backbone, checkpoint, preprocessing, and software versions will be fixed and reported. Backbone selection will not be changed after examining final test-set results.

Where concept annotations are available, the concept predictor will use an appropriate supervised concept loss. The task classifier will use a classification loss. The training objective, loss weights, class balancing, and handling of missing concept labels will be specified before the main experiment. Missing concept labels will not be silently treated as negative labels.

### 6.4 LLM-Agent Concept Curation

The agent will operate through a constrained, logged workflow.

**Step 1 — Guideline ingestion:** Provide the agent with the permitted guideline text or a verified structured extract, including section identifiers and source metadata.

**Step 2 — Candidate generation:** Ask the LLM to propose concepts that correspond to explicit criteria and have a plausible visual interpretation for the selected dataset.

**Step 3 — Schema validation:** Check that each proposal has a definition, allowed values, a guideline reference, and an annotation/evaluation status. Invalid or unsupported entries will be rejected or sent for revision.

**Step 4 — Redundancy review:** Identify duplicate or near-duplicate concepts using definitions and training-set concept statistics. Statistical similarity will be treated as evidence for review, not as proof that clinically distinct concepts are interchangeable.

**Step 5 — Validation-driven pruning:** Prune only according to predefined training/validation rules, such as unsupported definitions, near-zero variance, duplicate operational definitions, or no measurable contribution under a predeclared validation procedure. Do not use final test data to select concepts.

**Step 6 — Human audit:** Where feasible, a researcher or domain-informed reviewer will check a sample of proposed edits for source accuracy and semantic consistency. If clinician review is unavailable, this limitation will be explicit; LLM review will not be presented as clinical validation.

**Step 7 — Versioned logging:** Store every proposal, acceptance, revision, rejection, and pruning decision in `concepts/edits.jsonl`. Include model/version, prompt or configuration hash, action, concept ID, guideline criterion, reason, and timestamp. Pin model versions where possible and preserve raw outputs for reproducibility.

### 6.5 Experimental Conditions

- **C0 — Black-box baseline:** A classifier trained on the same frozen image representations without an explicit concept bottleneck.
- **C1 — Fixed guideline bank:** A manually structured bank derived from the selected guideline before model evaluation.
- **C2 — Unconstrained LLM bank:** An LLM-generated bank without access to the guideline text, subject to the same output schema and evaluation budget.
- **C3 — Guideline-conditioned agent bank:** The proposed bank, with explicit guideline mapping, logged edits, and validation-driven pruning.
- **C4 — Agent bank without pruning:** An ablation using the same initial guideline-conditioned proposals but omitting the pruning stage.

All conditions will use the same data splits and, where technically possible, the same image encoder and comparable tuning budgets. Any unavoidable difference will be documented.

### 6.6 Concept Localization

The intended explanation includes localized concepts, but a concept score alone does not establish where the concept appears in the image. Localization will therefore be implemented only where suitable annotations or a validated localization method are available.

For datasets with lesion masks or region annotations, evaluate whether the displayed evidence overlaps the annotated lesion region using an appropriate localization metric. A lesion mask can establish lesion localization but does not prove that a specific attribute, such as an irregular margin, is localized correctly. Attribute-level localization claims will require attribute-level evidence or will be clearly labeled as qualitative. If reliable localization is not feasible, the system will report concept predictions and lesion-region context without claiming validated attribute localization.

### 6.7 Explanation and Guideline-Rule Trace

For each evaluated image, the explanation record will contain:

1. The model's final predicted class and relevant scores;
2. Predicted concept names, values, and confidence scores;
3. The corresponding guideline criterion IDs and source references;
4. Available localization evidence and its provenance;
5. The concept-to-output contribution, computed using the actual trained task head or a defined intervention;
6. The results of any displayed concept correction, clearly distinguished from the original prediction;
7. Missing annotations, uncertainty, and limitations.

The LLM may convert this structured record into readable prose, but it must not invent image findings, clinical facts, guideline rules, or model computations. Narrative statements will be checked against the underlying structured record. The explanation is a research artifact, not a clinical recommendation.

### 6.8 Faithfulness Evaluation Protocol

Faithfulness will be evaluated using complementary interventions rather than a single score.

**A. Concept masking / deletion**

For each test image and eligible concept, replace the concept score with a predefined reference value, such as the training-set mean for continuous scores or a prespecified neutral value for categorical concepts. Measure the change in the target-class logit, predictive probability, and/or task loss. The reference value and interpretation will be fixed in advance. Report results per concept and aggregated across eligible concepts.

**B. Ground-truth concept correction**

For test cases with valid concept annotations, replace an incorrect predicted concept with its annotated value while keeping other concept scores fixed. Measure whether the target-class prediction or loss improves in the direction expected under the annotation and task definition. Because a concept's correct value does not always imply a unique diagnostic outcome, report directional effects and loss changes rather than assuming every correction must change the predicted class.

**C. Matched random-intervention control**

Repeat the intervention with randomly selected concepts matched by intervention count and, where practical, concept type or prevalence. Compare intervention effects with the concept-targeted intervention effects. Random interventions are a control, not a perfect causal baseline; their limitations will be discussed.

**D. Faithfulness reporting**

Report mean and distributional intervention effects, paired differences from random controls, confidence intervals, and per-concept results. Include the fraction of corrections that improve task loss, worsen it, or have negligible effect. Avoid describing large prediction changes alone as proof of faithfulness.

**E. Leakage prevention**

Any concept-selection or pruning rule that uses intervention outcomes must be applied only to training/validation data. Final test-set interventions will be performed after the concept bank and model are frozen.

### 6.9 Training and Reproducibility

Use fixed train/validation/test splits and multiple random seeds where model training is stochastic. Tune hyperparameters only on validation data. Save model checkpoints, configuration files, seed values, package versions, preprocessing settings, and evaluation outputs. Automated tests will check split leakage, concept-schema validity, metric implementations, and consistency between explanation traces and model outputs.

### 6.10 External Evaluation

External evaluation will be conducted only when the target labels and data provenance support a defensible comparison. Derm7pt-to-ISIC evaluation may assess classification generalization if labels can be mapped consistently; concept-level generalization will be reported only for concepts with compatible annotations. BUSI and CBIS-DDSM will not be treated as interchangeable domains. Any mammography extension will use its own modality-specific concept bank and separate analysis.

---

## 7. Evaluation Metrics and Statistical Analysis

| Evaluation area | Metric or analysis | Purpose and caveat |
|---|---|---|
| Classification | AUROC, balanced accuracy, sensitivity, specificity, and confusion matrix | Report performance and class-specific behavior; do not rely on accuracy alone. If raw Derm7pt is used with a hard bottleneck, interpret accuracy against the ~92% ceiling from documented concept–label inconsistency. |
| Concept quality | Per-concept accuracy, F1, or suitable ordinal/categorical metric | Calculate only for concepts with valid ground-truth annotations and, under the chosen Month 1 strategy, only on consistent profiles (or with inconsistency rate disclosed). |
| Guideline coverage | Fraction of predefined applicable criteria represented by accepted concepts | Measures vocabulary coverage, not clinical validity. |
| Concept redundancy | Duplicate-definition audit and training-set correlation/redundancy statistics | Correlation alone does not establish semantic equivalence. |
| Faithfulness | Change in logits/probabilities/loss under masking and correction; paired comparison with random controls | Tests how interventions affect the model, not clinical causality. Primary endpoint restricted to eligible consistent cases per §5.4; inconsistent profiles excluded or analysed only as sensitivity. |
| Pruning | Concept count, redundancy, validation performance, and external performance where available | Evaluates compactness and generalization without test-set-driven selection. |
| Localization | Appropriate overlap or pointing metric where region/attribute ground truth exists | Do not infer attribute localization quality from lesion masks alone. |
| Explanation trace | Automated consistency checks and a documented manual audit sample | Checks whether text matches recorded model outputs and guideline references. |

### 7.1 Statistical Plan

- Report point estimates and 95% confidence intervals for primary metrics.
- Use bootstrap resampling at the patient level where patient IDs are available; otherwise document the resampling unit and its limitations.
- Use paired comparisons when models are evaluated on the same test examples.
- Apply an appropriate correction, such as Holm correction, for multiple planned secondary comparisons.
- Use a non-inferiority analysis for H1 only if the margin, endpoint, and statistical assumptions are fixed before test evaluation and the sample size is adequate. A provisional AUROC margin of 0.02 must be justified rather than assumed.
- Report results across random seeds and avoid treating individual images from the same patient as independent observations where that assumption is invalid.
- Distinguish exploratory analyses from prespecified primary analyses.

### 7.2 Primary Endpoints

The primary endpoint will be AUROC for C3 versus C0 on the prespecified primary test set (under the Month 1 Derm7pt strategy). The primary faithfulness endpoint will be the paired difference between ground-truth concept-correction effects and matched random-intervention effects on *eligible* annotated cases—excluding inconsistent concept profiles from the primary analysis unless option A (soft concepts) is chosen and the inconsistency rate is disclosed. The exact effect definition, eligibility rules, and any secondary sensitivity analyses on inconsistent cases will be fixed before test evaluation. Concept-level superiority comparisons will be limited to concepts with reliable labels.

---

## 8. Expected Outcomes

The project is expected to produce:

1. A structured guideline-grounded concept bank for the primary lesion-imaging task;
2. A reproducible LLM-agent workflow for concept proposal, editing, pruning, and logging;
3. A comparison of fixed, unconstrained LLM-generated, guideline-conditioned, and unpruned concept banks;
4. A CBM evaluation covering classification performance, available concept annotations, guideline coverage, and redundancy;
5. An intervention-based faithfulness audit with random controls and uncertainty estimates;
6. A structured explanation trace linking model outputs, available visual evidence, and guideline references;
7. A reproducible codebase, configuration files, split manifests, and experiment reports, subject to dataset terms.

The agent-edited bank may not outperform the fixed bank or black-box baseline. Such results remain informative if the study is adequately controlled and reported transparently. The project will not claim that a guideline-grounded concept bank is clinically valid solely because it has high classification performance or high guideline coverage.

---

## 9. Work Plan and Timeline

| Month | Activities | Deliverables |
|---|---|---|
| 1 | Novelty search (done); verify guideline sources, dataset terms, labels, and annotations; **decide Derm7pt inconsistency strategy (A–D)**; define primary endpoint and scope gate | Novelty report, dataset audit (incl. inconsistency decision), fixed split manifests, initial protocol |
| 2 | Download and validate primary data; exploratory analysis; patient-level split creation; finalize concept schema | Dataset audit, fixed split manifests, concept schema v1 |
| 3 | Feature extraction; train black-box and fixed-bank baselines | Baseline checkpoints and metrics |
| 4 | Implement LLM-agent proposal, constraint checking, versioning, and edit logging | Agent pipeline and concept-bank versions |
| 5 | Train C2, C3, and C4; tune only on validation data | Trained models and validation report |
| 6 | Implement concept correction, masking, and matched random controls | Faithfulness evaluation outputs |
| 7 | Localization and explanation-trace audit; optional secondary dataset if feasible; ablations | Explanation audit and ablation results |
| 8 | Statistical analysis; reproducibility rerun; sensitivity analysis | Final tables, figures, and reproducibility report |
| 9 | Write manuscript; document limitations; release eligible artifacts | Manuscript draft and repository release |

**Go/no-go milestone:** At the end of Month 1, confirm that (i) the primary dataset supports the target classification task, (ii) a Derm7pt inconsistency strategy (options A–D in §5.4) has been chosen and documented, and (iii) concept metrics and the primary faithfulness endpoint are defined only over eligible, consistent annotations. If concept annotations are insufficient or the chosen filter leaves too few cases for the pre-specified analysis, revise endpoints and claims before training. Novelty claims have already been narrowed against MedCBR and Thapa et al.; further narrowing applies only if new closer work appears.

---

## 10. Resources and Budget

### 10.1 Computing

The frozen-encoder and linear-head design is intended to keep compute manageable. Actual GPU requirements depend on image resolution, encoder choice, dataset size, and batch size. A GPU with approximately 12 GB of memory may be sufficient for some configurations but is not guaranteed. A pilot run will estimate runtime and memory requirements before full experiments.

### 10.2 Software

Potential tools include Python, PyTorch, a CLIP-compatible implementation, scikit-learn, pandas, and experiment/configuration logging tools. Exact dependencies and versions will be pinned in a lockfile. Only libraries and checkpoints whose licenses permit the intended research use will be used.

### 10.3 LLM Usage

The LLM will be used for candidate concept generation, structured guideline mapping, redundancy review, and narrative rendering from verified records. Model name/version, prompts, output schema, API settings, and estimated costs will be documented. Temperature will be set to zero where supported, but deterministic output will not be assumed unless the provider guarantees it.

### 10.4 Personnel

The applicant will implement the core pipeline. Supervisor review is expected. Domain-expert or clinician review of concept definitions and a sample of explanation traces is desirable. If this review is unavailable, the study will explicitly avoid claims of expert-validated clinical correctness.

### 10.5 Budget

The budget will be finalized after selecting the backbone, LLM provider, and available institutional computing resources. It will include any applicable API usage, storage, and compute charges. No exact cost is asserted before those choices are verified.

---

## 11. Ethics, Safety, Risks, and Limitations

### 11.1 Ethics and Data Governance

The study will use public, de-identified data and will not recruit participants or collect new patient data. Institutional rules for secondary analysis will be checked; public availability does not automatically remove every ethics or data-governance requirement. Dataset licenses and attribution requirements will be followed.

### 11.2 Clinical Safety

The system is a research prototype, not a diagnostic device. It will not be used to guide patient care. The term *triage* describes the intended research task and must not be interpreted as evidence of deployment readiness or clinical safety.

### 11.3 Risks and Mitigations

- **Novelty overlap:** Search completed (10 Oct 2026). Absolute "first guideline-conditioned medical CBM" claims removed; residual claims scoped against MedCBR and Thapa et al. Re-check before submission if new overlapping work appears.
- **Derm7pt concept–label inconsistency:** Nápoles et al. (2026) show ~16% of concept profiles are inconsistent, imposing a ~92% accuracy ceiling for hard CBMs on raw data. Month 1 must choose strategy A–D (§5.4) before training; faithfulness and concept metrics are restricted to eligible cases.
- **Insufficient concept labels:** Audit annotations before modeling; restrict concept metrics to validly labeled concepts.
- **LLM hallucination or inconsistent edits:** Use schema validation, source references, pinned versions where possible, and edit logs.
- **Concept leakage or test-set overfitting:** Use training/validation data for pruning and reserve the test set for final evaluation.
- **Modality mismatch:** Keep dermoscopy, ultrasound, and mammography concept banks and claims separate.
- **Misleading localization:** Distinguish lesion localization from attribute localization and report only validated evidence.
- **Overstated faithfulness:** Use multiple interventions, random controls, directional metrics, and confidence intervals; do not treat interventions on inconsistent profiles as primary evidence of faithfulness.
- **Dataset bias and limited external validity:** Report dataset provenance and limitations; avoid broad clinical generalization.
- **Resource constraints:** Prioritize the primary dermoscopy track and make the breast-imaging track conditional on the Month 1 scope gate.

### 11.4 Limitations

Results will depend on the chosen backbone, dataset quality, annotation coverage, guideline interpretation, and the concept schema. On Derm7pt specifically, documented concept–label inconsistency means that hard concept-only pathways cannot exceed a known accuracy ceiling on the raw set, and that concept profiles are not always diagnostic of a unique label; the Month 1 strategy (filter vs soft concepts) must be reported with all primary results. Public datasets may not represent all patient populations, devices, or clinical settings. An intervention can demonstrate sensitivity of the model to a concept representation, but does not alone prove causal clinical reasoning—especially on inconsistent profiles, which are excluded from the primary faithfulness endpoint. Guideline alignment is not equivalent to expert validation, clinical utility, or improved patient outcomes. Any narrative explanation is limited by the correctness and completeness of the underlying model and metadata.

---

## 12. Reproducibility and Data Management

The repository will use a structure similar to:

```text
project/
├── configs/
├── concepts/
│   ├── schema/
│   ├── versions/
│   └── edits.jsonl
├── data/
│   └── manifests/          # no restricted image data committed
├── src/
│   ├── data/
│   ├── models/
│   ├── agent/
│   ├── evaluation/
│   └── explanations/
├── experiments/
├── reports/
│   ├── novelty_search.md
│   ├── dataset_audit.md
│   └── reproducibility.md
├── tests/
├── environment.lock
└── README.md
```

Reproducibility practices will include:

- Fixed and documented random seeds;
- Pinned software dependencies and model checkpoints;
- Saved split manifests and preprocessing configuration;
- Versioned concept banks and edit logs;
- Automated tests for schema validity, split leakage, metric correctness, and explanation-trace consistency;
- A clean-environment rerun of the main experiments;
- Release of code and metadata only where licenses and terms permit.

Each agent edit-log record should include at least `timestamp`, `model_version`, `prompt_or_config_hash`, `action`, `concept_id`, `concept_definition`, `criterion_id`, `source_section`, `reason`, and `bank_version`. Sensitive credentials and private API keys must never be stored in the repository or logs.

---

## 13. Dissemination Plan

The intended output is a research manuscript describing the method, controlled experiments, limitations, and reproducibility artifacts. Potential venues include medical-imaging and explainable-AI workshops, MIDL, MICCAI, or a suitable medical-imaging journal, subject to current scope, quality requirements, and submission dates. Venue suitability and deadlines will be verified nearer submission. A preprint and public repository may be released where permitted by institutional policy and dataset licenses.

---

## 14. Conclusion

This proposal develops a reproducible framework for *rule-constrained, LLM-agent-edited* concept banks within concept bottleneck models, together with intervention-based faithfulness auditing that uses matched random controls. Its central question is whether an agent that proposes and prunes concepts under explicit clinical-guideline and data-support constraints can produce a more measurable, compact, and faithful concept representation—relative to fixed guideline-written and unconstrained LLM-generated banks—without unacceptable loss of classification performance.

The work is explicitly positioned against two close lines of prior art: **MedCBR** (guideline-conditioned concept enrichment and diagnostic reasoning) and **Thapa et al.** (concept intervention for model debugging). It does not claim to introduce the first guideline-conditioned medical CBM or the first concept-intervention evaluation. The residual contribution is the combination of auditable agent bank curation, multi-bank experimental comparison, and pre-registered random-control faithfulness tests, with attention to documented concept–label inconsistency on Derm7pt. The primary study is scoped around a dataset with suitable concept annotations; breast-imaging experiments proceed only if data compatibility and time allow. The work is retrospective and methodological and will not claim clinical readiness without separate validation.

---

## References and Verification Notes

**Important:** Working reference list after the 10 October 2026 novelty search. Exact page numbers, DOIs, and license statements should still be confirmed before formal submission. Closest systems are listed so novelty claims stay scoped to the residual contribution.

**Foundational**
1. Koh, P. W., et al. (2020). Concept Bottleneck Models. ICML.
2. Oikarinen, T., et al. (2023). Label-Free Concept Bottleneck Models. (Verify venue.)
3. Adebayo, J., et al. (2018). Sanity Checks for Saliency Maps. NeurIPS.

**Closest systems (cite and differentiate)**
4. Nie, Y., He, S., Bie, Y., et al. (2026). An explainable biomedical foundation model via large-scale concept-enhanced vision–language pretraining. *Nature Biomedical Engineering*. https://doi.org/10.1038/s41551-026-01764-x (ConceptCLIP; arXiv:2501.15579).
5. Harmanani, M., Long, B., Guo, Z., et al. (2026). Vision-Language Models Encode Clinical Guidelines for Concept-Based Medical Reasoning. CVPR 2026 Findings, pp. 5589–5598. (MedCBR; arXiv:2603.08921.) — *Primary prior art on guideline + concept reasoning; differentiated in §1.3 and §3.3.*
6. Thapa, S., Quest, D. J., Kline, T. L., et al. (2026). Beyond Explanation: Debugging Medical Imaging Models via Concept Intervention. 5th Workshop on Applications of Medical AI (AMAI), MICCAI 2026. arXiv:2610.09031. — *Primary prior art on intervention-based debugging; differentiated in §1.3 and §3.4.*
7. Nápoles, G., Grau, I. & Salgueiro, Y. (2026). Concept inconsistency in dermoscopic concept bottleneck models: a rough-set analysis of the Derm7pt dataset. *Scientific Reports* 16, 26545. https://doi.org/10.1038/s41598-026-56927-2 (arXiv:2604.19323).
8. CBVLM: Training-free Explainable Concept-based Large Vision Language Models for Medical Image Classification. arXiv:2501.12266 (and subsequent journal version).

**Datasets, guidelines, domain**
9. Al-Dhabyani, W., et al. (2020). Dataset of breast ultrasound images. *Data in Brief*. (BUSI.)
10. Lee, R. S., et al. (2017). A curated mammography data set… *Scientific Data*. (CBIS-DDSM.)
11. Kawahara, J., et al. (2019). Seven-Point Checklist and Skin Lesion Classification using Multitask Multimodal Neural Nets. *IEEE JBHI*.
12. Argenziano, G., et al. (1998). Epiluminescence microscopy… (seven-point checklist origin; verify exact title).
13. American College of Radiology. *BI-RADS Atlas* (edition to be verified if breast track is used).
14. ISIC 2018 challenge dataset and documentation.

**Additional**
15. Further 2024–2026 LLM/VLM-guided CBMs, prior-guided or spatially grounded medical CBMs, and concept-correction studies catalogued in `reports/novelty_search.md`.

---

## Appendix A. Pre-Registration Summary

Before final test-set evaluation, record:

- Primary dataset and target classification task;
- Primary endpoint and comparator;
- Non-inferiority margin, if used, and its justification;
- Concept annotation inclusion rules;
- Experimental conditions C0–C4;
- Training/validation/test split manifests;
- Intervention definitions and reference values;
- Random-intervention matching procedure;
- Statistical tests, confidence intervals, and multiple-comparison correction;
- Random seeds and model-selection procedure;
- Criteria for declaring the secondary breast-imaging track feasible;
- **Derm7pt inconsistency strategy (A–D from §5.4)**, list of excluded image IDs if filtered, and eligibility rules for the primary faithfulness endpoint.

## Appendix B. Minimum Agent Edit-Log Schema

Each record in `concepts/edits.jsonl` should contain:

```json
{
  "timestamp": "ISO-8601 timestamp",
  "model_version": "provider/model/version",
  "prompt_or_config_hash": "hash",
  "action": "propose | accept | revise | reject | prune",
  "concept_id": "stable-id",
  "concept_name": "concept name",
  "definition": "operational definition",
  "criterion_id": "guideline criterion identifier",
  "source_section": "verified section/page reference",
  "reason": "decision rationale",
  "bank_version": "version identifier"
}
```

The log schema is illustrative; actual records must use valid JSON and must not include secrets or credentials.
