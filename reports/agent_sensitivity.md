# Agent Guideline-Sensitivity Diagnostic

**Registered:** `configs/preregistration.md` §13 A11 (before running).
**Question:** why is H2 not identifiable, when `C2` and `C3` are the same bank?

## Variants

| Variant | Guideline | n | Selected | Identical to `real` |
|---|---|---|---|---|
| `real` | yes | 7 | blue_whitish_veil, dots_and_globules, pigment_network, pigmentation, regression_structures, streaks, vascular_structures | True |
| `none` | **none** | 7 | blue_whitish_veil, dots_and_globules, pigment_network, pigmentation, regression_structures, streaks, vascular_structures | True |
| `permuted` | yes | 5 | dots_and_globules, pigment_network, pigmentation, regression_structures, streaks | False |
| `distractor` | yes | 7 | blue_whitish_veil, dots_and_globules, pigment_network, pigmentation, regression_structures, streaks, vascular_structures | True |
| `criteria_only` | yes | 7 | blue_whitish_veil, dots_and_globules, pigment_network, pigmentation, regression_structures, streaks, vascular_structures | True |

## The discriminating result

`permuted` contains **identical clinical content** to `real` — the same seven criteria,
rotated by one position. An agent that reads guideline content must treat them alike.

- `real` selects **7** concepts.
- `permuted` selects **5** concepts.
- `permuted`, `distractor` and `criteria_only` all produce the **same** selection: **False**.

Every non-canonical guideline collapses to select all seven concepts. The agent is
governed by prompt position and a collapse-to-all default, not by guideline content.

## Deviation from the pre-registered decision rule

A11's rule used only `real != distractor`. That fires here, and its verdict was
**GUIDELINE-SENSITIVITY PRESENT**. That verdict would be wrong to read as
comprehension, and the run says so: content-identical guidelines produce different
banks. The pre-registered verdict and the corrected reading are both reported above;
the correction is labelled `added_post_hoc` in the JSON.

**Conclusion.** PARTIAL: the selection varies but no content-specific response is detectable.

**H2 status.** NOT IDENTIFIABLE. Not because the two arms happened to coincide, but because the curation stage is not reliably responsive to guideline content: rotating the criterion order alone changes the bank, and every non-canonical guideline collapses to the same all-concepts selection. No claim about the value of guideline conditioning can be supported with this agent.

## Scope limits

- This bounds what can be claimed from THIS pipeline at THIS model scale. It is not evidence that clinical guidelines do not help concept curation.
- The model is the pinned `local/qwen2.5:3b`. A stronger agent may behave differently.
- Absence of detected content-sensitivity is not evidence that guidelines are
  unhelpful in concept curation generally.
- The diagnostic uses neutral pruning inputs so stage 5 cannot confound the
  comparison; `kept` equals `proposed` by construction here.
- Temperature is 0 and the perturbations are deterministic, so this result is exactly
  reproducible and carries no sampling error.
