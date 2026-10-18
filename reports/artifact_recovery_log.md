# Artifact Recovery Log

**Created:** 2026-10-11
**Scope:** provenance of every documentation artifact recovered, reconstructed, or deliberately
left deleted in this session.
**Repository:** `concept-cbm-guidelines`, branch `main`, HEAD at session start `3b6c87c`.

This file is the authoritative provenance record for the recovery. Every claim below is
verifiable with a `git` command quoted in the same row.

---

## 1. Recovered originals — the three reports

All three were **recovered originals**, not reconstructions. They were deleted by commit
`1b260fd` ("deleted unncessary files", 2026-10-10 23:47:39 +0600), whose parent is `e5dc2e1`
— the last commit in which all three existed and were last modified. Recovery is therefore
**non-destructive**: it adds files back into the working tree without rewriting history and
without discarding any unrelated change.

Recovery command used (per file):

```bash
git show e5dc2e1:reports/<name>.md > reports/<name>.md
```

| Artifact | Source commit | Source blob (SHA-1) | SHA-256 of recovered file | Bytes | Lines | Status |
|---|---|---|---|---|---|---|
| `reports/reproducibility.md` | `e5dc2e1` | `b7e0118179c18f3c9c7a8be72768a82382e292a7` | `6b999587a519241144b49ef2a5be4521cb1c4b13bfb71d78b6b3cb9b9e0251b2` | 12 193 | 289 | Recovered original |
| `reports/proposal_compliance_audit.md` | `e5dc2e1` | `2e39487a0252ba06c89193baa0247095335681f0` | `36e58a71b949051278124a6753596fa28d663fe1b20f3e65e222f217258d7eab` | 49 051 | 933 | Recovered original |
| `reports/remediation_plan.md` | `e5dc2e1` | `21451d8c85a738e9bd3b11082ffc00f0ef275b13` | `f0f32eb813fe519a86fa9a34addd4cf5fde08e43cdedbbed241f32b41ea2be0f` | 15 375 | 301 | Recovered original |

**Byte-identity was verified two ways after writing:**

```bash
git diff e5dc2e1 -- reports/reproducibility.md reports/proposal_compliance_audit.md reports/remediation_plan.md
# empty — no content difference from the historical blobs

git hash-object reports/<name>.md   ==   git rev-parse e5dc2e1:reports/<name>.md
# OK reproducibility.md            b7e0118179c18f3c9c7a8be72768a82382e292a7
# OK proposal_compliance_audit.md  2e39487a0252ba06c89193baa0247095335681f0
# OK remediation_plan.md            21451d8c85a738e9bd3b11082ffc00f0ef275b13
```

> `reports/reproducibility.md` has no trailing newline (12 193 bytes, 289 newline-terminated
> lines). This is a property of the original blob and was preserved deliberately; normalising
> it would have broken byte-identity.

**No content was added, removed, or reworded.** The originals contain the historical state of
the study as of `e5dc2e1`, including numbers that have since been superseded by the
post-remediation run. Those are historical facts, not errors, and are left exactly as written.

### 1.1 What the recovered originals say that no longer matches the current run

Recorded here so a reader is never surprised. **None of these were edited** — the documents are
historical records.

| Recovered file | Historical claim | Current state | Why not edited |
|---|---|---|---|
| `proposal_compliance_audit.md` §11, §12, §14 | "**132 tests pass** in 7.3s" | 214 tests pass | The audit measured the tree at its audit-time state. A later remediation pass added tests. |
| `proposal_compliance_audit.md` §14 | `C-Rule` AUROC 0.956, best bottleneck 0.819, tolerance 0.0503 | 0.973 / 0.784 / 0.0604 | Baseline run `2026-10-10T14:24:13`, preserved in `reports/pre_remediation_hashes.txt`. |
| `proposal_compliance_audit.md` §15 | Closure record for the re-run `2026-10-10T22:21:36` — "**Tests:** 206 passed" | 214 pass | Between the re-run and today, citation verification and the agent-sensitivity diagnostic added tests. |
| `remediation_plan.md` header | "**Status:** Awaiting execution approval" | Executed | It is the plan that was followed. Its §1.1 split table (431→371 / 93→77 / 91→79) is a **pre-run projection**; the executed result is 369 / 79 / 79. |
| `reproducibility.md` §1 | "The full **140-package** graph" | ~280 packages | The lock was repaired in `a5b7469` after this text was written. |
| `proposal_compliance_audit.md` §2.6 (O6 row, line 78) | "**Met** — `explain.py:80-157`; items 4 and 7 present; unavailable items explicitly `available: False` with reasons" | **Partial** — item 4 (localization) is **incomplete**; items 1, 2, 3, 5, 6, 7 are complete and now recomputed field by field | Session 7. The audit graded the single `available: False` flag as sufficient. Sec. 6.6 requires lesion and attribute localization to be distinguished, which one flag did not do. Line references are also stale. See `reports/localization_evaluation.md`. |
| `proposal_compliance_audit.md` §2.3 (RQ5 row, line 89) | "**Yes** — 20/20 automated consistency checks pass; no narrative generated, so no unsupported claim is possible" | **Not confirmed** | Session 7. Mutation testing showed the pre-audit harness detected only 11.5 % (40/349) of single-field display mutations, missing 17 of 19 mutation types. "20/20" was twelve weak checks passing, not evidence of accuracy. See `reports/explanation_trace_audit.md`. |
| `proposal_compliance_audit.md` §2.4 (H5 row, line 99) | "**Met** — recomputes probability, logit, and per-concept contributions; 20/20 pass" | **Met, first clause only** — 40 checks, 80/80, 100 % mutation detection | Session 7. The first clause is now genuinely load-bearing; the second (each concept really maps to the criterion it cites) remains a human judgement and is still unperformed. |

The audit's own §15 states its intent: *"It does not rewrite the findings above; they stand as
written against the baseline run."* That convention is preserved here.

---

## 2. `IMPLEMENTATION_PLAN.md` — deleted, documented, deliberately not restored

| Item | Value |
|---|---|
| Last version | blob `ceb9ea75e8caff11736c9986b1e698703353a380` |
| Present at | `0ace2c2` (written 2026-10-10 21:50:14 +0600) through `1b260fd` |
| Deleted at | `3b6c87c` (2026-10-11 12:11:42 +0600) — *"chore: remove IMPLEMENTATION_PLAN.md"* |
| SHA-256 | `5e4083d8175369e530c6d48c288152f93c7c52facabbb404bf70a16e35f458b7` |
| Bytes / lines | 12 137 / 231 (no trailing newline) |
| Content | Locked decisions **D1–D6** with evidence and cost |

Recovery command:

```bash
git show 1b260fd:IMPLEMENTATION_PLAN.md > IMPLEMENTATION_PLAN.md
```

### 2.1 Why it is not restored

The file was removed on an explicit decision recorded in the prior session, and its content is
superseded: D1–D6 are restated with their evidence in `configs/preregistration.md` §12
(deviations), §13 (amendments A1–A12), and in `experiments/manifest.json`. Restoring it would
reintroduce a third statement of the same decisions that could drift from the other two.

The **substantive requirements of D1–D6 survive in live sources**:

| Decision | Substance | Where it now lives |
|---|---|---|
| D1 | Primary test split re-derived from official train+valid | `configs/preregistration.md` §2; `experiments/manifest.json` `splits`; `src/concept_cbm/data.py` module docstring |
| D2 | `H1` non-inferiority margin withdrawn; reported descriptively | `configs/preregistration.md` §5; `reports/feasibility_gate.json` `retired_margin` |
| D3 | `C-Rule` and `oracle` added to the condition set | `configs/preregistration.md` §3 and §12; `reports/results_test.csv` |
| D4 | Pruning restricted to train/valid statistics | `configs/preregistration.md` §9; `src/concept_cbm/agent.py` |
| D5 | No narrative rendering; no localization | `configs/preregistration.md` §12 |
| D6 | No citation invented; verification by exact identifier | `reports/citation_verification.json`; `reports/novelty_search.md` |

### 2.2 References to the deleted plan — now explicitly marked

Every reference to `IMPLEMENTATION_PLAN.md` in the live tree has been marked with the deletion
commit and a pointer here, so no reference dangles silently.

| File | Treatment |
|---|---|
| `src/concept_cbm/data.py:3` | Docstring now cites `configs/preregistration.md` §2 and `experiments/manifest.json`; notes deletion in `3b6c87c` |
| `src/concept_cbm/config.py:57` | Comment now cites `preregistration.md` §5–6; notes D2 rationale removed with the file |
| `src/concept_cbm/schema.py:40` | Comment now cites `reports/citation_verification.json`; notes the deleted §7 pointer |
| `README.md` head and layout | "Read … first" now points at `configs/preregistration.md`; layout block updated; `reports/artifact_recovery_log.md` added |
| `reports/novelty_search.md:284` | Now cites `reports/citation_verification.json`; deletion noted |
| `concept_cbm_guidelines.ipynb` (markdown cell) | Now points at `configs/preregistration.md`; deletion noted |

**Historical references deliberately left unedited** — these describe the past and must not be
rewritten:

| File | Why preserved |
|---|---|
| `configs/preregistration.md` §13 A7 | The amendment that records *when* the plan was written. Rewriting it would falsify the pre-registration record. |
| `reports/proposal_compliance_audit.md` lines 526, 680, 726, 792 | Finding F8.1 is *about* the plan's absence, and §15 records it closed. These are the audit's own findings. |
| `reports/remediation_plan.md` lines 96, 98 | Phase 0.3 of the plan is the task that created the file. |
| `reports/reproducibility.md` line 286 | A §11 disclaimer citing the plan's §3.6. |

Only comments, docstrings, and README prose were edited. **No executable statement was changed.**

---

## 3. References that became valid again

Nine references pointed at the three deleted reports. All now resolve; none needed editing.

| Reference | Target | Verified heading |
|---|---|---|
| `README.md:70` | `reports/reproducibility.md` Sec. 9 | `## 9. Verified clean-environment reproduction` |
| `README.md:93` | `reports/reproducibility.md` §10 | `## 10. The agent is not reproducible without its cache` |
| `README.md:96` | `reports/reproducibility.md` (whole) | — |
| `configs/preregistration.md:210` | `reports/proposal_compliance_audit.md` §3 | `## 3. F2 — CRITICAL: §5.4 mandatory gate never executed` |
| `configs/preregistration.md:458` | `reports/reproducibility.md` §5 | `## 5. What determinism means here` |
| `reports/novelty_search.md:85` | `reports/proposal_compliance_audit.md` §12 | `## 12. Reproduction of this audit's quantitative claims` |
| `reports/novelty_search.md:198` | `reports/reproducibility.md` (whole) | — |
| `reports/pre_remediation_hashes.txt:3` | audit + remediation plan (header provenance) | — |
| `environment.lock:27` | `reports/reproducibility.md` Sec. 9 | `## 9. Verified clean-environment reproduction` |

### 3.1 Internal references inside the recovered originals

Every path cited *by* the recovered documents was checked against the working tree. All resolve:

- `reproducibility.md` cites 12 report paths — all present.
- `proposal_compliance_audit.md` cites 10 report paths — all present (three are the other two
  recovered reports, plus `reproducibility.md`).
- `remediation_plan.md` cites 5 report paths — all present.

> One item is worth recording because it looks like a defect and is not. A naive grep for
> `reports/explanation_traces.json` suggests a missing file. The original text is
> `reports/explanation_traces.jsonl` (lines 175 and 238), which exists. The near-miss is a
> search artifact, not a broken link.

---

## 4. What was deliberately not done

| Item | Reason |
|---|---|
| Editing recorded experimental results to match the reports | Prohibited by the task and by sound practice. AUROC, CIs, coverage, faithfulness, and gate artifacts are untouched. |
| Adding a "RECONSTRUCTED" heading to the three reports | They are recovered originals, byte-identical to history. Such a heading would be false. |
| Restoring `IMPLEMENTATION_PLAN.md` | See §2.1. Its content is superseded and its deletion was an explicit prior decision. |
| Committing any of this work | Per the session decision, all recovered files are left **untracked in the working tree**. |
| Editing `reports/research_recovery_baseline.md` | It is the prior session's point-in-time snapshot and states these files were "deleted and left deleted". It is correct **for its moment**. This log supersedes it on the current state; the baseline was intentionally left unaltered. |

---

## 5. Verification performed

| Check | Command | Result |
|---|---|---|
| Byte-identity vs history | `git diff e5dc2e1 -- reports/*.md` | empty |
| Blob identity | `git hash-object` vs `git rev-parse` | 3/3 match |
| SHA-256 recorded | `sha256sum reports/{reproducibility,proposal_compliance_audit,remediation_plan}.md` | 3/3 recorded in §1 |
| Broken-reference scan | `tests/test_doc_references.py` | see §6 |
| Test suite | `.venv/bin/python -m pytest tests/ -q` | 214 pre-existing + 1 new reference test |
| No results touched | `git status --porcelain` on `reports/*.csv`, `*.json`, `experiments/` | unchanged |

---

## 6. Durable enforcement

`tests/test_doc_references.py` converts this session's manual check into a permanent gate. It:

1. asserts every `reports/<name>.md` reference in the tracked tree resolves to a file on disk;
2. asserts every reference to the **deleted** `IMPLEMENTATION_PLAN.md` is explicitly marked
   with the deletion commit `3b6c87c` or an explicit historical-record exemption;
3. asserts the three recovered files still match their recorded SHA-256, so a later edit to a
   recovered original fails loudly instead of silently diverging from history.

Exemptions are declared in the test itself as `HISTORICAL_RECORDS` and are individually
justified above in §2.2. The set is intentionally small; widening it without adding a row to
this log is not permitted.

---

## 7. Standing provenance rules

1. **`e5dc2e1` is the canonical recovery point** for the three reports. Do not garbage-collect
   it; it is also the only on-disk record of the clean-environment verification.
2. **A recovered original is never edited to match current state.** If a recovered document
   describes a superseded number, that is history. Current numbers belong in the current
   reports.
3. **If a recovery is ever impossible**, the reconstruction must open with the literal heading
   `RECONSTRUCTED REPORT — NOT THE ORIGINAL HISTORICAL VERSION`, and every claim in it must cite
   a file, commit, or command that a reader can run.
4. **A deleted file's references are marked, never silently left dangling.** That is what
   `tests/test_doc_references.py` enforces.

---

## 8. `concept-cbm-guidelines/` — a stray nested clone, removed 2026-10-12 (Session 8)

| | |
|---|---|
| Class | Working-tree contamination |
| Found | Session 8, 2026-10-12, while assembling the freeze |
| Status | **RESOLVED** — gitlink removed from the index, directory deleted |

The working tree contained `concept-cbm-guidelines/`, which is **not** part of this study. It is
a separate git clone of the GitHub remote, tracked in this repository's index as a **gitlink**
(mode `160000`) with **no `.gitmodules` entry**, so `git status` reported it as clean and
`git status --porcelain` never listed it as untracked. It was invisible to every session between
2026-10-10 and 2026-10-12.

**Identification** (recorded so the removal is reversible):

| | |
|---|---|
| Remote | `https://github.com/aminul01-g/concept-cbm-guidelines.git` |
| HEAD | `ee84115ac0445f448f65153d116f3442abf4611b` |
| History | `4d803e1` "Create README.md" → `185b5eb` "Created using Colab" → `ee84115` "docs: add comprehensive README…" |
| Files | `README.md` (2 242 B), `concept_cbm_guidelines.ipynb` (128 812 B) |
| Size | 432 KB |

Both files are **earlier, smaller versions** of files that exist at the top level of this
repository (`README.md` 26 946 B, `concept_cbm_guidelines.ipynb` 131 908 B), and both remain
available from the remote. Nothing was unique to the nested clone.

**Why it mattered.** Session 8's acceptance criterion includes reproducing the study in a clean
environment "without relying on undocumented local files". A directory that git reports as
tracked, is not in `.gitignore`, and cannot be inspected through a normal `git status`, is
exactly the kind of entry that lets a run depend on something a clone would not contain. It also
would have been swept into a `git add -A` archive commit.

**Resolution.** The gitlink was removed from the index and the directory deleted. Recorded as
**PD-30** in `reports/protocol_deviation_register.md`. No result, artifact or configuration
depended on it.

---

## 9. `reports/reproducibility.md` re-opened as a live document, 2026-10-12 (Session 8)

Standing rule 2 above says *"a recovered original is never edited to match current state."*
Session 8 was authorised to do precisely that to one of the three, under an explicit, recorded
exception. This section **is** that record.

| | |
|---|---|
| File | `reports/reproducibility.md` |
| Original blob | `b7e0118179c18f3c9c7a8be72768a82382e292a7` · sha256 `6b999587a519241144b49ef2a5be4521cb1c4b13bfb71d78b6b3cb9b9e0251b2` |
| Frozen part | §§1–11, byte-for-byte, under the new heading *Part A — the v1 run record* |
| Live part | *Part B*, appended: the final frozen protocol, both environments, hashes, commands, resource limits |
| Reason | The Session 8 deliverable list names this exact path as the reproducibility report. Leaving a Session-1 document as the sole file of that name would misdescribe what the repository contains |
| Test change | `tests/test_doc_references.py` — `reports/reproducibility.md` removed from `RECOVERED_HASHES`; the other two remain pinned and are still guarded |
| Recoverable | `git show e5dc2e1:reports/reproducibility.md > reports/reproducibility.md` |

**Why this is an exception and not a regression of rule 2.** The rule exists so that a
historical record is not silently rewritten to match a later state. That risk is addressed here
structurally rather than by prohibition: Part A is preserved verbatim and is separately
hash-checkable (`git show e5dc2e1:… | sha256sum` returns `6b9995…`), the appended Part B is a
distinct section rather than a rewrite, and the change is dated and attributed here. What is
lost is the *automatic* guard against Part A drifting.

**A weaker guard replaces it.** `tests/test_doc_references.py`
(`test_reproducibility_part_a_is_byte_preserved`) asserts that the SHA-256 of Part A still matches
`6b9995…`, computed over **everything in `reports/reproducibility.md` before the Part B marker,
with trailing whitespace stripped** — so an edit inside Part A fails the suite even though the
whole-file pin is gone. Part A's boundary is defined by the *Part B* heading marker in the file
itself, not by a line number in the test.

> **Corrected — Session 9 (2026-10-13).** The sentence above previously named
> `tests/test_session8_freeze.py` and described the guard as hashing *"the file's first 12 193
> bytes."* **Both were wrong.** No such test file exists — the suite contains
> `tests/test_session8_evidence_package.py` — and the guard lives in `tests/test_doc_references.py`
> and is keyed to the Part B marker, not to a byte count. The claim it supports (that Part A is
> byte-pinned) is **true**; only the citation was wrong. See
> `reports/deviation_and_limitation_register.md` PD-45.

The other two recovered reports are untouched: `proposal_compliance_audit.md`
(`36e58a71…`) and `remediation_plan.md` (`f0f32eb8…`) remain pinned, and their known staleness
is still handled by the §1.1 divergence table rather than by editing them.

---

*Produced 2026-10-11. No experimental result, source behaviour, configuration value, or
pre-registration entry was modified. Edits were limited to comments, docstrings, README prose,
one notebook markdown cell, and this log.*

*Updated 2026-10-12 (Session 8): §8 and §9 appended. §8 records the removal of a stray nested
clone and its index entry. §9 records the authorised exception to rule 2 for
`reports/reproducibility.md` only. No recovered report was edited to match a current number.*