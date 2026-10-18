# Session 22 — Final Robustness, Leakage, and Reproducibility Audit

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Entry state:** `21d444e53e61efef712be9ecb38cc0cb3335c008` (branch `main`, 115 porcelain entries;
staged living docs pinned byte-for-byte)
**Companion artifacts:** `reports/session22_issue_register.json`,
`reports/session22_hash_ledger.json`, `scripts/session22_audit_verify.py`,
`tests/test_session22_audit.py`, `summary22.md`

---

## 1. Scope, method, and constraints

This audit re-derives, from frozen artifacts, the claims the study asks a reader to accept, and
classifies each as robust, fragile/exploratory, or unsupported. Five dimensions:

| Dimension | Question |
|---|---|
| A. Leakage & data integrity | Do any train/test/model-selection paths leak, duplicate, or misalign? |
| B. Reproducibility | Do the recorded numbers reproduce in-tree and in an isolated tree? |
| C. Statistics | Do the recorded endpoints survive independent recomputation? |
| D. Robustness | Which conclusions depend on choices the data cannot pin down? |
| E. Agent editing, faithfulness, ethics | Was the agent machinery executed honestly and auditable? |

**Constraints honoured:** no modifications to any pre-existing file; no commits, tags, resets, or
deletions; no test-set access for tuning; no E3/DermLIP reruns; all new artifacts hashed in
`reports/session22_hash_ledger.json`. Heavy re-derivations were run in an isolated copy
(`/tmp/opencode/s22/cbm-repro`, built per `reports/release_checklist.md` §4 step 6 with a
detached process) and in a read-only instrumentation harness; the in-tree verifier is read-only.

**Method:** (i) mechanical checks (hashes, splits, encodings, duplicate scans) in-dimension; (ii)
independent recomputation of every reader-facing endpoint from frozen checkpoints/artifacts; (iii)
a full isolated 15-stage rerun with a file-by-file artifact diff; (iv) cross-reconciliation
against the existing registries (`deviation_and_limitation_register.md` PD-01…PD-59,
`scientific_failure_analysis.md` F/D/M items, `release_checklist.md`).

---

## 2. Dimension A — data integrity and leakage: PASS (with recorded limits)

- **Splits.** Primary train/valid/test = 374/80/80 (melanoma 104/22/23); primary ⊆ official
  `train`+`valid` of Derm7pt; zero primary-test ∩ official-test rows (official test n=395 → 393
  reporting); reconstruction 616 → 609 (PD-06 exclusion) → 534 pool. All verified byte-level from
  `data/manifests/`.
- **Caches.** Feature caches train/valid/test/official_test and the encoder encoding are
  digest-verified and y/label-aligned (train `b26986b30912`, valid `c3e788dd308c`, test
  `c864f17f6f8d`, official `164d66349b91`, encoding `af9820c4`).
- **Duplicates.** 0 exact SHA-256 duplicates over the 1011 dermatoscopic images. The 9
  clinic==derm byte-identical non-dermoscopic cases are exactly the recorded PD-06 exclusions.
  No *verifiable* near-duplicate pair exists: the closest cross-split pair (case 61 vs case 765,
  Hamming 5) is visually two different lesions with contradictory metadata, and the dHash
  threshold is unvalidated on this corpus. This closes the earlier false-positive honestly:
  `dHash` is a screen, not evidence.
- **Patient grouping.** No patient identifier exists in Derm7pt; `case_id` is populated for
  27/1011 rows and parses as concatenated image numbers, not a grouping key. Patient-level
  independence is therefore *unavailable*, not established — matching SAP §6.1. Recorded.
- **Prefixes.** 34 directory prefixes; 80/80 primary test rows share a prefix with train. The
  reported in-sample prefix-majority accuracy 0.8625 is **not** what the verdict's stale "0.8210"
  numbers refer to; out-of-sample (train-derived) is 0.7625. The prefix confound is real and
  registered (M11); S-f and the S1 cluster sensitivity are its honest companions.
- **Selection boundaries.** Representative seed = median **validation** AUROC
  (`confirmatory.py:277-280`); heads fit on train only; PCA projection fit on train only
  (`projection_fitted_on: "train split only"`); `C`-tuning on validation; official test used for
  reporting/counts only (`run_confirmatory.py:307-310` — "never used for selection"); no
  classification threshold exists anywhere in the pipeline (only the R2 validation-gain threshold
  0.01, `agent.py:578`). E3 ordering verified: `validation_freeze.json` `test_read: false`;
  ledger `decision_order` shows one test read, predictions produced after freeze.

## 3. Dimension B — reproducibility

1. **Tree-internal.** All four session verifiers pass without modification: S18 47/47, S19
   86/86, S20 46/46, S21 60/60. Full suite: **786 passed**. `environment.lock` matches the
   installed environment on all 134 pins (working tree adds the documented `ENV-OPENCLIP`
   open_clip_torch 3.3.0 tree; committed lock predates it).
2. **S21 dry-run re-executed:** exit 0, gate passed, reproduction exact (max |Δlogit| 8.882e-16),
   and **zero writes** (13 files hashed before/after identical).
3. **Isolated 15-stage rerun** (`pipeline_exit=0`, 2026-10-18T06:49:27Z): 14/15 stages success;
   the tests stage fails only because the documented recipe excludes `.git` (9 git-dependent
   tests; 777 passed). Frozen inputs 22/23 byte-identical + the recorded `ENV-OPENCLIP` lock
   drift; `agent_calls_made = 0`.
4. **Artifact diff (31 files, all classified).** Beyond the allowlisted files: every remaining
   difference is (a) `C1_nn` run-to-run retraining variance (allowed, disclosed), (b)
   wall-clock/path fields, or (c) the PD-47 status-table regeneration regression (R4). Linear
   conditions, all 80 explanation traces, figures, unfiltered/sensitivity outputs and the
   adjudication bundle reproduce byte-for-byte modulo timestamps.
5. **Known-open reproducibility items:** PD-47 (R4), stale checklist counts (R5), the manifest's
   historical `xperiments/...` dirty-path entry (structural cause fixed; historical value
   preserved as evidence).

## 4. Dimension C — statistical claims re-derived

All re-derivations used frozen artifacts only. Independent recomputation (rank AUC + own
bootstrap, and production `metrics` on refit linear conditions) reproduced every recorded value:

| Endpoint | Recorded | Re-derived | Verdict |
|---|---|---|---|
| H1 C3−C0 AUROC | −0.0477 [−0.1190, +0.0107] p 0.126 | mean −0.0477, CI identical; p 0.129 (1-ulp draw) | reproduces |
| H4 / C3−C1 | −0.0034 [−0.0489, +0.0377] p 0.895 | mean −0.0034, CI identical | reproduces |
| H3 symmetry (primary) | +0.2816 [+0.1622, +0.4042] p 1e-12, n=55 | exact | reproduces |
| H3 cluster CI | [+0.1600, +0.4091], 25 clusters | exact | reproduces |
| E3 (C1−C2 concept acc) | 0.1041667, CI [+0.054167, +0.1625], boot mean 0.1042396, se 0.0286429 | exact | reproduces |
| Redundancy B3 | C2u 0.0334 / C3 0.1338 / C1 0.1095 | exact | reproduces (values); text false (R1) |
| D1 C3 vs C1 shared concepts | — | 0.0, CI [0,0], p 1.0; predictions bit-identical | composition artifact (R2) |
| S-f pooled contrast | −0.0304 [−0.065, +0.0043] | misaligned value exact; aligned +0.0228 [−0.0081,+0.0546] | sign wrong (R6) |

Seed usage resolved: `bootstrap_seed 0` is genuinely used (via the metrics default);
`random_control_seed 7` drives the intervention arms; the Holm secondary family is 3 endpoints ×
10 conditions = 30, applied at full precision (display rounds the 1e-12 floor to 0.0 — R7b).
The two p-differences at 1-ulp scale (H1/H4) are arithmetic-order effects at the last bit, not
discrepancies: same draws, same seeds, CIs identical.

## 5. Dimension D — robustness classification

**Robust (survive replication and alternative conventions).**
- The oracle gap: true C3 concepts reach 0.913806 vs 0.697178 predicted (gap +0.216629
  [+0.0927, +0.3446]); the predicted arm stays in 0.69–0.71 across two orders of magnitude of
  `C` — the information-loss conclusion is not a regularization artifact (S13/S15, re-verified
  anchors).
- Identity structure: `C1 ≡ C4` and `C3 ≡ X1` are byte-identical checkpoints (re-hashed today) —
  so H4 and C3-vs-C1 are one contrast, as registered (M8), and the study never overclaims them.
- E3/H3 positives reproduce exactly (Section 4); the semantics-free sharpen-argmax control
  (M9) bounds the H3 mechanism at ~14% of the contrast, disclosed.
- Selection boundaries and freeze ordering (A6/A7).

**Fragile / exploratory (correctly labelled as such in the bundle).**
- R2 pruning: threshold 0.01 is one case at n=80, bootstrap SD 0.0575, 5/7 decisions flip under
  resampling (M4/M5, disclosed in the compliance matrix); the "unstable composition" limitation
  is stated where the bank is described.
- The agent contrasts are pruning contrasts (M7); X1/X2 arms; unfiltered re-report shifts concept
  accuracies (0.7464/0.6750 → 0.6381/0.5200, M12 — magnitudes are strategy-C-specific).
- Prefix confound (M11) pushes *all* AUROCs up together (prefix-only classifier 0.7037 ≈ the
  bottlenecks); ordering conclusions are less affected than magnitudes.
- `C1_nn` run-dependence (the only condition whose repo-level artifacts vary run-to-run;
  disclosed).

**Unsupported as currently written (see Section 7).**
- "Agent worse by 0.0714" on concept accuracy (R2 — composition artifact; paired value is exactly
  0).
- "Both below the full bank's 0.1095" redundancy clause (R1 — false as written).
- The status table's regenerable form reverts a correction (R4).
- S-f 'stability' prose carries a sign error (R6).
- Coverage "worse by 0.571" without the bank-size identity (R3).

## 6. Dimension E — agent editing, faithfulness, and ethics

- **Model-editing experiment (S20): blocked, correctly.** Stage-0 tally 4 established / 1 with
  limit / 2 not (authoritative guideline source; primary-endpoint definition); precondition P0-1
  failed (no condition has a permitted determinism claim). Execution counters are all zero:
  `agent_calls_made 0, agent_edits_generated 0, test_reads 0, files_modified 0, git_mutations 0`.
  Only the preregistration draft exists in `experiments/session20_agent_editing/`.
- **Generated-bank agent arm (v2): executed and logged.** `concepts/provenance/calls_v2.jsonl`
  (53 calls) and `edits_v2.jsonl` (737 decisions), with raw responses, prompt hashes, validation
  verdicts, 3 recorded validation failures + 3 retries; the v1 prompt-template leak is fixed in
  v2 (M2), and the guideline-conditioning effect (+6.0 concepts/draw, p=0.00195 both tests) is
  blocked-design evidence.
- **Faithfulness (S21): executed, access-controlled.** Gates passed; access counters:
  `test_feature_reads 1, test_label_reads 0, test_concept_reads 0, meta/split-manifest reads 0`;
  neural conditions excluded by construction with the reason recorded; dry-run produced zero
  writes (re-verified this session).
- **E3 (S17): freeze honoured.** Single test read, after the frozen validation protocol.
- **Ethics/data.** Public Derm7pt; no patient identifiers exist (recorded as unavailable); no
  human study, no clinical-validity claim (S16 scope note); no secrets in the call logs (audited).

## 7. Findings

Six register-level findings, full text and propagation lists in
`reports/session22_issue_register.json`:

| ID | Finding | Severity | Status |
|---|---|---|---|
| R1 | Redundancy clause false (0.1338 > 0.1095) in 9 current documents; hardcoded in `build_adjudication.py:305-315` | high | **open, unregistered** |
| R2 | "Worse by 0.0714" composition artifact still live in verdict/report despite M1/C-1 | high | registered, unremediated |
| R3 | Coverage deficit quoted without the `bank_size/7` identity (M3) | medium | registered, unremediated |
| R4 | PD-47: regenerating the status table reverts the Session-9 correction (empirically confirmed) | high | known open |
| R5 | Release checklist §4 stale (568 vs 786 tests; isolated tests stage needs `.git`) | low | **open** |
| R6 | S-f misaligned pairing (sign wrong; stability prose propagates it; no PD item) | high | registered, unremediated |
| R7 | Display/documentation nits (SE/SD label, p_raw rounding, v1 config default, seed-noise disclosures) | info | recorded |

**What this audit adds beyond the existing registries:** empirical confirmation of R4 via an
isolated rerun; exact reproduction of the S-f misaligned value plus an independent aligned
recompute matching Session 12 (R6); independent D1 re-derivation matching M1 (R2); independent
recomputation of the B3 redundancy values proving the generator's comparison is false (R1 — not
present in any existing register); and the characterization of the isolated-tree tests stage
without `.git` (R5).

## 8. Overall verdict

**Classification.** The study's *measurement machinery* is reproducible and honest: splits,
freeze ordering, access counters, selection boundaries, and every linear-condition endpoint
reproduce; the negative core (H1 inconclusive, H4 near-free, H2 not identifiable, coverage 3/7)
is correctly stated where it is not overwritten by the two composition artifacts. The study's
*claim layer* has four defects that are either false as written or revert on the next pipeline
run (R1–R6), two of which (R1, R2) touch the study's central negative argument.

**Verdict: publishable as a preliminary study — conditional on applying the register's
corrections first.** Specifically: (i) fix or annotate R1 and R2 in the reader-facing documents;
(ii) patch the S-f call site and the status-table generator and re-render (R4/R6); (iii) refresh
the checklist recipe and counts (R5); (iv) keep every fragility disclosure (R2 pruning
instability, prefix confound, strategy-C magnitudes, C1_nn run-dependence) attached to the claims
it qualifies. With those corrections, the robust core (Section 5, "Robust") stands as a negative
result: the guideline-conditioned curation premise is not supported at this scale, and the study
demonstrates that with pre-registered endpoints and auditable machinery. Without them, the
current reader-facing text overstates the concept-accuracy comparison and misstates the
redundancy and S-f comparisons.

## 9. Integrity statement

- **HEAD**: `21d444e53e61efef712be9ecb38cc0cb3335c008` before and after the audit (no commits, no
  tags, no resets). The staged living documents remain byte-identical to the entry state
  (`final_research_verdict.md` `35049392653d…`, `experiment_status_table.md` `fcea126f103c…`,
  `environment.lock` `1017473f7711…`, `README.md` `b1fd8af9724b…`, S20/S21 results files
  unchanged).
- **Tree footprint**: additions only — six new files (this report, the issue register, the hash
  ledger, the verifier, the test, `summary22.md`). No pre-existing file modified; verified by
  the entry-hash check and `git status` comparison at close-out.
- **Artifacts**: hashes in `reports/session22_hash_ledger.json` (deliverables, verifier output,
  re-derivation outputs in `/tmp/opencode/s22/`).
- **Tests run**: `pytest tests/ -q` (full suite, working tree) and
  `tests/test_session22_audit.py`; plus `scripts/session22_audit_verify.py` (15 checks).
- **Blocked / declared-impossible checks** (recorded, not approximated): patient-level
  independence (no identifier exists); dHash validation (no labelled duplicate ground truth);
  live re-fitting of S13/S14 diagnostics and neural-condition audits (would violate the no-new-
  fitting stance for a read-only session); cluster S-f recomputation inside the real tree
  (S-f rerun was performed in the isolated tree only).
