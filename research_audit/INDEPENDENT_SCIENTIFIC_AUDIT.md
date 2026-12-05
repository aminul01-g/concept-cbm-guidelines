# Independent Scientific Audit — Concept-CBM Guidelines

**Auditor role:** independent scientific evaluation (not a documentation review).
**Audit date:** 2026-12-05 · **Repository HEAD at audit start:** `ddf13d3` (`main`)
**Auditor stance:** adversarial. The prior completion report, the manuscript, and the earlier
AI-generated audits were treated as *claims to be verified*, not as evidence.

**Independence statement.** Every number labelled **[re-derived]** below was recomputed in this
session from committed artifacts using the repository's own frozen pipeline code. Nothing was
accepted on the authority of a previous document. Where a claim could not be re-derived, it is
labelled **[not re-derived]** and its confidence is lowered accordingly.

---

## 0. Executive summary

| Question | Answer | Confidence |
|---|---|---|
| Is there real research here, or only presentation? | **Real research, but not yet a strong contribution.** A preregistered pipeline was executed, artifacts are frozen, and the *negative* result is genuine and self-enforced. The evidence chain is unusually auditable. | High |
| Is the headline (guideline-conditioned agent editing does not help) scientifically informative? | **Weakly.** It is a true statement about *one* 3B local model with a machine-written summary at 10 draws — not about guideline conditioning as a mechanism. Reviewers will call this a null on an under-powered tool. | High |
| Are the three "scoped positives" real? | **Yes, as stated, with the stated scopes.** The encoder effect (E3) and the intervention endpoint (H3) reproduce; the pruning endpoint is a reduction, correctly labelled as not equivalence. | High |
| Is the study's central inferential limitation (n=80) fixable? | **Yes — and it was never fixed.** The repository contains 534 labelled cases; the central accuracy question was only ever asked on 80. This is the single largest gap between this project and a competitive paper. | High |
| Are the reported statistics internally sound? | Point estimates and CIs reproduce exactly. But the design has **no equivalence testing, no power calculation on the actual contrast, and no multiplicity control on the headline contrast**; several verdicts ("not identifiable", "inconclusive") are labelled as outcomes when they are properties of the design. | High |
| Is the novelty established? | **No.** The 2025–2026 literature already contains LLM-authored concept banks (HybridCBM, CVPR 2025; CBVLM; ConceptCLIP) and CBM-explanation-faithfulness analyses (Teso et al. 2026; Schmalwasser et al. 2026). Only the placebo-controlled guideline ablation and the audit-repair methodology are distinctive. | High |
| Is it publishable now? | **No.** Not at a peer-reviewed venue, in its current form. | High |
| Can it become publishable? | **Yes, as a methods-and-measurement paper**, if the central questions are re-asked with adequate power and the negative-result framing is replaced by measurement. This audit defines and partially executes that path (Phases 3–5). | Medium-High |

**One-line diagnosis.** The project has excellent *evidence hygiene* around an *under-powered
question*, and it has been repeatedly finalised around that question instead of being
re-asked. The contribution that is actually achievable is not "guideline agents fail"; it is
**a measured, adequately powered decomposition of the accuracy cost of concept mediation on
Derm7pt, plus a demonstration that CBM attribution displays can be mechanically exact and
still rank-misleading** — and that the second fact is a property of the display convention,
not of the model.

---

## 1. What the project actually is

**Research problem** (`paper/manuscript.md` §1; `configs/preregistration_v2.md`): whether
conditioning an LLM agent's concept-bank editing on a published clinical rule (the dermoscopic
seven-point checklist) yields a better *concept bottleneck model* than simpler alternatives,
whether the resulting explanation traces are faithful, and whether the evidence chain is
auditable.

**Study object.** Derm7pt dermoscopy, binary melanoma label, seven annotated checklist concepts
(`data/Derm7pt/release_v0/meta/meta.csv`). Pipeline: frozen ResNet-50 → PCA-128 → per-concept
logistic heads → label head (`src/concept_cbm/models.py`, `src/concept_cbm/experiments.py:108`).

**What was executed (verified in artifacts).**

| Component | Evidence | Status |
|---|---|---|
| Corrected case set 616 → 609 → 534 (strategies PD-02, PD-06, strategy C) | `data/manifests/primary_splits.csv` (534 rows), `data/manifests/split_summary.json` | **[re-derived]** counts match |
| Frozen feature caches (ResNet-50, lvl3 encoding `af9820c4`) | `data/features/*.npz` | **[re-derived]** shapes 374/80/80/393/609/534/75 |
| Eight linear/neural conditions C0–C4, X1, X2 | `reports/prospective_v2/results_test.csv` | **[re-derived]** C0, C1, C3 AUROC reproduce to 6 d.p. |
| Agent runs (53 calls, 737 edit decisions) | `concepts/provenance/calls_v2.jsonl`, `concepts/edits_v2.jsonl` | present, structurally audited |
| Intervention endpoint (H3) | `reports/prospective_v2/interventions/faithfulness_v2.json` | present; verdicts consistent with manuscript |
| Encoder follow-up (E3, DermLIP vs R50) | `reports/session17_e3_results.json`, `experiments/session17_e3/` | present |
| Mechanistic faithfulness audit | `reports/session21_faithfulness_results.json` | present |
| Independent audit + correction pass | `reports/session22_*`, `reports/session23a_claim_corrections.json` | present |
| Blocked model-editing experiment (0 calls) | `experiments/session20_agent_editing/preregistration.md`, counters all zero | present, honestly reported |

**What was planned and never executed** (manuscript §11.10; `paper/session23d_unresolved_items.md` §5):
127-subset enumeration; second encoder; image-level interventions; patient-level analyses; the
manual trace-provenance audit (H5's second half); a human plausibility study; the data-scale
arm; systematic novelty confirmation; Session 20 model editing. **Nine analyses**, all
disclosed. None of them is the *central* missing experiment identified in §4 below.

---

## 2. Independent verification log

Every row below was executed in this audit session, not copied.

| Check | Method | Result | Verdict |
|---|---|---|---|
| V1 Pipeline reproduction | refit C0/C1/C3 from `data/features/*`, PCA on train only | C0 **0.745233**, C1 **0.700229**, C3 **0.697178** | matches `results_test.csv` exactly |
| V2 Headline contrast | case-level paired bootstrap, B=2000, seed 0, C3−C0 | difference **−0.0481**, CI **[−0.1190, +0.0107]** | matches the reported [−0.119, +0.0107] |
| V3 Rule baseline | `seven_point_score` from `meta.csv`, applied to the 80 test cases | **0.9443** | exact |
| V4 Prefix-majority claim | train-derived prefix majority applied to test | **0.7625**; in-sample **0.8146**; class-prior baseline **0.7131 / 0.7210** | point values match; **interpretation is wrong — see V5** |
| V5 What "prefix" is | first path component of `derm`, cross-tabulated against `diagnosis` and `y` | **34 directory prefixes are Derm7pt's diagnosis-coded source folders** (`NAL` 100% melanoma, `NEL`/`NCL`/`NDL` 0% melanoma, `A2l` 97% clark nevus) | **new finding; contradicts §11.3's "site, difficulty, era, or acquisition batch"** |
| V6 Test-suite state | `.venv/bin/python -m pytest tests/ -q` | **790 passed, 0 skipped, 0 failed** on a complete checkout | confirms the README claim |
| V7 Delivery state of the working tree | `git status --porcelain` on arrival | **89 tracked files were absent from the working tree** (all of `reports/session19*`, `paper/session23*`, `docs/*`, root `summary*.md`); restored with `git checkout -- .` | see §2.7 |

### 2.1 Finding A-1 (new, high confidence): the "prefix confound" is misidentified

The manuscript states (§11.3) that "the prefix tracks something clinically meaningful (site,
difficulty, era, or acquisition batch); the effective sample size is smaller than the case
count". Verified against the dataset metadata (`reports/session26_metadata/`):

| Quantity | Value | Reading |
|---|---|---|
| Prefixes, released / pool | 35 / 34 | unchanged |
| Single-class prefixes, released / pool | 9 / 10 | the manuscript's count |
| Mean dominant-diagnosis share within a prefix | **0.479** | a prefix is a *diagnosis-family* folder, not a single diagnosis |
| Maximum distinct diagnoses in one prefix | 14 | as above |
| Cramér's V, prefix vs binary melanoma label | **0.584** | strongly label-correlated |
| Information about the label carried by prefix | 0.265 of 0.810 bits (33%) | substantial, not total |
| Cramér's V, prefix vs official split | 0.195 | the split is not prefix-stratified |

Conclusion: the prefix is **Derm7pt's diagnosis-coded source folder**, not a patient identifier
and not a documented site, era, or acquisition batch. It carries label information because it is a
coarse diagnosis code, which is why a prefix-disjoint fold in S-f is partly a *class-disjoint*
fold: S-f's hold-out melanoma rates vary from 0.232 to 0.365 (spread 0.132, measured from
`reports/prospective_v2/sensitivity_grouped.json`).

Consequences, in order of importance:

1. **The S-f "prefix-disjoint" cross-validation is not an independence control.** It is a
   class-aware re-partition. The analysis must be re-described as a **class-proxy-grouped**
   analysis, and cannot be cited as evidence about patient-level leakage in either direction.
2. **The stated magnitude overstates the problem.** The correct reference for "does prefix carry
   label information" is the class-prior baseline: out-of-sample on the 80 test cases, the
   prefix-majority rule achieves 0.7625 against a prior of 0.7125 (**+0.050**); in-sample over the
   534-case pool it achieves 0.8146 against 0.7210 (+0.094). The three figures quoted in the
   manuscript (0.821 in-sample full dataset, 0.7625 out-of-sample, 0.8625 "Session 22") are never
   compared to the right baseline and are not mutually comparable.
3. **It does not create an image-only leakage channel.** No condition sees the path. Within-
   prefix image similarity remains an open question, but it is not established by prefix accuracy,
   and the audit's duplicate screen found no exact duplicates.

**Required action:** correct the register (PD-59), re-describe S-f, and stop using the prefix as a
naming-independent grouping variable. Patient-level independence remains **unavailable**, which is
a data limitation, not a design defect a re-analysis can fix.

### 2.2 Finding A-2 (new, high confidence): the central question was never asked at adequate power

The repository holds **534 labelled cases** with the same annotations and the same frozen
encoder. The only classification contrast ever computed is on the 80-case hold-out, giving a
CI half-width of ≈0.065 AUROC. The study's own prospective sizing (manuscript §6.2) states that
a 0.02 margin needs **n≈1,354** and a 0.05 margin **n≈217** for 80% power.

Nothing in the pipeline prevents a cross-validated estimate on all 534 cases. That re-analysis
was **never run**, and its absence — not the agent result — is what makes the manuscript
uncompetitive. A reviewer will ask *"you had 534 labelled cases and asked the main question on
80?"* and there is no good answer in the current text.

### 2.3 Finding A-3 (new, high confidence): head family is confounded with "the bottleneck"

The frozen table contains a fact the manuscript under-weights:

| Condition | Family | Test AUROC |
|---|---|---|
| C0 | black box, linear probe on the same features | **0.7452** |
| C1 | 7 concepts, *linear* heads | **0.7002** |
| C4_nn | 7 concepts, *softmax neural* bottleneck (10-seed mean) | **0.7391** |
| C3_nn | 3 concepts, softmax neural bottleneck | **0.7231** |

So "the concept bottleneck costs 0.045 AUROC" is true only of the *linear hard* head; the *soft
K×3 bottleneck* costs **0.006**. The manuscript's headline comparison (C3−C0) silently compares
a linear hard CBM to a linear black box, and its discussion ("every learned bottleneck trails
the rule by 0.205") mixes head families. This is precisely the distinction the CBM literature
cares about (hard vs soft concepts; Havasi et al. NeurIPS 2022; CBM-Suite 2026), and the
project has the data to measure it but never isolates it.

### 2.4 Finding A-4 (medium confidence): statistics are self-consistent but not decision-grade

- The bootstrap machinery reproduces exactly; the p-value floor is disclosed; Holm correction
  is applied to the H3 secondary family.
- However: **no equivalence testing anywhere** (the one place equivalence matters — pruning —
  is discussed informally), **no formal power calculation tied to the executed contrast**, and
  the primary "not identifiable"/"inconclusive" verdicts are reported as *results* without the
  corresponding statement that they are consequences of the design's resolution.
- The H1 non-inferiority margin was withdrawn *before* testing. That is defensible, but it
  means the study's first hypothesis has no test. Combined with A-2, the paper currently has
  **zero adequately powered tests of its own central claim**.

### 2.7 Finding A-7 (new, high confidence): the delivered working tree was incomplete

On arrival the working tree was missing **89 tracked files** — including every
`reports/session19_*` audit record, the `paper/session23*` drafts,
`docs/FINAL_COMPLETION_REPORT.md`, `docs/LIMITATIONS_AND_DEFENCE_RISKS.md`, and the root
`summary*.md` files. Because the files were tracked, `git status` reported them as deletions; the
first test run in that state produced **40 failed, 9 errors**, all missing-file errors. After
`git checkout -- .` the same suite produced **790 passed, 0 skipped, 0 failed**.

Consequences: (i) the committed evidence chain is intact and the suite's claim is truthful for a
complete checkout; (ii) the *delivered state* was not reproducible as handed over, so any
"final" run made in that state would have failed; (iii) this audit restored the tree, and no
scientific artifact or verdict changes as a result.

### 2.5 Finding A-5 (medium confidence): the E3 encoder positive is stronger than the paper admits, and weaker

The E3 primary endpoint (+0.104 concept accuracy) is preregistered in its own frozen protocol
and the control arm is bit-exact. That is the study's best-executed component. But its headline
is a *concept-level* endpoint; the downstream AUROC difference (+0.208) is exploratory and its
CI is wide. The manuscript is correct to label it exploratory, and correct to cap the claim at
one encoder. This is publishable content as a secondary result, not as a main claim.

### 2.6 Finding A-6 (high confidence): the faithfulness result is real but under-analysed

Top-1 agreement between displayed concept ranking and masked-concept model effect is **0.025**
with Kendall τ = −0.5333. The manuscript calls this "a presentational property". That is the
right instinct but it stops short of the analysis that makes it a contribution:

- The shipped display ranks concepts by `W_j·p_j + b/K` (`src/concept_cbm/models.py:140`), an
  *absolute* decomposition.
- The audit compares it to a *reference-relative* quantity, the removal effect
  ≈ `W_j·(p_j − p_ref)`.
- These differ by the per-concept constant `W_j·p_ref`, which is **not** a property of the case.

The disagreement is therefore **analytically predictable** and can be repaired by displaying a
reference-aware (or interaction-aware) attribution. That repair — and the measurement of
whether it restores agreement — is a publishable methodological finding about CBM explanation
displays, and it is cheap to compute exactly (3–7 concepts ⇒ ≤128 coalitions).

---

## 3. Contributions: what is established, and how strongly

**C1 — A preregistered, adversarially audited negative result on LLM-agent guideline curation.**
Evidence: frozen bank versions, 53 logged calls, 737 edit decisions, gate-failure records.
Strength: **established as executed**; **narrow** in scope (one 3B model, one machine-written
summary, 10 draws). Novelty: **low-moderate** — LLM concept banks exist (HybridCBM, CVPR 2025);
the *guideline-conditioned, placebo-controlled* variant is the only distinctive part.

**C2 — Placebo-controlled guideline ablation (real vs distractor guideline).**
Evidence: `reports/agent_sensitivity.{json,md}` — real vs none p=0.0, real vs matched distractor
p=0.4, 10 draws. Strength: **established at this scale**. This is the most scientifically
interesting agent finding: *the agent responds to the presence of a guideline, not its content.*
Novelty: **moderate** — a placebo control for prompt conditioning is uncommon and worth
reporting, but with n=10 draws and one model it is a warning, not a law.

**C3 — Concept-prediction (not bank-composition) is the binding shortfall.**
Evidence: oracle all-seven 0.9416 vs predicted 0.7002; Session-16 decomposition (prediction share
0.889); best-subset ceiling +0.0336 < resolvable margin 0.0798. Strength: **established**;
**consistent with** Havasi et al. 2022 and CBM-Suite 2026, so it is confirmation, not discovery.

**C4 — Domain-pretrained encoder improves concept prediction (+0.104, preregistered).**
Evidence: E3 protocol, freeze file, bit-exact R50 control. Strength: **established for one
encoder on one dataset**. Novelty: **low** (domain-pretrained encoders are known to help
concept prediction), but the *bit-exact control* design is a genuine methodological strength.

**C5 — Corrective concept interventions beat count-matched decoys (+0.2816, exact null).**
Evidence: `faithfulness_v2.json`, 55 eligible cases, Holm-corrected family. Strength:
**established**; magnitude **below** the preregistered practical threshold in 9/10 conditions.

**C6 — A trace can be arithmetically exact and rank-misleading.**
Evidence: closure residual ≤ 7.77×10⁻¹⁶ with top-1 rank agreement 0.025. Strength:
**established measurement**; **interpretation incomplete** (A-6). Novelty: **moderate and
contested** — the 2026 literature on CBM explanation faithfulness is active (Teso et al.
arXiv:2610.06285; Schmalwasser et al. 2026; arXiv:2504.10833). This project's version is
empirical, medical, and — if repaired — actionable.

**What is NOT a contribution, despite appearances:** the volume of audit documentation, the
correction register, the 790 tests, the 30-page PDF. These are quality signals about the
*process*, not scientific results. They will not carry a paper.

---

## 4. The gap to internationally competitive research

A reviewer at a reputable venue applies four tests. This study's status on each:

| Test | Current status | Why it fails / passes |
|---|---|---|
| **Is the question answerable with the data you had?** | **Fails.** n=80 for a contrast whose CI is ±0.065 when the effects of interest are ±0.02–0.05. 534 cases were available. | A-2 |
| **Is the comparison the one the literature cares about?** | **Partly fails.** Hard-vs-soft head family is confounded with "bottleneck vs black box". | A-3 |
| **Is the headline novel against 2025–2026 work?** | **Fails for the LLM-curation headline**; **passes narrowly** for the placebo ablation and the display/mechanism distinction. | §2.1 of the literature matrix |
| **Are the claims scoped to the evidence?** | **Passes — unusually well.** The claim–evidence matrix and the correction register are better practice than most published papers. | `paper/claim_evidence_matrix.json` |

The distance to a competitive paper is therefore **not** more documentation, more figures, or a
longer PDF. It is: (i) ask the central question with adequate power; (ii) separate head family
from bottleneck; (iii) turn the rank-disagreement observation into an analysable, repaired, and
measured result; (iv) drop or demote the parts that cannot be defended (the 3B agent null as a
*headline*, the prefix confound as stated).

---

## 5. Experimental completeness

| Element | Present? | Comment |
|---|---|---|
| Preregistration with decision rules | yes | frozen, deviations registered (PD-01…PD-58) |
| Frozen artifacts + hashes | yes | six digests, ledgers under `reports/` |
| Baselines | yes | black box, fixed bank, oracle, dataset rule |
| Ablations | partial | bank size (7 vs 3); **head family not isolated as a designed contrast** |
| Multiple seeds | partial | neural conditions 10 seeds; linear conditions deterministic |
| Statistical uncertainty | yes | bootstrap CIs; **no equivalence tests, no power analysis of executed contrasts** |
| Sensitivity analyses | yes | cluster bootstrap, unfiltered re-report, grouped folds (misinterpreted — A-1) |
| External validity | none | single dataset, single institution family |
| Human evaluation | none | disclosed |
| Error analysis | partial | concept-level errors exist (`experiments/session16_concept_sufficiency/per_case_concept_errors.csv`) but are not analysed in the manuscript |

---

## 6. Reproducibility assessment

**Strong.** This is the project's best feature and should be preserved.

- Pipeline reproduction is bit-exact for the linear conditions (V1).
- Feature caches are keyed by split *and* encoding digests (`src/concept_cbm/features.py`),
  which prevents the stale-cache failure the authors hit earlier.
- The evidence verifiers (`scripts/session18_consolidation_verify.py`,
  `session21_faithfulness_verify.py`, `session22_audit_verify.py`,
  `session23a_remediation_verify.py`) re-derive reader-facing endpoints read-only.
- Known reproducibility gaps, all disclosed: `ENV-OPENCLIP` lock delta; `C1_nn` run variance;
  nine `.git`-dependent tests; DermLIP licence/redistribution unresolved.

**Residual risk:** the study is reproducible *as a pipeline*, but a third party cannot
reproduce the *agent* stage without the same local Ollama model and cache; the bank is therefore
a frozen historical object, correctly labelled as such.

---

## 7. Critical threats to validity (ranked)

1. **Power (fatal for the current claims, fixable).** A-2.
2. **Head-family confounding (serious, fixable).** A-3.
3. **Misidentified grouping variable (serious, correction required).** A-1.
4. **Interpretation lag on the faithfulness finding (serious, fixable by analysis).** A-6.
5. **Scope of the agent null (serious, not fixable without larger models / more draws).**
   The negative result is about `qwen2.5:3b`, temperature 0, 10 draws, and a summary text
   without criterion definitions. No claim about "clinical guidelines" is licensed.
6. **Selection from strategy C (moderate, disclosed).** 75 benign cases removed; magnitudes are
   filter-specific; the unfiltered re-report is present and correctly not pooled.
7. **No patient identifiers (moderate, not fixable).** Independence unavailable.
8. **Single dataset, single label (moderate).** No external validation; Derm7pt is small and
   single-source.
9. **Licence status of DermLIP-derived artifacts (moderate, external).** Blocks public release
   of the encoder arm; unresolved.
10. **Multiple comparisons across the document (mild).** The confirmatory family is corrected;
    the exploratory material is explicitly exploratory. This is handled better than average.

---

## 8. Missing evidence (what a reviewer would demand)

1. A **powered** estimate of the central classification contrast (CBM vs black box on identical
   features), with a declared margin, on all available labelled cases.
2. A **designed** head-family comparison (linear hard vs soft bottleneck vs black box) at the
   same power.
3. An **equivalence/TOST** analysis so that "no material difference" claims are testable rather
   than inferred from wide intervals.
4. A **reference-aware / interaction-aware attribution** analysis that converts the rank
   disagreement into a measured, repaired property.
5. A **correct** description of the grouped-split sensitivity analysis (A-1).
6. A **negative control** demonstrating that the pipeline does not manufacture signal
   (label permutation), which is currently absent from the record.

Items 1–6 are all executable with committed artifacts on CPU in minutes. They are executed in
Phases 4–5 of this audit (`research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`,
`reports/session24_*`, `reports/session25_*`, `reports/session26_*`).

---

## 9. Publication potential (summary; detail in `PUBLICATION_READINESS_ASSESSMENT.md`)

- **Now:** not ready. A specialist reviewer at a workshop would likely reject the agent headline
  as a null on an under-powered tool, and would query the 80-case primary contrast.
- **After the Phase 4/5 work:** plausible at a specialised venue (MICCAI iMIMIC/AMAI workshop,
  MIDL short paper, a medical-imaging or XAI journal with a methods/negative-results appetite) —
  *conditional* on the powered re-analysis producing a clean, decision-grade result and on the
  DermLIP licence question being resolved or the encoder claim being dropped.
- **Not plausible:** top-tier ML/vision main tracks (NeurIPS/ICML/CVPR) without a new method and
  external validation. The honest target is a strong specialist contribution, not a flagship one.

---

## 10. Recommended improvements (priority order)

| # | Improvement | Scientific value | Feasibility |
|---|---|---|---|
| 1 | Powered repeated CV re-analysis of the accuracy contrast (534 cases), with TOST at declared margins and a measured power statement | **High** — converts the study's untested central claim into a measured one | high (minutes on CPU) |
| 2 | Designed head-family comparison (hard linear / soft bottleneck / black box / oracle / rule) | **High** — resolves A-3; connects to live CBM literature | high |
| 3 | Monotone rule-structured label head ("guideline conditioning at the model level") | **Medium-High** — the only plausible *positive* contribution; parameter-efficiency claim | high |
| 4 | Reference-aware and Shapley attribution analysis; measure and repair the rank disagreement | **High** — turns C6 into an actionable result | high |
| 5 | Metadata audit + register correction for the prefix variable; re-describe S-f | **Medium** — integrity correction; prevents a reviewer catching it | high |
| 6 | Label-permutation negative controls for every condition | **Medium** — cheap, closes an obvious reviewer question | high |
| 7 | Larger-model / more-draw agent replication | **High for the agent claim** | **blocked** (no funding for API models; local 3B only; would need user authorisation) |
| 8 | External dataset replication (e.g. PH2/ISIC) | **High for generalisation** | **blocked** (licences/annotation mismatch; no checklist concepts outside Derm7pt) |
| 9 | Human plausibility study | **High** | **blocked** (no ethics approval / participants) |

Blocked items are recorded as blockers, not silently dropped.

---

## 11. Confidence ledger

| Conclusion | Confidence | Basis |
|---|---|---|
| Pipeline reproduction is bit-exact | **Very high** | V1 executed |
| The prefix variable is the diagnosis-coded directory | **Very high** | V5, direct cross-tab |
| S-f is not a valid leakage control as described | **High** | follows from V5 + S-f design |
| Head family drives most of the "bottleneck cost" | **High** | frozen per-condition table (V1 context) |
| The central question is under-powered and re-askable | **Very high** | V2 + pool sizes |
| The agent null is narrow in scope | **High** | 53 calls, one model, `reports/agent_sensitivity.md` |
| Novelty is low for the LLM-curation headline | **High** | 2025–2026 literature (§2.1 matrix) |
| The faithfulness finding is repairable by attribution choice | **Medium-High** | analytic argument, tested in Phase 4 |
| The project can reach a specialist venue after Phase 4/5 | **Medium** | depends on powered results, licence, and writing |

---

*Phase-1 audit ends. Phase 2 (literature and novelty) continues in
`LITERATURE_AND_NOVELTY_MATRIX.md`; Phase 3 in `RECOMMENDED_RESEARCH_DIRECTION.md`; Phase 4 in
`EXPERIMENTAL_IMPROVEMENT_PLAN.md`.*

---

## 12. Post-hoc check of the audit's own predictions (added after Phase 4 execution)

The audit made four predictions before any new experiment was run. Their outcomes are recorded here
so that the audit can be judged on its own terms. Details: `reports/session24_powered/FINDINGS.md`,
`reports/session25_attribution/`, `reports/session26_metadata/`.

| Audit claim (§) | Predicted | Observed | Verdict |
|---|---|---|---|
| A-2: the central question is under-powered and re-askable at n = 534 | re-analysis would produce a tighter, decision-grade estimate | C1L − BB = **+0.0037** [−0.0212, +0.0295] (R50); **+0.0040** [−0.0115, +0.0204] (DermLIP) — equivalence at 0.05 established | **confirmed** |
| A-2 corollary: the n=80 point estimate (−0.0477) is noise | the sign would not be reproduced | sign reverses (+0.004) and the CI straddles zero | **confirmed** |
| A-3: head family is confounded with "bottleneck vs black box" | isolating it would show the cost is a head/encoder property | linear vs soft = +0.005 (within tolerance); encoder swap = **+0.087 to +0.109**; DiD of the mediation cost ≈ 0 | **confirmed, and the encoder dominates more than predicted** |
| A-6: the rank disagreement is a display/reference artefact and is repairable | Shapley ≡ removal for a linear head; the shipped display's disagreement is a per-case-independent constant | Shapley − removal = 4.4×10⁻¹⁶; shipped − removal = the per-concept constant to 1×10⁻¹⁶; top-1 agreement under the audit's convention **0.025**, under the corrected orientation **0.7375** | **confirmed, with a defect in the frozen audit identified (sign convention)** |
| A-1: the prefix is the diagnosis-coded source folder | it would be label-correlated but not a patient identifier | Cramér's V = 0.584 vs the binary label, mean dominant-diagnosis share 0.479, 9/35 single-class; prefix-majority gain over the class prior = +0.050 out-of-sample | **confirmed** |

**Correction to the audit's own A-3 hypothesis.** The audit predicted that a hard linear bottleneck
would be *inferior* to the black box by more than 0.02 (H-A1). It was not: the observed difference
is +0.004 and equivalence at 0.05 holds. The audit's error was to reason from the frozen 80-case
number (−0.048) as though it were an estimate of the same quantity; at n=534 with nested selection
the cost of concept mediation is indistinguishable from zero on this dataset. This is recorded
because the audit must be held to the same standard it applies to the manuscript.

**Net effect on the publication assessment.** The Phase-1 conclusion "the negative core is weakly
informative and the study is under-powered" stands. The Phase-1 *expectation* that the bottleneck's
accuracy cost is material does not. The revised contribution is therefore stronger than the audit
anticipated in one respect (there is a positive, decision-grade measurement to report) and weaker in
another (there is no accuracy cost to explain, so the paper's contribution is a measurement and a
decomposition rather than a resolution of a known trade-off).

---

## 13. Second audit pass (revision 2.1, Session 27)

This section records an independent verification of the revision-2.0 claims and the new work in
Session 27. Everything below was executed in this session unless marked otherwise.

### 13.1 What was verified, and how

| Check | Method | Result | Confidence |
|---|---|---|---|
| Session-24 headline contrasts reproduce | recomputed AUROC + 2000-draw case bootstrap from `oof_predictions_*.npz`, without reading `analysis_*.json`, then compared | all six declared contrasts reproduce **exactly** (max abs difference 0.0 at 4 d.p.) | very high |
| Condition accuracies reproduce | recomputed from OOF predictions | `OR7` 0.9088, `C1L` 0.7914, `BB` 0.7740 (per-repeat means) | very high |
| Test suite claims | `pytest tests/ -q -rs` on a clean tree | **788 passed, 2 skipped, 0 failed**; the two skips are working-tree comparisons (`tests/test_session8_evidence_package.py:446,462`) | very high |
| 2026 citations exist and are characterised correctly | direct retrieval of the arXiv abstract pages and the publisher record | Teso et al. 2610.06285, Tapli et al. (CBM-Suite, CVPR 2026) 2603.05629, Schmalwasser et al. (ECCV 2026) 2606.30498, Kumar & Ahuja (CVPR 2026) 2504.10833, Nápoles et al. *Sci Rep* 16:26545 doi:10.1038/s41598-026-56927-2 — **all real, titles/authors/venues correct, characterisations consistent with the abstracts** | very high |
| Published rough-set census | independent implementation from `meta/meta.csv` | 305 profiles / 50 inconsistent / 306 images / ceiling 0.9209 — **exact match** | very high |
| Pipeline bit-exactness | **not re-run this session** | accepted from the Session-24 record (`reports/session24_powered/FINDINGS.md` §1); CPU cost is ~4 min per arm and the OOF-level reproduction above already controls the inferential chain | moderate (not re-derived) |

**One claim in the previous report was wrong.** `FINAL_RESEARCH_ASSESSMENT.md` §F reported "790 passed,
0 skipped" for the test suite. That figure is only reachable with a dirty working tree: two tests
compare against the tree and skip when it is clean. On a clean checkout the figure is 788/2. Registered
as `S27-C5`. It does not affect any scientific claim, but it is the kind of number a reader would check.

### 13.2 What Session 27 established

1. **The analysed pool is raw-consistent** (0 inconsistent profiles of 220; ceiling 1.000). The 12.7%
   in v2.0 §11.4 is the *pre-filter* rate on the 609-case pool. This is a correction, and it favours
   the methodology: the v1.0 filter had already achieved what Derm7pt+ later formalised.
2. **The encoding sets a hard ceiling**: 97.38% under the shipped three-level encoding (13 inconsistent
   profiles, 43 images, **14 forced errors**), 85.96% under a binary collapse (75 forced errors),
   100% on raw criteria. Coarsening a concept partition can only merge equivalence classes, so this is
   a theorem about the encoding, not an empirical accident.
3. **The oracle gap is not annotation-bound**: `OR7` reaches 90.88% accuracy, 6.53 points *below* the
   bound. Only 2.62 of its 9.12-point distance from 100% is uncloseable. v2.0's attribution of the
   oracle gap to annotation noise is withdrawn.
4. **The central equivalence is robust**: on the 491 level-consistent cases, `C1L−BB` +0.0041
   [−0.0240, +0.0321] and `C3S−BB` +0.0094 [−0.0099, +0.0273]; no δ = 0.05 verdict changes. One δ =
   0.02 verdict (`C3L−C1L`) weakens to inconclusive — disclosed.
5. **A pre-registered comparator of our own was invalid**: the "realistic ceiling" (profile lookup,
   0.8764) is beaten by `OR7` (0.9088), so it cannot be a bound. Rule voided (`S27-C4`), construction
   retained only as a baseline. The protocol file was not edited.

### 13.3 What the second pass changes in the contribution assessment

The contribution is **stronger in rigour and narrower in claim** than revision 2.0 asserted:

- Stronger: there is now an information-theoretic bound with a replication gate, a decomposition of
  the oracle gap, and a sensitivity analysis on the consistency-filtered subset. That is the kind of
  material a methods reviewer asks for, and it was produced without new data.
- Narrower: `OR7` is a fitted reference, not a ceiling, so the paper cannot claim to have measured an
  "annotation ceiling" in AUROC. No AUROC ceiling is claimed anywhere in revision 2.1.
- Unchanged: one dataset, no new architecture, no external cohort. The bound is a contribution about
  *measurement design*, not about dermoscopy.

### 13.4 Residual threats after Session 27 (revised ranking)

1. **One dataset, one label.** Unchanged; the bound makes the *within-dataset* story sharper and does
   nothing for external validity.
2. **Architectural baselines** (CEM, nonlinear head, distillation, hybrid) were run in Session 28 and
   are reported in §14. Resolved as an objection; the result is a null, which does not by itself
   raise the paper's novelty.
3. **Encoding bound is accuracy-only.** Rough-set consistency does not bound AUROC, and the paper's
   primary claims are AUROC. The bound is therefore adjacent to, not underneath, the headline.
4. **`OR7` remains a single fitted reference.** Its 6.5-point shortfall is not decomposed into
   optimisation vs regularisation vs head-capacity contributions.
5. **DermLIP licence** unresolved; the subset robustness analysis is ResNet-50 only for that reason.
6. **The bound may be dataset-specific.** The 2.62-point encoding cost depends on the checklist's
   granularity; other datasets may lose more or less. Reported on one dataset only.

### 13.5 Confidence ledger for the new conclusions

| Conclusion | Confidence | Basis |
|---|---|---|
| Published census replicates exactly | **Very high** | independent implementation, four independent quantities matched |
| Analysed pool has 0 raw inconsistency | **Very high** | exact census + manifest before/after records agree |
| Three-level encoding caps accuracy at 97.38% | **Very high** | theorem + measured partition |
| `OR7` is 6.5 points below that bound | **High** | per-repeat means from committed OOF |
| The oracle gap is not explained by annotation | **High** | follows from the two rows above |
| Equivalence is robust to the 43 ambiguous cases | **High** | full harness re-run, 10 repeats |
| Encoding granularity is a general ceiling-setting choice | **Medium** | one dataset, one label, one annotation layer |

---

## 14. Third audit pass (revision 2.2, Sessions 28–29)

Two things were asked of this revision: run the architectural baselines that could change a verdict,
and replicate outside the cohort. Both were run under frozen protocols
(`PROTOCOL_ADDENDUM_S28.md`, `PROTOCOL_ADDENDUM_S29.md`) with their deviations recorded separately
(`PROTOCOL_DEVIATIONS_S28.md`, `PROTOCOL_DEVIATIONS_S29.md`). What follows is the audit view: what
each result can and cannot carry.

### 14.1 The architecture null is a *powered* null

`CEM7`, `C1MLP7`, `C1DIST7` and `C1HYB7` were fitted beside the Session-24 conditions on the same 50
folds, with the Session-24 training loop imported rather than re-implemented. Every declared contrast
is equivalent at 0.02–0.05, the smallest Holm-adjusted p is 0.13, and the design resolves **0.025**
(ResNet-50) and **0.018** (DermLIP) at 80% power — so "no architecture effect" is a measurement, not
an absence of one. Two design details make the null informative rather than decorative:

- `H-D0` (`CEM7 − C1S`) isolates the embedding layer from joint training: −0.0007 and +0.0010, both
  equivalent at 0.02. Without it, `H-D1` could not distinguish "CEM helps" from "joint training helps".
- The hybrid anchor (`C1HYB7 − BB` = +0.0007 on both encoders) shows that the black box is not
  artificially weak: giving the label head a direct path to the same 128-dim features recovers nothing,
  because the concepts already carry what the probe uses.

**Caveat the audit insists on.** `CEM7` is an adaptation to fixed features and 3-level concepts, with
no training-time interventions, and `C1MLP7`/`C1DIST7` are implemented from CBM-Suite's description
rather than its code. A negative result about *these* implementations is not a negative result about
all concept-embedding training recipes, and the paper says so in §11.11.

### 14.2 The gap-closure number is the substantive result

`OR7 − C1L` is +0.150 (R50) and +0.062 (DermLIP); the best concept-only architecture closes **3.2%**
and **10.3%** of it. Both are under the 25% threshold declared before execution, so §6.3's
attribution — the shortfall is upstream of the label head — survives the strongest available
architecture test. This is the one place where the new experiment could have overturned a claim and
did not.

### 14.3 The external cohort is a consistency check, and is labelled as one

PH² gives 200 cases and 40 melanomas. The measured detection floor for the mediation contrast is
0.034 AUROC. The audit's reading:

| Result | What it supports |
|---|---|
| `R5 − C1L5 = −0.0025 [−0.0119, +0.0065]` | the rule-form result travels; first out-of-cohort support for B4 |
| `C1L5 − BB = −0.0264 [−0.0524, −0.0052]` | scopes B1: a small, detectable cost exists out of cohort; inside the 0.05 margin but not zero |
| `OR5 − C1L5 = +0.0005 [−0.0478, +0.0522]` | scopes the §6.3 attribution: no true-concept gap when the encoding is coarse |
| census: 21 profiles / 93.50% ceiling | an out-of-cohort instance of the Session-27 encoding thesis |

**What the audit refuses.** It refuses "external validation" as a description: one cohort, one
device, five of seven concepts, a different annotation vocabulary, JPEG re-encoded images, and 40
positives. It also refuses the reverse move of treating PH²'s −0.026 as a refutation of the Derm7pt
equivalence — it is inside the declared margin and the cohort cannot resolve 0.02 either. The honest
formulation is the one in the manuscript: the equivalence verdict is cohort-scoped, the rule result
replicates, and the concept-prediction attribution is conditional on encoding granularity.

### 14.4 A reproducibility claim had to be corrected

Session 28's integrity gate failed, and the failure was diagnosed before any result was inspected.
The ResNet-50 Session-24 artifact is not bit-reproducible: Session 24's own code re-run gives max
|Δp| = 3.26e-4, and three thread counts give 3.19e-4 / 4.26e-4 / 3.20e-4, none matching the file, while
the DermLIP artifact reproduces to 2.3e-13. The cause is L-BFGS's gradient tolerance on an
ill-conditioned projection. Materiality: 5e-5 AUROC. This is registered as `S28-C1` and the
project's vocabulary changes from "bit-exact" to "reproducible to optimiser tolerance" for that arm.

**Why this is reported as a finding rather than patched away.** It is exactly the kind of claim
(audits love "bit-exact") that is easy to overstate, and it was overstated in revision 2.1.

### 14.5 What remains, after this pass

1. **A second fully checklist-annotated cohort does not exist to our knowledge.** PH² annotates five
   of seven concepts and cannot carry the powered claims. *Blocker: data.*
2. **A positive architectural result is absent.** All four architectures are equivalent; nothing here
   is a method contribution. *Blocker: novelty, not effort.*
3. **The 0.02 margin is still unresolved** (needs 1,774/688 cases). *Blocker: data size.*
4. **The OR7 6.5-point shortfall is still not decomposed** into optimisation, regularisation and head
   capacity. Architecture is now excluded as the explanation; the others are not separated.
5. **DermLIP licence** unresolved; PH² redistribution not permitted.
6. **PH² confounds cohort, encoding granularity and concept-set size.** The §6.10 interpretation is
   the most parsimonious reading, not an identified effect.

### 14.6 Confidence ledger

| Conclusion | Confidence | Basis |
|---|---|---|
| No architecture effect on this pool at 0.02–0.05 | **High** | powered null, 50 folds, two encoders, Holm |
| Label-head capacity does not explain the true-concept gap | **High** | ≤10% of the gap closed, pre-registered threshold |
| CEM buys label AUROC with worse per-concept accuracy | **High** | 0.578 vs 0.697 / 0.670 vs 0.767, same folds |
| Rule-head equivalence travels to PH² | **Medium-high** | same sign and magnitude, different cohort/vocabulary |
| A small mediation cost exists out of cohort | **Medium** | interval excludes zero but 40 positives and one cohort |
| Concept prediction binds only for fine encodings | **Medium** | coherent with S27, but cohort/encoding/size confounded |
| Equivalence verdict is cohort-scoped | **High** as a scope statement | direct measurement of the PH² contrast |
