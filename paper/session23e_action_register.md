# Session 23E — Action Register (minimum change set before submission/release)

Session: 23E (publication readiness gate) — 2026-10-19
Status: **NOT_READY_MULTIPLE_BLOCKERS** — P0 items must close before manuscript submission; the
artifact release gate additionally requires A03/A08. No new experiment is necessary for the claims
as currently scoped; neither submission nor release is cleared at this time.

Basis: Gate A (claim audit: `paper/session23e_claim_audit.json`), Gate B (reproducibility), Gate C
(`paper/session23e_citation_audit.json`), Gate D (`paper/session23e_license_release_gate.md`); findings
F-23E-01…05; Session 23C findings F-23C-01…10; Session 23A corrections R1–R7.

## P0 — blockers (close before manuscript submission)

| ID | Action | Basis | Done when |
|----|--------|-------|-----------|
| A01 | Resolve reference 12 (Oikarinen venue/year) or remove the "medical imaging" characterization; decide retirement treatment for the retired sources (BI-RADS print atlas, ISIC 2018 dataset arm, manuscript refs 13/14); resolve the nine in-text `[CITATION NEEDED]` markers (manuscript lines 9, 205, 232, 857, 895, 897, 899, 906, 967) | C034; U008; F-23C-08/09/10; citation audit | Zero citation-needed markers; every reference has a verified exact identifier or an explicit retirement note |
| A02 | Qualify the license/redistribution wording: manuscript Section 12 sentence "…redistributes neither weights nor derivatives…" (lines 830–834), the C033 clause, and the Session 23C `license_audit` impact statement — all contradicted by tracked DermLIP-derived features and encoder-snapshot files at HEAD | F-23E-01; C033; license gate §3 | Wording matches the repository inventory and states release status UNRESOLVED |
| A03 | Obtain written clarification from the DermLIP authors (six questions, license gate §4) before any public artifact release or visibility change | F-23C-04; F-23E-01; license gate | Written answer recorded, or fallback of removing DermLIP-derived files from the release is executed |
| A04 | Repository hygiene and visibility: keep the repository non-public until A02/A03 close; confirm and record actual GitHub visibility; never push `backup/pre-weight-purge`; decide history hygiene for the local-only weights blob (`18b6fc1`, blob `98e374d8…`) | F-23E-02; F-23E-04; license gate §6 | Visibility recorded; branch unpushed; purge-or-retain decision recorded |

## P1 — required for a clean submission package

| ID | Action | Basis | Done when |
|----|--------|-------|-----------|
| A05 | Reconcile the C1_nn divergence: choose the canonical run for the manuscript (run 1 = `experiments/interventions_v2/manifest.json` + `reports/interventions_v2/faithfulness_v2.json` → 10/30; run 2 = `reports/prospective_v2/interventions/faithfulness_v2.json` + CSV → 9/30); fix C009 `source_artifacts` and figure/table plan T7 to cite the canonical copy; keep the C1_nn run-dependence disclosure and state 9-vs-10 explicitly | F-23E-05; C009; T7 (`paper/session23d_figure_table_plan.md:85`) | Manuscript count, C009 sources, and cited artifact agree; run dependence disclosed |
| A06 | Apply the Session 23A corrections R1–R7 **in place** to the nine living documents (currently sidecar-only); additionally correct the frozen RQ2 `coverage_disjunct_on_distinct_banks` clause that still reads "Both are below the full seven-concept bank's 0.1095" | U010; F-23C-02; R1; `reports/adjudication_v2/rq_verdicts.json` | Nine documents carry the corrected clauses; superseded wording scan returns zero |
| A07 | Fix the two failing tests (pinned `EXPECTED_HEAD` in `scripts/session18_consolidation_verify.py:41`; Session-20 footprint test) and add an environment lock including `open_clip==3.3.0`; record the known neural nondeterminism bounds (`reports/interventions_v2/reproducibility.json` gate) | U009; C032 | Test suite green under the locked environment; nondeterminism statement retained |
| A08 | Release packaging: choose and add a root `LICENSE` for the study code (or an explicit "no license granted" notice); add a license-handling step and the corrected counts to `reports/release_checklist.md` (R5); render figures F6–F10 | F-23E-03; R5 | License present/decided; checklist updated; figure assets rendered |

## P2 — provenance and hygiene

| ID | Action | Basis | Done when |
|----|--------|-------|-----------|
| A09 | Annotate each intervention artifact copy with its run provenance (timestamp, seed/config, head commit) and cross-link run 1 vs run 2 | F-23E-05 | Provenance block in both copies or in the ledger |
| A10 | Define and document the policy for model-derived files (ignored weights, tracked derived features) in the release notes and `.gitignore` comments | F-23E-01/02; license gate | Policy documented |
| A11 | Optional strengthening (not required for current claims): full C1_nn run-level variance documentation; optionally a larger-split equivalence test for H4 | H4 `no_equivalence_claim`; F-23E-05 | Either documented as future work or executed |

## P3 — future work (declared, not blocking)

| ID | Action | Basis |
|----|--------|-------|
| A12 | Systematic novelty scan (U007); human/expert audit procedure for the H5 manual clause (U002); full 127-subset enumeration (U011); second encoder arm and data-scale test (U006); image-level faithfulness/saliency audit (U012) | C046; U002/U006/U007/U011/U012 |

## Closing conditions

- Manuscript submission is cleared when **A01–A04** close (P0).
- A public artifact release is cleared only when **A03** answers (or the fallback removal is executed)
  and **A08** closes, alongside P0.
- Re-audit (Session 23F class) is recommended after A05/A06 to confirm status consistency across the
  manuscript, matrix, figure plan, and released artifacts.
