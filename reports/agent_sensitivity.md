# Agent Guideline-Sensitivity Diagnostic

**Registered:** `configs/preregistration.md` §13 A12 (redesigned) and A11 (superseded).

**Question.** Why is H2 not identifiable, when `C2` and `C3` came out as the same bank?

## Why this draws K times per variant

The pinned backend is **not deterministic at temperature 0**. Eight identical propose
prompts produced five distinct outcomes:

| Outcome | Count |
|---|---|
| valid partition, 7 concepts | 3 |
| valid partition, 5 concepts | 3 |
| `duplicates` — schema failure | 1 |
| `not_a_partition` — schema failure | 1 |

A single draw per variant therefore cannot separate a guideline effect from sampling
noise. A11's original design was voided for this reason (A12).

## Results

| Variant | Valid | Schema failures | Distinct selections | Selection sizes |
|---|---|---|---|---|
| `real` | 10/10 | 0% | 3 | 4x2, 5x1, 7x7 |
| `none` | 10/10 | 0% | 5 | 3x2, 4x1, 5x6, 7x1 |
| `permuted` | 10/10 | 0% | 4 | 5x7, 7x3 |
| `distractor` | 10/10 | 0% | 4 | 1x2, 3x1, 6x1, 7x6 |
| `criteria_only` | 10/10 | 0% | 4 | 5x5, 6x2, 7x3 |

## Pre-committed tests

| Test | Value | Reading |
|---|---|---|
| P(`real` == `none`) | 1.0 | does any guideline change the bank? |
| P(`real` == `distractor`) | 0.7 | is it *content*? |
| P(`real` == `permuted`) | 0.8 | is it stable under rotation? |
| variants unstable against themselves | True | how much is sampler noise? |

## Conclusion

SAMPLING NOISE DOMINATES. A variant does not even reproduce its own selection across independent draws at temperature 0, and the guideline variants' outputs overlap. No guideline effect is detectable at this model scale.

**H2 status.** NOT IDENTIFIABLE. The agent's output is dominated by sampling noise and by prompt position rather than by guideline content, so the constrained and unconstrained arms cannot be separated for a reason attributable to guidance. No claim about the value of guideline conditioning is supported by this pipeline.

## Scope limits

- This bounds what can be claimed from THIS pipeline at THIS model scale. It is not evidence that clinical guidelines do not help concept curation.
- The model is the pinned `local/qwen2.5:3b`. A stronger or more deterministic agent
  may behave differently, and would be a separate study.
- Absence of a detected guideline effect is not evidence that guidelines are
  unhelpful in concept curation generally.
- The diagnostic uses neutral pruning inputs so stage 5 cannot confound the
  comparison.
