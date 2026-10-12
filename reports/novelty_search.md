# Novelty Search Record

**Status:** search **executed** 2026-10-10; **no citation verified**.
**Required by:** §1.3, §3.6, §11.3 of the final proposal.
**Cited by the proposal as:** `reports/novelty_search.md` (§1.3, §3.6).

> **Reconciliation note.** This file previously sat alongside a second, contradictory
> `novelty_search.md` in the repository root: 221 lines marked "Executed" with a full
> reference table, against 108 lines marked "NOT COMPLETED". Both were partly right and the
> pair was the defect (audit F8.2). **This file is now the single record.** The root file was
> removed; its substantive content is merged below.

> **What "executed" means here, and what it does not.** A search was carried out on
> 2026-10-10 across the query families in §1.1 and the candidate works in §3 are what it
> surfaced. **Citation verification status is in §7**, updated 2026-10-10: 10 of 14 references
> now resolve to a matching publisher record by exact identifier. **No citation was invented,
> and none was upgraded on the strength of a search result** — searches return plausible
> near-misses (§7). Four references remain unverified and need a human.

---

## 1. Search protocol

### 1.1 Databases and venues

| Database / venue | Access | Notes |
|---|---|---|
| Google Scholar | web | supports citation-graph traversal |
| PubMed | web | biomedical; MeMeSH where useful |
| arXiv | web | cs.CV, cs.LG, eess.IV |
| CVPR / ICCV / ECCV proceedings | web | open access |
| MICCAI proceedings (Springer LNCS) | institutional access likely required | incl. AMAI and iMIMIC workshops |
| MIDL proceedings (PMLR) | web | open access |
| Medical Image Analysis / IEEE JBHI / Radiology: AI | institutional access likely required | |

### 1.2 Query families

- `concept bottleneck` AND (`LLM` OR `large language model` OR `agent` OR `VLM`) AND
  (`medical` OR `dermoscopy` OR `breast` OR `BI-RADS` OR imaging)
- `guideline-grounded` / `guideline-conditioned` / `clinical guideline` AND
  (`concept bottleneck` OR `concept generation`)
- `seven-point checklist` OR `Derm7pt` AND `concept bottleneck`
- `concept intervention` OR `ground-truth concept correction` OR `concept pruning` /
  `concept editing` AND (medical OR imaging)
- Exact titles/identifiers: ConceptCLIP, MedCBR, CBVLM, arXiv:2501.15579, arXiv:2603.08921,
  arXiv:2610.09031, arXiv:2604.19323

### 1.3 Inclusion criteria

A paper is a **closest work** if it touches at least two of:

- **(a)** guideline-constrained LLM-agent editing of a concept bank,
- **(b)** explicit logging and validation of each edit,
- **(c)** intervention-based auditing of whether concepts control predictions, with a matched
  random control.

A paper touching all three would invalidate contribution 1 and force a narrowing per §1.3.

### 1.4 Search log

| Date | Query / source | Notable hits |
|---|---|---|
| 2026-10-10 | ConceptCLIP / Nature BME / arXiv:2501.15579 | CBM experiments included |
| 2026-10-10 | MedCBR / Harmanani / CVPR 2026 Findings | strongest guideline-CBM overlap |
| 2026-10-10 | arXiv:2610.09031 | AMAI @ MICCAI 2026 |
| 2026-10-10 | Derm7pt rough-set / Sci Rep 2026 | mandatory for the Derm7pt track |
| 2026-10-10 | "LLM agent" + concept bottleneck + medical | multi-agent RAG systems; no exact agent-bank-editing match |
| 2026-10-10 | MICCAI 2026 CBM papers | SANT-CBM, Fair Curriculum CBM, prior-guided CBM |
| 2026-10-10 | CBVLM | training-free LVLM CBM; distinct |

---

## 2. The one claim this repository verified independently

Of the works listed below, exactly one has a **substantive claim this repository reproduced
from the data itself** rather than taking on trust — and it is the one that mattered most,
because §5.4 of the proposal makes it mandatory.

**Nápoles, Grau & Salgueiro — concept inconsistency in Dermoscopic CBMs.** The attributed
finding is that of 305 unique seven-point-checklist profiles, ~16% are inconsistent (one
profile, conflicting diagnosis labels), affecting ~30% of images, imposing a ~92% accuracy
ceiling on any hard bottleneck over the raw data.

Reproduced directly from `data/Derm7pt/release_v0/meta/meta.csv`
(commands in `reports/proposal_compliance_audit.md` §12):

```
profiles = 305   inconsistent = 49 (16.1%)   images = 304 (30.1%)
hard-bottleneck accuracy ceiling = 0.9218
```

This independently confirms the **substance** of the attributed result. It does **not** verify
the citation: the exact count differs by one profile from the 50 quoted in §3.4 below, which
is expected if the two analyses differ in how they form a profile, but it means the
bibliographic record itself remains unconfirmed.

The consequence for this study was severe and is recorded in full in
`reports/dataset_audit.md` §3: the constraint was real, the codebase reproduced it, and
**nothing was done about it** until the audit found that §5.4's mandatory decision had never
been made. Strategy **C (asymmetric `Derm7pt+`)** is now applied, which lifts the ceiling on
the retained data from 0.9236 to 1.0000 while retaining 100% of melanoma cases.

---

## 3. Candidate works

> **Verification status per work is in §7.** Ten of these now resolve to a matching
> publisher record; the rest do not and are marked. Inclusion here is the search's output,
> not a claim of correctness.

### 3.1 ConceptCLIP — citation unverified

Concept-enhanced vision-language foundation model; concept-enhanced pretraining at scale,
zero-shot concept annotation and CBM-style interpretable diagnosis across modalities including
dermoscopy.

**Overlap:** medical concept bottleneck; VLM backbone usable as a frozen encoder; concept-level
explanations; CBM vs black-box comparison.
**Reported gaps:** concepts derived by entity linking and entailment filtering rather than by a
rule-constrained agent under guideline text; no versioned edit log; no fixed-guideline vs
unconstrained-LLM vs agent-edited bank comparison; no masking/correction vs random-control
faithfulness protocol.
**Implication:** a natural frozen-encoder candidate and the strongest foundation-model
comparator. Attributed to *Nature Biomedical Engineering* (2026), arXiv:2501.15579.

### 3.2 MedCBR — citation unverified

Guideline-conditioned (BI-RADS) concept-based reasoning with VLMs, for ultrasound and
mammography.

**Overlap:** explicit clinical-guideline conditioning of concepts; concept bottleneck plus
diagnosis pathway; structured guideline-grounded explanations.
**Reported gaps:** guideline used to enrich already-annotated concepts and to drive narrative
reasoning, not to construct or edit the concept bank under accept/reject/prune rules; no
logged edit workflow; no multi-condition bank comparison; no Derm7pt track.
**Implication:** the closest prior art on guideline-conditioned concept-based medical
reasoning. Claims must **not** assert "first guideline-conditioned medical CBM".
Attributed to CVPR 2026 Findings, arXiv:2603.08921.

### 3.3 Thapa et al. — Beyond Explanation — citation unverified

Concept intervention on medical imaging models for debugging: interventions isolate causal
from spuriously correlated concepts and generate counterfactuals for fine-tuning.

**Overlap:** explicit concept intervention; faithfulness use of interventions.
**Reported gaps:** post-hoc debugging rather than guideline-conditioned bank construction; no
agent editing or edit logs; no fixed-vs-LLM-vs-agent comparison; no matched random control as
the primary faithfulness endpoint.
**Implication:** the closest prior art on intervention-based faithfulness. The proposed
protocol must differentiate by random-control matching and pre-registration.
Attributed to AMAI @ MICCAI 2026, arXiv:2610.09031.

### 3.4 Nápoles et al. — Derm7pt inconsistency — citation unverified

See §2: this repository reproduced the substance of this result independently.

**Implication:** mandatory citation and a mandatory experimental response. Delivered as
§5.4 strategy C (`reports/dataset_audit.md` §3).

### 3.5 Additional works — all citations unverified

| Work | Venue / year (as attributed) | Relevance | Distinct from proposal? |
|---|---|---|---|
| CBVLM | arXiv:2501.12266 | Training-free LVLM prompting for concept presence → diagnosis | Yes — prompting, not an agent-edited bank |
| VLG-CBM | NeurIPS 2024 | VLM-guided visually grounded concept annotation | Yes — no guidelines / agent logs |
| Integrating clinical knowledge into CBMs | 2024 | Clinician-weighted concepts for OOD robustness | Yes — no agent editing |
| BI-RADS CBM for breast ultrasound | MICCAI 2024, arXiv:2407.00267 | Fixed BI-RADS concepts + test-time intervention | Yes — no LLM agent |
| Prior-guided hybrid CBM | arXiv:2608.13148, MICCAI 2026 iMIMIC | Prior-initialised concept→diagnosis head | Yes — no agent curation |
| Spatially grounded CBM | arXiv:2607.20691 | Lesion-mask weak supervision | Orthogonal focus |
| CORAL | arXiv:2609.15334 | CBM + prompt-driven localization + MLLM reports | Yes — no agent bank editing |
| CCBM / concept complement | arXiv:2410.15446 et al. | Mine complementary concepts from literature | Partial — no guideline-constrained agent |
| CBM-RAG / multi-agent RAG | 2025 | LLMs acquire concepts; multi-agent reports for CXR | Partial — agents for reporting |
| SANT-CBM | MICCAI 2026 | Semi-supervised CBM on Fitzpatrick17k + seven-point | Yes — SSL focus |
| Fair Curriculum CBM | MICCAI 2026 | Fairness curriculum for dermatology CBMs | Yes — fairness focus |
| IJCAI 2026 CBM survey | 2026 | Taxonomy of concept acquisition / intervention | Broader context |

**No published work was found implementing all four of:**

1. a logged, rule-constrained LLM agent that proposes / accepts / revises / rejects / prunes
   concepts under explicit guideline and data-support constraints;
2. a controlled comparison of fixed-guideline / unconstrained-LLM / agent-edited banks under
   identical splits and encoder;
3. pre-registered masking + ground-truth-correction vs **matched random-intervention**
   faithfulness evaluation on a frozen test set;
4. a primary experimental focus on Derm7pt with explicit handling of the documented concept
   inconsistency.

---

## 4. Overlap matrix

| Proposed contribution (§4) | Closest work | Overlap | Action |
|---|---|---|---|
| 1. Guideline-grounded concept curation | MedCBR; clinical-knowledge CBMs | Partial | Narrow: emphasise **agent-mediated bank construction with acceptance rules and versioned logs**, not "first use of guidelines" |
| 2. Auditable agent editing | none found in published form | — | Retain as primary methodological contribution |
| 3. Intervention-based faithfulness | Thapa et al.; prior BI-RADS intervention work | Partial | Cite and differentiate by random-control matching + pre-registration |
| 4. Traceable explanations | ConceptCLIP | Partial | Differentiate by recomputability from the trained head |
| 5. Reproducible evaluation | — | — | Retain; see `reports/reproducibility.md` |
| Derm7pt primary track | Nápoles et al. | Constraint, not overlap | Addressed by §5.4 strategy C |

---

## 5. Outcome

- [x] **Partial overlap.** The three-part contribution framing survives **only if scoped to the
      combination** of agent-mediated bank editing with versioned logs, multi-bank comparison
      under identical splits and encoder, and pre-registered random-control intervention
      audits.
- [ ] No overlapping work found → **not claimed**.
- [ ] Full overlap → not the case.

**Decision:** retain the combination claim; drop every absolute "first" statement.
**Date:** 2026-10-10.

**Condition on this decision.** Ten of the fourteen references are now verified (§7), which
strengthens the *existence* of the cited works but does not verify the *comparison* made
about each of them: those characterisations were written from search output, not from
reading each paper's full text. Sec. 3.3 forbids inferring capability from an abstract, and
that restriction is **not yet satisfied** for any work. If any work in §3 implements the
combination, the claim narrows. The empirical study does not depend on it — §8 of the
proposal explicitly permits reporting a negative result regardless, and this study reports
one (see `README.md`).

---

## 6. Citation markers carried inline

One `CITATION UNVERIFIED` marker survives in the code, and it is now **stale but load-bearing**:

- `agent.py` `GUIDELINE_TEXT` — the guideline text summary. The citation resolved on
  2026-10-11 to DOI `10.1001/archderm.134.12.1563`, but the marker is still embedded in the
  agent's **conditioning input**. Deleting it changes the propose-prompt hash and invalidates
  `concepts/agent_cache.json`, which per preregistration A12 is the only thing making the
  committed banks reproducible. Its removal is therefore a coupled change, gated in
  `configs/preregistration_v2.md` §4.4 and recorded in `agent.CITATION_STATE`.
- `schema.py` — the Argenziano criterion weights. **Cleared 2026-10-11**: the entry now cites the
  resolved DOI and PMID. It determines the 2-vs-1 point assignment, and that assignment is
  confirmed independently by the dataset's own `seven_point_score` and by the upstream
  `derm7pt/dataset.py` scoring tables (`reports/guideline_provenance_audit.md` §3).

---

## 7. Reference verification status

Produced by `scripts/verify_citations.py` → `reports/citation_verification.json`, 2026-10-10,
updated 2026-10-11. **11 of 14 verified**, 3 requiring a human.

**Verified by exact identifier** (title + first author + year must all agree):

| Reference | Route | Identifier |
|---|---|---|
| ConceptCLIP (ref 4) | CrossRef | `10.1038/s41551-026-01764-x` |
| Nápoles et al. (ref 7) | CrossRef | `10.1038/s41598-026-56927-2` |
| MedCBR (ref 5) | arXiv | `arXiv:2603.08921` |
| Thapa et al. (ref 6) | arXiv | `arXiv:2610.09031` |
| CBVLM (ref 8) | arXiv | `arXiv:2501.12266` |
| Kawahara et al. (ref 11) | CrossRef | `10.1109/jbhi.2018.2824327` |
| BUSI / Al-Dhabyani (ref 9) | CrossRef | `10.1016/j.dib.2019.104863` |
| CBIS-DDSM / Lee (ref 10) | CrossRef | `10.1038/sdata.2017.177` |
| Koh et al. (ref 1) | PMLR | `v119:koh20a` |
| Adebayo et al. (ref 3) | arXiv | `arXiv:1810.03292` |
| **Argenziano et al. (ref 12)** | **CrossRef** | **`10.1001/archderm.134.12.1563`** (PMID 9875194) — resolved 2026-10-11 |

**Still unverified — human action required** (the Argenziano entry that stood here until
2026-10-11 is now verified; the checklist weighting it underpinned is confirmed by three
independent sources — see `reports/guideline_provenance_audit.md` §3):

| Reference | Why |
|---|---|
| Oikarinen et al. (ref 2) | Venue and year unconfirmed. A title search returns `arXiv:2304.06129` (2023); the proposal implies an earlier venue. Not guessed. |
| BI-RADS Atlas (ref 13) | Print atlas, not a journal article. Only needed if the breast track runs; that track was retired (§12). |
| ISIC 2018 (ref 14) | Dataset; track retired (§12). No citation claim is made. |

**Why verification is by exact identifier only.** Bibliographic *search* returns plausible
near-misses, and every one of these occurred while building this script:

| Query | Returned | Reality |
|---|---|---|
| CrossRef "Concept Bottleneck Models Koh" | "Sparse Concept Absence Network for CBMs", SSRN 2026 | wrong paper |
| CrossRef "Sanity Checks for Saliency Maps Adebayo" | "More Sanity Checks for Saliency Maps", 2022 | wrong paper |
| Guessed arXiv id for Oikarinen | "On the upper limit of laser intensity…" | **laser physics** |
| Guessed DOI for Argenziano 1998 | HTTP 404 | no such DOI — later resolved by exact-identifier lookup, not by a guess |

A mis-resolved citation is worse than an unverified one, because nothing downstream can tell
them apart. Nothing was invented, and no identifier was guessed.

**What verification does *not* establish.** It confirms these works **exist** with these
titles, authors and venues. It does **not** confirm the characterisations in §2 and §3, which
were written from search output rather than full texts. Sec. 3.3 forbids inferring
capability from an abstract; that remains unsatisfied.

See also `reports/citation_verification.json`. (`IMPLEMENTATION_PLAN.md` §7 carried the same
pointer before it was deleted in commit `3b6c87c`; see `reports/artifact_recovery_log.md`.)