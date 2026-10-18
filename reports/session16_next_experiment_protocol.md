# Session 16 → E3 — Domain-Pretrained Encoder Test: Preregistered Next-Experiment Protocol

**Status: preregistered, not executed.** Session 16 concluded (`reports/session16_concept_sufficiency_analysis.md`)
that the binding limit is the image-to-concept representation (H1 supported), bank composition is
ruled out at this test size (H3 unsupported), and the data-scale-vs-feature-scale question (H4) is
unresolved. E3 is the decisive experiment for H4/H6: does a **domain-pretrained skin-image encoder**,
plumbed through the **unchanged** concept/label pipeline, improve concept prediction on the corrected
split?

This protocol is frozen as of Session 16 (2026-10-17). Any change is logged as a deviation in the
E3 execution report. The E3 run uses a **new namespace** (`session17_*` / `experiments/session17_e3/`);
nothing in Session 16 is overwritten.

---

## 1. Frozen candidate shortlist and eligibility rule

Candidates, in frozen order (evaluated strictly in this order; the **first eligible candidate is
selected** and the others are not run):

1. `redlessone/DermLIP_ViT-B-16` — CLIP-style, trained on Derm1M (dermatology image–text corpus);
   license cc-by-nc-4.0; gated repository.
2. `redlessone/DermLIP_PanDerm-base-w-PubMed-256` — PanDerm-lineage ViT-B; gated repository.
3. `Digital-Dermatology/SkinMap` — 1024-d skin-specific encoder; ungated; ~16 GB VRAM to extract.
4. `Monday-Someday/vit-base-patch16-224-finetuned-ISIC-dermoscopy` — ISIC-finetuned ViT-B;
   apache-2.0; last-resort general fallback.

**Eligibility rule (eligibility-only, never outcome-based).** A candidate is eligible iff:

- its documented pretraining/training corpus does **not include Derm7pt** images (repo cards,
  papers, and Derm1M source lists must be consistent; the Derm1M source-list audit is a required
  execution step and its result is recorded verbatim);
- the license permits research use and the weights are publicly obtainable;
- the input pipeline can consume the released Derm7pt images without unavailable preprocessing.

**Skip-on-doubt:** if corpus overlap with Derm7pt cannot be positively excluded, the candidate is
skipped with the audit recorded. If no candidate is eligible, E3 is **`BLOCKED`** — the outcome is
"no eligible domain encoder could be evaluated without documented overlap", not a null result.

**Revision pinning.** At selection time (before any feature extraction), the exact Hub commit sha of
the selected model and of every downloaded file is recorded in the E3 hash ledger and cross-checked
in the execution report.

## 2. Conditions

| Condition | Encoder | Heads | Role |
|---|---|---|---|
| C0 | ResNet-50 (current) | shipped checkpoints, replayed | negative control / provenance |
| C1 | selected domain encoder | concept + label heads fitted under the unchanged S14-era pipeline | primary arm |
| C2 | ResNet-50 (current) | same fitting code path as C1, run afresh | harness control |

- Splits: corrected `primary_splits.csv` (374/80/80), never re-split.
- Fitting: train-only; hyperparameter selection on validation only, under the recorded S14
  conventions; the primary arm does **not** fine-tune the encoder (a fine-tune arm would require a
  new preregistration).
- Feature caches for C1/C2 are extracted once, sha-pinned, and reused; no test-driven iteration.

## 3. Primary endpoint and decision rule

**Primary:** mean per-concept level accuracy across the C3 bank (`pigment_network`,
`dots_and_globules`, `blue_whitish_veil`) on the corrected test split, paired C1 vs C2
(case-level percentile bootstrap, B=2000, seed 0, two-sided 95%).

Decision:

- **supported:** paired CI lower bound > 0 **and** point estimate >= +0.05 accuracy (the minimum
  meaningful effect at n=80, predeclared);
- **inconclusive:** CI includes 0;
- **unsupported:** paired CI upper bound < 0.

**Secondary (recorded regardless, same bootstrap conventions):** per-concept mean log-loss
(C3 bank and all seven if the all-seven head exists in this pipeline), downstream C3 label AUROC
under the recorded refit convention, and the all-seven oracle on the new features if annotations
permit. Secondary results cannot overturn the primary decision; they explain it.

## 4. Futility stop and single test read

- **Harness gate (validation, before test).** C2's per-concept quality on validation must be within
  the recorded shipped-arm validation behavior; gross non-equivalence aborts with a harness-invalid
  verdict before any test read.
- **Futility (validation only).** If C1 − C2 mean C3 concept accuracy on validation < +0.02, stop:
  report futility, leave the test split unread, and do not run further candidates.
- **Single test read.** The test split is scored exactly once, after validation-stage freeze; the
  ledger records that C0/C1/C2 predictions for test were produced after the freeze. Any subsequent
  analysis is replay of those artifacts.

## 5. Leakage and multiplicity safeguards

- Encoder selection is eligibility-only; the Derm1M/PanDerm/ISIC corpus audits are archived.
- No candidate's pretraining data is searched for Derm7pt images only after results are seen — the
  audit precedes extraction and is hashed.
- Each candidate gets at most one validation evaluation under the fused rule above; the first
  eligible passing candidate's test read consumes the split.
- All comparisons are paired on the same cases; the secondary family is labelled exploratory and no
  multiplicity-adjusted claim is made from it.

## 6. Costs and artifacts

- Extraction: 534 images through the selected encoder (one-time); worst case ~16 GB VRAM
  (SkinMap-class); DermLIP ViT-B is far lighter.
- E3 artifacts: a session-17 experiment directory (`experiments/session17_e3/`) carrying the hash
  ledger, feature caches, checkpoints, and the per-case predictions CSV, plus the session-17
  results JSON and execution report under `reports/`; all strict-JSON, hash-ledgered, and never
  overwritten.
- Session 16 counterfactual bookkeeping: the E3 outcome directly updates H1/H4/H6 in the project's
  verdict documents; no earlier artifact is rewritten.

## 7. Interpretation rules

- **supported:** the representation limit is at least partly a pretraining-domain limit → re-scope
  the concept-CBM narrative around representation choice; bank findings (H3) remain.
- **inconclusive:** the encoder is not the (whole) story at n=80; next lever is data scale (S18:
  annotation-count/learning-curve design) with the same conventions.
- **unsupported / futility:** the binding constraint persists under domain pretraining → escalate
  H4 (data scale and annotation granularity) and re-evaluate the concept-bottleneck framing
  accordingly.
- **blocked:** recorded as evidence-availability failure; the H4 question remains open.
