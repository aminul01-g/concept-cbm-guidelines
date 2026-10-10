# Novelty Search Record

**Status:** **NOT COMPLETED.** Protocol recorded; results pending.
**Required by:** Sec. 1.3, Sec. 3.6, Sec. 11.3 of the final proposal.
**Blocking:** the novelty claim in Sec. 1.3 and contribution 1 in Sec. 4.

> **Why this file is empty.** The novelty search requires reading papers that must be located
> and verified by a human researcher. No citation has been added to this repository by an
> automated process, because a fabricated or unverified citation in a novelty claim would
> corrupt exactly the claim this document exists to support. Sec. 1.3 already states the gap
> is "provisional until verified"; this file keeps that honesty intact.

---

## 1. Search protocol (to be executed)

Record for each query: database, date, exact query string, and result count.

### 1.1 Databases

| Database | Access | Notes |
|---|---|---|
| Google Scholar | web | supports citation-graph traversal |
| PubMed | web | biomedical; use MeSH where useful |
| arXiv | web | cs.CV, cs.LG, eess.IV |
| CVPR / ICCV / ECCV proceedings | web | open access |
| MICCAI proceedings (Springer LNCS) | institutional access likely required | |
| MIDL proceedings (PMLR) | web | open access |
| Medical Image Analysis / IEEE JBHI / Radiology: AI | institutional access likely required | |

### 1.2 Queries

| # | Query string | Database | Date | Results | Notes |
|---|---|---|---|---|---|
| Q1 | `concept bottleneck` AND `LLM agent` AND medical imaging | | | | |
| Q2 | `guideline-grounded` AND concept generation | | | | |
| Q3 | `BI-RADS` AND concept bottleneck AND explainability | | | | |
| Q4 | `seven-point checklist` AND concept learning | | | | |
| Q5 | `concept editing` OR `concept pruning` AND faithfulness | | | | |
| Q6 | `ground-truth concept intervention` AND medical imaging | | | | |
| Q7 | `concept bottleneck` AND dermoscopy | | | | |
| Q8 | `concept bottleneck` AND breast ultrasound | | | | |
| Q9 | citation-forward from Koh et al. 2020, filtered to intervention evaluation | | | | |
| Q10 | citation-backward from the closest medical concept model found | | | | |

### 1.3 Inclusion criteria

A paper is a **closest work** if it touches at least two of the three gap components:

- **(a)** guideline-constrained LLM-agent editing of a concept bank,
- **(b)** explicit logging and validation of each edit,
- **(c)** intervention-based auditing of whether concepts control predictions, with a matched
  random control.

A paper touching all three would invalidate contribution 1 and force a narrowing per Sec. 1.3.

---

## 2. Closest-work register (to be completed)

Read the **full text** of each candidate. Do not infer capability from a title or abstract
(Sec. 3.3).

| # | Citation | Venue / year | (a) agent edits | (b) edit log | (c) random control | What it does NOT do | Relevance |
|---|---|---|---|---|---|---|---|
| 1 | ConceptCLIP — **citation unverified** | | | | | | |
| 2 | MedCBR — **citation unverified** | | | | | | |
| 3 | CBVLM — **citation unverified** | | | | | | |
| 4 | | | | | | | |

---

## 3. Overlap matrix (to be completed)

| Proposed contribution (Sec. 4) | Closest work | Overlap | Action |
|---|---|---|---|
| 1. Guideline-grounded concept curation | | | |
| 2. Auditable agent editing | | | |
| 3. Intervention-based faithfulness evaluation | | | |
| 4. Traceable explanations | | | |
| 5. Reproducible evaluation | | | |

---

## 4. Outcome (to be completed)

- [ ] No overlapping work found → state the contribution at full strength.
- [ ] Partial overlap → narrow to the unaddressed component and record the narrowing here,
      as Sec. 1.3 requires.
- [ ] Full overlap → withdraw the novelty claim. The empirical study still stands as a
      negative-result measurement, which Sec. 8 explicitly permits.

Record the final decision and its date below.

**Decision:** _pending_
**Date:** _pending_

---

## 5. Reference verification status

The proposal's reference list contains 12 entries, all marked unverified. **None has been
verified in this repository.** Items 1–8 are standard works whose exact bibliographic details
must be confirmed against the publisher record; items 9–11 name papers whose titles, authors
and venues are not yet established; item 12 is by definition the output of this search.

See also `IMPLEMENTATION_PLAN.md` Sec. 7, which records that no citation has been generated
by this work.
