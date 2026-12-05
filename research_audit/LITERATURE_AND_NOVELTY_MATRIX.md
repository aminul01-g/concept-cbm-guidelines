# Literature and Novelty Matrix — Concept-CBM Guidelines

**Date:** 2026-12-05 · **Method:** targeted web investigation of publisher/proceedings/arXiv
pages (verified 2026-12-05). Every entry below was checked against a primary source page;
no citation is taken from memory or from the project's own bibliography. Preprints are
labelled as such. **Scope follows the actual project:** concept bottleneck models (CBMs) on
Derm7pt, guideline-conditioned LLM concept-bank curation, concept leakage/faithfulness,
folding/grouping leakage, and the seven-point checklist literature.

## Comparative matrix

| # | Paper (year, venue, verified ID) | Objective & method | Data / setting | Main findings | Limitations (as stated or evident) | Relation to this project / novelty challenge |
|---|---|---|---|---|---|---|
| 1 | Koh et al. (2020), ICML, PMLR 119:5338–5348; arXiv:2007.04612 | Introduce CBMs: predict human concepts, then label; test-time concept interventions | Knee osteoarthritis X-ray; CUB birds | CBMs competitive with end-to-end models; correcting concepts at test time improves accuracy | Requires dense concept annotations; intervention value depends on concept accuracy (authors' own caveat: skewed validation can inflate it) | **Foundational.** The project's architecture, intervention logic and "cost of mediation" question all originate here. No novelty available in the CBM itself. |
| 2 | Espinosa Zarlenga et al. (2022), NeurIPS 35, DOI 10.52202/068431-1555; arXiv:2209.09056 | Concept Embedding Models: high-dimensional supervised concept embeddings to beat the accuracy–interpretability trade-off under incomplete supervision; RandInt intervention regularisation | CUB and other benchmarks | Better/competitive accuracy vs standard DNNs; effective interventions; scales to scarce concept supervision | Interpretability of embeddings is argued, not proven; embeddings can carry extra information (see #3/#4) | Directly anticipated by Session 28's CEM7 arm (R50 0.812 vs OR7 0.958; DermLIP 0.902): CEM7 did not close the oracle gap here. Project cannot claim CEM-style novelty. |
| 3 | Havasi, Parbhoo & Doshi-Velez (2022), NeurIPS 35, DOI 10.52202/068431-1699 | Characterise leakage in soft CBMs; hard CBM + latent side channel + autoregressive concept predictor | Synthetic + real benchmarks | Leakage degrades concept/intervention accuracy; hard+side-channel recovers accuracy without corrupting concepts | Side channel reintroduces uninterpreted information by design | Session 28's C1HYB7 (hybrid side channel) is this idea: grouped/random AUROC ≈ C1L, gap to OR7 unclosed (R50 0.805). |
| 4 | Mahinpei et al. (2021), arXiv:2106.13314 (**preprint**) | Show soft concept representations encode task information beyond the named concepts, even under sequential training; mitigations (extra dims, whitening) insufficient | MNIST-style controlled tasks | Leakage is intrinsic to soft representations; interpretations from downstream weights can mislead | Controlled/synthetic-centric evidence | Frames the project's soft-vs-hard contrast (S24: soft ≈ hard in AUROC, worse calibration) and why masking faithfulness can mislead. |
| 5 | Yuksekgonul, Wang & Zou (2023), ICLR (Spotlight), arXiv:2205.15480 | Post-hoc CBMs: attach an interpretable bottleneck to any trained network; concept transfer via language/multimodal models; global model editing | CUB, ImageNet, etc. | Accuracy preserved; editing via concept feedback reported to help | A NeurIPS-2024-workshop reproducibility study ([Re] On the Reproducibility of PCBMs, verified via NeurIPS virtual page) found the **model-editing claim not replicated** while accuracy claims generally held | Closest prior art to *post-hoc/agent editing of a frozen pipeline*. The project's agent-editing narrative must be read against both the original claim and its failed replication. |
| 6 | Oikarinen, Das, Nguyen & Weng (2023), ICLR, arXiv:2304.06129 | Label-Free CBMs: GPT-3-generated concept sets, CLIP-based bottleneck learning, no concept labels; scaled to ImageNet | CIFAR-10/100, CUB, Places365, ImageNet | Near-standard accuracy with sparse heads; large-scale user study of interpretability | Authors state it works best where CLIP works well and may underperform on small expert-labelled medical datasets — exactly the Derm7pt regime | **Kills any "LLM-generated concepts" novelty claim in general.** The project's remaining angle is narrower: guideline (checklist) conditioning + identifiability analysis, not LLM concept generation per se. |
| 7 | Jiang, Mehta, Feng & Ge (2025), ACL, DOI 10.18653/v1/2025.acl-long.600 | LLM-agent dynamic concept-bank adjustment (environment feedback) + Conditional CBMs (label-conditioned bottleneck, editable score matrix) | 6 datasets | +6% accuracy, +30% interpretability scores (authors' metrics) | Agent optimises accuracy/coverage proxies; no causal guideline contrast | **Direct novelty challenge to "agent-curated bank" claims.** Our agent work differs (medical checklist, pruning rules, identifiability) but the generic agent-bank idea is published prior art. |
| 8 | Feng et al. (2025), NeurIPS, *Bayesian Concept Bottleneck Models with LLM Priors* (BC-LLM) | Bayesian search over potentially infinite LLM-proposed concept sets with LLMs as extraction + prior; UQ guarantees | Image/text/tabular incl. satellite fMoW | Outperforms interpretable baselines, sometimes black-box; robust OOD | LLM miscalibration/hallucination assumed and handled statistically | Further prior art on principled LLM concept search (2025). Any 2026 novelty claim for LLM concept curation must position against #6–#8. |
| 9 | Tapli, Bouniot, Stammer, Akata & Akbas (2026), CVPR, *Rethinking CBMs: From Pitfalls to Solutions* (CBM-Suite) | Entropy "goodness of concepts" metric; nonlinear concept encoder to fix the "linearity problem"; distillation from a linear teacher probe; backbone/VLM interaction study | Multiple vision benchmarks | Nonlinear + distilled CBMs narrow the accuracy gap | Distilled heads "require further investigation for concept leakage" (authors) | Session 28 tested exactly these remedy families generically (C1MLP7 nonlinear, C1DIST7 distilled, both encoders): neither closed >3.3% of the OR7 gap. The project's S28 result is thus a *confirmatory replication on Derm7pt*, not a new remedy. |
| 10 | Kawahara, Daneshvar, Argenziano & Hamarneh (2019), IEEE J. Biomedical & Health Informatics 23(2):538–546, DOI 10.1109/JBHI.2018.2824327 | Multi-task multimodal CNN predicting all 7-point criteria + diagnosis; public release of Derm7pt (1,011 cases) | Derm7pt (clinical + dermoscopic + metadata) | First joint prediction of full checklist + diagnosis; discriminant-region localisation | 2018-era architectures; single public dataset | **The dataset, checklist labels and the "predict concepts + diagnosis" task predate this project by years.** The project's C-Rule/oracle findings are re-derivations on this benchmark, not new data. |
| 11 | Argenziano et al. (1998), Arch. Dermatol. 134(12):1563–1570, DOI 10.1001/archderm.134.12.1563 | Original 7-point checklist (major/minor criteria, weighted score) validated on 342 excised lesions | Histology-proven melanocytic lesions, expert/novice readers | Expert sensitivity 95% / specificity 75% at the standard cut-point | Pre-digital setting; later revisions exist (threshold ≥1 variants, 2011 revisit) | The "published rule beats every bottleneck" headline (§5) is therefore **expected a priori**: the checklist was designed as a diagnostic rule. Its strength is confirmatory context, not a discovery. |
| 12 | Mendonça et al. (2013), EMBC, DOI 10.1109/EMBC.2013.6610779 | PH² database: 200 dermoscopic images (80 common nevi, 80 atypical nevi, 40 melanomas) with segmentations + dermoscopic criteria | Single Portuguese hospital, uniform acquisition | Public benchmark for segmentation/classification | Small (40 melanomas); research/education licence, redistribution restricted | Session 29's external cohort. PH² can support consistency checks only (S29's own power analysis) — a limitation the project correctly declared rather than hid. |
| 13 | Roberts et al. (2021), Nature Machine Intelligence, DOI 10.1038/s42256-021-00307-0 | Systematic review of 415→62 COVID-19 imaging ML studies: none clinically usable due to bias/flaws | CXR/CT literature 2020 | Source-confounding (diagnosis ≈ data source), single holdouts, no calibration, no CIs | COVID-specific corpus | The methodological template for this audit: source/diagnosis confounding and missing uncertainty are *known fatal flaws* in medical ML. Session 26/30's prefix analysis is this project's analogue. |
| 14 | Yagis et al. (2021), Scientific Reports 11:22544, DOI 10.1038/s41598-021-01681-w | Quantify split leakage: subject-level vs slice-level CV in brain MRI (nested CV, randomised-label control) | OASIS/ADNI/PPMI/Versilia | Slice-level CV inflated test accuracy 25–55 points; ~96% on random labels vs ~50% subject-level | MRI-specific; very large effects | Prior art for grouped-vs-random CV quantification — but **not** applied to CBM mediation-cost/equivalence claims, nor to a diagnosis-coded grouping variable. Session 30 occupies exactly that narrower slot. |

## What has already been solved (cannot be claimed here)

1. Concept bottleneck modelling, hard/soft variants, interventions (#1).
2. Beating the accuracy–interpretability trade-off under incomplete supervision (#2, #5, #6).
3. Characterising and mitigating concept leakage (#3, #4).
4. Nonlinear/distilled/hybrid remedies for the oracle gap (#9; tested generically in S28).
5. LLM-generated and agent-adjusted concept banks (#6, #7, #8).
6. The Derm7pt dataset, seven-point checklist prediction, and checklist-as-diagnostic-rule (#10, #11).
7. Grouped-vs-random CV leakage quantification in medical imaging (#13, #14).

## Defensible research gap (narrow, evidence-bound)

> **CBM cost/equivalence claims on Derm7pt have been evaluated almost exclusively under
> random folds, although Derm7pt's grouping variable (filename prefix) is diagnosis-coded.
> Whether "concept mediation costs nothing" survives prefix-grouped folding — and whether
> the 3-level encoding's theoretical ceiling penalty (Session 27) appears empirically in
> AUROC — had not been measured.**

Why it matters: equivalence-to-black-box claims are used to justify deploying interpretable
bottlenecks; if they are folding-scheme artefacts, deployment arguments built on them are
unsafe (cf. #13/#14 on how split choices manufacture conclusions in medical ML).

Evidence that establishes (or refutes) a contribution here: a preregistered, paired
random-vs-grouped comparison with identical pipelines (Session 30, reported with both
per-repeat and pooled-OOF estimands), plus the encoding ablation. Session 30 found a modest
folding effect for the black box (+0.013…+0.026 AUROC), a ≈0.04 hard-CBM cost under grouping
(per-repeat estimand; pooled-OOF inconclusive), soft CBMs ≈ black box under both schemes,
and no AUROC penalty for binary encoding at the oracle (H-B direction refuted).

## Explicit non-claims

- No novelty is claimed for CBMs, CEM/PCBM/LF-CBM architectures, LLM concept generation,
  agent bank editing, the Derm7pt dataset, or the seven-point checklist.
- The guideline-conditioning causal contrast (H2) remains **unidentified** in this project
  (identical banks; see audit). Positioning it as a demonstrated contribution would
  contradict #6–#8 and the project's own adjudication.
- The defensible contribution class is **measurement**: a preregistered folding/encoding
  sensitivity study + identifiability and provenance auditing on a public benchmark.
