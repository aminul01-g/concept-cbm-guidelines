# Guideline Provenance Audit — Seven-Point Checklist for Melanoma

**Audit date:** 2026-10-11 (Session 2)
**Object of audit:** the independent variable — the concept bank's guideline conditioning
**Files audited:** `configs/guidelines/derm7pt_seven_point.md`, `src/concept_cbm/agent.py`
(`GUIDELINE_TEXT`), `src/concept_cbm/schema.py` (`MAJOR_CRITERIA`), `src/concept_cbm/data.py`
(`ENCODING_TABLE`), `concepts/schema/concept_schema_v1.0.0.json` (`guideline_source`),
`reports/citation_verification.json` (key `Argenziano`), upstream `derm7pt` reference
implementation.

---

## 0. Verdict

| Question | Answer |
|---|---|
| Is the `CITATION UNVERIFIED` marker resolvable? | **Yes.** Resolved to an exact DOI + PMID. |
| Is the 2-vs-1 criterion weighting correct? | **Yes**, confirmed independently by three sources. |
| Is `configs/guidelines/derm7pt_seven_point.md` a full structured extract? | **No. It is a 16-line summary.** |
| Is the guideline file a human-authored clinical artifact? | **No. It is machine-written from a Python string literal on every run.** |
| Can the conditioning variable be called "the seven-point checklist"? | Only with the limits in §6. |

**No claim in this repository about the guideline currently rests on an unresolved
citation.** The marker was conservative and the thing it guarded — the 2-vs-1 weighting — is
now confirmed by a source that is independent of the one the repository already cited.

---

## 1. The `CITATION UNVERIFIED` marker

### 1.1 Where it was recorded

| Location | Text |
|---|---|
| `configs/guidelines/derm7pt_seven_point.md:15` | `CITATION UNVERIFIED: verify against Argenziano et al. (1998) before publication.` |
| `src/concept_cbm/agent.py:80` | same string, inside `GUIDELINE_TEXT` |
| `src/concept_cbm/schema.py:38-40` | `CITATION UNVERIFIED -- see reports/citation_verification.json (key "Argenziano", UNVERIFIED).` |
| `reports/citation_verification.json` | `"status": "UNVERIFIED"`, reason: *"search returns 1987 (J Am Acad Dermatol) and 2003 (Dermatol Clin) near-misses, not the 1998 checklist paper. The DOI must come from a human."* |
| `concepts/schema/concept_schema_v1.0.0.json` | `"verified": false` on all seven `guideline_source` blocks |
| `Final_Research_Proposal_Guideline_Conditioned_CBM.md:536` | ref 12: *"Argenziano, G., et al. (1998). Epiluminescence microscopy… (seven-point checklist origin; verify exact title)."* |

The reason recorded for non-resolution was methodological, not substantive: the verifier was
restricted to exact-identifier resolution and a bibliographic search was rejected because it
had previously produced plausible near-misses. The task explicitly reserved DOI supply to a
human. **That is a reasonable refusal**, and it is the one thing in this chain that has now
changed: the DOI is available.

### 1.2 Resolved citation

> Argenziano G, Fabbrocini G, Carli P, De Giorgi V, Sammarco E, Delfino M.
> **Epiluminescence Microscopy for the Diagnosis of Doubtful Melanocytic Skin Lesions:
> Comparison of the ABCD Rule of Dermoscopy and a New 7-Point Checklist Based on Pattern
> Analysis.** *Archives of Dermatology (Arch Dermatol)*. 1998 Dec;134(12):1563–1570.
> **DOI: `10.1001/archderm.134.12.1563`** · **PMID: 9875194**

| Check | Result |
|---|---|
| First author | `Argenziano` — matches claim |
| Year | 1998 — matches claim |
| Venue | Archives of Dermatology 134(12):1563–1570 — consistent with "Epiluminescence microscopy…" |
| Subtitle | CrossRef's `title` field returns the **truncated** string `Epiluminescence Microscopy for the Diagnosis of Doubtful Melanocytic Skin Lesions`. The full title including the subtitle is confirmed by PubMed (PMID 9875194), the JAMA Network record, and the upstream `derm7pt` README. **A naive CrossRef-title equality check would have failed on the subtitle truncation.** |
| Authors | `Argenziano, Giuseppe; Fabbrocini, Gabriella; Carli, Paolo; De Giorgi, Vincenzo; Sammarco, Elena; Delfino, Mario` — matches |
| Affiliation | Dept. of Dermatology, Federico II University of Naples — matches `data/Derm7pt/release_v0/README.txt` ("Dr. Giuseppe Argenziano retains all rights to these images") |

**Verification route:** CrossRef `GET /works/10.1001/archderm.134.12.1563` (exact identifier,
title + first author + year all agree), corroborated by PubMed 9875194 and by the upstream
dataset README, which cites the same paper in the same citation form. This satisfies the
repository's own rule in `reports/citation_verification.json`: *"exact-identifier resolution
only; bibliographic search is not permitted."*

### 1.3 Status change

`reports/citation_verification.json` moves `Argenziano` from `UNVERIFIED` to `VERIFIED`
(10 → **11 of 14**). The three remaining unverified references (`Oikarinen`, `BI-RADS Atlas`,
`ISIC`) are unrelated to the guideline and two of them belong to tracks already retired
(`configs/preregistration.md` §12). See `reports/protocol_deviation_register.md` PD-01.

---

## 2. Criterion definitions: authoritative location and canonical identifier

The 1998 paper names seven criteria. The canonical identifiers below are **local to this
study** — the publication does not assign machine-readable criterion IDs. That is stated
rather than papered over: the identifiers are this repository's, and their mapping to the
source is what this table exists to fix.

| # | Canonical `criterion_id` | Published name | Major/minor | Points | Authoritative location | Dataset column | Raw vocabulary observed |
|---|---|---|---|---|---|---|---|
| 1 | `atypical_pigment_network` | Atypical pigment network | Major | 2 | Arch Dermatol 1998;134:1563–70, criterion 1 | `pigment_network` | absent (400) · typical (381) · **atypical (230)** |
| 2 | `blue_whitish_veil` | Blue-whitish veil | Major | 2 | same, criterion 2 | `blue_whitish_veil` | absent (816) · **present (195)** |
| 3 | `atypical_vascular_pattern` | Atypical vascular pattern | Major | 2 | same, criterion 3 | `vascular_structures` | absent (823) · arborizing (31) · comma (23) · **dotted (53)** · hairpin (15) · **linear irregular (18)** · within regression (46) · wreath (2) |
| 4 | `irregular_streaks` | Irregular streaks | Minor | 1 | same, criterion 4 | `streaks` | absent (653) · regular (107) · **irregular (251)** |
| 5 | `irregular_pigmentation` | Irregular pigmentation *(a.k.a. irregular blotches)* | Minor | 1 | same, criterion 5 | `pigmentation` | absent (588) · diffuse regular (115) · localized regular (3) · **diffuse irregular (265)** · **localized irregular (40)** |
| 6 | `irregular_dots_and_globules` | Irregular dots and globules | Minor | 1 | same, criterion 6 | `dots_and_globules` | absent (229) · regular (334) · **irregular (448)** |
| 7 | `regression_structures` | Regression structures | Minor | 1 | same, criterion 7 | `regression_structures` | absent (758) · blue areas (116) · combinations (99) · white areas (38) |

Bold entries are the values that score.

Counts are measured over the **1010 rows the loader actually sees** (`data.py:load_metadata`
drops `case_num == 1011`; see `reports/dataset_audit.md` §8). All 1011 raw rows are
distributively identical for these seven columns.

### 2.1 Naming discrepancy (minor, recorded)

The paper and dermoscopedia render criterion 5 as **"irregular blotches"**; the repo's
guideline file, schema and `criterion_id` all say **"irregular pigmentation"**. The dataset
column is `pigmentation` with `diffuse/localized irregular` values, so the repository's naming
tracks the **dataset**, not the publication. Both terms denote the same criterion (dermoscopedia
lists "irregular blotches" and glosses it with the diffuse/localized vocabulary). The repo's
choice is defensible but the divergence from the published wording is undeclared, and
`source_section` says only `"minor criteria"` with no locator that would let a reader detect it.

---

## 3. Criterion weights: independently confirmed

`schema.py:MAJOR_CRITERIA` encodes the 2-vs-1 weighting. Three sources now agree:

**(a) The publication.** Two points for the three major criteria (those with odds ratio > 5),
one for the four minor (odds ratio < 5); a total of ≥ 3 indicates melanoma.

**(b) The dataset's own scoring field, reconstructed.** Subtracting the six non-vascular
contributions from `seven_point_score` leaves a residual that is **exactly 0 for every
non-atypical vascular subtype and exactly +2 for `dotted` and `linear irregular`** — constant
within each subtype, one distinct value per subtype, across all 1010 cases:

| `vascular_structures` | n | residual |
|---|---|---|
| absent | 822 | 0 (min 0, max 0) |
| arborizing | 31 | 0 (min 0, max 0) |
| comma | 23 | 0 (min 0, max 0) |
| **dotted** | 53 | **+2** (min +2, max +2) |
| hairpin | 15 | 0 (min 0, max 0) |
| **linear irregular** | 18 | **+2** (min +2, max +2) |
| within regression | 46 | 0 (min 0, max 0) |
| wreath | 2 | 0 (min 0, max 0) |

This confirms amendment **A2** in `configs/preregistration.md`: `dotted` is atypical (level 2),
`arborizing` is present-but-not-atypical (level 1). The schema's separate correction — that
`arborizing` had been *described* as atypical while encoded as 1 — is likewise confirmed.

**(c) The upstream `derm7pt` reference implementation.** `derm7pt/dataset.py` carries the
dataset's authoritative scoring tables with an explicit `scores` column per level:

| Concept | Level → score |
|---|---|
| `pigment_network` | absent 0 · typical 0 · **atypical 2** |
| `blue_whitish_veil` | absent 0 · **present 2** |
| `vascular_structures` | absent 0 · arborizing 0 · comma 0 · hairpin 0 · within regression 0 · wreath 0 · **dotted 2** · **linear irregular 2** |
| `pigmentation` | absent 0 · diffuse regular 0 · localized regular 0 · **diffuse irregular 1** · **localized irregular 1** |
| `streaks` | absent 0 · regular 0 · **irregular 1** |
| `dots_and_globules` | absent 0 · regular 0 · **irregular 1** |
| `regression_structures` | absent 0 · blue areas 1 · white areas 1 · combinations 1 |

This agrees with `schema.MAJOR_CRITERIA` on all seven criteria and with `data.ENCODING_TABLE`
on every one of the 26 raw levels. `tests/test_splits_and_encoding.py::TestEncoding::test_encoded_levels_reconstruct_the_published_seven_point_score`
independently re-derives this and passes at **1010/1010**.

**The 2-vs-1 weighting that the `CITATION UNVERIFIED` marker guarded is now correct and
independently sourced.** The headline `C-Rule` baseline (AUROC 0.973), which is built from it,
does not need to be withdrawn or re-run.

---

## 4. Is the guideline file a full verified structured extract, or a summary?

**It is a summary, and the repository says so — but not loudly enough.**

### 4.1 It is a summary, by its own first line

`configs/guidelines/derm7pt_seven_point.md:1` reads:

> `Seven-point checklist for melanoma (summary).`

The word is there. It is not repeated in `README.md`, in `concepts/schema/concept_schema_v1.0.0.json`
(`"edition": "summary in configs/guidelines/derm7pt_seven_point.md"` — present but buried), or
in any section a reader of the results would reach first.

### 4.2 It is machine-generated, not transcribed

`agent.py:load_guideline` **writes** the file:

```python
def load_guideline(path: Path | None = None) -> tuple[str, Path]:
    path = path or (cfgmod.GUIDE_DIR / "derm7pt_seven_point.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(GUIDELINE_TEXT.strip() + "\n")
    return path.read_text(), path
```

Verified: the on-disk file is **byte-identical** to `GUIDELINE_TEXT.strip() + "\n"`
(both MD5 `c4a9c272a1506aa5`). `configs/guidelines/derm7pt_seven_point.md` is therefore a
**build artifact of a Python string literal**, not an independently authored clinical
transcription. Editing the `.md` by hand is silently reverted on the next run. Anyone
auditing "the guideline" must audit `agent.py:66-82`, not the `.md`.

This has a second consequence that matters for the independent variable: **the guideline text
cannot be improved without changing code**, and a reviewer reading the `.md` has no way to know
that.

### 4.3 What the summary omits relative to the source

| Omitted | Consequence |
|---|---|
| Any criterion definition. The paper describes each of the seven criteria in words; the summary lists only names. | The `criterion_id` → operational-concept mapping in §2 is the study's own construction. It is **not** quoted from the guideline. |
| The atypical-vessel subtype rule. The file says "Atypical vascular pattern" without saying which of the eight recorded vessel morphologies are atypical. | The `dotted`/`linear irregular` restriction — which determines level 2 and therefore the concept label — is **absent from the guideline the agent reads**, and was established by residual analysis against `seven_point_score` (amendment A2). A reader of the guideline file cannot derive the operational definition. |
| Decision threshold provenance. "A total score of 3 or more is consistent with melanoma" is stated with no threshold derivation. | Published threshold is verified (§3). But the repo's `C-Rule` uses the **dataset's** `seven_point_score` field, not a threshold applied to the encoding — see §6.2. |
| Original cohort and performance: 342 lesions (117 melanoma, 225 atypical nevi); sensitivity 95%, specificity 75%. | No external anchor for what the checklist is supposed to achieve. |
| Provenance: no DOI, no PMID, no venue, no page range. | The unverified-citation problem was invisible to anyone who had not read `reports/citation_verification.json`. |

### 4.4 Text in the file that is not part of the clinical guideline

Two sentences are **instructions to the agent**, not clinical content:

- `"Redundant criteria should be merged or pruned."` — a directive about curation behaviour.
- `"CITATION UNVERIFIED: verify against Argenziano et al. (1998) before publication."` — a
  note-to-self, now resolvable and therefore removable.

Both are **conditioning the model**, not describing melanoma. The second is a live defect:
the committed bank was curated by an LLM that was told the guideline it was reading was
unverified. The first is deliberate (it is what the pruning step does) but it means the
"guideline" arm is a **guideline + curation-instruction** arm. The `distractor` perturbation
in `DISTRACTOR_GUIDELINE` carries the same sentence, so it does not distinguish the two — but
that makes the confound common to both arms rather than absent.

---

## 5. Criterion → concept mapping, end to end

| Criterion | Operational concept definition (this study) | Annotation | Evaluation method | Eligibility rule |
|---|---|---|---|---|
| `atypical_pigment_network` | `pigment_network` ∈ {absent 0, typical 1, atypical 2}; atypical iff recorded `atypical` | `meta.csv:pigment_network` | per-concept accuracy + macro F1 vs annotated level | annotated; ≥0 missing (verified 0/1011) |
| `blue_whitish_veil` | `blue_whitish_veil` ∈ {absent 0, present 1}; **binary** — checklist scores presence, not type; level 2 unreachable by design | `meta.csv:blue_whitish_veil` | accuracy + macro F1 | annotated |
| `atypical_vascular_pattern` | `vascular_structures` ∈ {absent 0, present-not-atypical 1, atypical 2}; **atypical iff `dotted` or `linear irregular`**, the only two subtypes the dataset's own score credits +2 | `meta.csv:vascular_structures` | accuracy + macro F1 | annotated; atypical set fixed by §3(b)+(c), not by the guideline file |
| `irregular_streaks` | `streaks` ∈ {absent 0, regular 1, irregular 2} | `meta.csv:streaks` | accuracy + macro F1 | annotated |
| `irregular_pigmentation` | `pigmentation` ∈ {absent 0, diffuse/localized regular 1, diffuse/localized irregular 2}; the diffuse/localized axis is **collapsed** and discarded | `meta.csv:pigmentation` | accuracy + macro F1 | annotated |
| `irregular_dots_and_globules` | `dots_and_globules` ∈ {absent 0, regular 1, irregular 2} | `meta.csv:dots_and_globules` | accuracy + macro F1 | annotated |
| `regression_structures` | `regression_structures` ∈ {absent 0, present 1}; **binary** — white/blue/combinations all map to 1 | `meta.csv:regression_structures` | accuracy + macro F1 | annotated |

Two definitions are the study's and not the guideline's, and should be labelled as such:

1. **Vascular atypia** — the guideline names the criterion; it does not, in the summary the
   agent reads, enumerate subtypes. The 2-subtype rule is dataset-derived.
2. **Pigmentation** — the diffuse/localized distinction is real in the raw vocabulary
   (265 diffuse irregular vs 40 localized irregular) and is destroyed by the 3-level encoding.
   The published checklist also does not distinguish them, so this is defensible, but the
   information loss is a modelling choice, not a guideline property.

---

## 6. What may and may not be claimed

### 6.1 Permitted

- The concept vocabulary is the seven criteria of the Argenziano et al. (1998) dermoscopic
  seven-point checklist. **Verified** (DOI `10.1001/archderm.134.12.1563`).
- The 3-major/4-minor split and the 2-vs-1 weighting are the published ones. **Verified** by
  three independent sources (§3).
- All seven criteria are annotated on every released case. **Verified from the data**
  (`reports/annotation_eligibility.md`).

### 6.2 Not permitted

- **"Seven-point checklist" without the qualifier "dermoscopic / ELM 1998 edition."** The 1998
  paper is the *dermoscopic* (epiluminescence microscopy) checklist. A distinct *naked-eye*
  seven-point checklist originating with MacKie/Glasgow (1986, revised 1989) exists, uses
  different features, and is the version NICE has advocated. Conflating them is a common error
  and the summary file gives no signal that this study used the dermoscopic one.
- **"The guideline as published."** It is a summary (§4).
- **"The criterion definitions come from the guideline."** The operational definitions in §5
  are the study's. The guideline file carries names only.
- **The `C-Rule` baseline is a re-implementation of the published rule.** It is **not**.
  `C-Rule` reads the dataset's own `seven_point_score` field. That field happens to agree with
  the published rule on 1010/1010 cases (§3b), which *validates* the field — but the baseline
  measures the dataset's annotation, not the published algorithm run on this backbone. The
  distinction matters for any statement about how close a learned bottleneck is to "the
  published seven-point rule".
- **Any claim that the guideline conditioning was tested.** It was not. See
  `reports/protocol_deviation_register.md` PD-04 and PD-05.

---

## 7. Actions required

| # | Action | Blocking? |
|---|---|---|
| G-1 | Set `Argenziano` → `VERIFIED` in `reports/citation_verification.json` with the DOI/PMID and the route used | no |
| G-2 | Remove `CITATION UNVERIFIED` from `GUIDELINE_TEXT` and from `schema.py`; set `guideline_source.verified: true` in all seven schema records with `edition` naming the 1998 ELM edition | no |
| G-3 | Promote `configs/guidelines/derm7pt_seven_point.md` from a summary to a structured extract: per criterion, the published name, major/minor, points, the published definition, the dataset column, the observed vocabulary, and the operational definition with its provenance (`guideline` vs `dataset-derived`) | **yes for any external claim about the independent variable** |
| G-4 | Move the criterion→definition mapping into the guideline file itself so the `.md` is the single source of truth and `load_guideline` reads rather than writes it | **yes, same reason** |
| G-5 | State the "dermoscopic (ELM) 1998 edition" qualifier wherever "seven-point checklist" appears | no |
| G-6 | Mark `pigmentation`'s diffuse/localized collapse and `vascular_structures`' atypical subset as dataset-derived, not guideline-derived, in the schema `decision_record` | no |

G-3/G-4 are the only items on this list that change what a reader can conclude. Until they are
done, the independent variable is *defined* (the conditioning text is pinned, versioned and
byte-stable) but not *documented* — which is a weaker property than the repository's framing
implies.