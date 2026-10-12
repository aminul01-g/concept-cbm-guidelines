# Localization evaluation — O6 item 4

**Date:** 2026-10-12
**Verdict: O6 item 4 (localization) is INCOMPLETE.** No localization claim is made anywhere in
this study, and none is simulated.
**Scope:** `src/concept_cbm/explain.py` §localization; `data/Derm7pt/release_v0/`;
`src/concept_cbm/features.py`; `Final_Research_Proposal_Guideline_Conditioned_CBM.md` §6.6

---

## 1. Status

| level | claimed | evidence | metric | status |
|---|---|---|---|---|
| **Lesion localization** | no | none exists | not computable | **unavailable** |
| **Attribute localization** | no | none exists | not computable | **incomplete** |

Both are recorded as unavailable in all 80 traces. Neither is estimated, approximated, or
substituted. Under the session's acceptance gate, item 4 is therefore marked **incomplete**
rather than passed.

---

## 2. The distinction §6.6 requires, and why it matters

Proposal §6.6 is explicit:

> A lesion mask can establish lesion localization but does not prove that a specific
> attribute, such as an irregular margin, is localized correctly. Attribute-level localization
> claims will require attribute-level evidence or will be clearly labeled as qualitative.

So the two are different claims:

- **Lesion localization** — "the model attended to the lesion" — answerable with a lesion mask.
- **Attribute localization** — "the model found the *irregular margin* *there*" — needs
  annotation of that attribute's extent, not merely the lesion's.

A heatmap over a lesion mask is evidence for the first and silent on the second. Conflating
them is the specific failure §6.6 names, and it is the reason a lesion mask was **not** used
as a stand-in even if one had been available.

### How the trace now enforces the distinction

The pre-audit record had one `available: False` with a reason string that mentioned both kinds
of annotation in prose. That asserts the distinction while displaying one undifferentiated
claim. The trace now carries two independent blocks:

```json
"localization": {
  "lesion_level":    {"available": false, "evidence": null, "reason": "...no lesion masks or bounding boxes..."},
  "attribute_level": {"available": false, "evidence": null, "reason": "...no attribute-level region annotations... A lesion mask would not establish this either..."},
  "distinction_note": "Lesion localization and attribute localization are recorded separately and are not interchangeable..."
}
```

Six checks enforce it, three per level (`not_claimed`, `no_evidence`, `reason_present`), plus
`localization_levels_distinguished`. Each level fails its *own* check, so claiming lesion
localization cannot be masked by the attribute block staying honest. A test asserts the
pre-audit flat schema can no longer pass.

The narrative states both refusals in prose, including that a mask would not settle the
attribute question.

---

## 3. Why no evaluation was possible

### 3.1 The dataset ships no spatial annotation

`data/Derm7pt/release_v0/meta/meta.csv` — 1 011 data rows, **19 columns**:

```
case_num  diagnosis  seven_point_score  pigment_network  streaks  pigmentation
regression_structures  dots_and_globules  blue_whitish_veil  vascular_structures
level_of_diagnostic_difficulty  elevation  location  sex  management
clinic  derm  case_id  notes
```

No mask, segmentation, bounding box, coordinate, polygon, region or pixel column. A screen for
`x|y|coord|box|mask|seg|region|point|pixel|poly` returns only false positives
(`seven_point_score`, `level_of_diagnostic_difficulty`, `sex`).

The archive contains no mask files. Every non-image file under
`data/Derm7pt/release_v0/` — 7 in total — is one of:

```
clinic.html  derm.html  README.txt
meta/meta.csv  meta/{train,valid,test}_indexes.csv
```

The remaining 3 900 files are all JPEGs (1 887 `.jpg`, 2 013 `.JPG`; the mixed case is why a
naive `! -name '*.jpg'` returns 126 spurious hits — use `! -iname`). The upstream
`Derm7pt.zip` contains 2 058 entries and carries the same four metadata files and no masks.

### 3.2 The two near-misses, and why neither counts

**`location` (column 13) is anatomical body site, not image location.** Nine distinct values
over 1 011 rows: `back` 281, `lower limbs` 200, `abdomen` 125, `upper limbs` 122, `chest` 100,
`head neck` 92, `acral` 62, `buttocks` 21, `genital areas` 8. It is used nowhere in the code.
It says where on the body a lesion was, not where in the image a feature sits.

> `reports/annotation_eligibility.md:35` records this column as *"12 body sites"*. The shipped
> file has **9**. The audit table is wrong on this row; flagged, not silently edited.

**`pigmentation` contains the literal strings `localized regular` and `localized irregular`.**
These are image-*level* checklist descriptors of pigment extent, not region annotations — and
they are destroyed at encoding time anyway. `src/concept_cbm/data.py:88-92` collapses them:

```python
"pigmentation": {"absent": 0,
                 "diffuse regular": 1, "localized regular": 1,
                 "diffuse irregular": 2, "localized irregular": 2},
```

`reports/guideline_provenance_audit.md` quantifies what is lost: 265 `diffuse irregular`
against 40 `localized irregular`. The axis survives in the raw vocabulary and in no artifact
the model or the trace ever sees. Even if it had survived, it would be a whole-image
descriptor, not a region.

### 3.3 No spatial tensors exist to attribute to

`src/concept_cbm/features.py:65-66` builds ResNet-50 with `fc = nn.Identity()` and extraction
runs under `torch.no_grad()` with no forward hooks. Only the pooled 2 048-d embedding is
cached:

```
data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz   X (80, 2048)
data/features/train_b26986b30912_resnet50_lvl3_af9820c4.npz  X (374, 2048)
```

The `.npz` files contain no spatial dimension. A CAM or Grad-CAM over `layer3` is
architecturally available, but nothing is captured to attribute to, and producing one would
yield a *saliency map* — post-hoc visualisation, which proposal §1.2 (line 32) notes *"does not
necessarily establish which concepts the model used"*. A saliency map would not be a validated
annotation even if it were produced.

### 3.4 No alternative dataset supplies masks

The secondary tracks were retired (`README.md:394`): *"BUSI, CBIS-DDSM and ISIC 2018 retired; no
two-domain contribution is claimed."* BUSI is the one dataset in the proposal carrying lesion
segmentation masks, and §6.6 was already right that *"lesion segmentation masks do not
automatically provide ground truth for all BI-RADS descriptors"*. It is not present.

---

## 4. What was measured, and what it means

**Measured:** that every one of the 80 traces records both levels as unavailable, with a
non-empty reason and `evidence: null`, and that this survives adversarial tampering
(6 localization checks × 80 traces, plus mutation-suite coverage on `localization.reason` and
`localization.attribute_level.available`).

**Not measured, because not measurable on this dataset:** lesion-overlap metrics (IoU,
pointing accuracy), attribute-region overlap, qualitative/qualitative-localisation
agreement. No number for any of these appears in this report, and none should.

---

## 5. What would be needed to close item 4

In rough order of cost:

1. **A dataset with lesion masks** closes the *lesion* level only — and would need an explicit
   note that attribute localization remains open. This is the trap §6.6 warns about.
2. **A dataset with attribute-level region annotations** (e.g. per-criterion bounding regions)
   closes both levels and is the only thing that closes the objective.
3. **A saliency method plus a sanity-checked localization metric** would produce *candidate*
   evidence, not validated annotation. Adebayo et al. (cited in the proposal, verified in
   `reports/citation_verification.json`) show saliency maps can be insensitive to the model and
   its data. Such a result must be labelled qualitative under §6.6, not promoted to validated.
4. **A spatial path in the feature extractor** — forward hooks at `layer3` plus a cache
   invalidation story. Note `features.py:1-15` documents a previously-exploited stale-cache
   failure mode in exactly this keying logic.

None of these is feasible within this study. BUSI and ISIC are retired; there is no annotation
source on hand.

---

## 6. Effect on the other claims

- **O6** — items 1, 2, 3, 5, 6, 7 complete; **item 4 incomplete**.
- **RQ5** — unaffected in its computational clause. The localization refusal is now
  structurally enforced per level rather than asserted in prose, which is a strengthening, not
  a limitation.
- **H5** — unaffected. No displayed claim is untraceable; the localization block displays a
  *refusal*, which traces to a verified property of the dataset (no masks exist), which is
  exactly the kind of provenance H5 asks for.
- **Proposal §11.4** — an intervention result still shows model sensitivity, not clinical
  reasoning. Unchanged.

---

## 7. Summary

Localization was refused rather than faked before this session, and that decision was correct.
What changed is that the refusal is now **structural**: two levels, each independently
checked, with the §6.6 distinction carried in the record, the checks and the narrative.

That is the honest end state. Item 4 stays **INCOMPLETE**, because the dataset cannot support
it and no substitute can be manufactured without a new annotation source.