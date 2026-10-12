# Annotation Eligibility and Concept-Label Consistency

**Audit date:** 2026-10-11 (Session 2)
**Scope:** every field in `data/Derm7pt/release_v0/meta/meta.csv`; which guideline criteria can
carry supervised concept evaluation; what the concept–label inconsistency does to supervision
and to intervention eligibility.
**Sources of truth:** the released archive on disk, `data.py:load_metadata` / `ENCODING_TABLE`,
upstream `derm7pt/dataset.py`. No figure in this report is quoted from a previous report.

---

## 1. What is actually in `meta.csv`

| Property | Measured |
|---|---|
| Rows | **1011** |
| Unique `case_num` | 1011 (1…1011, contiguous) |
| Columns | 19 |
| Rows the loader returns | **1010** — `case_num == 1011` is in no official index and is silently dropped (§8.1) |
| Image files on disk | 2013 (7 prefix dirs + 28 case dirs) |
| Files referenced by `meta.csv` | 2013 |
| Referenced-but-absent | **0** |
| On-disk-but-unreferenced | **0** |

Column inventory:

| Column | Class | Notes |
|---|---|---|
| `case_num` | identifier | 1…1011, contiguous, no gaps, no duplicates |
| `diagnosis` | **target** | 20 distinct values; 5 melanoma subtypes + 1 bare `melanoma` |
| `seven_point_score` | **derived label** | integer 0–10; see §5 |
| `pigment_network` … `vascular_structures` (7 cols) | **concepts** | see §2 |
| `level_of_diagnostic_difficulty` | metadata | low / medium / high |
| `elevation` | metadata | flat / palpable / nodular |
| `location` | metadata | 12 body sites |
| `sex` | metadata | female / male |
| `management` | metadata | excision / … |
| `clinic` | path | clinical photograph |
| `derm` | path | dermoscopic photograph |
| `case_id` | **empty for 984/1011** | see §8.4 |
| `notes` | **empty for 1002/1011** | 9 populated rows, §8.3 |

---

## 2. Concept availability, criterion by criterion

All seven guideline criteria have a dedicated column, and **no cell in any of the seven columns
is empty or NaN**. Verified directly over all 1011 raw rows (not via the loader, which drops one
row).

| Concept | Criterion | Weight | Missing | Levels present | Levels **used** | Levels **unreachable** |
|---|---|---|---|---|---|---|
| `pigment_network` | `atypical_pigment_network` | 2 | 0/1011 | 3 | 0,1,2 | — |
| `streaks` | `irregular_streaks` | 1 | 0/1011 | 3 | 0,1,2 | — |
| `pigmentation` | `irregular_pigmentation` | 1 | 0/1011 | 5 | 0,1,2 | — |
| `regression_structures` | `regression_structures` | 1 | 0/1011 | 4 | 0,1 | 2 |
| `dots_and_globules` | `irregular_dots_and_globules` | 1 | 0/1011 | 3 | 0,1,2 | — |
| `blue_whitish_veil` | `blue_whitish_veil` | 2 | 0/1011 | 2 | 0,1 | 2 |
| `vascular_structures` | `atypical_vascular_pattern` | 2 | 0/1011 | 8 | 0,1,2 | — |

### 2.1 Classification of each concept

| Status | Concepts | Basis |
|---|---|---|
| **Available — fully supervised** | all 7 | column present, complete, encoding table covers every observed level |
| **Missing** | none | 0 empty cells across 7×1011 = 7077 cells |
| **Ambiguous — requires an interpretive rule** | `vascular_structures` | 8 morphologies; "atypical" is not self-defining. Resolved by the dataset's own `seven_point_score` + upstream scoring table → atypical iff `dotted` or `linear irregular`. See `reports/guideline_provenance_audit.md` §3 |
| **Ambiguous — ordinal collapse** | `pigmentation` | `diffuse` vs `localized` is a real axis (265 vs 40 irregular) with no counterpart in the published criterion; collapsed into one level. Information loss is a modelling choice |
| **Coarse — type discarded by design** | `regression_structures`, `blue_whitish_veil` | binary; the published criterion scores presence, not type, so the subtype is not recoverable |
| **Incompatible with supervised use** | none | — |

### 2.2 Rare levels

Two levels are thin enough to affect any per-concept metric:

| Level | n |
|---|---|
| `pigmentation = localized regular` | **3** |
| `vascular_structures = wreath` | **2** |

Both collapse into level 1 alongside well-populated levels (`diffuse regular` n=115,
`arborizing` n=31), so neither creates a sparse class in the 3-level encoding. They would
matter under any encoding that kept the subtypes.

### 2.3 The missing-value guard

`assert_no_missing_concepts` runs before encoding and raises on NaN/empty/`"nan"` in any
concept column. Because no cell is missing, `encode_level`'s `missing → absent` branch never
fires here. The guard is therefore **load-bearing only against a future dataset**, and the
docstring says so. This is correct: proposal §6.3 forbids treating a missing label as negative,
and the guard is what makes the encoding safe rather than silently lossy.

**One gap in the guard.** It checks `isna()`, the literal `"nan"`, and `""`. It does **not**
check for **sentinel strings a clinician might type** — `"unknown"`, `"?"`, `"n/a"`, `"-"`,
`"not assessed"`. None of these occur in the 1011 released rows, so nothing is at risk today,
but the guard's stated contract is "no missing concept labels", and it would pass a file
containing `"?"` and then raise a *different* error (`raw value '?' is not in the audited
encoding table`) from `encode_level` — which is a raise, so still safe, but with a message
that points at the encoding table rather than at missing data. Minor; recorded, not fixed.

---

## 3. Concept–label inconsistency

### 3.1 The reported finding, reproduced

Nápoles, Grau & Salgueiro (`10.1038/s41598-026-56927-2`, arXiv:2604.19323) is cited by the
proposal for: 305 unique profiles, 50 inconsistent (16.4%), 306 images (30.3%), ceiling ≈92.1%,
`Derm7pt+` symmetric ≈705, asymmetric ≈841.

Reproduced by rough-set analysis on the raw categorical vocabulary:

| Population | N | profiles | inconsistent | profile rate | images on them | image rate | ceiling | forced errors | symmetric → N | asymmetric → N |
|---|---|---|---|---|---|---|---|---|---|---|
| **All 1011 raw rows** | 1011 | **305** | **50** | **16.39%** | **306** | **30.27%** | **0.9209** | 80 | **705** | **841** |
| Loader view (1010) | 1010 | 305 | 49 | 16.07% | 304 | 30.10% | 0.9218 | 79 | 706 | 841 |

**The proposal's numbers reproduce exactly on all 1011 raw rows.** The discrepancy between the
proposal and `reports/dataset_audit.md` §3.1 is entirely the dropped row 1011 (§8.1). The
repository currently reports 49/304/0.9218 and says the citation "is accurate"; it is accurate,
but the repository is measuring a 1010-case population that the cited work did not measure.
That is a one-case difference with no effect on any conclusion, and it is recorded here so the
two numbers are never read as contradictory.

### 3.2 Where the ambiguity lives

Per-concept distribution inside vs outside inconsistent profiles:

| Concept | Share of inconsistent profiles | Share of consistent profiles | Shift |
|---|---|---|---|
| `dots_and_globules = irregular` | 79.9% | 29.0% | **+50.9 pp** |
| `pigment_network = atypical` | 43.1% | 14.0% | **+29.1 pp** |
| `pigmentation = diffuse irregular` | 41.4% | 19.5% | +21.9 pp |
| `streaks = irregular` | 39.1% | 18.7% | +20.4 pp |
| `blue_whitish_veil = present` | 29.3% | 15.0% | +14.3 pp |
| `regression_structures = absent` | 76.6% | 74.4% | −2.2 pp |
| `vascular_structures` (any subtype) | 13.5% | 20.8% | −7.3 pp |

This reproduces the proposal's qualitative claim that the criteria most associated with
boundary ambiguity — irregular dots/globules, atypical pigment network, irregular streaks — are
**also the strongest melanoma indicators**. Those two properties are not independent, and that
is the mechanism of the inconsistency: the criteria that carry the most label signal are exactly
the ones whose tip regions are shared.

Composition of the boundary region:

| | n |
|---|---|
| melanoma cases on inconsistent profiles | **135 of 251 (53.8%)** |
| benign cases on inconsistent profiles | 169 of 759 (22.3%) |
| inconsistent profiles where melanoma is the majority | 18 |
| inconsistent profiles where benign is the majority | 23 |
| inconsistent profiles that are 1-vs-1 ties | 7 |
| forced misclassifications | 79 |

Over half the positive class sits in the boundary region. **Any hard bottleneck is capped at
0.9218 accuracy on this data, and no amount of encoder capacity moves that number.** It is a
property of the annotations.

### 3.3 Effect on concept supervision — this is the part usually overstated

The inconsistency is a property of the **joint** profile, not of any individual annotation.
Each of the seven per-case labels is a direct dermoscopic observation. Concretely:

**Unaffected:**
- Per-concept accuracy and macro F1 as supervised targets. A concept label is not made wrong by
  the fact that another case with the same profile has a different diagnosis.
- Concept prediction as a task. The concept head learns the annotations, which are internally
  coherent.
- Masking/correction interventions as *manipulations of the model's input*.

**Affected:**
- **Any claim that concept accuracy implies diagnosis.** Under a hard bottleneck, correct
  concept predictions on a boundary profile still yield one prediction for both classes. The
  `oracle` condition (AUROC 0.966, `reports/results_test.csv`) already reflects this: it is a
  ceiling, and `oracle < C-Rule` (0.973) is expected, not anomalous.
- **Per-concept metric *magnitudes*.** Accuracy on the boundary region is achieved against
  labels that a bottleneck cannot act on, so concept accuracy is a weak proxy for downstream
  usefulness. Concretely: the filtered test split contains **no** inconsistent profile, so the
  reported concept accuracies (C1 `pigment_network` 0.646, `dots_and_globules` 0.481) are
  measured on the *easy half* of the annotation space and will not transfer to raw data.
- **Guideline coverage as a clinical claim.** 7/7 coverage on C1 means all seven criteria are
  *represented in the bank*, not that the bank is clinically adequate.

### 3.4 Effect on intervention eligibility

`data.faithfulness_eligible_mask` returns "not on an inconsistent profile". Under option C the
filter has already removed every such case except melanoma, so:

- **Primary faithfulness endpoint: eligibility fraction = 1.0000.** Every test case is
  eligible. This is a *definitional consequence of the filter*, not an independent
  verification that the retained cases are unambiguous.
- The asymmetry creates a subtle issue the protocol does not currently state: **retained
  melanoma cases on inconsistent profiles are, by construction, in the region where the
  hard bottleneck cannot succeed.** They are eligible for the faithfulness endpoint (they are
  consistent *after* filtering) yet they are the cases where concept→prediction is most
  fragile. Under option C they are 53.8% of the melanoma class.
- The **exchangeable secondary endpoint** (A10) requires ≥2 wrong concepts, giving eligibility
  **0.7215 (C1)**, **0.1646 (C2/C3)**. A10 pre-committed that this is severely underpowered. The
  measured fractions match the pre-committed expectation, so that prediction held.

---

## 4. Protocol options compared

| | **A — raw + soft concepts** | **B — symmetric `Derm7pt+`** | **C — asymmetric `Derm7pt+`** | **D — dual reporting** |
|---|---|---|---|---|
| Cases (1011 basis) | 1011 | 705 | 841 | both arms |
| Melanoma retained | 251 (100%) | 171 (68%) | **251 (100%)** | — |
| Hard-bottleneck ceiling | 0.9209 | 1.0000 | 1.0000 | per arm |
| Needs a soft bottleneck | **yes** — the study's bottlenecks are hard, so option A is not available as stated | no | no | no |
| Leakage exposure | **highest** — option A is the arm exposed to the prefix confound (§6) | lowest | intermediate | both |
| What it buys | the ceiling is disclosed rather than removed; no selection | maximal symmetry; smallest leakage exposure | ceiling removed at full sensitivity | strongest transparency |
| What it costs | every concept-only classification claim is capped and must be stated against 92.1% | 32% of the positive class | selection effect; asymmetry declared but unblinded | two runs; must pre-specify which is primary |

### Current state

**C only, single arm.** The run in `reports/results_test.csv` is option C.

**What option C buys and costs, measured:**

| | Raw | After C | Δ |
|---|---|---|---|
| Pool n | 615 | 527 | −88 (all benign) |
| Melanoma | 151 | **151** | 0 (100% retained) |
| Prevalence | 24.6% | 28.7% | +4.1 pp |
| Ceiling | 0.9236 | 1.0000 | — |

The selection effect is real and disclosed in `configs/preregistration.md` A1 and
`reports/dataset_audit.md` §3.5. Two things that disclosure does **not** currently cover:

1. **The primary test split's concept metrics are computed on a filtered population.** Every
   reported concept accuracy and intervention number describes internally-consistent cases. No
   number in `reports/results_test.csv` is an estimate of raw-data performance.
2. **The filter is asymmetric by construction, so the retained benign cases are selected for
   being unambiguous, and the retained melanoma cases are not.** The two classes are no longer
   exchangeable with respect to annotation ambiguity. Any "same input profile, different label"
   argument is untestable on this split by construction — which is the point of the filter, but
   it means **the primary split cannot be used to reproduce or falsify the inconsistency
   finding.**

### Recommendation for v2

Retain **C as primary** — it is already executed, pre-registered (A1), and is the only option
that keeps the minority positive class intact. Add a **secondary, pre-specified option-A arm
that re-reports the already-committed arms' headline metrics on the unfiltered pool**, with no
retraining. Cost: one forward pass per condition over the ~88 recovered cases plus the
consistent ones; no new training; no new model selection.

That is not the same as switching to D. It is the one asymmetry of C that D is designed to
address, at near-zero cost, and it directly discharges proposal §5.4 item 1's disclosure
requirement. Full specification in `configs/preregistration_v2.md` §6.

---

## 5. Encoding fidelity, re-derived

The claim "the 3-level encoding reconstructs the dataset's `seven_point_score`" was verified
independently of the existing test:

- Subtract the six non-vascular contributions from `seven_point_score`; the residual is
  **constant within every vascular subtype** and takes values {0, +2} only (§3 of
  `reports/guideline_provenance_audit.md`).
- Encoding the residual as `2 × 1[vascular ∈ {dotted, linear irregular}]` reproduces
  `seven_point_score` on **1010/1010** loaded rows.

Independent corroboration: upstream `derm7pt/dataset.py` carries per-level `scores` that agree
with `ENCODING_TABLE` on all 26 raw levels.

**Verdict: `ENCODING_TABLE` is correct. The `C-Rule` baseline built from `seven_point_score`
encodes the published weighting faithfully.** Note the distinction flagged in
`reports/guideline_provenance_audit.md` §6.2: `C-Rule` reads the dataset's field rather than
recomputing the rule, so it measures the dataset's annotation.

---

## 6. Split integrity and independence

### 6.1 What the manifests carry

`data/manifests/primary_splits.csv` (527 rows) columns: `case_num, derm, diagnosis, y,
official_split, split, <7 concept levels>`. `official_splits.csv` (1010) carries the first five.
**No patient field exists in any manifest, because no patient field exists in the dataset.**

### 6.2 Patient-level independence cannot be established — and must not be asserted

`configs/preregistration.md` §10 states:

> *"Resampling unit: the case. On Derm7pt one `case_num` is one lesion, so image-level and
> case-level resampling coincide; this is stated rather than assumed."*

The first clause is **true at lesion level and verified** (1011 unique `case_num`, 0 duplicate
derm paths, 0 duplicate clinic paths, 0 duplicate MD5s across cases). The inference it sits
next to — that cases are independent observations — is **not** supported:

- There is **no patient identifier** in `meta.csv`. `case_id` is populated for 27/1011 rows and
  parses as a concatenation of the case's own image numbers (e.g. `case 102` → `1d171819`,
  clinic `Ndl017`, derm `Ndl018`); it maps 1:1 to `case_num` and carries no patient grouping.
  `notes` likewise carries no identifiers.
- Proposal §5.5 requires patient-level splits *"whenever reliable patient identifiers are
  available"*, and §7.1 requires not treating images from the same patient as independent
  *"where that assumption is invalid"*. **The correct answer is: unavailable, therefore
  document the limitation.** The proposal does not authorise inferring independence from the
  absence of identifiers.

The current text does not make that inference — but it reads as though it had, because the
sentence sits under a heading about the resampling unit and asserts coincidence rather than
absence of evidence. `configs/preregistration_v2.md` §5 restates it correctly.

### 6.3 Positive evidence that a grouping variable exists and the splits ignore it

The directory prefix (`Nal`, `Gzl`, `A2l`, …) is not random. Melanoma rate by prefix ranges from
**0.000 (A2l, A3l, NEL, NCL, NDL — 0 melanoma in 180 cases)** to **1.000 (NAL — 32/32)**.

| Measure | Value |
|---|---|
| Prefix-only majority-vote accuracy, full dataset | **0.8210** |
| Prefix-only majority-vote accuracy, 1010-row loader view | **0.8218** |
| Distinct prefixes | 32 (loader view) |
| Prefixes appearing in ≥2 primary splits | **32 / 32** |
| Prefixes appearing in all three primary splits | 9 / 32 |
| **Primary test cases whose prefix also occurs in train** | **79 / 79 (100%)** |
| Official test cases whose prefix also occurs in official train | 390 / 395 (98.7%) |

A prefix-only classifier reaches 82.1% accuracy. That is not a claim that the encoder can read
the prefix — the model receives pixels only. It **is** evidence that the prefix tracks something
clinically meaningful (site, difficulty, era, or acquisition batch), that the split does not
respect that grouping, and that the true effective sample size is smaller than the case count.

**Consequence for the independent variable.** Any prefix-correlated batch effect is shared
between train and test, so **option C's filtered split inherits the confound**; the confound is
not removed by filtering, only held constant. This must be a stated limitation of any
cross-validation number, and it is **not currently stated anywhere** in
`reports/dataset_audit.md` §7 or `configs/preregistration.md`.

### 6.4 Duplicate-image audit

| Check | Result |
|---|---|
| Duplicate `derm` paths across cases | 0 |
| Duplicate `clinic` paths across cases | 0 |
| Duplicate `derm` MD5 across cases | 0 |
| Duplicate `clinic` MD5 across cases | 0 |
| `clinic` path == `derm` path (same case) | **9** |

The 9 same-path cases are byte-identical between the two columns and are the rows whose
`notes` read *"Clinical missing and replaced with derm"*. For these 9 cases the **dermoscopic
image is in fact the clinical image**. One is melanoma (`case 800`, melanoma > 1.5 mm), three
are melanoma metastasis (`824`, `827`) or lentigo. The study is a dermoscopy study; these cases
do not satisfy its own modality definition and no manifest records the exclusion. See
`reports/protocol_deviation_register.md` PD-06.

---

## 7. Eligibility rules, consolidated

| Rule | Where enforced | Verified |
|---|---|---|
| A concept must be in the schema to be eligible | `preregistration.md` §7 | 7 concepts, all annotated |
| A concept must carry a named `criterion_id` + source section | `preregistration.md` §7 | 7/7 carry both; `source_section` is `"major criteria"`/`"minor criteria"` — a section name, **not** a page/paragraph locator (see G-3) |
| Each criterion maps to at most one concept | `preregistration.md` §7 | 7 criteria → 7 concepts, 1:1 |
| Missing concept labels are a hard error | `assert_no_missing_concepts` | 0 missing; guard present and tested |
| Unmapped raw value raises rather than defaults | `encode_level` | 26/26 raw levels mapped |
| The agent may only propose annotated concepts | `ANNOTATED_CONCEPT_IDS` | 7/7 annotated, so the constraint is currently non-binding |
| Intervention eligibility = consistent profile | `faithfulness_eligible_mask` | 1.0000 after option C — by construction |
| Exchangeable-secondary eligibility = ≥2 wrong concepts | `faithfulness.py` | 0.7215 (C1), 0.1646 (C2/C3) |

---

## 8. Dataset defects found

### 8.1 **Off-by-one in the official index files** — affects every split

`data/Derm7pt/release_v0/meta/{train,valid,test}_indexes.csv` contain a header `indexes` and
values in **0…1010**. The upstream reference implementation reads them as **0-based row offsets
into `meta.csv`**:

```python
# derm7pt/dataset.py (upstream, minimal_example.py loads these files directly)
train_indexes=list(pd.read_csv('.../train_indexes.csv')['indexes']),
...
self.train = self.df.iloc[train_indexes]
```

and asserts `sorted(all_indexes) == range(len(df))`.

`data.py:_read_index` / `load_metadata` instead treats each value as a **`case_num`**:

```python
index = {s: _read_index(...) for s in OFFICIAL_SPLITS}
meta["official_split"] = meta["case_num"].map(lambda n: next((s for s in ... if n in index[s]), None))
```

`meta.csv` satisfies `case_num == row_index + 1` exactly. Under the correct reading the three
index files partition **all 1011 rows exactly once**. Under the repo's reading they leave
`case_num == 1011` in no split (it is dropped) and reference a nonexistent `case_num == 0`.

| | Repo reading (index == `case_num`) | Upstream reading (index == row offset) |
|---|---|---|
| Union covers all 1011 cases | **no** | **yes** |
| Rows loaded | 1010 | 1011 |
| train / valid / test | 413 / 203 / 395 | 413 / 203 / 395 |
| melanoma per split | 90 / 61 / **100** | 90 / 61 / **101** |
| Case↔split assignments that differ | **1339 of 1011** | — |

**Every case is assigned to the wrong official split** (each is off by one position).
`case_num == 1011` — **a melanoma** — is discarded.

**Scope of the damage, stated precisely — this is larger than it first appears:**

| Quantity | Loader as written (`index == case_num`) | Upstream reading (`index == row offset`) |
|---|---|---|
| Rows loaded | 1010 | 1011 |
| train + valid pool | **615** | **616** |
| Pool cases in one reading but not the other | 247 | 246 |
| Primary splits after the option-C filter | 369 / 79 / 79 | **378 / 81 / 80** |
| Primary-split cases whose membership changes | — | **438 of 527** |

Correcting the loader **moves the primary splits**: one further case enters the pool, and because
the split is a seeded function of the pool, membership shifts for 438 of the 527 primary cases.
Melanoma counts per split are unchanged (106 / 23 / 22).

**Consequences:**
- Every committed number in `reports/results_test.csv`, `reports/primary_comparisons.json` and
  `reports/feasibility_gate.json` was produced on the mis-derived pool and is **superseded**. They
  are not wrong by a margin; they describe a different case set.
- **No selection bias flows from this** — the correction is a property of the released index
  files, not of any observed result, and nothing was ever selected on the official split.
- `reports/dataset_audit.md` §3.1's 49/304/0.9218 versus the cited 50/306/0.9209 is a direct
  consequence (§3.1 above).
- Nothing about `C-Rule`, `oracle`, or any concept metric depends on the official split.

**The loader is deliberately not corrected by this audit.** Correcting it re-runs the entire
study, which is a confirmatory action and is gated in `configs/preregistration_v2.md` §4.1.
See `reports/protocol_deviation_register.md` PD-02.

### 8.2 Nine cases whose "dermoscopic" image is the clinical image

See §6.4. `case_num` 565, 800, 824, 827, 833, 834, 839, 844, 851. All 9 are inside the primary
pool. `case 800` is melanoma.

### 8.3 Nine `notes` rows recording image replacement

`case_num` 565, 800, 824, 827, 833, 834, 839, 844, 851 — the same nine as §8.2. The dataset
itself flags them; the pipeline does not act on them.

### 8.4 `case_id` is not a patient identifier

27/1011 populated; parses as concatenated image numbers of the case itself; 1:1 with
`case_num`; zero grouping value. **It must not be used as a grouping key** — doing so would
silently produce one group per case, i.e. no grouping at all, while appearing to have grouped.

### 8.5 Two `(prefix, image number)` collisions

`ADL/386,387` and `A1L/1,2` produce 2 collisions each when image numbers are parsed from
basenames. Different files, different stems, no MD5 collision — a naming artifact, no data
impact. Recorded for completeness.

---

## 9. Summary of availability

| Question | Answer |
|---|---|
| Are all seven guideline criteria annotated? | **Yes**, on 1011/1011 rows, 0 missing cells |
| Are any criterion labels incompatible with the 3-level encoding? | **No** |
| Are any missing? | **No** |
| Are any ambiguous? | **2** — `vascular_structures` (atypical subtype set) and `pigmentation` (diffuse/localized collapse). Both resolved with documented evidence |
| Can concept supervision be run on all seven? | **Yes** |
| Does the inconsistency invalidate concept supervision? | **No** — it caps *diagnosis* accuracy at 0.9218, not concept prediction |
| Is patient-level analysis supported? | **No.** No patient identifier exists. Must be documented as unavailable, not as satisfied |
| Is image-level == case-level? | **Yes**, verified (unique `case_num`, 0 duplicate paths, 0 duplicate MD5s) |
| Is there an unrecorded dataset defect? | **Yes — §8.1, an off-by-one that mis-assigns every official split** |