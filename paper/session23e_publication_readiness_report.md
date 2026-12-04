# Session 23E — Publication Readiness Report

Session: 23E (publication readiness and reproducibility gate) — 2026-10-19
Target: `paper/session23d_manuscript_corrected.md` (sha256 `256370377c…`) and the Session 23D corrected
package, audited read-only against the frozen evidence base.

## Decision

**Status: `NOT_READY_MULTIPLE_BLOCKERS`**

Two decisions are kept separate, as required:

| Decision | State | Clearing condition |
|----------|-------|--------------------|
| Manuscript submission | **Not cleared** | P0 actions A01–A04 (action register) |
| Public artifact release | **Blocked** (license gate UNRESOLVED) | A03 written clarification (or fallback removal) + A08, alongside P0 |

No new experiment is necessary for the claims as currently scoped. Nothing in this audit changed the
study's central negative result (every concept bottleneck trails the dataset's own seven-point score;
0.7391 vs 0.9443 on the corrected split).

## Gate A — Claim audit (`paper/session23e_claim_audit.json`)

- 50 claims audited: 42 `SUPPORTED`, 2 `SUPPORTED_WITH_QUALIFICATION` (C009, C033), 6
  `NOT_INDEPENDENTLY_VERIFIED` (C027, C029–C032, C035 — matching their recorded evidence status).
- 12 unresolved items: 6 `BLOCKED_PENDING_EVIDENCE`, 1 `NOT_APPLICABLE`, 1 `UNSUPPORTED` (U005),
  1 `SUPPORTED_WITH_QUALIFICATION` (U006), 1 `NOT_INDEPENDENTLY_VERIFIED` (U008), 2 `CONTRADICTED`
  (U009, U010).
- All claimed statistics were reconciled against frozen artifacts (checks E-01…E-18): H1/H2/H3/H4/H5,
  RQ1/RQ2, unfiltered pool, S-f folds, seed-level Wilcoxon, Session 16 ceilings, best-subset bound,
  agent sensitivity, validation freeze, mechanistic P2, Session 20 gate. All match the manuscript.
- Session 23D corrections verified in place (R1 corrected redundancy reading at lines 562–563; nine
  living documents; 29/223 only as pre-PD-06 historical; 34/10 prefix counts with 35/9 planning-era).
- New findings F-23E-01…05 (below); F-23E-05 is new and publication-relevant.

## Gate B — Reproducibility and integrity

- Entry state: HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78`, branch `main`, zero tracked
  modifications, 11 untracked Session 23B/23C/23D predecessors; origin exposes only `HEAD` and
  `refs/heads/main` at the same commit.
- All 17 preserved artifacts verified unchanged (16 hashes match the Session 23D ledger; the 23D ledger itself by entry-vs-exit prefix match 13f5670273, as a ledger cannot reference itself); config/manifest hashes
  (`configs/prospective_v2.json`, `configs/preregistration_v2.md`, `data/manifests/primary_splits.csv`,
  `data/manifests/split_summary.json`) match.
- Linear paths are bitwise reproducible; neural-condition nondeterminism is documented with gate
  (`reports/interventions_v2/reproducibility.json`). Validation-freeze discipline honored
  (`test_read: false`; MME 0.05).
- **F-23E-05:** the prospective-v2 intervention payload exists in two committed states that diverge on
  exactly the C1_nn condition — run 1 (`experiments/interventions_v2/manifest.json`,
  `reports/interventions_v2/faithfulness_v2.json`) gives C1_nn:displacement_matched significant
  (10/30 Holm-significant), run 2 (`reports/prospective_v2/interventions/faithfulness_v2.json` + CSV)
  gives it not significant (9/30). The H3 adjudication consumed run 1
  (`src/concept_cbm/adjudication.py:551`); the manuscript states 10; C009 cites the run-2 copy. The
  manuscript already discloses C1_nn run-to-run variation, but the count and source attribution must be
  reconciled (A05).
- Known deficits carried forward: 2 failing tests (788/2), no environment lock (open_clip 3.3.0
  required), sidecar-only corrections (nine living documents unedited).

## Gate C — Citation audit (`paper/session23e_citation_audit.json`)

- 11/14 references re-verified live on 2026-10-19 (DOI resolution, arXiv API, PMLR), all with title and
  first-author agreement — independently re-confirming the Session 23D same-day live retrieval.
- 3 remain unresolved: Oikarinen venue/year (ref 12; bounded arXiv probe returns nothing for a
  "medical imaging" characterization; candidate arXiv:2304.06129 observed but not adopted), BI-RADS
  (retired print atlas), ISIC 2018 (retired dataset arm).
- Nine in-text `[CITATION NEEDED]` markers remain (manuscript lines 9, 205, 232, 857, 895, 897, 899,
  906, 967). Two record-numbering schemes coexist (proposal vs manuscript); mapping recorded.
- MedCBR's claimed venue (CVPR 2026 Findings) confirmed via the arXiv comment field.

## Gate D — License and release gate (`paper/session23e_license_release_gate.md`)

- Status **UNRESOLVED**; the model card's three records (YAML `cc-by-nc-4.0`; body
  `cc-by-nc-nd-4.0`; gate CC BY-NC-ND 4.0 non-commercial academic research, with a
  "will not redistribute the weights" condition) are recorded verbatim.
- **F-23E-01:** tracked and pushed at HEAD are three DermLIP-derived feature `.npz` files and seven
  DermLIP model-repository files (`experiments/session17_e3/encoder/snapshot/`, including a copy of
  the gated model card). The C033 clause and Session 23C impact statement "redistributes neither
  weights nor derivatives / no artifact derived from the encoder weights is redistributed" are
  contradicted by the repository contents.
- **F-23E-02:** the weights themselves are untracked and ignored (`.gitignore:34`) but the
  598,516,980-byte blob `98e374d8…` remains in local-only history (branch `backup/pre-weight-purge`,
  commit `18b6fc1`), not on origin.
- **F-23E-03:** no root LICENSE; release checklist has no license handling (and stale counts).
- **F-23E-04:** anonymous GitHub visibility probes return 404 (API/web/raw) while authenticated
  `ls-remote` resolves; visibility unconfirmed.
- Six permission questions drafted for the authors; release decision matrix and reopening conditions
  recorded. No legal conclusion is made.

## Gate E — Publication decision

`NOT_READY_MULTIPLE_BLOCKERS`, driven by:

1. Citation blockers: ref 12 unresolved, retired sources undecided, nine markers open (A01).
2. License wording contradiction F-23E-01 vs manuscript/C033/23C text (A02).
3. Release path depends on author clarification (A03) and repository hygiene (A04: local-only blob,
   unconfirmed visibility).
4. Count/source inconsistency F-23E-05 (A05).
5. Living-document correction debt, 2 failing tests, no environment lock (A06/A07).

## Gate F — Minimum change set

See `paper/session23e_action_register.md`: P0 (A01–A04), P1 (A05–A08), P2 (A09–A11), P3 (A12).
Re-audit recommended after A05/A06.

## Evidence and verification statement

Session 23E was read-only: 0 tests executed, 0 experiments executed, 0 agent calls, 0 held-out label
reads, 0 figures generated, 0 git mutations, 0 existing files modified; 7 new files written
(5 `paper/`, 2 `reports/`). All deliverables passed `python3 -m json.tool` where applicable; entry and
exit HEAD are identical; hashes are recorded in `reports/session23e_hash_ledger.json`.

## Limitations

- The audit cannot decide which of the two C1_nn run states is correct; both are committed artifacts.
  Resolution requires an author decision (A05) or a permitted re-execution in a future session.
- License questions cannot be answered from the repository; they require the DermLIP authors or counsel.
- Repository visibility and remote state beyond the local probes were not independently confirmed.
- This report offers no legal interpretation.
