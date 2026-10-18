# Deviation and Limitation Register — Final

**Study:** Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness
Audits for Explainable Lesion Triage
**Session:** 9 — proposal compliance and claim correction, 2026-10-13
**Supersedes nothing.** This document is additive to `reports/protocol_deviation_register.md`,
which remains the Session-2/3/8 record and is **unaltered**. Where this document revises an
existing entry, it says so explicitly and the original text stands.

---

## 0. Rules this register operates under

1. **No historical preregistration or result record was altered.** `configs/preregistration.md`,
   `configs/preregistration_v2.md`, `reports/results_test.csv`,
   `reports/primary_comparisons.json`, `reports/feasibility_gate.json` and
   `reports/adjudication/` carry empty `git diff` against their state before Session 9.
   Verified — §7.
2. **Corrections are appended, never substituted.** Where a derived report makes a claim the
   evidence does not support, a dated correction note is appended beneath it. The original text
   is left visible so a reader can see what was believed when and why it changed.
3. **Every deviation is classified** using the Session-2 scheme, unchanged:
   `DEFECT` (a fault), `DEVIATION` (a departure from the stated protocol),
   `POST-HOC` (decided after seeing a result; must be labelled, never presented as
   prespecified), `DISCLOSURE` (a stated limitation), `BLOCKED` (gates the acceptance criterion).
4. **A claim that cannot be tested is not reported as a failed test.** This rule binds every
   entry below.

---

## 1. The five items named in the Session-9 brief

### 1.1 The withdrawn H1 margin — `RETIRED, NOT TESTED`

| | |
|---|---|
| **Existing entry** | PD-11 (`reports/protocol_deviation_register.md`, POST-HOC) |
| **Class** | `POST-HOC (hypothesis withdrawal)` |
| **Status** | `RETIRED, NOT TESTED` — unchanged. Confirmed by `configs/preregistration_v2.md` §7.1 and §7.4. |

**What happened.** Proposal §2.4 H1 specified non-inferiority against a **provisional 0.02
AUROC margin** — *"subject to sample size and advisor review before experimentation."* It was
withdrawn before any non-inferiority test ran.

**Grounds** (`configs/preregistration.md` §5, `reports/feasibility_gate.json`): the measured
paired-bootstrap SE for a `C-Rule` vs `C0` AUROC difference on the official test split was
**0.0285** (unpaired 0.0297; pairing reduced SE by ~4% because the two models' ranking errors
are nearly uncorrelated). A 0.02 margin sits below the resolvable scale at every available
test-set size.

**The withdrawal is itself post-hoc, and disclosed as such.** It was made in the same document
that claims to be written before the run, and its justifying measurement was taken on the
official test split during the debugging phase that §2 of the same document discloses. The
decision is scientifically sound; the timing is not prospective.

**Mandatory wording** (`configs/preregistration_v2.md` §2.5):

> The 0.02 margin was withdrawn before testing. The observed C3−C0 difference is −0.0477 (95% CI
> −0.1190 to +0.0107). **It is false to say the margin was tested, that H1 was met, that it
> failed, or that the margin was not reached.**

**Why it was not restored.** Restoring 0.02 would retrofit a confirmatory test onto a decision
withdrawn before any test ran. A **prospective sizing** is given instead — the only use of the
number that does not manufacture a result:

| Margin | Outcome | n for 80% power | Attainable at n = 80? |
|---|---|---|---|
| 0.02 | **`refuted`** — the point estimate −0.0477 is already beyond −margin | 1354 | no |
| 0.05 | `not_demonstrated_inconclusive` | 217 | no |
| 0.10 | `not_demonstrated_inconclusive` | 54 | yes |
| 0.15 | `demonstrated` | 24 | yes |

The smallest attainable margin at n = 80 is **0.10**.

**Standing prohibition** (`configs/preregistration_v2.md` §7.4): non-inferiority testing is not
performed in v2. Any margin below the resolvable scale would be unfalsifiable. Should a future
dataset support one, it enters as a new protocol with its own pre-specified margin, **not as a
reinstatement here**. See §3, PD-44, for the one place the number reappears under a new label.

---

### 1.2 The C2/C3 contrast — `NOT IDENTIFIABLE`, for two independent reasons

No single existing entry carries this; four do (PD-22 through PD-25). Consolidated here.

| | |
|---|---|
| **Existing entries** | PD-22 (`DEFECT, corrected`), PD-23 (`DISCLOSURE`), PD-24 (`STRUCTURAL LIMIT`), PD-25 (`POST-HOC, self-disclosing`) |
| **Class** | `DEFECT` + `DISCLOSURE` + `STRUCTURAL LIMIT` + `POST-HOC` |
| **Status** | PD-22 corrected; PD-23 disclosed; PD-24 standing; PD-25 self-disclosing. Binding label `H2 NOT IDENTIFIABLE` — **unchanged, and confirmed not lifted by the A16 rerun.** |

**Ground (i) — PD-22, `DEFECT, corrected`.** v1 §3 defined `C2` as *"the identical pipeline with
the guideline text withheld."* Withholding the text did not make the arm unconstrained: the
seven checklist criteria remained in the candidate list, in the instruction *"aiming for the
SMALLEST set that still covers **the guideline's criteria**"*, and in a worked example listing
all seven names. The v1 `C2`–`C3` contrast *"measured almost nothing about guideline
conditioning, and its label misdescribed what was measured."* Corrected by
`configs/preregistration_v2.md` §10.2 A13; v1 banks and logs preserved unchanged in
`concepts/historical/`.

**Ground (ii) — PD-23, `DISCLOSURE`.** C3 vs C2 differs on **`guideline_supplied`**, **`generation_mode`**
and **`seed_bank`**. `conditions.contrast` computes this before results are read. The contrast
estimates their joint effect and *"may not be described as the effect of guideline
conditioning."* Two attribution arms each isolate one factor: `X1` (edit, no guideline) and
`X2` (author, with guideline).

**Ground (iii) — PD-24, `STRUCTURAL LIMIT`.** Derm7pt's only concept annotations are the
seven-point checklist columns — 7/7 criteria available, **0 of 7077 cells missing**, no other
concept annotations. Every evaluable bank on this dataset is therefore a subset of the
guideline's criteria, whatever the agent is told. *"Unconstrained can only mean unconstrained in
its **selection**, never in its **vocabulary**. This is not repairable by prompt
engineering."*

**Ground (iv) — the comparator does not exist.** Under the corrected case set, **C2's committed
bank is empty.** 66 of 69 authored concepts have no annotated counterpart in Derm7pt and cannot
be supervised; the 3 that resolved all failed pruning rule R2. Reported `UNEVALUABLE`; **no
substitute bank is used**, where the v1 fallback `bank or concept_ids` would have silently
turned the empty bank into a seven-concept bank (A14).

**PD-25, `POST-HOC, self-disclosing`.** RQ2 was revised to RQ2′, estimating the guideline's
effect *within a fixed procedure* (`X1` vs `C3`, `X2` vs `C2`). *"PD-05's binding label — `H2:
NOT IDENTIFIABLE` — is unchanged."*

**Current measured state** (`reports/prospective_v2/comparisons.json`):

| Contrast | Reported | Why |
|---|---|---|
| RQ2′ `X1` vs `C3` | **unavailable** | Identical banks. The difference is identically zero by construction — *"an identity, not a result."* |
| RQ2′ `X2` vs `C2` | **not available** | C2 has no bank. |

**What is established instead.** The guideline's effect **on what the agent authors**:
`X2` vs `C2` = **+6.0 annotated concepts per draw** (6.30 vs 0.30), **10/10** paired draws favour
the guideline, Wilcoxon signed-rank p = **0.00195**, sign test p = **0.00195**, agreeing at
α = 0.05. Plus the coverage disjunct on genuinely distinct banks: **2/7 → 3/7** (0.286 → 0.429),
redundancy 0.0334 → 0.1338, below the full seven-concept bank's 0.1095.

**Caveat that travels with it.** The effect is **seed-level**. Seeds resample the training
procedure, not the case set. The test bounds reproducibility of the procedure; it cannot bound
generalisation to new lesions.

---

### 1.3 The control redesign — `NEW ENTRY, PD-37`

| | |
|---|---|
| **Gap found** | **`configs/preregistration_v2.md` §10.2 A15 has no entry in `reports/protocol_deviation_register.md`.** The register was committed at `f185852` in the same commit that created the v2 pre-registration containing A13–A15, and was modified twice afterwards (`174e0b0`, `12d68c8`) without acquiring one. The most consequential protocol change in the study was never registered. |
| **Class** | `DEVIATION (pre-registered estimand replaced)` |
| **Status** | **`PRE-EVALUATION`; registered now; amendment itself unchanged** |

**What was replaced.** The v1 §6.2 `targeted − matched-random` endpoint and the v1 §11 control
definition (*"100 matched random controls per condition, each selecting exactly as many concepts
per case as the targeted intervention did"*).

**Why (F5, measured).** The control **does not measure the same intervention as the treatment**,
so it is not a control. Measured on the superseded v1 split: targeted +0.1661, control +0.1271
(of which correction +0.1040, reinforcement +0.0270), endpoint +0.0411 — **share of the endpoint
supplied by the non-exchangeable component ≈ 69%**, `control_noop_rate` **0.5837**. The control
was a no-op whenever it happened to land on a concept the model already predicted correctly.

**A15's replacement.** The **corrective-vs-decoy symmetry contrast**. Treatment = correct one
uniformly-drawn concept the model got **wrong**. Control (decoy) = corrupt one uniformly-drawn
concept the model got **right** to a uniformly-drawn non-annotated level. Both arms apply
exactly one intervention with uniform selection, so contrast = 0 **iff** the head's output does
not respond to the concept vector at all. The null is exact. Direction upward.

**What was preserved.** *"No v1 `targeted − random` number is deleted, suppressed, or
re-labelled."* The v1 endpoint is still computed and still reported, labelled
`retained_historical`; its A14 numbers stand as recorded in
`reports/interventions_v2/faithfulness_v2.csv` (`v1_paired`, `v1_ci_low`, `v1_ci_high`,
`v1_ci_excludes_zero`, `v1_reinforcement_share`).

**Relationship to A10.** A10 (pre-registered before implementation, commits `4225531` →
`7316df2`) added an exchangeable single-concept contrast as a **secondary**. A15 states the two
are distinct: *"This is not the A10 secondary, and does not replace it — A10 stays."*

**Multiplicity** (`configs/interventions_v2.json`, binding): Primary = classification AUROC +
`corrective_vs_decoy_symmetry`, size 2, fixed in advance, no correction. Secondary = A10
single-concept contrast, v1 `targeted − random`, displacement-matched symmetry, size 3,
**Holm, α = 0.05**.

**Three disclosed limits.**

1. **The design choice saw outcome data.** A15 §4: the pilot ran on the superseded v1 split and
   had already reported +0.158. *"The design choice saw outcome data, and that is recorded here
   rather than buried."*
2. **Interventions are off-manifold.** A15 §6 records this as *"an undisclosed defect this
   amendment does NOT fix"*: interventions write a **hard one-hot** into a head trained on
   **soft** distributions (mean max-probability 0.806, mean L1 displacement 0.749). Measured
   with a displacement-matched robustness arm; disclosed; **not fixed**.
3. **Eligibility is bank-dependent.** 0.8375 at seven concepts, 0.688 at three. The
   pre-committed A10 power warning was borne out.

**Verdict this produced.** The pre-registered endpoint is **invalid, not null** — 0/10
conditions excluded zero after Holm, but the endpoint could not have detected an effect. The
A15 endpoint **confirms** the faithfulness claim: +0.2816 [+0.1622, +0.4042], n = 55, zero
excluded in **10/10** conditions. Both facts are reported; neither replaces the other.

---

### 1.4 Missing localization — `INCOMPLETE`, not merely absent

| | |
|---|---|
| **Existing entry** | PD-20 (`DISCLOSURE`), plus the §6.6 deviation in v1 §12 |
| **Class** | `DEVIATION (proposal §6.6)` + `DISCLOSURE` |
| **Status** | `DISCLOSED, and graded INCOMPLETE by the study's own gate` |

**What happened.** Proposal §6.6 requires concept localization. Derm7pt has **no lesion masks
and no attribute-level region annotations**. The trace records localization as explicitly
unavailable rather than fabricating evidence.

**What `reports/localization_evaluation.md` establishes** (2026-10-12), refining PD-20:

> **Verdict: O6 item 4 (localization) is INCOMPLETE.**

| Level | Status |
|---|---|
| Lesion localization | **`unavailable`** |
| Attribute localization | **`incomplete`** — a distinct, weaker status |

Both are recorded with their own reasons in **all 80** traces, each with `evidence: null`, and
each separately checked. §6.6 requires lesion-level and attribute-level localization to be
**distinguished**; conflating them is *"the specific failure §6.6 names"*, so the distinction is
preserved in the record even though both levels are empty.

**Structural reason.** The backbone emits a **pooled 2048-d vector**. No spatial tensor exists
and no hooks are installed, so there is nothing to attribute to.

**What is not measured and must not be.** Lesion-overlap metrics (IoU, pointing accuracy),
attribute-region overlap. *"No number for any of these appears in this report, and none
should."*

**Verdict.** O6 is **partial**. Its acceptance-gate grade is INCOMPLETE, and
`reports/experiment_status_table.md` §2 grading O6 "complete" while its own §6 records item 4
as unavailable is an internal contradiction in one generated file. Corrected — see §5.

---

### 1.5 Omitted narrative rendering — `CORRECTED: rendering WAS implemented`

| | |
|---|---|
| **Existing entry** | PD-20 (`DISCLOSURE`, "No narrative rendering") |
| **Class** | `DEFECT (claim accuracy)` — the omission claim is itself false |
| **Status** | **`PD-20's narrative clause is SUPERSEDED. Rendering was implemented.** |

**What PD-20 said.** *"No narrative rendering | Sec. 6.7 | Decision D5. Emitting the structured
record only removes the risk of an unsupported prose claim."* Correctly disclosed **at the time**.

**What is true now.** Deterministic narrative rendering **was implemented**, in commit
`164b10a` (*"feat(confirmatory): the corrected-case-set prospective evaluation and its trace
audit"*). Verified directly against the artifact:

- **80 of 80** traces in `reports/prospective_v2/explanation_traces.jsonl` carry a populated
  `narrative` block.
- `renderer: deterministic_template_v1`.
- **16 sentences** per trace.
- Every sentence carries an explicit **`fields`** list naming the structured record entries it
  draws from — `["case_id", "prediction.class_name", "prediction.probability_of_melanoma",
  "prediction.target_class_logit"]`, and so on. This is the mechanism that makes the narrative
  checkable rather than merely present.
- A `scope_note` and a `provenance` block accompany it.
- `explain.validate_narrative` checks 6 properties per trace; the suite is 40 checks total.

**What this invalidates.** Four statements in the current record are false:

| Location | Statement | Correction |
|---|---|---|
| `reports/rq_adjudication.md:154` | *"without unsupported narrative claims \| **confirmed vacuously** — no narrative is emitted at all"* | A narrative **is** emitted, deterministically, from validated records only, and 6 of the 40 checks validate it. The clause is **testable**, and it passes. |
| `README.md:439` | *"No narrative rendering, no localization — both unavailable, both recorded as such."* | Narrative is rendered; **only localization is unavailable.** |
| `reports/experiment_status_table.md:86` | narrative "unavailable" | same correction. |
| `concepts/bank_generation_v2.json` / H5 | — | unaffected; the *manual* audit is still not performed. |

`reports/rq_adjudication.md` contradicts **itself**: line 154 says no narrative is emitted;
line 160 of the same file says *"A deterministic narrative is rendered from validated records
only, so it cannot introduce an observation the record does not contain."* Line 160 is correct.

**What this does *not* change.** RQ5's verdict stays **`not_confirmed`**. The reason moves, but
does not soften: the third clause — *"accurately reflects the model's concepts"* — remains
unestablished, and no manual accuracy audit was performed
(`human_review.status = not_performed`). The clause that moves from *vacuously confirmed* to
*confirmed on the automated checks* was never the load-bearing one.

**Why this matters beyond bookkeeping.** A "confirmed vacuously" reading is a claim about a
system that emits nothing. Had it stood, it would have credited the study with satisfying §6.7
by omission. The system does emit prose; the credit is because the prose is a deterministic
function of validated records, which is a different and better reason — but a reason that had to
be measured rather than assumed.

---

## 2. Full standing deviation census

PD-01 through PD-36 are recorded in `reports/protocol_deviation_register.md` and are carried
here unchanged. Condensed index:

### DEFECT

| ID | Title | Status |
|---|---|---|
| PD-01 | `Argenziano et al. (1998)` carried an unverified citation while underpinning the score weighting | `RESOLVED` — DOI `10.1001/archderm.134.12.1563`, PMID 9875194 |
| PD-02 | Official split index files read with the wrong key (1339 of 1011 assignments differ; one melanoma silently discarded) | `RESOLVED` — **every v1 number superseded** |
| PD-03 | The guideline conditioning variable is a code artifact, not a clinical document | **`OPEN`** — criterion names only; no definitions |
| PD-04 | `C-Rule` reads the dataset's score field rather than re-applying the published rule | **`OPEN`** — *"our learned bottleneck came within X of the published seven-point rule" is not supported by this baseline* |
| PD-05 | **BLOCKED** — guideline conditioning is not identifiable as an independent variable | **`OPEN — BLOCKING`** |
| PD-22 | the v1 `C2` arm was guideline-derived, not unconstrained | `DEFECT, corrected` (A13) |
| PD-26 | the v1 edit log cannot distinguish the two arms | `DEFECT, corrected` (EDIT_LOG_FIELDS_V2) |
| PD-27 | schema failures destroyed their own evidence | `DEFECT, corrected` (`calls_v2.jsonl`) |
| PD-29 | two pre-registered analyses had never been executed (S-f, S-g) | `RESOLVED for S-f; PARTIAL for S-g` (A16) |
| PD-30 | a stray nested clone was tracked as a gitlink | `DEFECT, resolved` |
| PD-31 | the adjudication emitted pointers to files that do not exist | `DEFECT, corrected` — **see PD-41, the fix is incomplete** |
| PD-32 | `comparability_audit.md` §9 recorded a sensitivity analysis as not yet run | `DEFECT, corrected` |
| PD-33 | S-b and S-e were computed but never written | `DEFECT, corrected` |
| PD-34 | the first implementation of S-g produced an in-sample number | `DEFECT, caught and corrected` |
| PD-35 | a checkpoint round-trip was wrong in a way that looked plausible (0.164 in class-1 probability) | `DEFECT, caught by verification` (now agrees to 2e-7) |

### DEVIATION

| ID | Title | Status |
|---|---|---|
| PD-06 | Nine cases carry a clinical image in the dermoscopic column | `RESOLVED` — pool 616 → 609; **the v2 protocol's "melanoma count (1)" disclosure is wrong, it is 3** |
| PD-07 | `case_id` was never a patient identifier, and is not one | **`OPEN`** — patient-level independence cannot be established |
| PD-08 | A grouping variable is present in the data; no split respects it | **`OPEN`** — 79/79 primary test cases share a prefix with train |
| PD-09 | ResNet-50 instead of a vision-language encoder | `carried from v1 §12` — retained, not re-litigated |
| PD-10 | BUSI, CBIS-DDSM, ISIC 2018 retired | `carried from v1 §12` — no two-domain contribution claimed |

### POST-HOC

| ID | Title | Status |
|---|---|---|
| PD-11 | `H1` non-inferiority withdrawn; the 0.02 AUROC margin retired | **`RETIRED, NOT TESTED`** — §1.1 above |
| PD-12 | `H2` relabelled to its stated estimand; classification proxy renamed `H2_classification` | applied (A3) |
| PD-13 | §5.4 inconsistency strategy C chosen after the first run | applied (A1) — the justification is a property of the annotations, but the ordering is not prospective |
| PD-14 | Vascular encoding corrected after observing a 5.2% reconstruction failure | applied (A2) — ≈0.009 AUROC of the gap; the headline negative result is unaffected |
| PD-15 | Exchangeable faithfulness contrast added as a secondary endpoint | applied (A10), pre-registered before implementation |
| PD-16 | Guideline-sensitivity experiment; A11's determinism premise falsified by A12 | **`OPEN`** — `agent_cache.json` is the sole anchor making the banks reproducible |

### DISCLOSURE

| ID | Title | Status |
|---|---|---|
| PD-17 | Official test split executed ~5× during debugging before preregistration | disclosed — **retired from the primary endpoint, reporting-only** |
| PD-18 | Option C selection effect | disclosed — prevalence rises ~24% → ~28%; **every concept metric and intervention number in the primary split describes internally-consistent cases only** |
| PD-19 | `C-Rule` and `oracle` added beyond §6.5 | disclosed and labelled |
| PD-20 | No narrative rendering; no localization section | **localization: standing, graded INCOMPLETE (§1.4); narrative: SUPERSEDED (§1.5)** |
| PD-21 | 5 seeds cannot attain α = 0.05 by Wilcoxon signed-rank (floor p = 0.0625) | carried into v2 §8.3; v2 uses 10 seeds (floor 0.00195) |
| PD-23 | `C2` and `C3` differ on three factors, not one | disclosed (§1.2) |
| PD-24 | the unconstrained arm is bounded by the annotation vocabulary | structural limit (§1.2) |
| PD-25 | RQ2 revised to RQ2′ | post-hoc, self-disclosing (§1.2) |
| PD-28 | the pruning rules, not the agent, determine most of the reported bank | **measured** — R2 removes 4 of 7 annotated concepts |

### New in Session 9

See §3.

---

## 3. New entries, Session 9

**PD-37** through **PD-48**. Twelve entries, none of which existed in
`reports/protocol_deviation_register.md` before this session.

### PD-37 — The A15 control redesign was never registered
**Class** `DEVIATION (governance)` · **Found** Session 9 · **Status** `OPEN — registered here`
`configs/preregistration_v2.md` §10.2 A15 — the single most consequential protocol change in the
study — has no entry in the deviation register. The register was committed in `f185852`
alongside the amendment that introduced it and was modified twice afterwards without acquiring
one. Full detail in §1.3.

### PD-38 — "No narrative rendering" is false; RQ5's narrative clause is not vacuous
**Class** `DEFECT (claim accuracy)` · **Found** Session 9 · **Status** `OPEN — corrected in prose; source files need regeneration`
Four statements assert that no narrative is emitted. 80 of 80 traces carry a populated 16-sentence
deterministic narrative with per-sentence field provenance. Full detail in §1.5.
**Correction route:** `build_adjudication.py` should re-emit RQ5's clause-2 status as
`confirmed_on_automated_checks` rather than `confirmed_vacuously`, and
`experiment_status_table.md` should read `rendered (deterministic, 80/80)` rather than
`unavailable`.

### PD-39 — README states the opposite of its own adjudicated finding, 96 lines apart
**Class** `DEFECT (internal contradiction)` · **Found** Session 9 · **Status** `RESOLVED`
`README.md:167-168` — inside the Session-4 update blockquote — states *"Measured answer to RQ2′:
**no detectable guideline effect** — the editing arm returns the same bank with and without the
guideline."* `README.md:71-85` states *"**10 of 10 paired draws favour the guideline. Wilcoxon
p = 0.00195, sign test p = 0.00195.**"*
The second is correct. The first is the pre-adjudication reading, which
`reports/hypothesis_adjudication.md:83-84` explicitly retracts: *"That reading is wrong."*
**Corrected in Session 9** — the blockquote's RQ2′ sentence is marked superseded in place.

### PD-40 — A retracted statistic is still live in the README
**Class** `DEFECT (stale claim)` · **Found** Session 9 · **Status** `RESOLVED`
`README.md:375` carries *"The variants' distributions overlap (P(real = none) = 1.00), so no
guideline effect is detectable."*
The paired value is **0.00** (`reports/agent_sensitivity.json` → `p_real_same_as_none: 0.0`;
`reports/agent_sensitivity.md:36`; `reports/original_results_reproduction.md:129-137`), and the
clause was rewritten to "RESPONDS TO SOME GUIDELINE". README still carries both the pre-correction
number and the pre-correction inference. **Corrected in Session 9.**

### PD-41 — PD-31's fix is incomplete: the Session-6 adjudication bundle still has 10 dangling pointers
**Class** `DEFECT (governance)` · **Found** Session 9 · **Status** `RESOLVED` (pointer); the underlying claim in PD-31 is **overstated**
PD-31 states *"the Session 6 bundle was regenerated so the pointers are valid there too."*
Verified: all **ten** `analysis` pointers across `reports/adjudication/verdicts.csv`,
`hypothesis_verdicts.json` and `rq_verdicts.json` still resolve under `reports/adjudication/`,
where **no markdown document exists** — the documents live one level up, at
`reports/hypothesis_adjudication.md` and `reports/rq_adjudication.md`. The fix landed in
`scripts/build_adjudication.py` and in the guard; the Session-6 **artifacts** were not
regenerated. The operative bundle `reports/adjudication_v2/` is clean — all 10 pointers resolve
to `reports/<name>.md#hN`.
**Aggravating factor:** `README.md:94` directs readers to `reports/adjudication/` — the broken
bundle — and never mentions `reports/adjudication_v2/`. **Repointed in Session 9.**

### PD-42 — The adjudicated H4 record makes the equivalence claim its field name forbids
**Class** `DEFECT (claim accuracy)` · **Found** Session 9 · **Status** `OPEN — in a machine-readable verdict bundle`
`reports/adjudication_v2/hypothesis_verdicts.json` → `H4.detail.no_equivalence_claim` reads:

> *"Pruning is confirmed to be **nearly free** in classification terms and to reduce compactness
> 7 -> 3 concepts, but it is NOT shown to be equivalent to not pruning…"*

The field's own name declares the prohibition; its content makes the prohibited claim before
contradicting it. The same phrasing was flagged in `reports/statistical_analysis_report.md:142`
as *"The superseded README read this as 'pruning is nearly free'. It is not an equivalence
finding."*
**The scientifically correct reading is adjacent in the same record**:
`H4.detail.equivalence_check.outcome = "inconclusive_interval_too_wide"`. That is what should be
quoted. `build_adjudication.py` should be amended so the `no_equivalence_claim` field carries no
equivalence-flavoured clause.

### PD-43 — H5's `checks_per_trace` records the superseded harness
**Class** `DEFECT (stale metadata)` · **Found** Session 9 · **Status** `OPEN`
`hypothesis_verdicts.json` → `H5.detail.automated.checks_per_trace = 12`, alongside
`prospective: {n_audited: 80, n_passed: 80}`. The 80/80 figure comes from the **40-check**
replacement suite. Mutation testing showed the 12-check harness detected only **11.5%** (40/349)
of single-field display mutations, missing 17 of 19 mutation types
(`reports/explanation_trace_audit.md`). A reader taking `checks_per_trace: 12` with `n_passed: 80`
would credit the superseded harness with the strengthened result.

### PD-44 — The retired 0.02 AUROC margin reappears as H4's equivalence margin
**Class** `POST-HOC (margin reuse)` · **Found** Session 9 · **Status** `DISCLOSED`
`configs/preregistration_v2.md` §7.4: *"Non-inferiority testing is not performed in v2 … The
retired 0.02 margin must not reappear."*
`hypothesis_verdicts.json` → `H4.detail.equivalence_check.margin = 0.02`.
**The record discloses the reuse honestly**, which is why this is a disclosure and not a defect:
`margin_source` reads *"the 0.02 AUROC resolution the protocol declares unattainable on this
split; used here as the smallest difference this test set could be expected to detect, not as a
clinical margin."*
Two different quantities — a **performance margin** and a **measurement resolution** — happen to
share the value 0.02. The reuse is legitimate in that reading and the outcome
(`inconclusive_interval_too_wide`) is the correct one, but a reader scanning for "0.02" will
find it in two places with opposite meanings. Registered so the collision is on the record.

### PD-45 — Documentation reference defects
**Class** `DEFECT (documentation)` · **Found** Session 9 · **Status** `RESOLVED`
Four broken references, all corrected in Session 9:

| Location | Was | Now |
|---|---|---|
| `reports/agent_workflow_audit.md:37` | `data/Derm7pt/release_v0/meta.csv` | `data/Derm7pt/release_v0/meta/meta.csv` |
| `reports/artifact_recovery_log.md:288` | `tests/test_session8_freeze.py` (does not exist) | the actual file, `tests/test_session8_evidence_package.py` — **and the claim it supports is not enforced by any test**; the note says so |
| `reports/dataset_audit.md:162`, `reports/guideline_provenance_audit.md:156` | `file.py::test_name` where the test is a class method | `file.py::TestClass::test_name` |
| `reports/model_architecture_audit.md:40` | same | same |

### PD-46 — Three inconsistent counters in the README
**Class** `DEFECT (documentation)` · **Found** Session 9 · **Status** `RESOLVED`

| Location | Said | Actual |
|---|---|---|
| `README.md:184`, `:233` | "**Fourteen** stages" / "All 14 stages succeeded" | **15** stages, 15/15 success (`reports/experiment_run_manifest.json` → `stage_status_counts = {"success": 15}`; `reports/reproducibility.md` §B2.1 "15 / 15 success") |
| `README.md:214` | "565 passed" | **568** |
| `README.md:340` | "tests/ 379 tests" | **568** |

The README contradicted itself on the test count twice (`565` and `379` in the same file).

**Not a defect, recorded so it is not mistaken for one.** `reports/prospective_experiment_report.md`
and `reports/experiment_status_table.md` both record **13 of 13** stages, while the final ledger
records 15. Both are correct: those two documents are rendered *before* the `result_set_comparison`
and `tests` stages run — the status table says so in terms — *"13 of 13 stages completed at the
moment this report was generated (the ledger records the rest; the report and test stages run after
it by design)"*. They are point-in-time renderings, not stale numbers.

### PD-47 — The status table renumbered the proposal's objectives away from the proposal's scheme
**Class** `DEFECT (claim accuracy)` · **Found** Session 9 · **Status** `RESOLVED` (table corrected; generator needs the same fix)
`reports/experiment_status_table.md` §1 is headed *"Objectives (proposal §2.2)"* and presents seven
rows numbered O1–O7 — but the rows are not the proposal's objectives:

| Proposal §2.2 | What the status table's row of that number actually said |
|---|---|
| O1 — structured guideline-referenced schema | "guideline-grounded concept bank curated by a logged agent" |
| O2 — logged agent workflow, all five actions | "bottleneck models trained on that bank" |
| O3 — train comparable CBMs, three regimes | "comparison against fixed and unconstrained banks" |
| O4 — evaluate using only available annotations | "intervention-based faithfulness with matched controls" |
| O5 — faithfulness via masking/correction vs matched random controls | "guideline coverage per bank" |
| O6 — explanation trace | "per-case explanation traces with consistency checks" |
| O7 — release reproducible artifacts | "reproducible pipeline, environment and artifacts" |

**The two schemes share only O6 and O7, and O6/O7 happen to coincide by accident of position.**

The practical damage: every objective row except the last two was graded `complete` against the
wrong requirement. Under the old numbering, "**O5** — guideline coverage per bank: `complete`"
reads as a claim about the proposal's O5 — the faithfulness objective, whose status is materially
more complicated (both endpoints retained, primary redesigned pre-evaluation, a control with a
measured no-op rate). And "**O4** — intervention faithfulness: `complete`" sat in the row a reader
would map to *"evaluate using only available annotations"*. A reader cross-walking the table
against `reports/final_proposal_compliance_matrix.md` would have found four of seven rows
describing a different thing than the matrix says.

The same table also graded **O6 "complete"** while its own §6 recorded O6 item 4 (localization) as
unavailable — an internal contradiction within one generated file.

**Corrected.** §1 of the table now follows the proposal's §2.2 numbering, grades O1 and O6
**partial**, and carries a dated note recording the old scheme. **The generator must be amended
too** (`scripts/render_experiment_report.py` or whatever writes §1), or the next run will
reintroduce the old scheme.

### PD-48 — A section reference in the S-g artifact points at the wrong section
**Class** `DEFECT (documentation)` · **Found** Session 9 · **Status** `OPEN — cosmetic`
`reports/prospective_v2/unfiltered.json` describes the inconsistency filter as *"Sec. 5.2
inconsistency filter DISABLED"* in its `pool.source` field. The filter is specified in proposal
**§5.4** ("Month 1 Derm7pt inconsistency decision"), and the proposal's §5.2 is the breast-ultrasound
track. Every other artifact uses §5.4 correctly. Content is unaffected; the cross-reference is not.

---

## 4. What is deliberately left unaltered

| Record | Why |
|---|---|
| `reports/proposal_compliance_audit.md` | A frozen Session-7 audit. Its verdicts (RQ3 "Null", H5 "Met", RQ5 "Yes", H3 "Tested — null", RQ2 "No") are superseded but are the record of what was believed on 2026-10-10. Superseded by `reports/final_proposal_compliance_matrix.md`, not rewritten. |
| `reports/research_recovery_baseline.md` | An explicit point-in-time snapshot, including its stale "20/20 pass" figures. Labelled as a snapshot where it is cited. |
| `reports/adjudication/` | The Session-6 bundle. Its numbers match the v2 bundle; its pointers dangle. Retained unaltered; PD-41 records why; `README.md` now points at `adjudication_v2/`. |
| `reports/results_test.csv`, `primary_comparisons.json`, `feasibility_gate.json` | The v1 result set. Superseded by PD-02/PD-06 but retained with digests recorded in `reports/result_set_comparison.md`, and the run ledger fails if either changes. |
| The v1 tables in `README.md` | Marked superseded in place, not deleted. A reader should be able to see what the first run claimed and why it changed. |
| `concepts/historical/` | v1 banks and edit logs, hash-pinned. The evidence for PD-22 and PD-26. |

---

## 5. Open items after Session 9

| ID | Item | Severity |
|---|---|---|
| PD-03 | The guideline conditioning variable is a code artifact with criterion names and no definitions. **This is the weakest link in the entire reference chain** — see §6. | High |
| PD-04 | `C-Rule` reads the dataset's score field rather than re-applying the published rule. Any "came within X of the published rule" sentence is unsupported. | Medium |
| PD-05 | **BLOCKING.** Guideline conditioning is not identifiable as an independent variable. Not resolvable with this pipeline. | **Blocking** |
| PD-07 | Patient-level independence cannot be established. | Medium |
| PD-08 | A grouping variable exists; no split respects it. 79/79 primary test cases share a prefix with train. | High |
| PD-16 | The agent stage is not bit-reproducible; `agent_cache.json` is load-bearing. | Medium |
| PD-38 | `build_adjudication.py` and `experiment_status_table.md` still emit the false "no narrative" claim. | Medium |
| PD-42 | `hypothesis_verdicts.json` H4 still carries "nearly free" in a field named `no_equivalence_claim`. | Medium |
| PD-43 | `hypothesis_verdicts.json` H5 still records `checks_per_trace: 12`. | Low |
| PD-47 | The generator behind `experiment_status_table.md` §1 still writes the **old, wrong** objective numbering; only the rendered file was corrected. | **High** — reintroduces on next run |
| PD-48 | `unfiltered.json` cross-references §5.2 where the proposal's filter is §5.4. | Low |
| — | No manual or expert accuracy audit of explanations (`human_review.status = not_performed`). | High |
| — | No localization (lesion `unavailable`, attribute `incomplete`). | High |

---

## 6. Literature and guideline citation audit, re-run 2026-10-13

Method unchanged and deliberately restrictive: **exact-identifier resolution only**; bibliographic
search is not permitted. The method note records why — search *"returned a 2026 SSRN paper for
Koh 2020, a 2022 follow-up for Adebayo 2018, and a laser-physics paper for a guessed Oikarinen
arXiv id."* Title, first author and year must all agree before a reference is marked VERIFIED.
Sources: CrossRef REST, arXiv API, PMLR proceedings index.

**Status: 11 of 14 verified, 3 unverified.** No change from the Session-1 audit; re-run
confirms it rather than revising it.

| Verified (11) | | Unverified (3) |
|---|---|---|
| ConceptCLIP — `10.1038/s41551-026-01764-x`, arXiv 2501.15579 | Kawahara — IEEE JBHI 2019 | **Oikarinen** — no resolvable identifier |
| Napoles — *Sci. Rep.* 2026 | BUSI — *Data in Brief* 2020 | **BI-RADS** — no resolvable identifier |
| MedCBR — CVPR 2026 Findings | CBIS-DDSM — *Sci. Data* 2017 | **ISIC** — no resolvable identifier |
| Thapa — AMAI@MICCAI 2026 | Koh — ICML 2020 | |
| CBVLM — arXiv | Adebayo — NeurIPS 2018 | |
| Argenziano — `10.1001/archderm.134.12.1563`, PMID 9875194 | | |

**The three unverified are the guideline sources**, which is the pattern that matters:

> **The weakest link in this study's reference chain is not an unverified paper. It is that
> there is no verifiable clinical-guideline document behind the conditioning variable at all.**

PD-03 records that `configs/guidelines/derm7pt_seven_point.md` is written from a `GUIDELINE_TEXT`
literal on every run, carries criterion **names** only, and omits the atypical-vascular rule that
determines concept level 2. The seven-point *checklist* is therefore grounded in a resolved
citation (Argenziano 1998, PD-01) and in the dataset's own `seven_point_score` field, which agrees
with the encoding on 1010/1010 cases. But the **file the agent reads** is a code artifact, not a
clinical document, and it cannot be checked against a guideline by anyone.

**Consequence for the manuscript.** The guideline-conditioning claim must be scoped to what the
conditioning variable actually is: *"a byte-stable criterion-name list authored in this
repository, derived from the seven-point checklist."* It is not *"a clinical guideline."* Any
sentence that reads otherwise is unsupported, and the same applies to the concept bank entries'
`guideline_reference` fields.

---

## 7. History-integrity verification

Produced to demonstrate that nothing historical was altered to conceal a deviation.

```
git diff --stat -- configs/preregistration.md        → (empty)
git diff --stat -- configs/preregistration_v2.md     → (empty)
git diff --stat -- reports/results_test.csv          → (empty)
git diff --stat -- reports/primary_comparisons.json  → (empty)
git diff --stat -- reports/feasibility_gate.json     → (empty)
git diff --stat -- reports/adjudication/             → (empty)
git diff --stat -- reports/proposal_compliance_audit.md → (empty)
```

Commit history for the pre-registrations:

| File | Last commit | Meaning |
|---|---|---|
| `configs/preregistration.md` | `507eb58` — *A11's determinism premise was falsified* | A1–A12 recorded prospectively, before the run they governed |
| `configs/preregistration_v2.md` | `174e0b0` — *the prospective_v2 rerun, the two missing analyses, and the run ledger* | A13–A16 recorded before their evaluations |

**Session 9 modifies documentation and derived reports only.** No preregistration, no result
record, no adjudication artifact, and no audit record was rewritten. Corrections are appended as
dated notes with the original text visible beside them.

### 7.1 Extended to the full historical set, verified after Session 9

```
git diff --stat -- configs/                     -> (empty)
git diff --stat -- reports/results_test.csv     -> (empty)
git diff --stat -- reports/primary_comparisons.json -> (empty)
git diff --stat -- reports/feasibility_gate.json    -> (empty)
git diff --stat -- reports/adjudication/        -> (empty)
git diff --stat -- reports/adjudication_v2/     -> (empty)
git diff --stat -- reports/prospective_v1/      -> (empty)
git diff --stat -- reports/prospective_v2/      -> (empty)
git diff --stat -- reports/interventions_v2/    -> (empty)
git diff --stat -- concepts/                    -> (empty)
git diff --stat -- reports/proposal_compliance_audit.md -> (empty)
git diff --stat -- reports/research_recovery_baseline.md -> (empty)
git diff --stat -- reports/hypothesis_adjudication.md    -> (empty)
git diff --stat -- reports/statistical_analysis_report.md -> (empty)
git diff --stat -- reports/experiment_run_manifest.json  -> (empty)
```

---

## 7.2 Session-10 additions — the independent audit

The independent audit of 2026-10-13 (`reports/final_independent_audit.md`) re-derived the primary
metrics from an isolated tree and registered five further defects. All are **reporting surface,
packaging or generator robustness**; none alters a measurement, and no experiment was re-run.
Full evidence, commands and reproduction: `reports/final_independent_audit.md`.

### PD-49 — A superseded result row was live in two unlabelled documents
**Class** `DEFECT (claim accuracy)` · **Found** Session 10 · **Status** `RESOLVED`
`README.md:50` reported the `C1_nn` row as `0.7391 / 0.0136 / 0.6214` — the **`prospective_v1`**
values — inside the table this README labels *"the corrected, prospective result"* and states is
the one whose v1 numbers are superseded. `reports/comparability_audit.md:58` carried the same row
and additionally asserted *"The artifact value is correct"* while naming
`reports/prospective_v1/results_test.csv` as its source. Neither document was marked superseded.
`comparability_audit.md:77` separately still reported the **PD-39-retracted**
`X1 vs C3 = +0.0000` as *"the effect of the guideline"*, and the paragraph below it still concluded
*"no detectable guideline effect"*.

Resolved: the row now carries the operative `prospective_v2` values (`0.7346 / 0.0128 / 0.6089`);
`comparability_audit.md` is labelled **LIVE with corrections**, carries dated correction notes with
the original text left visible, and reports the contrast `UNAVAILABLE`. Note that the *instability*
the footnote describes is real and independently confirmed — `C1_nn` has now been observed at
0.7391 / 0.7346 / 0.7368 across three runs. The defect was traceability of the quoted row, not the
underlying caveat. Audit D1–D3.

### PD-50 — "Ten analysis pointers, all resolving" was false
**Class** `DEFECT (documentation)` · **Found** Session 10 · **Status** `RESOLVED`
Asserted at `README.md` and `reports/final_research_verdict.md:321`. The ten `analysis` values in
`reports/adjudication_v2/` named **files** that resolve but **anchor fragments** that do not exist:
`#h1`…`#h5` and `#rq1`…`#rq5` match nothing, because the headings are
`## H1 — \`not_testable_under_the_original_protocol\`` and GitHub slugifies those to
`h1--not_testable_under_the_original_protocol`. PD-41 repointed the *directory*; the anchors were
never validated, and the resolution claim was written as though they had been. This is a second
instance of PD-31/PD-41 — a fix asserted at the pointer rather than verified at the target.

Resolved: ten explicit anchors (`<a id="h1"></a>` and equivalents) added to
`reports/hypothesis_adjudication.md` and `reports/rq_adjudication.md`. All twenty pointer
occurrences across `verdicts.csv`, `hypothesis_verdicts.json` and `rq_verdicts.json` now resolve to
a real file **and** a real heading, enforced by
`tests/test_doc_references.py::test_analysis_pointers_resolve`. `reports/adjudication_v2/` was
**not** regenerated, so its digests are unchanged. Audit D4.

### PD-51 — The adjudication builder's defaults pointed at the superseded bundle
**Class** `DEFECT (governance)` · **Found** Session 10 · **Status** `RESOLVED`
`scripts/build_adjudication.py` defaulted `REPORT_DIR` to `reports/adjudication` and
`EXPERIMENT_DIR` to `experiments/adjudication`, while the bare invocation advertised in its own
docstring was the documented way to re-derive the verdicts. The evidence-package runner overrides
both explicitly, so the operative bundle was correct — but any reviewer following the script's
own usage block regenerated the **superseded** bundle and left the operative one stale, which
would present as "the operative bundle is out of date".

Resolved: both defaults and the stale `--experiment-out` help text now point at `adjudication_v2`.
`reports/adjudication/` is retained unmodified as the evidence for PD-31 and PD-41 and is
reproducible on demand with `--out reports/adjudication`. Audit D6.

### PD-52 — The documentation guard had two blind spots, and both were occupied
**Class** `DEFECT (governance)` · **Found** Session 10 · **Status** `RESOLVED`
`tests/test_doc_references.py::test_report_references_resolve` matched only `reports/**/*.md`
targets and tested only the **path portion**, never a `#fragment`. It therefore could not see the
five live bundle pointers in PD-49/PD-54 (all `.json`/`.csv`) nor any dead anchor (PD-50). 568
green tests certified documentation integrity while three live documentation defects sat in the
guard's two gaps.

Resolved: the reference pattern now covers the machine-readable extensions the operative bundle
actually uses, and `test_analysis_pointers_resolve` asserts every `analysis` pointer resolves to
both a file and a heading. Audit D14.

### PD-53 — A correction that regeneration silently reverted
**Class** `DEFECT (reproducibility)` · **Found** Session 10 · **Status** `RESOLVED`
`reports/dataset_audit.md:162` had been hand-corrected in the working tree to cite the
class-qualified pytest node id
`tests/test_splits_and_encoding.py::TestEncoding::test_encoded_levels_reconstruct_the_published_seven_point_score`
— the only form that resolves. `scripts/make_dataset_audit.py:362`, unmodified since its
introduction, still emitted the **unqualified** id, which collects nothing. Stage 11 of the
documented single reproduce command therefore reverted the correction on every run. The defect was
in the generator, not the output, and the fix had been applied to the wrong file — the same pattern
this register records for PD-47.

Resolved: the generator now emits the class-qualified id. Verified that the emitted form passes
(`1 passed`) and the previous form collects nothing (`no tests ran`), and that three consecutive
regenerations are byte-identical and equal the corrected output. Audit D16.

### PD-54 — Five live documents named the superseded bundle as their machine-readable source
**Class** `DEFECT (documentation)` · **Found** Session 10 · **Status** `RESOLVED`
`reports/statistical_analysis_report.md:4`, `reports/hypothesis_adjudication.md:4` and `:71`,
`reports/rq_adjudication.md:4` and `reports/original_results_reproduction.md:4` all declared
`reports/adjudication/` — the bundle whose ten dangling pointers PD-41 documents — as the
authoritative machine-readable source, while `README.md:112` directed readers to
`reports/adjudication_v2/`. A reader following `rq_adjudication.md` for the reasoning behind a
verdict landed in the broken bundle.

Resolved: all five repointed to `reports/adjudication_v2/` with dated notes. No number changed —
these are headers, and the underlying analyses were unaffected. Audit D5.

### PD-55 — Five files that were not checkpoints sat in the checkpoints directory
**Class** `DEFECT (artifact integrity)` · **Found** Session 10 · **Status** `RESOLVED`
`experiments/prospective_v2/checkpoints/` contained twelve `.npz` files while
`index.json` marks exactly **seven** `exported: true` (C0, C1, C3, C4, X1, X2, oracle) with real
fitted parameters. The other five — `C1_nn`, `C3_nn`, `C4_nn`, `X1_nn`, `X2_nn` — are marked
`exported: false` with the reason *"a neural condition averages ten seeded models, so there is no
single parameter set to check"*, yet they held files named exactly like checkpoints. Each contained
only `label_c` and `concept_c` (shape `(1,)`): the tuned regularisation constants, not parameters.

**Nothing in the tree writes them.** `confirmatory.export_checkpoints` returns early for `*_nn`
(`confirmatory.py:541-549`); the only two `np.savez` calls are `features.py:145` and
`confirmatory.py:577`. No `.py`, `.md`, `.json` or `.txt` references them. They were added in
`174e0b0` and are stale byproducts of a superseded code version. Demonstrated empirically: an
isolated 15-stage re-run rewrote all seven real checkpoints and left these five untouched.

Resolved: **moved, not deleted**, to `experiments/prospective_v2/checkpoints_superseded/` with a
`MANIFEST.json` recording what they are and why. This follows the convention the project states
for itself in `reports/prospective_v2/figures/index.json`: *"They are not deleted, because deleting
a historical artifact is not the same as correcting a current one."* `checkpoints/` now contains
exactly the seven files the index describes, so directory and index agree.

**Carried forward:** these five are byte-identical across runs **only because nothing regenerates
them**. They are not reproducibility evidence and must never be read as such. Audit D15.

### PD-56 — The ledger's `dirty_paths[0]` was truncated by a blanket `.strip()`
**Class** `DEFECT (integrity record)` · **Found** Session 10 · **Status** `RESOLVED`
`reports/experiment_run_manifest.json` recorded
`git.dirty_paths[0] = "xperiments/adjudication_v2/manifest.json"` — a dropped leading `e`. The
audit recorded this as a one-character typo (D12). It was not: **it was structural**.

`run_evidence_package.py::_git_state` collected the tree state as
`git("status", "--porcelain")`, where the helper ended in `.strip()`. That removed the two-column
status prefix from the **first** line only, and the path was then sliced with `line[3:]` — so the
first dirty entry was cut into by two characters. Reproduced on demand:

```
raw=' M README.md'   ->  after .strip(): 'M README.md'   ->  line[3:] = 'EADME.md'
```

The bug also threatened `source_dirty_paths`, which is the field the ledger's own note identifies
as the one that matters: it separates *"outputs uncommitted"*, which is normal mid-run, from
*"source uncommitted"*, which means the run cannot be reproduced from its commit. Had the first
dirty file been under `src/`, `scripts/`, `configs/` or `tests/`, the truncation would have
dropped its prefix and flipped `source_dirty` to `False` — silently certifying a run whose source
was uncommitted.

Resolved: the helper now removes only the trailing newline, and the parse filters on
`line.strip()` without mutating the line. Guarded by
`tests/test_session8_evidence_package.py::TestGitStateIsRecordedFaithfully`, which calls the
production `_git_state` and compares its output to `git status --porcelain` directly; reinstating
the `.strip()` makes it fail with `first recorded: 'EADME.md'`. Audit D12.

---

## 8. Acceptance gate — Session 9

| # | Gate | Result |
|---|---|---|
| 1 | Every original research element has an evidence-based verdict | **PASS** — 17/17 (O1–O7, RQ1–RQ5, H1–H5) each with a named section in `reports/final_proposal_compliance_matrix.md` |
| 2 | Every element records all seven required fields | **PASS** — exact requirement, required evidence, historical status, prospective status, artifact paths and metrics, remaining limitation, verdict and justification; verified field by field |
| 3 | The ten canonical verdict strings appear verbatim in the verdict and manuscript documents | **PASS** — all 10 present in both, checked against `reports/adjudication_v2/verdicts.csv` |
| 4 | Historical preregistration and result records unaltered | **PASS** — §7.1 |
| 5 | Corrections appended, not substituted | **PASS** — dated `Corrected — Session 9` notes in `README.md`, `rq_adjudication.md`, `protocol_deviation_register.md` (PD-20, PD-31), `experiment_status_table.md`, `artifact_recovery_log.md`; every original sentence still readable above its note |
| 6 | No reference to a file that does not exist | **PASS** — 97 path-like tokens swept; every one resolves, or is a deliberately quoted broken path or template |
| 7 | Test suite green | **PASS** — **568 passed**, 0 failed |
| 8 | Every headline number traced back to an artifact | **PASS** — 15/15 spot-checked against `comparisons.json`, `results_test.csv`, `faithfulness_v2.csv` |
| 9 | No negative result reframed as a success | **PASS** — overstatement sweep over the new documents and README for *within tolerance, nearly free, equivalent, outperforms, proves, close to, significant improvement, successfully tested, margin was reached*: every surviving instance is a quotation of the proposal's own wording, a quotation of a claim being corrected, or an explicit negation |
| 10 | Literature and guideline citations re-audited | **PASS with a disclosure** — 11/14 verified, 3 unverified, **no status changed** on re-run. The three unverified are the guideline sources; and behind them stands PD-03: there is **no verifiable clinical-guideline document** behind the conditioning variable at all |
| 11 | The conclusions do not overstate the findings | **PASS** — the agent bank's inferiority is stated explicitly in the verdict, the manuscript §3.1/§4.1, and the README header; the one confirmed positive carries its 1-in-10 practical-significance limit everywhere it appears |

### 8.1 The gate's own scope

The Session-9 acceptance criterion is *"every original research element has an evidence-based
verdict and the final manuscript is consistent with the actual experimental record."*

**Met.** All eleven gates pass.

This is a statement about the **research process**, not about the research outcome. The outcome
is recorded separately and is predominantly negative: the proposal's aim is not supported, and
three of its ten hypotheses and research questions cannot be answered with this dataset at all.
A passing compliance gate and a negative result are compatible, and the difference between them is
the distinction this whole document is about.

---

*Per-element verdicts: `reports/final_proposal_compliance_matrix.md`.
Overall verdict: `reports/final_research_verdict.md`.
Corrected results and discussion: `reports/final_research_report.md`.
Original register, unaltered: `reports/protocol_deviation_register.md`.*