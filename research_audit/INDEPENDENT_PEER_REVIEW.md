# Independent Peer Review (simulated, adversarial) — Concept-CBM Guidelines

**Date:** 2026-12-05 · Simulated reviewers are deliberately sceptical; no strawmen.
Severity: **Critical** = blocks submission/acceptance as framed · **Major** = requires
fix or major reframing · **Minor** = fix in revision. Each criticism states evidence,
whether it can be resolved, and what this cycle (audit + Session 30 + companion docs)
actually did. Unresolvable items are marked **unresolved**, not argued away.

## Reviewer 1 — Scientific novelty

**R1.1 (Critical) Everything load-bearing is prior art.**
CBMs (Koh 2020), CEM (2022), leakage theory (Mahinpei 2021; Havasi 2022), post-hoc and
label-free LLM concept generation (Yuksekgonul 2023; Oikarinen 2023), agent-adjusted banks
(Jiang 2025; Feng 2025), Derm7pt + checklist prediction (Kawahara 2019; Argenziano 1998).
*Evidence:* Literature Matrix rows 1–11. *Resolvable?* Only by reframing — no new framing
creates novelty where none exists. *Action taken:* all novelty claims withdrawn;
contribution re-scoped to measurement (folding/encoding/estimand sensitivity). **Resolved
by reframing; the underlying novelty gap is permanent.**

**R1.2 (Major) Session 28 "remedy controls" replicate published families.**
CEM7 ≈row 2; nonlinear/distilled heads ≈ CBM-Suite (Tapli 2026, row 9) — including the
same negative result (gap unclosed). *Resolvable?* Yes, rhetorically: present S28 as a
confirmatory replication on Derm7pt, which is itself informative (remedies validated on
CUB/ImageNet-style benchmarks do not transfer here). *Action:* manuscript revision frames
it exactly so. **Resolved.**

**R1.3 (Major) "Guideline-conditioned agent curation" as a contribution is anticipated
and, here, unidentifiable.** Jiang et al. (ACL 2025) publish agent-based bank adjustment;
Feng et al. (NeurIPS 2025) publish Bayesian LLM concept search. Independently, this
project's arms converge to identical banks (H2 not identifiable, notebook §15/§23).
*Resolvable?* Only with the RQ4′ experiment (divergent banks by design). *Action:*
claim demoted to future work with a concrete design; title/abstract language corrected in
`MANUSCRIPT_REVISION.md`. **Unresolved scientifically; resolved as a matter of honest
claiming.**

**R1.4 (Major) A single-dataset sensitivity study is incremental.**
*Resolvable?* Partially — S30's folding effect changes the strength of an equivalence
claim others cite, and the estimand-sensitivity point generalises. *Action:* gap statement
narrowed accordingly; venue expectations lowered (specialist journal). **Partially resolved.**

## Reviewer 2 — Methodology and statistics

**R2.1 (Critical) H1 was untestable as designed** (0.02 margin < 0.064 measured noise
floor on n=80; notebook §8). *Action:* already self-corrected pre-audit (descriptive
reporting, then S24 powered design). *Residual:* the original confirmatory claim is dead
and must not be revived in prose. **Resolved by design replacement.**

**R2.2 (Critical) H2/RQ2 unidentifiable — three factors co-vary and arms converge**
(prospective C2 bank empty; X1≡C3; notebook §15). *Resolvable?* Not with existing
artifacts. *Action:* preserved as `not_identifiable` throughout; RQ4′ design proposed.
**Unresolved.**

**R2.3 (Major) Estimand shopping risk in repeated CV.** S30 shows per-repeat and
pooled-OOF contrasts can differ by ~0.03 AUROC for the same comparison. A motivated
author could pick whichever supports their claim. *Action:* S30 preregistered the
per-repeat estimand as primary **before** execution and reports both with the discrepancy
explained (repeat-averaging is an ensemble). **Resolved procedurally; the general warning
stands for the field.**

**R2.4 (Major) Grouped folds are partially class-disjoint** because prefix is a diagnosis
code (S26). The random−grouped difference therefore cannot be read as pure leakage.
*Action:* S30 preregistration declared this before running; results are labelled
"folding-scheme effect" everywhere. **Resolved by interpretation discipline; the confound
itself is unresolvable on Derm7pt.**

**R2.5 (Major) No patient identifiers** — case-level independence is assumed, never
verifiable. *Resolvable?* No (dataset limitation). *Action:* stated as a hard limitation;
no patient-level language used. **Unresolved.**

**R2.6 (Major) AUROC equivalence masks miscalibration** (S24 soft-CBM slope 2.608 on R50).
*Resolvable?* Yes — calibration reporting from saved OOF predictions (S30 v2 OOFs make
this computable without refitting). *Action:* specified as revision work item;
S30 log-losses already reported per condition. **Partially resolved.**

**R2.7 (Critical for the showcase run) Agent provenance failure.** The consolidated
notebook execution logged `ollama: model not pulled` → `invalid_fallback`: §4's banks are
the seed bank, not agent output. Any sentence citing that run as evidence about LLM
curation is false. *Resolvable?* Yes — rerun with a pulled, pinned model and logged calls
(RQ4′), or restrict agent claims to the prospective-v2 cached-call record with its own
audit. *Action this cycle:* disclosed prominently (Audit weakness 5, Defence Q5);
manuscript revision forbids citing §4 as an agent run. **Unresolved experimentally.**

**R2.8 (Major) Displayed explanations are orientation-fragile.** Shipped ranking
(post-masking change) is opposite-by-construction to removal attribution (S25, notebook
§20); the mission-reported displayed-vs-mechanical top-1 agreement of 0.025 could not be
re-verified from local outputs (remote `rank_agreement.csv` needed). *Action:* orientation
correction documented; agreement figure flagged Low-confidence pending remote check.
**Partially resolved.**

## Reviewer 3 — Reproducibility and practical significance

**R3.1 (Major) DermLIP features are licence-restricted** (research-use-only, embedded in
`dermlip_pool534_*.npz`). Headline encoder comparisons cannot be redistributed/reproduced
by readers. *Action:* R50-primary reframing recommended; DermLIP → sensitivity analysis.
**Partially resolved (framing); licence itself unresolved.**

**R3.2 (Major, local-state artefact) The slimmed notebook cannot re-execute §§1–26**
(`src/` and report artifacts were deleted at the user's instruction before this mission;
only embedded outputs + new §27 run). *Action:* disclosed in notebook §28 and Final
Assessment; the remote full repo remains the executable record. **Unresolved locally by
design constraint; resolved on the remote.**

**R3.3 (Minor) PH² mirror provenance** (official source 404; JPEG re-encoded mirror;
S29 deviations D1–D3). *Action:* already documented in S29; consistency-only claim kept.
**Resolved by documentation.**

**R3.4 (Major) Frozen-feature scope.** All conclusions concern linear heads on frozen
encoders, not end-to-end CBM training. *Action:* scope stated in revision; no end-to-end
claims made. **Resolved by scoping.**

**R3.5 (Minor) 3B agent generalisability.** Even a successful rerun with Qwen2.5-3B would
not generalise to frontier agents. *Action:* RQ4′ design pins model/version and treats
agent scale as a factor to vary, not assume. **Partially resolved.**

## Summary of unresolved items a real reviewer would still raise

1. H2 guideline effect — unidentified; needs RQ4′ execution. **(Critical, open)**
2. Patient-level independence — impossible on Derm7pt. **(Major, open)**
3. Executed-agent provenance for any agent claim — needs a clean rerun. **(Critical, open)**
4. DermLIP licence — framing mitigated, licence stands. **(Major, open)**
5. Human validation of banks/explanations — absent and not fabricatable internally. **(Major, open)**

Everything else above is either resolved by Session 30, resolved by reframing, or scoped
honestly. A submission that carries items 1–5 as stated limitations (not buried) is
reviewable; one that hides them is not.
