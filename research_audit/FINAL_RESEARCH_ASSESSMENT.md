# Final Research Assessment — Concept-CBM Guidelines (independent audit cycle, 2026-12-05)

## A. Did we actually conduct meaningful research?

**Already completed (pre-audit, frozen record):** core CBM pipeline with matched-random
intervention controls; prospective v2 conditions; powered Session-24 decomposition;
remedy controls (S28); encoding census (S27); metadata/prefix audit (S26); attribution
orientation analysis (S25); PH² consistency check (S29); hypothesis adjudication v2.
**Conducted in this cycle:** independent audit (Phase 1), verified literature investigation
(Phase 2), and a **new preregistered experiment, Session 30** (prefix-grouped vs random CV ×
3-level vs binary encoding × both encoders, 10×5 repeats), including a triggered-and-resolved
sanity investigation (D-30.1) and a bit-identical rerun. **Incomplete:** the RQ4′ agent
experiment (guideline effect — currently unidentifiable), calibration study (specified,
computable from saved OOFs), clinician validation (external), manuscript merge/PDF
(blocked by slim-copy constraint, §G), and any push to GitHub (§G).

## B. Actual scientific contribution (demonstrated vs proposed)

Demonstrated (see Audit §3 for confidence levels): powered decomposition showing the encoder
— not mediation — binds random-fold performance and remedy architectures close ≤3.3% of the
oracle gap (S24/S28, Medium); encoding-ceiling census correcting the pool claim (S27, Medium);
diagnosis-coded-prefix identifiability analysis (S26, Medium) **extended experimentally by
Session 30** (folding effect +0.013…+0.026 AUROC for BB; hard-CBM grouped cost ≈0.04
per-repeat with pooled-OOF inconclusive; soft CBM at parity; binary encoding ≈0 AUROC cost —
High). Proposed only: a guideline-conditioning effect (unidentified), clinical usefulness of
explanations (no human study), generalisation beyond Derm7pt/PH².

## C. Is the research publishable?

**Promising but requires major improvements** — after merging `MANUSCRIPT_REVISION.md`,
correcting agent/language claims, reframing ResNet-50-primary, and adding calibration
reporting: **potentially suitable for a specialized peer-reviewed venue**
(Artificial Intelligence in Medicine / Journal of Biomedical Informatics class;
Scientific Reports as broad-scope fallback). Not competitive for selective top venues on
current evidence, and no acceptance is promised or implied. Detail:
`PUBLICATION_READINESS_ASSESSMENT.md`.

## D. How competitive is it internationally?

Against the verified literature (Matrix rows 1–14): zero novelty in models, data, checklist,
LLM concept generation, leakage theory, or grouped-CV methodology. The defensible novelty is
measurement-level: first prefix-grouped folding + encoding + estimand sensitivity analysis of
CBM equivalence claims on Derm7pt, with a preregistered protocol. That is a credible
specialist-journal contribution and a workshop-strength result; it is not top-tier methods
work. No percentile ranking is assigned.

## E. What still prevents stronger publication potential?

1. H2/guideline effect unidentifiable (needs RQ4′: divergent banks, pulled/pinned agent).
2. Showcase-run agent provenance failure (`invalid_fallback`) — disclosed; needs clean rerun
   before any agent claim.
3. No patient identifiers; diagnosis-coded prefix confounds all Derm7pt folding.
4. Single dataset family; PH² consistency-only (40 melanomas).
5. Soft-CBM miscalibration; DermLIP research-use-only licence; explanation-orientation
   fragility (S25; 0.025 figure still locally unverified).
6. Manuscript/PDF not yet rebuilt with S27/S30 corrections (blocker §G).

## F. What was actually implemented? (this cycle)

- **Session 30 experiment:** `experiments/session30_prefix_grouped_encoding/run_session30.py`
  (v1 fixed-C, sensitivity) + `run_session30_v2.py` (primary, S24-matched regularization);
  outputs `results_v1_fixedC.json`, `results_v2.json`, per-repeat + condition metrics (both
  versions), repeat-averaged OOF predictions (both), AUROC figures (both). Alignment gates,
  level-mapping derivation, Holm-controlled primary contrasts, case-bootstrap secondary.
  Rerun: metrics bit-identical.
- **Preregistration + deviation log:** `research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`.
- **Phase documents:** `INDEPENDENT_SCIENTIFIC_AUDIT.md`, `LITERATURE_AND_NOVELTY_MATRIX.md`,
  `RECOMMENDED_RESEARCH_DIRECTION.md`, `PUBLICATION_READINESS_ASSESSMENT.md`,
  `INDEPENDENT_PEER_REVIEW.md`, `RESEARCH_CONTRIBUTION_DEFENCE.md`,
  `MANUSCRIPT_REVISION.md` (ready-to-merge text; PDF rebuild blocked, §G), this file.
- **Notebook:** §27 Session-30 results (executed standalone from `data/` + S30 outputs) and
  §28 slim-copy status/provenance disclosure appended; 67 cells, 34 code cells sequential,
  0 errors. §§1–26 remain embedded-output displays in this slim copy.
- **Environment:** throwaway venv in `/tmp/opencode/venv30` (not in the project folder);
  system folder contains no `.venv`.

## G. Final GitHub state

- **Repository:** https://github.com/aminul01-g/concept-cbm-guidelines (public; verified via the GitHub API 2026-12-05 — an earlier line here said "private", which was wrong)
- **Branch / remote HEAD:** `main` @ `88c155447577db0bdc48c7164a9a0c56d362be29`
  (verified by `git ls-remote` 2026-12-05). **The mission brief's "final commit ddf13d3"
  was not found on any remote ref — recorded as a discrepancy, not silently adopted.**
- **Push status:** **NOT pushed.** The owner instructed that this work be done on the
  slimmed notebook + dataset only (no full-repo restore, `.git` previously removed by the
  owner's own deletion decision). Phase 9's push therefore conflicts with that instruction;
  the later, more specific instruction was followed. **Blocker for push/manuscript-PDF:**
  requires a full checkout (with `src/`, `paper/`, `.venv`) — see merge instructions in
  `MANUSCRIPT_REVISION.md`, including the `EXPERIMENTAL_IMPROVEMENT_PLAN.md` merge conflict
  warning (local = Session-30 plan; remote = Session-24 protocol).
- **Local working copy:** `concept_cbm_guidelines.ipynb` + `data/` +
  `experiments/session30_prefix_grouped_encoding/` + `research_audit/` (9 docs incl. this
  one and `MANUSCRIPT_REVISION.md`). No `.git` locally by design; nothing committed.

## H. Prioritized next steps (scientific importance, not cosmetics)

1. **Restore a full checkout elsewhere and merge** (MANUSCRIPT_REVISION instructions);
   rebuild PDF; `make verify`. (Unblocks everything else.)
2. **Calibration study** from saved Session-30 OOF predictions (no refitting; ~1 hour).
3. **RQ4′ agent-identifiability experiment** (pulled/pinned model, abort-don't-fallback,
   forced bank divergence, grouped-fold endpoints) — the only route to a guideline claim.
4. **ResNet-50-primary licence reframing** throughout manuscript/README/deck.
5. **Submit** to a specialist venue (Readiness Assessment §5–7) with limitations as written.
6. Clinician bank review only via genuine external collaboration — never simulated.

## Revision addendum 2026-12-05 — Sessions 31–33 executed

At the owner's request ("figure out how to reach the worldwide top ~5% and do that"),
the closable gaps were executed rather than described:

- **Session 31 (cross-dataset transfer):** soft CBM minus black box is
  direction-dependent — PH²→Derm7pt +0.064 [0.029, 0.101] (CI excludes 0),
  Derm7pt→PH² +0.001 (inconclusive at 40 PH² melanomas); hard CBM −0.069 Derm7pt→PH²;
  checklist rule (true concepts) transfers best as point estimates (0.936/0.945).
  First cross-cohort evidence in the project. (Wording corrected to the hard-audit
  notebook §3; an earlier version of this addendum overstated the Derm7pt→PH² direction.)
- **Session 32 (calibration):** DermLIP well calibrated (0.91–1.06); ResNet-50 moderately
  miscalibrated for all conditions; S24's extreme soft slope is estimand-sensitive.
- **Session 33 (agent RQ4′):** executed logged run — guideline arm picks exactly the
  three major criteria every draw, unconstrained arm picks ABCDE distractors, 9/9 pairs
  diverge, downstream effect −0.016 [−0.066, +0.035] (inconclusive; mode-collapsed draws).
  H2 moves from *unidentifiable* to *tested at 3B scale with no detectable downstream
  advantage*. Notebook §§29–31 added (live); executive summary updated.

**Top-5% answer (final): No.** These sessions strengthen the measurement paper
(cross-cohort + calibration + executed agent experiment) and raise its ceiling within
specialist venues, but top-5% standing would still require what no Derm7pt analysis can
supply: a genuinely new method, multi-site/larger-scale validation, and human-study
evidence. That gap is structural, and this assessment does not pretend otherwise.
Updated §H: (1) merge + PDF rebuild on a full checkout remains step 1 (still blocked by
the slim-copy instruction); (2) calibration and (3) RQ4′ — **now done** (Sessions 32/33);
next: specialist-venue submission with limitations as written; clinician study only via
genuine external collaboration.

## Revision addendum 2 (2026-12-05) — tackling the four remaining blockers

1. **No new method:** PD-CBM (prefix-debiased concept heads) designed, preregistered and
   evaluated — grouped −0.008 AUROC, official-test −0.007. Negative result; debiasing
   removes partly-legitimate signal. (`experiments/session34_pdcbm/`, notebook §32)
2. **Dataset/IDs:** lesion-stem groups are all singletons in-pool (no duplicate leakage
   detectable; 2 stems overlap pool↔official); official-test n=393 eval confirms soft-CBM
   parity (−0.002 [−0.033, +0.031]) with exact post-PD-06 alignment. Patient IDs do not
   exist in Derm7pt — documented ceiling, not a solvable defect.
3. **Clinician validation:** label-noise VOI quantified (20% noise: −0.045 train /
   −0.121 oracle AUROC, Session 35); ready-to-run blinded protocol written
   (`CLINICIAN_VALIDATION_PROTOCOL.md`). No simulated clinicians anywhere.
4. **Licence:** CLIP ViT-B/16 (permissive weights) grouped BB 0.824 / soft CBM 0.823 —
   between R50 and DermLIP, point-estimate parity only (no paired CI archived; on
   Derm7pt→PH² transfer CLIP soft trails BB by a −0.049 point estimate);
   R50+CLIP are now the redistributable primary line (Session 36, notebook §34).

Notebook §§32–34 added and executed (89 cells, 0 errors); defence HTML regenerated.
Top-5% verdict unchanged and now evidence-complete: the remaining gaps are structural
(new effective method, multi-site data, executed human study), each either attempted
with a negative result or specified as future work with a concrete protocol.

## Hard-audit addendum 2026-12-05 — notebook rebuilt, sessions rerun

The consolidated notebook was audited against this directory only. Findings: original
§§1–26 depended on artifacts absent from this copy (`src/`, `reports/`, `paper/`,
`scripts/`), eight Part III cells had a syntax error, and several Session 30–36 claims
were overstated (hard-CBM folding headline is protocol-confounded; CLIP/official-test
"parity" is inconclusive or CI-free; S33 downstream CI ignores mode collapse; the
534 pool's inconsistency filter dropped 75 cases, all non-melanoma). The notebook now
(34 cells, executed, 0 errors) holds only locally verifiable claims, with a
removed-claims inventory (§10 of the notebook).

Rerun verification performed for this edition: Sessions 30v2, 31, 32, 34 (+Eval-C2),
35 and 36-eval were re-executed from their scripts (Python 3.12.13 / sklearn 1.9.1 etc.).
All metrics CSVs, OOF `.npz` files and figures reproduced **bit-identically**; result
JSONs identical except `runtime_*` fields. Session 33 agent calls were not repeated;
instead, prompt SHA-256 hashes reconstructed from the script match `calls.jsonl`
exactly (20/20). Session 36 feature extraction (torch) was re-run live in notebook
§8 and reproduced bit-identically (`np.array_equal`, max diff 0.0); an earlier
sentence here said it was not repeated — the notebook §11 table is correct. Pre-rerun
backups: `/tmp/opencode/pre_rerun_backup_20261205/`. `concept_cbm_guidelines_defence.html`
was regenerated from the audited notebook and `defence_auroc_dashboard.png` redrawn
from Session 30 alone (pre-audit versions backed up in `/tmp/opencode/`). Earlier
sections of this assessment describing the 89/90-cell notebook are superseded by the
notebook's §10 inventory.

### Directory rename 2026-12-05 (owner request)

Experiment directories were renamed to drop session numbers; scripts were renamed
likewise, all functional path references updated (notebook re-executed, HTML
regenerated, `calibration_audit` script verified against the renamed OOF path,
output hash unchanged), and the superseded v1 fixed-C duplicate set in the folding
experiment was removed (backed up at `/tmp/opencode/removed_duplicates_20261205/`).
No exact-duplicate files existed by content hash. Mapping (old → new):

- `session30_prefix_grouped_encoding` → `prefix_grouped_cv_encoding` (`run_prefix_grouped_cv.py`; v1 duplicate set removed)
- `session31_cross_dataset` → `cross_dataset_transfer` (`run_cross_dataset_transfer.py`)
- `session32_calibration` → `calibration_audit` (`run_calibration_audit.py`)
- `session33_agent_identifiability` → `agent_bank_identifiability` (`run_agent_identifiability.py`)
- `session34_pdcbm` → `prefix_debiased_cbm` (`run_pdcbm.py`, `run_pdcbm_official_test.py`)
- `session35_label_noise` → `concept_label_noise_sensitivity` (`run_label_noise_sensitivity.py`)
- `session36_clip_encoder` → `clip_encoder_evaluation` (`run_clip_evaluation.py`)

"Session NN" survives only as a historical label inside archived result-JSON titles
and prose; no filesystem path uses it. Older sections of the `research_audit/`
documents still cite old paths and should be read through this mapping.

## Push addendum 2026-12-05 — full-tree replacement and GitHub push

**Owner decision (2026-12-05, superseding the slim-copy/no-push instruction in §G):**
replace the GitHub repository HEAD tree with this slim audited working tree
(notebook + defence HTML/PNG + `data/manifests/` + the seven post-Session-29
experiment directories + `research_audit/`), via ordinary commits on `main`.
The revision-2.2 tree (manuscript, `src/`, `tests/`, `reports/`, …) remains
recoverable in history. `MANUSCRIPT_REVISION.md`'s merge-into-manuscript_v2 plan is
superseded by this decision and is retained as a historical record only — the
manuscript is **not** rebuilt in this push (experiments/audit/notebook only).
Gitignored inputs (`data/Derm7pt/`, `data/PH2/`, `data/features/` —
licence-restricted and/or above GitHub limits) remain local and are not pushed.

**Contributor-attribution rewrite (owner request, same day):** `codebuff-team`
appeared through `Co-Authored-By: Codebuff` trailers on the six newest commits.
Those trailers were stripped message-only (trees and authors verified identical
per commit; ancestors untouched) and force-pushed with lease. Old → new:
`be895ca`→`f9b4abe`, `a9f137f`→`f6730d7`, `083f0c8`→`c0f0e47`, `cd0d0d4`→`9265392`,
`488091d`→`7ea0299`, `88c1554`→`e9ae20f` (new base HEAD). SHAs cited in earlier
layers of this file (e.g. §G's `88c1554…`) are pre-rewrite identifiers; read them
through this mapping. No commit in this push carries a Codebuff trailer.

**Pre-push consistency verification (2026-12-05):**
- Notebook: 41 cells, 20 code cells executed sequentially, 0 error outputs; all
  39 paths referenced from code cells exist; §11 result-file MD5s match current files.
- All seven experiment scripts compile; referenced inputs present; no secrets or
  >5 MB files in the push set.
- Every quoted headline number cross-checked against its `results*.json`
  (Session 30: +0.026/+0.013 grouping, hard −0.044/−0.039, binary-oracle −0.002;
  Session 31: +0.064 one direction, inconclusive the other; Session 32: grouped
  slopes 0.91–1.00 DermLIP vs 0.62–0.71 ResNet-50; Session 33: 9/9 diverged,
  −0.016 [−0.066, +0.035]; Session 34: PD −0.008 grouped, official −0.002
  [−0.033, +0.031]; Session 35: −0.045/−0.121 at 20% noise; Session 36: CLIP
  grouped 0.824/0.823) — all match.
- **Live rerun:** the notebook was re-executed top-to-bottom in a scratch copy
  (Python 3.12.13; 41 cells, sequential, 0 errors — including §5's live prompt-hash
  verification of the frozen agent log, which is by design not re-drawn). Every
  metrics CSV, figure PNG, OOF `.npz`, and CLIP feature `.npz` reproduced
  **bit-identically**; the five affected result JSONs are identical modulo
  `runtime_seconds*` fields. The shipped notebook retains its original-directory
  outputs (scratch-copy outputs embed scratch absolute paths and were used for
  verification only).
- Corrections applied in this push: §G repository visibility (public, not
  "private"); full SHA of the old `88c1554` (an earlier 41-char transcription in
  this file and the audit was invalid); Session 31 direction wording; Session 36
  "parity reproduced" → point-estimate wording; Session 36 extraction-rerun
  statement; notebook §5 mode-collapse CI wording; stale `session30_…` path
  strings in the audit (2) and a rename note in the preregistration; defence HTML
  regenerated from the final notebook.

**Push state (2026-12-05):** pushed to `main` on top of the rewritten base
`e9ae20f79e003705a851ca3d53eafc5f1e382524`. Content commits:
`5a2591d3ab8cf729e7825628e0bd9499d755b1a3` (experiments),
`6a6d9700c300a82e5a4ca3e97be0fa5026496a49` (audit docs),
`ef1510102c82ba701c388a770b535faf209ccb92` (notebook/HTML/PNG),
`7d2adc95b8c4b7c60f73e334f6051c9e1f34986d` (tree replacement; HEAD tree = 50 files).
This push-state commit follows them; the remote HEAD tree after it is unchanged
(documentation only). A standalone `README.md` (explicit project README, owner
request) was added in the immediately following commit; the tree is then 51 files.

---

## Addendum — 2026-12-05: authorship-unifying history rewrite

All commits on `main` were rewritten so that every commit's author and
committer is the single maintainer identity
`aminul01-g <aminulamin0001@gmail.com>` (previously: 17 commits by the local
`Concept CBM Study <study@localhost>` identity, 2 web merges under the GitHub
account/web identity). No trees were altered (HEAD tree identical before and
after: `734340f71651f5ba7166137f08a0a2711324f261`), and commit messages/dates
are preserved. Co-author trailers are stripped by construction of the rewrite
(none were present in the pre-rewrite history).

Pre-rewrite → current mapping for SHAs cited in this file and the README
(full mapping was generated during the rewrite):

| Pre-rewrite | Current |
|---|---|
| `e9ae20f79e003705a851ca3d53eafc5f1e382524` | `97dfb19dfe2052aa28c71a8a268140f1f327c0b6` |
| `7ea0299560cc57dc6be2e3e2a4ffa1e76b2ac8d7` | `e157abff212c9fec4594967c828f05abae7ff31d` |
| `ddf13d37623f7dd9c507bbe1f0e237dd2726a5b4` | `1b6b2d50e7e97cd2c1c164fb7aa32f5b054b4ab2` |
| `5a2591d3ab8cf729e7825628e0bd9499d755b1a3` | `387e819d4b0c733b4523c3134b6734b5a4d99dc7` |
| `6a6d9700c300a82e5a4ca3e97be0fa5026496a49` | `9065a1fe9032950cfd99a373eeb2b133de3309e3` |
| `ef1510102c82ba701c388a770b535faf209ccb92` | `7714eabe9a4d1b370e6ffadc8ab8a9f3f85bcf12` |
| `7d2adc95b8c4b7c60f73e334f6051c9e1f34986d` | `b9ea7d7e28e68734d911138d4b1c337b41e943b1` |
| `a50efcb05927a1a88b3a9e2f2c8a0b399407cd35` | `637d84b46b260e6fc6d3517e862fdb7fc0b3bc58` |

`88c155447…` and `488091d…` cited in earlier layers are not ancestors of
current `main` (superseded by `e9ae20f` before this rewrite — see the
push-state note above). Per the convention already used in this file, SHAs in
earlier layers remain historical identifiers; the table above is the mapping.
Local clones made before 2026-12-05 must be re-cloned or hard-reset.
