# Anticipated questions — quick reference card

Print this page. Full answers: `viva_preparation_guide.md`.

## The three numbers

| | |
|---|---|
| C3 (guideline edit) AUROC | **0.6972** |
| C0 (black box) AUROC | **0.7452** |
| Dataset's seven-point rule | **0.9443** |

## The verdicts

| | |
|---|---|
| Confirmed | H3/RQ3 (intervention), H4/RQ4 (pruning) |
| Not identifiable | H2, RQ2 |
| Inconclusive | H5, RQ1 |
| Not confirmed | RQ5 |
| Not testable | H1 (margin withdrawn) |
| Tested and rejected | **none** |

## Ten questions, ten short answers

| Question | Answer |
|---|---|
| What is the project about? | A preregistered test of whether guideline-conditioned LLM-agent editing improves a concept bottleneck, with a faithfulness audit. |
| Why does it matter? | Concept bottlenecks are claimed to be explainable by construction; the concept bank is the weak link, and automated curation is untested under preregistration. |
| What is the gap? | No prior work in the scan conditions an LLM agent's bank editing on a guideline text while auditing the trace under preregistration. |
| What did you do? | Frozen ResNet-50 → PCA → concept heads → label head; 7 bank conditions; local qwen2.5:3b agent; 80-case test; mechanistic audit. |
| What did you find? | The premise is not supported: H2/RQ2 not identifiable; C3−C0 = −0.0477 [−0.119, +0.0107]; every bottleneck trails the rule by ≈0.205. |
| What is your contribution? | A rigorous negative result, three scoped positives (E3, H3, pruning), and an audit method. |
| Why is H2 not identifiable? | Three factors vary jointly; C2's committed bank is empty. Not "no effect". |
| Is the CBM equivalent to the black box? | No — it is **not distinguished**. The interval is too wide for equivalence. |
| Is the explanation faithful? | Mechanically consistent (residuals < 10⁻¹⁵); displayed rank is **not** faithful to masked effects (top-1 0.025). |
| What is the biggest limitation? | n=80 and identifiability. No patient IDs; prefix confounding; one small agent; nine analyses not run. |

## Five sentences to use under pressure

1. "Not identifiable is not the same as no effect."
2. "Not distinguished is not the same as equivalent."
3. "The trace is arithmetically exact, but exactness is not explanatory faithfulness."
4. "The agent responds to some guideline, not to its content."
5. "The premise failed, and the evidence is stronger for it."

## Five numbers for H3

- +0.2816 log-loss improvement
- 95% CI [+0.1622, +0.4042]
- n = 55/80 eligible cases
- 0 excluded in 10/10 conditions
- practical threshold resolved in 1/10 conditions

## Five numbers for E3

- +0.104167 mean per-concept accuracy
- 95% CI [+0.054167, +0.162500]
- DermLIP 0.779167 vs R50 0.675000
- one encoder, one dataset, no fine-tuning
- one test read, after the freeze

## Five numbers for pruning

- 7 → 3 concepts
- AUROC −0.0034 [−0.0489, +0.0377]
- coverage 1.000 → 0.429
- coverage = bank size / 7
- 5 of 7 pruning decisions flip under resampling

## If you do not know

> "I don't have that number in front of me; it is in the manuscript at §X / in artifact Y. The claim
> I can defend is Z."

Never invent a number, a citation, or an experiment.
