# Session 23C independent audit — manuscript draft, claim-evidence matrix, and frozen evidence base

**Status of this document:** audit record (read-only session). It does not certify the manuscript as
submission-ready, and it is not an independent execution verification.
**Audit created:** 2026-10-19. **Audit type:** read-only verification; no existing file modified, no git
mutation, no test-suite execution, no experiments, no held-out test-label access; exactly five new files
were created (the Session 23C deliverable set).
**Companion files:** `paper/session23c_claim_audit.json` (machine-readable results),
`paper/session23c_publication_blockers.md`, `reports/session23c_execution_report.md`,
`reports/session23c_hash_ledger.json`.

---

## 1. Entry state and repository integrity

| Item | Expected | Actual | Assessment |
|---|---|---|---|
| Branch | main | main | match |
| HEAD | `54f2a254b2a779192dee8e50b5dc1182698e9f31` (Session 23B handoff) | `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` | one commit ahead (see F-23C-09) |
| Worktree | clean | clean (`git status --porcelain` empty) | match |
| 23B artifact hashes | as in `reports/session23b_hash_ledger.json` | re-hashed in 23C; all five match byte-for-byte | match |
| Existing untracked files | none beyond recorded sidecars | none unexpected | match |

The extra commit `3eefeed` ("gathering the evidence", 2026-10-18 22:33:56 +0600, parent `54f2a254`, 18
files, 4115 insertions) committed the Session 23A sidecar files and the Session 23B manuscript package
and modified four scripts (`build_adjudication.py`, `render_experiment_report.py`,
`run_grouped_sensitivity.py`, `run_intervention_audit.py`). Because every Session 23B artifact hash
recorded in the 23B ledger still matches, the audit targets are byte-identical to what Session 23B
delivered; the delta is the commit itself, which has one consequential effect noted in §7 (the two
deferred test failures become reproducible findings rather than untracked-file accidents).

---

## 2. Method

1. Entry-state capture (HEAD, branch, clean tree) and re-hash of the five Session 23B artifacts against
   the 23B ledger.
2. Read-only re-verification of manuscript numbers against frozen artifacts: `session17_e3_results.json`
   (E3), `session21_faithfulness_results.json` (P1/S1/S2/S3), `explanation_trace_audit.json` (trace),
   `faithfulness_v2.json` (H3/H4 condition blocks), `h2_analysis.json` (redundancy), `comparisons.json`
   and the adjudication verdicts, `session23a_sensitivity_grouped_aligned.json` (S-f alignment),
   `unfiltered.json` (S-g), the split manifests and dataset-audit records, and the agent-provenance
   records.
3. Read-only recomputation of accounting: official splits (1,011 rows), pool deltas across PD-04/PD-06,
   case-identity sets for 534/609/374/80/55/30 statuses, and the 34-prefix recomputation from
   `data/manifests/primary_splits.csv`.
4. Citation record review (11/14 verified, 3 unverified, 2 characterization defects) plus a separated
   external re-verification attempt for the three unresolved entries (§5).
5. Systematic cross-check of `session23b_claim_evidence_matrix.json` (C001–C050, U001–U012),
   `session23b_unresolved_items.md`, and the manuscript draft for internal consistency.

Everything that could not be checked without executing code (tests, encoders, experiments) is recorded
as *reported-not-reverified* rather than as verified.

---

## 3. Findings (new in 23C)

Severity: high = blocks a release decision; medium = blocks document consistency; low = wording/path;
info = context record.

- **F-23C-01 (medium) — C028 carries planning-era prefix counts (35/9) labelled verified.**
  Read-only recomputation from the executed 534-case manifest gives **34 distinct prefixes, 10
  single-class** (`A2l, A3l, Adl, FCl, Gbl, Gdl, NAL, NCL, NDL, NEL`). The manuscript (§5, §11,
  Appendix A.2) and the unresolved-items list already carry 34/10 with the 35/9 planning-era scope;
  only the matrix field is stale. No measured number or verdict changes.
- **F-23C-02 (medium) — two residual "eight living documents" strings.** C044's limitations string and
  U010's reason say *eight*; C013's limitation, D3 §2, and D1 Appendix A.2 (corrected in Session 23B
  pass #1) say *nine*. Session 23B's correction pass updated D1 and one D2 string but missed these two
  D2 locations.
- **F-23C-03 (medium) — primary-pool profile counts conflict with the executed manifest and the
  conflict is unrecorded.** Manuscript §5 / C042 present **29 of 223 profiles (13.0%), ceiling 0.9286**,
  traceable to `reports/dataset_audit.md` §3.1 (pre-PD-06 scoping). The executed frozen
  `split_summary.json` records **28 of 220 profiles (12.73%), 143 images (23.48%), ceiling 0.9294** on
  the 609-case post-PD-06 pool. Session 23B recorded the option-C (539/77) and prefix drifts but not
  this figure drift. Recommendation: state the executed values in §5/C042 with the 223/29 pre-PD-06
  figure as a scope note, and add the item to the reconciliation list.
- **F-23C-04 (high) — DermLIP license metadata disagree and the access gate imposes CC BY-NC-ND 4.0.**
  Live retrieval (2026-10-19): HF license tag `cc-by-nc-4.0`; model-card body `cc-by-nc-nd-4.0`; access
  gate text "DermLIP is released under CC BY-NC-ND 4.0 for non-commercial academic research", gated
  with mandatory condition acceptance. The repository record captures the tag-vs-body text discrepancy
  but not the gate. Non-commercial restriction is certain; NoDerivatives status is indicated by the
  body and gate; redistribution of weights is restricted pending authors' clarification. No legal
  conclusion is made here, and no artifact derived from the encoder weights is redistributed by this
  study — the restriction must simply travel with any release that includes encoder-derived files.
- **F-23C-05 (low) — H3 cluster-count inconsistency within the manuscript.** §6.2 says "26 lesion
  clusters sensitivity"; §7.3 says "25 lesion-prefix clusters". The frozen artifact (`faithfulness_v2.json`)
  gives C1 = 26, C3 = 25, C4 = 26, X1 = 25, X2 = 25 clusters; the primary C3 sensitivity and the
  Session 22 CI [+0.1600, +0.4091] use **25**. §6.2 should say 25 (or be scoped); §7.3 is correct.
- **F-23C-06 (low) — C025 lists a nonexistent source path.** `concepts/provenance/edits_v2.jsonl` does
  not exist; the real edit log is `concepts/edits_v2.jsonl` (737 lines), as the manuscript itself cites
  in §4.3. (`concepts/provenance/calls_v2.jsonl` is correct.)
- **F-23C-07 (low) — the manuscript body lists 7 of the 9 not-executed analyses.** §11.10 names seven;
  Session 20 is covered elsewhere (§4.7/§10.1); the data-scale arm (unresolved item 5.8, the H4/E2
  counterpart) appears nowhere in the manuscript body. Add it to §11.10 or state that the companion
  carries the full list of nine.
- **F-23C-08 (low) — two citation-characterization defects.** Thapa et al. is described as studying
  "concept selection strategies"; the verified title is about concept *intervention* for debugging
  ("Beyond Explanation: Debugging Medical Imaging Models via Concept Intervention"). The Kawahara title
  drops "Multimodal". Both identifiers are correct; wording fix only.
- **F-23C-09 (info) — repository HEAD is one commit beyond the expected audit HEAD.** `3eefeed` is the
  child of `54f2a25`; the 23B artifacts are hash-identical to the 23B ledger, so the audit targets are
  intact. Future sessions should state the entry HEAD as `3eefeed` (or later).
- **F-23C-10 (info) — separated external re-verification attempt, no adoption.** Oikarinen: the search
  located arXiv:2304.06129 = "Label-Free Concept Bottleneck Models" (ICLR 2023) — a *different* work
  from the proposal's characterization; ref 12 correctly remains `[CITATION NEEDED]`. ISIC 2018: the
  canonical challenge/release reference was located as Codella et al., arXiv:1902.03368; *not adopted*
  because the arm is retired and no claim depends on it. No repository record was modified.

---

## 4. Claim-evidence audit (C001–C050, U001–U012)

Full per-claim results are in `paper/session23c_claim_audit.json`. Summary:

| Bucket | Count | Notes |
|---|---|---|
| Re-verified in 23C against frozen artifacts/manifests | 18 | E3 primary/secondaries (exact values), H3, H4, S-f/S-g, oracle ladder, best-subset, P1/S1/S2/S3, access counters, P-value floor, C026 accounting |
| Consistent with the frozen records (23B/23A re-derivations; not re-derived in 23C) | 26 | Includes H1 verbatim, H2, R2/R3, trace audit, oracle-contrast rounding note |
| Discrepancy found | 5 | C025 (path), C028 (counts), C034 (two characterization defects), C042 (profile figures), C044 (eight/nine) |
| Not independently verifiable without execution | 1 | C027 encoding-fidelity (test-suite dependent; execution prohibited) |
| Unresolved items with defects | 1 | U010 (eight/nine). All other U-items verified as correctly stated and scoped. |

No measured number or study verdict was found wrong in a way that changes any conclusion. All five
discrepancies are documentation-level: stale matrix fields, one manuscript figure scope, one internal
count, two citation wordings, and the license record (§6).

Key exact-value checks that passed (not exhaustive; see the JSON):

- E3 label-AUROC difference **+0.208220** (0.20822077804759073), CI **+0.086820/+0.347829**
  (0.08682089747029088/0.3478294943437372), all-seven **+0.062447** (0.06244732142857143), log-loss
  **−0.345104** [−0.4948190280, −0.2085417709]; oracle C3 refit **0.91380625**, all-seven **0.94164760**.
- E3 protocol compliance: single test read = true, test read after freeze = true, futility evaluated
  before freeze = true; futility difference **+0.070833**; audit `git_head` `21d444e5…`.
- Session 21 access counters: **1** test-feature read, **0** test-label reads, **0** test-concept
  reads, **0** meta/split-manifest reads; within-pipeline identity max residual **7.77e-16**
  (tolerance 1e-12).
- Split accounting: official test **393/100** post-PD-06 (395/101 pre); 609 + 393 = 1,002 = 1,011 − 9;
  excluded 827 melanoma / 834 melanosis from test; no off-by-one.
- Prefix recomputation: **34 / 10** (§F-23C-01).
- Trace audit: **80/80** traces pass (40 schema + 6 narrative checks each); model reproduction 80/80
  exact; schema corrections documented; v1 20/20 recorded.
- Agent provenance: 53 calls; 737 decisions; 8/8 audit checks pass; bank id `d99493a8…`,
  sha `59c316c1…`.

---

## 5. Citation audit (D)

11 of 14 verified / 3 unverified — count confirmed against `reports/citation_verification.json`. The
three unverified entries are correctly marked: Oikarinen (ref 12, `[CITATION NEEDED]`), BI-RADS (ref
13), ISIC 2018 (ref 14); the latter two support retired arms. The verification-method limit (exact
identifier resolution only; full-text claims never verified) is stated in the manuscript and carried
here. Two characterization defects found (F-23C-08). External re-verification attempt kept separate
from repository evidence (F-23C-10); it eliminated one confusion (2304.06129 is a different paper),
located an ISIC release reference, and adopted neither.

---

## 6. License audit (E)

See F-23C-04. The repository record's framing ("metadata inconsistency; decisions qualified by
non-commercial restriction") understates the live gate: the access conditions must be accepted and
state CC BY-NC-ND 4.0 for non-commercial academic research. The study itself is unaffected (no
encoder-derived redistribution), but the restriction statement should be upgraded before any artifact
release, and clarification from the authors should be sought before redistribution or derivative use of
the weights.

---

## 7. Reproducibility audit (F)

- Test suite: **reported-not-reverified** (execution prohibited in 23C). The two deferred failures are
  confirmed by source inspection: `scripts/session18_consolidation_verify.py:41` pins
  `EXPECTED_HEAD = 21d444e5…` (the consolidating commit moved HEAD), and `tests/test_session20_gate.py`
  asserts a Session-20 untracked-footprint that later commits invalidated. Both are maintenance pins,
  not evidence-integrity failures; the manuscript reports them with attribution.
- Known open items reviewed and correctly recorded: 14/15 isolated rerun (tests stage needs `.git`),
  ENV-OPENCLIP delta (executed tree `open_clip_torch` 3.3.0 vs committed lock), C1_nn run-to-run
  variance (p 0.0371 vs 0.0195; δmin 1/10 vs 2/10), agent-backend nondeterminism at temperature 0.0
  with cache-anchored banks, the nine never-executed analyses, and the deferred R4 re-pinning.
- No independent execution verification was performed by this audit.

---

## 8. Verdict

The manuscript package is internally well-controlled: every mandatory framing from the instruction set
is present and correctly bounded (§4 of this report and the JSON `mandatory_framing_checks`), the frozen
evidence base is byte-intact, the accounting reconciles exactly, and no measured number or verdict
changes under audit. It is **not** certified submission-ready: four findings require action before a
release decision (F-23C-01/02/03 documentation-consistency fixes; F-23C-04 license handling), and six
lower-severity items should be swept in the same pass. See
`paper/session23c_publication_blockers.md` for the ranked action list.

Audit integrity: all checks were read-only; no file outside the five 23C deliverables was created or
modified; no git mutation occurred; hashes and exit state are recorded in
`reports/session23c_hash_ledger.json`.
