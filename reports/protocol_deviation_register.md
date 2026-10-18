# Protocol Deviation Register

**Compiled:** 2026-10-11 (Session 2)
**Scope:** every deviation, defect, and post-hoc decision identified anywhere in the study —
inherited from the pre-existing audit trail or found in this session — recorded in one place with
a uniform classification.
**Governs:** `configs/preregistration.md` (v1) and `configs/preregistration_v2.md` (v2).

## Classification

| Class | Meaning |
|---|---|
| **DEVIATION** | Departure from the proposal's stated protocol. |
| **DEFECT** | A defect in code, data handling, or a document. Not a choice. |
| **POST-HOC** | A decision made after observing a result. Must be labelled, never presented as prespecified. |
| **DISCLOSURE** | A limitation the study states about itself. Not a fault. |
| **BLOCKED** | Prevents the acceptance gate. |

---

## Summary

| Class | Count | IDs |
|---|---|---|
| DEFECT | 5 | PD-01 … PD-05 |
| DEVIATION | 5 | PD-06 … PD-10 |
| POST-HOC | 6 | PD-11 … PD-16 |
| DISCLOSURE | 5 | PD-17 … PD-21 |
| **BLOCKED** | **1** | **PD-05** |

**Extended in Sessions 3 and 8.** PD-22 … PD-28 (Session 3, agent workflow repair) and
PD-29 … PD-35 (Session 8, prospective rerun) follow below; the counts above are the Session 2
census and are left as recorded rather than rewritten. `reports/experiment_status_table.md`
recomputes the totals from this file on every run.

---

## DEFECT

### PD-01 — `Argenziano et al. (1998)` carried an unverified citation while underpinning the score weighting · **RESOLVED**

| | |
|---|---|
| Class | DEFECT (bibliographic) |
| Found | Session 1 (`reports/citation_verification.json`), reproduced Session 2 |
| Status | **RESOLVED 2026-10-11** |
| Evidence | DOI `10.1001/archderm.134.12.1563` · PMID 9875194 · *Arch Dermatol* 1998;134(12):1563–1570 |

The criterion weighting in `schema.MAJOR_CRITERIA` (2 points major, 1 minor) and therefore the
`C-Rule` baseline — the study's headline comparator at AUROC 0.973 — rested on a reference the
project could not resolve. Resolution required a DOI, which the exact-identifier-only verifier
deliberately would not guess.

**Resolution and independent confirmation.** The citation resolves. The weighting it supports is
now confirmed by three independent sources (publication; the dataset's own `seven_point_score`,
reconstructed at 1010/1010; and the upstream `derm7pt/dataset.py` per-level scoring tables).
**The `C-Rule` baseline does not need to be re-run.** See `reports/guideline_provenance_audit.md` §3.

**Why the original refusal was correct.** `scripts/verify_citations.py` documents that the
bibliographic search it was denied had returned a laser-physics paper for a guessed Oikarinen
arXiv id, a 2022 follow-up for Adebayo 2018, and a 2026 SSRN paper for Koh 2020. Nothing was
invented; the gap was declared in five places. That is the behaviour that made this resolvable
rather than silently wrong.

---

### PD-02 — Official split index files read with the wrong key · **RESOLVED (Session 4)**

| | |
|---|---|
| Class | DEFECT (data handling) |
| Found | **Session 2, 2026-10-11** |
| Corrected | **Session 4, 2026-10-11** |
| Status | **RESOLVED** |

`data/Derm7pt/release_v0/meta/*_indexes.csv` contain values in **0…1010**. Upstream
(`derm7pt/dataset.py`) consumes them as 0-based row offsets via `df.iloc[train_indexes]` and
asserts the union equals `range(len(df))`. `data.py:_read_index` / `load_metadata` read each
value as a **`case_num`**.

`meta.csv` satisfies `case_num == row_index + 1` exactly. Consequently:

| Reading | Covers all 1011 cases | Ghost references | Cases in no split |
|---|---|---|---|
| value == `case_num` (was) | **no** | `case_num == 0` | `case_num == 1011` (**melanoma**) |
| value == row offset (now) | yes | none | none |

**Every case was assigned to the wrong official split** (1339 of 1011 assignments differ). One
melanoma case was silently discarded.

**Correction.** `load_metadata` now maps official-split membership by **positional row offset**
into the on-disk `meta.csv` order, preserving the offset across the `dropna` via a temporary
`_row_offset` column, and asserts the three index files partition every row exactly once
(`data.assert_index_partition`). Measured after the correction:

| Quantity | Loader as written (was) | Row-offset reading (now) |
|---|---|---|
| Rows loaded | 1010 | **1011** |
| Official split counts | 414 / 203 / 393 | **413 / 203 / 395** |
| Official-test melanoma | 100 | **101** |
| train + valid pool | 615 | **616** |

- The two PD-02 guard tests were inverted from "assert the defect" to "assert the fix". The former
  `strict=True` xfail (`test_loader_assigns_every_case_to_an_official_split`) now passes, and a
  new `test_loader_uses_row_offsets` asserts the loader's per-case split assignment matches the
  row-offset reading case-by-case.
- Every committed number in `reports/results_test.csv`, `reports/primary_comparisons.json` and
  `reports/feasibility_gate.json` was produced on the mis-derived pool and is **superseded**. They
  describe a different case set, not a marginally different one. The v1/v2 reports are retained
  as historical; the prospective run is written to new versioned paths.
- **No selection bias flows from this.** The correction is a property of the released index files,
  not of any observed result; no model, hyperparameter, concept or threshold was ever selected on
  the official split.
- `reports/dataset_audit.md` §3.1's 49/304/0.9218 versus the cited 50/306/0.9209 follows directly
  (§8.1). On all 1011 raw rows the cited figures reproduce exactly.
- Nothing about `C-Rule`, `oracle`, or any concept metric depends on the official split.

**Case set after PD-02 + PD-06.** Pool (train+valid) 616 → 609 (PD-06 exclusion) → 534 (Sec. 5.4
option C). Primary splits **374 / 80 / 80** (melanoma 104 / 22 / 23). All manifests regenerated;
the superseded feature caches are preserved under `concepts/historical/features_v1/`.

---

### PD-03 — The guideline conditioning variable is a code artifact, not a clinical document · **OPEN — this session**

| | |
|---|---|
| Class | DEFECT (independence variable definition) |
| Found | **Session 2, 2026-10-11** |
| Status | OPEN |

`agent.load_guideline` **writes** `configs/guidelines/derm7pt_seven_point.md` from the
`GUIDELINE_TEXT` string literal on every run. The file is byte-identical to the literal (MD5
`c4a9c272a1506aa5`). Consequences:

1. Editing the `.md` by hand is silently reverted. Anyone auditing the guideline must audit
   `agent.py:66-82`.
2. The file carries **no criterion definitions** — only names. The operational definitions in
   `concept_schema_v1.0.0.json` are the study's own construction, not quotes from a guideline.
3. The atypical-vessel rule (`dotted`, `linear irregular`) — which determines concept level 2 —
   is **absent from the text the agent reads**. It was established by residual analysis against
   `seven_point_score` (A2).
4. The text conditions the model with two non-clinical instructions: *"Redundant criteria should
   be merged or pruned"* (deliberate; the `distractor` perturbation carries it too, so it does not
   discriminate between arms) and *"CITATION UNVERIFIED…"* (now removable).
5. The conditioning text tells the agent nothing that distinguishes the **dermoscopic 1998**
   edition from the distinct naked-eye Glasgow checklist.

The independent variable is **pinned and byte-stable**, which is reproducible. It is not
**documented**, which is a weaker property than the repository's framing implies.
Remediation: `reports/guideline_provenance_audit.md` §7, items G-3/G-4.

---

### PD-04 — `C-Rule` reads the dataset's score field rather than re-applying the published rule · **OPEN — this session**

| | |
|---|---|
| Class | DEFECT (claim accuracy) |
| Found | **Session 2, 2026-10-11** |
| Status | OPEN |

`C-Rule` reads `meta.csv:seven_point_score` directly. It does **not** compute the seven-point
score from the concept annotations.

The field agrees with the published rule on **1010/1010** cases (§PD-01), so the baseline is
faithful — but it measures **the dataset's annotation**, not the published algorithm applied to
this study's predictions. Any sentence of the form *"our learned bottleneck came within X of the
published seven-point rule"* is not supported by this baseline. Wording constrained in
`reports/guideline_provenance_audit.md` §6.2.

---

### PD-05 — **BLOCKED** — Guideline conditioning is not identifiable as an independent variable · **OPEN**

| | |
|---|---|
| Class | DEFECT (study validity) — **gates the acceptance criterion** |
| Found | Session 1 (A11, A12), confirmed Session 2 |
| Status | OPEN — **BLOCKING** |

The study's central claim is that guideline conditioning is the independent variable. It is
**not measurable with the current pipeline**:

1. `C2` and `C3` are the same two concepts. The contrast carries zero information
   (`reports/primary_comparisons.json`: `"available": false`, `"identical_banks": true`). This is
   not evidence of no effect.
2. A11's determinism premise was **falsified** (A12): 8 identical prompts at temperature 0 gave 5
   distinct outcomes. The agent's output is dominated by sampling noise.
3. A12's K=10 perturbation experiment found guideline variants' distributions overlap heavily
   relative to within-variant spread.

**Consequence.** H2 is `NOT IDENTIFIABLE` for a structural reason. **No claim about the value of
guideline conditioning can be made with this pipeline at this model scale.** The acceptance gate
for Session 2 states the guideline provenance must be "resolved **or explicitly limited**" —
PD-01 resolves the provenance; **PD-05 is the explicit limit**, and it is the reason this
register cannot record a PASS on the experimental question.

---

## DEVIATION

### PD-06 — Nine cases carry a clinical image in the dermoscopic column · **OPEN — this session**

| | |
|---|---|
| Class | DEVIATION (data handling, proposal §5.5) |
| Found | **Session 2, 2026-10-11** |
| Corrected | **Session 4, 2026-10-11** |
| Status | **RESOLVED** |

`case_num` 565, 800, 824, 827, 833, 834, 839, 844, 851 have `clinic` == `derm` path, byte-identical
(MD5 verified). Their `notes` field reads *"Clinical missing and replaced with derm"*. For these
cases the `derm` file **is the clinical image**. All nine are in the primary pool.

Proposal §5.5 requires documenting missing labels, exclusions and duplicate images. The dataset
flags them; the pipeline did not act on them, and no manifest recorded them. A dermoscopy study
was training and evaluating on 9 clinical images.

**Correction.** `data.apply_non_dermoscopic_filter` now drops these cases **inside split
construction** (`build_primary_splits`, and separately for the reporting-only official test split
in `load_datasets`), so every released manifest describes the analysed population. The excluded
IDs are written to `data/manifests/excluded_non_dermoscopic_cases.csv` and the counts to
`split_summary.json` → `non_dermoscopic_exclusion_pd_06`, per proposal §5.4 item 4.

**A discrepancy in the v2 protocol, found while applying the exclusion.**
`configs/preregistration_v2.md` §4.2 states *"the count (9) and the **melanoma count (1)**"*.
Measured against the loader's own binary rule (`diagnosis` contains `melanoma`), **three** of the
nine are melanoma, not one:

| `case_num` | official split | diagnosis | `y` |
|---|---|---|---|
| 565 | train | lentigo | 0 |
| **800** | valid | melanoma (more than 1.5 mm) | **1** |
| **824** | valid | melanoma metastasis | **1** |
| **827** | test | melanoma metastasis | **1** |
| 833 | train | melanosis | 0 |
| 834 | test | melanosis | 0 |
| 839 | valid | melanosis | 0 |
| 844 | valid | miscellaneous | 0 |
| 851 | valid | miscellaneous | 0 |

The protocol's figure of 1 matches only case 800; it excludes the two **melanoma metastasis**
cases. Under the study's declared target — "binary melanoma vs non-melanoma from `diagnosis`" —
`melanoma metastasis` *is* melanoma, and `data.py` has always treated it as such (4 such cases
exist in the dataset). **The protocol's disclosure line is corrected to 3**, and the label rule is
now pinned by `tests/test_provenance_and_integrity.py::test_melanoma_label_rule_is_consistent_and_pinned`
so the definition cannot drift again.

Effect on the analysis population (after PD-02, the corrected case set):

| Quantity | Value |
|---|---|
| Nine cases excluded, of which in the train+valid pool | 7 (two are in the official test split) |
| Melanoma among the seven pool exclusions | 2 (800, 824) |
| Pool before → after PD-06 | 616 → **609** |
| Pool melanoma before → after | 151 → **149** |

The exclusion is a property of the released data, not of any observed result, so no selection
bias flows from it.

---

### PD-07 — `case_id` was never a patient identifier, and is not one · **OPEN — this session**

| | |
|---|---|
| Class | DEVIATION (proposal §5.5 patient-level splits) |
| Found | **Session 2, 2026-10-11** |

Proposal §5.5 prefers patient-level splits *"whenever reliable patient identifiers are available"*;
§7.1 requires patient-level bootstrap *"where patient IDs are available; otherwise document the
resampling unit and its limitations"*.

**Derm7pt has no patient identifier.** `case_id` is populated for 27/1011 rows and parses as the
case's own concatenated image numbers (`case 102` → `1d171819`; clinic `Ndl017`, derm `Ndl018`),
mapping 1:1 to `case_num`.

**Patient-level independence cannot be established.** `configs/preregistration.md` §10 asserts
*"one `case_num` is one lesion, so image-level and case-level resampling coincide"* — true at
lesion level (verified: 1011 unique `case_num`, 0 duplicate paths, 0 duplicate MD5s), **silent at
patient level**. Absence of an identifier is not evidence of independence. Restated correctly in
`configs/preregistration_v2.md` §5.

---

### PD-08 — A grouping variable is present in the data; no split respects it · **OPEN — this session**

| | |
|---|---|
| Class | DEVIATION (proposal §5.5 leakage control) |
| Found | **Session 2, 2026-10-11** |

The directory prefix carries substantial label information: **prefix-only majority-vote accuracy
0.8218**, 9 of 35 prefixes are single-class, `NAL` is 32/32 melanoma while `A2l`, `A3l`, `NCL`,
`NDL`, `NEL` are 0 in 180 cases. **79 of 79 primary test cases have a prefix that also occurs in
train.**

The model receives pixels only, so this is **not** a claim that the encoder reads the prefix. It
is evidence that the prefix tracks something clinically meaningful (site, difficulty, era,
acquisition batch), that no split respects it, and that the effective sample size is below the
case count. Prefix-correlated batch effects are shared between train and test, so **the §5.4
filter holds the confound constant rather than removing it.**

Recorded as a stated limitation of every cross-validated number. Not fixable without an external
grouping key; a prefix-grouped split is specified as a sensitivity analysis in
`configs/preregistration_v2.md` §5.3.

---

### PD-09 — ResNet-50 instead of a vision-language encoder · *carried from v1 §12*

Proposal §6.3. Permitted general-purpose backbone. Changing it after test inspection would be a
larger deviation. **Retained; not re-litigated.**

### PD-10 — BUSI, CBIS-DDSM, ISIC 2018 retired · *carried from v1 §12*

Proposal §5.1–5.3. Archive inspection 2026-10-10: `CBIS-DDSM-…tcia` is a manifest with no DICOM
data; `ISIC-images.zip` holds 129 unlabelled images; BUSI ships as `.rar` with split counts above
published totals and **no patient identifiers** for the §5.5 leakage control. No two-domain
contribution claimed. **Retained.** Note the BUSI finding is the same class of problem as PD-07.

---

## POST-HOC

Every item here was decided **after a result was observed**. None may be presented as
prespecified. Each is labelled in the artifact it touches.

### PD-11 — `H1` non-inferiority withdrawn; the 0.02 AUROC margin retired · **RETIRED, NOT TESTED**

| | |
|---|---|
| Class | POST-HOC (hypothesis withdrawal) |
| Found | Session 1 |

Proposal §2.4 H1 specified non-inferiority against a **provisional 0.02 AUROC margin**
(*"will be considered, subject to sample size and advisor review before experimentation"*).
It was withdrawn. Grounds, per `configs/preregistration.md` §5 and
`reports/feasibility_gate.json`:

- Measured paired-bootstrap SE for `C-Rule` vs `C0` on the official test split: **0.0285**
  (unpaired 0.0297; pairing reduced SE by ~4% because the two models' ranking errors are nearly
  uncorrelated).
- 0.02 is below the resolvable scale at every available test-set size.

**Mandatory wording.** The original 0.02 margin was **withdrawn before any non-inferiority test
was run. It was never tested, and H1 was never met, failed, or shown.** H1 is reported as a
descriptive difference with a 95% paired CI (`H1 C3 vs C0 (classification)`:
−0.0317, 95% CI [−0.1230, +0.0605]). Any text implying the margin was "successfully tested" or
"not reached" is false.

**The withdrawal is itself post-hoc and is disclosed as such.** It was made in the same document
that claims to be written before the run, and its justification is a measurement taken on the
official test split during the debugging phase that §2 of that document already discloses. The
decision is scientifically sound; the *timing* is not prospective. See `configs/preregistration_v2.md` §7.

### PD-12 — `H2` relabelled to its stated estimand; classification proxy renamed `H2_classification`

Session 1, amendment A3. §2.4 H2 names *concept-level performance* and *guideline coverage*; the
first run tested a classification-AUROC proxy. `H2` now runs on concept accuracy and coverage;
the AUROC comparison is labelled `H2_classification` so it cannot be read as H2. Pinned by
`tests/test_report_and_gate.py`.

### PD-13 — Sec. 5.4 inconsistency strategy C chosen after the first run

Session 1, amendment A1. §5.4 requires the choice before any training; the first run executed
without making it. Strategy C was chosen and the study re-run from scratch. Recorded as
post-hoc. The justification is a property of the annotations (ceiling 0.9218, reproduced
independently from the cited work) and no model score entered the decision — but the ordering is
not prospective.

### PD-14 — Vascular encoding corrected after observing a 5.2% reconstruction failure

Session 1, amendment A2. `dotted` was level 1; the dataset credits +2. 53/1010 cases
under-counted. Both fixed; the feature cache key extended with an encoding digest. The defect
accounted for ~0.009 AUROC of the 0.137 `C-Rule`-vs-best-bottleneck gap, so the headline negative
result is unaffected.

### PD-15 — Exchangeable faithfulness contrast added as a secondary endpoint

Session 1, amendment A10, pre-registered before implementation (commit `4225531` → `7316df2`).
Labelled secondary in every artifact. A10's primary endpoint was **not** replaced — swapping a
pre-registered estimand after seeing results would be a larger validity threat than the bias it
removes. The pre-committed power warning (severe underpowering for the small `C3` bank) was borne
out: eligibility 0.7215 (C1) vs 0.1646 (C3).

### PD-16 — Guideline-sensitivity experiment; A11's determinism premise falsified by A12

Session 1, amendments A11 (written `4225531`) and A12 (written `507eb58`, after the experiment ran
at `8e14f33`). A12 correctly discloses that it was written after the fact and that A11's premise
was wrong. A11's stated reason for abandoning repeated draws is **withdrawn**. The experiment
modifies no primary endpoint, bank or hypothesis test. Consequence: `concepts/agent_cache.json`
is the sole anchor making the committed banks reproducible — a limitation of Contribution 2, not
only of reproduction. See PD-05.

---

## DISCLOSURE

### PD-17 — Official test split executed ~5× during debugging before preregistration

`configs/preregistration.md` §2. Used to debug tensor-shape and agent-protocol faults; no model,
hyperparameter or concept selected on its performance. Not claimed to be untouched ⇒ retired from
the primary endpoint and reporting-only. **Correctly and fully disclosed.** Carried into v2.

### PD-18 — Option C selection effect

Removing conflicting benign cases makes the retained set internally consistent by construction,
raising concept quality and AUROC partly by selection. Prevalence rises ~24% → ~28%.
Disclosed in v1 §3.5.

**Session 2 adds:** every concept metric and intervention number in the primary split therefore
describes **internally-consistent cases only**. None is an estimate of raw-data performance, and
the primary split cannot reproduce or falsify the inconsistency finding. Mitigation specified in
`configs/preregistration_v2.md` §6.

### PD-19 — C-Rule and `oracle` added beyond §6.5

`C-Rule` is the published rule the method must beat; omitting it would hide the study's central
result. `oracle` is a ceiling, not a condition. Both labelled. **Correctly disclosed.**

### PD-20 — No narrative rendering; no localization section

v1 §12, decisions D5 and the §6.6 deviation. Derm7pt has no lesion masks and no attribute-level
region annotations. The trace records localization as explicitly unavailable rather than
fabricating evidence. **Correctly disclosed.**

> **Corrected — Session 9 (2026-10-13).** The two clauses of this entry have parted company.
>
> **Localization: standing, and now graded `INCOMPLETE`.** `reports/localization_evaluation.md`
> distinguishes lesion localization (`unavailable`) from attribute localization (`incomplete`) —
> a weaker status, and the exact distinction proposal §6.6 requires. Both are recorded with their
> own reasons in all 80 traces. The structural reason is that the backbone emits a pooled 2048-d
> vector with no spatial tensor and no hooks, so there is nothing to attribute to. **No spatial
> metric — IoU, pointing accuracy, region overlap — is reported, and none can be.**
>
> **Narrative rendering: this clause is now FALSE.** Deterministic narrative rendering **was
> implemented**, in commit `164b10a`. All **80 of 80** traces in
> `reports/prospective_v2/explanation_traces.jsonl` carry a populated `narrative` block —
> `renderer: deterministic_template_v1`, 16 sentences, a `provenance` block and a `scope_note`,
> with **every sentence carrying an explicit `fields` list** naming the structured record entries
> it draws from. The renderer is a deterministic template over validated records only, so it
> cannot assert anything the record does not contain.
>
> Consequently `reports/rq_adjudication.md`'s reading of RQ5's second clause as *"confirmed
> vacuously — no narrative is emitted at all"* was **wrong**, and contradicted line 160 of that
> same file. The clause is testable rather than vacuous, and it passes. **RQ5's verdict does not
> change** — it remains `not_confirmed` on the third clause. See
> `reports/deviation_and_limitation_register.md` PD-38.

### PD-21 — 5 seeds cannot attain α = 0.05 by Wilcoxon signed-rank

Minimum attainable two-sided p with n=5 is 0.0625. `reports/primary_comparisons.json` labels the
seedwise test *"a consistency check, not a significance test."* Correct, and correctly
self-limiting. Carried into v2 §8.3 as a stated power limitation.

---

## Acceptance gate

| Criterion | Status | Evidence |
|---|---|---|
| Guideline provenance resolved **or explicitly limited** | **PASS (resolved)** | PD-01 resolved; `reports/guideline_provenance_audit.md` §1–§3 |
| Guideline file is not presented as the complete guideline | **PASS** | PD-03; `reports/dataset_audit.md` §10; provenance audit §4 |
| Annotation availability established from actual data | **PASS** | `reports/annotation_eligibility.md` §2; all 7 criteria, 0/7077 missing cells |
| Protocol written before new confirmatory test-set evaluation | **PASS** | `configs/preregistration_v2.md` |
| Original protocol preserved and distinguished | **PASS** | v1 retained unmodified; v2 §1 |
| H1 withdrawal recorded; 0.02 margin not described as tested | **PASS** | PD-11 |
| Patient independence not inferred without evidence | **PASS** | PD-07; `reports/annotation_eligibility.md` §6.2 |
| **Experimental question answerable as posed** | **BLOCKED** | **PD-05** |

### Verdict

**PASS** for this session's three acceptance criteria: guideline provenance is resolved and
explicitly limited; annotation availability is established from the released data; and the
analysis protocol (`configs/preregistration_v2.md`) is written before any new confirmatory
test-set evaluation.

**BLOCKED** for the study's experimental objective. PD-05 is a structural limit of the current
pipeline — guideline conditioning is not an identifiable independent variable at a 3B model with
a nondeterministic backend. Nothing in this session resolves it, and the audit's honest output is
that **the study cannot answer the question it was built to answer with this pipeline.**

Three further defects (PD-02, PD-04, PD-06) are open and must be closed before any confirmatory
run; all three are specified in `configs/preregistration_v2.md` §4 and §9.
---

## Session 3 — agent workflow repair

### PD-22 — the v1 `C2` arm was guideline-derived, not unconstrained. **DEFECT, corrected.**

v1 §3 defines `C2` as the identical pipeline with the guideline text withheld. Withholding the
text did not make the arm unconstrained: the candidate list supplied to the model is the seven
checklist criteria, the instruction still reads *"aiming for the SMALLEST set that still covers
**the guideline's criteria**"*, and the worked example lists all seven names as the expected
answer. Verbatim evidence: `reports/agent_workflow_audit_prompt_v1.txt`.

Consequence: the v1 `C2`–`C3` contrast measured almost nothing about guideline conditioning,
and its label misdescribed what was measured. See `reports/agent_workflow_audit.md` §4.

**Corrected** by `configs/preregistration_v2.md` §10.2 A13: `C2` is now a free-form authoring
stage with no guideline, no candidate list and no criterion names, projected onto the annotated
pool by a fixed matcher declared before generation. The v1 banks and logs are preserved
unchanged in `concepts/historical/`.

### PD-23 — `C2` and `C3` differ on three factors, not one. **DISCLOSURE.**

`conditions.contrast` computes from the declared factors that `C3` vs `C2` differs on
`guideline_supplied`, `generation_mode` and `seed_bank`. The contrast estimates their joint
effect and may not be described as *the effect of guideline conditioning*. Two attribution arms
(`X1` = edit without guideline, `X2` = author with guideline) each differ on one factor and are
reported alongside. This is a property of the design, computed before results are read.

### PD-24 — the unconstrained arm is bounded by the annotation vocabulary. **STRUCTURAL LIMIT.**

Derm7pt's only concept annotations are the seven-point checklist columns
(`reports/annotation_eligibility.md` §2: 7/7 available, 0/7077 cells missing, no other concept
annotations). A concept bottleneck requires ground-truth labels per concept, so an unconstrained
agent can name concepts freely but cannot evaluate them. Every evaluable bank on this dataset is
a subset of the guideline's criteria, whatever the agent is told.

Consequence: **"unconstrained" can only mean unconstrained in its *selection*, never in its
*vocabulary*.** This is not repairable by prompt engineering. Recorded in
`reports/agent_workflow_audit.md` §10; it is the reason RQ2 is revised to RQ2′.

### PD-25 — RQ2 revised to RQ2′. **POST-HOC, self-disclosing.**

Recorded in `configs/preregistration_v2.md` §10.2 A13. The revised question estimates the
guideline's effect *within a fixed procedure* (`X1` vs `C3`, `X2` vs `C2`) rather than across two
procedures. PD-05's binding label — `H2: NOT IDENTIFIABLE` — is unchanged and remains unmet
requirements `configs/preregistration_v2.md` §9.3.

**Session 3 adds:** the acceptance gate now separates two claims that were previously reported as
one. **PASS** on workflow auditability — every bank has a documented generation history, every
agent action is auditable, C2 and C3 are distinct valid *procedures*. **FAIL** on RQ2
identification. The distinction is recorded so that neither verdict is read as the other.

### PD-26 — the v1 edit log cannot distinguish the two arms. **DEFECT, corrected.**

`concepts/historical/edits_v1.jsonl` records `prompt_or_config_hash` = `4690ba6564bdc4c7` on all
13 rows. That value is the SHA-256 of `configs/guidelines/derm7pt_seven_point.md`, not of any
prompt. Two prompts were used in the run (propose and review) and one hash covers both, so the
field cannot distinguish them — and cannot distinguish the guideline-conditioned prompt from the
unconditioned one, which is the study's central distinction. The log also contains no rows for
the `C2` arm at all, and no seed, decoding configuration, or input-bank version.

**Corrected** by the Appendix B v2 schema (`EDIT_LOG_FIELDS_V2`), which hashes the prompt, records
the condition, the model id/version/digest, the decoding configuration and its hash, the seed
where the backend takes one, the input-bank version, and the id of the call that proposed each
decision. Preserved evidence: `concepts/historical/edits_v1.jsonl`.

### PD-27 — schema failures destroyed their own evidence. **DEFECT, corrected.**

`invoke_validated` popped the cache entry and rewrote the cache when a response failed
validation, deleting the raw response that failed. A stage needing three requests to produce a
valid partition was indistinguishable from one needing a single request.

**Corrected:** every call, successful or not, is written to
`concepts/provenance/calls_v2.jsonl` with `validation_status`, `validation_error` and the
attempt number.

### PD-28 — the pruning rules, not the agent, determine most of the reported bank. **MEASURED.**

On the committed split, rule R2 removes 4 of the 7 annotated concepts
(`pigmentation` −0.089, `regression_structures` −0.051, `streaks` 0.000, `vascular_structures`
−0.051 validation accuracy gain over the majority baseline). Any condition whose agent stage is
close to identity therefore converges on the same three survivors.

Pruned-bank contrasts between agent arms largely measure R2 rather than the agent. Reported, not
worked around: the rules were pre-declared, and re-specifying them after observing which concepts
they remove would invalidate the pre-registered H4 pruning contrast. The reported draw is
selected on the **agent's output before pruning** so that the selection rule cannot itself be
decided by R2. See `reports/concept_bank_comparison.md` §4.

---

## Session 8 — prospective rerun, missing declared analyses, and clean-environment reproduction

### PD-29 — two pre-registered analyses had never been executed. **DEFECT, corrected.**

| | |
|---|---|
| Class | DEFECT (protocol execution) |
| Found | Session 8, 2026-10-12 |
| Corrected | Session 8, 2026-10-12, under amendment **A16** |
| Status | **RESOLVED for S-f; PARTIAL for S-g** |

`configs/preregistration_v2.md` §5.3 makes S-f *mandatory* ("**Mandatory sensitivity analysis
(S1)**") and §6.4 specifies S-g, yet neither produced an artifact through Session 7. A declared
analysis with no artifact is a declaration, not a result, and the acceptance gate asks whether
the declared experiments are complete — so both were run in Session 8.

The confusion this was most likely to cause: **S-f was never run, and a cluster bootstrap had
taken its place.** Session 6 ran a prefix-clustered bootstrap, which resamples the existing
80-case test split and therefore leaves every test case sharing a prefix with train — exactly the
overlap S-f exists to remove. Reading one as the other would claim a confound control that was
never imposed.

**S-f is now run** (`reports/prospective_v2/sensitivity_grouped.json`): 534 cases, 34 prefixes,
5 folds, no prefix spanning a fold boundary, grouping seed `20261012` fixed before evaluation.
**The pre-registered expectation did not hold.** §5.3 anticipated a materially *lower* grouped
AUROC; both arms rose instead (C0 0.7452 → 0.7682, C3 0.6972 → 0.7907 pooled out-of-fold). The
comparison is not like-for-like — 534 pooled out-of-fold predictions against one 80-case split —
so the rise is most plausibly evaluation size, and **no claim is made that the prefix confound is
absent**. What is stable is the *contrast*: `C3 − C0` = −0.0304 [−0.0650, +0.0043] out of fold
against −0.0477 [−0.1190, +0.0107] on the primary split. S-f bounds the prefix confound, not
patient clustering, because there is no patient identifier (PD-07) and none was fabricated.

**S-g is only half executable, and the report says so.** The 75 cases the filter removed are
**all benign** — option C retains 100% of melanoma by construction — so an AUROC over them is
undefined, and the 609-case unfiltered pool contains the 374 training cases, so scoring it
in-sample inflates every arm. What is reported is the part that survives both facts: per-concept
accuracy on the 75 recovered cases, all of them outside every primary split. This is the
selection effect of PD-18, quantified — concept accuracy falls from 0.7464/0.6750 (`C1`/`C3`) on
the primary test split to **0.6381/0.5200** on the recovered cases, and for `C1`/`C4` that is
**below the majority-class baseline** (0.7048). **The pre-committed expectation of §6.4 is
recorded and reported as not evaluable**, and no substitute comparison is presented as though it
answered it.

### PD-30 — a stray nested clone was tracked as a gitlink. **DEFECT, resolved.**

`concept-cbm-guidelines/` was a separate clone of the GitHub remote, present in the working tree
since 2026-10-10 and tracked in the index as a **gitlink** (mode `160000`) with **no
`.gitmodules` entry**, so `git status` reported it as clean and never listed it as untracked.
Removed from the index and deleted; identity recorded in
`reports/artifact_recovery_log.md` §8 so the removal is reversible. Nothing in the study depended
on it, and it would have been swept into any `git add -A` archive commit.

### PD-31 — the adjudication emitted pointers to files that do not exist. **DEFECT, corrected.**

`scripts/build_adjudication.py` wrote `analysis="reports/adjudication/<name>.md#hN"` while the
documents live at `reports/<name>.md`. Ten of the ten hypothesis and question pointers dangled,
and the guard meant to catch them could not see them: the regex was
`reports/[A-Za-z0-9_]+\.md`, which cannot match a path containing a subdirectory. Fixed at the
source (the pointers) and in the guard (the regex), and the Session 6 bundle was regenerated so
the pointers are valid there too. Recorded as **PD-31** rather than silently patched.

> **Corrected — Session 9 (2026-10-13).** The last clause above is **wrong**: the Session-6
> bundle's artifacts were **not** regenerated, only the source that generates new ones. Verified:
> all **ten** `analysis` pointers in `reports/adjudication/verdicts.csv`,
> `hypothesis_verdicts.json` and `rq_verdicts.json` still resolve under `reports/adjudication/`,
> where **no markdown document exists** — the documents live one level up, at
> `reports/hypothesis_adjudication.md` and `reports/rq_adjudication.md`. The fix landed in
> `scripts/build_adjudication.py` and in the guard; the already-written Session-6 bundle kept the
> old pointers. The **operative** bundle `reports/adjudication_v2/` is clean — all 10 pointers
> resolve to `reports/<name>.md#hN`.
>
> Aggravating: `README.md` directed readers to `reports/adjudication/`, the broken bundle, and
> never mentioned `adjudication_v2/`. Repointed in Session 9. See
> `reports/deviation_and_limitation_register.md` PD-41.

### PD-32 — `comparability_audit.md` §9 recorded a sensitivity analysis as not yet run. **DEFECT, corrected.**

The comparability gate table said *"patient-level independence — BLOCKED (limitation) … S1 not
yet run"*, which was true when written and false after Session 6 ran the prefix-clustered
bootstrap. Corrected in Session 8 to distinguish the bootstrap (run) from the grouped 5-fold split
(then not run, now run under PD-29).

### PD-33 — S-b and S-e were computed but never written. **DEFECT, corrected.**

§6.3 declares **S-b** (per-concept accuracy and macro F1 *with the majority-class baseline
printed alongside*) and **S-e** (per-concept masking and correction effects *with `n`*). The
values existed in memory and `results_test.csv` carried only the all-concepts aggregate, so
neither declared endpoint had an artifact a reader could check. Both are now emitted: 
`reports/prospective_v2/concept_quality.csv` carries the majority baseline and a
`beats_majority_baseline` flag per concept, and `reports/prospective_v2/concept_effects.csv`
carries the per-concept masking effects with `n`. Computed from the same fitted predictions the
results table reports, not recomputed from anything.

### PD-34 — the first implementation of S-g produced an in-sample number. **DEFECT, caught and corrected.**

The first version scored all 609 unfiltered-pool cases, which returns AUROC 0.86–0.93 for every
arm against 0.70 on the primary split. That is not an improvement; it is the 374 training cases
being scored by models fitted on them. The rejected variant and its measured values are
published under `rejected_variants` in `reports/prospective_v2/unfiltered.json` so the error is on
the record rather than repeated quietly. Caught before it reached any report.

### PD-35 — a checkpoint round-trip was wrong in a way that looked plausible. **DEFECT, caught by verification.**

Exporting fitted parameters and reading them back disagreed with the fitted model by up to
**0.164** in class-1 probability. Two causes, both silent: a concept observed at only two levels
is fitted by sklearn with a **single coefficient row and a sigmoid**, not a one-row softmax
(whose softmax is identically 1), and the level block must be `n_levels` wide rather than
`coef.shape[0]`. With both fixed the round-trip agrees to **2e-7**, sklearn's own tolerance. Had
the checkpoint export been written and never read back, an S-g computed from it would have been
wrong without any error being raised.

---

## Session 8 summary

| | |
|---|---|
| Declared analyses now executed | S-f (complete), S-g (half; the rest recorded as not evaluable) |
| Defects found and fixed | PD-30 … PD-35 |
| Standing limits unchanged | PD-05 / §9.2 (`H2 NOT IDENTIFIABLE`), PD-07, PD-08, PD-18 |
| Research classification | **PARTIAL** — every declared endpoint that is computable was computed; the central question is not answerable with this pipeline |

### PD-36 — the documented data command produces the wrong directory layout. **DEFECT, found by the clean-environment reproduction.**

| | |
|---|---|
| Class | DEFECT (reproducibility) |
| Found | Session 8, 2026-10-12, **by the clean-environment run** |
| Status | **RESOLVED** |

`README.md` §3 and `reports/reproducibility.md` §2 both instruct:

```bash
mkdir -p data && unzip -q Derm7pt.zip -d data/       # WRONG
```

The archive's root entry is `release_v0/`, so that command produces **`data/release_v0/`**, while
the loader reads **`data/Derm7pt/release_v0/`**. The corrected command is:

```bash
mkdir -p data/Derm7pt && unzip -q Derm7pt.zip -d data/Derm7pt/
```

Verified by listing the archive (`unzip -l Derm7pt.zip`, first entry `release_v0/`) and by
running both commands.

**Why it survived seven sessions.** The working copy has `data/Derm7pt/` because it was created
that way once, by hand, before the command was written down. The command was never executed in a
tree that did not already have the directory, so it was never wrong *in practice* — only wrong
as an instruction. The §9 clean-environment check of 2026-10-10 rebuilt the environment but ran
in the same working tree, so it had the same blind spot.

**This is the strongest available evidence for why a clean-environment reproduction is worth
running.** Every other artifact in this repository was generated from a working tree that already
contained everything it needed. This defect is only visible from a tree that does not.
