# Literature and Novelty Matrix — Concept-CBM Guidelines

**Scope:** the actual subject of this project — concept bottleneck models (CBMs) on dermoscopy,
LLM/VLM-driven concept-bank construction and editing, guideline-grounded concept sets,
faithfulness of concept attributions, and small-sample evaluation practice for CBMs.

**Method of this scan.** Targeted search over Google Scholar / arXiv / publisher records,
2026-12-05, using the query families below; each entry's identifiers were resolved by direct
retrieval (DOI, arXiv ID, proceedings page). Entries marked **[repo-verified]** were verified by
the repository's own exact-identifier verifier (`reports/citation_verification.json`) and were
**not** re-resolved in this session; they are used only for background.

Query families: `concept bottleneck model` × {`accuracy trade-off`, `hard vs soft concepts`,
`faithfulness`, `attribution`, `Shapley`, `concept leakage`}; `LLM concept bank` /
`VLM concept generation` / `agent concept editing`; `dermatology` / `dermoscopy` /
`seven-point checklist` / `Derm7pt`; `guideline-constrained` / `clinical decision rule` +
`interpretable model`; `monotonic constraints` + `clinical`.

---

## 1. The matrix

| # | Work | Year / venue | Objective | Method / setting | Main finding | Limitation | Relation to this project | What we do differently | Challenges our novelty? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Koh et al., *Concept Bottleneck Models* (arXiv:2007.04612) | ICML 2020 | Predict concepts, then label from concepts, to make the explanation part of the model | Post-hoc + joint training; CUB, OAI x-ray | CBMs are competitive with end-to-end models and allow test-time concept intervention | Concept sets hand-specified; accuracy claims are dataset-specific; no guideline grounding | **Foundational.** This project is a CBM study on a clinical concept set | Guideline-conditioned curation attempt; mechanism audits | No — but our finding that a *hard linear* head costs ~0.045 AUROC while a *soft* bottleneck costs ~0.006 is a quantitative refinement of their trade-off claim |
| 2 | Havasi, Parbhoo, Doshi-Velez, *Addressing Leakage in CBMs* (NeurIPS 2022) | 2022 | Explain why CBMs underperform and fix it | Diagnoses "insufficient concept set" + "inexpressive concept predictor"; soft concepts leak label information | CBMs become competitive once concept predictor is expressive and the concept set is adequate | Leakage is the price of competitiveness | **Directly anticipates our core diagnosis** (shortfall is upstream in concept prediction, not bank composition) | We quantify it on Derm7pt with a clinical rule as ceiling and a bit-exact encoder control | **Yes, partly** — it means our "representation is the binding constraint" claim is confirmation, not discovery |
| 3 | Espinosa Zarlenga et al., *Concept Embedding Models* (arXiv:2209.09056) | NeurIPS 2022 | Beat the accuracy–interpretability trade-off | High-dimensional concept embeddings | CEMs match/beat concept-free models while staying intervenable | Embeddings are less inspectable than scalar concepts | Alternative architecture family; our linear CBM is deliberately the *simplest* representative | We do not adopt CEMs; we test head expressiveness within a hard bottleneck | No — but a reviewer will ask why not compare against CEM |
| 4 | Oikarinen et al., *Label-Free CBMs* (arXiv:2304.06129) [repo-verified] | ICLR 2023 | Learn concepts without concept annotations | CLIP concept embeddings, sparse projection | Competitive accuracy, no concept labels needed | Concept quality inherited from CLIP; not clinically grounded | Shows concept *sourcing* is a solved-by-VLM problem | Our guideline-conditioning question is about *clinical* concept selection | No |
| 5 | Liu, Zhang, Gu, *Hybrid Concept Bottleneck Models* (CVPR 2025, open access) | 2025 | Handle incomplete predefined concepts | **LLMs construct a static concept bank** + learnable dynamic bank | Outperforms SOTA CBMs, comparable to black box | Learned concepts only post-hoc translatable to text | **Kills the "LLM-authored concept bank" novelty outright** | Our angle is *guideline-conditioned editing with a placebo control*, not LLM authorship | **Yes — decisively, for the authorship claim** |
| 6 | Laguna et al., *Beyond CBMs: How to Make Black Boxes Intervenable?* (NeurIPS 2024) | 2024 | Concept interventions on black boxes | Fine-tune black boxes for intervenability | Fine-tuned black boxes can be *more* intervenable than CBMs | Requires concept-labelled validation set | Frames the value proposition differently: interpretability ≠ intervenability | Our H3 endpoint measures intervenability of a CBM; we do not compare against an intervenable black box | **Yes, in part** — our intervention positive is weaker evidence than theirs for the "CBM is valuable" argument |
| 7 | Tapli et al., *Rethinking CBMs: From Pitfalls to Solutions* (CBM-Suite, arXiv:2603.05629) | 2026 | Systematic framework for CBM evaluation | Entropy-based concept-set suitability metric; non-linearity between concepts and classifier; distillation from a linear teacher; encoder/VLM sweep | Concept leakage lets linear heads bypass the bottleneck; non-linearity and distillation narrow the accuracy gap | Preprint | **Closest methodological competitor.** Provides a concept-set relevance metric and shows encoder choice matters | We do not propose a new CBM architecture; we provide a *powered, audited measurement* of head expressiveness and encoder domain alignment | **Yes, strongly** — the "measure the gap properly" contribution must be positioned against CBM-Suite |
| 8 | Teso, Marconato, Azzolin, Vergari, *When Are CBM Explanations Faithful and Compact?* (arXiv:2610.06285) | 2026 | Formal explainability for CBMs | Formal (abductive) explanations vs heuristics | **For widespread CBM architectures, faithful explanations must include all bottleneck concepts**; heuristic explanations are unfaithful; concepts should be probabilistic and group-lasso sparsified | Theory + synthetic/benchmark experiments | **Directly pre-empts the naive reading of our rank-disagreement finding** | We provide an *empirical, clinical* instance and show the disagreement is traceable to a *display convention* that can be repaired by choosing a reference-aware attribution | **Yes, partly** — our finding must be framed as an empirical confirmation + repair, not as a discovery |
| 9 | Schmalwasser et al., *On the Faithfulness of Post-Hoc CBMs* (arXiv:2606.30498; LNCS doi:10.1007/978-3-032-36846-1_16) | 2026 | Detect unfaithful post-hoc concept projections | Decouples concept faithfulness from task accuracy; metrics for covariate shift and label noise | Accuracy alone hides unfaithful concept representations | Post-hoc CBM focus | Reinforces that "accuracy is not interpretability" — our message | We measure *attribution* faithfulness of an intrinsic CBM, not projection faithfulness | Partly |
| 10 | Kumar & Ahuja, *Measuring the (Un)Faithfulness of Concept-Based Explanations* (arXiv:2504.10833) | 2025 | Metrics for concept-explanation faithfulness | Concept-based XAI measurement | Existing concept explanations are frequently unfaithful | Vision benchmarks, not clinical | Same measurement agenda; supports our audit design | Our audit is intervention-exact (residuals ≤1e-16) and clinical | No |
| 11 | Nápoles, Grau, Salgueiro, *Concept inconsistency in dermoscopic CBMs: a rough-set analysis of Derm7pt* (Sci Rep 16:26545; doi:10.1038/s41598-026-56927-2; arXiv:2604.19323; code: `gnapoles/Consistent-Derm7pt`, MIT) | 2026 | Characterise concept-label inconsistency in Derm7pt and release a consistent benchmark (Derm7pt+) | Rough-set analysis; 19 backbones; hard CBM; SOFI explainer | 50/305 profiles inconsistent (16.4%, 30.3% of images); hard-CBM ceiling 92.1%; with filtered data and fine-tuned CNNs macro F1 0.80–0.82; **"annotation noise rather than backbone capacity is the binding constraint"** | Single dataset; F1 not AUROC; filtering removes up to 54% of melanomas (symmetric) | **Directly contradicts our "encoder is the binding constraint" reading** — and is a published, peer-reviewed, open-access competitor on the same dataset | We can reconcile: frozen generic encoder vs frozen domain-pretrained vs fine-tuned are different regimes; our E3 shows domain alignment helps a *frozen* encoder, which is compatible with their finding that among *fine-tuned* backbones capacity is not binding | **Yes — this is the most dangerous paper for our framing, and it is not cited in the current manuscript** |
| 12 | Argenziano et al., *Epiluminescence microscopy…* (Arch Dermatol 1998; doi:10.1001/archderm.134.12.1563) [repo-verified] | 1998 | Define the seven-point checklist | Clinical rule | Major (2 pt) / minor (1 pt) criteria | Clinical, not ML | Source of our concept set and of the C-Rule baseline | — | No |
| 13 | Kawahara et al., *Seven-Point Checklist and Skin Lesion Classification…* (IEEE JBHI 2019; doi:10.1109/jbhi.2018.2824327) [repo-verified] | 2019 | Release Derm7pt and multitask concept+label learning | Multitask CNN | Concepts help, but concept prediction is imperfect | Small, single-source | Our dataset and task definition | — | No |
| 14 | Kotłowski & Słowiński, *Rule Learning with Monotonicity Constraints* (ICML 2009) | 2009 | Learn classifiers respecting monotone domain knowledge | Monotone rule ensembles | Monotonicity reduces hypothesis space, can improve accuracy | Tabular, ordinal | Theoretical basis for the rule-structured head we introduce | We instantiate it as a 2-parameter monotone head on predicted concept probabilities | No (technique is established) |
| 15 | Wargnier-Dauchelle et al., *Explainable monotonic networks and constrained learning* (Pattern Recognition 2025; doi:10.1016/j.patcog.2024.111186) | 2025 | Monotonic networks whose decisions rest on radiological signs | Constrained deep learning | Monotone constraints enforce clinically sensible directionality | Imaging, not CBM | Precedent that monotone clinical priors are legitimate and cheap | Ours: the *published scoring rule itself* becomes the constrained head of a CBM | No |
| 16 | Abbas et al., *Fixing a Model That Learned Worse Cancer Means Lower Risk* (arXiv:2610.00858) | 2026 | Detect and remove directionally wrong learned relations | Counterfactual direction test + monotonic constraints from EORTC/EAU | Monotone constraints eliminate violations **at no cost to discrimination** | Single trial | Strongest recent evidence that constraint-based priors cost nothing in AUROC | We test whether a rule-structured head *helps* under low data | No |

---

## 2. What has already been solved by others

1. **CBM accuracy gap and its causes.** Havasi et al. (2022) and CBM-Suite (2026) both identify
   concept-set adequacy and concept-predictor expressiveness as the binding constraints.
   → Our "upstream, not bank composition" conclusion is **confirmation**, not discovery.
2. **LLM-authored concept banks.** HybridCBM (CVPR 2025), CBVLM, ConceptCLIP, Label-Free CBMs.
   → "An LLM can write a concept bank" is **not novel in 2026**.
3. **Unfaithfulness of CBM explanations.** Teso et al. (2026), Schmalwasser et al. (2026),
   Kumar & Ahuja (2025).
   → "CBM explanations can be unfaithful" is **established theory** as of 2026.
4. **Concept-label inconsistency in Derm7pt.** Nápoles et al. (Sci Rep 2026), with a released
   corrected benchmark.
   → Our inconsistency handling **reproduces** their finding; it is not our contribution.

## 3. What has not been adequately investigated

1. **Adequately powered, pre-declared measurement of the accuracy cost of concept mediation on
   a *clinical concept set***, decomposed by head expressiveness (hard linear vs soft
   K-level), with a frozen encoder held constant. The literature reports single-split numbers
   or reports on natural-image benchmarks.
2. **Prompt-level versus model-level guideline conditioning.** The literature uses LLMs to
   *generate* concepts; none asks whether a *published clinical decision rule* is better used as
   text in a prompt or as a **structural constraint on the label head**, under a placebo control.
   The placebo-controlled ablation (real vs matched-distractor guideline) appears to be absent
   from the scanned literature.
3. **Display-convention effects on attribution faithfulness in clinical CBMs.** Teso et al.
   prove unfaithfulness; nobody (in this scan) shows that a *specific display convention*
   (absolute logit decomposition with a reallocated intercept) is what produces the disagreement,
   and measures the repair.
4. **Reconciliation of frozen-encoder and fine-tuned-encoder CBM results on the same benchmark.**
   Nápoles et al. conclude backbone capacity is not binding; our E3 shows encoder *domain
   alignment* is. Both cannot be stated without the third comparison (hard vs soft head at
   fixed encoder).

## 4. The defensible research gap

> *In clinical concept-bottleneck models, the accuracy cost of concept mediation is routinely
> reported as a single-split point estimate, with the encoder, the head family, and the concept
> bank varied together. As a result it is unknown, at adequate power, how much of the cost is
> attributable to the head's expressiveness, to the bank's composition, and to the encoder's
> domain alignment; and it is unknown whether guideline knowledge is better injected as prompt
> text or as a structural constraint on the concept-to-label map.*

This gap is:

- **real** (the literature contains the components but not the decomposition);
- **matters** (it decides whether a hospital should buy a CBM, a black-box probe, or a rule);
- **addressable with the data in hand** (534 labelled Derm7pt cases, two frozen encoders,
  cheap linear and small neural heads);
- **falsifiable** (every claim is a paired AUROC/log-loss contrast with a declared margin).

## 5. What would establish the contribution

| Claim | Evidence that would establish it | Status after Phase 4 |
|---|---|---|
| The accuracy cost of a hard linear CBM is material; that of a soft K-level bottleneck is not | paired AUROC difference with TOST at a declared margin, repeated nested CV, n = 534, both encoders | executed (`reports/session24_powered/*`) |
| Bank composition is not the binding constraint | 7-vs-3-concept contrast at the same power, plus oracle ceilings | executed |
| Encoder domain alignment moves concept prediction and downstream AUROC | frozen R50 vs frozen DermLIP through the identical harness, n = 534 | executed (features, no fine-tuning) |
| Guideline conditioning as a structural constraint is parameter-efficient and not harmful | 2-parameter monotone head vs 52-parameter free head: AUROC TOST + log-loss + calibration | executed |
| The rank disagreement is a display artefact, and is repairable | exact Shapley vs removal vs shipped display; agreement rates and efficiency residuals | executed |

## 6. Explicit non-claims

- We do **not** claim novelty for LLM-authored concept banks.
- We do **not** claim to be first to observe CBM explanation unfaithfulness.
- We do **not** claim the guideline-conditioned agent idea is unexplored in general; only that
  a *placebo-controlled* guideline ablation was not found in this scan, which is a bounded
  statement about the scan, not about the literature.
- We do **not** claim that annotation noise is irrelevant (Nápoles et al. show it is not); we
  claim its effect is separable from head expressiveness, and we measure the separation.

---

## Update after revision 2.1 (Session 27)

**Citation verification.** All five 2026 works that carry the novelty argument were retrieved directly
in this session (arXiv abstract pages and the publisher record) and their titles, authors, venues and
characterisations match the manuscript: Teso et al. (arXiv:2610.06285), Tapli et al. / CBM-Suite
(arXiv:2603.05629, CVPR 2026), Schmalwasser et al. (arXiv:2606.30498, ECCV 2026), Kumar & Ahuja
(arXiv:2504.10833, CVPR 2026), Nápoles et al. (*Scientific Reports* 16:26545,
doi:10.1038/s41598-026-56927-2). The Nápoles Derm7pt+ metadata are public under MIT.

**Correction to row 11's final column.** That cell said the Nápoles paper "is not cited in the current
manuscript". That was true of v1.0 and is no longer true: revision 2.0 cites it in §3, §6 and §11, and
revision 2.1 replicates its census in §6.8. The novelty risk it represented has changed shape rather
than disappeared — it is now the paper we must position *against*, not one we failed to cite.

**Refined gap statement.** The matrix's original gap was "nobody has measured the accuracy cost of
concept mediation with the encoder held fixed, at power, with a declared margin". Revision 2.1 narrows
it further and makes it more defensible:

> The literature conflates three different ceilings on a concept bottleneck — the **annotation**
> ceiling (label inconsistency in the raw criteria), the **encoding** ceiling (inconsistency created by
> the discretisation the model consumes), and the **estimation** ceiling (what a fitted head actually
> reaches). Published work establishes the first and treats it as the binding constraint. We show, on
> the same benchmark, that after a concept-consistency filter the first ceiling is 100%, the second is
> 97.38% for the shipped encoding (85.96% for a binary collapse), and the third is 90.88% — so the
> binding constraint moves, and a paper that reports only the first can misattribute the gap.

**What is still not claimed.** Rough-set theory; the Derm7pt+ benchmark; the discovery of annotation
inconsistency; any AUROC ceiling; any method contribution. The gap is a *measurement and
decomposition* gap, and it is the only one this project can defend.
