# Novelty Search Report

**Project:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage  
**Search date:** 10 October 2026  
**Scope:** Publications and preprints available through 10 October 2026 (Google Scholar, PubMed-equivalent indexing via open sources, arXiv, MICCAI/MIDL/CVPR proceedings and workshops).  
**Status:** Living document — update after full-text reading of any newly identified close works and before final novelty claims in the manuscript.

---

## 1. Search Protocol (Executed)

### 1.1 Query families
- `concept bottleneck` AND (`LLM` OR `large language model` OR `agent` OR `VLM`) AND (`medical` OR `dermoscopy` OR `breast` OR `BI-RADS` OR imaging)
- `guideline-grounded` / `guideline-conditioned` / `clinical guideline` AND (`concept bottleneck` OR `concept generation`)
- `seven-point checklist` OR `Derm7pt` AND `concept bottleneck`
- `concept intervention` OR `ground-truth concept correction` OR `concept pruning` / `concept editing` AND (medical OR imaging)
- Exact titles / identifiers: ConceptCLIP, MedCBR, CBVLM, arXiv:2501.15579, arXiv:2603.08921, arXiv:2610.09031, arXiv:2604.19323

### 1.2 Venues / sources
- arXiv (cs.CV, cs.LG, cs.AI)
- Nature Biomedical Engineering, Scientific Reports
- CVPR 2026 Findings
- MICCAI 2026 main + satellite workshops (AMAI, iMIMIC)
- MIDL-related submissions / surveys
- GitHub / project pages linked from papers

### 1.3 Inclusion for detailed overlap analysis
Works that (a) use CBMs or concept bottlenecks on medical images, (b) involve LLMs/VLMs/agents for concept handling or explanation, (c) reference clinical guidelines (BI-RADS, seven-point checklist, etc.), or (d) evaluate faithfulness via concept intervention / correction.

---

## 2. Priority Works — Detailed Overlap Analysis

### 2.1 ConceptCLIP

| Field | Detail |
|-------|--------|
| **Citation** | Nie, Y., He, S., Bie, Y., et al. An explainable biomedical foundation model via large-scale concept-enhanced vision–language pretraining. *Nature Biomedical Engineering* (2026). https://doi.org/10.1038/s41551-026-01764-x |
| **Preprint** | arXiv:2501.15579 (v1 Jan 2025; v2 Apr 2025) |
| **Code / models** | https://github.com/JerrryNie/ConceptCLIP ; Hugging Face checkpoints |

**Core contribution**  
Large-scale concept-enhanced VLM pretraining on MedConcept-23M (≈23M image–text–concept triplets derived from PMC + UMLS). Dual alignment (global image–text + region–concept). Strong zero-shot concept annotation and CBM-style interpretable diagnosis across 10 modalities / dozens of datasets (including dermoscopy and breast ultrasound). Clinician user study supports usefulness of concept explanations.

**Overlap with proposed work**  
- Medical concept bottleneck / concept-mediated prediction.  
- Vision–language backbone usable as frozen encoder for CBMs.  
- Explicit concept-level explanations.  
- Evaluates CBM performance vs black-box baselines.

**Gaps relative to proposed work**  
- Concepts come from UMLS entity linking + entailment filtering, **not** from an iterative, rule-constrained LLM *agent* that proposes / revises / prunes under explicit clinical-guideline text and data-support rules.  
- No versioned edit log of concept-bank changes.  
- No head-to-head fixed-guideline vs unconstrained-LLM vs agent-edited banks.  
- No formal masking + ground-truth correction vs matched random-intervention faithfulness protocol.  
- Not focused on Derm7pt or seven-point checklist as primary task.

**Implication for novelty claim**  
ConceptCLIP is the strongest current *foundation-model* baseline for concept-aware medical VLMs. The proposed agent-editing + audit protocol is complementary, not subsumed. If ConceptCLIP weights/licenses permit, it is a natural backbone candidate (as already noted in the proposal).

---

### 2.2 MedCBR

| Field | Detail |
|-------|--------|
| **Citation** | Harmanani, M., Long, B., Guo, Z., et al. Vision-Language Models Encode Clinical Guidelines for Concept-Based Medical Reasoning. CVPR 2026 Findings, pp. 5589–5598. |
| **Preprint** | arXiv:2603.08921 (9 Mar 2026) |
| **Code** | https://github.com/mharmanani/MedCBR |

**Core contribution**  
Concept-based reasoning framework that *integrates clinical guidelines* (BI-RADS) with VLMs. Pipeline: (1) guideline-driven concept enrichment (LVLM generates structured reports conditioned on image + concept GTs + guideline), (2) multi-task vision–language concept modelling (contrastive + concept supervision + diagnosis), (3) reasoning model that produces structured clinical narratives. Strong results on ultrasound (AUROC 94.2%) and mammography (84.0%); also tested on non-medical data.

**Overlap with proposed work**  
- Explicit use of clinical guidelines to shape concepts / reasoning.  
- Concept bottleneck + diagnosis pathway.  
- Breast imaging (ultrasound / mammography) evaluation.  
- Structured, guideline-grounded explanations.

**Gaps relative to proposed work**  
- Guideline use is primarily for *enrichment of existing annotated concepts* and for narrative reasoning, **not** for an agent that constructs / edits the concept *bank* itself under acceptance/rejection/pruning rules.  
- No logged propose–accept–revise–reject–prune workflow.  
- No multi-condition bank comparison (fixed / unconstrained LLM / agent-edited).  
- No Derm7pt / seven-point checklist track.  
- Faithfulness evaluated via performance and qualitative narratives rather than the proposed masking + GT-correction vs random-control protocol with pre-registration.

**Implication for novelty claim**  
MedCBR is the closest prior art on *guideline-conditioned concept-based medical reasoning*. The proposed work remains distinct if it emphasizes **auditable agent curation of the concept vocabulary** and **intervention-based faithfulness audits**. Claims must not assert “first guideline-conditioned medical CBM”; they should highlight the agent-editing + audit combination.

---

### 2.3 Beyond Explanation: Debugging Medical Imaging Models via Concept Intervention (Oct 2026)

| Field | Detail |
|-------|--------|
| **Citation** | Thapa, S., Quest, D. J., Kline, T. L., et al. Beyond Explanation: Debugging Medical Imaging Models via Concept Intervention. Accepted, 5th Workshop on Applications of Medical AI (AMAI), MICCAI 2026. |
| **Preprint** | arXiv:2610.09031 (6 Oct 2026) |

**Core contribution**  
Plug-and-play CBM constructed by linearly aligning a single-modality encoder to BioMedCLIP. Concept-level interventions isolate causal vs. spuriously correlated concepts, support expert validation, and generate counterfactual samples for targeted fine-tuning. Evaluated on Mayo Clinic ultrasound and CheXpert 5×200.

**Overlap with proposed work**  
- Explicit concept intervention for medical imaging models.  
- Faithfulness / debugging use of interventions.  
- Ultrasound evaluation.  
- Alignment to a medical VLM embedding space.

**Gaps relative to proposed work**  
- Focus is post-hoc / plug-in interpretability and model *debugging / refinement*, not construction of a guideline-conditioned concept bank by an LLM agent.  
- No agent editing, no edit logs, no fixed-vs-LLM-vs-agent bank comparison.  
- No Derm7pt primary track.  
- Does not implement the proposed matched random-intervention control design as the primary faithfulness endpoint with pre-registration.

**Implication for novelty claim**  
This is the most recent dedicated intervention paper. The proposed faithfulness protocol should cite it and differentiate by (a) random-control matching, (b) pre-specified analysis on frozen test set, and (c) linkage to agent-edited banks.

---

### 2.4 Concept Inconsistency in Dermoscopic CBMs (Derm7pt Rough-Set Analysis)

| Field | Detail |
|-------|--------|
| **Citation** | Nápoles, G., Grau, I. & Salgueiro, Y. Concept inconsistency in dermoscopic concept bottleneck models: a rough-set analysis of the Derm7pt dataset. *Scientific Reports* 16, 26545 (2026). https://doi.org/10.1038/s41598-026-56927-2 |
| **Preprint** | arXiv:2604.19323 (21 Apr 2026) |

**Core contribution**  
Rough-set analysis of Derm7pt: of 305 unique seven-point-checklist concept profiles, 50 (16.4%) are inconsistent (same concept vector → conflicting diagnosis labels), affecting 306 images (30.3% of the dataset). Theoretical accuracy ceiling ≈ 92.1% for any *hard* CBM on the raw data. Proposes filtered subsets (Derm7pt+): symmetric (705 images, fully consistent) and asymmetric (841 images). Evaluates hard CBMs on filtered data; analyses which concepts drive boundary ambiguity (esp. irregular dots/globules, irregular streaks).

**Overlap with proposed work**  
- Direct use of Derm7pt and the seven-point checklist as concept source.  
- Hard concept-bottleneck setting.  
- Critical data-quality finding that affects any CBM trained on Derm7pt.

**Gaps relative to proposed work**  
- Purely diagnostic of inconsistency; does not propose LLM-agent curation, guideline-conditioned editing, or intervention faithfulness protocols.  
- No multi-bank comparison or explanation-trace auditing.

**Implication for novelty claim / experimental design**  
**Mandatory citation and experimental response.** Month-1 scope gate must decide whether to (a) use raw Derm7pt and report the known ceiling, (b) adopt a Derm7pt+ filter, or (c) treat soft / probabilistic concepts. Concept accuracy and faithfulness metrics must be interpreted in light of this inconsistency. Failure to address it would be a serious methodological weakness.

---

## 3. Additional Relevant Works (Summary Table)

| Work | Year / Venue | Relevance | Distinct from proposal? |
|------|--------------|-----------|-------------------------|
| **CBVLM** (arXiv:2501.12266; journal ~2025) | Training-free LVLM prompting for concept presence → diagnosis; retrieval for ICL | Low-annotation concept-based medical classification | Yes — prompting, not agent-edited bank or intervention audits |
| **VLG-CBM** (NeurIPS 2024) | VLM-guided, visually grounded concept annotation for CBMs; NEC metric | Faithfulness of concept prediction; leakage control | Yes — general domain; no clinical guidelines / agent logs |
| **Integrating Clinical Knowledge into CBMs** (2024) | Prioritize clinician-weighted concepts for OOD robustness (WBC + skin) | Clinical knowledge injection | Yes — no agent editing of bank |
| **BI-RADS CBM for breast ultrasound** (MICCAI 2024; arXiv:2407.00267) | Concept bottleneck with BI-RADS features; test-time concept intervention improves AUC | Breast US + intervention | Yes — fixed BI-RADS concepts; no LLM agent |
| **Prior-guided hybrid CBM** (arXiv:2608.13148; MICCAI 2026 iMIMIC) | Limited annotations + prior init of concept-to-diagnosis head; concept-correction experiments | Mammography / nodules; concept correction | Yes — no agent curation |
| **Spatially Grounded CBM (SG-CBM)** (arXiv:2607.20691, 2026) | Lesion-mask weak supervision for spatial faithfulness on breast US | Localization + CBM | Yes — orthogonal focus |
| **CORAL** (arXiv:2609.15334, 2026) | Concept bottleneck + prompt-driven localization + MLLM report generation | Concept + localization + reasoning | Yes — no agent bank editing |
| **CCBM / Concept Complement** (arXiv:2410.15446 et al.) | Mine complementary concepts from medical literature via LLM | Concept discovery | Partial — no guideline-constrained agent + audit |
| **CBM-RAG / multi-agent RAG + CBM** (2025) | LLMs acquire concepts; multi-agent report generation for CXR | Multi-agent + CBM | Partial — agents for reporting, not bank curation |
| **SANT-CBM** (MICCAI 2026) | Semi-supervised CBM on Fitzpatrick17k + 7-point | Dermatology + 7-point | Yes — SSL focus |
| **Fair Curriculum CBM** (MICCAI 2026) | Fairness curriculum for dermatology CBMs (SkinCon) | Dermatology CBM | Yes — fairness focus |
| **IJCAI 2026 CBM survey** | Taxonomy of concept acquisition (incl. LLM/VLM), intervention, evaluation | Broader context | Useful reference; does not instantiate the proposed pipeline |
| **CARe-CBM** (internship announcement, 2026) | Continual agentic reasoning with CBMs + evidence acquisition | Agentic + CBM | Early-stage / not peer-reviewed publication; monitor |

No published work was found that simultaneously implements:
1. a logged, rule-constrained LLM **agent** that proposes / accepts / revises / rejects / prunes concepts under explicit guideline + data-support constraints,
2. a controlled comparison of fixed-guideline / unconstrained-LLM / agent-edited banks under identical splits and encoder,
3. pre-registered masking + ground-truth correction vs **matched random-intervention** faithfulness evaluation on a frozen test set,
4. primary experimental focus on Derm7pt (with explicit handling of documented concept inconsistency).

---

## 4. Updated Novelty Assessment (as of 10 Oct 2026)

| Claim element in proposal | Status | Action |
|---------------------------|--------|--------|
| Guideline-constrained concept curation | Partially anticipated by MedCBR (enrichment + reasoning) and clinical-knowledge CBMs | Narrow language: emphasize **agent-mediated bank construction with acceptance rules and versioned logs**, not “first guideline use” |
| LLM-agent editing of concept bank with audit trail | Not found in published form | Retain as primary methodological contribution |
| Intervention-based faithfulness with random controls | Intervention work exists (esp. Thapa et al. 2026; prior BI-RADS intervention papers); random-control + pre-registration design still distinctive | Cite and differentiate |
| Derm7pt primary track | Inconsistency analysis (Nápoles et al. 2026) is critical prior art | Must address in data/protocol design |
| Overall “systematic combination” of (a)+(b)+(c) | Still appears novel | Safe if claims are scoped to the combination and limitations are stated |

**Recommendation:** Keep the three-part contribution framing (guideline-conditioned *agent editing* + logged curation + intervention audit) but revise any absolute “first” statements. Explicitly position against ConceptCLIP (backbone / concept representation), MedCBR (guideline + reasoning), Thapa et al. (intervention debugging), and Nápoles et al. (Derm7pt inconsistency).

---

## 5. Required Updates to Project Artifacts

1. **Proposal / manuscript Related Work**  
   - Add full citations for ConceptCLIP, MedCBR, Thapa et al. (arXiv:2610.09031), Nápoles et al. (Sci Rep 2026).  
   - Replace placeholder references for ConceptCLIP / MedCBR / CBVLM with verified bibliographic entries after full-text reading.

2. **Month-1 scope gate**  
   - Decide Derm7pt handling (raw vs Derm7pt+ filter vs soft concepts) in light of the 16.4% profile inconsistency.  
   - Document the decision in `reports/dataset_audit.md`.

3. **Baselines**  
   - Consider ConceptCLIP (or BioMedCLIP alignment as in Thapa et al.) as frozen encoder option.  
   - Include a MedCBR-style guideline-conditioned reasoning ablation if compute permits (secondary).

4. **Faithfulness protocol**  
   - Cite Thapa et al. and earlier concept-correction papers; retain matched random controls and pre-registration as differentiators.

5. **Ongoing monitoring**  
   - Re-run the search queries monthly until manuscript submission (especially MICCAI/MIDL 2026 camera-ready and any follow-ups to MedCBR / ConceptCLIP).

---

## 6. Search Log (Key Queries & Dates)

| Date | Query / source | Notable hits |
|------|----------------|--------------|
| 2026-10-10 | ConceptCLIP / Nature BME / arXiv:2501.15579 | Confirmed published 2026; CBM experiments included |
| 2026-10-10 | MedCBR / Harmanani / CVPR 2026 Findings | Confirmed; strongest guideline-CBM overlap |
| 2026-10-10 | arXiv:2610.09031 | Confirmed 6 Oct 2026; AMAI@MICCAI 2026 |
| 2026-10-10 | Derm7pt rough-set / Sci Rep 2026 | Confirmed; mandatory for Derm7pt track |
| 2026-10-10 | “LLM agent” + concept bottleneck + medical | Multi-agent RAG systems; no exact agent-bank-editing match |
| 2026-10-10 | MICCAI 2026 CBM papers | SANT-CBM, Fair Curriculum CBM, prior-guided CBM, intervention workshop paper |
| 2026-10-10 | CBVLM | Training-free LVLM CBM; distinct |

---

## 7. Conclusion

As of 10 October 2026, the proposed combination of **guideline-conditioned LLM-agent concept-bank editing (with versioned logs)**, **controlled multi-bank experiments**, and **pre-registered intervention faithfulness audits with random controls**, scoped primarily to Derm7pt (and conditionally BUSI), remains without an exact published counterpart. Substantial related work exists and must be cited and differentiated. The Derm7pt inconsistency analysis is a critical data-level constraint that the project must address explicitly. Novelty claims should be framed around the *systematic, auditable pipeline* rather than any single isolated idea.
